# Mẫu 02 · Phiếu nhập kho, hạn sử dụng và biên bản kiểm kê

> Biểu mẫu minh họa do nhóm xây dựng. Nhà cung cấp, đơn giá, số lượng và hạn sử dụng đều là dữ liệu mô phỏng.

**Mã mẫu:** KH-01 / KH-04 / KH-05 · **Ngày kinh doanh:** 14/11/2026 · **Thủ kho:** Vũ Văn Hải

Loại hàng theo QT-KH-07: **Tươi** là hàng tươi trong ngày, không theo dõi hạn sử dụng và phải về 0 cuối ngày. **HSD** là hàng có hạn sử dụng, nhập và xuất theo lô.

## 1. Phiếu nhập kho

### PN-20261114-01 · 07:35 · Hàng tươi

**Nhà cung cấp:** Mối hàng tươi chợ Long Biên (giả định)

| Nguyên liệu | Loại | ĐVT | SL giao | SL trả lại | SL nhập | Đơn giá (đồng) | Thành tiền (đồng) | Ghi chú |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Mực ống tươi | Tươi | kg | 2,5 | 0,4 | 2,1 | 280.000 | 588.000 | 0,4 kg không đạt, trả ngay (QT-KH-02) |
| Thịt ba chỉ | Tươi | kg | 5,0 | 0 | 5,0 | 140.000 | 700.000 | |
| **Tổng** | | | | | | | **1.288.000** | |

### PN-20261114-02 · 08:10 · Đồ uống

**Nhà cung cấp:** Đại lý bia Minh Phát (giả định)

| Nguyên liệu | Loại | ĐVT nhập | SL | Quy đổi | SL theo ĐVT kho | Mã lô | Hạn sử dụng | Đơn giá (đồng) | Thành tiền (đồng) |
| --- | --- | --- | ---: | --- | ---: | --- | --- | ---: | ---: |
| Bia Hà Nội chai 450 ml | HSD | Két | 5 | 1 két = 24 chai | 120 chai | BHN-261114 | 05/10/2027 | 300.000/két | 1.500.000 |
| Coca-Cola lon | HSD | Thùng | 2 | 1 thùng = 24 lon | 48 lon | COC-261114 | 20/06/2027 | 220.000/thùng | 440.000 |
| **Tổng** | | | | | | | | | **1.940.000** |

### PN-20261114-03 · 08:30 · Đồ đông lạnh

**Nhà cung cấp:** Kho đông lạnh Hải Hà (giả định)

| Nguyên liệu | Loại | ĐVT | SL | Mã lô | Hạn sử dụng | Đơn giá (đồng) | Thành tiền (đồng) |
| --- | --- | --- | ---: | --- | --- | ---: | ---: |
| Tôm sú đông lạnh | HSD | kg | 3,0 | TOM-261114 | 14/02/2027 | 380.000 | 1.140.000 |

Phiếu nhập hàng HSD thiếu hạn sử dụng thì hệ thống không cho lưu (QT-KH-07).

**Giá vốn bình quân bia Hà Nội sau nhập (QT-KH-01):** tồn trước nhập 10 két giá 290.000/két. (10 × 290.000 + 5 × 300.000) ÷ 15 = 293.333 đồng/két, tương đương 12.222 đồng/chai.

## 2. Hạn sử dụng theo lô

### 2.1. Kiểm tra đầu ngày (07:15)

Hệ thống lập danh sách cận hạn và hết hạn mỗi sáng (QT-KH-09, QT-KH-10).

| Nguyên liệu | Mã lô | Tồn lô | Hạn sử dụng | Còn lại | Ngưỡng cảnh báo | Trạng thái | Xử lý |
| --- | --- | ---: | --- | ---: | ---: | --- | --- |
| Đậu phộng rang túi 500 g | DP-260813 | 2 túi | 13/11/2026 | Đã quá 1 ngày | 15 ngày | **Hết hạn** | Lô tự khóa. Lập phiếu hủy HH-20261114-01. |
| Coca-Cola lon | COC-261020 | 60 lon | 05/12/2026 | 21 ngày | 30 ngày | **Cận hạn** | Pha chế bán lô này trước. Nếu sau 7 ngày chưa hết, quản lý ca báo chủ quán quyết định. Quán chưa có quy tắc món tặng (xem câu hỏi xác minh ở NV02 §3.5). |
| Ngô ngọt hạt đông lạnh | NGO-261030 | 4,0 kg | 30/11/2026 | 16 ngày | 7 ngày | Bình thường | |
| Tôm sú đông lạnh | TOM-261110 | 0,6 kg | 10/12/2026 | 26 ngày | 7 ngày | Bình thường | |

### 2.2. Xuất theo lô hết hạn trước (QT-KH-08)

| Nguyên liệu | Lô (hạn sử dụng) | Tồn đầu | Nhập | Xuất bán | Xuất hủy / điều chỉnh | Tồn cuối |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Bia Hà Nội chai | BHN-260926 (20/03/2027) | 240 | 0 | 186 | −2 (vỡ) | 52 |
| Bia Hà Nội chai | BHN-261114 (05/10/2027) | 0 | 120 | 0 | 0 | 120 |
| Coca-Cola lon | COC-261020 (05/12/2026) | 60 | 0 | 41 | 0 | 19 (cận hạn) |
| Coca-Cola lon | COC-261114 (20/06/2027) | 0 | 48 | 0 | 0 | 48 |
| Tôm sú đông lạnh | TOM-261110 (10/12/2026) | 0,6 | 0 | 0,6 | 0 | 0 |
| Tôm sú đông lạnh | TOM-261114 (14/02/2027) | 0 | 3,0 | 1,6 | Chờ duyệt −0,6 | 1,4 |
| Đậu phộng rang túi 500 g | DP-260813 (13/11/2026) | 2 | 0 | 0 | −2 (hết hạn) | 0 |
| Đậu phộng rang túi 500 g | DP-261101 (10/02/2027) | 10 | 0 | 4 | 0 | 6 |

