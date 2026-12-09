# Bài 3. Tầng ứng dụng

_Tuần 11–12. DNS (đặt tên phân cấp, phân giải, bản ghi, bảo mật và quyền riêng tư) và World Wide Web (kiến trúc, tải trang, HTTP, cache, các phiên bản HTTP, quyền riêng tư trên Web)._

## 1. DNS: tổng quan và cấu trúc tên miền

**Vì sao cần DNS:** IP khó nhớ; máy chủ đổi IP thì mọi người phải biết IP mới; website lớn dùng nhiều máy chủ để cân bằng tải. DNS cho phép dùng **tên dễ nhớ, độc lập với IP**.

- **Lịch sử:** ARPANET dùng file **hosts.txt**, mỗi đêm các máy tải bản mới. Khi Internet có hàng triệu máy: file quá lớn, trùng tên, quản lý tập trung bị quá tải và trễ. **DNS ra đời năm 1983**.
- DNS là **hệ thống đặt tên phân cấp** và **cơ sở dữ liệu phân tán**. Chức năng chính: ánh xạ tên miền sang **bản ghi** (IP chỉ là một loại bản ghi).

**Cấu trúc tên:** các **nhãn (label)** cách nhau bởi dấu chấm, viết từ **cụ thể nhất đến tổng quát nhất**: Root → TLD → Second-level → Subdomain.

| Label trong `www.cs.uchicago.edu.` | Thành phần |
|---|---|
| www | Tên host / dịch vụ |
| cs | Subdomain |
| uchicago | Second-level domain (SLD) |
| edu | Top-level domain (TLD) |
| . (dấu chấm cuối) | Root |

- **Root:** cấp cao nhất, viết bằng dấu chấm cuối (hệ thống thường tự thêm). Chỉ **chỉ đường tới name server của TLD**, không lưu IP của mọi website. Có **13 định danh root server** (a → m.root-servers.net), mỗi cái nhân bản nhiều nơi, truy cập bằng **anycast**.
- **TLD:** hơn 250. **gTLD** (generic: .com, .org, .edu, .net) và **ccTLD** (quốc gia: .vn, .uk, .fr). Mỗi TLD do một **Registry** quản lý (ví dụ .com là Verisign), điều phối bởi **ICANN**.
- **SLD:** định danh tổ chức, thương hiệu. Người dùng mua qua **Registrar** (GoDaddy, Namecheap…).
- **Phân quyền (delegation):** miền cha cấp miền con; miền con lại tự tạo và giao tiếp subdomain. Quản lý phân tán, tránh xung đột tên.
- **FQDN:** tên đầy đủ, xác định duy nhất một nút trên cây, kết thúc bằng dấu chấm (ví dụ `server1.lab.cs.uchicago.edu.`).
- Tên miền **không phân biệt hoa thường**; mỗi label **tối đa 63 ký tự**; cả tên **tối đa 255 ký tự**.

## 2. Phân giải tên: đệ quy, lặp, cache

```
Ứng dụng → Stub resolver → Local recursive resolver ⇄ { Root, TLD, Authoritative }
           (thư viện, gethostbyname)   (của ISP / công ty / 8.8.8.8)
           └──── truy vấn ĐỆ QUY ────┘  └─────── truy vấn LẶP ───────┘
```

- **Đệ quy** (stub → local resolver): stub hỏi rồi chờ; local resolver phải lo đến cùng, trả **câu trả lời cuối cùng** hoặc báo không có.
- **Lặp** (local resolver → các name server): mỗi server chỉ trả **một phần** ("tôi không biết, hãy hỏi server X"); resolver tự hỏi tiếp từng cấp.
- **Vì sao kết hợp:** đệ quy tiện cho bên hỏi nhưng dồn việc lên bên trả lời; root và TLD rất bận nên **từ chối đệ quy**. Local resolver nhận đệ quy vì đó là dịch vụ cho các host của nó; host chỉ cần stub đơn giản.
- **Authoritative name server:** chịu trách nhiệm cho một vùng; câu trả lời **luôn đúng**. Bản trong cache có thể **đã cũ**.
- Truy vấn và phản hồi đi bằng **UDP** (port 53). Mất gói thì **stub timeout và gửi lại**, vài lần không được thì thử server khác (Linux mặc định timeout 5 s, attempts 2). Vì UDP không tin cậy nên chính DNS phải lo gửi lại.
- **Transaction ID 16 bit** chép nguyên từ truy vấn sang phản hồi để ghép đúng cặp.

**Cache và TTL:**

- **Mọi câu trả lời đều được cache, kể cả câu trả lời một phần.** Ví dụ đã tra `cs.uchicago.edu`: tra tên khác trong `cs.uchicago.edu` thì hỏi **thẳng authoritative của cs.uchicago.edu**; tra tên khác trong `uchicago.edu` thì bắt đầu từ name server của uchicago.edu. Đi từ root chỉ là **trường hợp xấu nhất**.
- Cache **không có thẩm quyền**: thay đổi ở nguồn không được đẩy tới cache. Mỗi bản ghi có **TTL** quy định được cache bao lâu. TTL dài: ít truy vấn nhưng thay đổi lan chậm. TTL ngắn: cập nhật nhanh nhưng nhiều truy vấn.

```
Ví dụ: flits.cs.vu.nl tra noise.cs.uchicago.edu (cache trống)
1  flits → local resolver (cs.vu.nl)       : đệ quy
2–3  local ⇄ root (a.root-servers.net)    : "hỏi server của edu"
4–5  local ⇄ edu-server.net               : "hỏi server của uchicago.edu"
6–7  local ⇄ ns.uchicago.edu              : "hỏi server của cs.uchicago.edu"
8–9  local ⇄ ns.cs.uchicago.edu           : trả IP (authoritative)
10 local resolver → flits                  : đệ quy, câu trả lời cuối
Nếu tên thuộc eng.uchicago.edu (cùng vùng uchicago.edu) thì có câu trả lời ngay ở bước 7.
```

> 🎬 **Hoạt họa:** Phân giải noise.cs.uchicago.edu: đệ quy, lặp và cache (mở bản .html để xem)

## 3. Bản ghi, vùng và mở rộng của truy vấn

**Resource record** gồm 5 trường trên một dòng: **Domain name, TTL, Class, Type, Value**. Ví dụ `www.cs.uchicago.edu 120 IN CNAME hnd.cs.uchicago.edu`.

| Type | Ý nghĩa | Value |
|---|---|---|
| SOA | Start of authority | Tham số chung của vùng |
| A | Địa chỉ IPv4 của host | Số 32 bit |
| AAAA | Địa chỉ IPv6 của host | Số 128 bit |
| MX | Mail exchange | Độ ưu tiên + tên máy nhận thư cho miền |
| NS | Name server | Tên server của miền này |
| CNAME | Canonical name (bí danh) | Tên miền thật |
| PTR | Pointer | Tên ứng với một IP (tra ngược) |
| SPF | Sender policy framework | Chính sách máy được gửi thư |
| SRV | Service | Host cung cấp dịch vụ |
| TXT | Text | Chuỗi ASCII mô tả |

> ⚠️ **MX** số **nhỏ hơn được ưu tiên trước** (MX 1 zephyr thử trước MX 2 top). **CNAME** là bí danh trỏ tới tên khác, không chứa IP. **PTR** là IP → tên, ngược với A. **A** là IPv4, **AAAA** là IPv6.

