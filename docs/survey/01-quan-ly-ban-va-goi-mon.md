# 01. Quản lý bàn và gọi món

> Hiện trạng mô phỏng tại Quán nhậu Sông Quê (tên giả định) theo kịch bản ở [README §1](README.md#1-thông-tin-khảo-sát). Mục 1–8 mô tả cách quán đang làm trong kịch bản, trừ nội dung có nhãn *(đề xuất)*. Cột **Loại** ở mục 7 ghi `Hiện trạng` khi quán đang làm như vậy, `Hiện trạng có bổ sung` khi quán đang làm và hệ thống mới thêm kiểm tra, lưu vết hoặc tự động hóa, `Đề xuất` khi quy tắc chỉ có ở hệ thống mới. Mục 9 là yêu cầu cho hệ thống mới. Phụ trách: TV1.

## 1. Mục đích nghiệp vụ

Quản lý chỗ ngồi của khách từ khi đặt bàn hoặc đến quán cho tới khi rời đi, và ghi nhận chính xác các món khách gọi trong lượt ngồi đó. Order của bàn là căn cứ duy nhất để bếp và quầy bar chế biến, để thu ngân lập hóa đơn (NV03) và để kho trừ nguyên liệu (NV02).

## 2. Đối tượng tham gia

| Đối tượng | Công việc |
| --- | --- |
| Khách hàng | Đặt bàn, gọi món, thêm món, đổi ý hủy món, trả lại đồ uống chưa mở, yêu cầu đổi chỗ. |
| Phục vụ | Đón khách, xếp bàn, mở bàn, ghi món, chuyển phiếu cho bếp và bar, bưng món, chuyển hoặc gộp bàn, báo thanh toán, dọn bàn. |
| Thu ngân | Nhận đặt bàn qua điện thoại hoặc Zalo, ghi sổ đặt bàn. |
| Bếp và quầy bar | Nhận phiếu, chế biến hoặc lấy đồ uống, báo khi món xong hoặc hết nguyên liệu. |
| Quản lý ca | Điều phối bàn giờ cao điểm, duyệt hủy món đã chế biến, xử lý khiếu nại. |

## 3. Quy trình nghiệp vụ hiện tại

### 3.1. Đặt bàn

| Bước | Ai, ở đâu và khi nào | Công việc và cách thực hiện | Kết quả |
| --- | --- | --- | --- |
| 1. Nhận yêu cầu | Thu ngân tại quầy, qua điện thoại hoặc Zalo, trong giờ mở cửa | Hỏi tên, số điện thoại, số khách, giờ đến, khu vực mong muốn. Phòng riêng tầng 2 phải đặt trước ít nhất 2 giờ. | Thông tin đặt bàn. |
| 2. Kiểm tra chỗ | Thu ngân xem sổ đặt bàn và bảng trắng | Chọn bàn đủ chỗ, chưa có người đặt trong khung giờ. | Bàn dự kiến. |
| 3. Ghi sổ và giữ bàn | Thu ngân ghi sổ đặt bàn, quản lý ca ghi lên bảng trắng trước ca | Đặt biển "Đã đặt" lên bàn trước giờ hẹn 30 phút. Quá giờ hẹn 15 phút khách chưa đến và không báo thì nhả bàn cho khách vãng lai. | Bàn được giữ. |

### 3.2. Mở bàn, gọi món và thêm món

| Bước | Ai, ở đâu và khi nào | Công việc và cách thực hiện | Kết quả |
| --- | --- | --- | --- |
| 1. Xếp bàn | Phục vụ tại cửa khi khách đến | Hỏi đặt trước chưa. Chọn bàn trống phù hợp số khách, ghép bàn ngoài sân nếu đông. | Khách ngồi bàn. |
| 2. Ghi món | Phục vụ tại bàn | Ghi tên món, số lượng, ghi chú (ít cay, không hành) lên phiếu order ba liên, ghi số bàn và giờ. | Phiếu order. |
| 3. Chuyển phiếu | Phục vụ | Món ăn: xé liên 1 cắm vào giá phiếu ở bếp. Đồ uống: đọc cho pha chế hoặc đưa liên 1 ra bar. Liên 3 kẹp vào kẹp bàn tại quầy thu ngân. | Bếp và bar có phiếu. |
| 4. Chế biến | Bếp, bar theo thứ tự phiếu | Làm món, đặt ra cửa lấy món, gọi số bàn. Nếu hết nguyên liệu, bếp báo miệng cho phục vụ. | Món sẵn sàng hoặc báo hết. |
| 5. Bưng món | Phục vụ | Mang món ra bàn, gạch món trên liên 2. | Món đã phục vụ. |
| 6. Thêm món | Phục vụ, khi khách gọi thêm | Viết phiếu mới ghi "thêm" và số bàn, lặp lại bước 3–5. | Phiếu thêm. |

### 3.3. Hủy món, trả lại đồ uống

| Tình huống | Cách làm hiện tại |
| --- | --- |
| Khách đổi ý khi bếp chưa làm | Phục vụ báo bếp, gạch món trên liên 1 và liên 3. Không ai ký. |
| Bếp đã làm hoặc món đã lên bàn, khách phàn nàn | Phục vụ báo quản lý ca. Quản lý quyết định đổi món hoặc không tính tiền, dặn miệng thu ngân. Không ghi hao hụt. |
| Bếp báo hết món | Phục vụ quay lại bàn xin khách đổi món, gạch phiếu. |
| Khách trả bia chai chưa mở trước khi về | Phục vụ đếm lại vỏ và chai nguyên, báo thu ngân trừ số chai. Pha chế cất lại tủ. |

### 3.4. Chuyển, gộp và tách bàn

| Tình huống | Cách làm hiện tại |
| --- | --- |
| Chuyển bàn (khách muốn vào trong nhà khi trời mưa) | Phục vụ báo thu ngân để chuyển kẹp phiếu sang số bàn mới, sửa số bàn trên các liên còn giữ. |
| Gộp bàn (hai nhóm quen nhau ngồi chung) | Thu ngân ghim kẹp phiếu của hai bàn lại, tính chung một hóa đơn. |
| Tách hóa đơn (một bàn muốn trả riêng) | Thu ngân tách tay khi tính tiền, theo lời khách. |

```mermaid
flowchart LR
    A["Khách đến hoặc đã đặt bàn"] --> B["Phục vụ xếp bàn"]
    B --> C["Ghi phiếu order ba liên"]
    C --> D["Liên 1 cho bếp / bar"]
    C --> E["Liên 3 kẹp tại quầy thu ngân"]
    D --> F{"Còn nguyên liệu?"}
    F -- "Hết" --> G["Báo phục vụ, khách đổi món"]
    F -- "Còn" --> H["Chế biến, bưng món"]
    H --> I{"Khách gọi thêm?"}
    I -- "Có" --> C
    I -- "Không" --> J["Khách gọi thanh toán, chuyển NV03"]
    J --> K["Dọn bàn, bàn trống"]
```

**Câu hỏi xác minh khi phỏng vấn quản lý ca và phục vụ**

- Quán giữ bàn đặt trước bao lâu sau giờ hẹn? Có nhận đặt cọc cho phòng riêng không?
- Khi bếp đã làm món mà khách hủy, ai quyết định có tính tiền hay không? Có giới hạn số tiền quản lý ca được tự quyết không?
- Khi gộp bàn, khách có cần giữ hai hóa đơn riêng không? Khi tách hóa đơn, tách theo món hay chia đều?
- Có cần ưu tiên món theo thứ tự lên (khai vị trước, lẩu sau) không?

## 4. Dữ liệu đầu vào

| Nhóm dữ liệu | Trường cần khảo sát | Nguồn |
| --- | --- | --- |
| Danh mục bàn | Mã bàn, khu vực, số chỗ tiêu chuẩn, ghép được hay không | Quản lý (F1.0) |
| Đặt bàn | Tên khách, số điện thoại, số khách, giờ hẹn, bàn dự kiến, ghi chú, người nhận | Khách qua thu ngân |
| Thực đơn đang bán | Mã món, tên, nhóm, nơi chế biến (bếp hoặc bar), giá hiện hành, trạng thái `Đang bán`/`Tạm ngưng` | NV02, chỉ đọc |
| Gọi món | Bàn, món, số lượng, ghi chú, giờ gọi, người gọi | Phục vụ |
| Trạng thái chế biến | Dòng order, trạng thái, người làm, giờ xong | Bếp, bar |
| Ca làm việc | Nhân viên nào đang trong ca và đã chấm công vào | NV04, chỉ đọc |

## 5. Dữ liệu đầu ra

| Đầu ra | Nội dung chính | Nơi sử dụng |
| --- | --- | --- |
| Sơ đồ bàn và trạng thái | Mỗi bàn: trạng thái, số khách, giờ mở, phục vụ phụ trách, tổng tạm tính | Phục vụ, thu ngân, quản lý ca |
| Danh sách đặt bàn | Theo ngày và khung giờ | Thu ngân, quản lý ca |
| Order của bàn | Các dòng món, số lượng, trạng thái chế biến, dòng đã hủy kèm lý do | Thu ngân (NV03), kho (NV02) |
| Phiếu chế biến | Theo bếp hoặc bar, thứ tự thời gian, ghi chú | Bếp, bar |
| Nhật ký hủy món | Món, số lượng, giai đoạn hủy, lý do, người đề nghị, người duyệt | Quản lý, báo cáo thất thoát (NV04) |

## 6. Biểu mẫu và hồ sơ sử dụng

Phụ lục mô phỏng: [Mẫu 01 · Phiếu order và phiếu chế biến](forms/mau-01-phieu-order.md).

| Mã tham chiếu | Biểu mẫu hoặc hồ sơ | Nội dung cần đối chiếu |
| --- | --- | --- |
| BG-01 | Sổ đặt bàn | Cột thông tin khách, giờ hẹn, bàn, cách ghi hủy. |
| BG-02 | Phiếu order ba liên | Số bàn, giờ, món, số lượng, ghi chú, cách ghi phiếu thêm. |
| BG-03 | Sơ đồ bàn trên bảng trắng | Ký hiệu trạng thái bàn. |
| BG-04 | Ghi chép hủy món (nếu có) | Lý do, người quyết định. |

## 7. Quy tắc nghiệp vụ

| Mã | Loại | Quy tắc | Trường hợp cần thử |
| --- | --- | --- | --- |
| QT-BG-01 | Hiện trạng có bổ sung | Mỗi bàn có tối đa một order đang mở. Bàn chỉ mở được khi ở trạng thái `Trống` hoặc `Đã đặt`. Hai phục vụ không thể cùng mở một bàn. | Hai phục vụ cùng chọn bàn B05 trong một giây. |
| QT-BG-02 | Hiện trạng | Đặt bàn giữ đến giờ hẹn + 15 phút. Quá hạn mà khách chưa đến thì đặt bàn chuyển `Không đến`, bàn về `Trống`. Không nhận hai đặt bàn trùng khung 2 giờ cho cùng một bàn. | Đặt B05 lúc 19:00, khách đến 19:16. |
| QT-BG-03 | Hiện trạng có bổ sung | Chỉ gọi được món `Đang bán`. Khi bếp báo hết, món chuyển `Tạm ngưng` và các dòng chưa chế biến của món đó được đánh dấu để phục vụ báo khách. | Bếp báo hết mực khi bàn B05 vừa gọi mực nướng. |
| QT-BG-04 | Hiện trạng có bổ sung | Hủy món: dòng ở trạng thái `Chờ làm` thì phục vụ tự hủy, ghi lý do. Dòng `Đang làm` hoặc `Đã xong` thì phục vụ đề nghị, quản lý ca duyệt. Hủy sau chế biến ghi hao hụt nguyên liệu theo định mức (NV02) và không tính tiền. Hủy do hết món không ghi hao hụt. | Khách hủy ngô chiên bơ khi bếp đã làm xong. |
| QT-BG-05 | Hiện trạng có bổ sung | Chuyển bàn: bàn đích phải `Trống`, toàn bộ dòng order chuyển sang, giữ giờ gọi gốc, bàn nguồn về `Chờ dọn`. Gộp bàn: hai bàn đang phục vụ thành một order, bàn bị gộp về `Chờ dọn`. Tách: chuyển một số dòng sang order mới của cùng lượt khách. Nếu bàn đã in hóa đơn tạm thì hóa đơn tạm bị hủy (NV03). | Gộp S03 vào B05 khi S03 đã in hóa đơn tạm. |
| QT-BG-06 | Hiện trạng | Đồ uống đóng chai chưa mở được trả lại trước khi thanh toán. Số lượng dòng order giảm, không cần duyệt, không ghi hao hụt, hàng quay lại tồn. | Bàn B05 gọi 24 chai, trả 3 chai. |
| QT-BG-07 | Đề xuất | Bàn chuyển `Chờ thanh toán` khi phục vụ yêu cầu thanh toán, chuyển `Chờ dọn` chỉ khi hóa đơn đã thanh toán đủ (NV03), về `Trống` khi phục vụ xác nhận dọn xong. Không thêm món khi bàn `Chờ thanh toán` trừ khi phục vụ mở lại và hóa đơn tạm bị hủy. | Khách gọi thêm bia sau khi đã in hóa đơn tạm. |
| QT-BG-08 | Đề xuất | Chỉ nhân viên có ca đang hiệu lực và đã chấm công vào mới gọi món, hủy món, chuyển bàn (QT-NV-04). | Phục vụ ca A thao tác lúc 16:30. |

## 8. Hạn chế của quy trình hiện tại

- Liên phiếu thất lạc hoặc chữ khó đọc khiến bếp làm sai, thu ngân tính thiếu.
- Phiếu thêm món không gắn với phiếu gốc; khi chuyển hoặc gộp bàn dễ bỏ sót phiếu.
- Hủy món sau chế biến không có dấu vết, không phân biệt được lỗi quán và lý do khác.
- Bảng trắng không cập nhật kịp giờ cao điểm, khách đợi trong khi có bàn trống.
- Bếp báo hết món bằng miệng nên phục vụ khác vẫn tiếp tục nhận món đó.

## 9. Yêu cầu đối với hệ thống mới

| Mã | Yêu cầu đề xuất |
| --- | --- |
| YC-BG-01 | Sơ đồ bàn trực quan theo khu vực, màu theo trạng thái, hiển thị số khách, thời gian ngồi, tổng tạm tính. Cập nhật ngay khi có thao tác. |
| YC-BG-02 | Quản lý đặt bàn theo ngày và khung giờ, cảnh báo trùng, tự nhả bàn quá hạn theo QT-BG-02. |
| YC-BG-03 | Gọi món trên máy tính bảng: chọn món theo nhóm, tìm kiếm, ghi chú, gửi nhiều món trong một lần xác nhận. Tự tách phiếu bếp và phiếu bar. |
| YC-BG-04 | Màn hình bếp và bar hiển thị phiếu theo thứ tự, cho cập nhật trạng thái và báo hết món một chạm (QT-BG-03). |
| YC-BG-05 | Hủy món, trả lại đồ uống theo QT-BG-04 và QT-BG-06, có lý do, có duyệt, lưu nhật ký. |
| YC-BG-06 | Chuyển, gộp, tách bàn trong một giao dịch theo QT-BG-05, không mất dòng order. |
| YC-BG-07 | Hệ thống con Phục vụ chỉ thấy chức năng bàn và gọi món, không thấy giá vốn, doanh thu. Bếp và bar không thấy giá bán. |
