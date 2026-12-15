# Phân tích giao diện tham khảo: Bia Hải Xồm và Quán Nhậu Tự Do

> Khảo sát ngày 10/12/2026, xem trên trình duyệt ở hai khổ màn hình: desktop 1440×900 và mobile 375×812.
> Màu, font và kích thước dưới đây lấy từ computed style của trang thật, không phải ước lượng bằng mắt.
> Tài liệu này chỉ dùng để học cách làm giao diện. Khi thiết kế cho hệ thống của nhóm **không** sao chép logo, tên, ảnh hay hình minh họa của hai thương hiệu.

| | biahaixom.vn | quannhautudo.com |
|---|---|---|
| Tính cách | Bia hơi Hà Nội truyền thống, mộc mạc, "khoe" người thật và món thật | Trẻ, nghịch, retro bao cấp kiểu "pop art", có kể chuyện |
| Kiểu trang | Landing page dài, dựng bằng page builder (8.281 px) | Trang chủ được code riêng, có hiệu ứng theo cuộn (6.446 px) |
| Mục tiêu chính | Gọi điện / đặt bàn / xem menu | Đặt bàn qua modal, chọn cơ sở, nhận ưu đãi, vào CLB thành viên |
| Trang thực đơn | `menu.biahaixom.vn`: giao diện kiểu app, sạch, rất đáng học | `thuc-don.htm`: lưới thẻ món, có tab danh mục dính (sticky) |

---

## 1. Bia Hải Xồm (biahaixom.vn)

### 1.1 Bảng màu

| Vai trò | Mã màu | Dùng ở đâu |
|---|---|---|
| Xanh lá chủ đạo | `#216B25` / `#216E40` | Nền các section lớn, nút "Đặt bàn ngay", footer |
| Xanh lá đậm (chữ) | `#105313`, `#0D450F` | Tiêu đề trên nền vàng |
| Xanh rêu | `#275C53` | Tiêu đề nhỏ trong khối "Nhậu an tâm…" |
| Vàng bia (header) | `#E2B239` | Nền header, các dải section vàng |
| Vàng nhấn | `#FFC107`, `#FFCF3F`, `#FFD75C` | Chữ nhấn trên nền xanh ("Thương Hiệu", "Chính hiệu"), nút pill |
| Đỏ cảnh báo | `#FF3E30` | Ô chữ chạy "KHAI TRƯƠNG 12/11" trên header |
| Cam nâu | `#BE600C` | Điểm nhấn phụ |
| Chữ thân | `#000`, `#565656`, chữ trắng trên nền xanh | |

Cấu trúc màu: **xanh lá và vàng xen kẽ theo từng section**, giống màu cốc bia và màu lá. Section nền xanh dùng chữ trắng kèm cụm nhấn màu vàng. Section nền vàng dùng chữ xanh đậm. Nền trắng chỉ xuất hiện ở lưới món ăn.

### 1.2 Typography

- **Product Sans Bold** cỡ 46–47px cho tiêu đề section kể chuyện, ví dụ *"Chất Lượng" làm nên "Thương Hiệu"*. Câu được tách làm hai: vế đầu màu trắng, vế sau màu vàng.
- **Anton** cỡ 58–76px, kiểu chữ cao và hẹp, dùng cho các câu "hô khẩu hiệu": *MÓN NHẬU "QUỐC DÂN"*, *" 1,2,3 Dôôô "*, *GẮN KẾT / TÌNH BẠN*.
- **Montserrat 700 IN HOA** cho tiêu đề dịch vụ (*DỊCH VỤ THƯỢNG HẠNG* 48px, nhãn BIA HƠI / MÓN ĂN 18px).
- **Jost 700** cho tên món (20px) và số hotline (50px).
- Roboto cho chữ thân.
- Tiêu đề hero là chữ serif in hoa nằm trong ảnh: *TỚI BẾN "CÙNG BẠN BÈ"*.
- Nhận xét: trang dùng tới 6 họ font. Nhìn thì sinh động nhưng thiếu nhất quán, đây là dấu hiệu của page builder.