- **Zone file:** tên không có dấu chấm cuối được **nối thêm tên vùng** (`star` = `star.cs.vu.nl.`). Dùng CNAME (www → star) thì **đổi máy chủ mà người dùng không phải đổi địa chỉ**. Host chỉ có bản ghi A thì **không nhận thư**.
- **Miền và vùng:** **miền** là một nhánh của cây tên; **vùng** là phần nhánh do một bên quản lý, **không tính các miền con đã giao cho bên khác**. Ví dụ `eng.uchicago.edu` nằm trong vùng uchicago.edu (khoa Anh văn không tự chạy name server), còn `cs.uchicago.edu` là vùng riêng.
- Mỗi vùng có **primary** (đọc từ file trên đĩa) và **secondary** (sao chép từ primary, có thể đặt ngoài vùng để tăng tin cậy).
- **DNSBL:** tra blacklist bằng truy vấn A. Kiểm tra 127.0.0.2: **đảo octet** thành `2.0.0.127.pbl.spamhaus.org`; có trong danh sách thì trả một IP, không có thì **NXDOMAIN**.
- **EDNS Client Subnet (ECS):** resolver công cộng (8.8.8.8, 1.1.1.1) đưa **subnet của client** vào truy vấn để authoritative chọn bản sao gần client. Đổi lại lộ một phần địa chỉ người dùng.
- **Mã hóa 0x20:** resolver viết hoa thường **ngẫu nhiên** trong tên khi hỏi và chỉ nhận câu trả lời đúng kiểu chữ đó. `uchicago.edu` có 11 chữ cái → kẻ tấn công phải đoán thêm **2^11 = 2048** lần mà không phải sửa giao thức.

## 4. Bảo mật và quyền riêng tư DNS

- **Cache poisoning:** ID chỉ 16 bit (65 536 khả năng), truy vấn và phản hồi không được bảo vệ. Kẻ tấn công gửi phản hồi giả **có ID khớp, về trước phản hồi thật**; resolver lưu bản ghi giả, mọi người dùng bị dẫn sai **tới khi TTL hết**.
- **DNSSEC:** authoritative **ký số** từng nhóm bản ghi cùng loại (RRSet). **RRSIG** là chữ ký, **DNSKEY** là khóa công khai của vùng. **Chuỗi tin cậy** root → TLD → vùng; resolver chỉ cần tin sẵn khóa root. DNSSEC giúp **phát hiện sửa đổi** nhưng **không mã hóa**, nên **không bảo vệ quyền riêng tư**.
- **QNAME minimization:** resolver chỉ gửi cho mỗi server **phần tên mà server đó cần** (root chỉ biết bạn hỏi `.edu`, không biết cả tên).
- **DoT / DoH:** DNS qua **TLS** hoặc **HTTPS** (trên TCP) để người nghe lén trên đường không đọc được truy vấn. Đổi lại ISP mất khả năng thấy DNS (khó phát hiện mã độc, kiểm soát của phụ huynh). Bên **vận hành resolver** vẫn thấy mọi truy vấn kèm IP.
- **Oblivious DNS (ODNS):** stub **mã hóa** truy vấn, recursive resolver chỉ chuyển tiếp (biết **ai hỏi** nhưng không biết **hỏi gì**), server ODNS giải mã và phân giải (biết **hỏi gì** nhưng không biết **ai hỏi**).
- Truy vấn DNS không mã hóa làm lộ hành vi (tra webmd.com), lộ thiết bị IoT trong nhà.
- **Quản trị tên miền:** ai đến trước được trước, miễn không vi phạm nhãn hiệu, không gian lận. **Cybersquatting:** đăng ký tên để bán lại giá cao. Tuvalu cho thuê .tv, Anguilla thu lớn từ .ai.

## 5. Web: kiến trúc và quá trình tải trang

- **Web ≠ Internet.** Internet là **hạ tầng mạng**; Web là **một ứng dụng** chạy trên Internet (tầng ứng dụng).
- **Lịch sử:** Tim Berners-Lee đề xuất tại **CERN năm 1989**; **Mosaic (1993)** là trình duyệt đồ họa đầu tiên; **W3C (1994)** do CERN và MIT lập để chuẩn hóa.
- **Hypertext** tổ chức tài liệu bằng liên kết; **hyperlink** là phần tử trỏ tới tài nguyên khác. Người dùng **không cần biết** tài liệu đích nằm trên máy nào.
- **Web page** là trang hiển thị; **web object** là từng tài nguyên tải về để dựng trang (HTML, CSS, JS, ảnh, font, video, quảng cáo, tracker). Một trang cần **nhiều object, có thể từ nhiều server khác nhau**, nên một URL dẫn tới hàng chục request.
- **Browser:** fetch (lấy object, phát hiện object con và tải tiếp) và render (diễn giải, hiển thị). Hai việc **xen kẽ**, không phải tải hết rồi mới hiển thị. Browser còn là **môi trường thực thi** ứng dụng web.

**URL = scheme + host + path:** `https://fcc.gov/` có scheme `https` (**How** – truy cập thế nào), host `fcc.gov` (**Where** – máy nào), path `/` (**What** – tài nguyên nào). Path do **server tự diễn giải**, không nhất thiết là đường dẫn file thật.

**Click một link, chuyện gì xảy ra?**

1. Browser lấy tên miền từ URL.
2. Hỏi **DNS** để có IP.
3. Mở **kết nối TCP** tới IP đó, **port 443** (HTTPS); làm **TLS handshake**.
4. Gửi **HTTPS request** xin path.
5. Server trả response (ví dụ index.html).
6. Trang tham chiếu URL khác (ảnh, font, script) → **lặp lại cả quy trình** cho từng URL.
7. Render và hiển thị; kết nối TCP đóng nếu một lúc không có request mới.

> 🎬 **Hoạt họa:** Tải một trang: DNS → TCP → TLS → HTTP, rồi lặp lại cho từng object (mở bản .html để xem)

**Waterfall diagram** (DevTools, tab Network) cho thấy thời gian DNS, TCP, TLS, chờ, tải của từng object, số kết nối song song, có tái sử dụng kết nối không, và nút cổ chai.

## 6. Phía server và nội dung tĩnh, động

**Web server đơn giản:** nhận kết nối TCP → đọc request, lấy path → đọc file từ đĩa → gửi → đóng kết nối khi thích hợp. Nội dung động thì bước đọc file thay bằng **chạy chương trình** sinh nội dung.

- **Hạn chế:** disk I/O chậm và lặp lại; xử lý **tuần tự** nên một request chờ đĩa làm mọi request khác chờ theo.
- **Server-side cache:** giữ file hay dùng trong **RAM**; tốn RAM, CPU để quản lý nhưng giảm truy cập đĩa.
- **Multithreaded server:** một front-end nhận request, chia cho **k thread** xử lý, **dùng chung cache** trong không gian địa chỉ của process. Thread chờ I/O thì thread khác chạy, tăng **throughput**. Nhưng nếu **đĩa hoặc mạng đã là nút cổ chai** thì thêm thread không giúp.

| | Trang tĩnh | Trang động |
|---|---|---|
| Nội dung | Lưu sẵn (file) | Do chương trình sinh ra |
| Giữa các lần tải | Thường giống nhau | Khác theo thời điểm, dữ liệu, người dùng |
| Cache | Rất dễ, cache lâu, đặt ở CDN | Khó hơn |

