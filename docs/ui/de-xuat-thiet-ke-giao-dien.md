# Đề xuất thiết kế giao diện hệ thống quản lý quán nhậu Sông Quê

> Tài liệu chốt **cách nhóm sẽ thiết kế giao diện**. Nó gồm bộ quy chuẩn (màu, font, khoảng cách, thành phần), cách trình bày từng loại màn hình, cách viết chữ và quy trình làm.
>
> **Nguồn:** kết hợp hai trang tham khảo đã phân tích.
> - [phan-tich-giao-dien-tham-khao.md](phan-tich-giao-dien-tham-khao.md): màu, font, bố cục thị giác.
> - [phan-tich-noi-dung-va-luong-thao-tac.md](phan-tich-noi-dung-va-luong-thao-tac.md): nội dung, cách trình bày thông tin, luồng thao tác.
>
> Số liệu, trạng thái, mã màn hình và mã quy tắc lấy từ bộ khảo sát `docs/survey/`.
>
> **Quy ước:** "Sông Quê" là quán hư cấu. Thiết kế **không dùng** logo, tên, ảnh hay hình minh họa của Bia Hải Xồm và Quán Nhậu Tự Do; chỉ học cách làm.

---

## Mục lục

1. [Định hướng chung](#1-định-hướng-chung)
2. [Màu sắc](#2-màu-sắc)
3. [Chữ (typography)](#3-chữ-typography)
4. [Khoảng cách, lưới, bo góc, đổ bóng, icon](#4-khoảng-cách-lưới-bo-góc-đổ-bóng-icon)
5. [Thành phần giao diện (component)](#5-thành-phần-giao-diện-component)
6. [Nhãn trạng thái](#6-nhãn-trạng-thái)
7. [Khung trang theo thiết bị](#7-khung-trang-theo-thiết-bị)
8. [Thiết kế từng phân hệ và màn hình](#8-thiết-kế-từng-phân-hệ-và-màn-hình)
9. [Cách trình bày thông tin của từng đối tượng](#9-cách-trình-bày-thông-tin-của-từng-đối-tượng)
10. [Luồng thao tác chính](#10-luồng-thao-tác-chính)
11. [Form và kiểm tra dữ liệu](#11-form-và-kiểm-tra-dữ-liệu)
12. [Điều hướng](#12-điều-hướng)
13. [Phản hồi, trạng thái rỗng, lỗi](#13-phản-hồi-trạng-thái-rỗng-lỗi)
14. [Cách viết chữ (văn phong và microcopy)](#14-cách-viết-chữ-văn-phong-và-microcopy)
15. [Hình ảnh và hiệu ứng](#15-hình-ảnh-và-hiệu-ứng)
16. [Khả năng tiếp cận và hiển thị trên nhiều màn hình](#16-khả-năng-tiếp-cận-và-hiển-thị-trên-nhiều-màn-hình)
17. [Những điều không làm](#17-những-điều-không-làm)
18. [Quy trình thiết kế và thứ tự làm](#18-quy-trình-thiết-kế-và-thứ-tự-làm)
19. [Checklist duyệt một màn hình](#19-checklist-duyệt-một-màn-hình)

---

## 1. Định hướng chung

### 1.1 Công thức kết hợp

> **Lấy "hồn" của Bia Hải Xồm và "khung" của Quán Nhậu Tự Do.**

| Lấy từ Bia Hải Xồm | Lấy từ Quán Nhậu Tự Do |
|---|---|
| Ảnh thật của món và không khí quán | Mọi trang theo cùng một khung |
| Giọng văn gần gũi, khẩu hiệu hai vế | Chỉ 2 màu thương hiệu, có kỷ luật |
| Trang thực đơn kiểu app: nút lọc, thẻ món ngang có "+", thanh tạm tính ở đáy | Form đặt bàn chia nhóm, có nút −/+ |
| Giá kèm đơn vị tính | Nhãn trạng thái màu cố định |
| | Ưu đãi ghi đủ điều kiện và thời hạn |

### 1.2 Hai lớp giao diện, một bộ quy chuẩn

| | Lớp **Khách hàng** | Lớp **Nhân viên** |
|---|---|---|
| Phân hệ | Khách hàng (F1.8.1–F1.8.5) | Quản lý, Phục vụ, Bếp và bar, Thu ngân, Kho |
| Mục tiêu | Khách thích, muốn đặt bàn và gọi món | Nhanh, ít sai, đọc được ngay giữa giờ đông khách (18:00–21:30) |
| Thiết bị | Trình duyệt điện thoại, không cần cài (NFR-11) | Phục vụ dùng máy tính bảng (NFR-09). Bếp/bar dùng màn hình cố định. Thu ngân, kho, quản lý dùng máy tính |
| Mức trang trí | Vừa: có ảnh thật, tiêu đề lớn | Tối thiểu: không ảnh trang trí, không hiệu ứng |
| Giọng văn | Thân thiện, xưng "bạn" | Ngắn, động từ đứng đầu |

Cả hai lớp dùng **chung màu, font, khoảng cách, thành phần và nhãn trạng thái**. Nhờ vậy quán nhìn thống nhất, và nhóm chỉ phải làm một bộ thành phần.

### 1.3 Năm nguyên tắc

1. **Một màn hình, một việc chính.** Mỗi màn hình chỉ có **một** nút màu vàng, là hành động chính của màn đó.
2. **Trạng thái luôn nhìn thấy.** Bàn, món, hóa đơn, đặt bàn đều có nhãn trạng thái. Cùng một trạng thái thì dùng cùng một chữ và một màu ở mọi nơi.
3. **Số liệu đọc được ngay.** Tiền, giờ, số lượng dùng chữ số đều cột, căn phải trong bảng, và luôn kèm đơn vị.
4. **Đúng người, đúng chức năng.** Menu chỉ hiện chức năng của vai trò đang đăng nhập (NFR-01). Không chỉ ẩn nút; quyền được kiểm tra ở tầng nghiệp vụ.
5. **Không làm khách hay nhân viên phải đoán.** Form có nhãn rõ, mặc định hợp lý, báo lỗi kèm cách sửa, và luôn có đường thay thế (gọi điện, hỏi quản lý ca).

---

## 2. Màu sắc

### 2.1 Màu thương hiệu và màu nền

| Token | Mã màu | Dùng cho | Nguồn cảm hứng |
|---|---|---|---|
| `--brand-700` | `#143D25` | Chữ tiêu đề trên nền sáng, thanh bên khi được chọn | Tự Do |
| `--brand-600` | `#1B4E30` | **Màu chính**: thanh trên cùng, thanh bên, băng tiêu đề trang, nút phụ dạng viền | Tự Do (cả hai đều dùng xanh lá) |
| `--brand-500` | `#2A6B45` | Hover của các phần tử xanh | – |
| `--brand-100` | `#E6EFE9` | Nền nút "+" của thẻ món, nền dòng đang chọn | menu Hải Xồm |
| `--accent-500` | `#FFB627` | **Màu nhấn**: nút hành động chính, nút lọc đang chọn, vạch nhấn nhỏ | Pha `#FFC107` (Hải Xồm) và `#FFA827` (Tự Do) |
| `--accent-600` | `#E89E0C` | Hover và nhấn của nút vàng | – |
| `--accent-100` | `#FFF4D6` | Nền dải thông báo nhẹ | – |
| `--bg` | `#FAFAF6` | Nền trang (màu kem) | menu Hải Xồm |
| `--surface` | `#FFFFFF` | Nền thẻ, bảng, hộp thoại | – |
| `--border` | `#DCE2D8` | Viền thẻ, đường kẻ bảng | menu Hải Xồm |
| `--border-strong` | `#CDD8CE` | Viền ô nhập, viền nút lọc thường | menu Hải Xồm |
| `--text` | `#222222` | Chữ chính | Tự Do |
| `--text-muted` | `#666666` | Chữ phụ, mô tả, nhãn ô nhập | Tự Do |
| `--text-on-brand` | `#FFFFFF` | Chữ trên nền xanh | – |
| `--text-on-accent` | `#143D25` | Chữ trên nút vàng (**không** dùng chữ trắng trên vàng) | menu Hải Xồm |

**Tỷ lệ sử dụng màu:**
- Khoảng 70% là nền kem và trắng.
- Khoảng 20% là xanh: thanh trên cùng, thanh bên, băng tiêu đề.
- Khoảng 10% là vàng: chỉ cho hành động chính và điểm nhấn.

Ở **lớp nhân viên** chỉ dùng xanh cho thanh trên cùng và thanh bên. Nội dung luôn đặt trên nền sáng.

### 2.2 Màu trạng thái (tách riêng khỏi màu thương hiệu)

| Ý nghĩa | Token | Nền nhãn | Chữ/viền | Viền thẻ ở màn bếp |
|---|---|---|---|---|
| Ổn, xong, còn chỗ | `--success` | `#E3F4E8` | `#1E7A3C` | `#2E9E4F` |
| Thông tin, đã đặt, đang làm | `--info` | `#E4EEFB` | `#1D5FB8` | `#2F74D0` |
| Cảnh báo, sắp trễ, cận hạn, chờ | `--warning` | `#FFF1CC` | `#8A5A00` | `#F2A900` |
| Lỗi, quá hạn, hết hạn, hủy | `--danger` | `#FDE7E5` | `#B3261E` | `#D93025` |
| Trung tính, chưa bắt đầu, đã kết thúc | `--neutral` | `#EEEEEA` | `#555555` | `#9A9A94` |

**Quy tắc:**
- Màu trạng thái **chỉ** dùng để báo trạng thái, không dùng để trang trí.
- Vàng thương hiệu (`--accent`) và vàng cảnh báo (`--warning`) phải phân biệt được. Nhãn cảnh báo có **nền nhạt và chữ nâu**, còn nút vàng là **khối đặc**.
- Không bao giờ báo trạng thái **chỉ bằng màu**. Luôn có chữ, và có thể thêm icon (xem §16).

### 2.3 Chế độ tối

- **Bắt buộc** cho màn bếp và bar (F1.2.4), vì màn hình bật cả buổi tối và cần chói ít.
  - Nền `#101814`, thẻ `#1A2620`, chữ `#F2F2EE`.
  - Viền trạng thái giữ nguyên mã ở cột "Viền thẻ ở màn bếp" của §2.2.
  - Máy bếp và máy bar dùng nền tối ở mọi màn, nên nền nhãn và chữ trạng thái cũng có bản tối (`frontend/src/styles/tokens.css`). Chữ màu thương hiệu dùng `--text-brand`, `--text-brand-2`, không dùng thẳng `--brand-*`.
- Các màn khác **chưa cần**. Nếu có thời gian thì làm theo cùng bảng token, đổi giá trị trong `@media (prefers-color-scheme: dark)`.

### 2.4 Độ tương phản (WCAG AA)

| Cặp màu | Tỷ lệ xấp xỉ | Đạt |
|---|---|---|
| Chữ trắng trên `#1B4E30` | ≈ 9,6 : 1 | ✓ |
| Chữ `#143D25` trên nút `#FFB627` | ≈ 6,9 : 1 | ✓ |
| `#222` trên `#FAFAF6` | ≈ 15 : 1 | ✓ |
| `#666` trên `#FAFAF6` | ≈ 5,5 : 1 | ✓ (chữ thường) |
| Chữ trắng trên `#FFB627` | ≈ 1,8 : 1 | ✗ **Cấm dùng** |

---

## 3. Chữ (typography)

### 3.1 Font

| Vai trò | Font | Ghi chú |
|---|---|---|
| Toàn hệ thống | **Be Vietnam Pro** (Google Fonts, miễn phí) | Thiết kế cho tiếng Việt, dấu không bị lệch. Nạp các độ đậm 400, 500, 600, 700, 800 |
| Dự phòng | `"Segoe UI", Roboto, Arial, sans-serif` | Dùng khi chưa tải được font |
| Số liệu | Cùng font, bật `font-variant-numeric: tabular-nums` | Tiền và số lượng thẳng cột trong bảng và hóa đơn |
| In hóa đơn 80 mm | Be Vietnam Pro hoặc font hệ thống của máy in, **phải in thử** | NFR-08: không lỗi phông tiếng Việt |

**Chỉ dùng một họ font.**
- Không dùng 6 họ font như Hải Xồm.
- Không thêm font "khẩu hiệu" như Tự Do.
- Tiêu đề trang khách hàng dùng độ đậm 800 để có cá tính mà không cần font thứ hai.

### 3.2 Thang cỡ chữ

| Token | Cỡ / dòng | Độ đậm | Dùng cho |
|---|---|---|---|
| `display` | 40 / 48 (điện thoại 32 / 40) | 800 | Tiêu đề hero trang khách |
| `h1` | 28 / 36 | 700 | Tiêu đề trang |
| `h2` | 22 / 30 | 700 | Tiêu đề nhóm ("Bán chạy", "Tầng 1") |
| `h3` | 18 / 26 | 600 | Tên thẻ, tiêu đề hộp thoại |
| `body` | 16 / 24 | 400 | Chữ thường, ô nhập |
| `body-sm` | 14 / 20 | 400–500 | Mô tả, chữ phụ, ô bảng |
| `caption` | 12 / 16 | 500–600 | Nhãn trạng thái (IN HOA, giãn chữ 0.02em), ghi chú nhỏ |
| `kds` | 24–32 | 700 | Tên món trên màn bếp và bar (đọc từ 2–3 m) |
| `money-lg` | 28 / 36 | 700 | Tổng tiền ở màn thanh toán |

**Quy tắc:**
- Ô nhập trên điện thoại tối thiểu 16px, để trình duyệt không tự phóng to.
- Chữ IN HOA **chỉ** dùng cho nhãn trạng thái và nút hành động chính của trang khách. Tiêu đề và nội dung viết hoa chữ đầu câu.
- Một đoạn văn không rộng quá khoảng 70 ký tự mỗi dòng.

### 3.3 Định dạng số và thời gian (NFR-08)

| Loại | Định dạng | Ví dụ |
|---|---|---|
| Tiền | `#.##0 đ`, dấu chấm phân cách hàng nghìn, cách một khoảng trước "đ" | `1.018.000 đ` |
| Giá kèm đơn vị | `giá / đơn vị` | `45.000 đ / Lít`, `280.000 đ / Đĩa`, `25.000 đ / Chai` |
| Số âm (giảm giá) | Dấu trừ ở đầu | `−32.000 đ` |
| Ngày | `dd/MM/yyyy` | `14/11/2026` |
| Giờ | `HH:mm` | `20:31` |
| Thời lượng còn lại | `mm:ss` hoặc "còn 4 phút" | `03:12` |
| Số lượng | Số kèm đơn vị | `186 chai`, `2 phần` |

Giá niêm yết **đã gồm thuế** (tổng quan, §3). Vì vậy hóa đơn và tạm tính **không** tách dòng thuế. Chỉ ghi chú "Giá đã gồm thuế".

---

## 4. Khoảng cách, lưới, bo góc, đổ bóng, icon

### 4.1 Khoảng cách: bước 4px

| Token | px | Dùng cho |
|---|---|---|
| `space-1` | 4 | Khoảng giữa icon và chữ |
| `space-2` | 8 | Khoảng trong nhãn, giữa các nút lọc |
| `space-3` | 12 | Khoảng trong thẻ món |
| `space-4` | 16 | Lề hai bên trên điện thoại, khoảng giữa các thẻ |
| `space-6` | 24 | Khoảng trong thẻ lớn, hộp thoại |
| `space-8` | 32 | Khoảng giữa các nhóm trong trang |
| `space-12` | 48 | Khoảng giữa các phần trang khách (desktop) |
| `space-16` | 64 | Khoảng phần lớn ở hero |

### 4.2 Lưới

| Thiết bị | Bề rộng | Cột | Lề | Thẻ món |
|---|---|---|---|---|
| Điện thoại | 360–430 | 4 | 16 | 1 cột (thẻ ngang) |
| Máy tính bảng ngang | 1024–1280 | 8 | 24 | 2 cột |
| Máy tính | ≥ 1280 | 12, nội dung tối đa 1200px | 32 | 3 cột |
| Màn bếp | 1920 × 1080 | Các cột phiếu rộng 360px | 16 | – |

### 4.3 Bo góc

| Token | px | Dùng cho |
|---|---|---|
| `radius-sm` | 6 | Ô nhập, ô bảng được chọn |
| `radius-md` | 10 | Nút |
| `radius-lg` | 12 | Thẻ, hộp thoại, khung ảnh món |
| `radius-pill` | 999 | Nút lọc, nhãn trạng thái, thanh tạm tính |

### 4.4 Đổ bóng: hạn chế

- Thẻ **không** đổ bóng; chỉ có viền 1px `--border`, giống trang menu Hải Xồm.
- Chỉ những thứ **nổi lên trên** mới đổ bóng: hộp thoại, ngăn kéo, thanh tạm tính, menu thả xuống, thông báo nhỏ. Giá trị: `0 8px 24px rgba(20, 61, 37, .12)`.

### 4.5 Icon

- Dùng **một** bộ icon nét mảnh, miễn phí, ví dụ **Lucide**.
  - Nét 1.75px.
  - Cỡ 20px trong nút và danh sách, 24px trên thanh điều hướng.
- Icon luôn đi kèm chữ, trừ các icon ai cũng hiểu (✕ đóng, 🔍 tìm, + thêm, − bớt, ☰ menu). Icon đứng một mình phải có `aria-label`.
- Không dùng emoji làm icon trong giao diện.

---

## 5. Thành phần giao diện (component)

> Thành phần nào cũng phải vẽ đủ các trạng thái: **mặc định · hover · nhấn · đang tập trung (focus) · vô hiệu · đang tải · lỗi**.

### 5.1 Nút

| Loại | Kiểu | Khi nào dùng |
|---|---|---|
| **Chính** | Nền `--accent-500`, chữ `--text-on-accent` đậm 700, bo 10px, cao 44px (48px ở máy tính bảng) | Một nút duy nhất mỗi màn: Đặt bàn, Gửi món, Thanh toán, Lưu phiếu |
| **Phụ** | Viền 1.5px `--brand-600`, chữ xanh, nền trong suốt | Hành động thứ hai: Xem chi tiết, In tạm |
| **Chữ** | Chỉ có chữ xanh, không viền | Đóng, Bỏ qua, Xem tất cả |
| **Nguy hiểm** | Nền `--danger` chữ trắng, hoặc viền đỏ | Hủy món, Từ chối, Khóa tài khoản. **Luôn** hỏi xác nhận |
| **Icon tròn** | 40px, nền `--brand-100`, icon xanh | Nút "+" trên thẻ món, nút −/+ |
| **Nổi** | Tròn 52px, đổ bóng | Gọi và Zalo trên trang khách (góc dưới) |

Chữ trên nút luôn là **động từ + đối tượng** (xem §14). Khi đang xử lý thì nút hiện vòng xoay nhỏ, đổi chữ ("Đang gửi…") và bị khóa, để tránh bấm hai lần (NFR-05).

### 5.2 Nút lọc (chip) và tab

- **Nút lọc** (lấy từ menu Hải Xồm):
  - Bo tròn hẳn, padding 9×14, cỡ 15px.
  - Đang chọn: nền vàng, chữ xanh đậm.
  - Chưa chọn: nền trắng, viền `--border-strong`.
  - Có thể ghi số đếm: `Tầng 1 · 6 trống`.
- **Thanh lọc dính** (lấy từ Tự Do): nằm ngay dưới băng tiêu đề, `position: sticky`. Trên điện thoại thì cuộn ngang được.
- **Tab** (cho các phần trong một chứng từ): chữ kèm gạch chân 3px màu vàng ở tab đang chọn.

### 5.3 Thẻ

| Thẻ | Cấu tạo | Dùng ở |
|---|---|---|
| **Thẻ món (ngang)** | Ảnh vuông 72–88px bo 9px · tên (h3) · giá kèm đơn vị · dòng lý do bán chạy (chỉ trong nhóm Bán chạy, §9.1) · nhãn (BÁN CHẠY / MỚI / HẾT) · nút "+" tròn bên phải | Thực đơn khách, gọi món QR, order phục vụ |
| **Thẻ combo (dọc)** | Ảnh 4:3 · tên · "4–6 người" · danh sách món rút gọn · giá · "+" | Thực đơn khách |
| **Thẻ bàn** | Mã bàn lớn (B05) · số chỗ · nhãn trạng thái · thời gian ngồi hoặc giờ hẹn · tạm tính | Sơ đồ bàn |
| **Thẻ phiếu món (màn bếp)** | Viền trái 6px theo trạng thái · bàn + giờ gọi · tên món cỡ `kds` · số lượng · ghi chú · đồng hồ còn lại | Bếp và bar |
| **Thẻ voucher** | Bên trái là lợi ích lớn ("−50.000 đ"). Bên phải là điều kiện, hạn dùng, nhãn. Mép giữa có răng cưa | Ví voucher |
| **Thẻ số liệu (KPI)** | Nhãn nhỏ · con số lớn · so với hôm qua | Báo cáo |

Thẻ: nền trắng, viền 1px `--border`, bo 12px, không đổ bóng. Thẻ bấm được thì khi hover viền đổi sang `--brand-500`.

### 5.4 Ô nhập

- **Nhãn luôn nằm phía trên ô.** Không chỉ dùng chữ mờ trong ô (lỗi của cả hai trang tham khảo).
- Trường bắt buộc có dấu `*` **ở nhãn**, không đặt trong chữ mờ.
- Ô cao 44px, viền `--border-strong`, bo 6px. Khi đang nhập thì viền 2px `--brand-600`.
- Lỗi: viền đỏ, kèm dòng chữ đỏ ngay dưới ô có **icon và cách sửa**.
- Loại ô:
  - Số điện thoại: `type="tel"`, `inputmode="tel"`.
  - Tiền: `inputmode="numeric"`, tự thêm dấu chấm khi gõ.
  - Ngày: lịch chọn ngày.
  - Giờ: danh sách các mốc 15 phút.
  - Số lượng: **nút −/+** (lấy từ Tự Do), mặc định có nghĩa.

### 5.5 Hộp thoại, ngăn kéo, thông báo nhỏ

| Thành phần | Dùng khi | Cấu tạo |
|---|---|---|
| **Hộp thoại (modal)** | Đặt bàn, chi tiết món, xác nhận | Tiêu đề · nội dung · chân: nút chữ bên trái, nút chính bên phải. Đóng bằng ✕, Esc, hoặc bấm ra ngoài (chỉ khi chưa nhập gì) |
| **Ngăn kéo (drawer)** | Tạm tính, chi tiết bàn trên máy tính bảng | Trên điện thoại trượt từ dưới lên, trên máy tính trượt từ phải sang |
| **Hộp xác nhận** | Mọi thao tác phá hủy hoặc không hoàn tác được | Tiêu đề là câu hỏi · một câu về hậu quả · `[Giữ lại]` `[Hủy món]`. **Không** dùng `confirm()` của trình duyệt |
| **Thông báo nhỏ (toast)** | Báo thành công nhẹ | Góc dưới giữa (điện thoại) hoặc góc dưới phải (máy tính), tự ẩn sau 3 giây. Ví dụ: "Đã thêm Nộm sứa" |
| **Dải thông báo (banner)** | Thông tin cả trang | Nền `--accent-100` hoặc màu trạng thái, có icon. Ví dụ: "Mực một nắng đã hết từ 20:31" |

### 5.6 Bảng (lớp nhân viên)

- Dòng tiêu đề dính khi cuộn, nền `--bg`, chữ `caption` đậm.
- Dòng cao 48px, kẻ ngang 1px, **không** tô xen kẽ màu từng dòng.
- Cột số **căn phải** và dùng chữ số đều cột. Cột trạng thái là nhãn. Cột hành động nằm cuối, là icon kèm menu "…".
- Phía trên bảng có ô tìm kiếm, các nút lọc và nút xuất.
- Phía dưới bảng có phân trang hoặc "Xem thêm".
- Không có dữ liệu thì hiện trạng thái rỗng trong khung bảng (§13).

### 5.7 Thanh tạm tính

Lấy từ menu Hải Xồm.

- Hình viên thuốc màu xanh, dính ở đáy màn hình, cách đáy 16px.
- Chữ: `3 phần · Xem tạm tính · 1.050.000 đ`.
- Bấm vào thì mở ngăn kéo tạm tính.
- Chỉ hiện khi đã có món.

### 5.8 Bộ đếm giờ ra món

Theo quy tắc QT-BG-09.

- Có một thanh mỏng chạy hết theo thời gian chuẩn của món, kèm số phút còn lại.
- Màu theo % thời gian đã trôi qua:
  - Dưới 80%: `--success`.
  - Từ 80% đến 100%: `--warning`, nhãn "SẮP TRỄ".
  - Trên 100%: `--danger`, nhãn "QUÁ HẠN", số phút trễ đổi sang số âm ("−3 phút").

---

## 6. Nhãn trạng thái

Kiểu nhãn:
- Hình viên thuốc, chữ `caption` IN HOA.
- Nền nhạt và chữ đậm theo bảng §2.2.
- Có thể thêm một chấm tròn 6px ở đầu.

**Tên trạng thái dùng đúng tập trạng thái trong `docs/survey/README.md` §3.** Chữ hiển thị là tên đó viết IN HOA.

| Đối tượng | Trạng thái → màu |
|---|---|
| Bàn | `Trống` → success · `Đã đặt` → info · `Đang phục vụ` → brand (nền `--brand-100`, chữ `--brand-700`) · `Chờ thanh toán` → warning · `Chờ dọn` → neutral |
| Đặt bàn, đặt phòng VIP | `Chờ xác nhận` → warning · `Chờ đến` → info · `Đã nhận bàn` → success · `Bị từ chối`, `Đã hủy`, `Không đến` → neutral (`Không đến` thì chữ đỏ) |
| Dòng order | `Chờ xác nhận` → warning · `Chờ làm` → neutral · `Đang làm` → info · `Đã xong` → success · `Đã phục vụ` → neutral · `Đã hủy` → neutral gạch ngang · `Hủy sau chế biến` → danger |
| Thời hạn ra món (lớp phủ thêm, không phải trạng thái) | `SẮP TRỄ` → warning · `QUÁ HẠN` → danger |
| Món | `Đang bán` → không hiện nhãn · `Tạm ngưng` → nhãn **HẾT** màu danger trên thẻ khách, "TẠM NGƯNG" ở màn nhân viên · `Ngừng kinh doanh` → ẩn với khách |
| Yêu cầu decor | `Chờ cọc` → warning · `Đã xác nhận` → info · `Đang làm` → info · `Hoàn tất` → success · `Đã hủy` → neutral |
| Hóa đơn | `Tạm` → warning · `Đã thanh toán` → success · `Đã hủy` → neutral |
| Phiếu cọc decor | `Đang giữ` → info · `Đã trừ vào hóa đơn`, `Đã hoàn` → success · `Đã chuyển doanh thu` → neutral |
| Lô hàng | `Bình thường` → không hiện nhãn · `Cận hạn` → warning · `Hết hạn` → danger, kèm icon khóa |
| Chênh lệch kiểm kê | `Chờ duyệt` → warning · `Đã duyệt` → success |
| Voucher | `Còn hiệu lực` → success · `Đang dùng` → info · `Đã dùng`, `Hết hạn` → neutral |
| Báo cáo ngày | `Chưa chốt` → warning · `Đã chốt` → success |
| Tài khoản khách | `Chưa kích hoạt` → warning · `Hoạt động` → success · `Đã khóa` → danger |

> Khi nhóm chốt tên các trạng thái đang ghi *(tên đề xuất)* trong README, phải cập nhật lại bảng này.

---

## 7. Khung trang theo thiết bị

### 7.1 Khung trang khách: trình duyệt điện thoại

```
┌───────────────────────────────┐
│ ☰  Logo Sông Quê     📞 [Đặt bàn]│  ← thanh trên cùng xanh, dính
├───────────────────────────────┤
│ Băng tiêu đề trang (xanh)       │  ← tiêu đề + 1 câu mô tả
│ [chip][chip][chip] →            │  ← thanh lọc dính
│                                 │
│  Nội dung (nền kem)             │
│                                 │
│ ── Lời mời đặt bàn cuối trang ── │
│ Chân trang                      │
├───────────────────────────────┤
│ ( 3 phần · Xem tạm tính · … đ ) │  ← chỉ khi có món
│ 🏠 Trang chủ 📖 Thực đơn 🎟 Voucher 👤 Tôi │ ← thanh tab dưới đáy
└───────────────────────────────┘
```

- **Thanh tab dưới đáy** gồm 4 mục: Trang chủ · Thực đơn · Voucher · Tài khoản. Hai trang tham khảo không có thanh này. Nhóm thêm vào vì đây là ứng dụng web của khách, không chỉ là trang giới thiệu.
- Khi khách **quét QR ở bàn** (F1.8.5), thanh tab đổi sang chế độ bàn: `Bàn B05 · Thực đơn · Món đã gọi · Gọi thanh toán`.
- Nút nổi **Gọi** và **Zalo** chỉ hiện ở Trang chủ (lấy từ Hải Xồm). Không đặt chồng lên thanh tạm tính.

### 7.2 Khung màn nhân viên: máy tính (thu ngân, kho, quản lý)

```
┌──────────┬──────────────────────────────────────────────────┐
│ Logo     │ Tiêu đề trang                      [Hành động chính]│
│          │ 1 câu mô tả / ngữ cảnh (ca, ngày kinh doanh)         │
│ Menu     ├──────────────────────────────────────────────────┤
│ theo     │ [Tìm…] [chip lọc][chip lọc]           [Xuất] [⋯]   │ ← dính
│ vai trò  ├──────────────────────────────────────────────────┤
│          │                                                    │
│ ──────── │  Nội dung: bảng  |  danh sách + chi tiết bên phải   │
│ Ca B     │                                                    │
│ 17:00–   │                                                    │
│ Nguyễn A │                                                    │
└──────────┴──────────────────────────────────────────────────┘
```

- **Thanh bên** xanh `--brand-600`, rộng 240px, thu gọn được còn 72px (chỉ hiện icon).
  - Phía trên: logo.
  - Giữa: menu theo vai trò.
  - Phía dưới: **ca đang hiệu lực**, tên người đăng nhập, nút đăng xuất.
- **Đầu trang** (học khung của Tự Do): tiêu đề, một câu ngữ cảnh, và **một** nút hành động chính màu vàng ở bên phải.
- **Thanh lọc dính**, rồi đến nội dung.
- Kiểu **danh sách + chi tiết** (học khối "15 cơ sở" của Tự Do) cho những màn vừa chọn vừa xem: sơ đồ bàn, hàng chờ duyệt, hồ sơ khách.

### 7.3 Khung màn phục vụ: máy tính bảng ngang

```
┌──────────────────────────────────────────────────────────────┐
│ Sông Quê · Phục vụ · Khu: Tầng 1 · Ca B          🔔 3   Nguyễn A │
├───────────────────────────────┬──────────────────────────────┤
│ Sơ đồ bàn / danh sách món      │ Order của bàn đang chọn        │
│ (vùng chọn)                    │ (vùng chi tiết, luôn hiện)     │
│                                │                                │
│                                │ [Gửi bếp/bar – nút chính]      │
└───────────────────────────────┴──────────────────────────────┘
```

- **Không có thanh bên**, để dành chỗ cho nội dung.
- Vùng chạm tối thiểu 48 × 48px.
- Gọi một món **không quá 3 chạm** (NFR-09): chọn nhóm → bấm "+" → bấm "Gửi".

### 7.4 Khung màn bếp và bar: màn hình cố định

```
┌──────────────────────────────────────────────────────────────────────┐
│ BẾP NÓNG · 20:31 · 12 phiếu · 2 quá hạn        [Báo hết món] [Lọc: Tất cả]│
├────────────┬────────────┬────────────┬────────────┬──────────────────┤
│ QUÁ HẠN     │ SẮP TRỄ     │ ĐANG LÀM    │ CHỜ LÀM     │ ĐÃ XONG (5 phút) │
│ ▌B05 20:12 │ ▌S03 20:18 │ ▌P02 20:20 │ ▌B11 20:29 │                  │
│ ▌Mực nướng │ ▌…         │ ▌…         │ ▌…         │                  │
└────────────┴────────────┴────────────┴────────────┴──────────────────┘
```

- **Chế độ tối** (§2.3), chữ cỡ `kds`.
- Chia cột theo mức độ gấp.
- Chạm vào phiếu để chuyển sang trạng thái kế tiếp: `Chờ làm` → `Đang làm` → `Đã xong`.
- Không tự đăng xuất (NFR-02, ngoại lệ). Góc phải đầu màn luôn hiện tên người đăng nhập và ca.

---

## 8. Thiết kế từng phân hệ và màn hình

> Mã màn hình theo `docs/survey/bfd-phan-ra-chuc-nang.md`. Dưới đây chỉ phác các màn **đại diện cho từng kiểu**. Màn cùng kiểu thì dùng lại khung.

### 8.1 Phân hệ Khách hàng (lớp khách)

#### Trang chủ

| # | Phần | Viết gì | Nút |
|---|---|---|---|
| 1 | Hero ảnh thật | Khẩu hiệu hai vế, ví dụ *"Bia lạnh sẵn – Bạn tới là vui"*. Một dòng: "Mở cửa 10:00–23:00 · Quận …" | **Đặt bàn** · Xem thực đơn · *Hoặc gọi 0xxx* |
| 2 | Bán chạy | Phụ đề "Món được gọi nhiều nhất 30 ngày qua". 6 món ăn + 2 đồ uống, mỗi thẻ có số thứ hạng và **dòng lý do có số liệu** (§9.1) | "+" · Xem toàn bộ thực đơn |
| 3 | Không gian | 3 thẻ: **Tầng 1** (16 bàn, 4–6 chỗ, có điều hòa) · **Sân** (10 bàn, 4–8 chỗ, thoáng, ghép bàn được) · **Phòng VIP** (P01–P04, 10–12 chỗ, nhận decor). Nhãn CÒN BÀN / HẾT BÀN | Đặt khu này |
| 4 | Vì sao chọn Sông Quê | 3 cam kết (lấy từ Hải Xồm): *Bia chuẩn – Lạnh sâu* · *Món tươi – Làm trong ngày* · *Nhậu an tâm – Về an toàn* | – |
| 5 | Ưu đãi | 2–3 thẻ ưu đãi ghi lợi ích và **hạn dùng** | Xem chi tiết |
| 6 | Tiệc và phòng VIP | 3 gạch đầu dòng: phòng riêng 10–12 khách · gói decor Cơ bản / Sinh nhật / Sự kiện · đặt trước, cọc 50% phí decor | Đặt phòng VIP |
| 7 | Thành viên | Ba hạng Thành viên · Bạc · Vàng, kèm lợi ích. Đã đăng nhập thì hiện hạng và số tiền còn thiếu để lên hạng | Đăng ký bằng số điện thoại |
| 8 | Lời mời cuối | *"Đặt trước, đến là có chỗ"* | Đặt bàn |
| 9 | Chân trang | Địa chỉ, giờ mở, hotline, Zalo, link Hỏi đáp | – |

#### Các màn khác của khách

| Màn | Khung và mẫu tham khảo | Điểm chính |
|---|---|---|
| **Thực đơn / Gọi món QR** (F1.8.5) | Trang menu Hải Xồm | Băng tiêu đề "Thực đơn · Giá đã gồm thuế" · ô tìm kiếm · nút lọc dính (Tất cả, Bán chạy, Combo, Bia & đồ uống, Mồi nhậu, Nướng, Lẩu, Hải sản, Rau – cơm) · nhóm món kèm tiêu đề h2 · thẻ món ngang · thanh tạm tính |
| **Chi tiết món** | Hộp thoại kiểu Hải Xồm, nội dung kiểu Tự Do | Ảnh · tên · giá kèm đơn vị · mô tả 2–3 đoạn · nút −/+ · "Thêm vào tạm tính" · "Hợp ăn kèm" |
| **Tạm tính** | Ngăn kéo của Hải Xồm | Từng dòng (−/+ và xóa) · Tiền món · **Tạm tính** · "Giá đã gồm thuế. Giảm giá và phụ thu tính khi thanh toán." · nút chính đổi theo ngữ cảnh (§10.2) |
| **Đặt bàn online** (F1.8.4) | Hộp thoại của Tự Do | Xem §10.1 |
| **Đặt bàn của tôi** | Danh sách thẻ | Mỗi lần đặt: ngày giờ · khu · số khách · nhãn trạng thái · (VIP) decor và cọc · nút Hủy đặt |
| **Ví voucher** (F1.8.3) | Thẻ voucher | Tab: Còn hiệu lực / Đã dùng / Hết hạn. Mỗi voucher: lợi ích · điều kiện · hạn dùng · "Mỗi hóa đơn 1 ưu đãi, không cộng dồn". Mục "Đổi điểm" có số điểm cần đổi |
| **Tài khoản của tôi** (F1.8.2) | Khối thành viên của Tự Do | Thẻ hạng lớn: hạng · chi tiêu 12 tháng · thanh tiến độ "còn 1.200.000 đ để lên Vàng" · điểm · **mã QR thành viên** · lịch sử hóa đơn |
| **Đăng ký / Đăng nhập** (F1.8.1) | Form 1 cột | Số điện thoại → mã OTP 6 ô → họ tên, ngày sinh (không bắt buộc) → ô đồng ý điều khoản dữ liệu (NFR-10) |

### 8.2 Phân hệ Phục vụ (máy tính bảng)

#### F1.1.1 Sơ đồ bàn và xếp bàn

```
[Tầng 1 · 6 trống] [Sân · 3 trống] [Phòng VIP · 1 trống]   Lọc: [Hợp 6 khách]
┌────┐┌────┐┌────┐┌────┐┌────┐┌────┐
│B01 ││B02 ││B03 ││B04 ││B05 ││B06 │   B05 · 6 chỗ · ĐANG PHỤC VỤ
│4–6 ││4–6 ││    ││    ││ 1h12││    │   Vào 19:05 · 6 khách
│TRỐNG││ĐÃ ĐẶT││… ││…   ││1.050k││…  │   Tạm tính 1.050.000 đ
└────┘└────┘└────┘└────┘└────┘└────┘   [Mở order] [Chuyển] [Tách] [Gộp]
```

- Nút lọc khu vực có **số bàn trống** (học khối khu vực của Tự Do).
- Thẻ bàn có viền và nhãn theo trạng thái. Bàn có đặt trước trong vòng 60 phút thì có icon đồng hồ và giờ hẹn.
- Vùng bên phải là chi tiết bàn đang chọn, có các nút thao tác. Nút nào người dùng không có quyền (ví dụ xếp phòng VIP khi không phải quản lý ca, QT-BG-01) thì **không hiện**.

#### F1.2.2 Order của bàn

- Bên trái: thực đơn với nút lọc và thẻ món ngang, **dùng chung thành phần với màn gọi món QR**. Món tạm ngưng thì mờ đi, có nhãn HẾT, nút "+" bị khóa.
- Bên phải: các dòng order.
  - Dòng mới chưa gửi có nền `--accent-100`.
  - Dòng đã gửi có nhãn trạng thái.
  - Dòng khách gọi qua QR có nhãn `CHỜ XÁC NHẬN` và hai nút Xác nhận / Từ chối.
- Nút chính: **Gửi bếp/bar (n món)**.
- Kiểm tra tồn khả dụng khi gửi (QT-KH-06). Nếu thiếu thì hiện lỗi ngay trên dòng đó: *"Mực một nắng chỉ còn 1 phần – giảm số lượng hoặc chọn món khác"*.

### 8.3 Phân hệ Bếp và bar

- **F1.2.4 Màn hình chế biến:** theo khung §7.4.
- Nút **Báo hết món** mở danh sách món của khu, chạm một lần để báo hết hoặc mở bán lại.
- Phiếu có ghi chú (ít cay, không hành) thì ghi chú in nghiêng, có icon ⚠.
- **F1.2.5 Theo dõi ra món trong ca:** bảng số phiếu, thời gian ra món trung bình, số phiếu quá hạn, chia theo món (dữ liệu cho QT-BC-05).

### 8.4 Phân hệ Thu ngân (máy tính)

#### F1.5.1 / F1.5.3 Hóa đơn và thanh toán

Ví dụ dùng số liệu hóa đơn bàn B05 ngày 14/11/2026:

```
┌ Danh sách bàn chờ thanh toán ┐┌ Hóa đơn B05 · 6 khách · vào 19:05 ───────┐┌ Thanh toán ───────────┐
│ B05  CHỜ THANH TOÁN 1.018.000 ││ Món                     SL   Thành tiền ││ Phải trả               │
│ S03  CHỜ THANH TOÁN   …       ││ Bia Hà Nội (chai)       …          …   ││ 1.018.000 đ            │
│ P02  ĐANG PHỤC VỤ     …       ││ …                                      ││ Tiền mặt   500.000 đ   │
│                                ││ Tiền món             1.050.000 đ      ││ Chuyển khoản 518.000 đ │
│                                ││ Giảm giá (chương trình) −32.000 đ     ││ Còn lại          0 đ   │
│                                ││ Phụ thu                      0 đ      ││ [Tiền mặt][Chuyển khoản]│
│                                ││ TỔNG                 1.018.000 đ      ││ [Thẻ][Ví]               │
│                                ││ Voucher / chương trình: [chọn – 1 ưu đãi]││ [THANH TOÁN – nút chính]│
└────────────────────────────────┘└────────────────────────────────────────┘└────────────────────────┘
```

- Ba cột: danh sách, chứng từ, thao tác.
- Các dòng tiền tách theo thứ tự cố định: **Tiền món → Giảm giá (một ưu đãi duy nhất) → Phụ thu (phòng riêng, ngày lễ) → Cọc decor đã thu (nếu có) → TỔNG**.
- Ô ưu đãi chỉ cho chọn **một**. Hệ thống gợi ý ưu đãi có lợi nhất cho khách (QT-KQ-06, QT-HD-02).
- Thanh toán được chia nhiều hình thức. Ô "Còn lại" đổi sang màu success khi bằng 0. Nút Thanh toán chỉ bật khi "Còn lại" bằng 0.
- **Phiếu chốt ca (F1.5.9):** phần chênh lệch hiện rõ bằng nhãn và số. Ví dụ ca B thiếu 20.000 đ thì hiện **−20.000 đ** màu danger, có ô nhập lý do bắt buộc.

### 8.5 Phân hệ Kho (máy tính)

- Dùng khung bảng §7.2.
- Màn **tồn kho:** cột Tồn sổ · Đang giữ · **Tồn khả dụng** (QT-KH-06). Nhãn lô Cận hạn / Hết hạn. Lô hết hạn có icon khóa và nút "Lập phiếu hủy".
- **Phiếu nhập, xuất, kiểm kê:** khung chứng từ.
  - Đầu phiếu: số phiếu, ngày, người lập, trạng thái.
  - Bảng dòng có thể sửa trực tiếp.
  - Chân phiếu: tổng.
  - Nút chính: Lưu phiếu.
- **Kiểm kê:** cột Sổ · Đếm thực tế · **Chênh lệch**. Chênh lệch khác 0 thì tô màu, có ô lý do. Ví dụ bia Hà Nội đầu ngày 240, nhập 120, bán 186, vỡ 2, đếm được 172.

### 8.6 Phân hệ Quản lý (máy tính)

| Màn | Kiểu |
|---|---|
| Danh mục: món, nhóm món, bàn, gói decor, mẫu voucher | Khung bảng + hộp thoại hoặc trang sửa. Form chia nhóm trường |
| Hàng chờ duyệt: hủy món sau chế biến, giảm giá ngoài chương trình, chênh lệch kiểm kê, phụ kiện decor | **Danh sách bên trái + chi tiết bên phải.** Nút Duyệt (chính) / Từ chối (nguy hiểm, bắt buộc nhập lý do) |
| Lịch decor (F1.1.7) | Dòng thời gian theo ngày. Thẻ việc có giờ khách đến, tiến độ hạng mục. Viền đỏ khi còn dưới 30 phút mà chưa `Hoàn tất` (QT-BG-12) |
| Báo cáo ngày | Hàng 4 thẻ số liệu: Doanh thu thuần 48.650.000 đ · Tiền mặt 19.200.000 · Chuyển khoản 26.950.000 · Thẻ 2.500.000. Bên dưới là biểu đồ theo giờ và bảng món bán chạy. Nhãn `Chưa chốt` / `Đã chốt` |

---

## 9. Cách trình bày thông tin của từng đối tượng

| Đối tượng | Trên thẻ / dòng danh sách | Trong chi tiết |
|---|---|---|
| **Món** | Ảnh · tên · giá kèm đơn vị · nhãn (BÁN CHẠY / MỚI / HẾT) · "+". Trong nhóm Bán chạy thêm số thứ hạng và dòng lý do (§9.1) | Ảnh lớn · tên · giá kèm đơn vị · dòng lý do bán chạy (nếu có) · nhóm · mô tả 2–3 đoạn (vị → hợp gọi khi nào → lưu ý) · −/+ · "Thường được gọi cùng" |
| **Combo** | Ảnh · tên · **"4–6 người"** · 3 món đầu rồi "+n món" · giá | Danh sách đủ món · số người · giá |
| **Khu vực** | Tên · số bàn · số chỗ mỗi bàn · nhãn CÒN BÀN / HẾT BÀN · một điểm riêng | Ảnh · mô tả 2–3 câu · tiện ích (điều hòa, ghép bàn, chỉ mở khi không mưa) · phụ thu (phòng VIP) |
| **Bàn** (nhân viên) | Mã · số chỗ · trạng thái · thời gian ngồi hoặc giờ hẹn · tạm tính | Order · khách · đặt trước · thao tác |
| **Ưu đãi / voucher** | Lợi ích lớn · điều kiện ngắn · hạn dùng · nhãn | **Đủ 5 phần:** tiêu đề · lợi ích · điều kiện · thời hạn · "Mỗi hóa đơn chỉ áp dụng 1 ưu đãi, không cộng dồn, không tách/gộp hóa đơn để hưởng thêm" |
| **Đặt bàn** | Ngày giờ · khu · số khách · trạng thái | Thêm: tên và SĐT (nhân viên chỉ thấy SĐT đã che một phần, NFR-10) · ghi chú · bàn đã xếp · decor và cọc |
| **Hóa đơn** | Số HĐ · bàn · giờ · tổng · trạng thái | Các dòng món · khối tổng tiền theo thứ tự cố định (§8.4) · các lần thanh toán · người lập |
| **Thành viên** | Tên · SĐT đã che · hạng · lần ghé gần nhất | Chi tiêu 12 tháng · điểm · voucher · lịch sử |
| **Lô hàng** | Mặt hàng · lô · hạn dùng · số lượng · nhãn | Phiếu nhập gốc · lịch sử xuất |

**Quy tắc chung khi trình bày:**
- Thông tin giúp **ra quyết định** đứng trước: giá, trạng thái, hạn.
- Thông tin **mô tả** đứng sau.
- Mỗi thẻ có tối đa 4–5 thông tin. Phần còn lại để trong chi tiết.

### 9.1 Nhóm "Bán chạy" (thay cho "Món nên thử")

> Đã đưa vào khảo sát: QT-BC-06 và YC-BC-07 (NV04) cho cách chọn món; QT-KQ-09 và YC-KQ-09 (NV05) cho cách hiển thị và dòng lý do. Nếu mục này khác khảo sát thì lấy khảo sát làm chuẩn.

**Quyết định:** không làm hai nhóm riêng "Món nên thử" và "Bán chạy". Chỉ có **một nhóm "Bán chạy"**, gồm những món được gọi nhiều nhất theo số liệu thật. Trên mỗi thẻ ghi rõ **vì sao món đó bán chạy**.

**Lý do chọn cách này:**
- Hai nhóm sẽ trùng món nhau và chiếm hai lần chỗ trên màn hình điện thoại.
- "Nên thử" là lời quán tự khen. "Bán chạy kèm con số" là bằng chứng từ chính khách hàng, nên khách tin hơn.
- Hệ thống đã có sẵn dữ liệu này. Báo cáo F1.7.2 xếp hạng món theo quy tắc QT-BC-02, nên không phải nhập tay và không sợ ghi sai.

#### Cách chọn món vào nhóm

| Quy tắc | Nội dung |
|---|---|
| Nguồn số liệu | Dòng hóa đơn **đã thanh toán**, giống báo cáo món bán chạy F1.7.2. Không tính món hủy và đồ uống trả lại. Món đã phục vụ rồi mới hoàn tiền thì vẫn tính số lượng (QT-BC-02) |
| Khoảng thời gian | **30 ngày gần nhất**, tính đến ngày kinh doanh đã chốt gần nhất. Không dùng số liệu ngày đang bán dở |
| Thời điểm cập nhật | Mỗi ngày một lần, sau khi báo cáo ngày chuyển `Đã chốt` (QT-BC-04). Thứ tự không nhảy liên tục trong ca |
| Cách xếp hạng | Theo **số lượng bán**, không theo doanh thu. Số lượng cho biết nhiều khách chọn món đó. Xếp theo doanh thu thì món giá cao như lẩu luôn đứng đầu |
| Chia món ăn và đồ uống | Xếp riêng hai bảng, giống phiếu báo cáo ngày (mẫu 05). Nếu gộp chung thì bia sẽ chiếm hết các vị trí đầu. Nhóm hiển thị **6 món ăn + 2 đồ uống** |
| Điều kiện vào nhóm | Món phải ở trạng thái `Đang bán`, đã có trên thực đơn ít nhất 7 ngày, và bán được ít nhất 30 phần trong 30 ngày. Món mới chưa đủ 7 ngày thì gắn nhãn **MỚI** |
| Món tạm hết hàng | Vẫn giữ vị trí trong nhóm, nhưng thẻ mờ đi, có nhãn **HẾT** và nút "+" bị khóa. Không âm thầm đổi món khác vào chỗ đó |
| Quyền của chủ quán | Chủ quán được **ẩn** một món khỏi nhóm (ví dụ món sắp ngừng bán), nhưng **không được thêm tay** một món không đủ số liệu. Như vậy nhãn "Bán chạy" luôn đúng với số liệu |
| Khi chưa đủ số liệu | Ở 30 ngày đầu dùng hệ thống, nếu chưa đủ 7 ngày đã chốt thì **ẩn nhóm**. Không hiện số liệu giả |

#### Lý do hiển thị trên thẻ

Mỗi thẻ có **một dòng lý do** đặt ngay dưới giá. Đi kèm là icon (Lucide `flame` hoặc `trophy`) và chữ `caption` màu `--brand-600`. Hệ thống chọn **một lý do mạnh nhất** theo thứ tự ưu tiên sau:

| Ưu tiên | Loại lý do | Mẫu chữ | Tính từ |
|---|---|---|---|
| 1 | Thứ hạng chung (chỉ hạng 1–3) | "Top 1 món ăn 30 ngày qua" | Hạng trong bảng món ăn hoặc đồ uống |
| 2 | Đứng đầu nhóm món | "Bán chạy nhất nhóm Lẩu" | Hạng 1 trong nhóm món, 30 ngày |
| 3 | Tỷ lệ bàn gọi | "Cứ 10 bàn có 4 bàn gọi" | Số order có món này ÷ tổng order đã thanh toán, làm tròn xuống. Chỉ dùng khi kỳ có từ 100 order |
| 4 | Số lượng | "Đã bán 820 đĩa trong 30 ngày" | Tổng số lượng, kèm đúng đơn vị tính |
| 5 | Khách quen gọi lại | "Khách quen gọi lại nhiều nhất" | Hạng theo số hóa đơn của thành viên hạng Bạc, Vàng có món này (dữ liệu phân hệ khách hàng, NV05) |

**Ví dụ minh họa** lấy theo bảng món bán chạy trong báo cáo ngày 14/11/2026 (mẫu 05). Trên giao diện thật, con số là số của 30 ngày:

| Thứ hạng | Món | Dòng lý do có thể hiện |
|---|---|---|
| 1 | Nem chua rán | "Top 1 món ăn · 38 đĩa hôm 14/11" |
| 2 | Ngô chiên bơ | "Top 2 món ăn" |
| 4 | Lẩu thái hải sản | "Bán chạy nhất nhóm Lẩu" (lẩu duy nhất trong top món ăn, và có doanh thu cao nhất ngày) |
| Đồ uống 1 | Bia hơi | "Đồ uống được gọi nhiều nhất · 240 cốc hôm 14/11" |
| Đồ uống 2 | Bia Hà Nội chai | "Top 2 đồ uống · 186 chai hôm 14/11" |

**Quy tắc viết dòng lý do:**
- Luôn có **con số hoặc thứ hạng thật** và **khoảng thời gian**. Không viết lời khen chung chung như "Siêu ngon", "Ai cũng mê".
- Viết tối đa khoảng 40 ký tự để vừa một dòng trên điện thoại.
- Số lượng luôn kèm đơn vị tính của món: đĩa, nồi, chai, cốc, lít.
- Không hiện tỷ lệ khi tổng số order quá ít (dưới 100 order trong 30 ngày), vì tỷ lệ khi đó không có ý nghĩa.

#### Hiện ở đâu

| Màn hình | Cách hiện |
|---|---|
| Trang chủ khách (phần 2) | Tiêu đề **"Bán chạy"**, phụ đề "Món được gọi nhiều nhất 30 ngày qua". Carousel 6–8 thẻ có số thứ hạng nhỏ ở góc ảnh (1, 2, 3…) và dòng lý do |
| Thực đơn và gọi món QR (F1.8.5) | Nút lọc **"Bán chạy"** đứng ngay sau "Tất cả", và là nhóm đầu tiên của trang. Ở các nhóm khác, món bán chạy có nhãn nhỏ **BÁN CHẠY** |
| Chi tiết món | Dòng lý do đặt dưới giá. Thêm một dòng "Thường được gọi cùng: …", tính từ các món hay xuất hiện chung trong một order |
| Order của bàn (F1.2.2, phục vụ) | Nút lọc "Bán chạy" giúp phục vụ gợi ý món cho khách đang phân vân. Chỉ hiện nhãn, không hiện dòng lý do, để màn hình gọn |
| Báo cáo F1.7.2 (quản lý) | Thêm cột "Đang hiện ở nhóm Bán chạy", có nút ẩn hoặc hiện lại món đó |

---

## 10. Luồng thao tác chính

### 10.1 Đặt bàn online (F1.8.4)

```
Đặt bàn                                                   ✕
── Thông tin của bạn ─────────────────────────────────────
Họ tên *                    Số điện thoại *
[ Nguyễn Văn A ]            [ 09xx xxx xxx ]   ← tự điền nếu đã đăng nhập
── Thông tin đặt bàn ─────────────────────────────────────
Ngày *          Giờ *          Số khách *
[14/11/2026 📅] [19:00 ▾]      [ − 6 + ]
Khu vực *
( ) Tầng 1   ( ) Sân   (•) Phòng VIP
  └ Gói decor: ( ) Không  (•) Sinh nhật  ( ) Cơ bản  ( ) Sự kiện
    Phí decor …  · Cọc 50%: … đ · Đặt trước tối thiểu … giờ
    Hủy trước 24 giờ được hoàn cọc, sau đó quán giữ cọc.
Ưu đãi          [ Chọn voucher ▾ ]  (không bắt buộc)
Ghi chú         [ Sinh nhật, cần ghế trẻ em, xuất hóa đơn… ]
Món đặt trước   3 món · 1.050.000 đ  [Sửa]   ← chỉ khi đã có tạm tính
──────────────────────────────────────────────────────────
[Đóng]                                     [ GỬI YÊU CẦU ]
Hoặc gọi 0xxx để đặt nhanh
```

- **Mặc định:**
  - Ngày là hôm nay.
  - Giờ là mốc 15 phút gần nhất còn trống.
  - Số khách là 2.
- **Phần decor** chỉ hiện khi chọn Phòng VIP (QT-BG-10, QT-BG-11, QT-HD-09).
- **Sau khi gửi:** hiện màn "Đã gửi yêu cầu" với nhãn `CHỜ XÁC NHẬN` và câu *"Quán sẽ xác nhận và xếp bàn trong ít phút. Bạn theo dõi ở mục Đặt bàn của tôi."*
- **Thoát khi đã nhập dữ liệu:** hỏi *"Bỏ yêu cầu đặt bàn?"* với hai nút `[Tiếp tục đặt]` `[Bỏ]`.

### 10.2 Chọn món, tạm tính, gửi món

```
Nút lọc / tìm món
  → "+" trên thẻ  → thông báo "Đã thêm Nộm sứa"
  → thanh đáy "3 phần · Xem tạm tính · 1.050.000 đ"
  → ngăn kéo Tạm tính: dòng món (− SL + · xóa) · Tạm tính · ghi chú giá
  → nút chính theo ngữ cảnh:
      • khách ở nhà              → [Đặt bàn kèm các món này]  → mở 10.1, phần "Món đặt trước" đã có
      • khách quét QR tại bàn    → [Gửi món] → kiểm tra tồn → các dòng chuyển CHỜ XÁC NHẬN
                                    (khách tự hủy được dòng chưa xác nhận – QT-KQ-08)
      • phục vụ trên máy tính bảng → [Gửi bếp/bar] → các dòng chuyển CHỜ LÀM
```

- Xóa toàn bộ tạm tính thì hỏi: *"Xóa 3 món khỏi tạm tính?"* `[Giữ lại]` `[Xóa]`.
- Món chuyển sang Tạm ngưng trong lúc khách đang chọn thì dòng đó trong tạm tính gắn nhãn HẾT, kèm hướng dẫn bỏ dòng hoặc đổi món.

### 10.3 Xếp bàn cho khách đặt online (F1.1.2)

1. Yêu cầu `Chờ xác nhận` hiện trong danh sách đặt bàn, có chấm thông báo 🔔.
2. Người có quyền xếp loại bàn đó mở yêu cầu. Màn hình gợi ý các bàn hợp số khách và còn trống trong khung giờ.
3. Bấm **Xác nhận và giữ bàn B05** (nút chính), hoặc **Từ chối** (bắt buộc nhập lý do).
4. Khách thấy trạng thái đổi sang `Chờ đến`, hoặc `Bị từ chối` kèm lý do.

### 10.4 Thanh toán (F1.5.3)

1. Chọn bàn ở trạng thái `Chờ thanh toán`.
2. Kiểm tra các dòng, chọn **một** ưu đãi.
3. In hóa đơn tạm (`Tạm`).
4. Nhập từng khoản theo hình thức thanh toán. "Còn lại" về 0.
5. Bấm **Thanh toán**.
6. Hóa đơn chuyển `Đã thanh toán`, bàn chuyển `Chờ dọn`, kho được trừ theo định mức (QT-HD-06, QT-KH-03). Hiện thông báo *"Đã thanh toán B05 · 1.018.000 đ"* và nút In lại.

---

## 11. Form và kiểm tra dữ liệu

| Quy tắc | Cách làm |
|---|---|
| Nhóm trường | Form từ 5 trường trở lên thì chia nhóm có tiêu đề nhỏ, kèm vạch vàng 3px bên trái (học Tự Do) |
| Nhãn | Luôn ở trên ô. Dấu `*` ở nhãn. Trường không bắt buộc ghi "(không bắt buộc)" |
| Mặc định | Luôn có nghĩa: 2 khách, 1 phần, ngày hôm nay, ca hiện tại. Không bao giờ để 0 |
| Kiểu ô | SĐT `tel` và kiểm tra đầu số di động Việt Nam (học Hải Xồm). Tiền tự thêm dấu chấm. Ngày chọn trên lịch, giờ chọn trong danh sách (không gõ chữ tự do như Hải Xồm) |
| Kiểm tra | Kiểm tra khi rời ô và khi bấm gửi. **Không** báo lỗi khi người dùng còn đang gõ |
| Thông báo lỗi | Ngay dưới ô, nói **lỗi gì và sửa thế nào**. Ví dụ: "Số điện thoại cần 10 số, bắt đầu bằng 0" |
| Lỗi khi gửi | Cuộn tới ô lỗi đầu tiên và đặt con trỏ vào đó. Đầu form có dải tóm tắt "Còn 2 mục cần sửa" |
| Ghi chú có gợi ý | Chữ mờ gợi ý nội dung nên ghi (học Hải Xồm) |
| Lý do bắt buộc | Mọi thao tác hủy, giảm giá, từ chối, chênh lệch đều có ô lý do bắt buộc (NFR-03) |
| Chống bấm hai lần | Nút gửi bị khóa và hiện "Đang gửi…" cho tới khi có kết quả (NFR-05) |
| Dữ liệu cá nhân | Ô đồng ý điều khoản **không chọn sẵn** (NFR-10) |

---

## 12. Điều hướng

| Lớp | Thành phần |
|---|---|
| Khách | Thanh trên cùng: ☰ · logo · nút gọi · **Đặt bàn**. Thanh tab dưới đáy 4 mục. Đường dẫn (breadcrumb) ở trang chi tiết: `Thực đơn › Lẩu › Lẩu riêu cua`. Cuối trang chi tiết có gợi ý đi tiếp ("Hợp ăn kèm", "Ưu đãi khác") |
| Nhân viên (máy tính) | Thanh bên theo vai trò, mục đang mở có nền `--brand-700` và vạch vàng bên trái. Đầu trang có tiêu đề và nút chính. Đường dẫn khi vào chứng từ: `Hóa đơn › HD-… ` |
| Phục vụ (máy tính bảng) | Thanh trên: khu vực, ca, chuông thông báo (món ra, yêu cầu QR mới, khách gọi thanh toán). Không có thanh bên |
| Bếp và bar | Chỉ có thanh trên: tên khu, giờ, bộ đếm. Không có điều hướng khác |

**Quy tắc chung:**
- Hành động chính của mỗi vai trò luôn trong tầm mắt.
  - Khách: Đặt bàn hoặc Gọi món.
  - Phục vụ: Gửi bếp/bar.
  - Thu ngân: Thanh toán.
  - Kho: Lưu phiếu.
  - Quản lý: Duyệt.
- Mục menu đang mở luôn được tô nổi.
- Nút Quay lại của trình duyệt phải hoạt động đúng: đóng hộp thoại hoặc về trang trước, không thoát khỏi ứng dụng.

---

## 13. Phản hồi, trạng thái rỗng, lỗi

| Tình huống | Hiển thị |
|---|---|
| Đang tải | Khung xương xám (skeleton) đúng hình thẻ hoặc bảng. **Không** dùng màn hình chờ tải toàn trang |
| Thêm món, lưu thành công | Thông báo nhỏ, 3 giây |
| Gửi đặt bàn, gửi món | Màn hình hoặc dòng có nhãn `CHỜ XÁC NHẬN` và câu báo bước tiếp theo |
| Tìm không ra | Icon và chữ *"Chưa tìm thấy món phù hợp."* kèm gợi ý: *"Thử tên khác hoặc xem nhóm Bán chạy."* |
| Danh sách rỗng | Câu mô tả và nút hành động. Ví dụ: *"Chưa có phiếu nhập hôm nay."* `[Lập phiếu nhập]` |
| Món hết | Nhãn **HẾT**, thẻ mờ 50%, nút "+" bị khóa |
| Mất mạng | Dải trên cùng màu warning: *"Mất kết nối – thao tác sẽ gửi khi có mạng lại"*, hoặc chặn thao tác nếu là giao dịch (NFR-04) |
| Lỗi hệ thống | *"Chưa lưu được hóa đơn. Bấm Thử lại; nếu vẫn lỗi, báo quản lý ca."* Không hiện mã lỗi kỹ thuật cho người dùng |
| Không có quyền | Không hiện nút. Nếu vào bằng đường link: *"Chức năng này dành cho Quản lý ca."* |
| 404 | Minh họa đơn giản (ví dụ cốc bia đổ, tự vẽ) và nút "Về trang chủ" (học Tự Do) |
| Thông báo vận hành | Dải thông báo đầu trang khách (nghỉ lễ, sân đóng khi mưa). **Không** dùng chữ chạy |

---

## 14. Cách viết chữ (văn phong và microcopy)

### 14.1 Giọng văn

| | Lớp khách | Lớp nhân viên |
|---|---|---|
| Xưng hô | "bạn" (giữa "Quý khách" của Hải Xồm và "anh em" của Tự Do) | Không xưng hô, viết thẳng việc cần làm |
| Câu | Ngắn, thân thiện. Tiêu đề có thể là khẩu hiệu hai vế | Ngắn, động từ đứng đầu |
| Tiếng lóng, emoji | Hạn chế; không dùng emoji trong tiêu đề | Không dùng |
| Con số | Đưa lên đầu: "16 bàn tầng 1", "Giảm 5%" | Luôn kèm đơn vị |

### 14.2 Từ vựng chuẩn: dùng thống nhất, không thay bằng từ khác

| Dùng | Không dùng |
|---|---|
| Đặt bàn | Book bàn, giữ chỗ, đặt chỗ |
| Thực đơn | Menu (chỉ dùng trong mã nguồn) |
| Tạm tính | Giỏ hàng, cart |
| Gửi món / Gửi bếp/bar | Order đi, đẩy món |
| Phòng VIP | Phòng riêng, phòng víp |
| Ưu đãi (trang khách), Voucher (ví) | Khuyến mãi, promotion, deal |
| Thanh toán | Tính tiền, checkout |
| Hủy món | Xóa món (với món đã gửi) |

### 14.3 Chữ trên nút

| Ngữ cảnh | Chữ |
|---|---|
| Đặt bàn | Đặt bàn · Đặt khu này · Đặt phòng VIP · Đặt bàn kèm các món này · Gửi yêu cầu |
| Món | + · Thêm vào tạm tính · Gửi món · Gửi bếp/bar |
| Xem | Xem thực đơn · Xem chi tiết · Chỉ đường · Xem tất cả |
| Voucher | Lưu voucher · Đổi điểm · Dùng cho hóa đơn này |
| Nhân viên | Mở order · Chuyển bàn · Tách bàn · Thanh toán · In tạm · Duyệt · Từ chối · Lưu phiếu · Báo hết món |
| Phụ | Đóng · Hoặc gọi 0xxx |
| Xác nhận phá hủy | Nút an toàn "Giữ lại" bên trái, nút phá hủy nói rõ việc ("Hủy món", "Xóa 3 món") bên phải |

### 14.4 Mẫu câu

| Loại | Mẫu |
|---|---|
| Mô tả món, 1 câu | *Nguyên liệu + cách làm + cảm giác*, dưới 20 từ. Ví dụ: "Mực một nắng nướng than hoa, chấm tương ớt, dai ngọt đúng vị." |
| Mô tả món, chi tiết | Đoạn 1: vị món. Đoạn 2: hợp gọi khi nào, cho mấy người. Đoạn 3: lưu ý (cay, thời gian chế biến) |
| Ưu đãi | Lợi ích → điều kiện → thời hạn → "Mỗi hóa đơn chỉ áp dụng 1 ưu đãi, không cộng dồn." |
| Lỗi | Việc gì xảy ra + làm gì tiếp. Ví dụ: "Bàn B05 vừa được xếp bởi người khác – chọn bàn khác." |
| Ghi chú giá | "Giá đã gồm thuế." · "Tạm tính để tham khảo; giảm giá và phụ thu tính khi thanh toán." |

---

## 15. Hình ảnh và hiệu ứng

### 15.1 Ảnh

- **Lớp khách:**
  - Dùng **ảnh thật** của món và không khí quán (học Hải Xồm). Trong bài tập lớn dùng ảnh miễn phí bản quyền hoặc ảnh tự chụp; **không** lấy ảnh của hai trang tham khảo.
  - Ảnh món chụp trên nền đồng màu, tỉ lệ 1:1 (thẻ) và 4:3 (chi tiết).
  - Ảnh nào cũng có `alt` mô tả. Hải Xồm thiếu điểm này.
- **Lớp nhân viên:** không có ảnh trang trí. Ảnh món chỉ là ảnh thu nhỏ trong danh mục và order. Ảnh phòng decor (F1.1.8) là ảnh chụp tiến độ.
- **Minh họa** chỉ dùng cho trạng thái rỗng và trang 404, nét đơn giản theo 2 màu thương hiệu.

### 15.2 Hiệu ứng: ít và có mục đích

| Dùng | Thời lượng |
|---|---|
| Hover, nhấn nút | 120 ms |
| Mở hộp thoại, ngăn kéo (mờ dần và trượt 8–16px) | 200 ms |
| Thông báo nhỏ hiện và ẩn | 200 ms |
| Phiếu mới xuất hiện trên màn bếp (viền nhấp nháy 1 lần) | 600 ms |

**Không dùng:**
- Màn hình chờ tải.
- Hiệu ứng ghim theo cuộn, đồ vật bay (GSAP như Tự Do).
- Chữ chạy (marquee).
- Carousel tự chạy trên lớp nhân viên.

Tôn trọng cài đặt `prefers-reduced-motion` của người dùng.

---

## 16. Khả năng tiếp cận và hiển thị trên nhiều màn hình

- **Tương phản:** đạt WCAG AA (§2.4).
- **Không chỉ dùng màu:** nhãn trạng thái luôn có chữ. Màn bếp có thêm icon (⏱ sắp trễ, ⚠ quá hạn).
- **Vùng chạm:** ≥ 44 × 44px; máy tính bảng phục vụ ≥ 48px.
- **Bàn phím:** mọi thao tác dùng được bằng Tab, Enter, Esc. Viền focus 2px `--accent-500` cách phần tử 2px. Thu ngân có phím tắt: F2 tìm bàn, F9 thanh toán.
- **Nhãn cho trình đọc màn hình:** nút icon có `aria-label` (học menu Hải Xồm: "Thêm Nộm sứa"). Chữ trang trí lặp lại thì đặt `aria-hidden`.
- **Các mốc bề rộng màn hình:**
  - 360: điện thoại.
  - 768: máy tính bảng dọc.
  - 1024: máy tính bảng ngang.
  - 1280: máy tính.
  - 1920: màn bếp.
  - Không có cuộn ngang ở cấp trang; bảng rộng thì cuộn ngang bên trong khung bảng.
- **Hiệu năng:**
  - Mở thực đơn qua QR ≤ 3 giây (NFR-11).
  - Phiếu hiện ở bếp ≤ 3 giây (NFR-06).
  - Ảnh nén WebP, tải trễ (lazy-load).
  - Không nạp các thư viện hiệu ứng nặng.

---

## 17. Những điều không làm

| Không làm | Lý do (học từ lỗi của hai trang tham khảo) |
|---|---|
| Nhiều họ font | Hải Xồm dùng 6 họ font, trông lộn xộn |
| Chữ trắng trên nền vàng | Tương phản kém |
| Màn hình chờ tải, hiệu ứng theo cuộn, chữ chạy | Tự Do nặng; không hợp với màn nghiệp vụ |
| Ô ngày giờ gõ chữ tự do, số lượng mặc định 0 | Lỗi ở trang đặt bàn của Hải Xồm |
| Giá viết `389,000` | Sai định dạng Việt Nam (Tự Do) |
| SĐT `type="number"` | Mất số 0 đầu (Tự Do) |
| Nút ghi "Đặt bàn" nhưng bấm vào lại gọi điện | Chữ trên nút không khớp hành động (Hải Xồm) |
| Số liệu mâu thuẫn giữa các trang | Tự Do ghi "15 cơ sở" ở một nơi và "19 cơ sở" ở nơi khác. Hệ thống phải lấy số liệu từ một nguồn duy nhất |
| `confirm()` của trình duyệt | Không theo phong cách chung, không nói rõ hậu quả |
| Ảnh không có `alt`, mở file Google Drive thay cho trang | Hải Xồm |
| Báo trạng thái chỉ bằng màu | Người mù màu không phân biệt được |
| Logo, ảnh, tên, hình minh họa của hai thương hiệu tham khảo | Bản quyền, nhãn hiệu |

---

## 18. Quy trình thiết kế và thứ tự làm

### 18.1 Các bước

| Bước | Việc | Sản phẩm |
|---|---|---|
| 1 | **Chốt quy chuẩn thiết kế (design token):** màu, font, khoảng cách, bo góc theo §2–§4 | File `tokens.css` (biến CSS) hoặc bảng màu và kiểu chữ trong Figma |
| 2 | **Trang mẫu thành phần:** vẽ đủ các thành phần ở §5–§6 với mọi trạng thái | Trang "Thành phần" trong Figma, hoặc một trang HTML tĩnh |
| 3 | **Bốn khung trang** ở §7 | 4 khung trống: khách, máy tính, máy tính bảng, màn bếp |
| 4 | **Phác khung thô (wireframe) đen trắng** cho các màn chính, dùng dữ liệu mẫu bàn B05 ngày 14/11/2026 | Wireframe, chưa tô màu |
| 5 | **Tự kiểm bằng luồng:** đi hết 4 luồng ở §10 trên wireframe, đếm số chạm, tìm chỗ bị kẹt | Ghi chú sửa |
| 6 | **Thiết kế chi tiết (hi-fi)** áp quy chuẩn lên wireframe | Màn hình hoàn chỉnh |
| 7 | **Chạy thử với người thật:** nhờ 2–3 người làm các việc "đặt bàn phòng VIP", "gọi 3 món qua QR", "thanh toán B05 bằng 2 hình thức". Ghi lại chỗ họ lúng túng | Danh sách sửa |
| 8 | **Duyệt theo checklist §19** rồi đưa vào báo cáo | Hình chụp màn hình kèm chú thích mã F1.x.y |

### 18.2 Thứ tự màn hình

Màn làm trước dựng được nhiều thành phần nhất, nên các màn sau gần như chỉ ghép lại.

| Đợt | Màn | Lý do |
|---|---|---|
| 1 | F1.1.1 Sơ đồ bàn · F1.2.2 Order của bàn | Dựng được thẻ bàn, thẻ món, nhãn, nút lọc, thanh tạm tính, khung máy tính bảng |
| 2 | F1.5.1 Hóa đơn bàn · F1.5.3 Thanh toán | Dựng được khung 3 cột, khối tiền, ô tiền, xác nhận |
| 3 | F1.2.4 Màn hình chế biến bếp và bar | Dựng được chế độ tối, bộ đếm giờ ra món |
| 4 | F1.8.5 Gọi món QR · F1.8.4 Đặt bàn online | Dùng lại thẻ món và tạm tính. Thêm hộp thoại đặt bàn |
| 5 | Trang chủ khách · F1.8.2 Tài khoản · F1.8.3 Ví voucher | Lớp thương hiệu: ảnh, thẻ voucher, thẻ hạng |
| 6 | Kho (tồn, phiếu, kiểm kê) · Quản lý (danh mục, hàng chờ duyệt, báo cáo) | Dùng lại khung bảng và khung danh sách + chi tiết |

### 18.3 Chia việc theo thành viên

Theo cách phân công các nghiệp vụ ở [README](../../README.md#thành-viên-và-phạm-vi):

- **TV1 (NV01, NV02):** sơ đồ bàn, order, màn bếp/bar, thực đơn, kho.
- **TV2 (NV03, NV04, NV05):** hóa đơn, thanh toán, nhân viên, báo cáo, phân hệ khách hàng.
- **Làm chung:** bước 1–3 (quy chuẩn, thành phần, khung trang), để giao diện của hai người đồng nhất.

---

## 19. Checklist duyệt một màn hình

- [ ] Chỉ có **một** nút màu vàng, và đó đúng là hành động chính.
- [ ] Tiêu đề trang và một câu ngữ cảnh rõ ràng. Đúng khung trang của thiết bị (§7).
- [ ] Màu chỉ lấy từ token (§2), không có mã màu lạ. Chữ đạt tương phản AA.
- [ ] Chỉ dùng Be Vietnam Pro, đúng thang cỡ chữ (§3.2).
- [ ] Tiền `1.018.000 đ`, ngày `dd/MM/yyyy`, giờ `HH:mm`. Giá có đơn vị tính.
- [ ] Mọi trạng thái có nhãn chữ, tên đúng tập trạng thái của README (§6).
- [ ] Form: nhãn ở trên ô, mặc định có nghĩa, lỗi nói rõ cách sửa, nút gửi chống bấm hai lần.
- [ ] Thao tác phá hủy có hộp xác nhận nói rõ hậu quả. Thao tác hủy, giảm giá, từ chối có ô lý do.
- [ ] Có đủ các trạng thái: đang tải, rỗng, lỗi, không có quyền.
- [ ] Vùng chạm ≥ 44px (≥ 48px ở máy tính bảng phục vụ). Dùng được bằng bàn phím.
- [ ] Chữ theo văn phong §14, dùng đúng từ vựng chuẩn.
- [ ] Không vi phạm mục nào ở §17.
- [ ] Ghi mã màn hình `F1.x.y` và mã quy tắc liên quan trên bản thiết kế.