### 1.3 Bố cục từng section (từ trên xuống)

1. **Header dính (sticky) nền vàng, cao khoảng 95px.** Trái là logo chữ viết tay. Tiếp theo là nút pill viền vàng "XEM MENU", nút chữ nhật xanh "ĐẶT BÀN NGAY", ô đỏ chạy chữ thông báo và cờ ngôn ngữ.
2. **Hero ảnh full-width:** nhóm khách thật nâng cốc bia, tiêu đề đặt chính giữa phía trên.
3. **Giới thiệu thương hiệu, 2 cột trên nền xanh.** Trái là ảnh người cầm cốc bia đã tách nền, kèm nhãn "Hotline: 0886.700.800" dạng pill vàng. Phải có eyebrow in nghiêng "Ra đời từ năm 1986 ——", tiêu đề hai màu, 2 đoạn văn và nút pill vàng.
4. **Danh sách cơ sở, nền xanh.** Mỗi dòng có icon 📍 đỏ, tiêu đề "Các cơ sở 'Chính hiệu'" và nút pill vàng "Chỉ đường".
5. **Mạng xã hội, nền vàng:** 3 cột Facebook / TikTok / YouTube, mỗi cột là icon lớn và nút xanh bo góc.
6. **Món nhậu "Quốc dân", nền trắng.** Lưới 4 thẻ: ảnh bo góc, ★★★★★ vàng, tên món, mô tả 2 dòng, nút pill vàng "XEM MENU".
7. **Banner "Chuẩn bia hơi Hà Nội":** ảnh thùng keg trong khung xanh bo góc lớn.
8. **Section "1,2,3 Dôôô", nền xanh có hoa văn mờ.** Trái là 3 ý, mỗi ý gồm icon tròn vàng, tiêu đề xanh rêu và mô tả. Phải là 2 ảnh cụng ly xếp chồng lệch nhau.
9. **Hotline đặt bàn:** ảnh nội thất phủ lớp tối, icon điện thoại, số lớn 50px, nút "LIÊN HỆ NHÀ HÀNG".
10. **Dịch vụ thượng hạng, nền xanh:** 4 cột, mỗi cột là icon nét trắng, nhãn vàng in hoa và mô tả ngắn. Bên dưới là cụm ảnh món đã tách nền.
11. **"Sợi dây gắn kết tình bạn":** ảnh lớn full-width chụp hai người cười, chữ Anton chồng lên.
12. **Footer xanh:** logo, "Về chúng tôi", bảng địa chỉ / website / email / hotline, dòng copyright.

### 1.4 Thành phần UI

- **Nút pill:** bo tròn hoàn toàn, nền vàng chữ xanh đậm, hoặc viền vàng chữ xanh. Chữ in hoa cỡ nhỏ khoảng 12px, đậm.
- **Nút hình chữ nhật xanh:** chỉ dùng cho "ĐẶT BÀN NGAY", là CTA mạnh nhất.
- **Cụm liên hệ nổi (floating):** điện thoại ở góc dưới trái (tròn, viền vàng, có hiệu ứng rung). Zalo và Messenger ở góc dưới phải. Kiểu này rất phổ biến với nhà hàng Việt.
- **Ảnh:** dùng người thật, ảnh món đã tách nền, bo góc khoảng 12–16px.
- **Trang trí:** đường kẻ ngang nhỏ màu vàng làm vạch phân cách và kèm eyebrow. Nền xanh phủ hoa văn chìm.

### 1.5 Mobile

- Header tách thành 2 hàng: logo cùng "XEM MENU", rồi "ĐẶT BÀN NGAY" cùng thông báo đỏ.
- Các section 2 cột xếp dọc. Nút liên hệ nổi vẫn giữ.
- Ảnh hero bị cắt khá thấp.

### 1.6 Trang thực đơn menu.biahaixom.vn (đáng học nhất cho dự án)

