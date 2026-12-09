# Bài 2. Tầng vận chuyển

_Tuần 9–10. Truyền dữ liệu giữa hai tiến trình (process-to-process): định địa chỉ bằng port, thiết lập và giải phóng kết nối, điều khiển lỗi, luồng, tắc nghẽn, rồi đi vào hai giao thức thật là UDP và TCP._

## 1. Vai trò của tầng vận chuyển

- Tầng mạng đưa gói tới **đúng host**. Một host chạy nhiều ứng dụng, vậy làm sao dữ liệu tới **đúng ứng dụng**? Tầng vận chuyển cung cấp truyền dữ liệu **process-to-process** với mức tin cậy mong muốn, dựa trên dịch vụ của tầng mạng.
- **Transport entity:** phần mềm hoặc phần cứng của tầng vận chuyển (thường nằm trong nhân hệ điều hành), trao đổi các **segment** bằng giao thức vận chuyển.
- Có hai loại dịch vụ giống tầng mạng: **hướng kết nối** và **không kết nối**.

**Vì sao cần cả tầng mạng lẫn tầng vận chuyển?** Tầng mạng do nhà mạng vận hành, người dùng không kiểm soát được; gói có thể mất, hỏng, trễ, sai thứ tự, router có thể sập. Tầng vận chuyển chạy **trên máy người dùng** nên có thể phát hiện mất gói và truyền lại, khôi phục sau khi mạng gián đoạn. Nó **cách ly ứng dụng khỏi công nghệ và khiếm khuyết của mạng**, cho ứng dụng một giao diện thống nhất.

| Tầng | Đơn vị dữ liệu |
|---|---|
| Vận chuyển | **Segment** |
| Mạng | **Packet** |
| Liên kết dữ liệu | **Frame** |

- **Transport service provider:** tầng 1 → 4. **Transport service user:** các tầng trên, chủ yếu là ứng dụng.

## 2. Primitive và Socket API

**Primitive dịch vụ vận chuyển:** LISTEN (chờ kết nối), CONNECT (chủ động kết nối), SEND, RECEIVE, DISCONNECT. Vòng đời kết nối: IDLE → ESTABLISHMENT PENDING → ESTABLISHED → DISCONNECT PENDING → IDLE. Chuyển trạng thái do **lời gọi của ứng dụng** hoặc **segment nhận từ phía kia**.

**Berkeley Sockets** (BSD 4.2, 1983; Windows có Winsock). Socket là **điểm cuối truyền thông**.

| Primitive | Ý nghĩa | Ai gọi |
|---|---|---|
| SOCKET | Tạo điểm cuối mới | Cả hai |
| BIND | Gắn địa chỉ cục bộ (IP, port) | Server |
| LISTEN | Sẵn sàng nhận kết nối, đặt hàng đợi | Server |
| ACCEPT | Chấp nhận (chờ) kết nối đến | Server |
| CONNECT | Chủ động kết nối | Client |
| SEND / RECEIVE | Gửi / nhận dữ liệu | Cả hai |
| CLOSE | Giải phóng kết nối | Cả hai |

> 🎬 **Hoạt họa:** Trình tự lời gọi socket giữa client và server (mở bản .html để xem)

> ⚠️ **Dễ nhầm:** LISTEN **không** chặn chờ và không nhận kết nối; nó chỉ báo sẵn sàng. **ACCEPT** mới là lời gọi chặn chờ kết nối đến. Client thường **không cần BIND** (hệ điều hành tự gán port tạm).

## 3. Định địa chỉ: TSAP và NSAP

- **NSAP** (Network Service Access Point): điểm truy cập dịch vụ mạng. Ví dụ: **địa chỉ IP**.
- **TSAP** (Transport Service Access Point): điểm truy cập dịch vụ vận chuyển. Ví dụ: **port**. Nhiều TSAP trên cùng host dùng chung một NSAP.
- **Làm sao client biết TSAP của dịch vụ?**
  - *Địa chỉ ổn định (well-known port):* ví dụ SMTP dùng TCP 25; UNIX ghi trong `/etc/services`.
  - *Portmapper:* dịch vụ đăng ký tên và TSAP với portmapper; client hỏi portmapper rồi mới kết nối. Portmapper **ánh xạ tên dịch vụ thành địa chỉ vận chuyển**.

| Tầng liên kết dữ liệu | Tầng vận chuyển |
|---|---|
| Truyền trên **một liên kết** | Truyền qua **toàn bộ mạng** |
| Hai đầu nối trực tiếp | Hai host cách nhau nhiều router |
| Đích xác định ngay trên link điểm–điểm | Cần **định địa chỉ đầu cuối tường minh** |
| Trễ, lỗi của một link | Gói có thể **mất, trễ lâu, sai thứ tự, trùng lặp** |
| Ít luồng | **Nhiều kết nối đồng thời** |

## 4. Thiết lập kết nối

**Vấn đề:** gói bị trễ và trùng lặp. Ví dụ chuyển tiền: gói yêu cầu bị kẹt trong mạng, client hết giờ và gửi lại; bản gửi lại đến trước và được thực hiện; sau đó gói cũ mới đến và có thể bị hiểu là **giao dịch mới**.

- *Giải pháp thô 1:* địa chỉ vận chuyển dùng một lần. Khó vì client không biết kết nối tới đâu.
- *Giải pháp thô 2:* mã định danh kết nối và lưu lịch sử kết nối đã kết thúc. Phải lưu rất lâu, mất khi host sập.
- **Hướng tiếp cận dùng thật:** **giới hạn thời gian sống của gói** (bằng cách hạn chế topo, **hop counter**, hoặc **timestamp**). Chọn khoảng **T** đủ dài để gói và mọi ACK của nó biến mất khỏi mạng.
- **Sequence number:** gắn số cho segment để phát hiện trùng; một số chỉ được tái sử dụng khi chắc chắn không còn bản cũ mang số đó.
- **ISN theo Tomlinson:** mỗi host có **đồng hồ tăng theo thời gian, vẫn chạy khi host sập**; ISN = k bit thấp của đồng hồ. Không gian số thứ tự phải đủ lớn để không quay vòng trong T.

**Three-way handshake:** A gửi CR(seq = x); B trả ACK(x) kèm đề xuất seq = y; A gửi ACK(y) (có thể kèm dữ liệu). B chỉ hoàn tất khi nhận được **xác nhận đúng số y mà B vừa chọn**.

| Tình huống | Diễn biến | Kết quả |
|---|---|---|
| (a) Bình thường | CR(x) → ACK(x), seq y → ACK(y) | Thiết lập |
| (b) CR cũ đến B | B trả ACK(x) đề xuất y; A không hề yêu cầu nên **từ chối (REJECT)** | Không thiết lập |
| (c) CR cũ và ACK cũ | B đề xuất y, nhưng ACK cũ xác nhận z ≠ y | B phát hiện, không thiết lập |

> 🎬 **Hoạt họa:** Bắt tay ba bước trong 3 tình huống (mở bản .html để xem)

> 🔑 Thông điệp cũ **không thể đoán trước** số y mới do B chọn, nên không thể giả làm xác nhận hợp lệ. Đó là lý do cần **3** bước chứ không phải 2.

