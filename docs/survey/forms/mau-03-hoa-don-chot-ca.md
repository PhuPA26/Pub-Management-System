# Mẫu 03 · Hóa đơn thanh toán và phiếu chốt ca

> Biểu mẫu minh họa do nhóm xây dựng. Số tiền, mã giao dịch và tên người đều là dữ liệu mô phỏng.

**Mã mẫu:** HD-01 / HD-04 · **Ngày kinh doanh:** 14/11/2026

## 1. Hóa đơn thanh toán

**Số hóa đơn:** HD-20261114-0047 · **Order:** OD-20261114-031 · **Bàn:** B05 · **Số khách:** 4  
**Giờ vào:** 18:42 · **Giờ thanh toán:** 21:50 · **Thu ngân:** Lê Thị Hoa · **Phục vụ:** Trần Văn Nam

| Món | SL | Đơn giá (đồng) | Thành tiền (đồng) |
| --- | ---: | ---: | ---: |
| Lẩu thái hải sản | 1 | 280.000 | 280.000 |
| Gà rang muối (nửa con) | 1 | 180.000 | 180.000 |
| Nem chua rán | 2 | 65.000 | 130.000 |
| Ngô chiên bơ | 1 | 50.000 | 50.000 |
| Bia Hà Nội chai 450 ml | 21 | 18.000 | 378.000 |
| Khăn lạnh | 4 | 3.000 | 12.000 |
| Đá viên | 2 | 10.000 | 20.000 |
| **Tạm tính** | | | **1.050.000** |
| Giảm giá KM-11 "Giảm 5% món ăn cho hóa đơn từ 1.000.000 đồng" (5% × 640.000) | | | −32.000 |
| Phụ thu | | | 0 |
| **Tổng thanh toán** | | | **1.018.000** |

| Phương thức | Số tiền (đồng) | Chi tiết |
| --- | ---: | --- |
| Tiền mặt | 500.000 | Khách đưa 500.000, tiền thừa 0 |
| Chuyển khoản | 518.000 | Mã giao dịch giả lập FT26318-0047, nội dung "HD20261114-0047" |
| **Cộng** | **1.018.000** | Khớp tổng thanh toán (QT-HD-04) |

**Không tính trên hóa đơn:** 1 ngô chiên bơ hủy sau chế biến (quản lý ca Đỗ Minh Tuấn duyệt) và 3 chai bia trả lại chưa mở. Món mực nướng sa tế bị chặn ngay khi gọi vì hết tồn nên không có trong order. Chi tiết tại [mẫu 01](mau-01-phieu-order.md).

**Giao dịch khi thanh toán (QT-HD-06):** hóa đơn `Đã thanh toán` → order OD-20261114-031 đóng → kho trừ theo định mức → bàn B05 chuyển `Chờ dọn` → 21:56 phục vụ xác nhận dọn xong, bàn về `Trống`.

## 2. Phiếu hoàn tiền

**Số phiếu:** HT-20261114-01 · **Hóa đơn gốc:** HD-20261114-0039 (bàn S07) · **Giờ:** 21:15

| Nội dung | Giá trị |
| --- | --- |
| Số tiền hoàn | 150.000 đồng, tiền mặt |
| Lý do | Sau khi thanh toán, khách phàn nàn đĩa mực nướng sa tế bị cháy. Quản lý ca đồng ý hoàn tiền món đó. |
| Người đề nghị | Lê Thị Hoa (thu ngân) |
| Người duyệt | Đỗ Minh Tuấn (quản lý ca) |
| Ảnh hưởng kho | Không hoàn nhập kho vì món đã chế biến và phục vụ |

## 3. Phiếu chốt ca thu ngân

**Ca:** B · **Thu ngân:** Lê Thị Hoa · **Giờ chốt:** 00:40 ngày 15/11/2026 · **Quản lý ca nhận:** Đỗ Minh Tuấn

| Chỉ tiêu | Số hệ thống (đồng) | Thực tế (đồng) | Chênh lệch (đồng) |
| --- | ---: | ---: | ---: |
| Số hóa đơn đã thanh toán | 48 | | |
| Tiền đầu ca | 2.000.000 | | |
| Tiền mặt thu | 17.850.000 | | |
| Tiền mặt hoàn | −150.000 | | |
| Thu cọc decor bằng tiền mặt | 0 | | |
| Hoàn cọc decor bằng tiền mặt | 0 | | |
| **Tiền mặt phải có trong két** | **19.700.000** | **19.680.000** | **−20.000** |
| Chuyển khoản | 21.400.000 | 21.400.000 | 0 |
| Thẻ | 1.900.000 | 1.900.000 | 0 |

**Lý do chênh lệch:** thiếu 20.000 đồng, nghi trả thừa tiền lẻ giờ cao điểm. Dưới 50.000 đồng nên không phải báo chủ quán ngay (QT-HD-07), vẫn hiện trên báo cáo kiểm soát ở [mẫu 05](mau-05-bao-cao-ngay.md).

Ca A cùng ngày: 14 hóa đơn, tiền mặt 1.500.000, chuyển khoản 5.550.000, thẻ 600.000, không chênh lệch.
