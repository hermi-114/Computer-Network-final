# Bài 1. Tầng mạng

_Tuần 6–7. Đưa gói tin từ máy nguồn tới máy đích qua nhiều router: dịch vụ datagram và mạch ảo, thuật toán định tuyến, IPv4 (CIDR, chia mạng con, NAT), IPv6, ICMP, ARP, DHCP và các dạng bài tính._

## 1. Nhiệm vụ tầng mạng

- Tầng liên kết đưa một khung qua **một link hoặc một LAN**. Tầng mạng đưa gói từ máy ở **mạng này tới máy ở mạng khác**, có thể qua hàng chục router. Đây là **tầng thấp nhất lo truyền end-to-end**.
- **Chức năng:**
  - Nắm topo và tính đường đi (**định tuyến**).
  - Tránh quá tải một số đường trong khi chỗ khác rảnh (**quản lý lưu lượng, QoS**).
  - Kết nối các mạng vận hành độc lập (**liên mạng**, hệ tự trị AS).
- **Dịch vụ cho tầng vận chuyển (3 mục tiêu):** độc lập với công nghệ router; che giấu số lượng, loại, topo của router; **đánh địa chỉ thống nhất** trên LAN, WAN, xuyên nhiều mạng.
- **Thiết bị:** router (tầng 3, chuyển tiếp theo **IP**) và switch (tầng 2, chuyển tiếp theo **MAC**).
- **Xu hướng:** từ cấu hình thủ công sang SDN và phần cứng lập trình được.

> 🔑 **Forwarding ≠ Routing.** *Forwarding:* gói đến thì tra bảng, chọn đường ra (việc của từng gói, rất nhanh). *Routing:* thuật toán tính ra và cập nhật bảng (chạy nền).

## 2. Datagram và mạch ảo

**Hai triết lý:**

- **Cộng đồng Internet chọn không kết nối:** router chỉ chuyển gói; kiểm soát lỗi, luồng do máy đầu cuối làm, vì mạng bản chất không tin cậy.
- **Công ty điện thoại chọn hướng kết nối:** QoS là quan trọng nhất, nhất là với thoại và video.
- **End-to-end argument** (Saltzer, Reed, Clark, 1981): một chức năng chỉ có thể làm đúng và đầy đủ ở hai đầu cuối. Đổi mới ở biên mạng dễ hơn ở lõi.

**Mạng datagram:** mỗi gói định tuyến **độc lập**, mang địa chỉ đích đầy đủ. Bảng router dạng **đích → đường ra**. Bảng thay đổi theo thời gian nên gói sau có thể đi đường khác gói trước (và đến sai thứ tự).

**Mạng mạch ảo (VC):** lập đường **trước khi gửi**; gói chỉ mang **số VC ngắn**. Bảng router dạng **(cổng vào, VC vào) → (cổng ra, VC ra)**. Nhãn VC chỉ có nghĩa **cục bộ trên từng link**, khi trùng thì router **đổi nhãn**.

| | Datagram | Mạch ảo |
|---|---|---|
| Thiết lập | Không cần | Bắt buộc |
| Địa chỉ trong gói | Đầy đủ nguồn và đích | Số VC ngắn |
| Trạng thái ở router | Không lưu theo kết nối | Mỗi VC một mục |
| Định tuyến | Từng gói độc lập | Chọn khi lập VC, mọi gói đi theo |
| Router hỏng | Chỉ mất gói đang ở router đó | Mọi VC qua router đó bị hủy |
| QoS, kiểm soát tắc nghẽn | Khó | Dễ nếu cấp trước tài nguyên |

> 🎬 **Hoạt họa:** Datagram và mạch ảo: các gói đi đường nào? (mở bản .html để xem)

> ⚠️ **Dễ nhầm:** VC là *hướng kết nối* nhưng **không** có nghĩa là tin cậy; nó chỉ cố định đường đi. Datagram không cần thiết lập nhưng gói **có thể đến sai thứ tự**.

**Đánh đổi:** VC tốn pha thiết lập nhưng tra bảng nhanh; datagram có địa chỉ toàn cục nên header dài. Giao dịch ngắn hợp datagram, nhu cầu dài hạn hợp VC. **Internet chọn datagram** cho lõi vì linh hoạt và bền.

## 3. Thuật toán định tuyến

**Yêu cầu:** đúng, đơn giản, bền vững, ổn định (hội tụ), công bằng, hiệu quả (công bằng và hiệu quả có thể mâu thuẫn).

- **Tĩnh (non-adaptive):** tính trước offline, không phản ứng sự cố. **Động (adaptive):** đổi tuyến theo topo và lưu lượng.
- **Nguyên lý tối ưu (Bellman):** nếu J nằm trên đường tối ưu từ I đến K thì đoạn J→K cũng tối ưu. Tập đường tối ưu từ mọi nguồn tới một đích tạo thành **sink tree** (không có vòng, có thể không duy nhất).
- **Flooding:** gửi bản sao ra mọi link trừ link vào. Luôn tìm được đường (kể cả đường ngắn nhất) nhưng sinh rất nhiều bản sao. Hạn chế bằng **hop count** giảm dần hoặc **đánh số gói** để bỏ bản đã thấy.

### Dijkstra (cần biết toàn bộ topo)

1. Nguồn = 0, các nút khác = ∞, tất cả là nhãn **tạm thời**.
2. Chọn nút tạm thời có khoảng cách nhỏ nhất, chuyển thành **cố định**.
3. Cập nhật hàng xóm v của nút u vừa chốt: nếu d(u) + w(u,v) < d(v) thì d(v) ← d(u) + w, ghi prev(v) = u.
4. Lặp đến khi chốt hết. Truy vết prev để ra đường. Độ phức tạp O(n²), trọng số không âm.

```
Ví dụ: A–B 2, A–C 5, A–D 1, B–C 3, B–D 2, C–D 3, C–E 1, C–F 5, D–E 1, E–F 2 (nguồn A)
Bước  Chốt   B      C      D      E      F
 1     A    2(A)   5(A)   1(A)    ∞      ∞
 2     D    2(A)   4(D)    ✓     2(D)    ∞
 3     B     ✓     4(D)    ✓     2(D)    ∞
 4     E     ✓     3(E)    ✓      ✓     4(E)
 5     C     ✓      ✓      ✓      ✓     4(E)
Kết quả: A→F = 4 (A–D–E–F), A→C = 3 (A–D–E–C)
```

> 🎬 **Hoạt họa:** Chạy Dijkstra từng bước trên đồ thị ví dụ (mở bản .html để xem)

