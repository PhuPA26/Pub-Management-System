# 04. Quản lý nhân viên và báo cáo

> Hiện trạng mô phỏng tại Quán nhậu Sông Quê (tên giả định) theo kịch bản ở [README §1](README.md#1-thông-tin-khảo-sát). Mục 1–8 mô tả cách quán đang làm trong kịch bản, trừ nội dung có nhãn *(đề xuất)*. Cột **Loại** ở mục 7 theo quy ước ở [NV01](01-quan-ly-ban-va-goi-mon.md). Mục 9 là yêu cầu cho hệ thống mới. Phụ trách: TV2.

## 1. Mục đích nghiệp vụ

**Nhân viên:** quản lý hồ sơ nhân viên, phân ca hằng tuần, chấm công vào và ra, cấp quyền sử dụng hệ thống theo vị trí. Tổng giờ công là căn cứ để chủ quán trả lương (tính lương ngoài phạm vi).

**Báo cáo:** tổng hợp doanh thu, món bán chạy, tồn kho và các khoản ảnh hưởng đến thất thoát (hủy món, giảm giá, hoàn tiền, chênh lệch kiểm kê, chênh lệch chốt ca) theo ngày kinh doanh, ca, tuần và tháng để chủ quán ra quyết định.

## 2. Đối tượng tham gia

| Đối tượng | Công việc |
| --- | --- |
| Chủ quán | Tuyển, cho nghỉ việc. Cấp và khóa tài khoản hệ thống *(đề xuất)*. Duyệt lịch ca tuần. Xem mọi báo cáo. |
| Quản lý ca | Lập lịch ca, duyệt đổi ca, xác nhận chấm công bổ sung. Chốt báo cáo ngày trên hệ thống *(đề xuất)*. |
| Mọi nhân viên | Đăng ký ca mong muốn, chấm công vào và ra, xin đổi ca. |
| Thủ kho | Cung cấp số liệu kiểm kê cho báo cáo tồn kho (NV02). |
| Thu ngân | Cung cấp số liệu chốt ca cho báo cáo doanh thu (NV03). |

## 3. Quy trình nghiệp vụ hiện tại

### 3.1. Hồ sơ nhân viên và phân quyền

| Bước | Ai, ở đâu và khi nào | Công việc và cách thực hiện | Kết quả |
| --- | --- | --- | --- |
| 1. Tiếp nhận | Chủ quán khi tuyển người mới | Ghi họ tên, ngày sinh, số điện thoại, địa chỉ, CCCD, vị trí, hình thức (toàn thời gian, bán thời gian), mức lương theo giờ vào sổ nhân viên. | Hồ sơ nhân viên. |
| 2. Cấp quyền | Chủ quán | Hiện tại chỉ có mật khẩu máy tính tiền dùng chung cho thu ngân và quản lý ca. | Quyền dùng máy tính tiền. |
| 3. Nghỉ việc | Chủ quán | Gạch tên trong sổ, đổi mật khẩu máy tính tiền nếu là thu ngân. | Nhân viên đã nghỉ. |

### 3.2. Phân ca và đổi ca

| Bước | Ai, ở đâu và khi nào | Công việc và cách thực hiện | Kết quả |
| --- | --- | --- | --- |
| 1. Đăng ký ca | Nhân viên bán thời gian, nhắn Zalo cho quản lý ca trước thứ Năm | Báo các ca có thể làm tuần sau. | Danh sách đăng ký. |
| 2. Lập lịch | Quản lý ca, thứ Năm–thứ Sáu | Lập lịch tuần trên Excel, đảm bảo mỗi ca có đủ định biên tối thiểu (mục 7). Cuối tuần tăng phục vụ. | Lịch ca dự kiến. |
| 3. Duyệt và công bố | Chủ quán duyệt, quản lý ca dán bảng tin và gửi nhóm Zalo, trước tối thứ Sáu | | Lịch ca tuần. |
| 4. Đổi ca | Nhân viên tự thỏa thuận, báo quản lý ca bằng lời | Quản lý ca sửa tay trên lịch dán. | Lịch sau đổi, không lưu lịch sử. |

### 3.3. Chấm công

| Bước | Ai, ở đâu và khi nào | Công việc và cách thực hiện | Kết quả |
| --- | --- | --- | --- |
| 1. Vào ca | Nhân viên tại quầy thu ngân, đầu ca | Ghi giờ vào và ký sổ chấm công. | Giờ vào. |
| 2. Ra ca | Nhân viên tại quầy, cuối ca | Ghi giờ ra và ký. | Giờ ra. |
| 3. Tổng hợp | Quản lý ca cuối tháng | Cộng giờ từng người, đánh dấu đi muộn, quên ký, gửi chủ quán. | Bảng công tháng. |

### 3.4. Báo cáo

| Báo cáo | Hiện trạng |
| --- | --- |
| Doanh thu ngày | Quản lý ca ca B nhắn Zalo cho chủ quán sau khi chốt ca: tổng tiền mặt, chuyển khoản, thẻ. Chủ quán ghi sổ. |
| Doanh thu tháng | Chủ quán cộng sổ ngày, không chia theo nhóm món. |
| Món bán chạy | Không có. Bếp trưởng ước lượng theo kinh nghiệm. |
| Tồn kho | Thủ kho gửi ảnh Excel kho cuối tuần. |
| Hủy món, giảm giá, hoàn tiền | Không thống kê. |

```mermaid
flowchart LR
    NV["Nhân viên đăng ký ca"] --> QL["Quản lý ca lập lịch tuần"]
    QL --> CQ["Chủ quán duyệt"]
    CQ --> L["Công bố lịch ca"]
    L --> CC["Chấm công vào / ra"]
    CC --> TH["Tổng hợp công tháng"]
    HD["Hóa đơn, chốt ca (NV03)"] --> BC["Báo cáo ngày / tháng"]
    KHO["Kho, kiểm kê (NV02)"] --> BC
    OR["Order, hủy món (NV01)"] --> BC
    BC --> CQ2["Chủ quán"]
```

**Câu hỏi xác minh khi phỏng vấn chủ quán và quản lý ca**

- Định biên tối thiểu mỗi ca là bao nhiêu người cho từng vị trí? Cuối tuần khác ngày thường thế nào?
- Đi muộn bao nhiêu phút thì tính là muộn? Có trừ công không?
- Nhân viên có được làm hai ca liền (ca A và ca B) không?
- Chủ quán cần xem báo cáo nào hằng ngày, báo cáo nào hằng tháng? So sánh với kỳ trước không?
- Món bán chạy xếp theo số lượng hay theo doanh thu? Có cần xem lợi nhuận gộp theo món không? Món đã hoàn tiền có tính vào món bán chạy không? (QT-BC-02 đang đề xuất vẫn tính số lượng, trừ tiền hoàn khỏi doanh thu món.)
- Nhân viên nghỉ đột xuất trong ngày (ốm, việc gia đình) thì báo ai, ai gọi người thay? Quản lý ca, thu ngân hoặc pha chế nghỉ thì ai làm thay, có cấp quyền tạm thời không? Ngày đó lịch ca và chấm công ghi thế nào?

## 4. Dữ liệu đầu vào

| Nhóm dữ liệu | Trường cần khảo sát | Nguồn |
| --- | --- | --- |
| Hồ sơ nhân viên | Mã, họ tên, ngày sinh, số điện thoại, CCCD, vị trí, hình thức, ngày vào làm, ngày nghỉ việc, trạng thái | Chủ quán |
| Tài khoản | Tên đăng nhập, vai trò, nhân viên gắn với, trạng thái | Chủ quán |
| Ca làm việc | Mã ca, giờ bắt đầu, giờ kết thúc, vị trí áp dụng (ca A và ca B cho mọi vị trí; ca kho 07:00–15:00 cho thủ kho; ca bếp trưởng 14:00–23:30), định biên tối thiểu theo vị trí | Chủ quán (F1.0) |
| Đăng ký ca, lịch ca | Nhân viên, ngày, ca, vị trí, **vai trong ca** của thu ngân (phụ trách bàn, thanh toán hoặc cả hai), **khu vực phụ trách** của phục vụ (tầng 1, sân, tầng 2) | Nhân viên đăng ký; quản lý ca gán vai và khu vực (QT-NV-06) |
| Điều chuyển trong ca | Nhân viên, ca, vai hoặc khu vực cũ và mới, giờ, lý do, người điều chuyển | Quản lý ca |
| Danh sách đóng quán | Ngày kinh doanh, nhân viên, việc được giao, giờ xong việc | Quản lý ca B (QT-NV-04) |
| Đổi ca | Người xin, người nhận, ca, lý do, người duyệt | Nhân viên, quản lý ca |
| Chấm công | Nhân viên, ca, giờ vào, giờ ra, người sửa và lý do nếu bổ sung | Nhân viên, quản lý ca |
| Hóa đơn đã thanh toán, hoàn tiền, phiếu chốt ca | | NV03, chỉ đọc |
| Order, nhật ký hủy món, thực đơn | | NV01, NV02, chỉ đọc |
| Thẻ kho, biên bản kiểm kê | | NV02, chỉ đọc |

## 5. Dữ liệu đầu ra

| Đầu ra | Nội dung chính | Nơi sử dụng |
| --- | --- | --- |
| Danh sách nhân viên | Theo vị trí, trạng thái | Chủ quán |
| Lịch ca tuần | Theo ngày, ca, vị trí, kèm cảnh báo thiếu định biên | Mọi nhân viên |
| Bảng chấm công | Theo nhân viên, ngày: giờ vào, ra, số giờ, đi muộn, về sớm, bổ sung | Quản lý ca, chủ quán |
| Tổng hợp công tháng | Tổng giờ, số ca, số lần muộn | Chủ quán tính lương |
| Báo cáo doanh thu | Theo ngày kinh doanh, ca, khu vực, phương thức thanh toán: số hóa đơn, lượt khách, doanh thu trước giảm, giảm giá, phụ thu, hoàn tiền, doanh thu thuần | Chủ quán |
| Thống kê món bán chạy | Top món theo số lượng và doanh thu, theo nhóm, theo kỳ | Chủ quán, bếp trưởng |
| Báo cáo tồn kho | Tồn đầu, nhập, xuất bán, xuất hủy, điều chỉnh kiểm kê, tồn cuối, giá trị tồn, cảnh báo dưới mức tối thiểu, danh sách lô cận hạn và hết hạn | Chủ quán, thủ kho |
| Báo cáo thời gian ra món | Theo món, bếp hoặc bar, khung giờ: số món, thời gian trung bình, số món trễ hạn, món bị chặn do hết tồn | Chủ quán, bếp trưởng, quản lý ca; thủ kho (món bị chặn, YC-BC-06) |
| Báo cáo kiểm soát thất thoát | Hủy hàng hết hạn, hủy hàng tươi cuối ngày, hủy món sau chế biến, giảm giá ngoài chương trình, hoàn tiền, chênh lệch kiểm kê, chênh lệch chốt ca, theo người thực hiện và người duyệt | Chủ quán |

## 6. Biểu mẫu và hồ sơ sử dụng

Phụ lục mô phỏng: [Mẫu 04 · Lịch phân ca và bảng chấm công](forms/mau-04-phan-ca-cham-cong.md), [Mẫu 05 · Báo cáo kinh doanh ngày](forms/mau-05-bao-cao-ngay.md).

| Mã tham chiếu | Biểu mẫu hoặc hồ sơ | Nội dung cần đối chiếu |
| --- | --- | --- |
| NS-01 | Sổ nhân viên | Thông tin hồ sơ. |
| NS-02 | Lịch ca tuần (Excel) | Cách ghi ca, vị trí, đổi ca. |
| NS-03 | Sổ chấm công | Giờ vào, ra, chữ ký. |
| BC-01 | Tin nhắn báo cáo doanh thu ngày | Các chỉ tiêu chủ quán đang theo dõi. |
| BC-02 | Ảnh Excel kho cuối tuần | Chỉ tiêu tồn kho. |

Biểu mẫu nhân sự dùng tiền tố `NS-` để không nhầm với mã nghiệp vụ NV01–NV05. Số phiếu đổi ca dùng tiền tố `DOICA-`, khác với `ĐC-` của phiếu điều chỉnh kiểm kê và `YCD-` của yêu cầu decor.

## 7. Quy tắc nghiệp vụ

| Mã | Loại | Quy tắc | Trường hợp cần thử |
| --- | --- | --- | --- |
| QT-NV-01 | Hiện trạng có bổ sung | Mỗi nhân viên có một tài khoản riêng gắn với hồ sơ, được cấp một hoặc nhiều trong sáu vai trò: **Chủ quán**, **Quản lý ca**, **Thu ngân**, **Phục vụ**, **Bếp và bar**, **Kho**. Chủ quán và quản lý ca cùng dùng hệ thống con Quản lý nhưng khác thẩm quyền: chỉ chủ quán ban hành thực đơn, giá bán, định mức, chương trình giảm giá, phụ thu, gói decor; cấp và khóa tài khoản; duyệt lịch ca tuần; duyệt các khoản vượt quyền quản lý ca (giảm giá ngoài chương trình trên 20%, chênh lệch kiểm kê vượt ngưỡng, hoàn tiền quá ngày kinh doanh, phụ kiện decor ngoài bảng giá). **Bếp trưởng** là quyền bổ sung trên vai trò Bếp và bar để đề xuất thời gian chế biến chuẩn và xác nhận định mức. Vai phụ trách bàn hoặc thanh toán của thu ngân và khu vực của phục vụ không phải vai trò riêng mà là phân công theo lịch ca (QT-NV-06). Nhân viên nghỉ việc thì tài khoản bị khóa từ ngày nghỉ, không xóa. Số CCCD chỉ chủ quán xem. | Thu ngân nghỉ việc ngày 20/11. Quản lý ca duyệt giảm giá ngoài chương trình 25%: bị từ chối, đề nghị chuyển chủ quán duyệt. |
| QT-NV-02 | Hiện trạng | Lịch ca tuần công bố trước 20:00 thứ Sáu. Mỗi ca tối thiểu *(giả định)*: 1 quản lý ca, 1 pha chế; thu ngân ca A 1 người giữ cả vai phụ trách bàn và thanh toán, ca B 2 người, mỗi người được gán đúng một vai (QT-BG-01); ca A 3 phục vụ, ca B 5 phục vụ (thứ Sáu–Chủ nhật 7). Một nhân viên không được xếp trùng giờ hai ca. | Lịch ca B thứ Bảy chỉ có 6 phục vụ. |
| QT-NV-03 | Hiện trạng có bổ sung | Chấm công bằng giờ hệ thống. Vào sau giờ bắt đầu ca quá 10 phút *(giả định)* ghi `Đi muộn`. Quên chấm công thì quản lý ca bổ sung, có lý do, lưu người sửa. Giờ công tính từ giờ bắt đầu ca hoặc giờ vào thực tế nếu muộn hơn, đến giờ ra thực tế hoặc giờ kết thúc ca nếu sớm hơn; làm thêm sau ca chỉ tính khi quản lý ca xác nhận. | Phục vụ vào 16:12, ra 00:14. |
| QT-NV-04 | Đề xuất | Chỉ nhân viên có ca đang hiệu lực và đã chấm công vào mới thao tác được nghiệp vụ của vai trò (xếp bàn, gọi món, thu tiền, nhập kho, kiểm kê). Ca đang hiệu lực là khoảng từ giờ bắt đầu đến giờ kết thúc của ca được xếp trong lịch: ca A, ca B hoặc ca theo vị trí (ca kho 07:00–15:00 của thủ kho, ca bếp trưởng 14:00–23:30). Chấm công vào sớm hay chưa chấm ra không kéo dài ca. **Gia hạn đóng quán:** quản lý ca B lập danh sách người ở lại đóng quán kèm việc được giao (thanh toán các bàn cuối, chốt ca, kiểm kê, hủy hàng tươi cuối ngày); quản lý ca B luôn có tên trong danh sách. Việc được giao cấp quyền tạm trên đúng chức năng đó, kể cả khi chức năng thuộc hệ thống con khác vai trò thường ngày (pha chế nhập số đếm kiểm kê đồ uống, bếp trưởng lập phiếu hủy hàng tươi trên hệ thống con Kho). Người có tên được thao tác đúng việc được giao sau giờ kết thúc ca, cho đến khi quản lý ca B chốt báo cáo ngày (QT-BC-04) và chậm nhất 02:00. Thời gian làm thêm đến lúc xong việc được tính là đã xác nhận (QT-NV-03). Riêng chủ quán không bị giới hạn ca. | Phục vụ ca A chưa chấm ra, gọi món lúc 16:30: bị từ chối vì ca A đã kết thúc lúc 16:00. Thu ngân thanh toán ca B có tên trong danh sách đóng quán thu tiền bàn cuối lúc 00:20: được nhận. Thủ kho nhận hàng lúc 07:35 trong ca kho: được nhận. |
| QT-NV-05 | Hiện trạng có bổ sung | Đổi ca cần người nhận cùng vị trí, không trùng ca khác, và quản lý ca duyệt. Lịch sử đổi ca được lưu. | Phục vụ A đổi ca B thứ Bảy cho phục vụ C đang làm ca A cùng ngày. |
| QT-NV-06 | Đề xuất | Lịch ca ghi **vai trong ca** cho thu ngân và **khu vực phụ trách** cho phục vụ; quản lý ca gán khi lập lịch, chủ quán duyệt cùng lịch tuần. Thu ngân ca A một người giữ cả hai vai phụ trách bàn và thanh toán; ca B hai người, mỗi người đúng một vai (QT-BG-01). Mỗi phục vụ phụ trách một khu vực (tầng 1, sân, tầng 2); mỗi khu vực đang phục vụ khách có ít nhất một phục vụ. Trong ca, chỉ quản lý ca được đổi vai hoặc điều chuyển khu vực, có lưu người đổi, giờ và lý do; quyền xếp bàn và gọi món thay đổi ngay theo phân công mới (QT-BG-08). Đổi ca (QT-NV-05) thì người nhận nhận luôn vai hoặc khu vực của người xin. | Trời mưa lúc 19:00, sân ngừng phục vụ: quản lý ca điều chuyển hai phục vụ khu sân vào tầng 1, từ 19:00 họ gọi món được cho bàn tầng 1. |
| QT-BC-01 | Hiện trạng có bổ sung | Doanh thu chỉ tính hóa đơn `Đã thanh toán`, theo ngày kinh doanh (06:00 hôm nay đến 05:59 hôm sau). Doanh thu thuần = tạm tính − giảm giá + phụ thu + phí decor − hoàn tiền + cọc decor bị giữ. Hoàn tiền tính vào ngày của phiếu hoàn. Cọc decor đang giữ và cọc đã hoàn không phải doanh thu; cọc bị giữ khi hủy muộn hoặc khách không đến tính vào ngày hủy (QT-HD-09, QT-HD-11). | Hóa đơn thanh toán 00:30 ngày 15/11 thuộc ngày 14/11. |
| QT-BC-02 | Đề xuất | Món bán chạy tính trên dòng hóa đơn đã thanh toán, không tính món hủy, đồ uống trả lại. Món đã phục vụ rồi hoàn tiền vẫn tính số lượng (nguyên liệu đã dùng) nhưng doanh thu của món trừ số tiền hoàn. Xếp hạng theo số lượng và theo doanh thu riêng. | Ngô chiên bơ hủy sau chế biến không vào thống kê. |
| QT-BC-03 | Đề xuất | Báo cáo tồn kho: tồn cuối = tồn đầu + nhập − xuất bán − xuất hủy ± điều chỉnh kiểm kê đã duyệt. Giá trị tồn theo giá vốn bình quân (QT-KH-01). Chênh lệch kiểm kê chưa duyệt hiển thị riêng. | Kiểm kê tôm sú lệch 0,6 kg đang chờ chủ quán duyệt. |
| QT-BC-04 | Đề xuất | Báo cáo ngày được quản lý ca chốt sau khi ca B chốt tiền. Báo cáo đã chốt không sửa; phát sinh sau đó (hoàn tiền muộn, duyệt kiểm kê) ghi vào ngày phát sinh và có ghi chú tham chiếu. | Chủ quán duyệt chênh lệch kiểm kê ngày 14/11 vào sáng 15/11. |
| QT-BC-05 | Đề xuất | Thời gian ra món của một dòng = giờ `Đã xong` − giờ gọi. Dòng trễ hạn là dòng có giờ `Đã xong` sau hạn ra món (QT-BG-09). Báo cáo không tính dòng bị hủy trước khi chế biến. | Gà rang muối gọi 18:45, xong 19:06, chuẩn 20 phút: trễ 1 phút. |

## 8. Hạn chế của quy trình hiện tại

- Mật khẩu máy tính tiền dùng chung, không biết ai thao tác.
- Lịch ca và đổi ca không lưu lịch sử, khó giải quyết tranh chấp.
- Sổ chấm công dễ ghi bù, ghi hộ; cộng giờ tay cuối tháng mất thời gian.
- Chủ quán chỉ có tổng tiền theo ngày qua tin nhắn, không có món bán chạy, không thấy hủy món và giảm giá.
- Tồn kho xem theo tuần, phát hiện thất thoát chậm.

## 9. Yêu cầu đối với hệ thống mới

| Mã | Yêu cầu đề xuất |
| --- | --- |
| YC-NV-01 | Quản lý hồ sơ nhân viên, tài khoản và vai trò theo QT-NV-01. Mật khẩu băm, khóa tài khoản khi nghỉ việc. |
| YC-NV-02 | Lập lịch ca tuần, cảnh báo thiếu định biên và trùng ca theo QT-NV-02, gán vai trong ca và khu vực phụ trách theo QT-NV-06, công bố cho nhân viên xem trên hệ thống. |
| YC-NV-06 | Điều chuyển vai hoặc khu vực trong ca có lưu vết (QT-NV-06). Lập danh sách đóng quán cho ca B và tự khóa quyền khi đã chốt báo cáo ngày hoặc quá 02:00 (QT-NV-04). |
| YC-NV-03 | Chấm công vào và ra bằng tài khoản trên máy tại quầy, bổ sung có lý do theo QT-NV-03. Tổng hợp công tháng, xuất Excel. |
| YC-NV-04 | Đổi ca có duyệt theo QT-NV-05. |
| YC-NV-05 | Kiểm tra ca khi thao tác nghiệp vụ theo QT-NV-04. |
| YC-BC-01 | Báo cáo doanh thu theo ngày, ca, khu vực, phương thức thanh toán, khoảng thời gian tùy chọn, có so sánh kỳ trước. |
| YC-BC-02 | Thống kê món bán chạy theo số lượng, doanh thu, nhóm món, kỳ. |
| YC-BC-03 | Báo cáo tồn kho và giá trị tồn, cảnh báo dưới mức tối thiểu. |
| YC-BC-04 | Báo cáo kiểm soát thất thoát theo người thực hiện và người duyệt. |
| YC-BC-05 | Chốt báo cáo ngày theo QT-BC-04. Xuất Excel hoặc PDF không lỗi phông tiếng Việt. |
| YC-BC-06 | Báo cáo thời gian ra món và món trễ hạn theo QT-BC-05, kèm số lần gọi món bị chặn do hết tồn để thủ kho điều chỉnh lượng nhập. |