## 5. Giải phóng kết nối

- **Bất đối xứng (asymmetric):** một bên ngắt là cả kết nối đóng ngay, như cúp điện thoại. Có thể **mất dữ liệu** đang trên đường (DATA 2 đến sau khi phía kia đã ngắt).
- **Đối xứng (symmetric):** mỗi chiều đóng **độc lập**; một bên ngừng gửi vẫn nhận tiếp được.
- **Bài toán hai đội quân:** qua kênh không tin cậy, **không có giao thức nào với số thông điệp hữu hạn** đảm bảo cả hai bên chắc chắn đồng thuận. Mỗi lần xác nhận lại cần một xác nhận cho chính nó.

**Giao thức thực tế: DR 3 bước kèm timer.** Host 1 gửi DR (Disconnection Request) và đặt timer; Host 2 trả DR và đặt timer; Host 1 gửi ACK rồi giải phóng; Host 2 nhận ACK thì giải phóng.

| Trường hợp | Xử lý |
|---|---|
| (b) ACK cuối bị mất | Host 2 hết timer thì **tự giải phóng** |
| (c) DR phản hồi bị mất | Host 1 hết timer thì **gửi lại DR** |
| (d) Mọi DR gửi lại đều mất | Sau N lần thử, Host 1 bỏ cuộc và giải phóng; Host 2 vẫn tưởng còn kết nối: **half-open connection** |

> 🎬 **Hoạt họa:** Giải phóng kết nối với DR và timer (4 tình huống) (mở bản .html để xem)

Cách tránh half-open: nếu không nhận segment nào trong một khoảng thời gian thì tự ngắt (cần gửi segment giả để giữ kết nối sống). **Kết luận:** tầng vận chuyển không tự biết ứng dụng đã gửi xong chưa, nên **ứng dụng phải tham gia** quyết định khi nào đóng.

## 6. Điều khiển lỗi, luồng, ghép kênh, phục hồi sự cố

- **Điều khiển lỗi:** checksum, sequence number, ACK, truyền lại, như tầng liên kết nhưng **đầu cuối đến đầu cuối**. **End-to-end argument:** kiểm tra đầu cuối là **thiết yếu** cho tính đúng; kiểm tra từng link chỉ giúp **hiệu năng**.
- **Điều khiển luồng:** sliding window và bộ đệm; bên nhận thông báo còn nhận được bao nhiêu (window), cửa sổ thay đổi theo bộ đệm trống.
  - **ACK** trả lời "đã nhận đến đâu". **Window** trả lời "được gửi thêm bao nhiêu". Hai việc tách riêng.
- **Multiplexing:** nhiều kết nối vận chuyển dùng chung một địa chỉ mạng; dùng port để giao đúng tiến trình. **Inverse multiplexing:** một kết nối dùng **nhiều đường mạng** để tăng băng thông hoặc tin cậy (ví dụ SCTP dùng nhiều giao diện).
- **Phục hồi khi server sập:**

| Chiến lược của server | Sập giữa chừng thì |
|---|---|
| Gửi ACK trước, ghi dữ liệu sau | Sập trước khi ghi → **mất dữ liệu** |
| Ghi dữ liệu trước, gửi ACK sau | Sập trước khi ACK → client gửi lại → **trùng lặp** |

> 🔑 ACK **không** có nghĩa là ứng dụng đã xử lý xong. Tầng vận chuyển **không thể tự đảm bảo** phục hồi hoàn toàn; tầng ứng dụng phải tham gia.

## 7. Điều khiển tắc nghẽn

- **Điều khiển luồng** bảo vệ **bên nhận**. **Điều khiển tắc nghẽn** bảo vệ **mạng ở giữa**. Bên nhận có bộ đệm lớn đến đâu, mạng giữa vẫn có thể nghẽn, nên bên gửi phải tôn trọng **cả hai giới hạn**.
- **Ba mục tiêu:** **Efficiency** (dùng tốt băng thông, tránh nghẽn nặng), **Fairness** (chia băng thông hợp lý giữa các luồng), **Convergence** (thích nghi nhanh khi mạng thay đổi).
- **Phản hồi tắc nghẽn:**
  - *Tường minh (explicit):* router báo trực tiếp. Ví dụ **ECN**, XCP.
  - *Ngầm định (implicit):* bên gửi tự suy ra từ **mất gói** hoặc **độ trễ tăng**.
  - Phản hồi có thể *chính xác* (cho biết tốc độ nên dùng) hoặc *không chính xác* (chỉ báo nên giảm).

## 8. UDP

- **Không kết nối**, header **8 byte**: Source port (16), Destination port (16), **Length** (header + dữ liệu, tối thiểu 8), **Checksum** (tùy chọn trong IPv4).
- Checksum tính trên **UDP header + dữ liệu + IP pseudoheader** (IP nguồn, IP đích, protocol = 17, length), giúp phát hiện gói **giao nhầm địa chỉ**, nhưng vi phạm phân tầng vì dùng thông tin tầng mạng.
- **UDP KHÔNG có:** điều khiển luồng, điều khiển tắc nghẽn, truyền lại. **UDP CÓ:** **phân kênh qua port** và **phát hiện lỗi qua checksum**. Về bản chất UDP là "IP + port".
- **Khi nào dùng:** client gửi yêu cầu ngắn, mong phản hồi ngắn; mất thì chờ timeout rồi gửi lại. Ứng dụng cần tự kiểm soát luồng gói, xử lý lỗi, thời điểm truyền.

**Ứng dụng tiêu biểu:**

- **DNS:** một gói UDP hỏi, một gói UDP trả lời; không thiết lập hay giải phóng kết nối.
- **RPC (Remote Procedure Call):** gọi thủ tục trên máy xa như gọi hàm cục bộ. Client gọi **client stub**, stub **đóng gói tham số (marshaling)**, hệ điều hành gửi đi, **server stub** **giải đóng gói (unmarshaling)** và gọi thủ tục thật, kết quả đi ngược lại. Khó khăn: **con trỏ** vô nghĩa ở máy khác, không biết kích thước hoặc kiểu tham số linh hoạt, **biến toàn cục** không chia sẻ được. Trên UDP, RPC phải tự thêm timeout và gửi lại, **request ID**, ghép thông điệp lớn. RPC là **cơ chế lập trình**, chạy được trên UDP **hoặc** TCP. **gRPC** dùng **HTTP/2 trên TCP**.
- **RTP (Real-time Transport Protocol):** cho thoại và video; gói đến muộn thì vô giá trị nên không truyền lại. RTP chạy **trong user space trên UDP** ("giao thức vận chuyển cài ở tầng ứng dụng"), bổ sung **sequence number** (phát hiện mất), **timestamp** (phát đúng lúc), nhận diện luồng; **RTCP** phản hồi chất lượng; **jitter buffer** làm phẳng độ trễ.

> 🎬 **Hoạt họa:** RPC: lời gọi hàm đi qua client stub và server stub (mở bản .html để xem)

## 9. TCP: dịch vụ và header

