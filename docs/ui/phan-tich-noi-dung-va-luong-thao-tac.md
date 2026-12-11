# Phân tích nội dung, cách trình bày thông tin và luồng thao tác

> Phần 2 của bộ phân tích giao diện tham khảo. Phần 1 ([phan-tich-giao-dien-tham-khao.md](phan-tich-giao-dien-tham-khao.md)) đã học màu, font và bố cục thị giác.
> Phần này trả lời các câu hỏi sau:
> - Hai trang **viết những gì**.
> - Mỗi đối tượng được **trình bày bằng những thông tin nào**.
> - Người dùng **đi qua các bước nào** để làm việc.
> - **Form, thông báo và điều hướng** được làm ra sao.
>
> Đã khảo sát ngày 10/12/2026 các trang sau:
> - Bia Hải Xồm: `biahaixom.vn`, `datban.biahaixom.vn`, `menu.biahaixom.vn`.
> - Quán Nhậu Tự Do: `quannhautudo.com` (trang chủ, thực đơn, chi tiết món, hệ thống cơ sở, chi tiết cơ sở, tin tức, chi tiết bài ưu đãi, hỏi đáp, liên hệ).
>
> Mình có thử thêm món vào giỏ tạm tính và mở form đặt bàn, nhưng **không gửi form nào**. Giỏ thử đã được xóa sau khi xem.

---

## 1. Kiến trúc thông tin (trang nào chứa gì)

### 1.1 Bia Hải Xồm: ba trang tách rời, mỗi trang một việc

| Trang | Vai trò | Ghi chú |
|---|---|---|
| `biahaixom.vn` | Trang giới thiệu thương hiệu (landing) | Không có menu điều hướng. Mọi nút đều dẫn ra ngoài: trang đặt bàn, trang menu, gọi điện, Zalo, Messenger, mạng xã hội |
| `datban.biahaixom.vn` | Một form đặt bàn duy nhất | Gửi xong thì "Quản lý sẽ liên hệ giữ bàn" |
| `menu.biahaixom.vn` | Thực đơn kiểu app, có giỏ tạm tính | Tốt nhất trong ba trang |
| `biahaixom.vn/diachi` | Danh sách địa chỉ | Link từ nút "Chỉ đường" |

Cách làm này đơn giản và nhanh. Đổi lại, trải nghiệm bị đứt quãng: giữa các trang không có header chung, và có nút "XEM MENU" còn mở file Google Drive.

### 1.2 Quán Nhậu Tự Do: một website đầy đủ, mọi trang dùng chung một khung

```
Trang chủ
├── Thực đơn (/thuc-don.htm) ─── Chi tiết món (/chi-tiet-mon-an/<ten>-<id>.htm)
├── Cơ sở (/co-so.htm) ──────── Chi tiết cơ sở (/co-so/<ten>-<id>.htm)
├── Ưu đãi / Tin tức (/tin-tuc.htm) ─ Bài viết (/bai-viet/<ten>-<id>.htm)
├── Liên hệ (/lien-he.htm)
├── Hỏi đáp (/hoi-dap.htm) (chỉ có link ở footer)
└── [Modal] Đặt bàn · [Ngăn kéo] Tạm tính · [Trang] 404
```

**Khung chung (template) mà mọi trang con đều lặp lại:**

1. Header dính: logo, hotline, 4 mục menu, nút "ĐẶT BÀN".
2. **Băng tiêu đề trang** nền xanh: tiêu đề lớn, 1–2 câu mô tả, nút phụ "THAM GIA TỰ DO CLUB" bên phải.
3. **Thanh tab lọc** nền cam, dính khi cuộn. Ví dụ: TẤT CẢ / ƯU ĐÃI / SỰ KIỆN / VĂN HOÁ; TẤT CẢ / BA ĐÌNH / …; KẾ TOÁN - TÀI CHÍNH / HỢP TÁC TRUYỀN THÔNG / PHẢN ÁNH KHIẾU NẠI.
4. Nội dung chính.
5. Banner chốt cuối trang: "Đặt tiệc online, vô vàn ưu đãi" và nút "ĐẶT NGAY".
6. Footer.
7. Thẻ "N MÓN · TẠM TÍNH · số tiền" nổi ở mép phải, có mặt trên **mọi trang**.

> **Bài học:** hệ thống của nhóm có nhiều màn hình. Nên chốt **một khung trang chung** (header → tiêu đề trang và hành động chính → thanh lọc → nội dung) giống Tự Do. Như vậy người dùng học cách dùng một lần là dùng được mọi màn hình.

---

