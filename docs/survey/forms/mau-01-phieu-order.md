# Mẫu 01 · Phiếu order và phiếu chế biến

> Biểu mẫu minh họa do nhóm xây dựng. Tên người, món, giá và giờ đều là dữ liệu mô phỏng. Phần 1 là phiếu giấy theo hiện trạng, phần 2 là cùng order đó ghi theo luồng của hệ thống mới.

**Mã mẫu:** BG-02  
**Bàn:** B05 (tầng 1, 6 chỗ) · **Số khách:** 4 · **Ngày kinh doanh:** 14/11/2026 (thứ Bảy)  
**Phục vụ:** Trần Văn Nam (ca B) · **Giờ mở bàn:** 18:42

## 1. Phiếu order giấy (hiện trạng)

Phiếu ba liên, phục vụ ghi tay. Liên 1 đưa bếp hoặc bar, liên 2 phục vụ giữ, liên 3 kẹp tại quầy thu ngân.

| Phiếu | Giờ | Món | SL | Ghi chú | Gửi |
| --- | --- | --- | ---: | --- | --- |
| Gốc | 18:44 | Bia Hà Nội chai | 24 | 1 két, lấy lạnh | Bar |
| Gốc | 18:44 | Khăn lạnh | 4 | | Bar |
| Gốc | 18:44 | Đá viên | 2 | | Bar |
| Gốc | 18:45 | Lẩu thái hải sản | 1 | Ít cay | Bếp |
| Gốc | 18:45 | Gà rang muối (nửa con) | 1 | | Bếp |
| Gốc | 18:45 | Nem chua rán | 2 | | Bếp |
| Thêm 1 | 19:55 | Ngô chiên bơ | 1 | | Bếp |
| Thêm 2 | 20:10 | Ngô chiên bơ | 1 | *(khách gọi trùng, xem mục 3)* | Bếp |
| Thêm 3 | 20:38 | Mực nướng sa tế | 1 | | Bếp nướng |

## 2. Order theo hệ thống mới

**Mã order:** OD-20261114-031 · **Trạng thái cuối:** Đã đóng (thanh toán ở [mẫu 03](mau-03-hoa-don-chot-ca.md))

| # | Giờ gọi | Món | Mã | SL gọi | SL tính | Đơn giá (đồng) | Trạng thái dòng | Nơi làm |
| ---: | --- | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | 18:44 | Bia Hà Nội chai 450 ml | D001 | 24 | 21 | 18.000 | Đã phục vụ, trả lại 3 | Bar |
| 2 | 18:44 | Khăn lạnh | D031 | 4 | 4 | 3.000 | Đã phục vụ | Bar |
| 3 | 18:44 | Đá viên | D030 | 2 | 2 | 10.000 | Đã phục vụ | Bar |
| 4 | 18:45 | Lẩu thái hải sản | M041 | 1 | 1 | 280.000 | Đã phục vụ | Bếp |
| 5 | 18:45 | Gà rang muối (nửa con) | M021 | 1 | 1 | 180.000 | Đã phục vụ | Bếp |
| 6 | 18:45 | Nem chua rán | M012 | 2 | 2 | 65.000 | Đã phục vụ | Bếp |
| 7 | 19:55 | Ngô chiên bơ | M015 | 1 | 1 | 50.000 | Đã phục vụ | Bếp |
| 8 | 20:10 | Ngô chiên bơ | M015 | 1 | 0 | 50.000 | Hủy sau chế biến | Bếp |
| 9 | 20:38 | Mực nướng sa tế | M034 | 1 | 0 | 150.000 | Hủy do hết món | Bếp nướng |

## 3. Nhật ký hủy món và trả lại

| Dòng | Thời điểm | Loại | Lý do | Người đề nghị | Người duyệt | Ảnh hưởng kho |
| ---: | --- | --- | --- | --- | --- | --- |
| 9 | 20:40 | Hủy do hết món (QT-BG-03) | Bếp báo hết mực, món M034 chuyển `Tạm ngưng` | Bếp nướng | Không cần duyệt | Không xuất |
| 8 | 20:22 | Hủy sau chế biến (QT-BG-04) | Khách gọi trùng, món đã làm xong khi phát hiện | Trần Văn Nam | Đỗ Minh Tuấn (quản lý ca) | Xuất hao hụt theo định mức |
| 1 | 21:44 | Trả lại đồ uống chưa mở (QT-BG-06) | Khách về, còn 3 chai nguyên | Trần Văn Nam | Không cần duyệt | 3 chai quay lại tồn |

## 4. Phiếu chế biến bếp (màn hình bếp)

| Giờ nhận | Bàn | Món | SL | Ghi chú | Bắt đầu | Xong |
| --- | --- | --- | ---: | --- | --- | --- |
| 18:45 | B05 | Lẩu thái hải sản | 1 | Ít cay | 18:47 | 18:58 |
| 18:45 | B05 | Gà rang muối | 1 | | 18:48 | 19:06 |
| 18:45 | B05 | Nem chua rán | 2 | | 18:46 | 18:55 |
| 19:55 | B05 | Ngô chiên bơ | 1 | | 19:57 | 20:05 |
| 20:10 | B05 | Ngô chiên bơ | 1 | | 20:12 | 20:19 |
| 20:38 | B05 | Mực nướng sa tế | 1 | | — | Báo hết 20:40 |

**Đối chiếu:** món ăn tính tiền 280.000 + 180.000 + 130.000 + 50.000 = 640.000 đồng. Đồ uống và khác 21 × 18.000 + 12.000 + 20.000 = 410.000 đồng. Tạm tính 1.050.000 đồng, khớp hóa đơn ở mẫu 03.
