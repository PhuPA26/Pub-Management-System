# Mẫu 01 · Phiếu order và màn hình bếp

> Biểu mẫu minh họa do nhóm xây dựng. Tên người, món, giá và giờ đều là dữ liệu mô phỏng. Phần 1 là phiếu giấy theo hiện trạng. Phần 2–5 là cùng lượt khách đó khi chạy theo quy trình thiết kế lại ở [NV01 §4](../01-quan-ly-ban-va-goi-mon.md#4-quy-trình-thiết-kế-lại-cho-hệ-thống-mới-đề-xuất).

**Mã mẫu:** BG-02  
**Bàn:** B05 (tầng 1, 6 chỗ) · **Số khách:** 4 · **Ngày kinh doanh:** 14/11/2026 (thứ Bảy)  
**Thu ngân phụ trách bàn:** Đặng Thu Hằng (ca B) · **Thu ngân thanh toán:** Lê Thị Hoa (ca B) · **Phục vụ:** Trần Văn Nam (ca B, khu tầng 1)

## 1. Phiếu order giấy (hiện trạng)

Phiếu ba liên, phục vụ ghi tay. Liên 1 đưa bếp hoặc bar, liên 2 phục vụ giữ, liên 3 kẹp tại quầy thu ngân. Theo cách cũ, phục vụ nhận cả món mực nướng lúc 20:38 rồi mới bị bếp báo hết, khách đã chờ mà vẫn phải đổi món.

| Phiếu | Giờ | Món | SL | Ghi chú | Gửi |
| --- | --- | --- | ---: | --- | --- |
| Gốc | 18:44 | Bia Hà Nội chai | 24 | 1 két, lấy lạnh | Bar |
| Gốc | 18:44 | Khăn lạnh | 4 | | Bar |
| Gốc | 18:44 | Đá viên | 2 | | Bar |
| Gốc | 18:45 | Lẩu thái hải sản | 1 | Ít cay | Bếp |
| Gốc | 18:45 | Gà rang muối (nửa con) | 1 | | Bếp |
| Gốc | 18:45 | Nem chua rán | 2 | | Bếp |
| Thêm 1 | 19:55 | Ngô chiên bơ | 1 | | Bếp |
| Thêm 2 | 20:10 | Ngô chiên bơ | 1 | Khách gọi trùng | Bếp |
| Thêm 3 | 20:38 | Mực nướng sa tế | 1 | Bếp báo hết lúc 20:45 | Bếp nướng |

## 2. Đăng ký và xếp bàn tại thu ngân

| Giờ | Thao tác | Dữ liệu trên hệ thống |
| --- | --- | --- |
| 18:40 | Khách đến quầy, thu ngân nhập 4 khách, khu vực "trong nhà" | Còn 9/30 bàn trống. 5 bàn trong nhà đủ 4 chỗ trở lên: B02, B05, B09, B12, B14. B09 có đặt trước lúc 19:15 nên bị cảnh báo (QT-BG-02). |
| 18:40 | Thu ngân phụ trách bàn chọn B05 | B05: `Trống` → `Đang phục vụ`. Mở order OD-20261114-031. Còn 8/30 bàn trống. |
| 18:41 | Hệ thống báo phục vụ | App của Trần Văn Nam: "Bàn B05, 4 khách". |
| 18:42 | Phục vụ dẫn khách vào bàn | |

## 3. Order trên app

**Mã order:** OD-20261114-031 · **Trạng thái cuối:** Đã đóng (thanh toán ở [mẫu 03](mau-03-hoa-don-chot-ca.md))

| # | Giờ gửi | Món | Mã | Còn bán được khi gửi | SL gọi | SL tính | Đơn giá (đồng) | Trạng thái dòng | Nơi làm |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| 1 | 18:44 | Bia Hà Nội chai 450 ml | D001 | 268 | 24 | 21 | 18.000 | Đã phục vụ, trả lại 3 | Bar |
| 2 | 18:44 | Khăn lạnh | D031 | Không định mức | 4 | 4 | 3.000 | Đã phục vụ | Bar |
| 3 | 18:44 | Đá viên | D030 | Không định mức | 2 | 2 | 10.000 | Đã phục vụ | Bar |
| 4 | 18:45 | Lẩu thái hải sản | M041 | 21 | 1 | 1 | 280.000 | Đã phục vụ | Bếp |
| 5 | 18:45 | Gà rang muối (nửa con) | M021 | 14 | 1 | 1 | 180.000 | Đã phục vụ | Bếp |
| 6 | 18:45 | Nem chua rán | M012 | 30 | 2 | 2 | 65.000 | Đã phục vụ | Bếp |
| 7 | 19:55 | Ngô chiên bơ | M015 | 19 | 1 | 1 | 50.000 | Đã phục vụ | Bếp |
| 8 | 20:10 | Ngô chiên bơ | M015 | 15 | 1 | 0 | 50.000 | Hủy sau chế biến | Bếp |

"Còn bán được khi gửi" là số phần tính từ tồn khả dụng ÷ định mức tại thời điểm gửi (QT-KH-06). Ví dụ bia Hà Nội lúc 18:44: tồn sổ sách 334 chai (240 tồn đầu + 120 nhập − 26 chai đã trừ kho theo các hóa đơn thanh toán trước 18:44, chủ yếu của ca A), các bàn khác đang giữ 66 chai, còn 268 chai.

## 4. Nhật ký gọi món bị chặn, hủy món và trả lại

| Thời điểm | Dòng | Loại | Chi tiết | Người | Duyệt | Ảnh hưởng tồn |
| --- | ---: | --- | --- | --- | --- | --- |
| 20:22 | 8 | Hủy sau chế biến (QT-BG-04) | Khách gọi trùng, món đã làm xong khi phát hiện | Trần Văn Nam | Đỗ Minh Tuấn (quản lý ca) | Lượng giữ chuyển thành xuất hao hụt |
| 20:38 | — | Gọi món bị chặn (QT-BG-03) | Khách muốn gọi mực nướng sa tế. App hiện "Hết, còn 0 phần" vì bàn S02 đã giữ đĩa cuối lúc 20:31 và món đã tự `Tạm ngưng`. Phục vụ báo khách ngay tại bàn, khách không gọi thêm. | Trần Văn Nam | Không cần | Không giữ tồn |
| 21:44 | 1 | Trả lại đồ uống chưa mở (QT-BG-06) | Khách về, còn 3 chai nguyên | Trần Văn Nam | Không cần | Trả lại 3 chai đang giữ |

## 5. Màn hình bếp và bar

Hạn ra món = giờ gửi + thời gian chuẩn (NV02). Vàng khi đã dùng 80% thời gian chuẩn, đỏ khi quá hạn (QT-BG-09).

| Giờ gửi | Bàn | Món | SL | Ghi chú | Chuẩn | Hạn ra món | Bắt đầu | Xong | Kết quả |
| --- | --- | --- | ---: | --- | ---: | --- | --- | --- | --- |
| 18:44 | B05 | Bia Hà Nội, khăn lạnh, đá | — | | 3 phút | 18:47 | 18:44 | 18:46 | Đúng hạn |
| 18:45 | B05 | Lẩu thái hải sản | 1 | Ít cay | 12 phút | 18:57 | 18:47 | 18:56 | Đúng hạn |
| 18:45 | B05 | Nem chua rán | 2 | | 10 phút | 18:55 | 18:46 | 18:55 | Đúng hạn (vàng lúc 18:53) |
| 18:45 | B05 | Gà rang muối | 1 | | 20 phút | 19:05 | 18:48 | 19:06 | **Trễ 1 phút** (đỏ lúc 19:05, quản lý ca được báo) |
| 19:55 | B05 | Ngô chiên bơ | 1 | | 8 phút | 20:03 | 19:57 | 20:03 | Đúng hạn |
| 20:10 | B05 | Ngô chiên bơ | 1 | | 8 phút | 20:18 | 20:12 | 20:17 | Đúng hạn, sau đó bị hủy |

Khi món xong, app của phục vụ báo "B05 · Gà rang muối đã xong". Phục vụ bưng ra và xác nhận `Đã phục vụ`.

**Đối chiếu:** món ăn tính tiền 280.000 + 180.000 + 130.000 + 50.000 = 640.000 đồng. Đồ uống và khác 21 × 18.000 + 12.000 + 20.000 = 410.000 đồng. Tạm tính 1.050.000 đồng, khớp hóa đơn ở mẫu 03.