## 2. Trang chủ "kể chuyện" theo thứ tự nào

### 2.1 Hải Xồm: xây lòng tin trước, rồi mới mời đặt bàn

| # | Section | Mục đích | Nội dung chính | Hành động (CTA) |
|---|---|---|---|---|
| 1 | Hero | Gây cảm xúc | Ảnh nhóm bạn cụng ly, câu "Tới bến cùng bạn bè" | (header luôn có XEM MENU / ĐẶT BÀN NGAY) |
| 2 | Giới thiệu | Lịch sử và uy tín | "Ra đời từ 1986", 2 đoạn văn về văn hóa bia hơi Hà Nội | ĐẶT BÀN NGAY, hotline |
| 3 | Cơ sở | Ở đâu | 9 dòng "📍CS1: địa chỉ – quận" | Chỉ đường |
| 4 | Mạng xã hội | Bằng chứng xã hội | "Các kỷ niệm khách hàng xem tại:" FB / TikTok / YouTube | Link từng kênh |
| 5 | Món "quốc dân" | Ăn gì | 4 món, mỗi món có ★★★★★, tên và 1 câu mô tả | XEM MENU |
| 6 | Chuẩn bia hơi | Sản phẩm cốt lõi | Ảnh thùng bia | – |
| 7 | "1,2,3 Dôôô" | Giá trị cảm xúc | 3 ý: *Nhậu an tâm – Về an toàn* (gọi taxi, lái hộ), *Mộc mạc, gần gũi*, *"Cạch" 100%* | ĐẶT BÀN NGAY |
| 8 | Hotline | Chốt | Số điện thoại thật to | LIÊN HỆ NHÀ HÀNG |
| 9 | Dịch vụ thượng hạng | Cam kết | 4 trụ: Bia hơi / Món ăn / Dịch vụ (**có xuất hóa đơn VAT**) / Không gian (**phòng VIP**, ngoài trời) | – |
| 10 | "Sợi dây gắn kết tình bạn" | Kết cảm xúc | Ảnh lớn | – |
| 11 | Footer | Liên hệ | Địa chỉ, website, email, hotline, Facebook | – |

### 2.2 Tự Do: cho xem sản phẩm trước, rồi mới kể về thương hiệu

| # | Section | Mục đích | Nội dung chính | Hành động (CTA) |
|---|---|---|---|---|
| 1 | Hero minh họa | Cá tính thương hiệu | Khẩu hiệu "Không có gì quý hơn độc lập và tự do", "ta tự do trong thế giới của ta" | – |
| 2 | Món mới ra lò | Ăn gì (mới nhất) | 12 thẻ: ảnh, tên, giá | "+ Đặt" từng món, XEM THỰC ĐƠN |
| 3 | 15 cơ sở | Ở đâu, còn chỗ không | Lọc theo khu vực, **trạng thái ĐANG MỞ / HẾT BÀN**, mỗi cơ sở có 1 dòng mô tả | Đặt bàn ngay / Xem bản đồ / Xem chi tiết |
| 4 | Ưu đãi | Lý do đi hôm nay | 9 bài ưu đãi | NHẬN NGAY, XEM TẤT CẢ |
| 5 | Chuỗi quán nhậu số 1 | Lợi ích | 3 gạch đầu dòng ✓ | – |
| 6 | Dịch vụ tiệc tùng | Đặt tiệc | 3 gạch đầu dòng ✓: loa mic, **phòng VIP**, hỗ trợ | – |
| 7 | Tự Do Club | Giữ chân khách | "Trở thành Homies Tự Do để nhận ưu đãi **lên tới 15%**" | THAM GIA NGAY |
| 8 | Gallery và footer | – | Ảnh quán, link, hotline, email | ĐẶT BÀN |

> **Nhận xét:**
> - Tự Do đặt **món, cơ sở và ưu đãi** (thông tin để quyết định) lên trước phần cảm xúc. Hải Xồm thì ngược lại.
> - Với trang của khách trong hệ thống nhóm, thứ tự của Tự Do hợp hơn: món nên thử → đặt bàn → ưu đãi/voucher → hạng thành viên.

---

## 3. Cách viết chữ (copywriting)

### 3.1 Giọng văn và cách xưng hô