### Distance Vector (Bellman–Ford phân tán)

- Router **chỉ trao đổi với hàng xóm**: biết trễ tới hàng xóm và vector khoảng cách hàng xóm gửi.
- **D_J(X) = min trên mọi hàng xóm N của [ d(J,N) + D_N(X) ]**, đường ra là hàng xóm đạt min. Bỏ qua bảng cũ của chính J.
- **Count-to-infinity:** tin tốt lan nhanh, tin xấu lan chậm, vì router không biết đường hàng xóm quảng bá có đi qua chính nó không. Split horizon giảm nhưng không triệt để.
- Dùng trong ARPANET đến 1979 (RIP là đại diện), sau thay bằng link state.

```
J có hàng xóm A, I, H, K với trễ 8, 10, 12, 6. Các vector báo tới G: A 18, I 31, H 6, K 31
D_J(G) = min(8+18, 10+31, 12+6, 6+31) = min(26, 41, 18, 37) = 18 qua H
```

> 🎬 **Hoạt họa:** Count-to-infinity: tin xấu lan chậm khi A sập (mở bản .html để xem)

### Link state

1. Gửi **HELLO** tìm hàng xóm. 2. Đo cost tới từng hàng xóm. 3. Tạo gói link-state. 4. **Flooding** gói này tới **mọi router**. 5. Mỗi router có toàn bộ topo, tự chạy **Dijkstra**.

Thực tế: **OSPF, IS-IS**. Ưu: hội tụ nhanh, không bị count-to-infinity. Nhược: tốn bộ nhớ, phát tán phức tạp, có thể lặp tạm thời khi các router giữ topo khác nhau, một router khai sai làm hỏng cả mạng.

> 🔑 **Distance Vector:** kể cho **hàng xóm** nghe về **cả thế giới**. **Link State:** kể cho **cả thế giới** nghe về **hàng xóm**.

### Khái niệm liên quan

- **Định tuyến phân cấp:** chia router thành vùng; mỗi vùng khác chỉ là một mục. 2 cấp, k vùng × m router: số mục = m + (k − 1). Ví dụ 720 router = 24 vùng × 30 → 30 + 23 = **53 mục** (phẳng là 720). Đổi lại, đường có thể không ngắn nhất toàn cục.
- **Unicast / Broadcast / Multicast / Anycast.** Broadcast tốt dùng **reverse path forwarding** (nhận gói từ link mà chính mình dùng để đi về nguồn thì chuyển tiếp, ngược lại bỏ) hoặc spanning tree. Multicast: nhóm dày dùng **pruning**, nhóm thưa dùng **core-based tree**. Anycast: tới thành viên gần nhất (DNS root, CDN).
- **Tắc nghẽn:** nâng cấp hạ tầng, traffic-aware routing, admission control, traffic throttling, load shedding.
- **QoS:** bốn thông số bandwidth, delay, **jitter**, loss. **IntServ** (theo từng flow, RSVP): đảm bảo nhưng khó mở rộng. **DiffServ** (theo lớp, đánh dấu trong IP header): dễ mở rộng.

## 4. Liên mạng và IPv4 header

- Nối các mạng khác nhau bằng **tầng chung là IP**: khung tầng 2 thay đổi theo từng link, còn **IP nguồn và đích giữ nguyên** suốt đường (trừ khi qua NAT).
- **Tunneling:** gói được **bọc** trong gói khác để đi qua mạng khác loại (IPv6 trong IPv4).
- **Phân mảnh:** mỗi mạng có MTU riêng. *Trong suốt:* ghép ở router đầu ra. *Không trong suốt:* ghép ở **máy đích**, IP dùng cách này. **Path MTU Discovery** dùng bit DF để tránh phân mảnh.

| Trường | Ý nghĩa |
|---|---|
| Version / IHL | 4 / độ dài header theo **từ 32 bit** (5–15 → 20–60 byte) |
| Differentiated Services | 6 bit lớp dịch vụ + 2 bit ECN |
| Total length | Cả gói (header + dữ liệu), tối đa 65 535 byte |
| Identification | Các mảnh cùng gói có cùng giá trị |
| DF / MF | Don't Fragment / More Fragments (MF = 1 ở mọi mảnh trừ mảnh cuối) |
| Fragment offset | Vị trí mảnh tính theo **bội 8 byte** |
| TTL | Giảm 1 mỗi hop, về 0 thì bỏ gói và gửi ICMP Time Exceeded |
| Protocol | Giao thức tầng trên (6 = TCP, 17 = UDP, 1 = ICMP) |
| Header checksum | Chỉ phủ **header**, **tính lại ở mỗi hop** vì TTL đổi |
| Source / Destination | 32 bit mỗi địa chỉ |

```
Phân mảnh: gói 4000 B (20 B header + 3980 B dữ liệu) qua link MTU 1500
Dữ liệu mỗi mảnh tối đa: 1500 − 20 = 1480 B (1480 chia hết cho 8 ✓)
Mảnh 1: 1480 B, offset 0,   MF=1
Mảnh 2: 1480 B, offset 185, MF=1   (1480/8 = 185)
Mảnh 3: 1020 B, offset 370, MF=0
```

> 🎬 **Hoạt họa:** Phân mảnh gói 4000 byte qua link MTU 1500 (mở bản .html để xem)

## 5. Địa chỉ IPv4, CIDR và chia mạng con

- 32 bit, 4 octet thập phân. IP là địa chỉ của **giao diện**, không phải của máy (router có nhiều IP). Địa chỉ **phân cấp**: phần mạng (prefix) + phần host.
- **CIDR:** `địa chỉ/độ dài prefix`. **Mask:** bit mạng = 1. **NetID = IP AND mask.** Cùng NetID thì gửi trực tiếp; khác thì gửi tới default gateway.
- Số địa chỉ = **2^(32−p)**; số host dùng được = 2^(32−p) − 2 (trừ địa chỉ mạng và broadcast).

| Số bit 1 trong octet | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Giá trị octet mask | 128 | 192 | 224 | 240 | 248 | 252 | 254 | 255 |

**Cách nhẩm địa chỉ mạng và broadcast:** ở octet "chưa trọn" của mask, **block = 256 − octet mask**. Network = bội lớn nhất của block ≤ octet của IP; broadcast = network + block − 1, các octet sau = 255.

```
172.16.45.200/20 → mask 255.255.240.0 → block 16 ở octet 3 → 45 ∈ [32, 47]
Mạng 172.16.32.0, broadcast 172.16.47.255, host .32.1 → .47.254, 4094 host
```