> ⚠️ **"Tĩnh" mô tả cách nội dung được cung cấp, không phải có tương tác hay không.** Video là static object nhưng vẫn phát, dừng, tua được.

- **HTML** mô tả **cấu trúc và nội dung** (markup language: thẻ định dạng nằm trong text, như LaTeX; Word thì không). **CSS** mô tả **cách trình bày**. Tách nội dung khỏi trình bày giúp dễ đổi giao diện, tái sử dụng, hỗ trợ nhiều màn hình. **HTML khác HTTP:** HTML là ngôn ngữ tài liệu, HTTP là giao thức trao đổi.
- **Web application** (mua sắm, bản đồ, email): chạy trong browser, dữ liệu ở data center; không cần cài đặt, truy cập từ máy nào cũng được (một dạng cloud computing).

| | PHP | JavaScript (trong browser) |
|---|---|---|
| Chạy ở | **Server** | **Client** |
| Browser nhận | **Kết quả** đã xử lý (HTML), không thấy mã PHP | Mã JS và tự thực thi |
| Cần mạng | Có: gửi request, nhận HTML | Không bắt buộc với thao tác cục bộ |
| Thế mạnh | Logic và dữ liệu phía server (database, form) | Tương tác giao diện, gần như tức thì |

## 7. HTTP: request, response, method, status, header

**HTTP** là giao thức tầng ứng dụng kiểu **request–response**, chạy trên TCP (HTTP/1.x, 2) hoặc QUIC (HTTP/3). **HTTPS = HTTP + TLS**. HTTP không chỉ dùng cho browser: media player, antivirus tải cập nhật, router nhúng HTTP server, máy gọi máy (machine-to-machine).

```
POST /login HTTP/1.1                 ← request line: method, đích, phiên bản
Host: example.com                    ← headers (Host là bắt buộc)
Content-Type: application/x-www-form-urlencoded
Content-Length: 27
                                     ← dòng trống
user=anh&password=bi-mat-123         ← body

HTTP/1.1 302 Found                   ← status line: phiên bản, mã, mô tả
Location: /home
Set-Cookie: session=abc123
                                     ← dòng trống (body rỗng)
```

**Method** (tên **phân biệt hoa thường**: `GET` hợp lệ, `get` thì không; không phải server nào cũng hỗ trợ mọi method):

| Method | Ý nghĩa |
|---|---|
| GET | Lấy tài nguyên (đại đa số request) |
| HEAD | Như GET nhưng **chỉ trả header**, không có body (kiểm tra URL, kích thước, thời điểm sửa) |
| POST | Gửi dữ liệu để server xử lý (đăng nhập, đặt hàng, form). **Không tự bảo mật**, cần HTTPS |
| PUT | Ghi tài nguyên lên server (ngược với GET) |
| DELETE | Xóa tài nguyên |
| TRACE | Server gửi lại đúng request nhận được (debug) |
| CONNECT | Kết nối qua proxy, tạo đường hầm |
| OPTIONS | Hỏi method và header nào dùng được |
| PATCH | Sửa một phần tài nguyên |

**Status code** (chữ số đầu là nhóm):

| Nhóm | Ý nghĩa | Mã quan trọng |
|---|---|---|
| 1xx | Thông tin (ít dùng) | 100 = server đồng ý xử lý request |
| 2xx | Thành công | 200 OK; 204 = không có nội dung |
| 3xx | Chuyển hướng, client cần bước bổ sung | 301 = đã chuyển địa chỉ; **304 = bản cache vẫn dùng được** |
| 4xx | Lỗi phía **client** (request, quyền) | 403 = bị cấm; 404 = không tìm thấy |
| 5xx | Lỗi phía **server** | 500 = lỗi nội bộ; 503 = tạm thời không khả dụng |

**Header** (giống tham số của lời gọi hàm):

- **Request:** `User-Agent` (trình duyệt, nền tảng), `Accept` / `Accept-Charset` / `Accept-Encoding` / `Accept-Language`, **`Host` (bắt buộc)**, `Authorization`, `Referer` (trang đã dẫn tới đây), `Cookie`, `If-Modified-Since`, `If-None-Match`.
- **Response:** `Content-Type` (MIME), `Content-Length/Encoding/Language/Range`, `Last-Modified`, `Expires`, `Location` (chuyển hướng), `Set-Cookie`, `Accept-Ranges`, `Server`.
- **Hai chiều:** `Date`, `Range`, `ETag`, `Cache-Control`, `Upgrade`.

> 🔑 **Host bắt buộc** vì một IP có thể chứa **nhiều website** (virtual hosting); server cần biết bạn muốn site nào.

## 8. HTTP caching và các phiên bản HTTP

**Vấn đề của cache:** cùng một URL nhưng nội dung có thể đã đổi (trang tin tức) hoặc giữ nguyên lâu (trang lịch sử). Chỉ dựa vào URL không biết bản cache còn mới không.

| Trường hợp | Browser làm gì | Kết quả |
|---|---|---|
| 1. Bản cache còn **fresh** (`Cache-Control: max-age`, `Expires`) | **Không liên lạc server** | Dùng cache ngay |
| 2. Có bản cache nhưng không chắc → **conditional GET** | Gửi `If-Modified-Since` (theo `Last-Modified`) hoặc `If-None-Match` (theo `ETag`) | Còn hợp lệ: **304 Not Modified**, không tải lại body |
| 3. Không có bản hợp lệ | GET bình thường | **200 OK** kèm nội dung mới, cập nhật cache |

> 🎬 **Hoạt họa:** Ba trường hợp của HTTP caching (mở bản .html để xem)

> ⚠️ **Server-side cache** (RAM của server, đỡ đọc đĩa) khác **HTTP cache của browser** (đỡ truyền qua mạng).

**Các phiên bản:**

| Phiên bản | Kết nối | Vấn đề còn lại |
|---|---|---|
| HTTP/1.0 | **Mỗi request một kết nối TCP** rồi đóng | Tốn bắt tay, mỗi kết nối lại chịu slow start |
| HTTP/1.1 | **Persistent connection** (tái sử dụng), có pipelining | Pipelining phải trả **đúng thứ tự** → **head-of-line blocking** ở tầng HTTP; mở nhiều kết nối song song thì tốn và tranh nhau |
| HTTP/2 (RFC 7540, 2015, từ SPDY) | **Multiplexing** nhiều stream trên **một** TCP, **binary frame**, **nén header**, **server push** | Mất một segment TCP thì mọi stream phải chờ → **HOL blocking ở tầng TCP** |
| HTTP/3 | Chạy trên **QUIC trên UDP** | QUIC: TLS 1.3 tích hợp, tin cậy, multiplexing, **flow control theo từng stream**, congestion control chạy ở user space. **Chỉ dùng với HTTPS** |

> 🔑 **Persistent** = dùng lại một kết nối cho nhiều request. **Pipelining** = gửi nhiều request không chờ, nhưng response phải theo thứ tự. **Multiplexing** = xen kẽ frame của nhiều stream, response không cần theo thứ tự. HTTP/2 vẫn giữ **ngữ nghĩa** của HTTP/1.1 (method, header, URL), chỉ đổi **cách mã hóa và trao đổi**.

> 🎬 **Hoạt họa:** HTTP/1.0 → 1.1 → 2 → 3: kết nối và head-of-line blocking (mở bản .html để xem)