| | Hải Xồm | Tự Do |
|---|---|---|
| Xưng hô với khách | "Quý khách", "khách hàng" (lịch sự, truyền thống) | "anh em", "cả hội", "chị em", "bạn", "anh/chị" (thân mật, kiểu bạn nhậu) |
| Tự xưng | "Bia Hải Xồm", "nhà hàng" | "Tự Do" |
| Chất liệu | Văn hóa Hà Nội, "mộc mạc, gần gũi nhưng đầy tinh tế" | Tiếng lóng ("chốt kèo", "lên kèo", "xập xình", "hết nấc", "homies"), chơi chữ với khẩu hiệu thời bao cấp |
| Câu cảm thán | Có ("Cạch" 100% nào!!!, 1,2,3 Dôôô) | Nhiều emoji trong tiêu đề ưu đãi (🦀🔥🎧🍸🌕) |

**Điểm chung:**
- Câu ngắn.
- Tiêu đề dạng **khẩu hiệu 2 vế**: *Nhậu an tâm – Về an toàn*; *Mùa này, mình ngồi gần nhau hơn*; *Lẩu Cua Đồng – Càng Gắp Càng Ngon*.
- Lợi ích được gom thành **3 ý**.

### 3.2 Cách viết từng loại chữ

| Loại chữ | Ví dụ thực tế | Quy luật rút ra |
|---|---|---|
| Tiêu đề section | "Món mới ra lò", "15 CƠ SỞ", "Dịch vụ tiệc tùng hết nấc" | 2–5 từ. Có **con số** thì đưa số lên đầu |
| Mô tả món (1 câu) | "Tôm sú to chiên cùng sốt trứng muối đậm đà, hương vị khó quên" | Nguyên liệu + cách chế biến + cảm giác. Dưới 20 từ |
| Mô tả món (trang chi tiết) | Bê Thui: đoạn 1 tả vị, đoạn 2 "hợp để gọi cho cả bàn…", đoạn 3 mời đặt thực đơn riêng, cuối cùng "Giá chưa gồm VAT." | Tả món → khi nào nên gọi → dịch vụ thêm → lưu ý giá |
| Mô tả cơ sở (1 dòng) | "Quán nhậu sáng nhất quận Cầu Giấy", "rộng hơn 2000m2 đổ bộ về Long Biên" | Mỗi cơ sở có **một điểm khác biệt** |
| Gạch đầu dòng lợi ích | ✓ Loa, mic, video, hô là có · ✓ Phòng Vip riêng tư luôn sẵn sàng | Mỗi dòng 5–7 từ, bắt đầu bằng danh từ |
| Bài ưu đãi | Mở bài bằng tình huống → 3 lựa chọn → **2 ưu đãi cụ thể kèm điều kiện** → thời gian áp dụng → **"Mỗi bàn/hóa đơn chỉ áp dụng 01 ưu đãi, không cộng dồn…"** → địa chỉ, hotline, giờ mở | Ưu đãi nào cũng có **điều kiện, thời hạn và luật không cộng dồn** |
| Hỏi đáp | "Đặt bàn tại Tự Do thế nào?" → "Mở trang đặt bàn, chọn cơ sở, ngày giờ và số khách; điền tên và số điện thoại để nhân sự xác nhận." | Câu hỏi bằng lời của khách. Trả lời bằng **các bước** |
| Thông báo vận hành | "THÔNG BÁO TẠM DỪNG PHỤC VỤ TẠI CƠ SỞ 02 LÊ ĐỨC THỌ" | Thông báo đăng chung kênh với tin ưu đãi |

### 3.3 Chữ trên nút (CTA) và chữ nhỏ (microcopy)

| Ngữ cảnh | Hải Xồm | Tự Do |
|---|---|---|
| Đặt bàn | ĐẶT BÀN NGAY | ĐẶT BÀN, Đặt bàn ngay, ĐẶT BÀN VỚI THỰC ĐƠN NÀY, ĐẶT NGAY |
| Xem món | XEM MENU, Xem món | XEM THỰC ĐƠN, XEM TOÀN BỘ THỰC ĐƠN |
| Thêm món | "+" (nhãn đọc màn hình: "Thêm Nộm sứa"), "Thêm vào tạm tính" | "+ Đặt", "ĐẶT MÓN" |
| Ưu đãi | – | NHẬN NGAY, XEM NGAY, XEM TẤT CẢ |
| Vị trí | Chỉ đường | Xem bản đồ, Gần bạn nhất |
| Liên hệ | LIÊN HỆ NHÀ HÀNG, "Hoặc Gọi Điện Trực Tiếp" | "Hoặc gọi *1986 để đặt bàn", GỬI THÔNG TIN |
| Giỏ | "1 phần · Xem tạm tính · 108.000 đ", "Lưu bill PDF", "Xóa tạm tính" | "1 MÓN · TẠM TÍNH", "LƯU VỀ MÁY", "Xoá hết tạm tính" |
| Đóng hoặc hủy | ✕ | "Đóng", "huỷ đặt bàn" / "Tiếp tục đặt bàn" |
| Thông báo nhanh (toast) | "Đã thêm Nộm sứa" | – |
| Kết quả rỗng | "Chưa tìm thấy món phù hợp." | – |
| Ghi chú giá | "Giá chưa bao gồm VAT", "100.000 đ / Đĩa · VAT 8%", "Danh sách tạm tính được lưu trên thiết bị của bạn." | "Đơn giá tạm tính chỉ mang tính chất tham khảo. Liên hệ hotline để Tự Do có thể tư vấn…", "Giá chưa gồm VAT." |
| Sau khi gửi đặt bàn | "Quý khách vui lòng điền đầy đủ thông tin đặt bàn, Quản lý sẽ liên hệ giữ bàn sau giây lát" | "…để nhân sự xác nhận" (trong Hỏi đáp) |

