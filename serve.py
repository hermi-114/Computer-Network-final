#!/usr/bin/env python3
"""Server nhỏ cho bộ ôn tập Mạng máy tính.

Cách dùng (trong thư mục final):
    python serve.py            # mở http://localhost:8765
    python serve.py 9000       # đổi cổng

- Phục vụ các file .html trong thư mục này.
- Khi bấm "Nộp bài", trang gửi kết quả về đây. Server lưu dữ liệu gốc vào
  progress-data.json rồi viết lại toàn bộ PROGRESS.md từ dữ liệu đó:
  tóm tắt tình hình ở đầu file, bảng các lần làm, chi tiết vài lần gần nhất.
- Phần ghi chú riêng (giữa hai dòng GHI-CHU) được giữ nguyên mỗi lần viết lại.
- Chỉ nghe trên 127.0.0.1, không mở ra mạng ngoài. Dừng bằng Ctrl+C.
"""
import json, re, sys, threading, webbrowser, datetime, pathlib, shutil
from collections import defaultdict
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial

ROOT = pathlib.Path(__file__).resolve().parent
PROGRESS = ROOT / "PROGRESS.md"
DATA = ROOT / "progress-data.json"
LESSONS_FILE = ROOT / "lessons.json"
LOCK = threading.Lock()
NOTE_START, NOTE_END = "<!-- GHI-CHU:START -->", "<!-- GHI-CHU:END -->"
NEW_MARK = "<!-- PROGRESS v2"
DETAIL_KEEP = 2          # số lần làm thật được giữ chi tiết cho mỗi bài
TRIAL_MINUTES = 3        # nộp dưới 3 phút ...
TRIAL_ANSWERED = 0.5     # ... hoặc trả lời dưới một nửa số câu => lần làm thử
DEFAULT_NOTE = "_(Ghi chú của bạn: viết giữa hai dòng `GHI-CHU`, serve.py sẽ giữ nguyên.)_"


def clean(s):
    return re.sub(r"\s+", " ", str(s)).replace("|", "\\|").strip()


