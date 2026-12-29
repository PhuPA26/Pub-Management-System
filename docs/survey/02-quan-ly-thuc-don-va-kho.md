# 02. Quản lý thực đơn và kho

> Hiện trạng mô phỏng tại Quán nhậu Sông Quê (tên giả định) theo kịch bản ở [README §1](README.md#1-thông-tin-khảo-sát). Mục 1–8 mô tả cách quán đang làm trong kịch bản, trừ nội dung có nhãn *(đề xuất)*. Cột **Loại** ở mục 7 theo quy ước ở [NV01](01-quan-ly-ban-va-goi-mon.md). Mục 9 là yêu cầu cho hệ thống mới. Phụ trách: TV1.

## 1. Mục đích nghiệp vụ

Quản lý danh mục món ăn, đồ uống và giá bán để phục vụ gọi món và tính tiền. Quản lý nguyên liệu, nhập kho, xuất kho và kiểm kê để chủ quán biết lượng hàng tồn, giá vốn và phát hiện thất thoát. Thực đơn nối với kho qua **định mức**: mỗi món bán ra làm giảm tồn của các nguyên liệu tương ứng.

Hệ thống mới chia hàng thành hai loại nguyên liệu để quản lý khác nhau, cùng một loại vật tư không bán *(đề xuất)*. Hiện trạng quán chưa ghi hạn sử dụng và chưa theo dõi lô (mục 3.5):

| Loại hàng | Ví dụ | Cách quản lý |
| --- | --- | --- |
| **Hàng tươi trong ngày** | Thịt, hải sản tươi, rau, đậu phụ, bún | Nhập buổi sáng và dùng hết trong ngày. Phần còn lại cuối ngày phải bỏ đi, nên **không cần theo dõi hạn sử dụng**. Chỉ ghi lại lượng hủy cuối ngày để điều chỉnh lượng nhập. |
| **Hàng có hạn sử dụng** | Bia, nước ngọt, rượu, đồ đông lạnh, đồ khô, gia vị và đồ ăn vặt đóng gói | Để qua nhiều ngày nên **quản lý hạn sử dụng theo lô** *(đề xuất)*: biết lô nào sắp hết hạn để bán trước, lô nào đã hết hạn để khóa và hủy. |
| **Vật tư** *(đề xuất)* | Bóng bay, nến bàn, băng dính dùng cho decor phòng VIP | Không bán và không có định mức món, nhập và xuất theo số lượng, không theo dõi hạn sử dụng. Xuất theo danh mục vật tư của gói decor khi việc decor bắt đầu (NV01, QT-KH-12). |

## 2. Đối tượng tham gia

| Đối tượng | Công việc |
| --- | --- |
| Chủ quán | Quyết định món mới, giá bán, ngừng kinh doanh món. Duyệt định mức và chênh lệch kiểm kê vượt ngưỡng. |
| Quản lý ca | Cập nhật thực đơn theo quyết định của chủ quán, tạm ngưng món trong ca. |
| Bếp trưởng | Đề xuất món mới, lập định mức nguyên liệu cho món để chủ quán duyệt, báo hết món, đề nghị nhập hàng. |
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
| M036 | Ba chỉ nướng | Đồ nướng | Đĩa | 120.000 | Bếp nướng | 15 phút |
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
| 2. Nhận hàng | Thủ kho tại cửa kho, 07:00–09:30 | Đối chiếu danh sách bếp trưởng dặn từ tối trước, cân hoặc đếm, kiểm tra chất lượng. Hàng tươi không đạt thì trả lại ngay. | Hàng đã nhận, phiếu giao của nhà cung cấp. |
| 3. Ghi sổ | Thủ kho, sau khi nhận hàng | Nhập số lượng, đơn giá, nhà cung cấp vào Excel kho. Lưu phiếu giao vào bìa hồ sơ. | Tồn kho cập nhật. |
| 4. Thanh toán NCC | Chủ quán, theo kỳ hẹn với nhà cung cấp | Đối chiếu phiếu giao, trả tiền mặt hoặc chuyển khoản. | Ngoài phạm vi hệ thống. |

### 3.3. Xuất kho

| Loại xuất | Cách làm hiện tại |
| --- | --- |
| Xuất cho bếp | Bếp trưởng ghi phiếu lĩnh đầu ngày, thủ kho xuất và ghi Excel. Nguyên liệu thừa cuối ngày để lại bếp, không nhập lại. |
| Xuất cho bar | Pha chế lấy bia, nước ngọt từ kho vào tủ mát quầy theo két, thủ kho ghi số két. |
| Xuất hủy | Hàng hỏng, vỡ chai: thủ kho ghi chú vào Excel, thường không có xác nhận. |
| Trả nhà cung cấp | Hàng lỗi phát hiện sau khi nhập: gọi nhà cung cấp đổi, ghi chú tay. |
| Vật tư decor | Không qua kho: quản lý ca nhờ phục vụ mua thêm bóng bay, nến khi thiếu vào chiều ngày tiệc (NV01 §3.3), không ghi lại. |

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

### 3.5. Hạn sử dụng

| Loại hàng | Cách làm hiện tại | Vấn đề |
| --- | --- | --- |
| Hàng tươi trong ngày | Thủ kho nhập theo ước lượng. Cuối ngày bếp trưởng bỏ phần còn thừa, không ghi lại. | Không biết mỗi ngày bỏ đi bao nhiêu nên khó giảm lượng nhập. |
| Bia, nước ngọt, rượu | Pha chế xếp két mới vào trong, két cũ ra ngoài theo thói quen. Không ghi hạn sử dụng. | Có lúc két cũ bị dồn xuống dưới, phát hiện bia hết hạn khi khách phàn nàn. |
| Đồ đông lạnh, đồ khô, đồ đóng gói | Để trong tủ đông, kệ kho, thỉnh thoảng thủ kho xem nhãn. | Hàng hết hạn chỉ được phát hiện khi kiểm kê toàn bộ cuối tuần, có khi đã dùng cho món. |

**Câu hỏi xác minh khi phỏng vấn chủ quán, bếp trưởng, thủ kho**

- Giá bán có thay đổi theo khung giờ hay ngày lễ không? Có món theo thời giá (hải sản tính theo cân) không?
- Món nào có định mức rõ ràng, món nào không định lượng được (rau ăn kèm, gia vị)?
- Quán tính giá vốn theo giá nhập lần gần nhất hay bình quân?
- Nguyên liệu nào cần kiểm kê hằng ngày? Mức chênh lệch nào thì chủ quán cần biết?
- Bia hơi nhập theo bom bao nhiêu lít, có tính hao hụt do bọt không?
- Những nguyên liệu nào chắc chắn dùng hết trong ngày, những nguyên liệu nào để qua ngày? Đồ đông lạnh để được bao lâu?
- Trước hạn bao nhiêu ngày thì quán muốn được nhắc? Hàng cận hạn có được giảm giá để bán nhanh không? Nhà cung cấp có nhận đổi hàng cận hạn không?
- Quán có tặng món hoặc đồ uống không (tặng khách quen, tặng kèm theo chương trình, đẩy hàng cận hạn)? Ai được quyết định tặng? Món tặng có ghi lên hóa đơn với giá 0 đồng và trừ kho như xuất bán, hay ghi thành xuất hủy? Khi chưa có câu trả lời, nhóm không đặt quy tắc cho món tặng.

## 4. Dữ liệu đầu vào

| Nhóm dữ liệu | Trường cần khảo sát | Nguồn |
| --- | --- | --- |
| Nhóm món, món | Mã, tên, nhóm, đơn vị bán, nơi chế biến, thời gian chế biến chuẩn, hình ảnh, trạng thái | Chủ quán, bếp trưởng |
| Giá bán | Món, giá, ngày hiệu lực | Chủ quán |
| Nguyên liệu | Mã, tên, đơn vị tính kho (kg, chai, lít, két), quy đổi (1 két = 24 chai), mức tồn tối thiểu, có kiểm kê hằng ngày không, **loại hàng** (tươi trong ngày, có hạn sử dụng hoặc vật tư) và số ngày cảnh báo cận hạn *(đề xuất)* | Thủ kho |
| Danh mục vật tư của gói decor *(đề xuất)* | Gói hoặc phụ kiện, vật tư, số lượng mỗi lần dùng | Chủ quán ban hành cùng gói decor (NV01) |
| Lô hàng *(đề xuất)* | Nguyên liệu, phiếu nhập, số lượng, hạn sử dụng (bắt buộc với hàng có hạn sử dụng), ngày sản xuất nếu có | Thủ kho, theo nhãn hàng khi nhận |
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
| Danh sách hàng cận hạn và hết hạn | Theo lô: nguyên liệu, số lượng, hạn sử dụng, số ngày còn lại | Thủ kho, quản lý ca, pha chế ưu tiên bán trước |
| Phiếu hủy | Hủy hàng tươi cuối ngày, hủy hàng hết hạn: nguyên liệu, lô, số lượng, giá trị, người xác nhận | Báo cáo thất thoát (NV04) |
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
| KH-05 | Nhãn hàng, hóa đơn nhà cung cấp có ghi hạn sử dụng | Cách ghi hạn sử dụng, cách đọc ngày trên vỏ chai và thùng. |

## 7. Quy tắc nghiệp vụ

| Mã | Loại | Quy tắc | Trường hợp cần thử |
| --- | --- | --- | --- |
| QT-TD-01 | Hiện trạng có bổ sung | Giá bán có ngày hiệu lực. Đổi giá là ban hành giá mới, không sửa giá cũ. Dòng order lưu giá tại thời điểm gọi; hóa đơn dùng giá đó. | Tăng giá gà rang muối từ 180.000 lên 190.000 lúc 17:00 khi bàn B03 đã gọi lúc 16:50. |
| QT-TD-02 | Đề xuất | Mỗi món có định mức. Đồ uống đóng chai, lon định mức 1:1. Món chế biến có định mức các nguyên liệu chính; rau ăn kèm và gia vị không định mức, theo dõi bằng kiểm kê. | Mực nướng sa tế: 300 g mực, 20 g sa tế. |
| QT-TD-03 | Hiện trạng có bổ sung | Món `Tạm ngưng` không gọi được (QT-BG-03). Món tự tạm ngưng khi số phần còn có thể bán tính từ tồn khả dụng về 0, và tự mở bán lại khi có phiếu nhập hoặc khi tồn giữ được trả lại. Ngoại lệ: món do bếp báo hết hoặc do quản lý ca tạm ngưng thì không tự mở, bếp hoặc quản lý ca phải mở bán lại bằng tay, vì tồn trên hệ thống lúc đó không đúng với thực tế ở bếp. Món ngừng kinh doanh không xóa, chỉ ẩn khỏi thực đơn. | Tồn bia Hà Nội về 0 giữa ca. |
| QT-KH-01 | Hiện trạng có bổ sung | Mỗi lần nhập có một phiếu nhập, ghi nhà cung cấp và đơn giá. Giá vốn tính theo bình quân gia quyền sau mỗi lần nhập *(giả định)*. Phiếu đã ghi không xóa, sai thì lập phiếu điều chỉnh. | Nhập 5 két bia giá 300.000/két khi tồn 10 két giá 290.000/két. |
| QT-KH-02 | Hiện trạng có bổ sung | Hiện trạng: hàng tươi không đạt chất lượng được trả ngay khi nhận và không nhập kho; hàng lỗi phát hiện sau khi nhập phải lập phiếu trả nhà cung cấp. *(Đề xuất)* Phiếu nhập ghi lượng giao, lượng trả và lý do theo từng dòng; lượng trả không lớn hơn lượng giao. Dòng trả hết được lưu làm chứng từ nhưng không tạo lô, giao dịch kho hoặc yêu cầu bếp/bar xác nhận nhận hàng. | Hiện trạng: nhận 5 kg mực, 0,5 kg ươn thì trả ngay. *(Đề xuất)* Giao 2 két bia, trả cả 2 két vì bị nóng: ghi lượng và lý do, không tăng tồn. |
| QT-KH-03 | Đề xuất | Khi hóa đơn thanh toán (NV03), hệ thống tự xuất bán theo định mức của các món. Món hủy sau chế biến xuất theo định mức với lý do hao hụt. Đồ uống trả lại chưa mở không xuất. Lượng xuất bán đã được giữ từ lúc gửi món (QT-KH-06) nên thanh toán không bị chặn vì thiếu tồn. Phiếu xuất hủy và điều chỉnh kiểm kê không được làm tồn sổ sách nhỏ hơn lượng đang giữ (QT-KH-04), nhờ đó tồn sổ sách không âm. | Bàn B05 thanh toán 21 chai bia, 1 ngô chiên bơ hủy sau chế biến. |
| QT-KH-04 | Hiện trạng có bổ sung | Kiểm kê hằng ngày với đồ uống và nguyên liệu giá trị cao (hải sản, thịt bò), toàn bộ vào chủ nhật. Chênh lệch được ghi thành phiếu điều chỉnh tồn có lý do, không sửa đè số cũ. Chênh lệch trong ngưỡng do quản lý ca duyệt. Chênh lệch vượt 2% tồn sổ sách hoặc trên 200.000 đồng giá vốn *(giả định)* của một nguyên liệu cần chủ quán duyệt; khi chưa duyệt, tồn sổ sách giữ nguyên. Hàng đã ra món mà bàn chưa thanh toán đã rời kho nhưng vẫn nằm trong tồn sổ sách, nên số thực tế được so với tồn sổ sách trừ lượng đang giữ của các dòng đã ra món. Kiểm kê cuối ngày làm sau khi bàn cuối cùng thanh toán, khi thủ kho đã hết ca: pha chế đếm và nhập số đồ uống, quản lý ca B đếm và nhập hàng giá trị cao, cả hai theo danh sách đóng quán (QT-NV-04); thủ kho rà biên bản vào sáng hôm sau. Người duyệt chênh lệch không được là người nhập số đếm của dòng đó; quản lý ca B tự đếm dòng nào thì dòng đó lệch phải do chủ quán duyệt. Nếu điều chỉnh giảm làm tồn sổ sách nhỏ hơn lượng đang giữ, quản lý ca xử lý phần thiếu trên các dòng order đang giữ (khách đổi món hoặc hủy dòng chưa chế biến) trước khi duyệt. | Bia Hà Nội sổ sách 174 chai, thực tế 172 chai. Kiểm kê giữa ca lúc 20:00: bia sổ sách 200 chai, 30 chai đã mang ra bàn chưa thanh toán, đếm trong kho và tủ mát được 170 chai: không lệch. |
| QT-KH-05 | Hiện trạng có bổ sung | Hàng có hạn sử dụng và vật tư có tồn sổ sách dưới mức tối thiểu thì được báo để thủ kho đặt hàng. Hàng tươi trong ngày luôn về 0 cuối ngày (QT-KH-11) nên không xét mức tối thiểu cuối ngày; thay vào đó hệ thống ghi giờ hết tồn khả dụng trong ngày và lượng hủy cuối ngày để thủ kho chỉnh lượng nhập. | Bia Hà Nội còn 172 chai, trên mức tối thiểu: không báo. Mực hết tồn khả dụng lúc 20:31: ghi giờ hết, không báo dưới mức tối thiểu. |
| QT-KH-06 | Đề xuất | Tồn khả dụng = tồn sổ sách − lượng đang giữ. Khi phục vụ gửi món (NV01), hệ thống giữ số lượng × định mức của từng nguyên liệu. Lượng giữ được trả lại khi hủy món chưa chế biến hoặc trả lại đồ uống chưa mở; chuyển thành xuất bán khi hóa đơn thanh toán (QT-KH-03); chuyển thành xuất hao hụt khi hủy sau chế biến. Số phần còn có thể bán của một món = giá trị nhỏ nhất của (tồn khả dụng ÷ định mức) trên các nguyên liệu có định mức, làm tròn xuống. Lô đã hết hạn không tính vào tồn khả dụng (QT-KH-10). | Mực sổ sách 2,1 kg, đang giữ 1,8 kg cho 6 đĩa chưa thanh toán: còn bán được 1 đĩa. |
| QT-KH-07 | Đề xuất | Mỗi mặt hàng kho thuộc một trong ba loại: `Tươi trong ngày`, `Có hạn sử dụng` hoặc `Vật tư`. Vật tư không theo lô, không có hạn sử dụng, không có định mức món và không tính vào số phần còn bán được (QT-KH-12). Hàng tươi không quản lý theo lô và hạn sử dụng. Hàng có hạn sử dụng bắt buộc nhập theo lô kèm hạn sử dụng; phiếu nhập thiếu hạn sử dụng không lưu được. Mã lô không trùng trong cùng mặt hàng: lần nhập thứ hai trong ngày thêm số thứ tự, ví dụ BHN-261114-2 *(đề xuất)*. Hạn sử dụng và ngày nhập lấy từ dữ liệu của lô, không suy từ mã. | Nhập 5 két bia không ghi hạn sử dụng: bị chặn. |
| QT-KH-08 | Đề xuất | Hàng có hạn sử dụng xuất theo nguyên tắc **hết hạn trước, xuất trước**: khi xuất bán, xuất hủy hay trả nhà cung cấp, hệ thống trừ lô có hạn sử dụng gần nhất trước. Kiểm kê đếm theo lô. | Bia có lô hạn 20/03/2027 và lô hạn 05/10/2027, bán 186 chai. |
| QT-KH-09 | Đề xuất | Lô được đánh dấu `Cận hạn` khi số ngày còn lại ≤ ngưỡng cảnh báo của nguyên liệu (mặc định *(giả định)*: bia, nước ngọt, rượu 30 ngày; đồ khô và đóng gói 15 ngày; đồ đông lạnh 7 ngày). Danh sách cận hạn hiện cho thủ kho, quản lý ca và pha chế hằng ngày để ưu tiên dùng trước hoặc đề xuất chủ quán giảm giá. | Coca-Cola lô hạn 05/12/2026, ngày 14/11/2026 còn 21 ngày. |
| QT-KH-10 | Đề xuất | Hạn sử dụng là ngày cuối còn dùng được: lô bán bình thường đến hết ngày kinh doanh đó. Từ ngày kinh doanh hôm sau, lô tự chuyển `Hết hạn`: không được xuất bán, không tính vào tồn khả dụng, món dùng nguyên liệu đó có thể tự `Tạm ngưng` (QT-TD-03). Thủ kho lập phiếu hủy hết hạn, quản lý ca xác nhận, giá trị hủy vào báo cáo thất thoát. Riêng món đã gửi trước khi lô hết hạn thì tồn đã giữ cho khách: khi thanh toán vẫn xuất bán được, lấy lô còn hạn trước, thiếu mới lấy lô vừa hết hạn. Lô đã hết hạn từ trước lúc gọi món thì không xuất *(đề xuất)*. | Đậu phộng rang 2 túi hạn 13/11/2026: bán được hết ngày 13/11, sáng 14/11 bị khóa. |
| QT-KH-11 | Đề xuất | Hàng tươi trong ngày còn lại sau khi đóng bếp được cân và lập **phiếu hủy cuối ngày**. Lượng hủy theo sổ sách = tồn sổ sách − lượng đang giữ cho các dòng order chưa thanh toán; phần đang giữ không bị hủy mà chờ xuất bán khi các bàn thanh toán (QT-KH-03). Số cân thực tế khác lượng hủy theo sổ sách thì phần lệch ghi thành chênh lệch kiểm kê (QT-KH-04). Như vậy tồn hàng tươi về 0 khi bàn cuối cùng thanh toán, và tồn đầu ngày của hàng tươi luôn bằng 0. Bếp trưởng cân và lập phiếu hủy theo danh sách đóng quán (QT-NV-04), quản lý ca B xác nhận. Lượng hủy cuối ngày được thống kê để thủ kho điều chỉnh lượng nhập. Phần lệch khi cân không phải duyệt riêng: quản lý ca đã thấy số cân lúc xác nhận phiếu hủy, hệ thống ghi luôn vào biên bản kiểm kê để báo cáo thất thoát thấy; người cân là quản lý ca thì chờ chủ quán duyệt như QT-KH-04 *(đề xuất)*. | Thịt ba chỉ còn 0,4 kg lúc 23:45. Nếu lúc đó sổ sách 0,6 kg, đang giữ 0,2 kg cho 1 đĩa ba chỉ nướng của bàn chưa thanh toán, cân được 0,4 kg: hủy 0,4 kg; bàn thanh toán lúc 00:10 thì xuất bán 0,2 kg, tồn về 0. |
| QT-KH-12 | Đề xuất | Khi việc decor chuyển `Đang làm` (QT-BG-12), hệ thống lập **phiếu xuất vật tư decor** theo danh mục vật tư của gói và phụ kiện đã chọn; quản lý ca xác nhận số thực xuất, xuất thêm ngoài danh mục phải ghi lý do. Khi yêu cầu decor chuyển `Đã xác nhận`, hệ thống kiểm tra tồn vật tư cho ngày tiệc và cảnh báo thủ kho nếu thiếu để mua bổ sung. Đồ dùng lại (khung cổng bóng, bộ chữ, khăn trải bàn) không xuất kho. Giá trị vật tư xuất tính vào chi phí decor, không vào báo cáo thất thoát. Vật tư trong danh mục mà không dùng tới thì ghi số thực xuất 0, dòng vẫn nằm trên phiếu và không trừ kho. | Việc decor của yêu cầu YCD-20261110-07 bắt đầu 17:30 ngày 15/11: phiếu XD-20261115-01 xuất 30 bóng xanh dương, 20 bóng trắng, 1 bóng số "30", 6 nến bàn, 1 cuộn băng dính. |

## 8. Hạn chế của quy trình hiện tại

- Thực đơn giấy, giá trên máy tính tiền và lời phục vụ có thể không khớp nhau sau khi đổi giá.
- Excel kho cập nhật cuối ngày nên không biết tồn thực trong ca, bếp chỉ biết hết hàng khi đã nhận món.
- Xuất cho bếp theo phiếu lĩnh, không theo món bán, nên không phân biệt được dùng thật, hao hụt hay thất thoát.
- Chênh lệch kiểm kê được sửa đè trên Excel, mất dấu vết.
- Không theo dõi hạn sử dụng của bia, nước ngọt, đồ đông lạnh và đồ khô; hàng hết hạn chỉ phát hiện khi kiểm kê cuối tuần hoặc khi khách phàn nàn.
- Hàng tươi bỏ đi cuối ngày không được ghi lại nên không biết nhập thừa bao nhiêu.

## 9. Yêu cầu đối với hệ thống mới

| Mã | Yêu cầu đề xuất |
| --- | --- |
| YC-TD-01 | Quản lý nhóm món, món, giá bán theo hiệu lực, định mức nguyên liệu. Thay đổi thực đơn hiện ngay trên màn hình gọi món. |
| YC-TD-02 | Tạm ngưng và mở bán món một chạm từ màn hình bếp hoặc bar, tự tạm ngưng món khi hết tồn khả dụng. |
| YC-KH-01 | Quản lý nguyên liệu, đơn vị quy đổi, nhà cung cấp, mức tồn tối thiểu. |
| YC-KH-02 | Lập phiếu nhập nhiều dòng, tính giá vốn bình quân. Lập phiếu xuất hủy, trả nhà cung cấp, điều chỉnh. |
| YC-KH-03 | Tự xuất bán theo định mức khi hóa đơn thanh toán và xuất hao hụt khi hủy món sau chế biến (QT-KH-03). |
| YC-KH-04 | Kiểm kê theo danh sách, hiện số sổ sách khi đã nhập số thực tế, tính chênh lệch, trình duyệt theo ngưỡng (QT-KH-04). |
| YC-KH-05 | Thẻ kho theo nguyên liệu và khoảng thời gian, xuất Excel. |
| YC-KH-06 | Tính tồn khả dụng và số phần còn có thể bán theo QT-KH-06, cung cấp cho app gọi món kiểm tra trước khi nhận món. |
| YC-KH-07 | Phân loại nguyên liệu tươi trong ngày và có hạn sử dụng. Nhập hàng có hạn sử dụng theo lô, xuất theo lô hết hạn trước (QT-KH-07, QT-KH-08). |
| YC-KH-08 | Danh sách cận hạn và hết hạn cập nhật hằng ngày, tự khóa lô hết hạn, lập phiếu hủy hết hạn có xác nhận (QT-KH-09, QT-KH-10). |
| YC-KH-09 | Phiếu hủy hàng tươi cuối ngày, thống kê lượng hủy theo nguyên liệu và theo ngày (QT-KH-11). |
| YC-KH-10 | Quản lý vật tư decor và danh mục vật tư của gói, cảnh báo thiếu vật tư cho tiệc đã xác nhận, tự lập phiếu xuất vật tư khi việc decor bắt đầu (QT-KH-12). |