> 🎬 **Hoạt họa:** Máy tính địa chỉ mạng, broadcast (gõ thử địa chỉ của bạn) (mở bản .html để xem)

**Chia mạng con:** mượn s bit host → 2^s mạng con, prefix mới /(p+s). Đổi cách chia nội bộ **không cần báo ICANN**, bên ngoài vẫn thấy một mạng. Địa chỉ đầu khối phải có **mọi bit host = 0** (octet là bội của block). Ví dụ 128.208.80.0/19 **không hợp lệ** vì 80 không chia hết cho 32.

**VLSM:** sắp nhu cầu giảm dần, mỗi nhu cầu h chọn p nhỏ nhất sao cho 2^(32−p) − 2 ≥ h, cấp lần lượt. Ví dụ 192.168.10.0/24 cho 100, 50, 25, 2 host → .0/25, .128/26, .192/27, .224/30.

**Tổng hợp tuyến (route aggregation):** viết octet thay đổi ra nhị phân, lấy **phần đầu chung dài nhất**. Ví dụ 200.1.8.0/24 … 200.1.11.0/24 → 8–11 = 000010xx → **200.1.8.0/22**.

**Longest prefix match:** nhiều mục cùng khớp thì chọn **prefix dài nhất**; không khớp mục nào thì dùng default route 0.0.0.0/0.

**Classful (cũ):** A 1–126 (/8), B 128–191 (/16), C 192–223 (/24), D 224–239 multicast, E 240–255 dự trữ. Bị thay bằng CIDR vì khối cố định gây lãng phí.

## 6. Địa chỉ đặc biệt, NAT và IPv6

| Địa chỉ | Ý nghĩa |
|---|---|
| 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16 | **Private**, không định tuyến trên Internet |
| 127.0.0.0/8 | Loopback (127.0.0.1), không ra đường truyền |
| 0.0.0.0 | "Host này" (dùng khi chưa có IP, ví dụ DHCP Discover) |
| 255.255.255.255 | Broadcast mạng cục bộ |
| Mọi bit host = 1 | Broadcast của subnet |

> ⚠️ **172.16.0.0/12** kéo đến **172.31.255.255**, nên 172.20.1.1 là private còn 172.32.0.1 thì **không**. 192.169.x.x cũng **không** phải private.

**NAT:** nhiều máy IP riêng chia một IP công cộng. Gói đi ra: đổi (IP riêng, port) → (IP công cộng, port mới), lưu ánh xạ; gói về tra bảng để chuyển vào đúng máy. Hạn chế: phá nguyên tắc mỗi máy một IP toàn cục, khó kết nối từ ngoài vào, router phải giữ trạng thái và **đọc port tầng vận chuyển** (vi phạm phân tầng).

**IPv6:** 128 bit, **header cố định 40 byte** (Version, Traffic Class, Flow Label, Payload Length, Next Header, Hop Limit, nguồn, đích).

| | IPv4 | IPv6 |
|---|---|---|
| Địa chỉ | 32 bit | 128 bit |
| Header | 20–60 byte | 40 byte cố định |
| Header checksum | Có | **Không** |
| Phân mảnh ở router | Có thể | **Không** (chỉ nguồn) |
| Tùy chọn | Options | Extension headers (Next Header) |
| Giới hạn hop | TTL | Hop Limit |

**Viết gọn IPv6:** bỏ số 0 đầu mỗi nhóm; thay **một** chuỗi nhóm toàn 0 bằng `::` (chỉ **một lần**). Ví dụ `8000:0000:0000:0000:0123:4567:89AB:CDEF` → `8000::123:4567:89AB:CDEF`.

## 7. ICMP, ARP, DHCP

| | Tên đầy đủ | Mục tiêu |
|---|---|---|
| **ICMP** | Internet Control Message Protocol | Báo lỗi và thông tin điều khiển khi xử lý gói IP (nằm trong gói IP) |
| **ARP** | Address Resolution Protocol | Ánh xạ **IPv4 → MAC** trong mạng cục bộ |
| **DHCP** | Dynamic Host Configuration Protocol | Tự cấp IP, mask, gateway, DNS cho máy |

- **ICMP:** Destination Unreachable, **Time Exceeded** (TTL = 0), Parameter Problem, Redirect, **Echo / Echo Reply** (ping). **Traceroute** gửi TTL = 1, 2, 3…; router nơi TTL hết hạn trả Time Exceeded, lộ ra từng hop.
- **ARP:** ARP Request gửi **broadcast**, ARP Reply gửi **unicast** chứa MAC. Đích khác mạng thì ARP hỏi **MAC của default gateway**. ARP cache có thời hạn; gratuitous ARP tự quảng bá để cập nhật cache và phát hiện trùng IP; proxy ARP là router trả lời thay.
- **DHCP:** **DORA**: Discover → Offer → Request → ACK. Địa chỉ được cấp theo **lease** (có hạn, phải gia hạn).

> 🔑 Gửi gói sang mạng khác: **IP đích = máy đích**, nhưng **MAC đích ở hop đầu = MAC của router**. Qua mỗi router, MAC đổi, IP giữ nguyên.

> 🎬 **Hoạt họa:** ARP: tìm MAC trong cùng mạng và khi gửi ra mạng khác (mở bản .html để xem)

> 🎬 **Hoạt họa:** DHCP: bốn bước DORA (mở bản .html để xem)

> 🎬 **Hoạt họa:** traceroute dùng TTL và ICMP Time Exceeded (mở bản .html để xem)

## 8. 🔸 Đọc thêm: OSPF, BGP và chuyển đổi sang IPv6

> 🔸 Phần này ngoài slide, để hiểu bức tranh lớn. Không phải trọng tâm đề.

- **Hệ tự trị (AS):** mạng do một tổ chức quản lý. Bên trong AS dùng giao thức **intra-domain** (OSPF, IS-IS, RIP), tối ưu theo cost. Giữa các AS dùng **BGP** (inter-domain), chọn đường theo **chính sách** (ai trả tiền cho ai) hơn là ngắn nhất.
- **OSPF:** link state; chia AS thành **area** với backbone area 0 (định tuyến phân cấp); gói Hello, LSA được flood trong area.
- **BGP:** là giao thức **path vector**: quảng bá cả danh sách AS trên đường đi, nên router thấy AS của mình trong đường là loại bỏ, tránh được count-to-infinity. BGP chạy trên **TCP port 179**.
- **Chuyển đổi IPv4 → IPv6:** *dual stack* (chạy song song), *tunneling* (IPv6 trong IPv4), *dịch địa chỉ* (NAT64).
- **ICMPv6 + Neighbor Discovery** thay vai trò ARP trong IPv6 (dùng multicast thay broadcast).