## 9. Quyền riêng tư trên Web

- **Cookie:** dữ liệu nhỏ server yêu cầu browser lưu. Server trả `Set-Cookie` → browser lưu → các request sau phù hợp gửi lại bằng header `Cookie`. Dùng cho đăng nhập, phiên làm việc, giỏ hàng, tùy chọn.
- **First-party cookie:** do chính site bạn vào đặt. **Third-party cookie:** do bên có tài nguyên nhúng trong trang (mạng quảng cáo, analytics) đặt, theo dõi được qua nhiều site.
- **Same-origin policy:** cookie domain nào đặt thì chỉ domain đó đọc. Nhưng **không ngăn được cross-site tracking**, vì tracker X được nhúng ở cả site A và B nên chính X đọc lại **cookie của X** ở cả hai nơi, kèm `Referer` cho biết bạn đang ở site nào.
- **Super cookie:** định danh người dùng không xóa được như cookie thường, ví dụ mã hóa trong **HSTS**, hoặc **ISP chèn header** vào traffic không mã hóa (Verizon UIDH, bị FCC phạt năm 2016). Đây là một lý do cho "HTTPS everywhere".
- **Third-party tracker** nhúng trong quảng cáo, nút chia sẻ, analytics; vẫn theo dõi khi bạn **không có tài khoản hoặc đã logout**. Kỹ thuật nâng cao: **session replay**, lạm dụng **auto-fill**. Trang tin tức có nhiều tracker nhất.
- **Cross-device tracking:** nối hoạt động của một người trên nhiều thiết bị. **Deterministic:** dựa vào định danh rõ (cùng tài khoản). **Probabilistic:** suy luận từ IP, thời gian, thói quen (do NAT, cùng IP chưa chắc cùng người, nhưng gộp nhiều tín hiệu thì độ tin cậy cao). Mặt tốt: xem tiếp phim trên máy khác, chống gian lận.
- **Fingerprinting:** nhận diện thiết bị **kể cả khi chặn cookie**, dựa trên cấu hình browser, font, cách render. **Canvas fingerprinting:** vẽ một hình bằng canvas, mỗi máy cho pixel hơi khác. Biến thể: danh sách font, **Battery Status API**.
- **Cookie syncing:** các tracker trao đổi và nối định danh của cùng một người, gộp dữ liệu thành hồ sơ rất đầy đủ.

> 🎬 **Hoạt họa:** Cross-site tracking bằng cookie bên thứ ba (mở bản .html để xem)

> 🔑 Xóa cookie **không** đủ để hết bị theo dõi: còn fingerprinting, super cookie, cookie syncing, theo dõi theo IP và đăng nhập.

## 10. 🔸 Đọc thêm: thư điện tử và port quen thuộc

> 🔸 Ngoài slide tuần 11–12 (giáo trình mục 7.2). Hay gặp trong câu hỏi tổng hợp "giao thức nào, port nào".

- **Kiến trúc thư:** **user agent** (chương trình đọc, soạn thư) và **message transfer agent** (mail server). Gửi thư: user agent → mail server của người gửi → mail server của người nhận bằng **SMTP** (TCP **25**, gửi từ máy người dùng thường qua **587**). Tìm mail server của miền nhận bằng bản ghi **MX** trong DNS.
- **Lấy thư về:** **POP3** (TCP 110, thường tải về rồi xóa trên server) hoặc **IMAP** (TCP 143, thư nằm trên server, đồng bộ nhiều thiết bị). Webmail dùng HTTP(S).
- SMTP ban đầu chỉ cho **văn bản ASCII 7 bit**; **MIME** thêm kiểu nội dung (`Content-Type`), mã hóa base64 cho ảnh, file đính kèm, tiếng Việt.
- **Port quen thuộc:**

| Dịch vụ | Port | Giao thức vận chuyển |
|---|---|---|
| HTTP | 80 | TCP |
| HTTPS | 443 | TCP (HTTP/3: UDP qua QUIC) |
| DNS | 53 | UDP (TCP khi phản hồi lớn, chuyển vùng) |
| DoT | 853 | TCP |
| SMTP | 25 (587 khi gửi từ client) | TCP |
| POP3 / IMAP | 110 / 143 | TCP |
| SSH | 22 | TCP |
| DHCP | 67 (server), 68 (client) | UDP |

- **CDN (Content Delivery Network):** đặt bản sao nội dung tĩnh ở nhiều nơi gần người dùng; DNS (kèm ECS) trả về IP của node gần nhất.

---

## Bài tập vận dụng

> 19 câu trắc nghiệm **chọn nhiều đáp án**, mỗi câu 8 lựa chọn, có thể đúng từ 1 đến 6 lựa chọn. Làm và chấm tự động trong file .html (nút **Nộp bài**). Đáp án ở phần gập bên dưới mỗi câu.

### Câu 1 · U-01
*DNS: vì sao và lịch sử*

Những phát biểu nào ĐÚNG về sự ra đời của DNS?

- [ ] **A.** ARPANET ban đầu dùng file hosts.txt, các máy tải bản mới mỗi đêm
- [ ] **B.** hosts.txt gặp vấn đề file quá lớn, trùng tên và quản lý tập trung quá tải
- [ ] **C.** DNS ra đời năm 1993 cùng với trình duyệt Mosaic
- [ ] **D.** DNS là hệ thống đặt tên phân cấp và cơ sở dữ liệu phân tán
- [ ] **E.** Chức năng duy nhất của DNS là ánh xạ tên miền sang IPv4
- [ ] **F.** DNS giúp đổi IP máy chủ mà người dùng vẫn dùng tên cũ
- [ ] **G.** DNS lưu toàn bộ dữ liệu trên 13 root server
- [ ] **H.** Dùng DNS thì không thể cân bằng tải trên nhiều máy chủ

<details><summary>Đáp án</summary>

**Đúng: A, B, D, F**

- ✅ **A.** Hoạt động được khi mạng chỉ có vài trăm máy.
- ✅ **B.** Khi Internet có hàng triệu máy.
- ❌ **C.** DNS ra đời năm 1983; Mosaic là năm 1993.
- ✅ **D.** Định nghĩa trong slide.
- ❌ **E.** DNS ánh xạ tên sang bản ghi; IPv4 (A) chỉ là một loại.
- ✅ **F.** Tên độc lập với IP.
- ❌ **G.** Dữ liệu phân tán trên các authoritative server; root chỉ chỉ đường tới TLD.
- ❌ **H.** Một tên có thể trả về nhiều IP để chia tải.

</details>

### Câu 2 · U-02
*Cấu trúc tên miền*

Xét tên `mail.fit.hus.edu.vn.`. Những phát biểu nào ĐÚNG?

- [ ] **A.** `vn` là ccTLD
- [ ] **B.** `edu` là TLD của tên này
- [ ] **C.** Dấu chấm cuối cùng đại diện cho root
- [ ] **D.** Tên được viết từ phần cụ thể nhất (bên trái) đến tổng quát nhất (bên phải)
- [ ] **E.** `MAIL.FIT.HUS.EDU.VN.` là một tên miền khác vì DNS phân biệt hoa thường
- [ ] **F.** Mỗi nhãn dài tối đa 63 ký tự, cả tên tối đa 255 ký tự
- [ ] **G.** `.com` là ccTLD do Verisign quản lý
- [ ] **H.** Registrar là tổ chức điều phối toàn bộ hệ thống tên miền Internet