> **Quy luật về nút:**
> - Chữ trên nút luôn là **động từ + đối tượng** ("Đặt bàn", "Xem bản đồ"), có thể thêm "ngay" để thúc giục.
> - Hành động chính dùng chữ IN HOA. Hành động phụ dùng chữ thường.
> - Khi có lựa chọn thay thế thì luôn đặt cạnh nút chính một dòng nhỏ "Hoặc gọi…".

---

## 4. Mỗi đối tượng được trình bày bằng những thông tin gì

### 4.1 Món ăn

| Thông tin | Trên thẻ (danh sách) | Trong chi tiết | Ghi chú |
|---|---|---|---|
| Ảnh | HX: vuông nhỏ bên trái thẻ. TD: ảnh to phía trên thẻ, có watermark logo | Ảnh lớn, có bộ đếm "1/1" | |
| Tên | ✓ | ✓ | |
| Giá | HX: "280.000 đ" | ✓ | TD viết "389,000" (dấu phẩy, không có "đ"). **Không đúng chuẩn Việt Nam** |
| **Đơn vị tính** | HX: "/ Đĩa, / Nồi, / Cốc, / Lít, / Chai, / Lon, / 500ml, / 0.75L" | HX thêm "· VAT 8%" | Rất đáng học: cùng là bia nhưng có giá theo cốc, lít và chai |
| Mô tả | HX trang chủ: 1 câu | 2–3 đoạn | |
| Nhóm/danh mục | Tiêu đề nhóm và chip lọc | Đường dẫn (breadcrumb) "THỰC ĐƠN › MÓN MỚI" | HX: 7 nhóm. TD: 15+ nhóm (Combo, Món mới, Món nhậu, Đồ nướng, Thiết bàn, Rau xanh, Lẩu, Hải sản…) |
| Nhãn nổi bật | "Món nên thử", "Lẩu cho cả bàn", "Gợi ý gọi món" (trên banner) | – | Không có nhãn "Hết món" công khai |
| Thêm vào giỏ | Nút "+" / "+ Đặt" | Bộ tăng giảm số lượng − 1 + và nút "ĐẶT MÓN" | |
| Gợi ý thêm | – | "Tham khảo thêm" 7 món khác | |

**Combo** (Tự Do) là thẻ dọc, ảnh in sẵn danh sách món và dòng "4 – 6 người dùng". Tức là combo cho biết **số người phù hợp**.

### 4.2 Cơ sở / chi nhánh (Tự Do)

| Thông tin | Danh sách trang chủ | Trang Cơ sở | Chi tiết cơ sở |
|---|---|---|---|
| Ảnh đại diện | Thumbnail | Logo hoặc ảnh lớn | Ảnh bìa |
| Tên, mô tả 1 dòng | ✓ | ✓ | ✓ kèm slogan riêng ("Tự Do Chill") |
| **Trạng thái** | ĐANG MỞ / **HẾT BÀN** | ĐANG MỞ | ĐANG MỞ |
| **Giờ hoạt động** | – | "HOẠT ĐỘNG TỪ 11:00 - 24:00" | Trong bài viết |
| **Sức chứa · Diện tích · Số tầng** | – | 300 KHÁCH · 700 M2 · 3 TẦNG | 250 KHÁCH · 450 M2 · 2 TẦNG |
| Hotline | – | *1986 | *1986 |
| Hành động | Đặt bàn ngay · Xem bản đồ · Xem chi tiết | (như cột trái) | Đặt bàn ngay · **Xem thực đơn** · Xem bản đồ |
| Bài giới thiệu dài | – | – | **Mục lục** và từng khu: ban công tầng 2 ("hot booking"), tầng 1 khoảng 130 khách, tầng 2 khoảng 60–70 khách, **phòng VIP tầng 2 cho nhóm 20–30 khách**, cơ sở vật chất, nhân sự hỗ trợ đặt tiệc |