Bán 186 chai bia đều trừ vào lô cũ BHN-260926 trước, lô mới chưa động tới.

## 3. Biên bản kiểm kê cuối ngày

**Thời điểm đếm:** 00:50 ngày 15/11/2026 (thuộc ngày kinh doanh 14/11) · **Người đếm và nhập:** Ngô Thị Lan (pha chế) với bia và Coca-Cola; Đỗ Minh Tuấn (quản lý ca) với tôm sú, ngô ngọt, đậu phộng và hàng tươi. Cả hai có tên trong danh sách đóng quán, thủ kho Vũ Văn Hải rà biên bản lúc 07:10 ngày 15/11 (QT-KH-04) ([mẫu 04 §2](mau-04-phan-ca-cham-cong.md), QT-NV-04)

| Nguyên liệu | Loại | ĐVT | Tồn đầu | Nhập | Xuất bán | Xuất hủy | Tồn sổ sách | Thực tế | Chênh lệch | Giá trị lệch (đồng) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bia Hà Nội chai | HSD | chai | 240 | 120 | 186 | 0 | 174 | 172 | −2 | −24.444 |
| Coca-Cola lon | HSD | lon | 60 | 48 | 41 | 0 | 67 | 67 | 0 | 0 |
| Tôm sú đông lạnh | HSD | kg | 0,6 | 3,0 | 2,2 | 0 | 1,4 | 0,8 | −0,6 | −228.000 |
| Ngô ngọt hạt đông lạnh | HSD | kg | 4,0 | 0 | 3,1 | 0,1 | 0,8 | 0,8 | 0 | 0 |
| Đậu phộng rang túi 500 g | HSD | túi | 12 | 0 | 4 | 2 | 6 | 6 | 0 | 0 |
| Mực ống tươi | Tươi | kg | 0 | 2,1 | 2,1 | 0 | 0 | 0 | 0 | 0 |
| Thịt ba chỉ | Tươi | kg | 0 | 5,0 | 4,6 | 0,4 | 0 | 0 | 0 | 0 |

Ghi chú:

- **Xuất bán** do hệ thống tự trừ theo định mức khi hóa đơn thanh toán (QT-KH-03). Mực: 7 đĩa × 0,3 kg = 2,1 kg. Đĩa thứ 7 được giữ tồn lúc 20:31 nên tồn khả dụng về 0 và món M034 tự chuyển `Tạm ngưng`. Lần gọi mực của bàn B05 lúc 20:38 bị chặn ngay trên app (xem [mẫu 01](mau-01-phieu-order.md)).
- Tôm sú: 22 nồi lẩu thái × 0,1 kg = 2,2 kg. Ngô ngọt: 31 đĩa ngô chiên bơ × 0,1 kg = 3,1 kg. Thịt ba chỉ: 23 đĩa ba chỉ nướng × 0,2 kg = 4,6 kg. Đậu phộng: 8 đĩa lạc rang tỏi × 0,5 túi = 4 túi.
- **Xuất hủy ngô ngọt 0,1 kg** là hao hụt của dòng ngô chiên bơ hủy sau chế biến tại bàn B05 (định mức 100 g/đĩa).
- Bia Hà Nội bán 186 chai đã trừ 3 chai bàn B05 trả lại.
- Hàng tươi (mực, thịt ba chỉ) tồn cuối luôn bằng 0. Phần thịt còn lại đã lập phiếu hủy cuối ngày ở mục 4.

## 4. Phiếu hủy

| Số phiếu | Thời điểm | Loại hủy | Nguyên liệu | Lô | SL | Giá trị (đồng) | Lập | Xác nhận |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| HH-20261114-01 | 07:20 | Hết hạn (QT-KH-10) | Đậu phộng rang túi 500 g | DP-260813 | 2 túi | 70.000 | Vũ Văn Hải (thủ kho, ca kho) | Bùi Thanh Sơn (quản lý ca A), 10:05 khi vào ca. Lô đã tự khóa từ 07:15 nên chờ xác nhận không làm lô bị bán. |
| HC-20261114-01 | 23:45 | Hàng tươi cuối ngày (QT-KH-11) | Thịt ba chỉ | — | 0,4 kg | 56.000 | Bếp trưởng | Đỗ Minh Tuấn (quản lý ca) |

## 5. Xử lý chênh lệch (QT-KH-04)

| Nguyên liệu | Lệch | Tỷ lệ | Vượt ngưỡng (2% hoặc 200.000 đồng)? | Lý do ghi nhận | Người duyệt | Trạng thái |
| --- | ---: | ---: | --- | --- | --- | --- |
| Bia Hà Nội chai | −2 chai | 1,1% | Không | Vỡ 2 chai khi bê két lúc 21:10, chưa lập phiếu hủy | Đỗ Minh Tuấn (quản lý ca) | Đã duyệt, lập phiếu điều chỉnh ĐC-20261114-01, trừ vào lô BHN-260926 |
| Tôm sú đông lạnh | −0,6 kg | 43% | Có | Chưa rõ, nghi ghi thiếu định mức tôm trong lẩu thái | Chủ quán | Chờ duyệt, xử lý sáng 15/11 |

Tồn sổ sách không bị sửa đè. Phiếu điều chỉnh ghi số trước, số sau, lô, lý do và người duyệt.