- TCP cung cấp **luồng byte tin cậy, đúng thứ tự, không trùng lặp** từ đầu cuối đến đầu cuối, trên một liên mạng không tin cậy. Có truyền lại, điều khiển luồng, điều khiển tắc nghẽn. Đặc tả gốc RFC 793 (1981).
- Kết nối xác định bởi **cặp socket** ở hai đầu: (giao thức, IP nguồn, port nguồn, IP đích, port đích). **Một socket có thể phục vụ nhiều kết nối** cùng lúc.
- Đặc điểm: **hướng kết nối**, **full-duplex**, **point-to-point** (không multicast, không broadcast), **byte stream** chứ không phải message stream (ranh giới các lần ghi **không được bảo toàn**).
- **MTU:** kích thước IP packet lớn nhất qua một link không cần phân mảnh. **MSS:** dữ liệu TCP lớn nhất trong một segment. Ethernet: MTU 1500 → **MSS = 1500 − 20 (IP) − 20 (TCP) = 1460**.

```
 0       4      8                16                              31
+-------+------+----------------+--------------------------------+
|       Source port (16)        |     Destination port (16)      |
+-------------------------------+--------------------------------+
|                    Sequence number (32)                        |
+----------------------------------------------------------------+
|                Acknowledgement number (32)                     |
+-------+------+----------------+--------------------------------+
| Hlen  |unused|C E U A P R S F |        Window size (16)        |
|  (4)  | (4)  |W C R C S S Y I |                                |
|       |      |R E G K H T N N |                                |
+-------+------+----------------+--------------------------------+
|        Checksum (16)          |      Urgent pointer (16)       |
+-------------------------------+--------------------------------+
|            Options (0–40 byte), đệm đủ bội 32 bit              |
+----------------------------------------------------------------+
```

- Header **tối thiểu 20 byte** (UDP 8 byte), tối đa 60 byte. **Header length** đếm theo **từ 4 byte**.
- **Sequence number:** vị trí **byte đầu tiên** của segment trong luồng byte.
- **Acknowledgement number:** **ACK tích lũy**, là số thứ tự của **byte tiếp theo mong đợi**, không phải byte cuối đã nhận. Không vượt qua chỗ bị mất.

```
Segment 1000–1099, 1100–1199, 1200–1299 đều đến  → ACK = 1100, 1200, 1300
Segment 1100–1199 bị mất, 1200–1299 đến          → ACK vẫn = 1100
```

> 🎬 **Hoạt họa:** ACK tích lũy và SACK khi một segment bị mất (mở bản .html để xem)

**8 cờ:**

| Cờ | Ý nghĩa |
|---|---|
| CWR | Bên gửi báo đã giảm cửa sổ tắc nghẽn |
| ECE | ECN-Echo: báo bên gửi giảm tốc (có tắc nghẽn) |
| URG | Trường Urgent pointer có hiệu lực |
| ACK | Acknowledgement number hợp lệ (gần như mọi segment trừ SYN đầu) |
| PSH | Đề nghị bên nhận **đẩy dữ liệu lên ứng dụng ngay**, không chờ đầy buffer. Không đảm bảo gửi ngay |
| RST | Hủy kết nối đột ngột (lỗi, host sập, từ chối kết nối tới port không có ai nghe) |
| SYN | Thiết lập kết nối: SYN=1, ACK=0 là yêu cầu; SYN=1, ACK=1 là chấp nhận |
| FIN | Bên này hết dữ liệu để gửi; vẫn **nhận tiếp** được |

- **Window size (16 bit):** số byte được phép gửi, **bắt đầu từ byte Acknowledgement number**. Tối đa 65 535 byte.
- **Checksum:** trên header, dữ liệu và pseudoheader (protocol = 6). **Bắt buộc** (khác UDP).
- **Options (tối đa 40 byte):** **MSS**; **Window scale** (dịch trái window tối đa 14 bit → cửa sổ tới 2^30 byte); **Timestamp** (đo RTT); **SACK** (báo các khoảng đã nhận ngoài phần liên tục).

```
Vì sao cần Window scale: 100 Mbps × RTT 100 ms = 10 Mbit = 1,25 MB phải "đang bay"
nhưng window 16 bit chỉ tới ~64 KB → thông lượng tối đa ≈ 64 KB / 0,1 s ≈ 5,2 Mbps
SACK: nhận 1000–1099, mất 1100–1199, nhận 1200–1399 → ACK = 1100, SACK = [1200, 1400)
```

## 10. TCP: thiết lập và giải phóng kết nối

**Thiết lập (three-way handshake):**

```
Client                                  Server (LISTEN, ACCEPT)
  | SYN, seq = x                           |
  |--------------------------------------->|
  |          SYN + ACK, seq = y, ack = x+1 |
  |<---------------------------------------|
  | ACK, seq = x+1, ack = y+1              |
  |--------------------------------------->|   ESTABLISHED
```

> 🎬 **Hoạt họa:** Bắt tay ba bước TCP với số SEQ/ACK cụ thể (mở bản .html để xem)

- **SYN tiêu thụ 1 số thứ tự**, nên ACK cho SYN là SEQ + 1. FIN cũng tiêu thụ 1 số thứ tự.
- Không có tiến trình nghe ở port đích thì server trả **RST**.
- **SYN flood:** kẻ tấn công gửi nhiều SYN mà không hoàn tất, làm server giữ trạng thái nửa vời đến cạn tài nguyên. **SYN cookies:** server mã hóa thông tin kết nối vào chính số y, **không lưu trạng thái** cho tới khi nhận ACK cuối.

**Giải phóng (half-close):** TCP full-duplex nên mỗi chiều đóng riêng bằng **FIN**, phía kia **ACK**. Thường cần **4 segment** (FIN → ACK → FIN → ACK); có thể gộp ACK + FIN thành **3**; hai phía có thể FIN đồng thời. Bên đóng sau cùng chờ **TIME_WAIT** (2 × thời gian sống tối đa của gói) để gói cũ biến mất và ACK cuối được gửi lại nếu cần.

> 🎬 **Hoạt họa:** Đóng kết nối TCP: FIN, ACK và half-close (mở bản .html để xem)

> ⚠️ **FIN** là kết thúc **có kiểm soát** (đóng một chiều, vẫn nhận được). **RST** là hủy **đột ngột** cả hai chiều.

## 11. So sánh UDP và TCP

| | UDP | TCP |
|---|---|---|
| Kết nối | Không | Có (3-way handshake) |
| Header | 8 byte | 20–60 byte |
| Đơn vị | Datagram (giữ ranh giới thông điệp) | Byte stream (không giữ ranh giới) |
| Tin cậy, đúng thứ tự | Không | Có (seq, ACK, truyền lại) |
| Điều khiển luồng / tắc nghẽn | Không | Có (window / cwnd) |
| Checksum | Tùy chọn (IPv4) | Bắt buộc |
| Multicast, broadcast | Được | Không (point-to-point) |
| Ví dụ | DNS, RTP, game online, QUIC | HTTP/1.1, HTTP/2, SSH, gRPC, SMTP |

Không giao thức nào tốt hơn trong mọi trường hợp: chọn theo nhu cầu về độ tin cậy, độ trễ và mức kiểm soát.

## 12. 🔸 Đọc thêm: máy trạng thái, timer và điều khiển tắc nghẽn TCP