- Font **Be Vietnam Pro** (hiển thị tiếng Việt rất tốt). Nền kem `#FAFAF6`, chữ xanh `#164832`.
- Header xanh mảnh cao 68px, đặt trong biến CSS `--menu-header-height`.
- **Hero dạng thẻ bo góc**, chia đôi. Trái là nền xanh với chữ trắng "Thực đơn Hải Xồm" (76px/700) và ghi chú "Giá chưa bao gồm VAT". Phải là carousel "Món nên thử" có nút "Xem món" vàng.
- Dải chữ chạy (marquee) màu đỏ nhạt liệt kê món nên thử.
- **Thanh tìm kiếm cùng hàng chip danh mục dính** khi cuộn. Chip có radius 22px, padding 9×14, cỡ 15px. Chip đang chọn nền vàng `#FFCC02`, chip thường nền trắng viền `#CDD8CE`. Nút tìm kiếm là hình tròn xanh.
- **Thẻ món nằm ngang.** Thẻ trắng radius 13px, viền 1px `#DCE2D8`, không đổ bóng. Bên trong là ảnh vuông nhỏ bo 9px, tên món đậm, giá kèm đơn vị ("280.000 đ / Đĩa", "15.000 đ / Cốc") và nút "+" tròn xanh nhạt để thêm món.
- Lưới 3 cột trên desktop, nhóm theo danh mục, mỗi nhóm có tiêu đề H2.

---

## 2. Quán Nhậu Tự Do (quannhautudo.com)

### 2.1 Bảng màu

| Vai trò | Mã màu | Dùng ở đâu |
|---|---|---|
| Xanh rừng (nền chính) | `#1B4E30` | Header, nền hero, nền section, màu chữ thương hiệu |
| Xanh đậm hơn | `#143D25`, `#0F361F` | Chữ tiêu đề, màn hình loading, footer |
| Cam hổ phách (nhấn) | `#FFA827` | Viền nút, số hotline, nền section "Chuỗi quán nhậu số 1", panel cơ sở |
| Cam đỏ | `#F87C37` | Điểm nhấn phụ |
| Xanh lá tươi | `#23C446` | Nhãn trạng thái "ĐANG MỞ" |
| Nền sáng | `#FFFFFF`, `#F5F5F5`, `#FFFBF4` (kem) | Thẻ, nền danh sách |
| Chữ | `#222`, `#666`, `#777` | Chữ thân và chữ phụ |

Cấu trúc màu: chỉ có **2 màu thương hiệu là xanh rừng đậm và cam hổ phách**, cộng với thang xám trung tính. Màu dùng có kỷ luật hơn Hải Xồm nhiều. Nền xanh còn phủ một lớp texture giấy cũ.

### 2.2 Typography

- **Tilt Warp**, font display bo tròn và mập, cỡ 54–70px cho tiêu đề section: *Món mới ra lò*, *15 CƠ SỞ*, *Chuỗi quán nhậu số 1 Hà Nội*, *Dịch vụ tiệc tùng hết nấc*.
- **Oswald Stencil**, chữ stencil kiểu khẩu hiệu bao cấp, cỡ 64.8px: *ANH EM CÙNG THUYỀN ẮT NHIỀU ƯU ĐÃI*.
- **Plus Jakarta Sans** (Medium / SemiBold / Bold / Italic) cho toàn bộ chữ thân, nav, nút và thẻ.
- Tổng cộng 3 họ font với vai trò rõ ràng: display, khẩu hiệu, thân. Hệ chữ này có hệ thống hơn Hải Xồm.

### 2.3 Bố cục từng section