---

## Bài tập vận dụng

> 18 câu trắc nghiệm **chọn nhiều đáp án**, mỗi câu 8 lựa chọn, có thể đúng từ 1 đến 6 lựa chọn. Làm và chấm tự động trong file .html (nút **Nộp bài**). Đáp án ở phần gập bên dưới mỗi câu.

### Câu 1 · M-01
*Datagram và mạch ảo*

Những phát biểu nào ĐÚNG về mạng datagram và mạng mạch ảo (VC)?

- [ ] **A.** Trong mạng VC, mỗi gói chỉ cần mang số hiệu VC ngắn thay vì địa chỉ đích đầy đủ
- [ ] **B.** Trong mạng datagram, hai gói liên tiếp cùng nguồn–đích có thể đi hai đường khác nhau
- [ ] **C.** Mạng VC đảm bảo truyền tin cậy vì là dịch vụ hướng kết nối
- [ ] **D.** Khi một router hỏng, mạng VC mất mọi mạch ảo đi qua router đó
- [ ] **E.** Nhãn VC là duy nhất trên toàn mạng nên router không bao giờ đổi nhãn
- [ ] **F.** Router trong mạng datagram phải lưu một mục cho mỗi kết nối đang hoạt động
- [ ] **G.** Internet chọn mô hình datagram cho lõi mạng
- [ ] **H.** Datagram dễ đảm bảo QoS hơn VC vì không phải thiết lập trước

<details><summary>Đáp án</summary>

**Đúng: A, B, D, G**

- ✅ **A.** Đường đã lập từ trước, router chỉ cần nhãn VC để tra bảng.
- ✅ **B.** Mỗi gói định tuyến độc lập và bảng có thể đổi giữa chừng.
- ❌ **C.** Bẫy: hướng kết nối chỉ cố định đường đi; mất gói vẫn có thể xảy ra, độ tin cậy do tầng trên lo.
- ✅ **D.** Trạng thái VC nằm ở router; router chết thì các VC qua nó bị hủy.
- ❌ **E.** Sai: nhãn chỉ có nghĩa cục bộ trên từng link, router đổi nhãn khi trùng.
- ❌ **F.** Đó là mạng VC. Router datagram chỉ lưu đích → đường ra.
- ✅ **G.** Vì linh hoạt và bền với sự cố; tin cậy để máy đầu cuối lo (end-to-end).
- ❌ **H.** Ngược lại: VC dễ đảm bảo QoS vì có thể dành trước tài nguyên khi lập mạch.

</details>

### Câu 2 · M-02
*Forwarding và routing*

Những phát biểu nào ĐÚNG về forwarding (chuyển tiếp) và routing (định tuyến)?

- [ ] **A.** Forwarding là việc tra bảng và chọn cổng ra cho từng gói vừa đến
- [ ] **B.** Routing là quá trình chạy thuật toán để tạo và cập nhật bảng định tuyến
- [ ] **C.** Forwarding và routing là hai tên gọi của cùng một việc
- [ ] **D.** Switch tầng 2 chuyển tiếp khung theo địa chỉ IP đích
- [ ] **E.** Trong định tuyến tĩnh, bảng được tính trước và không tự thay đổi khi có sự cố
- [ ] **F.** Tầng mạng là tầng thấp nhất chỉ truyền dữ liệu trên một link
- [ ] **G.** Một trong các mục tiêu dịch vụ của tầng mạng là đánh địa chỉ thống nhất xuyên qua LAN và WAN
- [ ] **H.** Router chuyển tiếp gói dựa vào số port TCP/UDP đích

<details><summary>Đáp án</summary>

**Đúng: A, B, E, G**

- ✅ **A.** Đây là việc làm cho từng gói, phải rất nhanh.
- ✅ **B.** Routing chạy nền, kết quả là bảng mà forwarding dùng.
- ❌ **C.** Bẫy kinh điển: chúng là hai việc khác nhau, một dùng bảng, một tạo bảng.
- ❌ **D.** Switch chuyển theo MAC; router mới chuyển theo IP.
- ✅ **E.** Định tuyến tĩnh (non-adaptive) không phản ứng với thay đổi topo.
- ❌ **F.** Đó là tầng liên kết; tầng mạng là tầng thấp nhất lo truyền end-to-end.
- ✅ **G.** Đúng với 3 mục tiêu trong slide.
- ❌ **H.** Router thông thường chỉ xem IP đích. Chỉ NAT hay firewall mới đọc port.

</details>

### Câu 3 · M-03
*Dijkstra*

Đồ thị vô hướng: A–B 4, A–C 1, C–B 2, B–D 1, C–D 5, D–E 3, C–E 8. Chạy Dijkstra từ A. Những phát biểu nào ĐÚNG?

- [ ] **A.** Khoảng cách ngắn nhất A→B là 3
- [ ] **B.** Khoảng cách ngắn nhất A→B là 4 vì có cạnh nối trực tiếp
- [ ] **C.** Khoảng cách ngắn nhất A→E là 7 theo A–C–B–D–E
- [ ] **D.** Khoảng cách ngắn nhất A→E là 9 theo A–C–E
- [ ] **E.** Nút được chốt (permanent) đầu tiên sau A là C
- [ ] **F.** Khoảng cách ngắn nhất A→D là 4
- [ ] **G.** Dijkstra vẫn cho kết quả đúng nếu đồ thị có cạnh trọng số âm
- [ ] **H.** Để chạy Dijkstra, mỗi router chỉ cần biết khoảng cách tới các hàng xóm của nó

<details><summary>Đáp án</summary>

**Đúng: A, C, E, F**

- ✅ **A.** A–C–B = 1 + 2 = 3, nhỏ hơn cạnh trực tiếp A–B = 4.
- ❌ **B.** Bẫy: cạnh trực tiếp chưa chắc ngắn nhất; A–C–B = 3.
- ✅ **C.** 1 + 2 + 1 + 3 = 7, nhỏ hơn A–C–E = 9.
- ❌ **D.** Chỉ có 2 cạnh nhưng tổng 9 > 7. Dijkstra so tổng trọng số, không đếm số hop.
- ✅ **E.** C có khoảng cách tạm 1 là nhỏ nhất trong các hàng xóm của A.
- ✅ **F.** A–C–B–D = 1 + 2 + 1 = 4, nhỏ hơn A–C–D = 6.
- ❌ **G.** Dijkstra yêu cầu trọng số không âm.
- ❌ **H.** Dijkstra cần toàn bộ topo, đó là lý do link state phải flood gói link-state.