> 🔸 Slide chỉ liệt kê các mục này là "đọc thêm" (giáo trình 6.5.7–6.5.11). Nên nắm ý chính vì dễ ra câu hỏi khái niệm.

**Máy trạng thái TCP (rút gọn):**

```
Client: CLOSED → SYN_SENT → ESTABLISHED → FIN_WAIT_1 → FIN_WAIT_2 → TIME_WAIT → CLOSED
Server: CLOSED → LISTEN → SYN_RCVD → ESTABLISHED → CLOSE_WAIT → LAST_ACK → CLOSED
```

**Timer truyền lại (RTO):** RTT thay đổi liên tục nên RTO phải thích nghi.

- SRTT = α·SRTT + (1 − α)·R với α = 7/8.
- RTTVAR = β·RTTVAR + (1 − β)·|SRTT − R| với β = 3/4.
- **RTO = SRTT + 4 × RTTVAR** (Jacobson).
- **Thuật toán Karn:** không lấy mẫu RTT của segment đã truyền lại (không biết ACK thuộc lần gửi nào), và **nhân đôi RTO** sau mỗi lần timeout.
- Các timer khác: persistence timer (chống bế tắc khi window = 0), keepalive, TIME_WAIT.

**Điều khiển tắc nghẽn:** bên gửi giữ **congestion window (cwnd)**. Lượng được gửi = **min(cwnd, window của bên nhận)**.

- **Slow start:** bắt đầu cwnd = 1 MSS (thực tế vài MSS), mỗi ACK tăng 1 MSS → **cwnd gấp đôi mỗi RTT** (tăng theo hàm mũ, "slow" chỉ vì bắt đầu nhỏ) cho tới **ngưỡng ssthresh**.
- **Congestion avoidance (AIMD):** qua ngưỡng thì **tăng cộng** khoảng 1 MSS mỗi RTT; gặp tắc nghẽn thì **giảm nhân** (chia đôi). AIMD hội tụ về điểm vừa hiệu quả vừa công bằng.
- **Timeout:** ssthresh = cwnd/2, **cwnd về 1 MSS**, slow start lại (TCP Tahoe).
- **3 ACK trùng (duplicate ACK):** **fast retransmit** gói bị mất ngay, không đợi timeout; **fast recovery** (TCP Reno): ssthresh = cwnd/2, cwnd = ssthresh, tiếp tục AIMD.
- **TCP CUBIC** (mặc định của Linux): cwnd tăng theo hàm bậc ba của thời gian kể từ lần mất gói cuối, khai thác tốt đường truyền băng thông lớn, RTT dài.

```
Ví dụ: MSS = 1 KB, ssthresh = 16 KB, bắt đầu slow start
RTT:   1   2   3   4    5    6    7   (timeout ở cuối RTT 7)
cwnd:  1   2   4   8   16   17   18   → ssthresh = 9, cwnd = 1, slow start lại
```

> 🎬 **Hoạt họa:** Slow start (tăng 2^n) rồi AIMD: cwnd theo từng RTT (mở bản .html để xem)

---

## Bài tập vận dụng

> 18 câu trắc nghiệm **chọn nhiều đáp án**, mỗi câu 8 lựa chọn, có thể đúng từ 1 đến 6 lựa chọn. Làm và chấm tự động trong file .html (nút **Nộp bài**). Đáp án ở phần gập bên dưới mỗi câu.

### Câu 1 · V-01
*Vai trò tầng vận chuyển*

Những phát biểu nào ĐÚNG về vai trò của tầng vận chuyển?

- [ ] **A.** Tầng vận chuyển cung cấp truyền dữ liệu giữa hai tiến trình (process-to-process)
- [ ] **B.** Tầng vận chuyển chạy chủ yếu trên các router của nhà mạng
- [ ] **C.** Tầng vận chuyển có thể cung cấp dịch vụ tin cậy hơn dịch vụ của tầng mạng bên dưới
- [ ] **D.** Tầng vận chuyển cách ly ứng dụng khỏi công nghệ và khiếm khuyết của mạng bên dưới
- [ ] **E.** Đơn vị dữ liệu của tầng vận chuyển là packet
- [ ] **F.** Vì tầng mạng đã có dịch vụ hướng kết nối nên tầng vận chuyển chỉ có dịch vụ không kết nối
- [ ] **G.** Tầng ứng dụng là transport service user, còn tầng 1 tới 4 là transport service provider
- [ ] **H.** Lý do cần tầng vận chuyển là tầng mạng không có cơ chế định địa chỉ

<details><summary>Đáp án</summary>

**Đúng: A, C, D, G**

- ✅ **A.** Tầng mạng chỉ đưa gói tới đúng host.
- ❌ **B.** Nó chạy trên máy đầu cuối; router thường chỉ xử lý tới tầng mạng.
- ✅ **C.** Phát hiện mất gói và truyền lại ở đầu cuối.
- ✅ **D.** Ứng dụng dùng một giao diện thống nhất trên nhiều loại mạng.
- ❌ **E.** Bẫy thuật ngữ: vận chuyển là segment, mạng là packet, liên kết là frame.
- ❌ **F.** Tầng vận chuyển cũng có cả hai loại dịch vụ.
- ✅ **G.** Theo slide ranh giới bên cung cấp và bên dùng dịch vụ.
- ❌ **H.** Tầng mạng có địa chỉ IP; lý do là người dùng không kiểm soát được tầng mạng và cần phân biệt tiến trình.

</details>

### Câu 2 · V-02
*Socket API*

Server TCP dùng Berkeley socket. Những phát biểu nào ĐÚNG?

- [ ] **A.** Server gọi lần lượt SOCKET, BIND, LISTEN rồi ACCEPT
- [ ] **B.** LISTEN là lời gọi chặn cho tới khi có client kết nối đến
- [ ] **C.** ACCEPT chặn cho tới khi có một yêu cầu kết nối đến
- [ ] **D.** Client bắt buộc phải gọi BIND trước CONNECT
- [ ] **E.** CONNECT là lời gọi phía client để chủ động thiết lập kết nối
- [ ] **F.** BIND dùng để gắn địa chỉ IP và port của máy đích
- [ ] **G.** Một socket là một điểm cuối truyền thông (communication endpoint)
- [ ] **H.** Socket API chỉ có trên UNIX, Windows không có giao diện tương ứng

<details><summary>Đáp án</summary>

**Đúng: A, C, E, G**

- ✅ **A.** Đây là trình tự chuẩn phía server.
- ❌ **B.** Bẫy: LISTEN chỉ báo sẵn sàng và tạo hàng đợi; ACCEPT mới chặn chờ.
- ✅ **C.** ACCEPT trả về socket mới cho kết nối đó.
- ❌ **D.** Client thường để hệ điều hành tự gán port tạm.
- ✅ **E.** Tương ứng primitive CONNECT.
- ❌ **F.** BIND gắn địa chỉ cục bộ cho socket của chính mình.
- ✅ **G.** Định nghĩa trong slide.
- ❌ **H.** Windows có Winsock.

</details>

### Câu 3 · V-03
*TSAP, NSAP, port*