<details><summary>Đáp án</summary>

**Đúng: A, C, D, F**

- ✅ **A.** Tên miền cấp cao theo mã quốc gia.
- ❌ **B.** Bẫy: TLD là nhãn cuối (trước root) là `vn`; `edu` ở đây là SLD.
- ✅ **C.** Tên có dấu chấm cuối là FQDN.
- ✅ **D.** `mail` cụ thể nhất, root tổng quát nhất.
- ❌ **E.** Tên miền không phân biệt hoa thường.
- ✅ **F.** Giới hạn trong slide.
- ❌ **G.** `.com` là gTLD; Verisign là registry của nó.
- ❌ **H.** Đó là ICANN; registrar chỉ bán tên miền cho người dùng.

</details>

### Câu 3 · U-03
*Đệ quy và lặp*

Những phát biểu nào ĐÚNG về quá trình phân giải tên?

- [ ] **A.** Truy vấn từ stub resolver tới local resolver là truy vấn đệ quy
- [ ] **B.** Truy vấn từ local resolver tới root, TLD, authoritative là truy vấn lặp
- [ ] **C.** Root server nhận truy vấn đệ quy và tự đi hỏi các TLD giúp resolver
- [ ] **D.** Stub resolver là phần thư viện mà ứng dụng gọi, ví dụ qua gethostbyname
- [ ] **E.** Stub resolver phải tự hỏi lần lượt root, TLD và authoritative
- [ ] **F.** Transaction ID 16 bit giúp ghép đúng phản hồi với truy vấn
- [ ] **G.** Truy vấn lặp là khi local resolver hỏi lại cùng một server nhiều lần cho tới khi có kết quả
- [ ] **H.** Truy vấn DNS truyền thống đi bằng TCP vì cần tin cậy

<details><summary>Đáp án</summary>

**Đúng: A, B, D, F**

- ✅ **A.** Stub hỏi rồi chờ câu trả lời cuối cùng.
- ✅ **B.** Mỗi server chỉ chỉ đường xuống cấp dưới.
- ❌ **C.** Root quá bận nên từ chối đệ quy.
- ✅ **D.** Stub chỉ làm phần đơn giản.
- ❌ **E.** Đó là việc của local recursive resolver.
- ✅ **F.** ID được chép nguyên sang phản hồi.
- ❌ **G.** Lặp là hỏi lần lượt từng server khác nhau theo chỉ dẫn.
- ❌ **H.** DNS truyền thống dùng UDP, tự timeout và gửi lại.

</details>

### Câu 4 · U-04
*Cache và TTL*

Local resolver của cs.vu.nl vừa tra xong `cs.uchicago.edu`, mọi kết quả đã được cache. Những phát biểu nào ĐÚNG?

- [ ] **A.** Máy khác ở cs.vu.nl tra lại `cs.uchicago.edu` sẽ có kết quả ngay từ cache
- [ ] **B.** Tra `noise.cs.uchicago.edu` thì resolver hỏi thẳng authoritative server của cs.uchicago.edu
- [ ] **C.** Tra một tên khác trong `uchicago.edu` thì resolver bắt đầu từ name server của uchicago.edu
- [ ] **D.** Tra `noise.cs.uchicago.edu` vẫn phải bắt đầu lại từ root vì là tên khác
- [ ] **E.** Câu trả lời trong cache có thẩm quyền như câu trả lời của authoritative server
- [ ] **F.** TTL ngắn giúp thay đổi lan nhanh nhưng làm tăng số truy vấn
- [ ] **G.** Khi authoritative server đổi bản ghi, nó gửi thông báo cho mọi cache đang giữ bản ghi cũ
- [ ] **H.** Chỉ câu trả lời cuối cùng (bản ghi A) mới được cache, câu trả lời một phần thì không

<details><summary>Đáp án</summary>

**Đúng: A, B, C, F**

- ✅ **A.** Trong thời hạn TTL.
- ✅ **B.** Đã cache NS của vùng này.
- ✅ **C.** Không cần hỏi lại root và edu.
- ❌ **D.** Câu trả lời một phần cũng được cache; đi từ root chỉ là trường hợp xấu nhất.
- ❌ **E.** Cache không có thẩm quyền, có thể đã cũ.
- ✅ **F.** Đánh đổi khi chọn TTL.
- ❌ **G.** Không có cơ chế đẩy; cache giữ bản cũ tới khi hết TTL.
- ❌ **H.** Mọi câu trả lời đều được cache.

</details>

### Câu 5 · U-05
*Bản ghi DNS*

Những phát biểu nào ĐÚNG về resource record?

- [ ] **A.** Bản ghi AAAA chứa địa chỉ IPv6 128 bit
- [ ] **B.** Bản ghi A chứa địa chỉ IPv6
- [ ] **C.** Với `MX 1 zephyr` và `MX 2 top`, thư được thử gửi tới zephyr trước
- [ ] **D.** Với `MX 1 zephyr` và `MX 2 top`, top được ưu tiên vì số lớn hơn
- [ ] **E.** CNAME là bí danh trỏ tới một tên miền khác
- [ ] **F.** Một resource record có 5 trường: domain name, TTL, class, type, value
- [ ] **G.** PTR ánh xạ tên miền sang địa chỉ IP
- [ ] **H.** NS là bản ghi chứa địa chỉ IP của mail server

<details><summary>Đáp án</summary>

**Đúng: A, C, E, F**

- ✅ **A.** A là IPv4, AAAA là IPv6.
- ❌ **B.** A chứa IPv4 32 bit.
- ✅ **C.** Số ưu tiên nhỏ hơn được thử trước.
- ❌ **D.** Bẫy: số nhỏ ưu tiên cao.
- ✅ **E.** Ví dụ www → star; đổi máy chủ mà người dùng không phải đổi địa chỉ.
- ✅ **F.** Ví dụ `www.cs.uchicago.edu 120 IN CNAME hnd.cs.uchicago.edu`.
- ❌ **G.** PTR làm ngược lại: IP sang tên.
- ❌ **H.** NS chứa tên name server của miền; mail server nằm ở MX.

</details>

### Câu 6 · U-06
*Miền, vùng, root server*

Những phát biểu nào ĐÚNG?

- [ ] **A.** Vùng (zone) là phần của cây tên do một bên quản lý, không tính các miền con đã giao cho bên khác
- [ ] **B.** Miền và vùng luôn trùng nhau
- [ ] **C.** eng.uchicago.edu có thể nằm trong vùng uchicago.edu nếu khoa Anh văn không tự chạy name server
- [ ] **D.** Secondary name server sao chép dữ liệu từ primary và có thể đặt ngoài vùng để tăng độ tin cậy
- [ ] **E.** Có đúng 13 máy root server vật lý trên toàn thế giới
- [ ] **F.** Các bản sao root server được truy cập bằng anycast
- [ ] **G.** Root server lưu địa chỉ IP của mọi website trên Internet
- [ ] **H.** Trong zone file, tên `star` (không có dấu chấm cuối) được hiểu là `star.` thuộc root

<details><summary>Đáp án</summary>

**Đúng: A, C, D, F**