> Trang chi tiết cơ sở thực chất là **mô tả khu vực và sức chứa**. Đây đúng là dữ liệu "khu vực – bàn – số chỗ" mà F1.1.1 (sơ đồ bàn) và F1.0 (danh mục bàn/khu vực) của nhóm cần.

### 4.3 Ưu đãi

| Thông tin | Thẻ | Bài chi tiết |
|---|---|---|
| Ảnh poster | ✓ | ✓ |
| Tiêu đề (IN HOA, có emoji) | ✓ | ✓ |
| Mô tả 1 câu | ✓ | Câu dẫn in nghiêng |
| Ngày đăng | – | "7, THÁNG 10, 2026" |
| Đánh giá | – | ★★★★★ 5/5 |
| **Nội dung ưu đãi** | – | "Chọn 1 trong 2": tặng món cho hóa đơn ≥ 500.000đ, hoặc giảm 5% cho bàn ≥ 10 khách |
| **Thời hạn** | – | 07/10/2026 – 08/11/2026 |
| **Luật áp dụng** | – | 1 ưu đãi mỗi bàn/hóa đơn, không cộng dồn, không tách/gộp hóa đơn để hưởng thêm |
| Cột phải | – | "Tin mới lên", banner, "Bài viết khác" |

> Luật "một hóa đơn một ưu đãi, không cộng dồn" **trùng khớp** với QT-KQ-06 và QT-HD-02 của nhóm. Luật "không tách/gộp hóa đơn để tăng số lần áp dụng" là ý **nên bổ sung** vào F1.5.2 (tách hóa đơn).

### 4.4 Thành viên (Tự Do Club)

- Trang chủ chỉ có 1 khối: tên CLB, khẩu hiệu, lợi ích lớn nhất ("ưu đãi lên tới 15%") và nút THAM GIA NGAY.
- Nút "THAM GIA TỰ DO CLUB" được đặt cố định ở băng tiêu đề của **mọi trang con**.
- Trên web không có trang tài khoản. Các phần đăng ký, hạng và điểm không hiển thị công khai.

---

## 5. Luồng thao tác

### 5.1 Đặt bàn: so sánh 2 cách làm

| Bước | Hải Xồm (trang riêng) | Tự Do (modal) |
|---|---|---|
| Mở | Nút "ĐẶT BÀN NGAY" chuyển sang trang `datban.` | Nút "ĐẶT BÀN" ở bất kỳ đâu mở modal ngay trên trang |
| Thông tin khách | Tên Quý Khách*, Số điện thoại* (**kiểm tra định dạng số di động Việt Nam bằng regex**) | Nhóm "Thông tin của bạn": Tên của bạn, Số điện thoại |
| Thông tin bàn | Chọn cơ sở (9)* · Số lượng khách (− 0 +) · **Vị trí ngồi\*: Ngoài trời / Trong phòng** · Ngày giờ: **ô chữ tự do** "VD: 01/12 - 9h tối" · Ghi chú "(Gọi lại, in hóa đơn, sinh nhật, phòng riêng...)" | Nhóm "Thông tin đặt bàn": Lựa chọn cơ sở · Số lượng khách (− 1 +) · Ngày đặt (lịch, mặc định hôm nay) · Giờ đến (danh sách) · **Chọn ưu đãi** · Ghi chú |
| Kèm món | – | Nếu giỏ có món thì nút trong giỏ đổi thành "ĐẶT BÀN VỚI THỰC ĐƠN NÀY" |
| Gửi | ĐẶT BÀN | ĐẶT BÀN NGAY. Bên trái có link "Đóng" |
| Thoát giữa chừng | – | Hỏi lại: "huỷ đặt bàn" / "Tiếp tục đặt bàn" |
| Sau khi gửi | "Quản lý sẽ liên hệ giữ bàn sau giây lát" (chờ xác nhận bằng điện thoại) | Nhân sự gọi xác nhận |
| Đường thay thế | "Hoặc Gọi Điện Trực Tiếp 0886.700.800" | "Hoặc gọi *1986" |