0. **Màn hình loading** nền xanh, logo ở giữa, thanh tiến trình cam và phần trăm.
1. **Header dính nền xanh.** Trái là logo ★ "QUÁN NHẬU TỰ DO" và "HOTLINE \*1986" màu cam. Phải là menu chữ in hoa (THỰC ĐƠN, CƠ SỞ, ƯU ĐÃI, LIÊN HỆ) và nút viền cam "ĐẶT BÀN" (viền 2px `#FFA827`, radius 10px, padding 12×22).
2. **Hero minh họa vẽ tay** kiểu pop-art retro: loa phường, TV đời cũ, ghế vàng, chai bia, cờ đỏ "Mãi là bạn thân của BIA". Nhiều lớp hình chuyển động parallax.
3. **"Món mới ra lò": carousel thẻ món** (Swiper). Ảnh món trên nền xanh có watermark logo. Phần info trắng bo góc dưới 10px gồm tên, giá và nút "+ Đặt". Có mũi tên trái/phải và chấm phân trang. Cuối section là nút viền cam "XEM THỰC ĐƠN".
4. **"15 CƠ SỞ": khối master–detail.**
   - Panel trái nền cam: tiêu đề lớn, mô tả, danh sách khu vực (Ba Đình, Chọn Quận / Huyện, Ocean Park…) kèm số lượng.
   - Panel phải nền trắng, cuộn riêng: thẻ từng cơ sở gồm thumbnail có nhãn "ĐANG MỞ", tên, địa chỉ và 3 nút xám "Đặt bàn ngay / Xem bản đồ / Xem chi tiết".
5. **Dải marquee nghiêng nền cam:** "PROMOTION ⊛ ƯU ĐÃI" chạy ngang, phân cách section kiểu băng rôn.
6. **Ưu đãi: carousel thẻ bài viết.** Mỗi thẻ có ảnh, tiêu đề in hoa đậm, mô tả xám, icon cốc bia và link "NHẬN NGAY". Có nút "XEM TẤT CẢ".
7. **"Chuỗi quán nhậu số 1 Hà Nội" và "Dịch vụ tiệc tùng hết nấc"**, nền cam. Đây là section ghim (pin) theo cuộn bằng GSAP ScrollTrigger. Trái là tiêu đề cùng checklist có icon ✓ tròn. Phải là cụm vật thể 3D (ghế, chai, loa, mic) bay vào khi cuộn.
8. **Tự Do Club:** huy hiệu tròn hai bên, tiêu đề stencil, mô tả ưu đãi thành viên (giảm tới 15%), nút "THAM GIA NGAY". Bên dưới là gallery ảnh quán trượt ngang.
9. **Footer xanh** chia 4 cột: logo kèm nút "ĐẶT BÀN", link, hotline/email và icon mạng xã hội. Có nút tròn cam "lên đầu trang".

### 2.4 Thành phần UI

- **Nút chính:** nền trong suốt, viền 2px cam, chữ trắng in hoa, radius 10px. Phiên bản đặc (nền cam chữ tối) dùng trong modal và trang 404.
- **Modal đặt bàn** (mở từ mọi nút "ĐẶT BÀN"):
  - Thẻ trắng có viền trên màu cam và mép dưới răng cưa như vé hoặc hóa đơn. Tiêu đề "Đặt bàn" màu xanh.
  - Các nhóm trường có nhãn với vạch cam bên trái: "Thông tin của bạn" (tên, SĐT), rồi "Thông tin đặt bàn" (cơ sở, số khách dạng stepper − 1 +, ngày, giờ, ưu đãi, ghi chú).
  - Chân modal có link "Đóng" bên trái và nút cam "ĐẶT BÀN NGAY" bên phải.
- **Nhãn trạng thái** dạng pill nhỏ màu xanh tươi, ví dụ "● ĐANG MỞ".
- **Trang 404 có thương hiệu:** nắp chai bia méo in số "404" và nút "TRỞ VỀ TRANG CHỦ".
- **Trang thực đơn:**
  - Banner xanh chứa tiêu đề cam "Thực đơn" và ô tìm kiếm tối bo tròn.
  - Thanh tab danh mục nền cam dính dưới header, gồm 15+ tab chữ in hoa (TẤT CẢ, COMBO, MÓN MỚI, MÓN NHẬU, ĐỒ NƯỚNG, LẨU, HẢI SẢN…).
  - Lưới 4 cột thẻ dọc cho Combo. Lưới 3 cột thẻ ngang (ảnh trái, tên, giá, nút "+ Đặt") cho các món còn lại.