</details>

### Câu 4 · M-04
*Distance vector*

Router J có hàng xóm A, B, C với trễ đo được lần lượt 3, 7, 2. Vector nhận được báo khoảng cách tới X: A báo 10, B báo 4, C báo 12; tới Y: A báo 2, B báo 9, C báo 8. Những phát biểu nào ĐÚNG?

- [ ] **A.** D_J(X) = 11, đi qua B
- [ ] **B.** D_J(X) = 4, đi qua B
- [ ] **C.** D_J(Y) = 5, đi qua A
- [ ] **D.** D_J(X) = 13, đi qua A vì A là hàng xóm gửi vector đầu tiên
- [ ] **E.** J đi tới X qua C vì C là hàng xóm gần J nhất
- [ ] **F.** Khi tính bảng mới, J không dùng bảng cũ của chính nó
- [ ] **G.** Distance vector có thể gặp count-to-infinity khi một liên kết bị hỏng
- [ ] **H.** Split horizon loại bỏ hoàn toàn count-to-infinity trong mọi topo

<details><summary>Đáp án</summary>

**Đúng: A, C, F, G**

- ✅ **A.** min(3+10, 7+4, 2+12) = min(13, 11, 14) = 11 qua B.
- ❌ **B.** Bẫy: 4 là khoảng cách B báo, chưa cộng trễ J→B = 7.
- ✅ **C.** min(3+2, 7+9, 2+8) = min(5, 16, 10) = 5 qua A.
- ❌ **D.** Thứ tự nhận vector không quan trọng, chọn min.
- ❌ **E.** Bẫy: hàng xóm gần nhất chưa chắc cho tổng nhỏ nhất (2+12 = 14).
- ✅ **F.** Bảng mới tính hoàn toàn từ trễ tới hàng xóm + vector hàng xóm gửi.
- ✅ **G.** Tin xấu lan chậm, khoảng cách tăng dần qua mỗi lần trao đổi.
- ❌ **H.** Split horizon chỉ giảm, không giải quyết triệt để (vẫn lỗi với vòng 3 router).

</details>

### Câu 5 · M-05
*Link state và so sánh*

Những phát biểu nào ĐÚNG về link state routing?

- [ ] **A.** Mỗi router flood gói link-state chứa thông tin về các hàng xóm của nó tới mọi router
- [ ] **B.** Mỗi router gửi toàn bộ bảng khoảng cách của nó cho hàng xóm
- [ ] **C.** Sau khi có đủ gói link-state, mỗi router tự chạy Dijkstra
- [ ] **D.** OSPF và IS-IS là các giao thức link state dùng thực tế
- [ ] **E.** Link state bị count-to-infinity nặng hơn distance vector
- [ ] **F.** Gói HELLO được dùng để phát hiện hàng xóm
- [ ] **G.** Link state tốn ít bộ nhớ hơn distance vector vì chỉ lưu thông tin hàng xóm
- [ ] **H.** RIP là giao thức link state phổ biến nhất trong AS lớn

<details><summary>Đáp án</summary>

**Đúng: A, C, D, F**

- ✅ **A.** "Kể cho cả thế giới nghe về hàng xóm".
- ❌ **B.** Đó là distance vector ("kể cho hàng xóm nghe về cả thế giới").
- ✅ **C.** Mỗi router có toàn bộ topo nên tự tính được sink tree.
- ✅ **D.** Đúng theo slide.
- ❌ **E.** Link state không bị count-to-infinity vì mọi router thấy toàn bộ topo.
- ✅ **F.** Bước 1 của link state.
- ❌ **G.** Ngược lại: phải lưu toàn bộ topo, bộ nhớ tỷ lệ với số router và liên kết.
- ❌ **H.** RIP là distance vector.

</details>

### Câu 6 · M-06
*Định tuyến phân cấp, broadcast, multicast*

Những phát biểu nào ĐÚNG?

- [ ] **A.** Mạng 600 router chia thành 20 vùng × 30 router, định tuyến 2 cấp thì mỗi router cần 30 + 19 = 49 mục
- [ ] **B.** Mạng 600 router chia 20 vùng × 30 router thì mỗi router cần 20 × 30 = 600 mục
- [ ] **C.** Định tuyến phân cấp có thể làm đường đi không còn ngắn nhất toàn cục
- [ ] **D.** Reverse path forwarding chỉ chuyển tiếp gói broadcast nếu nó đến từ link mà router dùng để đi về nguồn
- [ ] **E.** Flooding không bao giờ tìm ra đường ngắn nhất
- [ ] **F.** Anycast gửi gói tới mọi thành viên của nhóm
- [ ] **G.** Multicast với nhóm thưa thường dùng core-based tree
- [ ] **H.** Định tuyến phân cấp là một thuật toán tìm đường mới thay thế Dijkstra

<details><summary>Đáp án</summary>

**Đúng: A, C, D, G**

- ✅ **A.** m + (k − 1) = 30 + 19 = 49.
- ❌ **B.** Đó là định tuyến phẳng; phân cấp giảm còn 49.
- ✅ **C.** Vùng khác bị gộp thành một mục nên mất chi tiết.
- ✅ **D.** Đây là cách giảm bản sao so với flooding.
- ❌ **E.** Flooding thử mọi đường nên bản sao đầu tiên đến đích luôn đi đường ngắn nhất.
- ❌ **F.** Anycast gửi tới thành viên gần nhất; gửi tới cả nhóm là multicast.
- ✅ **G.** Nhóm dày dùng pruning cây broadcast, nhóm thưa dùng core-based tree.
- ❌ **H.** Đây là kỹ thuật tổ chức, bên trong mỗi cấp vẫn dùng thuật toán như DV hoặc LS.

</details>

### Câu 7 · M-07
*QoS và tắc nghẽn*

Những phát biểu nào ĐÚNG về QoS và tắc nghẽn ở tầng mạng?

- [ ] **A.** Jitter là độ biến thiên của độ trễ giữa các gói
- [ ] **B.** Jitter là tỷ lệ mất gói trên đường truyền
- [ ] **C.** IntServ đảm bảo QoS theo từng flow, dùng RSVP, nhưng khó mở rộng
- [ ] **D.** DiffServ phân loại theo lớp dịch vụ đánh dấu trong IP header nên dễ mở rộng hơn
- [ ] **E.** DiffServ phải giữ trạng thái cho từng flow tại mọi router
- [ ] **F.** Admission control và load shedding là các cách xử lý tắc nghẽn ở tầng mạng
- [ ] **G.** Tăng TTL của gói là cách giảm tắc nghẽn
- [ ] **H.** QoS chỉ có một thông số là băng thông

