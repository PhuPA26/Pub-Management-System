# 02. Quản lý thực đơn và kho

> Hiện trạng mô phỏng tại Quán nhậu Sông Quê (tên giả định) theo kịch bản ở [README §1](README.md#1-thông-tin-khảo-sát). Mục 1–8 mô tả cách quán đang làm trong kịch bản, trừ nội dung có nhãn *(đề xuất)*. Cột **Loại** ở mục 7 theo quy ước ở [NV01](01-quan-ly-ban-va-goi-mon.md). Mục 9 là yêu cầu cho hệ thống mới. Phụ trách: TV1.

## 1. Mục đích nghiệp vụ

Quản lý danh mục món ăn, đồ uống và giá bán để phục vụ gọi món và tính tiền. Quản lý nguyên liệu, nhập kho, xuất kho và kiểm kê để chủ quán biết lượng hàng tồn, giá vốn và phát hiện thất thoát. Thực đơn nối với kho qua **định mức**: mỗi món bán ra làm giảm tồn của các nguyên liệu tương ứng.

## 2. Đối tượng tham gia

| Đối tượng | Công việc |
| --- | --- |
| Chủ quán | Quyết định món mới, giá bán, ngừng kinh doanh món. Duyệt định mức và chênh lệch kiểm kê vượt ngưỡng. |
| Quản lý ca | Cập nhật thực đơn theo quyết định của chủ quán, tạm ngưng món trong ca. |
| Bếp trưởng | Đề xuất món mới, xác nhận định mức nguyên liệu, báo hết món, đề nghị nhập hàng. |
| Pha chế quầy bar | Báo hết đồ uống, nhận lại chai khách trả, đếm bia tủ mát cuối ca. |
| Thủ kho kiêm mua hàng | Đặt hàng, nhận hàng, nhập kho, xuất hủy, trả nhà cung cấp, kiểm kê. |
| Nhà cung cấp | Giao hàng kèm phiếu giao hoặc hóa đơn mua vào. |

## 3. Quy trình nghiệp vụ hiện tại

### 3.1. Thực đơn và giá bán

| Bước | Ai, ở đâu và khi nào | Công việc và cách thực hiện | Kết quả |
| --- | --- | --- | --- |
| 1. Đề xuất | Bếp trưởng hoặc chủ quán, khi muốn thêm món hoặc đổi giá | Bếp nấu thử, ước lượng nguyên liệu, giá vốn. Chủ quán định giá bán. | Món và giá dự kiến. |
| 2. Ban hành | Chủ quán | Báo quản lý ca, in lại thực đơn giấy khi đủ nhiều thay đổi. Món mới chưa in thì phục vụ đọc miệng cho khách. | Thực đơn mới, máy tính tiền được thu ngân cập nhật giá. |
| 3. Tạm ngưng trong ngày | Bếp báo phục vụ khi hết nguyên liệu | Báo miệng, không ghi lại. | Phục vụ báo khách món hết. |

Thực đơn hiện có khoảng 80 món ăn chia các nhóm: Mồi nhậu, Đồ nướng, Lẩu, Hải sản, Rau và cơm. Khoảng 30 đồ uống chia các nhóm: Bia chai, Bia lon, Bia hơi, Rượu, Nước ngọt và khác (đá, khăn lạnh). Ví dụ:

| Mã | Món | Nhóm | Đơn vị bán | Giá bán (đồng) | Nơi làm | Thời gian chuẩn *(đề xuất)* |
| --- | --- | --- | --- | ---: | --- | ---: |
| M012 | Nem chua rán | Mồi nhậu | Đĩa | 65.000 | Bếp | 10 phút |
| M015 | Ngô chiên bơ | Mồi nhậu | Đĩa | 50.000 | Bếp | 8 phút |
| M021 | Gà rang muối (nửa con) | Mồi nhậu | Đĩa | 180.000 | Bếp | 20 phút |
| M034 | Mực nướng sa tế | Đồ nướng | Đĩa | 150.000 | Bếp nướng | 15 phút |
| M041 | Lẩu thái hải sản | Lẩu | Nồi | 280.000 | Bếp | 12 phút |
| D001 | Bia Hà Nội chai 450 ml | Bia chai | Chai | 18.000 | Bar | 3 phút |
| D010 | Bia hơi | Bia hơi | Cốc 0,5 l | 15.000 | Bar | 3 phút |
| D020 | Coca-Cola lon | Nước ngọt | Lon | 20.000 | Bar | 3 phút |
| D030 | Đá viên | Khác | Xô | 10.000 | Bar | 3 phút |
| D031 | Khăn lạnh | Khác | Cái | 3.000 | Bar | 3 phút |

Thời gian chuẩn do bếp trưởng đề xuất, chủ quán duyệt, dùng để tính hạn ra món trên màn hình bếp (QT-BG-09).

### 3.2. Nhập kho

| Bước | Ai, ở đâu và khi nào | Công việc và cách thực hiện | Kết quả |
| --- | --- | --- | --- |
| 1. Đặt hàng | Thủ kho, tối hôm trước hoặc sáng sớm | Xem tồn cuối ngày trên Excel và đề nghị của bếp, gọi điện hoặc nhắn Zalo cho nhà cung cấp. | Đơn đặt hàng miệng. |
| 2. Nhận hàng | Thủ kho tại cửa kho, 07:00–09:30 | Cân hoặc đếm, kiểm tra chất lượng. Hàng tươi không đạt thì trả lại ngay. | Hàng đã nhận, phiếu giao của nhà cung cấp. |
| 3. Ghi sổ | Thủ kho, sau khi nhận hàng | Nhập số lượng, đơn giá, nhà cung cấp vào Excel kho. Lưu phiếu giao vào bìa hồ sơ. | Tồn kho cập nhật. |
| 4. Thanh toán NCC | Chủ quán, theo kỳ hẹn với nhà cung cấp | Đối chiếu phiếu giao, trả tiền mặt hoặc chuyển khoản. | Ngoài phạm vi hệ thống. |

### 3.3. Xuất kho

| Loại xuất | Cách làm hiện tại |
| --- | --- |
| Xuất cho bếp | Bếp trưởng ghi phiếu lĩnh đầu ngày, thủ kho xuất và ghi Excel. Nguyên liệu thừa cuối ngày để lại bếp, không nhập lại. |
| Xuất cho bar | Pha chế lấy bia, nước ngọt từ kho vào tủ mát quầy theo két, thủ kho ghi số két. |
| Xuất hủy | Hàng hỏng, vỡ chai: thủ kho ghi chú vào Excel, thường không có xác nhận. |
| Trả nhà cung cấp | Hàng lỗi phát hiện sau khi nhập: gọi nhà cung cấp đổi, ghi chú tay. |

### 3.4. Kiểm kê

| Bước | Ai, ở đâu và khi nào | Công việc và cách thực hiện | Kết quả |
| --- | --- | --- | --- |
| 1. Đếm | Pha chế cuối ca B đếm bia, nước ngọt ở quầy; thủ kho sáng hôm sau đếm kho | Đếm số chai, két; cân hải sản, thịt còn lại. Kiểm kê toàn bộ vào chủ nhật hằng tuần. | Số thực tế. |
| 2. Đối chiếu | Thủ kho | So với Excel, ghi số lệch. Không truy được lệch phát sinh ở khâu nào. | Bảng chênh lệch. |
| 3. Xử lý | Chủ quán khi được báo | Hỏi pha chế và phục vụ, thường chỉ nhắc nhở. Thủ kho sửa Excel theo số thực tế. | Tồn được sửa, không còn dấu vết số cũ. |

```mermaid
flowchart LR
    NCC["Nhà cung cấp"] -->|giao hàng| N["Thủ kho nhập kho"]
    N --> K[("Kho")]
    K -->|phiếu lĩnh| B["Bếp / bar"]
    B -->|chế biến, bán| KH["Khách"]
    K -->|hỏng, vỡ| H["Xuất hủy"]
    K --> KK["Kiểm kê cuối ngày / tuần"]
    KK -->|lệch| CQ["Chủ quán xem xét"]
```

**Câu hỏi xác minh khi phỏng vấn chủ quán, bếp trưởng, thủ kho**

- Giá bán có thay đổi theo khung giờ hay ngày lễ không? Có món theo thời giá (hải sản tính theo cân) không?
- Món nào có định mức rõ ràng, món nào không định lượng được (rau ăn kèm, gia vị)?
- Quán tính giá vốn theo giá nhập lần gần nhất hay bình quân?
- Nguyên liệu nào cần kiểm kê hằng ngày? Mức chênh lệch nào thì chủ quán cần biết?
- Bia hơi nhập theo bom bao nhiêu lít, có tính hao hụt do bọt không?

## 4. Dữ liệu đầu vào

| Nhóm dữ liệu | Trường cần khảo sát | Nguồn |
| --- | --- | --- |
| Nhóm món, món | Mã, tên, nhóm, đơn vị bán, nơi chế biến, thời gian chế biến chuẩn, hình ảnh, trạng thái | Chủ quán, bếp trưởng |
| Giá bán | Món, giá, ngày hiệu lực | Chủ quán |
| Nguyên liệu | Mã, tên, đơn vị tính kho (kg, chai, lít, két), quy đổi (1 két = 24 chai), mức tồn tối thiểu, có kiểm kê hằng ngày không | Thủ kho |
| Định mức | Món, nguyên liệu, lượng dùng cho một đơn vị món | Bếp trưởng đề xuất, chủ quán duyệt |
| Nhà cung cấp | Tên, số điện thoại, mặt hàng cung cấp | Thủ kho |
| Phiếu nhập | Ngày, nhà cung cấp, dòng nguyên liệu, số lượng, đơn giá, số phiếu giao | Thủ kho |
| Món đã bán, món hủy sau chế biến | Từ hóa đơn đã thanh toán (NV03) và nhật ký hủy (NV01) | Hệ thống |
| Số đếm kiểm kê | Nguyên liệu, số thực tế, người đếm, thời điểm | Thủ kho, pha chế |

## 5. Dữ liệu đầu ra

| Đầu ra | Nội dung chính | Nơi sử dụng |
| --- | --- | --- |
| Thực đơn đang bán | Món, giá hiện hành, thời gian chuẩn, trạng thái, số phần còn có thể bán | App gọi món (NV01), màn hình bếp, thu ngân (NV03), in thực đơn |
| Tồn khả dụng | Theo nguyên liệu: tồn sổ sách, lượng đang giữ cho order chưa thanh toán, tồn khả dụng | Kiểm tra khi gọi món (NV01), thủ kho |
| Thẻ kho | Theo nguyên liệu: tồn đầu, nhập, xuất bán, xuất hủy, tồn cuối, giá vốn | Thủ kho, chủ quán |
| Cảnh báo tồn thấp | Nguyên liệu dưới mức tối thiểu | Thủ kho đặt hàng |
| Biên bản kiểm kê | Số sổ sách, số thực tế, chênh lệch, lý do, người duyệt | Chủ quán, báo cáo tồn kho (NV04) |
| Giá vốn món | Tổng chi phí nguyên liệu theo định mức | Chủ quán định giá, báo cáo lợi nhuận gộp |

## 6. Biểu mẫu và hồ sơ sử dụng

Phụ lục mô phỏng: [Mẫu 02 · Phiếu nhập kho và biên bản kiểm kê](forms/mau-02-nhap-kho-kiem-ke.md).

| Mã tham chiếu | Biểu mẫu hoặc hồ sơ | Nội dung cần đối chiếu |
| --- | --- | --- |
| TD-01 | Thực đơn in | Nhóm món, tên, giá. |
| TD-02 | Bảng định lượng của bếp (nếu có) | Nguyên liệu, lượng dùng cho mỗi món. |
| KH-01 | Phiếu giao hàng của nhà cung cấp | Mặt hàng, số lượng, đơn giá. |
| KH-02 | Excel kho | Cột nhập, xuất, tồn. |
| KH-03 | Phiếu lĩnh nguyên liệu của bếp | Ngày, nguyên liệu, số lượng. |
| KH-04 | Bảng đếm kiểm kê | Số đếm, người đếm, chênh lệch. |

## 7. Quy tắc nghiệp vụ

| Mã | Loại | Quy tắc | Trường hợp cần thử |
| --- | --- | --- | --- |
| QT-TD-01 | Hiện trạng có bổ sung | Giá bán có ngày hiệu lực. Đổi giá là ban hành giá mới, không sửa giá cũ. Dòng order lưu giá tại thời điểm gọi; hóa đơn dùng giá đó. | Tăng giá gà rang muối từ 180.000 lên 190.000 lúc 17:00 khi bàn B05 đã gọi lúc 16:50. |
| QT-TD-02 | Đề xuất | Mỗi món có định mức. Đồ uống đóng chai, lon định mức 1:1. Món chế biến có định mức các nguyên liệu chính; rau ăn kèm và gia vị không định mức, theo dõi bằng kiểm kê. | Mực nướng sa tế: 300 g mực, 20 g sa tế. |
| QT-TD-03 | Hiện trạng có bổ sung | Món `Tạm ngưng` không gọi được (QT-BG-03). Món tự tạm ngưng khi số phần còn có thể bán tính từ tồn khả dụng về 0, và tự mở bán lại khi có phiếu nhập hoặc khi tồn giữ được trả lại. Món ngừng kinh doanh không xóa, chỉ ẩn khỏi thực đơn. | Tồn bia Hà Nội về 0 giữa ca. |
| QT-KH-01 | Hiện trạng có bổ sung | Mỗi lần nhập có một phiếu nhập, ghi nhà cung cấp và đơn giá. Giá vốn tính theo bình quân gia quyền sau mỗi lần nhập. Phiếu đã ghi không xóa, sai thì lập phiếu điều chỉnh. | Nhập 5 két bia giá 300.000/két khi tồn 10 két giá 290.000/két. |
| QT-KH-02 | Hiện trạng | Hàng tươi không đạt chất lượng được trả ngay khi nhận và không nhập kho. Hàng lỗi phát hiện sau khi nhập phải lập phiếu trả nhà cung cấp. | Nhận 5 kg mực, 0,5 kg ươn. |
| QT-KH-03 | Đề xuất | Khi hóa đơn thanh toán (NV03), hệ thống tự xuất bán theo định mức của các món. Món hủy sau chế biến xuất theo định mức với lý do hao hụt. Đồ uống trả lại chưa mở không xuất. Tồn sổ sách của đồ đóng chai không được âm. | Bàn B05 thanh toán 21 chai bia, 1 ngô chiên bơ hủy sau chế biến. |
| QT-KH-04 | Hiện trạng có bổ sung | Kiểm kê hằng ngày với đồ uống và nguyên liệu giá trị cao (hải sản, thịt bò), toàn bộ vào chủ nhật. Chênh lệch được ghi thành phiếu điều chỉnh tồn có lý do, không sửa đè số cũ. Chênh lệch trong ngưỡng do quản lý ca duyệt. Chênh lệch vượt 2% tồn sổ sách hoặc trên 200.000 đồng giá vốn của một nguyên liệu cần chủ quán duyệt; khi chưa duyệt, tồn sổ sách giữ nguyên. | Bia Hà Nội sổ sách 174 chai, thực tế 172 chai. |
| QT-KH-05 | Hiện trạng | Nguyên liệu dưới mức tối thiểu được báo để thủ kho đặt hàng. | Mực khả dụng về 0 kg lúc 20:31. |
| QT-KH-06 | Đề xuất | Tồn khả dụng = tồn sổ sách − lượng đang giữ. Khi phục vụ gửi món (NV01), hệ thống giữ số lượng × định mức của từng nguyên liệu. Lượng giữ được trả lại khi hủy món chưa chế biến hoặc trả lại đồ uống chưa mở; chuyển thành xuất bán khi hóa đơn thanh toán (QT-KH-03); chuyển thành xuất hao hụt khi hủy sau chế biến. Số phần còn có thể bán của một món = giá trị nhỏ nhất của (tồn khả dụng ÷ định mức) trên các nguyên liệu có định mức, làm tròn xuống. | Mực sổ sách 2,1 kg, đang giữ 1,8 kg cho 6 đĩa chưa thanh toán: còn bán được 1 đĩa. |

## 8. Hạn chế của quy trình hiện tại

- Thực đơn giấy, giá trên máy tính tiền và lời phục vụ có thể không khớp nhau sau khi đổi giá.
- Excel kho cập nhật cuối ngày nên không biết tồn thực trong ca, bếp chỉ biết hết hàng khi đã nhận món.
- Xuất cho bếp theo phiếu lĩnh, không theo món bán, nên không phân biệt được dùng thật, hao hụt hay thất thoát.
- Chênh lệch kiểm kê được sửa đè trên Excel, mất dấu vết.

## 9. Yêu cầu đối với hệ thống mới

| Mã | Yêu cầu đề xuất |
| --- | --- |
| YC-TD-01 | Quản lý nhóm món, món, giá bán theo hiệu lực, định mức nguyên liệu. Thay đổi thực đơn hiện ngay trên màn hình gọi món. |
| YC-TD-02 | Tạm ngưng và mở bán món một chạm từ màn hình bếp hoặc bar, tự tạm ngưng món khi hết tồn khả dụng. |
| YC-KH-06 | Tính tồn khả dụng và số phần còn có thể bán theo QT-KH-06, cung cấp cho app gọi món kiểm tra trước khi nhận món. |
| YC-KH-01 | Quản lý nguyên liệu, đơn vị quy đổi, nhà cung cấp, mức tồn tối thiểu. |
| YC-KH-02 | Lập phiếu nhập nhiều dòng, tính giá vốn bình quân. Lập phiếu xuất hủy, trả nhà cung cấp, điều chỉnh. |
| YC-KH-03 | Tự xuất bán theo định mức khi hóa đơn thanh toán và xuất hao hụt khi hủy món sau chế biến (QT-KH-03). |
| YC-KH-04 | Kiểm kê theo danh sách, hiện số sổ sách khi đã nhập số thực tế, tính chênh lệch, trình duyệt theo ngưỡng (QT-KH-04). |
| YC-KH-05 | Thẻ kho theo nguyên liệu và khoảng thời gian, xuất Excel. |
