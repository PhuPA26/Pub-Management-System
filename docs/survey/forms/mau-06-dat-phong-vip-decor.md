# Mẫu 06 · Đặt phòng VIP và yêu cầu decor

> Biểu mẫu minh họa do nhóm xây dựng. Tên khách, giá gói, số tiền và giờ giấc đều là dữ liệu mô phỏng. Tiệc diễn ra ngày 15/11/2026 và tiền cọc thu ngày 10/11/2026, nên không ảnh hưởng số liệu ngày kinh doanh 14/11 ở mẫu 01–05.

**Mã mẫu:** BG-05 / HD-01 · **Phòng:** P02 (tầng 2, 12 chỗ) · **Giờ khách đến:** 19:00 Chủ nhật 15/11/2026  
**Mã đặt phòng:** DP-20261110-07 · **Mã yêu cầu decor:** YCD-20261110-07

## 1. Đặt phòng và yêu cầu decor

**Tiếp nhận:** 14:20 ngày 10/11/2026, qua điện thoại. Thu ngân phụ trách bàn ca A nhận cuộc gọi và chuyển yêu cầu phòng VIP sang quản lý ca Bùi Thanh Sơn (QT-BG-01).

| Mục | Nội dung |
| --- | --- |
| Khách đặt | Anh Huy (tên giả định), số điện thoại che bớt 09xx xxx 512 |
| Số khách | 12 |
| Dịp | Sinh nhật 30 tuổi |
| Gói decor | Sinh nhật (800.000 đồng, đặt trước tối thiểu 24 giờ, thời gian chuẩn bị 60 phút) |
| Phụ kiện thêm | Bóng số "30" cỡ lớn, 100.000 đồng (có trong bảng giá phụ kiện, không cần chủ quán duyệt) |
| Chữ thể hiện | HAPPY BIRTHDAY MINH ANH |
| Màu chủ đạo | Xanh dương và trắng |
| Ghi chú | Khách mang bánh kem tới lúc 18:45, quán bảo quản tủ mát và mang ra lúc 20:00 kèm nến |
| Giờ phải xong decor | 18:30 (30 phút trước giờ khách đến, QT-BG-12) |
| **Phí decor** | **900.000 đồng** |
| **Tiền cọc (50%)** | **450.000 đồng, hạn thu 14:20 ngày 11/11/2026** (QT-BG-11) |

Kiểm tra thời gian đặt trước: từ 14:20 ngày 10/11 đến 19:00 ngày 15/11 là hơn 5 ngày, lớn hơn 24 giờ tối thiểu của gói Sinh nhật (QT-BG-10).

## 2. Phiếu thu cọc (NV03)

| Mục | Nội dung |
| --- | --- |
| Số phiếu | TC-20261110-01 |
| Thời điểm | 15:05 ngày 10/11/2026 |
| Số tiền | 450.000 đồng, chuyển khoản, nội dung "DP20261110-07" |
| Người thu | Vũ Thị Ngân (thu ngân ca A) |
| Trạng thái | `Đang giữ`, chưa tính doanh thu (QT-HD-09) |

Sau khi có cọc, yêu cầu decor chuyển `Đã xác nhận` và phòng P02 chuyển `Đã đặt` cho tối 15/11.

## 3. Lịch sử thay đổi

| Thời điểm | Nội dung đổi | Người sửa | Phí decor |
| --- | --- | --- | ---: |
| 12/11/2026 10:15 | Khách đổi màu chủ đạo từ hồng sang xanh dương và trắng | Bùi Thanh Sơn | Không đổi, 900.000 |

Thay đổi được nhận vì còn trước giờ bắt đầu chuẩn bị (17:30 ngày 15/11).

## 4. Việc decor ngày 15/11/2026

**Giờ bắt đầu:** 17:30 (giờ phải xong 18:30 − 60 phút chuẩn bị) · **Giao cho:** Nguyễn Thị Mai, Phạm Thu Trang (phục vụ ca B) · **Quản lý ca kiểm tra:** Đỗ Minh Tuấn

| Hạng mục | Đánh dấu | Giờ xong |
| --- | --- | --- |
| Khăn trải bàn màu trắng, nến bàn | Xong | 17:45 |
| Bóng bay xanh dương và trắng theo bàn | Xong | 17:55 |
| Cổng bóng ở cửa phòng | Xong | 18:10 |
| Bộ chữ dán HAPPY BIRTHDAY MINH ANH trên tường | Xong | 18:15 |
| Bóng số "30" | Xong | 18:18 |

**Xác nhận hoàn tất:** 18:22, đúng hạn trước 18:30, quản lý ca tải 2 ảnh chụp phòng lên hệ thống.

Bánh kem khách mang tới lúc 18:45 là ghi chú phục vụ, không thuộc danh sách hạng mục decor: phục vụ nhận và cất tủ mát lúc 18:47, mang ra lúc 20:00 kèm nến.

**Vật tư tiêu hao xuất kho (phiếu XD-20261115-01 lập lúc 17:30 theo danh mục gói Sinh nhật và phụ kiện, Đỗ Minh Tuấn xác nhận, QT-KH-12):** 30 bóng bay xanh dương, 20 bóng bay trắng, 1 bóng số "30", 6 nến bàn, 1 cuộn băng dính hai mặt. Bộ chữ dán, cổng bóng khung và khăn trải bàn là đồ dùng lại, không xuất kho.

## 5. Hóa đơn của phòng P02 (NV03)

**Số hóa đơn:** HD-20261115-0052 · **Giờ thanh toán:** 22:40 ngày 15/11/2026

| Khoản | Số tiền (đồng) |
| --- | ---: |
| Món ăn (chi tiết lược bớt) | 2.600.000 |
| Đồ uống (chi tiết lược bớt) | 1.600.000 |
| **Tạm tính đồ ăn uống** | **4.200.000** |
| Giảm giá KM-11 (5% × 2.600.000 món ăn) | −130.000 |
| Phụ thu phòng riêng 10% × (4.200.000 − 130.000) | 407.000 |
| Phí decor (không giảm giá, không tính phụ thu) | 900.000 |
| **Tổng** | **5.377.000** |
| Trừ tiền cọc TC-20261110-01 | −450.000 |
| **Còn phải trả** | **4.927.000** |

Khi thanh toán, phiếu cọc chuyển `Đã trừ vào hóa đơn`. Doanh thu ngày 15/11 ghi nhận đủ phí decor 900.000 đồng.

## 6. Nếu khách hủy (minh họa QT-BG-11)

| Thời điểm hủy | Cách xử lý cọc 450.000 đồng |
| --- | --- |
| Đến 19:00 ngày 14/11, tính cả đúng 19:00 (từ 24 giờ trở lên trước giờ đến) | Hoàn đủ 450.000 đồng bằng phiếu hoàn cọc, quản lý ca duyệt (QT-HD-11). Phòng P02 trở về `Trống` cho tối 15/11. |
| Sau 19:00 ngày 14/11, ví dụ 19:01 | Quán giữ cọc để bù vật tư và công chuẩn bị. Cọc chuyển thành doanh thu dịch vụ decor của ngày hủy (QT-HD-09). |
| Khách không đến | Phòng P02 được giữ đến 20:00 ngày 15/11 (giờ hẹn + 60 phút), không tự nhả. Quản lý ca liên hệ khách rồi xác nhận `Không đến`; cọc xử lý như hủy muộn (QT-BG-02, QT-BG-11). |