<details><summary>Đáp án</summary>

**Đúng: A, C, D, F**

- ✅ **A.** Quan trọng với thoại và video thời gian thực.
- ❌ **B.** Đó là packet loss, một thông số QoS khác.
- ✅ **C.** Router phải giữ trạng thái cho từng flow.
- ✅ **D.** Không cần trạng thái cho từng flow.
- ❌ **E.** Đó là IntServ.
- ✅ **F.** Từ chối luồng mới hoặc bỏ bớt gói khi quá tải.
- ❌ **G.** TTL chỉ giới hạn số hop, không giảm tải.
- ❌ **H.** Có bốn thông số: bandwidth, delay, jitter, loss.

</details>

### Câu 8 · M-08
*IPv4 header*

Những phát biểu nào ĐÚNG về header IPv4?

- [ ] **A.** Header checksum phải tính lại tại mỗi router vì TTL thay đổi
- [ ] **B.** Header checksum của IPv4 kiểm tra cả header lẫn dữ liệu
- [ ] **C.** IHL = 5 nghĩa là header dài 20 byte
- [ ] **D.** IHL = 5 nghĩa là header dài 5 byte
- [ ] **E.** Fragment offset được tính theo đơn vị 8 byte
- [ ] **F.** Total length chỉ là độ dài phần dữ liệu, không tính header
- [ ] **G.** Khi TTL giảm về 0, router bỏ gói và có thể gửi ICMP Time Exceeded về nguồn
- [ ] **H.** Trường Protocol cho biết phiên bản IP đang dùng (4 hay 6)

<details><summary>Đáp án</summary>

**Đúng: A, C, E, G**

- ✅ **A.** TTL giảm 1 mỗi hop, nên header đổi và checksum đổi theo.
- ❌ **B.** Bẫy: chỉ phủ header; dữ liệu do TCP/UDP checksum lo.
- ✅ **C.** IHL đếm theo từ 32 bit: 5 × 4 = 20 byte.
- ❌ **D.** IHL tính theo đơn vị 4 byte.
- ✅ **E.** Vì vậy kích thước dữ liệu mỗi mảnh (trừ mảnh cuối) phải chia hết cho 8.
- ❌ **F.** Total length gồm cả header và dữ liệu.
- ✅ **G.** Đây là cơ chế traceroute tận dụng.
- ❌ **H.** Đó là trường Version. Protocol cho biết tầng trên (6 = TCP, 17 = UDP).

</details>

### Câu 9 · M-09
*Phân mảnh*

Gói IPv4 tổng 2400 byte (header 20 byte, không có option) đi qua link có MTU 1000 byte. Những phát biểu nào ĐÚNG?

- [ ] **A.** Mỗi mảnh (trừ mảnh cuối) mang tối đa 976 byte dữ liệu
- [ ] **B.** Mỗi mảnh mang 980 byte dữ liệu vì 1000 − 20 = 980
- [ ] **C.** Có tổng cộng 3 mảnh
- [ ] **D.** Fragment offset của mảnh thứ hai là 122
- [ ] **E.** Fragment offset của mảnh thứ hai là 976
- [ ] **F.** Mảnh cuối có MF = 0, các mảnh trước có MF = 1
- [ ] **G.** Các mảnh được ghép lại tại router ngay sau link có MTU nhỏ
- [ ] **H.** Mỗi mảnh có Identification khác nhau để phân biệt

<details><summary>Đáp án</summary>

**Đúng: A, C, D, F**

- ✅ **A.** 1000 − 20 = 980 nhưng phải là bội của 8, nên lấy 976.
- ❌ **B.** Bẫy: 980 không chia hết cho 8, offset sẽ không biểu diễn được.
- ✅ **C.** Dữ liệu 2380 = 976 + 976 + 428.
- ✅ **D.** 976 / 8 = 122.
- ❌ **E.** Offset ghi theo đơn vị 8 byte, không phải byte.
- ✅ **F.** MF = More Fragments.
- ❌ **G.** IP phân mảnh không trong suốt: ghép tại máy đích.
- ❌ **H.** Các mảnh cùng gói có cùng Identification để máy đích ghép lại.

</details>

### Câu 10 · M-10
*CIDR, mạng và broadcast*

Máy có địa chỉ 10.20.37.130/21. Những phát biểu nào ĐÚNG?

- [ ] **A.** Mask là 255.255.248.0
- [ ] **B.** Địa chỉ mạng là 10.20.32.0
- [ ] **C.** Địa chỉ broadcast là 10.20.39.255
- [ ] **D.** Địa chỉ broadcast là 10.20.37.255
- [ ] **E.** Số host dùng được là 2046
- [ ] **F.** Số host dùng được là 2048
- [ ] **G.** 10.20.40.1 cùng mạng với máy này
- [ ] **H.** Địa chỉ này thuộc dải IP công cộng nên định tuyến được trên Internet

<details><summary>Đáp án</summary>

**Đúng: A, B, C, E**

- ✅ **A.** /21: octet 3 có 5 bit 1 → 248.
- ✅ **B.** Block = 256 − 248 = 8; 37 ∈ [32, 39].
- ✅ **C.** 32 + 8 − 1 = 39, octet cuối toàn 1.
- ❌ **D.** Bẫy: quên rằng block nằm ở octet 3, mạng trải từ .32.0 tới .39.255.
- ✅ **E.** 2^11 − 2 = 2046.
- ❌ **F.** Phải trừ địa chỉ mạng và địa chỉ broadcast.
- ❌ **G.** 40 nằm ở khối kế tiếp [40, 47].
- ❌ **H.** 10.0.0.0/8 là private.

</details>

### Câu 11 · M-11
*Chia mạng con và VLSM*

Cấp phát từ khối 192.168.50.0/24 cho các mạng cần 60, 28 và 12 host, theo VLSM (cấp khối lớn trước, từ đầu khối). Những phát biểu nào ĐÚNG?

- [ ] **A.** Mạng 60 host nhận 192.168.50.0/26
- [ ] **B.** Mạng 60 host nhận /27 vì 2^5 = 32 đủ dùng
- [ ] **C.** Mạng 28 host nhận 192.168.50.64/27
- [ ] **D.** Mạng 12 host nhận 192.168.50.96/28
- [ ] **E.** Mạng 28 host có thể nhận /28
- [ ] **F.** Sau khi cấp xong vẫn còn trống từ 192.168.50.112 đến 192.168.50.255
- [ ] **G.** 192.168.50.72/27 là một khối /27 hợp lệ
- [ ] **H.** Đổi cách chia mạng con bên trong phải đăng ký lại với ICANN