Những phát biểu nào ĐÚNG về định địa chỉ ở tầng vận chuyển?

- [ ] **A.** Trong Internet, địa chỉ IP là ví dụ của NSAP, còn port là ví dụ của TSAP
- [ ] **B.** Port là ví dụ của NSAP vì nó xác định máy đích
- [ ] **C.** Nhiều TSAP trên cùng một host có thể dùng chung một NSAP
- [ ] **D.** Portmapper ánh xạ tên dịch vụ thành địa chỉ vận chuyển (TSAP)
- [ ] **E.** Portmapper ánh xạ tên miền thành địa chỉ IP
- [ ] **F.** SMTP dùng port TCP 25 là ví dụ của địa chỉ ổn định (well-known port)
- [ ] **G.** Ở tầng vận chuyển, hai đầu luôn nối trực tiếp với nhau giống tầng liên kết
- [ ] **H.** Gói ở tầng vận chuyển không bao giờ đến sai thứ tự vì tầng mạng đã sắp xếp lại

<details><summary>Đáp án</summary>

**Đúng: A, C, D, F**

- ✅ **A.** Đúng theo slide.
- ❌ **B.** Port xác định điểm cuối vận chuyển (tiến trình), không phải máy.
- ✅ **C.** Một IP, nhiều port.
- ✅ **D.** Dịch vụ đăng ký, client hỏi portmapper trước khi kết nối.
- ❌ **E.** Đó là việc của DNS.
- ✅ **F.** UNIX ghi các port này trong /etc/services.
- ❌ **G.** Hai host có thể cách nhau nhiều router.
- ❌ **H.** Tầng mạng có thể làm gói mất, trễ, sai thứ tự hoặc trùng lặp.

</details>

### Câu 4 · V-04
*Bắt tay ba bước*

Những phát biểu nào ĐÚNG về thiết lập kết nối và bắt tay ba bước?

- [ ] **A.** Bắt tay ba bước giúp B không nhận nhầm một CONNECTION REQUEST cũ thành yêu cầu mới
- [ ] **B.** B chỉ hoàn tất kết nối khi nhận được xác nhận đúng số thứ tự y mà B vừa đề xuất
- [ ] **C.** Khi CR cũ và ACK cũ cùng đến, B vẫn thiết lập kết nối vì đã nhận đủ hai thông điệp
- [ ] **D.** Bắt tay hai bước là đủ nếu mạng không làm mất gói
- [ ] **E.** Theo Tomlinson, ISN lấy từ k bit thấp của một đồng hồ vẫn chạy kể cả khi host sập
- [ ] **F.** ISN theo Tomlinson luôn bắt đầu từ 0 cho mọi kết nối
- [ ] **G.** Giới hạn thời gian sống của gói có thể làm bằng hop counter hoặc timestamp
- [ ] **H.** Giải pháp lưu lịch sử mọi kết nối đã kết thúc vẫn hoạt động tốt sau khi host sập

<details><summary>Đáp án</summary>

**Đúng: A, B, E, G**

- ✅ **A.** Vì A sẽ từ chối khi B hỏi lại về một yêu cầu A không gửi.
- ✅ **B.** Thông điệp cũ không thể biết trước y.
- ❌ **C.** ACK cũ xác nhận z ≠ y nên B phát hiện và không thiết lập.
- ❌ **D.** Vấn đề là gói trễ và trùng lặp, không chỉ mất gói.
- ✅ **E.** Nhờ vậy không cần lưu lịch sử số thứ tự trước khi sập.
- ❌ **F.** Nếu luôn từ 0 thì segment của kết nối cũ dễ bị nhầm.
- ✅ **G.** Cùng với cách hạn chế topo mạng.
- ❌ **H.** Lịch sử mất khi host sập; đây là hạn chế của giải pháp này.

</details>

### Câu 5 · V-05
*Giải phóng kết nối*

Những phát biểu nào ĐÚNG về giải phóng kết nối?

- [ ] **A.** Giải phóng bất đối xứng có thể làm mất dữ liệu đang trên đường
- [ ] **B.** Bài toán hai đội quân cho thấy không có giao thức với số thông điệp hữu hạn bảo đảm đồng thuận tuyệt đối qua kênh không tin cậy
- [ ] **C.** Bắt tay ba bước khi giải phóng giải quyết triệt để bài toán hai đội quân
- [ ] **D.** Nếu ACK cuối bị mất, Host 2 tự giải phóng khi timer hết hạn
- [ ] **E.** Nếu DR phản hồi bị mất, Host 2 gửi lại DR khi timer hết hạn
- [ ] **F.** Half-open connection là khi một bên đã giải phóng nhưng bên kia vẫn nghĩ kết nối còn sống
- [ ] **G.** Giải phóng đối xứng nghĩa là cả hai chiều luôn đóng cùng một lúc
- [ ] **H.** Ứng dụng cần tham gia quyết định thời điểm kết thúc truyền dữ liệu

<details><summary>Đáp án</summary>

**Đúng: A, B, D, F, H**

- ✅ **A.** Phía kia ngắt trước khi DATA 2 đến.
- ✅ **B.** Mỗi xác nhận lại cần xác nhận của chính nó.
- ❌ **C.** Nó chỉ dùng timer để chấp nhận rủi ro, không giải quyết triệt để.
- ✅ **D.** Trường hợp (b).
- ❌ **E.** Trường hợp (c): Host 1 (bên chưa nhận DR phản hồi) gửi lại DR.
- ✅ **F.** Xảy ra khi mọi DR gửi lại đều mất.
- ❌ **G.** Đối xứng nghĩa là mỗi chiều đóng độc lập.
- ✅ **H.** Tầng vận chuyển không tự biết ứng dụng đã gửi xong chưa.

</details>

### Câu 6 · V-06
*Lỗi, luồng, ghép kênh, sự cố*

Những phát biểu nào ĐÚNG?

- [ ] **A.** Theo end-to-end argument, kiểm tra đầu cuối là thiết yếu, còn kiểm tra từng link chủ yếu giúp hiệu năng
- [ ] **B.** Tầng liên kết đã kiểm tra lỗi từng link nên tầng vận chuyển không cần kiểm tra lỗi
- [ ] **C.** ACK cho biết đã nhận tới đâu, còn window cho biết được gửi thêm bao nhiêu
- [ ] **D.** Inverse multiplexing là nhiều kết nối vận chuyển dùng chung một địa chỉ mạng
- [ ] **E.** SCTP có thể dùng nhiều giao diện mạng cho một kết nối (inverse multiplexing)
- [ ] **F.** Nếu server ghi dữ liệu trước rồi mới ACK, sập ở giữa có thể gây trùng lặp
- [ ] **G.** Nếu server gửi ACK trước rồi mới ghi, sập ở giữa có thể gây trùng lặp
- [ ] **H.** Nhận được ACK nghĩa là ứng dụng phía bên kia đã xử lý xong dữ liệu

<details><summary>Đáp án</summary>

**Đúng: A, C, E, F**