- ✅ **A.** Định nghĩa trong slide.
- ❌ **B.** cs.uchicago.edu là miền con của uchicago.edu nhưng là vùng riêng.
- ✅ **C.** Ví dụ trong slide.
- ✅ **D.** Primary đọc dữ liệu từ file trên đĩa.
- ❌ **E.** Có 13 định danh, mỗi cái được nhân bản ở nhiều nơi.
- ✅ **F.** Gói tới bản sao gần nhất.
- ❌ **G.** Root chỉ chỉ dẫn tới name server của TLD.
- ❌ **H.** Tên không có dấu chấm cuối được nối thêm tên vùng.

</details>

### Câu 7 · U-07
*Bảo mật DNS*

Những phát biểu nào ĐÚNG về bảo mật DNS?

- [ ] **A.** Cache poisoning khai thác việc ID chỉ có 16 bit và phản hồi không được bảo vệ
- [ ] **B.** Bản ghi bị đầu độc ảnh hưởng mọi người dùng resolver đó cho tới khi TTL hết
- [ ] **C.** Mã hóa 0x20 với tên có 11 chữ cái làm kẻ tấn công phải đoán thêm 2^11 = 2048 khả năng
- [ ] **D.** Mã hóa 0x20 tăng transaction ID lên 32 bit
- [ ] **E.** DNSSEC dùng chữ ký số (RRSIG) và khóa công khai (DNSKEY) để phát hiện bản ghi bị sửa
- [ ] **F.** DNSSEC mã hóa truy vấn nên người nghe lén không đọc được tên bạn tra
- [ ] **G.** Với DNSSEC, resolver phải tin sẵn khóa công khai của mọi vùng trên Internet
- [ ] **H.** DNS chuyển dần sang TCP chủ yếu để truy vấn nhanh hơn UDP

<details><summary>Đáp án</summary>

**Đúng: A, B, C, E**

- ✅ **A.** Kẻ tấn công đoán ID và gửi phản hồi giả về trước.
- ✅ **B.** Resolver lưu bản ghi giả vào cache.
- ✅ **C.** Mỗi chữ cái có 2 cách viết.
- ❌ **D.** Không sửa giao thức; chỉ tận dụng việc tên không phân biệt hoa thường nhưng được chép nguyên.
- ✅ **E.** Chuỗi tin cậy bắt đầu từ khóa của root.
- ❌ **F.** DNSSEC không mã hóa, không bảo vệ quyền riêng tư.
- ❌ **G.** Chỉ cần tin sẵn khóa của root; khóa vùng con được vùng cha xác nhận.
- ❌ **H.** TCP chậm hơn vì bắt tay; lý do là bảo mật và chạy được TLS/HTTPS.

</details>

### Câu 8 · U-08
*Quyền riêng tư DNS*

Những phát biểu nào ĐÚNG về quyền riêng tư khi dùng DNS?

- [ ] **A.** QNAME minimization làm root chỉ biết phần tên nó cần (ví dụ .edu), không biết cả tên bạn tra
- [ ] **B.** DoT và DoH ngăn người nghe lén trên đường truyền đọc truy vấn
- [ ] **C.** Dùng DoH thì không ai biết bạn tra tên gì, kể cả bên vận hành resolver
- [ ] **D.** Với Oblivious DNS, resolver trung gian biết ai hỏi nhưng không biết hỏi gì
- [ ] **E.** Với Oblivious DNS, server ODNS biết cả ai hỏi lẫn hỏi gì
- [ ] **F.** ECS giúp chọn bản sao gần client nhưng làm lộ một phần địa chỉ của người dùng
- [ ] **G.** ECS gửi toàn bộ địa chỉ IP của client tới authoritative server
- [ ] **H.** Khi người dùng bật DoH, ISP dễ phát hiện máy nhiễm mã độc hơn

<details><summary>Đáp án</summary>

**Đúng: A, B, D, F**

- ✅ **A.** Tối thiểu hóa dữ liệu.
- ✅ **B.** Truy vấn đi trong kênh TLS hoặc HTTPS.
- ❌ **C.** Bên vận hành resolver vẫn thấy truy vấn kèm IP.
- ✅ **D.** Truy vấn được mã hóa, chỉ server ODNS giải mã.
- ❌ **E.** Server ODNS không biết IP người hỏi, trừ khi thông đồng.
- ✅ **F.** Đánh đổi giữa chính xác và riêng tư.
- ❌ **G.** ECS chỉ gửi subnet (ví dụ /24).
- ❌ **H.** Ngược lại: ISP mất khả năng thấy DNS của thuê bao.

</details>

### Câu 9 · U-09
*DNSBL*

Mail server muốn kiểm tra IP 198.51.100.23 có trong blacklist `zen.example.org` không. Những phát biểu nào ĐÚNG?

- [ ] **A.** Tên cần tra là `23.100.51.198.zen.example.org`
- [ ] **B.** Tên cần tra là `198.51.100.23.zen.example.org`
- [ ] **C.** Truy vấn được gửi là truy vấn bản ghi A
- [ ] **D.** Nếu IP không có trong danh sách, phản hồi là NXDOMAIN
- [ ] **E.** Nếu IP có trong danh sách, phản hồi là NXDOMAIN
- [ ] **F.** Địa chỉ trả về có thể mã hóa thêm thông tin, ví dụ mục đó lấy từ nguồn nào
- [ ] **G.** DNSBL cần một giao thức riêng khác DNS để tra cứu
- [ ] **H.** DNSBL dùng để tra tên miền ứng với một IP như bản ghi PTR

<details><summary>Đáp án</summary>

**Đúng: A, C, D, F**

- ✅ **A.** Đảo thứ tự các octet rồi ghép trước tên vùng.
- ❌ **B.** Bẫy: phải đảo thứ tự octet.
- ✅ **C.** Theo slide.
- ✅ **D.** "No such domain".
- ❌ **E.** Có trong danh sách thì trả về một địa chỉ IP.
- ✅ **F.** Không phải IP để kết nối.
- ❌ **G.** Ưu điểm là tận dụng hạ tầng DNS sẵn có, có cache.
- ❌ **H.** DNSBL tra xem IP có bị đưa vào danh sách chặn không.

</details>

### Câu 10 · U-10
*Kiến trúc Web*

Những phát biểu nào ĐÚNG?

- [ ] **A.** Web là một ứng dụng chạy trên Internet, còn Internet là hạ tầng mạng
- [ ] **B.** Web và Internet là hai tên gọi của cùng một thứ
- [ ] **C.** Mở một URL có thể khiến browser gửi hàng chục request tới nhiều server khác nhau
- [ ] **D.** Fetching và rendering có thể diễn ra xen kẽ
- [ ] **E.** Browser phải tải xong mọi object rồi mới bắt đầu hiển thị
- [ ] **F.** Trong URL `https://fcc.gov/`, scheme trả lời câu hỏi How, host trả lời Where, path trả lời What
- [ ] **G.** Path trong URL luôn là đường dẫn thật tới một file trên đĩa của server
- [ ] **H.** Web do W3C phát minh năm 1994 tại MIT

<details><summary>Đáp án</summary>

**Đúng: A, C, D, F**

- ✅ **A.** Web ≠ Internet.
- ❌ **B.** Bẫy phổ biến.
- ✅ **C.** Trang gồm nhiều web object (ảnh, font, script, tracker).
- ✅ **D.** Văn bản hiện ra trong khi ảnh chưa tải xong.
- ❌ **E.** Không cần.
- ✅ **F.** Scheme + host + path.
- ❌ **G.** Server tự diễn giải path, ví dụ /products/123.
- ❌ **H.** Tim Berners-Lee đề xuất năm 1989 tại CERN; W3C lập năm 1994.

