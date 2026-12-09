# Mạng máy tính – Ôn tập cuối kỳ (tuần 6–12)

Bộ tài liệu tự ôn gồm ba bài theo ba tầng: **tầng mạng**, **tầng vận chuyển**, **tầng ứng dụng**.
Mỗi bài có phần lý thuyết tóm tắt từ slide, có hình và hoạt họa minh họa, sau đó là bài tập trắc nghiệm
nhiều đáp án được chấm tự động. Kết quả mỗi lần nộp bài được ghi vào `PROGRESS.md`.

## Nội dung

| Bài | Tuần | Lý thuyết | Bài tập |
|---|---|---|---|
| [Bài 1 · Tầng mạng](tang-mang.html) | 6–7 | Datagram và mạch ảo, định tuyến (Dijkstra, distance vector, link state), IPv4 header, phân mảnh, CIDR và chia mạng con, NAT, IPv6, ICMP, ARP, DHCP | 18 câu (`M-01`…`M-18`) |
| [Bài 2 · Tầng vận chuyển](tang-van-chuyen.html) | 9–10 | Primitive và Socket API, TSAP/NSAP, thiết lập và giải phóng kết nối, điều khiển lỗi, luồng, tắc nghẽn, UDP, TCP header, bắt tay ba bước, so sánh UDP và TCP | 18 câu (`V-01`…`V-18`) |
| [Bài 3 · Tầng ứng dụng](tang-ung-dung.html) | 11–12 | DNS (cấu trúc tên miền, phân giải, bản ghi, bảo mật), Web, HTTP (method, status, header, caching, các phiên bản), quyền riêng tư trên Web | 19 câu (`U-01`…`U-19`) |

- Mục đánh dấu 🔸 là **phần đọc thêm** ngoài slide (OSPF/BGP, máy trạng thái và timer TCP, thư điện tử và port).
- Có 21 hoạt họa chạy từng bước, ví dụ: bắt tay ba bước TCP, slow start và cửa sổ tắc nghẽn (Tahoe, Reno), Dijkstra, phân giải DNS, các phiên bản HTTP.
- Mỗi câu hỏi có **8 lựa chọn**, có thể đúng nhiều lựa chọn, kèm giải thích cho từng lựa chọn sau khi nộp.

## Cách dùng

**Trên Windows:** bấm đúp `run.bat`. Trình duyệt sẽ tự mở `http://localhost:8765/index.html`.

**Cách khác:** mở cửa sổ lệnh trong thư mục này rồi chạy:

```
python serve.py          # cổng mặc định 8765
python serve.py 9000     # đổi cổng
```

Cần Python 3.8 trở lên và không cần cài thêm thư viện. Server chỉ nghe trên `127.0.0.1`. Dừng bằng `Ctrl+C`.

Các bước học:

1. Chọn bài ở trang chính, đọc lý thuyết và chạy các hoạt họa.
2. Làm phần **Bài tập vận dụng**, rồi bấm **Nộp bài**.
3. Xem điểm. Có hai loại điểm:
   - **Đúng hoàn toàn**: số câu chọn đúng cả 8 lựa chọn.
   - **Điểm từng phần**: mỗi lựa chọn xử lý đúng được 1/8 điểm của câu.

   Mỗi lần làm lại, thứ tự các lựa chọn được xáo trộn.

Nếu mở file `.html` trực tiếp mà không chạy server, trang vẫn chấm điểm. Khi đó kết quả được tải về thành một file `.md` thay vì ghi vào `PROGRESS.md`.

## Theo dõi tiến độ: `PROGRESS.md`

`serve.py` viết lại file này sau mỗi lần nộp bài. File gồm ba phần:

1. **Tóm tắt cho phiên mới**: tiến độ từng bài (điểm gần nhất, cao nhất, xu hướng), các câu sai lặp lại, chủ đề yếu nhất và gợi ý ôn tiếp.
2. **Bảng các lần làm**, ghi riêng số câu sai và số câu bỏ trống.
3. **Chi tiết** hai lần làm thật gần nhất của mỗi bài: các câu sai và bỏ trống, lựa chọn nhầm hoặc bỏ sót, kèm lý do.

Quy ước:

- **Lần thử** là lần nộp dưới 3 phút hoặc trả lời dưới một nửa số câu. Lần thử vẫn được ghi vào bảng nhưng không tính vào thống kê.
- **Ghi chú riêng**: viết giữa hai dòng `<!-- GHI-CHU:START -->` và `<!-- GHI-CHU:END -->`. Phần này được giữ nguyên mỗi lần file được viết lại.
- **Dữ liệu gốc** nằm trong `progress-data.json`. Đừng xóa file này. Muốn làm lại từ đầu thì xóa cả `progress-data.json` lẫn `PROGRESS.md`.
- Tra cứu câu hỏi bằng **mã câu** (ví dụ `V-07`) trong file `.md` của bài. Ở đó có đề đầy đủ, đáp án và giải thích.

## Các file

| File | Vai trò |
|---|---|
| `index.html` | Trang chọn bài, điểm gần nhất và các lần làm gần đây |
| `tang-mang.html`, `tang-van-chuyen.html`, `tang-ung-dung.html` | Bài học: lý thuyết, hoạt họa, bài tập và chấm điểm (CSS, JS nằm sẵn trong file) |
| `tang-*.md` | Bản Markdown của từng bài: lý thuyết, đề và đáp án kèm giải thích |
| `lessons.json` | Danh sách bài và mã câu, dùng cho `serve.py` |
| `serve.py`, `run.bat` | Server nhỏ để ghi kết quả, và lệnh chạy nhanh trên Windows |
| `PROGRESS.md`, `progress-data.json` | Kết quả học tập (tự sinh) |

Giao diện có chế độ sáng và tối (nút **◐ Giao diện**).