- ✅ **A.** Đúng theo slide.
- ❌ **B.** Lỗi có thể xảy ra trong router hoặc không bị tầng dưới phát hiện.
- ✅ **C.** Hai câu hỏi khác nhau nên là hai trường khác nhau.
- ❌ **D.** Đó là multiplexing; inverse là một kết nối dùng nhiều đường.
- ✅ **E.** Tăng băng thông hoặc độ tin cậy.
- ✅ **F.** Client không nhận ACK nên gửi lại dữ liệu đã ghi.
- ❌ **G.** Trường hợp này gây mất dữ liệu.
- ❌ **H.** ACK chỉ nói tầng vận chuyển đã nhận; ứng dụng có thể chưa xử lý.

</details>

### Câu 7 · V-07
*Tắc nghẽn*

Những phát biểu nào ĐÚNG về điều khiển tắc nghẽn?

- [ ] **A.** Điều khiển luồng bảo vệ bên nhận, điều khiển tắc nghẽn bảo vệ mạng ở giữa
- [ ] **B.** Nếu bên nhận có bộ đệm rất lớn thì bên gửi không cần điều khiển tắc nghẽn
- [ ] **C.** Ba mục tiêu của điều khiển tắc nghẽn là hiệu quả, công bằng và hội tụ
- [ ] **D.** ECN là ví dụ của phản hồi tắc nghẽn tường minh (explicit)
- [ ] **E.** Mất gói là ví dụ của phản hồi tường minh vì router chủ động bỏ gói
- [ ] **F.** Độ trễ tăng có thể được dùng làm tín hiệu ngầm định về tắc nghẽn
- [ ] **G.** Fairness nghĩa là mọi luồng luôn nhận băng thông bằng nhau tuyệt đối dù nhu cầu khác nhau
- [ ] **H.** Convergence nghĩa là dùng hết 100% băng thông mọi lúc

<details><summary>Đáp án</summary>

**Đúng: A, C, D, F**

- ✅ **A.** Hai giới hạn khác nhau.
- ❌ **B.** Mạng trung gian vẫn có thể không chịu nổi.
- ✅ **C.** Efficiency, fairness, convergence.
- ✅ **D.** Router đánh dấu trực tiếp vào gói.
- ❌ **E.** Bên gửi tự suy ra từ mất gói nên đó là phản hồi ngầm định.
- ✅ **F.** Hàng đợi ở router dài ra thì trễ tăng.
- ❌ **G.** Fairness là phân bổ hợp lý, không bắt buộc bằng nhau tuyệt đối.
- ❌ **H.** Convergence là thích nghi nhanh khi trạng thái mạng thay đổi.

</details>

### Câu 8 · V-08
*UDP*

Những phát biểu nào ĐÚNG về UDP?

- [ ] **A.** Header UDP dài 8 byte
- [ ] **B.** Trường UDP length tính cả header và dữ liệu, nhỏ nhất là 8
- [ ] **C.** Trường UDP length chỉ tính phần dữ liệu
- [ ] **D.** Checksum UDP được tính trên header, dữ liệu và IP pseudoheader
- [ ] **E.** UDP tự truyền lại datagram bị lỗi
- [ ] **F.** UDP cung cấp phân kênh tới tiến trình qua port
- [ ] **G.** UDP có điều khiển luồng nhưng không có điều khiển tắc nghẽn
- [ ] **H.** Checksum UDP là bắt buộc giống TCP

<details><summary>Đáp án</summary>

**Đúng: A, B, D, F**

- ✅ **A.** Gồm 4 trường 16 bit.
- ✅ **B.** Datagram rỗng vẫn có 8 byte header.
- ❌ **C.** Bẫy: nó gồm cả header.
- ✅ **D.** Giúp phát hiện gói giao nhầm địa chỉ.
- ❌ **E.** UDP không truyền lại; ứng dụng phải tự lo.
- ✅ **F.** Một trong hai chức năng UDP thêm vào IP.
- ❌ **G.** UDP không có cả hai.
- ❌ **H.** Trong IPv4, checksum UDP là tùy chọn.

</details>

### Câu 9 · V-09
*Ứng dụng của UDP: DNS, RPC, RTP*

Những phát biểu nào ĐÚNG?

- [ ] **A.** Truy vấn DNS thông thường chỉ cần 2 thông điệp UDP: một hỏi, một trả lời
- [ ] **B.** Marshaling là việc client stub đóng gói tham số thành thông điệp
- [ ] **C.** RPC là một giao thức tầng vận chuyển giống UDP
- [ ] **D.** Truyền con trỏ qua RPC khó vì địa chỉ bộ nhớ ở client không có ý nghĩa ở server
- [ ] **E.** gRPC chạy trên UDP để giảm độ trễ
- [ ] **F.** RTP thêm sequence number và timestamp lên trên UDP
- [ ] **G.** RTP tự truyền lại gói bị mất để đảm bảo chất lượng âm thanh
- [ ] **H.** RTCP là phiên bản RTP dùng TCP

<details><summary>Đáp án</summary>

**Đúng: A, B, D, F**

- ✅ **A.** Không có thiết lập và giải phóng kết nối.
- ✅ **B.** Server stub làm ngược lại (unmarshaling).
- ❌ **C.** RPC là cơ chế lập trình, có thể chạy trên UDP hoặc TCP.
- ✅ **D.** Hai máy có không gian địa chỉ riêng.
- ❌ **E.** gRPC dùng HTTP/2 trên TCP.
- ✅ **F.** Phát hiện mất gói và phát đúng thời điểm.
- ❌ **G.** Gói đến muộn vô giá trị; RTP không truyền lại.
- ❌ **H.** RTCP cung cấp phản hồi về chất lượng mạng.

</details>

### Câu 10 · V-10
*Dịch vụ TCP*

Những phát biểu nào ĐÚNG về mô hình dịch vụ TCP?

- [ ] **A.** TCP là full-duplex: hai phía gửi và nhận đồng thời
- [ ] **B.** TCP hỗ trợ multicast cho ứng dụng truyền hình trực tuyến
- [ ] **C.** Ứng dụng ghi 4 lần mỗi lần 512 byte, bên nhận có thể đọc được 2048 byte trong một lần
- [ ] **D.** Bên nhận TCP luôn đọc đúng từng khối như bên gửi đã ghi
- [ ] **E.** Một kết nối TCP được xác định bởi cặp socket ở hai đầu
- [ ] **F.** Một socket server (ví dụ cổng 80) có thể phục vụ nhiều kết nối cùng lúc
- [ ] **G.** TCP dùng số hiệu mạch ảo để định danh kết nối
- [ ] **H.** MSS là kích thước tối đa của cả IP packet

<details><summary>Đáp án</summary>

**Đúng: A, C, E, F**

- ✅ **A.** Một kết nối có hai chiều dữ liệu.
- ❌ **B.** TCP chỉ point-to-point.
- ✅ **C.** TCP là byte stream, không giữ ranh giới thông điệp.
- ❌ **D.** Bẫy: đó là message stream; TCP không đảm bảo điều này.
- ✅ **E.** (IP nguồn, port nguồn, IP đích, port đích) cùng giao thức.
- ✅ **F.** Mỗi kết nối phân biệt bởi socket phía client.
- ❌ **G.** TCP không dùng VC ID; chỉ dùng cặp socket.
- ❌ **H.** Đó là MTU; MSS là phần dữ liệu TCP trong segment.