</details>

### Câu 11 · U-11
*Quá trình tải trang*

Người dùng click `https://example.com/` lần đầu (chưa có cache). Những phát biểu nào ĐÚNG về thứ tự các bước?

- [ ] **A.** Hỏi DNS lấy IP diễn ra trước khi mở kết nối TCP
- [ ] **B.** Kết nối TCP tới port 443 rồi bắt tay TLS trước khi gửi HTTP request
- [ ] **C.** Browser gửi HTTP request trước, sau đó mới thiết lập TLS
- [ ] **D.** Kết nối mặc định tới port 80 vì scheme là https
- [ ] **E.** Sau khi nhận HTML, browser lặp lại quy trình cho từng URL được tham chiếu trong trang
- [ ] **F.** Waterfall diagram trong DevTools cho thấy thời gian DNS, TCP, TLS và tải của từng object
- [ ] **G.** Mỗi object luôn cần một truy vấn DNS mới, kể cả khi cùng server
- [ ] **H.** Browser gửi tên miền tới web server để server tự tra IP

<details><summary>Đáp án</summary>

**Đúng: A, B, E, F**

- ✅ **A.** Phải có IP mới kết nối được.
- ✅ **B.** HTTPS = HTTP trên TLS.
- ❌ **C.** TLS phải xong trước để bảo vệ request.
- ❌ **D.** https dùng 443; 80 là http.
- ✅ **E.** Ảnh, CSS, script từ các server khác.
- ✅ **F.** Giúp tìm nút cổ chai.
- ❌ **G.** Kết quả DNS được cache và kết nối có thể tái sử dụng.
- ❌ **H.** Browser tự phân giải tên qua DNS trước khi kết nối.

</details>

### Câu 12 · U-12
*Server, nội dung tĩnh và động*

Những phát biểu nào ĐÚNG?

- [ ] **A.** Multithreaded server tăng throughput vì khi một thread chờ I/O, thread khác vẫn dùng CPU
- [ ] **B.** Thêm thread luôn tăng hiệu năng, kể cả khi đĩa đã là nút cổ chai
- [ ] **C.** Server-side cache giữ file hay dùng trong RAM để giảm đọc đĩa
- [ ] **D.** Video có thể là static object dù người dùng phát, dừng, tua được
- [ ] **E.** Static object không bao giờ có tương tác với người dùng
- [ ] **F.** Mã PHP chạy trên server; browser chỉ nhận kết quả đã xử lý
- [ ] **G.** JavaScript chạy trên server và trả HTML về cho browser
- [ ] **H.** HTML là giao thức trao đổi tài nguyên giữa browser và server

<details><summary>Đáp án</summary>

**Đúng: A, C, D, F**

- ✅ **A.** Các thread dùng chung cache.
- ❌ **B.** Nếu đĩa hoặc mạng đã bão hòa thì thêm thread không giúp.
- ✅ **C.** Đánh đổi bằng RAM và CPU quản lý cache.
- ✅ **D.** "Tĩnh" nói về cách cung cấp, không phải tương tác.
- ❌ **E.** Bẫy: static mô tả cách nội dung được cung cấp.
- ✅ **F.** Browser không thấy mã PHP.
- ❌ **G.** JavaScript (trong browser) chạy phía client.
- ❌ **H.** HTML là ngôn ngữ đánh dấu; HTTP mới là giao thức.

</details>

### Câu 13 · U-13
*HTTP method*

Những phát biểu nào ĐÚNG về HTTP method?

- [ ] **A.** HEAD giống GET nhưng chỉ trả header, không có body
- [ ] **B.** Tên method phân biệt hoa thường: `GET` hợp lệ còn `get` thì không
- [ ] **C.** POST tự mã hóa dữ liệu gửi lên nên an toàn hơn GET
- [ ] **D.** PUT dùng để ghi tài nguyên lên server, thường kèm header xác thực
- [ ] **E.** OPTIONS hỏi server những method và header nào dùng được với tài nguyên
- [ ] **F.** TRACE dùng để theo dõi người dùng qua nhiều site
- [ ] **G.** Mọi web server bắt buộc hỗ trợ đầy đủ mọi method
- [ ] **H.** CONNECT dùng để thiết lập kết nối TCP tới web server ở lần truy cập đầu tiên

<details><summary>Đáp án</summary>

**Đúng: A, B, D, E**

- ✅ **A.** Dùng kiểm tra URL, kích thước, thời điểm sửa.
- ✅ **B.** Theo slide.
- ❌ **C.** POST không tự bảo mật; cần HTTPS.
- ✅ **D.** Ngược với GET.
- ✅ **E.** Không lấy nội dung.
- ❌ **F.** TRACE yêu cầu server gửi lại đúng request đã nhận, dùng để debug.
- ❌ **G.** Không phải server nào cũng hỗ trợ mọi method.
- ❌ **H.** CONNECT dùng để kết nối qua proxy, tạo đường hầm.

</details>

### Câu 14 · U-14
*Status code và header*

Những phát biểu nào ĐÚNG?

- [ ] **A.** 404 thuộc nhóm lỗi phía client
- [ ] **B.** 503 là lỗi phía client vì client gửi quá nhiều request
- [ ] **C.** 301 báo tài nguyên đã chuyển địa chỉ; client đọc URL mới trong header Location
- [ ] **D.** 304 Not Modified là một lỗi vì server không gửi nội dung
- [ ] **E.** Header Host là bắt buộc trong request
- [ ] **F.** Referer cho biết URL của trang đã dẫn tới request hiện tại
- [ ] **G.** Set-Cookie là header browser gửi lên để trả lại cookie
- [ ] **H.** Content-Type là request header cho biết loại trình duyệt

<details><summary>Đáp án</summary>

**Đúng: A, C, E, F**

- ✅ **A.** 4xx: vấn đề với request hoặc quyền truy cập.
- ❌ **B.** 5xx là lỗi phía server; 503 = tạm thời không khả dụng.
- ✅ **C.** 3xx: client cần bước bổ sung.
- ❌ **D.** 304 nghĩa là bản cache vẫn dùng được, không phải lỗi.
- ✅ **E.** Một IP có thể chứa nhiều website.
- ✅ **F.** Tracker dùng nó để biết bạn đang ở site nào.
- ❌ **G.** Browser gửi Cookie; server gửi Set-Cookie.
- ❌ **H.** Content-Type là kiểu MIME của nội dung; trình duyệt là User-Agent.

</details>

### Câu 15 · U-15
*HTTP caching*

Browser có bản cache của `logo.png` kèm `ETag: "v7"`. Những phát biểu nào ĐÚNG?

- [ ] **A.** Nếu bản cache còn fresh theo Cache-Control max-age, browser dùng luôn mà không liên lạc server
- [ ] **B.** Khi không chắc bản cache còn hợp lệ, browser gửi conditional GET với `If-None-Match: "v7"`
- [ ] **C.** Nếu logo chưa đổi, server trả 304 và không gửi lại nội dung
- [ ] **D.** Nếu logo chưa đổi, server trả 200 OK kèm toàn bộ nội dung để chắc chắn
- [ ] **E.** If-Modified-Since đi cùng giá trị Last-Modified là một cách conditional GET khác
- [ ] **F.** Conditional GET luôn tải lại toàn bộ nội dung, chỉ khác ở header
- [ ] **G.** HTTP cache của browser và server-side cache là một cơ chế
- [ ] **H.** Chỉ cần so URL là biết bản cache còn mới hay không