<details><summary>Đáp án</summary>

**Đúng: A, C, D, F**

- ✅ **A.** /26 có 62 host ≥ 60.
- ❌ **B.** 32 < 60. Cần /26 (64 địa chỉ, 62 host).
- ✅ **C.** /27 có 30 host ≥ 28, bắt đầu ngay sau khối /26 đầu tiên.
- ✅ **D.** /28 có 14 host ≥ 12, tiếp theo sau .64/27.
- ❌ **E.** /28 chỉ có 14 host.
- ✅ **F.** Đã dùng .0–.111.
- ❌ **G.** 72 không chia hết cho 32, địa chỉ đầu khối phải có bit host bằng 0.
- ❌ **H.** Chia mạng con là việc nội bộ, bên ngoài vẫn thấy một khối.

</details>

### Câu 12 · M-12
*Tổng hợp tuyến và longest prefix match*

Bảng định tuyến: 135.46.56.0/22 → giao diện 0; 135.46.60.0/22 → giao diện 1; 135.46.56.0/21 → giao diện 2; 0.0.0.0/0 → router R. Những phát biểu nào ĐÚNG?

- [ ] **A.** Gói tới 135.46.57.14 đi ra giao diện 0
- [ ] **B.** Gói tới 135.46.57.14 đi ra giao diện 2 vì /21 bao trùm nhiều địa chỉ hơn
- [ ] **C.** Gói tới 135.46.63.10 đi ra giao diện 1
- [ ] **D.** Gói tới 135.46.52.2 đi tới router R
- [ ] **E.** Gói tới 135.46.52.2 bị bỏ vì không khớp mục cụ thể nào
- [ ] **F.** Hai khối 135.46.56.0/22 và 135.46.60.0/22 gộp lại được thành 135.46.56.0/21
- [ ] **G.** Gộp 135.46.56.0/22 và 135.46.60.0/22 được 135.46.56.0/23
- [ ] **H.** Default route 0.0.0.0/0 được ưu tiên cao nhất vì khớp mọi địa chỉ

<details><summary>Đáp án</summary>

**Đúng: A, C, D, F**

- ✅ **A.** Khớp cả /22 (56–59) và /21; chọn prefix dài nhất là /22.
- ❌ **B.** Bẫy: longest prefix match chọn prefix dài nhất, không phải khối lớn nhất.
- ✅ **C.** 63 ∈ [60, 63] của 135.46.60.0/22.
- ✅ **D.** 52 không thuộc [56, 63]; chỉ khớp default route.
- ❌ **E.** Còn default route 0.0.0.0/0 khớp mọi địa chỉ.
- ✅ **F.** 56–63 = 00111xxx, phần chung dài 21 bit.
- ❌ **G.** /23 chỉ chứa 56–57, không bao được 60–63.
- ❌ **H.** Prefix độ dài 0 là ngắn nhất, chỉ dùng khi không còn mục nào khớp.

</details>

### Câu 13 · M-13
*Địa chỉ đặc biệt và private*

Những địa chỉ nào sau đây là địa chỉ PRIVATE (RFC 1918)?

- [ ] **A.** 172.31.255.1
- [ ] **B.** 172.32.0.1
- [ ] **C.** 10.255.0.9
- [ ] **D.** 192.169.1.1
- [ ] **E.** 192.168.200.200
- [ ] **F.** 127.0.0.1
- [ ] **G.** 169.254.1.1
- [ ] **H.** 172.20.5.5

<details><summary>Đáp án</summary>

**Đúng: A, C, E, H**

- ✅ **A.** Thuộc 172.16.0.0/12 (172.16.0.0 – 172.31.255.255).
- ❌ **B.** Bẫy: 172.16.0.0/12 dừng ở 172.31; 172.32 là công cộng.
- ✅ **C.** Thuộc 10.0.0.0/8.
- ❌ **D.** Private là 192.168.0.0/16; 192.169 là công cộng.
- ✅ **E.** Thuộc 192.168.0.0/16.
- ❌ **F.** Đây là loopback, không phải dải private.
- ❌ **G.** Đây là link-local (tự gán khi không có DHCP), không thuộc 3 dải private.
- ✅ **H.** 20 ∈ [16, 31].

</details>

### Câu 14 · M-14
*NAT*

Máy 192.168.1.5:5000 gửi gói ra Internet qua router NAT có IP công cộng 203.0.113.7. Những phát biểu nào ĐÚNG?

- [ ] **A.** Gói đi ra có IP nguồn là 203.0.113.7
- [ ] **B.** NAT có thể đổi port nguồn 5000 thành một port khác, ví dụ 40001
- [ ] **C.** Router NAT lưu ánh xạ (192.168.1.5:5000 ↔ 203.0.113.7:40001) để chuyển gói trả về
- [ ] **D.** Máy chủ ngoài Internet nhìn thấy IP nguồn là 192.168.1.5
- [ ] **E.** NAT chỉ đọc header IP, không cần quan tâm tới tầng vận chuyển
- [ ] **F.** Một máy ngoài Internet khó chủ động mở kết nối tới 192.168.1.5 nếu chưa có ánh xạ
- [ ] **G.** NAT làm tăng tổng số địa chỉ IPv4 có trên thế giới
- [ ] **H.** Gói trả về từ máy chủ có IP đích là 192.168.1.5 khi còn ở ngoài Internet

<details><summary>Đáp án</summary>

**Đúng: A, B, C, F**

- ✅ **A.** NAT thay IP riêng bằng IP công cộng.
- ✅ **B.** Port mới giúp phân biệt nhiều máy trong mạng nội bộ.
- ✅ **C.** Gói về được tra bảng để gửi đúng máy.
- ❌ **D.** Nó chỉ thấy IP công cộng của NAT.
- ❌ **E.** NAT phải đọc và sửa port TCP/UDP, vi phạm nguyên tắc phân tầng.
- ✅ **F.** Không có mục trong bảng NAT thì gói vào không biết chuyển đi đâu.
- ❌ **G.** NAT chỉ giúp nhiều máy dùng chung một IP; tổng số địa chỉ 32 bit không đổi.
- ❌ **H.** Trên Internet, IP đích là 203.0.113.7; NAT đổi lại khi gói vào trong.

</details>

### Câu 15 · M-15
*IPv6*

Những phát biểu nào ĐÚNG về IPv6?