</details>

### Câu 11 · V-11
*MTU, MSS, header*

Một link Ethernet có MTU 1500 byte, IPv4 và TCP không dùng option. Những phát biểu nào ĐÚNG?

- [ ] **A.** MSS là 1460 byte
- [ ] **B.** MSS là 1480 byte
- [ ] **C.** Header TCP tối thiểu 20 byte, tối đa 60 byte
- [ ] **D.** Header length = 8 nghĩa là header TCP dài 32 byte (có 12 byte option)
- [ ] **E.** Header length = 8 nghĩa là header TCP dài 8 byte giống UDP
- [ ] **F.** Gửi 1 MB dữ liệu qua link này cần đúng 1 000 000 / 1500 segment
- [ ] **G.** Một datagram UDP trên link này chở được tối đa 1472 byte dữ liệu mà không phân mảnh
- [ ] **H.** MSS bắt buộc bằng nhau ở hai chiều và không thương lượng được

<details><summary>Đáp án</summary>

**Đúng: A, C, D, G**

- ✅ **A.** 1500 − 20 (IP) − 20 (TCP).
- ❌ **B.** Bẫy: chỉ trừ IP header, quên trừ TCP header.
- ✅ **C.** Options tối đa 40 byte.
- ✅ **D.** 8 × 4 = 32.
- ❌ **E.** Header length đếm theo từ 4 byte.
- ❌ **F.** Mỗi segment chỉ chở 1460 byte dữ liệu.
- ✅ **G.** 1500 − 20 (IP) − 8 (UDP).
- ❌ **H.** MSS được báo trong option khi bắt tay; mỗi bên báo giá trị của mình.

</details>

### Câu 12 · V-12
*Sequence và Acknowledgement number*

Bên gửi phát 4 segment, mỗi segment 100 byte, bắt đầu từ SEQ = 5000. Segment thứ 2 bị mất, các segment khác đến. Những phát biểu nào ĐÚNG?

- [ ] **A.** Segment thứ 3 có SEQ = 5200
- [ ] **B.** Sau khi nhận segment 1, bên nhận gửi ACK = 5100
- [ ] **C.** Sau khi nhận segment 1, bên nhận gửi ACK = 5099
- [ ] **D.** Sau khi nhận segment 3 và 4, ACK vẫn là 5100
- [ ] **E.** Sau khi nhận segment 4, ACK = 5400
- [ ] **F.** Với SACK, bên nhận có thể báo đã có khoảng [5200, 5400)
- [ ] **G.** Khi segment 2 được truyền lại và đến nơi, ACK mới là 5200
- [ ] **H.** SACK thay thế hoàn toàn trường Acknowledgement number

<details><summary>Đáp án</summary>

**Đúng: A, B, D, F**

- ✅ **A.** 5000, 5100, 5200, 5300.
- ✅ **B.** ACK là byte tiếp theo mong đợi.
- ❌ **C.** Bẫy: ACK không phải số byte cuối đã nhận.
- ✅ **D.** ACK tích lũy không vượt qua chỗ bị mất.
- ❌ **E.** Còn thiếu 5100–5199 nên ACK chưa thể nhảy qua.
- ✅ **F.** Bên gửi chỉ cần truyền lại 5100–5199.
- ❌ **G.** Lúc đó bên nhận có đủ 5000–5399 nên ACK = 5400.
- ❌ **H.** SACK là option bổ sung, ACK tích lũy vẫn được dùng.

</details>

### Câu 13 · V-13
*Cờ TCP*

Những phát biểu nào ĐÚNG về các cờ TCP?

- [ ] **A.** SYN = 1, ACK = 0 là yêu cầu kết nối
- [ ] **B.** SYN = 1, ACK = 1 là chấp nhận kết nối
- [ ] **C.** PSH bảo đảm segment được gửi đi ngay lập tức trên mạng
- [ ] **D.** RST dùng để hủy kết nối đột ngột, ví dụ khi kết nối tới port không có tiến trình lắng nghe
- [ ] **E.** Sau khi gửi FIN, một bên không thể nhận thêm dữ liệu nào nữa
- [ ] **F.** ECE được dùng để báo bên gửi giảm tốc vì có tắc nghẽn
- [ ] **G.** CWR là cờ bên nhận bật để yêu cầu bên gửi giảm cửa sổ
- [ ] **H.** Cờ ACK chỉ được bật ở segment cuối của bắt tay ba bước

<details><summary>Đáp án</summary>

**Đúng: A, B, D, F**

- ✅ **A.** Segment đầu tiên của bắt tay.
- ✅ **B.** Segment thứ hai.
- ❌ **C.** PSH đề nghị bên nhận đẩy dữ liệu lên ứng dụng ngay, không đảm bảo gửi ngay.
- ✅ **D.** Server trả RST để từ chối.
- ❌ **E.** Bẫy: FIN chỉ đóng chiều gửi; vẫn nhận được (half-close).
- ✅ **F.** Gắn với ECN.
- ❌ **G.** CWR do bên gửi bật để báo đã giảm cửa sổ.
- ❌ **H.** ACK bật ở gần như mọi segment sau segment SYN đầu tiên.

</details>

### Câu 14 · V-14
*Window, window scale, thông lượng*

Những phát biểu nào ĐÚNG về trường window và thông lượng TCP?

- [ ] **A.** Window size cho biết số byte được gửi tính từ byte có số bằng Acknowledgement number
- [ ] **B.** Không có window scale, cửa sổ tối đa khoảng 64 KB vì trường window 16 bit
- [ ] **C.** Với RTT 100 ms và cửa sổ 64 KB, thông lượng tối đa xấp xỉ 5,2 Mbps
- [ ] **D.** Với cửa sổ 64 KB, thông lượng tối đa không phụ thuộc RTT
- [ ] **E.** Window scale cho phép dịch trái giá trị window tối đa 14 bit, cửa sổ đạt tới khoảng 2^30 byte
- [ ] **F.** Window scale tăng độ dài trường window trong header lên 32 bit
- [ ] **G.** Khi ACK không đổi thì window cũng không thể đổi
- [ ] **H.** Đường 100 Mbps, RTT 100 ms chỉ cần cửa sổ 125 KB để dùng hết băng thông

<details><summary>Đáp án</summary>

**Đúng: A, B, C, E**

- ✅ **A.** Theo định nghĩa trong slide.
- ✅ **B.** 2^16 − 1 = 65 535 byte.
- ✅ **C.** 65 535 × 8 / 0,1 ≈ 5,24 Mbps.
- ❌ **D.** Thông lượng ≈ window / RTT.
- ✅ **E.** Thương lượng khi bắt tay.
- ❌ **F.** Trường vẫn 16 bit, chỉ thêm hệ số dịch qua option.
- ❌ **G.** Bộ đệm trống thay đổi nên window đổi dù ACK giữ nguyên.
- ❌ **H.** Cần 100 Mbps × 0,1 s = 10 Mbit = 1,25 MB.

</details>

### Câu 15 · V-15
*Thiết lập kết nối TCP*

Client gửi SYN với seq = 1000, server trả SYN+ACK với seq = 7000. Những phát biểu nào ĐÚNG?