def lessons():
    try:
        return json.loads(LESSONS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []


def load_data():
    try:
        return json.loads(DATA.read_text(encoding="utf-8"))
    except Exception:
        return {"version": 2, "attempts": []}


def is_trial(a):
    n = a.get("n") or len(a["questions"]) or 1
    return (a.get("minutes") or 0) < TRIAL_MINUTES or (a.get("answered", n)) < TRIAL_ANSWERED * n


def stats(a):
    qs = a["questions"]
    n = len(qs) or 1
    full = sum(1 for q in qs if q["status"] == "dung")
    blank = sum(1 for q in qs if q["status"] == "bo-trong")
    wrong = sum(1 for q in qs if q["status"] == "sai")
    pct = 100 * sum(q["score"] for q in qs) / (8 * n)
    return full, wrong, blank, round(pct, 1)


def compact(d, now):
    """Chuyển payload của trang thành bản ghi gọn để lưu."""
    qs = []
    for q in d["questions"]:
        st = q.get("status") or ("dung" if q["ok"] else ("sai" if q.get("chosen") else "bo-trong"))
        r = {"id": q.get("id") or f"Câu {q['i']}", "topic": q["topic"], "status": st, "score": q["score"]}
        if st != "dung":
            r["q"] = q["q"]
            r["picked_wrong"] = q.get("picked_wrong", [])
            r["missed"] = q.get("missed", [])
        qs.append(r)
    a = {"at": now, "slug": d.get("slug", ""), "lesson": d["lesson"], "n": d.get("n", len(qs)),
         "answered": d.get("answered", sum(1 for q in d["questions"] if q.get("chosen"))),
         "minutes": d.get("minutes"), "questions": qs}
    a["trial"] = is_trial(a)
    return a


def read_notes():
    if PROGRESS.exists():
        t = PROGRESS.read_text(encoding="utf-8")
        if NOTE_START in t and NOTE_END in t:
            return t.split(NOTE_START, 1)[1].split(NOTE_END, 1)[0].strip("\n")
    return DEFAULT_NOTE


def trend(pcts):
    if len(pcts) < 2:
        return "–"
    d = pcts[-1] - pcts[-2]
    return f"↑ +{d:.1f}" if d > 0.5 else (f"↓ {d:.1f}" if d < -0.5 else "→ giữ nguyên")


def render(data, notes):
    L = lessons()
    atts = data["attempts"]
    real = [a for a in atts if not a["trial"]]
    by_slug = defaultdict(list)
    for a in atts:
        by_slug[a["slug"]].append(a)
    known = [l["slug"] for l in L] + [s for s in by_slug if s not in {l["slug"] for l in L}]
    name = {l["slug"]: f"{l['no']} · {l['name']}" for l in L}
    for a in atts:
        name.setdefault(a["slug"], a["lesson"])
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

    o = [f"# PROGRESS – Ôn tập cuối kỳ Mạng máy tính",
         "",
         f"{NEW_MARK} · file do serve.py tự viết lại sau mỗi lần Nộp bài; dữ liệu gốc ở progress-data.json -->",
         f"_Cập nhật: {now} · {len(atts)} lần nộp ({len(real)} lần thật, {len(atts) - len(real)} lần thử)._",
         f"_Lần thử = nộp dưới {TRIAL_MINUTES} phút hoặc trả lời dưới một nửa số câu; không tính vào thống kê._",
         "",
         "## 1. Tóm tắt cho phiên mới",
         "",
         "### Tiến độ từng bài",
         "",
         "| Bài | Lần thật / thử | Gần nhất | Cao nhất | Xu hướng | Lần cuối |",
         "|---|---|---|---|---|---|"]
    for s in known:
        al = by_slug.get(s, [])
        rl = [a for a in al if not a["trial"]]
        if not al:
            o.append(f"| {clean(name.get(s, s))} | 0 / 0 | chưa làm | – | – | – |")
            continue
        if rl:
            ps = [stats(a)[3] for a in rl]
            f, _, _, p = stats(rl[-1])
            last = f"{f}/{rl[-1]['n']} câu · {p}%"
            best = f"{max(ps)}%"
            tr = trend(ps)
        else:
            last, best, tr = "chỉ có lần thử", "–", "–"
        o.append(f"| {clean(name.get(s, s))} | {len(rl)} / {len(al) - len(rl)} | {last} | {best} | {tr} | {al[-1]['at']} |")

    # câu sai lặp lại (chỉ lần thật)
    wrong_cnt, wrong_seen, topic_sc = defaultdict(int), defaultdict(int), defaultdict(list)
    qinfo = {}
    for a in real:
        for q in a["questions"]:
            k = (a["slug"], q["id"])
            wrong_seen[k] += 1
            if q["status"] != "dung":
                wrong_cnt[k] += 1
            qinfo[k] = q["topic"]
            topic_sc[(a["slug"], q["topic"])].append(q["score"])
    rep = sorted([k for k, c in wrong_cnt.items() if c >= 2], key=lambda k: (-wrong_cnt[k], k))
    o += ["", "### Câu sai lặp lại (sai từ 2 lần thật trở lên)", ""]
    if rep:
        o += [f"- **{k[1]}** · {clean(qinfo[k])} · sai {wrong_cnt[k]}/{wrong_seen[k]} lần" for k in rep[:15]]
    else:
        o.append("- (chưa có)" if real else "- (chưa có lần làm thật nào)")

    weak = sorted(((sum(v) / len(v), k) for k, v in topic_sc.items()), key=lambda x: x[0])
    weak = [(avg, k) for avg, k in weak if avg < 7.5][:8]
    o += ["", "### Chủ đề yếu nhất (điểm trung bình mỗi câu, thang 8)", ""]
    if weak:
        o += [f"- {avg:.1f}/8 · {clean(k[1])} ({clean(name.get(k[0], k[0]))})" for avg, k in weak]
    else:
        o.append("- (chưa có)" if not real else "- Không có chủ đề nào dưới 7.5/8.")

    o += ["", "### Gợi ý ôn tiếp", ""]
    tips = []
    todo = [name.get(s, s) for s in known if not any(not a["trial"] for a in by_slug.get(s, []))]
    if todo:
        tips.append("Chưa có lần làm thật: " + ", ".join(clean(x) for x in todo) + ".")
    if rep:
        tips.append("Đọc lại giải thích và làm lại các câu: " + ", ".join(k[1] for k in rep[:8]) + ".")
    if weak:
        tips.append("Ôn lại lý thuyết các chủ đề: " + ", ".join(clean(k[1]) for _, k in weak[:4]) + ".")
    o += [f"- {t}" for t in tips] or ["- Duy trì: làm lại mỗi bài một lần trước ngày thi."]

    o += ["", "### Ghi chú của người học", "", NOTE_START, notes, NOTE_END, "",
          "## 2. Bảng các lần làm (mới nhất ở trên)", "",
          "| Thời gian | Bài | Loại | Đúng hoàn toàn | Từng phần | Sai | Bỏ trống | Phút |",
          "|---|---|---|---|---|---|---|---|"]
    for a in reversed(atts):
        f, w, b, p = stats(a)
        o.append(f"| {a['at']} | {clean(name.get(a['slug'], a['lesson']))} | {'thử' if a['trial'] else 'thật'} | "
                 f"{f}/{a['n']} | {p}% | {w} | {b} | {a.get('minutes') if a.get('minutes') is not None else '–'} |")
    if not atts:
        o.append("| – | – | – | – | – | – | – | – |")

    o += ["", f"## 3. Chi tiết ({DETAIL_KEEP} lần làm thật gần nhất mỗi bài)", "",
          "_Chỉ ghi câu sai và bỏ trống, kèm lý do. Câu hỏi đầy đủ và đáp án: tra mã câu trong file .md của bài._", ""]
    shown = False
    for s in known:
        for a in reversed([a for a in by_slug.get(s, []) if not a["trial"]][-DETAIL_KEEP:]):
            shown = True
            f, w, b, p = stats(a)
            o += [f"### {a['at']} · {clean(name.get(s, a['lesson']))} · {f}/{a['n']} · {p}%", ""]
            bad = [q for q in a["questions"] if q["status"] != "dung"]
            for q in bad:
                lab = "bỏ trống" if q["status"] == "bo-trong" else "sai"
                o.append(f"- **{q['id']}** · {clean(q['topic'])} · {lab} · {q['score']}/8 · _{clean(q.get('q', ''))[:140]}_")
                if q["status"] == "sai":
                    for t, why in q.get("picked_wrong", []):
                        o.append(f"  - ❗ Chọn nhầm: *{clean(t)}*. {clean(why)}")
                    for t, why in q.get("missed", []):
                        o.append(f"  - ⚠️ Bỏ sót: *{clean(t)}*. {clean(why)}")
            ok = [q["id"] for q in a["questions"] if q["status"] == "dung"]
            o += ["", f"✅ Đúng hoàn toàn ({len(ok)}): {', '.join(ok) or '(không)'}", ""]
    if not shown:
        o.append("(chưa có lần làm thật nào)")
    return "\n".join(o).rstrip() + "\n"


def write_all(data):
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    PROGRESS.write_text(render(data, read_notes()), encoding="utf-8")


def save(d):
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    with LOCK:
        data = load_data()
        a = compact(d, now)
        data["attempts"].append(a)
        write_all(data)
    return now, a["trial"]


def summary():
    out = []
    for a in load_data()["attempts"]:
        f, w, b, p = stats(a)
        out.append({"at": a["at"], "slug": a["slug"], "lesson": a["lesson"], "full": f, "n": a["n"],
                    "pct": p, "trial": a["trial"]})
    return out


def prepare():
    """Lần đầu chạy bản mới: giữ PROGRESS.md kiểu cũ thành PROGRESS.cu.md rồi viết bản mới."""
    with LOCK:
        if PROGRESS.exists() and not DATA.exists():
            t = PROGRESS.read_text(encoding="utf-8")
            if NEW_MARK not in t and re.search(r"^### \d{4}-\d\d-\d\d", t, re.M):
                shutil.copyfile(PROGRESS, ROOT / "PROGRESS.cu.md")
                print("  Đã giữ PROGRESS.md kiểu cũ thành PROGRESS.cu.md")
        if not DATA.exists() or not PROGRESS.exists() or NEW_MARK not in PROGRESS.read_text(encoding="utf-8"):
            write_all(load_data())


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        if "/api/" in (args[0] if args else ""):
            sys.stderr.write("  " + (fmt % args) + "\n")

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/api/ping"):
            return self._json(200, {"ok": True})
        if self.path.startswith("/api/tong-hop"):
            return self._json(200, summary())
        return super().do_GET()

    def do_POST(self):
        if not self.path.startswith("/api/nop-bai"):
            return self._json(404, {"ok": False})
        try:
            n = int(self.headers.get("Content-Length", 0))
            if n > 2_000_000:
                raise ValueError("quá lớn")
            d = json.loads(self.rfile.read(n).decode("utf-8"))
            at, trial = save(d)
            print(f"  ✔ Đã ghi PROGRESS.md: {d['lesson']} lúc {at}" + (" (lần thử)" if trial else ""))
            self._json(200, {"ok": True, "at": at, "trial": trial})
        except Exception as e:  # trả lỗi để trang chuyển sang tải file dự phòng
            self._json(500, {"ok": False, "error": str(e)})


def main():
    for st in (sys.stdout, sys.stderr):  # console Windows cũ không in được tiếng Việt thì thay ký tự, không lỗi
        try:
            st.reconfigure(errors="replace")
        except Exception:
            pass
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    prepare()
    srv = ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=str(ROOT)))
    url = f"http://localhost:{port}/index.html"
    print(f"Ôn tập MMT đang chạy tại {url}\nKết quả ghi vào: {PROGRESS}\nDừng: Ctrl+C")
    threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nĐã dừng.")


if __name__ == "__main__":
    main()