<details><summary>Đáp án</summary>

**Đúng: A, B, C, E**

- ✅ **A.** Trường hợp 1.
- ✅ **B.** Dựa trên ETag.
- ✅ **C.** Browser dùng bản cache.
- ❌ **D.** 200 kèm nội dung là khi bản cache không còn hợp lệ.
- ✅ **E.** Dựa trên thời điểm sửa đổi.
- ❌ **F.** Nếu còn hợp lệ thì chỉ nhận 304 không có body.
- ❌ **G.** Server-side cache giảm đọc đĩa; browser cache giảm truyền qua mạng.
- ❌ **H.** Cùng URL nhưng nội dung có thể đã đổi.

</details>

### Câu 16 · U-16
*Các phiên bản HTTP*

Những phát biểu nào ĐÚNG?

- [ ] **A.** HTTP/1.0 điển hình mở một kết nối TCP cho mỗi request rồi đóng
- [ ] **B.** HTTP/1.1 dùng persistent connection để tái sử dụng một kết nối cho nhiều request
- [ ] **C.** Pipelining của HTTP/1.1 cho phép response trả về theo thứ tự bất kỳ
- [ ] **D.** HTTP/2 multiplexing cho phép frame của nhiều stream xen kẽ trên một kết nối TCP
- [ ] **E.** HTTP/2 loại bỏ hoàn toàn head-of-line blocking
- [ ] **F.** HTTP/3 chạy trên QUIC, mà QUIC chạy trên UDP
- [ ] **G.** HTTP/3 vẫn chạy trên TCP nhưng thêm mã hóa TLS 1.3
- [ ] **H.** HTTP/2 thay đổi toàn bộ method, header và URL của HTTP/1.1

<details><summary>Đáp án</summary>

**Đúng: A, B, D, F**

- ✅ **A.** Tốn bắt tay và slow start cho mỗi object.
- ✅ **B.** Giảm overhead và tránh slow start lặp lại.
- ❌ **C.** Phải đúng thứ tự, nên có head-of-line blocking.
- ✅ **D.** Response không cần theo thứ tự request.
- ❌ **E.** Vẫn còn HOL ở tầng TCP: mất một segment làm mọi stream chờ.
- ✅ **F.** Mỗi stream có flow control riêng, mất gói một stream không chặn stream khác.
- ❌ **G.** Bẫy: HTTP/3 không dùng TCP.
- ❌ **H.** HTTP/2 giữ ngữ nghĩa, chỉ đổi cách mã hóa (binary frame, nén header).

</details>

### Câu 17 · U-17
*Cookie và same-origin*

Site A và site B cùng nhúng script quảng cáo của X. Những phát biểu nào ĐÚNG?

- [ ] **A.** X có thể đặt cookie định danh khi bạn vào site A
- [ ] **B.** Khi vào site B, browser gửi lại cookie của X cho X, kèm Referer cho biết bạn đang ở B
- [ ] **C.** Same-origin policy ngăn X theo dõi bạn qua A và B
- [ ] **D.** Cookie do site A đặt cho chính nó là first-party cookie
- [ ] **E.** Site B đọc được cookie mà site A đã đặt
- [ ] **F.** Cơ chế cookie: server gửi Set-Cookie, browser lưu, request sau gửi lại bằng header Cookie
- [ ] **G.** Bạn không có tài khoản ở X nên X không thể theo dõi bạn
- [ ] **H.** Cookie bên thứ ba là cookie do người dùng tự tạo trên máy

<details><summary>Đáp án</summary>

**Đúng: A, B, D, F**

- ✅ **A.** Cookie bên thứ ba.
- ✅ **B.** X nối được hai lượt truy cập.
- ❌ **C.** X chỉ đọc cookie của chính X, đúng luật same-origin, nên vẫn theo dõi được.
- ✅ **D.** Phục vụ đăng nhập, giỏ hàng.
- ❌ **E.** Same-origin: domain nào đặt thì chỉ domain đó đọc.
- ✅ **F.** Giữ trạng thái trên giao thức không trạng thái.
- ❌ **G.** Tracker theo dõi kể cả khi không có tài khoản hoặc đã logout.
- ❌ **H.** Do bên có tài nguyên nhúng trong trang đặt ra.

</details>

### Câu 18 · U-18
*Tracking nâng cao*

Người dùng đã xóa mọi cookie và chặn cookie bên thứ ba. Những cách nào VẪN có thể dùng để nhận diện hoặc theo dõi họ?

- [ ] **A.** Canvas fingerprinting
- [ ] **B.** Super cookie lưu trong HSTS
- [ ] **C.** Header định danh do ISP chèn vào traffic HTTP không mã hóa
- [ ] **D.** Đăng nhập cùng tài khoản trên nhiều thiết bị (deterministic tracking)
- [ ] **E.** Same-origin policy
- [ ] **F.** Suy luận từ IP, thời gian và thói quen hoạt động (probabilistic tracking)
- [ ] **G.** HTTPS everywhere
- [ ] **H.** QNAME minimization

<details><summary>Đáp án</summary>

**Đúng: A, B, C, D, F**

- ✅ **A.** Pixel vẽ ra khác nhau theo máy, không cần cookie.
- ✅ **B.** Không bị xóa khi xóa cookie.
- ✅ **C.** Ví dụ Verizon UIDH.
- ✅ **D.** Định danh rõ ràng.
- ❌ **E.** Đây là cơ chế bảo vệ, không phải cách theo dõi.
- ✅ **F.** Gộp nhiều tín hiệu cho độ tin cậy cao.
- ❌ **G.** HTTPS chống ISP chèn định danh; nó là biện pháp bảo vệ.
- ❌ **H.** Đây là biện pháp bảo vệ quyền riêng tư DNS.

</details>

### Câu 19 · U-19
*🔸 Thư điện tử và port (đọc thêm)*

Những phát biểu nào ĐÚNG? (phần đọc thêm ngoài slide)

- [ ] **A.** SMTP chuyển thư giữa các mail server qua TCP port 25
- [ ] **B.** POP3 dùng để gửi thư từ máy người dùng lên mail server
- [ ] **C.** Mail server của miền nhận được tìm qua bản ghi MX trong DNS
- [ ] **D.** IMAP giữ thư trên server nên đồng bộ được nhiều thiết bị
- [ ] **E.** MIME cho phép thư chứa file đính kèm, ảnh và ký tự ngoài ASCII
- [ ] **F.** DNS luôn dùng TCP port 53, không bao giờ dùng UDP
- [ ] **G.** HTTPS mặc định dùng port 80
- [ ] **H.** DHCP chạy trên TCP port 67 và 68

<details><summary>Đáp án</summary>

**Đúng: A, C, D, E**

- ✅ **A.** Gửi từ client thường dùng 587.
- ❌ **B.** POP3 (và IMAP) dùng để lấy thư về.
- ✅ **C.** Kết nối DNS và email.
- ✅ **D.** POP3 thường tải về rồi xóa.
- ✅ **E.** SMTP gốc chỉ cho văn bản ASCII 7 bit.
- ❌ **F.** DNS chủ yếu dùng UDP 53.
- ❌ **G.** HTTPS dùng 443; HTTP dùng 80.
- ❌ **H.** DHCP dùng UDP.

</details>