> **Bài học cho F1.8.4 (Đặt bàn online):**
> - Lấy **cấu trúc 2 nhóm trường** và **bộ tăng giảm số khách** của Tự Do.
> - Lấy **ô chọn khu vực ngồi** và **gợi ý nội dung ghi chú** của Hải Xồm.
> - Lấy **kiểm tra số điện thoại** của Hải Xồm.
> - Lấy **lịch chọn ngày và danh sách giờ** của Tự Do. Ô ngày giờ gõ tự do của Hải Xồm là cách làm yếu, nên tránh.
> - Cả hai đều cho biết **yêu cầu cần được xác nhận** sau khi gửi. Điều này khớp với trạng thái `Chờ xác nhận` của nhóm (QT-KQ-07).
> - Nhóm cần thêm: khi chọn phòng VIP thì hiện thêm phần gói decor và tiền cọc (QT-BG-10, QT-HD-09).

### 5.2 Gọi món / tạm tính: menu.biahaixom.vn

```
Chọn chip danh mục hoặc gõ tìm ("bia", không có kết quả thì hiện "Chưa tìm thấy món phù hợp.")
  → bấm "+" trên thẻ
  → toast "Đã thêm Nộm sứa"
  → hiện thanh dính đáy màn hình: "1 phần · Xem tạm tính · 108.000 đ"
  → bấm vào thanh, mở modal "Món đã chọn":
       từng dòng: tên · "100.000 đ / Đĩa - VAT 8%" · − 1 +
       Tiền món 100.000 đ · VAT 8.000 đ · Tổng tạm tính 108.000 đ
       nút [Lưu bill PDF] [Xóa tạm tính] (Xóa thì hỏi lại để xác nhận)
       "Danh sách tạm tính được lưu trên thiết bị của bạn."
Bấm vào tên món thì mở modal chi tiết: ảnh, tên, giá/đơn vị · VAT, mô tả 2 câu, nút "Thêm vào tạm tính"
```

Tự Do làm gần giống. Khác ở chỗ giỏ là một **thẻ nổi ở mép phải màn hình** ("1 MÓN TẠM TÍNH 389,000"), và giỏ có nút "LƯU VỀ MÁY" để lưu ảnh tạm tính.

> **Bài học cho F1.8.5 (gọi món QR) và F1.2.2 (Order của bàn):**
> - Mẫu "**thẻ món + nút "+" + toast + thanh tóm tắt ở đáy + ngăn tạm tính**" dùng thẳng được.
> - Nhóm cần khác ở 3 điểm:
>   1. Món hết tồn khả dụng thì hiện nhãn "Hết" và khóa nút "+" (QT-KH-06).
>   2. Nút cuối là "Gửi món" thay cho "Lưu bill".
>   3. Dòng đã gửi hiện trạng thái `Chờ xác nhận` và cho tự hủy (QT-KQ-08).
> - Hải Xồm tách dòng VAT vì giá của họ chưa gồm thuế. Giá của quán nhóm **đã gồm thuế** (`00-tong-quan-quan-nhau.md` §3), nên chỉ học cách tách dòng tiền (Tiền món / Giảm giá / Phụ thu / Tổng), không thêm dòng VAT.

### 5.3 Tìm cơ sở (Tự Do)

Lọc khu vực ở panel trái (có số đếm) → danh sách bên phải tự cuộn tới khu vực đó → mỗi thẻ có 3 nút → "Xem chi tiết" mở trang cơ sở có mục lục → từ đó "Đặt bàn ngay" hoặc "Xem thực đơn".
Trên trang chủ còn có tab "**Gần bạn nhất**", dùng vị trí của người xem.

---

## 6. Form và cách kiểm tra dữ liệu

| Điểm | Ví dụ | Đánh giá |
|---|---|---|
| Placeholder thay cho nhãn | "Tên Quý Khách", "Số điện thoại" | Gọn, nhưng chữ gợi ý biến mất khi bắt đầu gõ. Nên giữ thêm **nhãn ở phía trên ô** như ô "Số lượng khách / Ngày đặt / Giờ đến" của Tự Do |
| Đánh dấu trường bắt buộc | Trang Liên hệ: "Tên của bạn\*", "Email\*", "Tiêu đề\*" | Dấu \* nằm trong placeholder, nên mất khi gõ |
| Nhóm trường | "Thông tin của bạn" / "Thông tin đặt bàn", có vạch cam bên trái | Rất tốt cho form dài |
| Bộ tăng giảm số lượng | − 1 + | Dùng tốt trên điện thoại, áp dụng cho cả số lượng món |
| Kiểm tra số điện thoại | Regex đầu số di động Việt Nam | Nên dùng |
| Ô số | Tự Do đặt SĐT là `type=number` | **Sai**: số 0 đầu bị mất. Nên dùng `type=tel` |
| Ghi chú có gợi ý | "(Gọi lại, in hóa đơn, sinh nhật, phòng riêng...)" | Gợi ý cho khách biết có thể yêu cầu những gì |
| Form theo chủ đề | Liên hệ chia tab: Kế toán - Tài chính / Hợp tác truyền thông / **Phản ánh khiếu nại**. Mỗi tab hiện đúng đầu mối (email hóa đơn, "*1986 nhánh 3") | Đúng người, đúng việc |
| Xác nhận trước thao tác phá hủy | Xóa tạm tính dùng `confirm()` của trình duyệt; hủy đặt bàn thì hỏi "huỷ đặt bàn / Tiếp tục đặt bàn" | Ý đúng. Nên làm hộp thoại riêng thay vì `confirm()` của trình duyệt |

