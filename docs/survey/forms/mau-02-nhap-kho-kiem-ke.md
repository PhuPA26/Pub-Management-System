# Mẫu 02 · Phiếu nhập kho và biên bản kiểm kê

> Biểu mẫu minh họa do nhóm xây dựng. Nhà cung cấp, đơn giá và số lượng đều là dữ liệu mô phỏng.

**Mã mẫu:** KH-01 / KH-04 · **Ngày kinh doanh:** 14/11/2026 · **Thủ kho:** Vũ Văn Hải

## 1. Phiếu nhập kho

### PN-20261114-01 · 07:35 · Hàng tươi

**Nhà cung cấp:** Mối hải sản chợ Long Biên (giả định)

| Nguyên liệu | ĐVT | SL giao | SL trả lại | SL nhập | Đơn giá (đồng) | Thành tiền (đồng) | Ghi chú |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Mực ống tươi | kg | 2,5 | 0,4 | 2,1 | 280.000 | 588.000 | 0,4 kg không đạt, trả ngay (QT-KH-02) |
| Tôm sú | kg | 3,0 | 0 | 3,0 | 380.000 | 1.140.000 | |
| **Tổng** | | | | | | **1.728.000** | |

### PN-20261114-02 · 08:10 · Đồ uống

**Nhà cung cấp:** Đại lý bia Minh Phát (giả định)

| Nguyên liệu | ĐVT nhập | SL | Quy đổi | SL theo ĐVT kho | Đơn giá (đồng) | Thành tiền (đồng) |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Bia Hà Nội chai 450 ml | Két | 5 | 1 két = 24 chai | 120 chai | 300.000/két | 1.500.000 |
| Coca-Cola lon | Thùng | 2 | 1 thùng = 24 lon | 48 lon | 220.000/thùng | 440.000 |
| **Tổng** | | | | | | **1.940.000** |

**Giá vốn bình quân bia Hà Nội sau nhập (QT-KH-01):** tồn trước nhập 10 két giá 290.000/két. (10 × 290.000 + 5 × 300.000) ÷ 15 = 293.333 đồng/két, tương đương 12.222 đồng/chai.

## 2. Biên bản kiểm kê cuối ngày

**Thời điểm đếm:** 00:50 ngày 15/11/2026 (thuộc ngày kinh doanh 14/11) · **Người đếm:** Ngô Thị Lan (pha chế), Đỗ Minh Tuấn (quản lý ca)

| Nguyên liệu | ĐVT | Tồn đầu | Nhập | Xuất bán | Xuất hủy | Tồn sổ sách | Thực tế | Chênh lệch | Giá trị lệch (đồng) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bia Hà Nội chai | chai | 240 | 120 | 186 | 0 | 174 | 172 | −2 | −24.444 |
| Coca-Cola lon | lon | 60 | 48 | 41 | 0 | 67 | 67 | 0 | 0 |
| Mực ống tươi | kg | 0 | 2,1 | 2,1 | 0 | 0 | 0 | 0 | 0 |
| Tôm sú | kg | 0,6 | 3,0 | 2,2 | 0 | 1,4 | 0,8 | −0,6 | −228.000 |
| Ngô ngọt | kg | 4,0 | 0 | 3,1 | 0,1 | 0,8 | 0,8 | 0 | 0 |

Ghi chú:

- **Xuất bán** do hệ thống tự trừ theo định mức khi hóa đơn thanh toán (QT-KH-03). Mực: 7 đĩa × 0,3 kg = 2,1 kg. Đĩa thứ 7 được giữ tồn lúc 20:31 nên tồn khả dụng về 0 và món M034 tự chuyển `Tạm ngưng`. Lần gọi mực của bàn B05 lúc 20:38 bị chặn ngay trên app (xem [mẫu 01](mau-01-phieu-order.md)).
- Tôm sú: 22 nồi lẩu thái × 0,1 kg = 2,2 kg. Ngô ngọt: 31 đĩa ngô chiên bơ × 0,1 kg = 3,1 kg.
- **Xuất hủy ngô ngọt 0,1 kg** là hao hụt của dòng ngô chiên bơ hủy sau chế biến tại bàn B05 (định mức 100 g/đĩa).
- Bia Hà Nội bán 186 chai đã trừ 3 chai bàn B05 trả lại.

## 3. Xử lý chênh lệch (QT-KH-04)

| Nguyên liệu | Lệch | Tỷ lệ | Vượt ngưỡng (2% hoặc 200.000 đồng)? | Lý do ghi nhận | Người duyệt | Trạng thái |
| --- | ---: | ---: | --- | --- | --- | --- |
| Bia Hà Nội chai | −2 chai | 1,1% | Không | Vỡ 2 chai khi bê két lúc 21:10, chưa lập phiếu hủy | Đỗ Minh Tuấn (quản lý ca) | Đã duyệt, lập phiếu điều chỉnh ĐC-20261114-01 |
| Tôm sú | −0,6 kg | 43% | Có | Chưa rõ, nghi ghi thiếu định mức tôm trong lẩu thái | Chủ quán | Chờ duyệt, xử lý sáng 15/11 |

Tồn sổ sách không bị sửa đè. Phiếu điều chỉnh ghi số trước, số sau, lý do và người duyệt.