- [ ] **A.** Header IPv6 cố định 40 byte
- [ ] **B.** Header IPv6 dài 20–60 byte giống IPv4
- [ ] **C.** IPv6 bỏ header checksum
- [ ] **D.** Router IPv6 không phân mảnh gói; chỉ máy nguồn được phân mảnh
- [ ] **E.** `2001:db8::1::5` là cách viết gọn hợp lệ
- [ ] **F.** `2001:0db8:0000:0000:0000:0000:0000:0001` viết gọn là `2001:db8::1`
- [ ] **G.** Trường Hop Limit của IPv6 có vai trò như Total Length của IPv4
- [ ] **H.** IPv6 dùng 64 bit cho mỗi địa chỉ

<details><summary>Đáp án</summary>

**Đúng: A, C, D, F**

- ✅ **A.** Các tùy chọn đưa vào extension header qua trường Next Header.
- ❌ **B.** Đó là IPv4.
- ✅ **C.** Giảm xử lý ở router; tầng liên kết và vận chuyển đã kiểm tra lỗi.
- ✅ **D.** Nguồn dùng Path MTU Discovery.
- ❌ **E.** `::` chỉ được dùng một lần, nếu không sẽ không biết mỗi chỗ có mấy nhóm 0.
- ✅ **F.** Bỏ 0 đầu nhóm và gộp chuỗi nhóm 0 dài nhất.
- ❌ **G.** Hop Limit tương đương TTL.
- ❌ **H.** IPv6 dùng 128 bit.

</details>

### Câu 16 · M-16
*ARP*

Máy H1 (192.168.1.10/24, gateway 192.168.1.1) gửi gói tới 8.8.8.8 lần đầu, ARP cache rỗng. Những phát biểu nào ĐÚNG?

- [ ] **A.** H1 gửi ARP Request hỏi MAC của 192.168.1.1
- [ ] **B.** H1 gửi ARP Request hỏi MAC của 8.8.8.8
- [ ] **C.** ARP Request được gửi broadcast trên LAN
- [ ] **D.** ARP Reply cũng được gửi broadcast tới mọi máy
- [ ] **E.** Khung gửi đi có MAC đích là MAC của router, còn IP đích là 8.8.8.8
- [ ] **F.** Khung gửi đi có MAC đích là MAC của máy 8.8.8.8
- [ ] **G.** Kết quả ARP được lưu vào cache có thời hạn
- [ ] **H.** Router giữ nguyên MAC nguồn và MAC đích khi chuyển khung sang mạng tiếp theo

<details><summary>Đáp án</summary>

**Đúng: A, C, E, G**

- ✅ **A.** Đích khác mạng nên H1 cần MAC của default gateway.
- ❌ **B.** Bẫy: ARP chỉ dùng trong mạng cục bộ; 8.8.8.8 nằm ngoài mạng của H1.
- ✅ **C.** MAC đích ff:ff:ff:ff:ff:ff vì chưa biết ai giữ IP đó.
- ❌ **D.** ARP Reply gửi unicast về máy hỏi.
- ✅ **E.** IP đích là đích cuối, MAC đích là hop kế tiếp.
- ❌ **F.** H1 không thể biết MAC của máy ở mạng khác.
- ✅ **G.** Lần sau gửi tiếp không cần hỏi lại.
- ❌ **H.** MAC được viết lại ở mỗi hop; chỉ IP được giữ nguyên.

</details>

### Câu 17 · M-17
*ICMP và DHCP*

Những phát biểu nào ĐÚNG về ICMP và DHCP?

- [ ] **A.** ping dùng ICMP Echo Request và Echo Reply
- [ ] **B.** traceroute dựa vào thông điệp ICMP Time Exceeded khi TTL hết
- [ ] **C.** ICMP là giao thức tầng vận chuyển chạy trên TCP
- [ ] **D.** Thứ tự 4 bước DHCP là Discover, Offer, Request, ACK
- [ ] **E.** Thứ tự DHCP là Request, Offer, Discover, ACK
- [ ] **F.** Địa chỉ cấp bằng DHCP có thời hạn (lease) và phải gia hạn
- [ ] **G.** DHCP chỉ cấp địa chỉ IP, không cấp gateway hay DNS
- [ ] **H.** ARP viết đầy đủ là Address Routing Protocol

<details><summary>Đáp án</summary>

**Đúng: A, B, D, F**

- ✅ **A.** Kiểm tra có liên lạc được với đích.
- ✅ **B.** Gửi TTL = 1, 2, 3… để lần ra từng router.
- ❌ **C.** ICMP thuộc tầng mạng, được đóng gói trực tiếp trong gói IP.
- ✅ **D.** Viết tắt DORA.
- ❌ **E.** Sai thứ tự; máy mới phải Discover trước.
- ✅ **F.** Hết lease mà không gia hạn thì địa chỉ được thu hồi.
- ❌ **G.** DHCP cấp cả mask, default gateway, DNS server.
- ❌ **H.** Là Address Resolution Protocol.

</details>

### Câu 18 · M-18
*🔸 OSPF và BGP (đọc thêm)*

Những phát biểu nào ĐÚNG? (phần đọc thêm ngoài slide)

- [ ] **A.** BGP được dùng để định tuyến giữa các hệ tự trị (AS)
- [ ] **B.** BGP chọn đường chủ yếu theo chính sách giữa các AS, không nhất thiết ngắn nhất
- [ ] **C.** OSPF là giao thức distance vector chạy giữa các AS
- [ ] **D.** BGP là path vector: quảng bá cả danh sách AS trên đường đi, nhờ đó phát hiện vòng lặp
- [ ] **E.** BGP chạy trực tiếp trên IP, không dùng giao thức vận chuyển
- [ ] **F.** OSPF chia AS thành nhiều area, có backbone area 0
- [ ] **G.** IPv6 vẫn dùng ARP broadcast để tìm MAC
- [ ] **H.** Dual stack nghĩa là bọc gói IPv6 bên trong gói IPv4

<details><summary>Đáp án</summary>

**Đúng: A, B, D, F**

- ✅ **A.** BGP là giao thức inter-domain.
- ✅ **B.** Ví dụ không cho lưu lượng của đối thủ đi qua mạng mình.
- ❌ **C.** OSPF là link state chạy bên trong một AS.
- ✅ **D.** Thấy AS của mình trong đường thì bỏ đường đó.
- ❌ **E.** BGP chạy trên TCP port 179.
- ✅ **F.** Đây là định tuyến phân cấp trong thực tế.
- ❌ **G.** IPv6 dùng Neighbor Discovery của ICMPv6, dựa trên multicast.
- ❌ **H.** Đó là tunneling; dual stack là chạy song song cả hai giao thức.

</details>