---

## 7. Điều hướng

| Thành phần | Hải Xồm | Tự Do |
|---|---|---|
| Header desktop | Logo, XEM MENU, ĐẶT BÀN NGAY, dòng thông báo, cờ ngôn ngữ | Logo, HOTLINE \*1986, THỰC ĐƠN · CƠ SỞ · ƯU ĐÃI · LIÊN HỆ, ĐẶT BÀN |
| Header mobile | Giữ 2 nút, tách thành 2 hàng | ☰ · logo · nút gọi · ĐẶT BÀN. Menu ☰ phủ toàn màn hình, 4 mục chữ to ở giữa |
| Trang đang xem | – | Mục menu đang mở tô màu cam |
| Đường dẫn (breadcrumb) | – | "CƠ SỞ › CHỌN QUẬN / HUYỆN › 75 YÊN LÃNG", "TIN TỨC › ƯU ĐÃI" |
| Tab lọc dính | Chip danh mục (menu) | Thanh tab cam trên mọi trang danh sách |
| Nút nổi | Gọi (trái), Zalo và Messenger (phải) | Thẻ tạm tính (phải), nút lên đầu trang |
| Gợi ý đi tiếp | – | "Tham khảo thêm", "Tin mới lên", "Bài viết khác", banner "Đặt tiệc online" |
| Footer | Thông tin liên hệ | Link nhanh (Thực đơn, Hệ thống cơ sở, Ưu đãi, Liên hệ, **Hỏi đáp**), hotline, email, mạng xã hội |

> **Quy luật:** nút **Đặt bàn luôn nằm trong tầm mắt** ở mọi trang và mọi khổ màn hình. Với hệ thống của nhóm, mỗi vai trò cũng nên có **một hành động chính luôn hiện**:
> - Phục vụ: "Gọi món".
> - Thu ngân: "Thanh toán".
> - Khách: "Đặt bàn" hoặc "Gọi món".

---

## 8. Hiển thị trạng thái

| Trạng thái thấy được | Ở đâu | Cách hiển thị |
|---|---|---|
| ĐANG MỞ / HẾT BÀN | Thẻ cơ sở | Pill nhỏ màu xanh tươi; "HẾT BÀN" khác màu |
| Số cơ sở theo khu vực | Panel lọc | Số nằm bên phải tên khu vực |
| Số món và tổng tạm tính | Thanh hoặc thẻ nổi | "1 phần · 108.000 đ" |
| Đã thêm món | Toast | Biến mất sau vài giây |
| Không có kết quả | Danh sách món | Một dòng chữ xám |
| Trang không tồn tại | 404 | Minh họa nắp chai, nút "TRỞ VỀ TRANG CHỦ" |
| Thông báo khai trương / khuyến mãi | Header Hải Xồm | Ô đỏ có chữ chạy |

Bộ từ chỉ trạng thái của nhóm cần nhiều hơn hẳn:
- Bàn: Trống / Đã đặt / Đang phục vụ / Chờ thanh toán.
- Món: Chờ xác nhận / Đã gửi / Đang làm / Sắp trễ / Quá hạn / Đã ra / Đã hủy.
- Hóa đơn: Mở / Đã thanh toán / Đã hoàn.
- Decor: Chờ duyệt / Đã xác nhận / Hoàn tất.

Học cách của Tự Do: mỗi trạng thái là **một pill ngắn, IN HOA, một màu cố định**, và dùng **cùng một chữ** ở mọi màn hình.

---

## 9. Lỗi của hai trang cần tránh