### 2.5 Hiệu ứng và thư viện

- jQuery và **Swiper** cho carousel.
- **GSAP + ScrollTrigger**, ScrollMagic, TweenMax: ghim section, vật thể bay vào.
- **Splitting.js** để tách chữ theo ký tự.
- WOW.js (hiện dần khi cuộn), parallax.js, jquery.marquee (băng chữ chạy), Select2 (dropdown chọn cơ sở), GLightbox (xem ảnh).

### 2.6 Mobile

- Header thu gọn thành menu hamburger, logo, nút gọi tròn và nút viền "ĐẶT BÀN".
- Carousel hiện 1 thẻ và thò một phần thẻ kế tiếp để gợi ý vuốt.
- Chữ trong thẻ lớn và dễ bấm. Hiệu ứng 3D vẫn giữ nhưng nhẹ hơn.

---

## 3. So sánh nhanh

| Tiêu chí | Hải Xồm | Tự Do | Nên học bên nào |
|---|---|---|---|
| Hệ màu | Xanh + vàng, nhiều sắc độ, hơi lộn xộn | Xanh rừng + cam, rất kỷ luật | **Tự Do** (ít màu, vai trò rõ) |
| Font | 6 họ, không nhất quán | 3 họ, phân vai rõ | **Tự Do** |
| Hình ảnh | Ảnh thật của người và món, gần gũi | Minh họa vẽ tay, cá tính | Tùy mục đích: trang khách dùng ảnh thật |
| Dẫn hướng hành động (CTA) | Rất nhiều lối liên hệ: gọi, Zalo, Messenger, đặt bàn | Một luồng đặt bàn qua modal có cấu trúc | Kết hợp cả hai |
| Thực đơn | menu.biahaixom: sạch, kiểu app, chip, nút "+" | Tab dính, nhãn "+ Đặt", combo | **Hải Xồm** cho bố cục, **Tự Do** cho tab dính |
| Form | Không có form trên trang (chuyển sang trang con) | Modal đặt bàn rất tốt | **Tự Do** |
| Hiển thị trạng thái | Không có | Nhãn "ĐANG MỞ", số cơ sở theo khu vực | **Tự Do** |
| Hiệu năng | Nhẹ hơn | Nặng: loading screen, 20+ script | **Hải Xồm** |

---

## 4. Hướng kết hợp cho hệ thống quản lý quán nhậu của nhóm

Hệ thống có 2 kiểu màn hình khác nhau, nên lấy cảm hứng ở mức độ khác nhau:

- **Phân hệ Khách hàng (NV05, mobile web):** cần cá tính thương hiệu, có thể mạnh tay hơn.
- **Màn hình nhân viên** (Phục vụ, Bếp/bar, Thu ngân, Kho, Quản lý): cần rõ ràng, nhanh và ít hiệu ứng. Nên học theo phong cách "app" của menu.biahaixom.vn.

### 4.1 Design token đề xuất (bản nháp, quán hư cấu "Sông Quê")

| Token | Giá trị gợi ý | Nguồn cảm hứng |
|---|---|---|
| `--color-primary` | xanh rừng khoảng `#1B4E30` | Tự Do (cả hai bên đều dùng xanh lá) |
| `--color-primary-ink` | `#143D25` | Tự Do |
| `--color-accent` | vàng bia / hổ phách khoảng `#FFB627` | Pha giữa `#FFC107` (Hải Xồm) và `#FFA827` (Tự Do) |
| `--color-surface` | kem `#FAFAF6` | menu.biahaixom |
| `--color-card` | `#FFFFFF`, viền `#DCE2D8` | menu.biahaixom |
| `--color-text` / `--color-muted` | `#222` / `#666` | Tự Do |
| `--color-ok` / `--color-warn` / `--color-danger` | xanh tươi / vàng / đỏ | Khớp trạng thái món: đúng hạn, ≥80% thời gian chuẩn, quá hạn (QT-BG-09) |
| Font thân | **Be Vietnam Pro** | menu.biahaixom: dấu tiếng Việt chuẩn, miễn phí |
| Font display | 1 font tròn và mập (kiểu Tilt Warp) **chỉ** cho tiêu đề trang khách | Tự Do |
| Radius | chip 22px, thẻ 12–13px, nút 10px | menu.biahaixom + Tự Do |