- [ ] **A.** SYN+ACK của server có ack = 1001
- [ ] **B.** SYN+ACK của server có ack = 1000
- [ ] **C.** ACK cuối của client có ack = 7001
- [ ] **D.** Byte dữ liệu đầu tiên client gửi có số thứ tự 1001
- [ ] **E.** Byte dữ liệu đầu tiên client gửi có số thứ tự 1000
- [ ] **F.** SYN flood khai thác việc server giữ trạng thái cho các kết nối chưa bắt tay xong
- [ ] **G.** SYN cookies chống SYN flood bằng cách lưu thêm trạng thái cho mỗi SYN
- [ ] **H.** Server ở trạng thái CONNECT chờ client gọi LISTEN

<details><summary>Đáp án</summary>

**Đúng: A, C, D, F**

- ✅ **A.** SYN tiêu thụ 1 số thứ tự.
- ❌ **B.** Bẫy: quên rằng SYN chiếm 1 số thứ tự.
- ✅ **C.** Xác nhận SYN của server.
- ✅ **D.** Ngay sau số SYN.
- ❌ **E.** 1000 đã dùng cho SYN.
- ✅ **F.** Cạn tài nguyên với các kết nối nửa vời.
- ❌ **G.** Ngược lại: không lưu trạng thái cho tới khi nhận ACK cuối.
- ❌ **H.** Server dùng LISTEN/ACCEPT, client mới dùng CONNECT.

</details>

### Câu 16 · V-16
*Giải phóng kết nối TCP*

Những phát biểu nào ĐÚNG về việc đóng kết nối TCP?

- [ ] **A.** Thông thường cần 4 segment: FIN, ACK, FIN, ACK
- [ ] **B.** ACK và FIN của cùng một bên có thể gộp làm một, còn 3 segment
- [ ] **C.** Đóng TCP luôn cần đúng 3 segment giống thiết lập
- [ ] **D.** Hai phía có thể gửi FIN đồng thời
- [ ] **E.** TIME_WAIT giúp xử lý gói cũ còn trên mạng và gửi lại ACK cuối nếu cần
- [ ] **F.** RST và FIN có cùng tác dụng, chỉ khác tên gọi
- [ ] **G.** FIN không tiêu thụ số thứ tự nên ACK cho FIN bằng đúng SEQ của FIN
- [ ] **H.** Sau khi bên A gửi FIN, kết nối kết thúc hoàn toàn cả hai chiều

<details><summary>Đáp án</summary>

**Đúng: A, B, D, E**

- ✅ **A.** Mỗi chiều đóng riêng.
- ✅ **B.** Khi bên kia cũng không còn gì để gửi.
- ❌ **C.** Bẫy: thông thường là 4, gộp được thì 3.
- ✅ **D.** Vẫn đóng an toàn.
- ✅ **E.** Chờ khoảng 2 lần thời gian sống tối đa của gói.
- ❌ **F.** RST hủy đột ngột; FIN đóng có kiểm soát từng chiều.
- ❌ **G.** FIN cũng tiêu thụ 1 số thứ tự, giống SYN.
- ❌ **H.** Bên B vẫn gửi tiếp được cho tới khi B gửi FIN.

</details>

### Câu 17 · V-17
*Chọn TCP hay UDP*

Những phát biểu nào ĐÚNG khi chọn giao thức vận chuyển?

- [ ] **A.** Video call thường hợp UDP (qua RTP) vì gói đến muộn không còn giá trị
- [ ] **B.** SSH và tải trang web qua HTTP/1.1 dùng TCP
- [ ] **C.** DNS chỉ chạy được trên TCP
- [ ] **D.** UDP giữ ranh giới thông điệp, còn TCP thì không
- [ ] **E.** TCP luôn tốt hơn UDP vì tin cậy hơn
- [ ] **F.** Game hành động thời gian thực thường dùng UDP cho dữ liệu nhạy độ trễ
- [ ] **G.** UDP header lớn hơn TCP header vì phải chứa thêm thông tin phân kênh
- [ ] **H.** Ứng dụng dùng UDP không bao giờ có được độ tin cậy

<details><summary>Đáp án</summary>

**Đúng: A, B, D, F**

- ✅ **A.** Truyền lại chỉ làm trễ thêm.
- ✅ **B.** Cần luồng byte tin cậy, đúng thứ tự.
- ❌ **C.** DNS truyền thống dùng UDP; TCP dùng khi phản hồi lớn hoặc cho DoT, DoH.
- ✅ **D.** UDP gửi datagram độc lập; TCP là byte stream.
- ❌ **E.** Không có giao thức tốt nhất mọi trường hợp; TCP đánh đổi độ trễ.
- ✅ **F.** Ghi chú trong slide khi nói về cờ PSH.
- ❌ **G.** UDP 8 byte, TCP tối thiểu 20 byte.
- ❌ **H.** Ứng dụng có thể tự thêm timeout, gửi lại, request ID (như RPC, QUIC).

</details>

### Câu 18 · V-18
*🔸 Timer và điều khiển tắc nghẽn TCP (đọc thêm)*

Bên gửi TCP có MSS = 1 KB, bắt đầu slow start với cwnd = 1 MSS, ssthresh = 8 KB. Không mất gói cho tới khi có timeout lúc cwnd = 12 KB. Những phát biểu nào ĐÚNG? (phần đọc thêm ngoài slide)

- [ ] **A.** Trong slow start, cwnd tăng gấp đôi mỗi RTT: 1, 2, 4, 8 KB
- [ ] **B.** "Slow start" nghĩa là cwnd tăng tuyến tính chậm rãi
- [ ] **C.** Sau khi đạt ssthresh 8 KB, cwnd tăng khoảng 1 MSS mỗi RTT
- [ ] **D.** Sau timeout, ssthresh mới = 6 KB và cwnd về 1 MSS
- [ ] **E.** Sau timeout, cwnd giảm còn một nửa là 6 KB rồi tăng tuyến tính tiếp
- [ ] **F.** Lượng dữ liệu được gửi chưa xác nhận bằng min(cwnd, window của bên nhận)
- [ ] **G.** Theo Karn, RTT đo từ segment đã truyền lại vẫn được dùng để cập nhật SRTT
- [ ] **H.** RTO = SRTT + RTTVAR

<details><summary>Đáp án</summary>

**Đúng: A, C, D, F**

- ✅ **A.** Mỗi ACK tăng 1 MSS nên cả cửa sổ nhân đôi mỗi RTT.
- ❌ **B.** Bẫy tên gọi: tăng theo hàm mũ, "slow" chỉ vì bắt đầu nhỏ.
- ✅ **C.** Congestion avoidance (tăng cộng).
- ✅ **D.** ssthresh = cwnd/2 = 6, rồi slow start lại.
- ❌ **E.** Đó là phản ứng với 3 ACK trùng (fast recovery), không phải timeout.
- ✅ **F.** Tôn trọng cả tắc nghẽn và khả năng bên nhận.
- ❌ **G.** Không dùng vì không biết ACK thuộc lần gửi nào.
- ❌ **H.** Công thức Jacobson là RTO = SRTT + 4 × RTTVAR.

</details>