| Lỗi | Trang | Vì sao nên tránh |
|---|---|---|
| Ảnh không có `alt` | biahaixom.vn | Người dùng trình đọc màn hình không biết ảnh là gì |
| Link "XEM MENU" mở file Google Drive | biahaixom.vn | Thoát khỏi trang và không thống nhất với `menu.` |
| Nút "ĐẶT BÀN NGAY" ở giữa trang lại là link gọi điện (`tel:`) | biahaixom.vn | Chữ trên nút không khớp với hành động |
| Ô ngày giờ đặt bàn gõ tự do | datban. | Không kiểm tra được, nhân viên phải đoán |
| Số lượng khách mặc định là 0 | datban. | Giá trị mặc định vô nghĩa |
| "15 CƠ SỞ" trên trang chủ nhưng Hỏi đáp viết "19 cơ sở" | quannhautudo.com | Số liệu mâu thuẫn |
| Khu vực tên "Chọn Quận / Huyện" (11 cơ sở) | quannhautudo.com | Chữ placeholder bị lọt thành dữ liệu thật |
| Giá "389,000" | quannhautudo.com | Sai định dạng Việt Nam. Nên viết **389.000 đ** |
| Chữ marquee "ƯU ĐÃI PROMOTION" lặp 36 lần trong mã HTML | quannhautudo.com | Trình đọc màn hình đọc lặp đi lặp lại |
| SĐT `type=number` | quannhautudo.com | Mất số 0 đầu, bàn phím điện thoại không phù hợp |
| Dùng `confirm()` của trình duyệt | cả hai | Không theo giao diện thương hiệu |

---

## 10. Áp dụng vào hệ thống quản lý quán nhậu (chưa thiết kế, chỉ ghi định hướng)

### 10.1 Quy ước viết chữ cho hệ thống

- **Phân hệ Khách hàng (F1.8.x):**
  - Xưng "bạn", giọng thân thiện vừa phải. Nằm giữa "Quý khách" của Hải Xồm và "anh em" của Tự Do.
  - Có thể dùng câu khẩu hiệu 2 vế ở tiêu đề.
- **Màn hình nhân viên:**
  - Chữ ngắn, động từ đứng đầu: "Xếp bàn", "Gửi bếp", "Thanh toán", "Duyệt".
  - Không dùng tiếng lóng hay emoji.
  - Thông báo lỗi nói rõ **nguyên nhân và cách xử lý**, ví dụ: "Mực hết hàng – còn 0 phần, chọn món khác".
- **Tiền:** viết `1.018.000 đ`. Đơn vị tính đi kèm giá ("/ Đĩa", "/ Chai", "/ Cốc").
- **Thuế và giảm giá:** giá của quán đã gồm thuế, nên ghi "Giá đã gồm thuế" và tách dòng Tiền món / Giảm giá / Phụ thu / Tổng.
- **Ưu đãi/voucher:** luôn đủ 4 phần: lợi ích, điều kiện, thời hạn, luật không cộng dồn.
- **Trước khi xóa hoặc hủy:** hộp thoại riêng, viết rõ hậu quả, hai nút "Hủy …" / "Giữ lại".

### 10.2 Nên mượn mẫu nào cho màn hình nào

| Màn hình của nhóm | Mẫu tham khảo |
|---|---|
| F1.8.4 Đặt bàn online | Modal Tự Do (2 nhóm trường, bộ tăng giảm, lịch, danh sách giờ, chọn ưu đãi) + chọn vị trí ngồi và gợi ý ghi chú của Hải Xồm + phần decor khi chọn phòng VIP |
| F1.8.5 Gọi món QR, F1.2.2 Order của bàn | menu.biahaixom.vn: chip, tìm kiếm, thẻ món có "+", toast, thanh tóm tắt ở đáy, ngăn tạm tính (không có dòng VAT vì giá đã gồm thuế) |
| F1.8.3 Ví voucher | Thẻ bài ưu đãi của Tự Do, rút gọn thành: tên, lợi ích, điều kiện, hạn dùng, trạng thái |
| F1.8.2 Tài khoản của tôi | Khối Tự Do Club: hạng, lợi ích lớn nhất, mức còn thiếu để lên hạng |
| F1.1.1 Sơ đồ bàn | Khối "15 cơ sở": khu vực bên trái có số đếm bàn trống, bàn bên phải có pill trạng thái |
| F1.3.2 Món, F1.3.1 Nhóm món | Các trường món lấy từ phân tích §4.1: ảnh, tên, nhóm, giá, đơn vị tính, mô tả ngắn, nhãn "nên thử" |
| Trang danh sách (hóa đơn, phiếu kho, nhân viên…) | Khung trang Tự Do: tiêu đề và hành động chính → thanh tab lọc dính → danh sách |
| Trạng thái rỗng, 404 | "Chưa tìm thấy món phù hợp." kèm một gợi ý hành động tiếp theo |