### 4.2 Lấy gì từ mỗi bên

**Từ Hải Xồm**

- Thẻ món nằm ngang (ảnh nhỏ, tên, giá kèm đơn vị, nút "+") cho màn hình gọi món của phục vụ và gọi món QR của khách.
- Chip danh mục và ô tìm kiếm dính khi cuộn.
- Giá ghi theo dạng "đ / Đĩa", "đ / Cốc", "đ / Chai", khớp với đơn vị tính trong thực đơn của nhóm.
- Ảnh thật của món và không khí quán cho trang khách.
- Cụm nút liên hệ nhanh (gọi, Zalo) trên mobile web của khách.
- Xen kẽ nền xanh và nền sáng giữa các section để chia nhịp trang.

**Từ Tự Do**

- Chỉ dùng 2 màu thương hiệu cộng thang xám, và 2–3 font có vai trò rõ.
- **Modal đặt bàn** chia nhóm trường (thông tin khách, thông tin đặt bàn), có stepper số khách và chọn ưu đãi. Mẫu này dùng thẳng được cho form đặt bàn online (NV05), chỉ cần thêm chọn phòng VIP và gói decor (QT-BG-10…12).
- Khối master–detail kiểu "15 cơ sở" cho các màn hình quản lý: danh sách khu vực hoặc bàn bên trái, chi tiết bên phải.
- Nhãn trạng thái pill ("ĐANG MỞ") cho trạng thái bàn (Trống / Đang phục vụ / Đã đặt), trạng thái món và trạng thái hóa đơn.
- Tab danh mục dính nền màu cho thực đơn dài.
- Thẻ hạng thành viên kiểu "Tự Do Club" cho ví voucher và hạng Bạc/Vàng của khách (QT-KQ).
- Trang 404 và các trạng thái rỗng có minh họa riêng.

**Không nên lấy**

- Màn hình loading, hiệu ứng ghim cuộn và vật thể 3D (GSAP): nặng và không hợp với màn hình nghiệp vụ.
- 6 họ font của Hải Xồm.
- Ô chữ chạy đỏ trên header.
- Các thư viện jQuery cũ.

### 4.3 Phác bố cục (chưa làm giao diện)

- **Trang khách (mobile web):** header xanh có logo, nút "Đặt bàn" viền vàng và icon tài khoản. Hero ảnh thật. Tiếp theo là "Món nên thử" dạng carousel thẻ, khối hạng thành viên và voucher, danh sách cơ sở có trạng thái. Footer xanh. Đặt bàn mở modal.
- **Màn hình gọi món (phục vụ / QR):**
  - Nền kem, ô tìm kiếm cùng chip danh mục dính.
  - Lưới thẻ món ngang có nút "+". Món hết hàng thì làm mờ và gắn nhãn "Hết" (kiểm tra tồn khả dụng theo QT-KH-06).
  - Thanh giỏ món dính ở đáy màn hình.
- **Màn hình bếp/bar:** thẻ phiếu món theo cột. Viền và nhãn trạng thái đổi xanh → vàng → đỏ theo hạn ra món. Chữ lớn, không hiệu ứng.
- **Màn hình quản lý / thu ngân:** sidebar xanh đậm, vùng nội dung nền kem. Sơ đồ bàn dạng lưới thẻ có nhãn trạng thái. Chi tiết hóa đơn dùng mẫu master–detail.
