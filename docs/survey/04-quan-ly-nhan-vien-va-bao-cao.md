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
| Mọi nhân viên | Đăng ký ca mong muốn, chấm công vào và ra, xin đổi ca. Trên tài khoản cá nhân xem lịch làm, giờ công và lỗi đang ghi nhận *(đề xuất)*. Nhận máy của quán trong ca bằng cách chọn mình làm người trực máy *(đề xuất)*. |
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
- Chủ quán có đồng ý công khai món bán chạy cho khách trên app, kèm con số như "Đã bán 820 đĩa trong 30 ngày", không? Lấy bao nhiêu ngày gần nhất và bao nhiêu món thì hợp? Có món nào chủ quán không muốn đẩy bán dù bán chạy (món sắp ngừng, món lãi thấp) không? (QT-BC-06 đang giả định 30 ngày, 6 món ăn và 2 đồ uống, chủ quán chỉ được ẩn món chứ không được thêm tay.)
- Nhân viên nghỉ đột xuất trong ngày (ốm, việc gia đình) thì báo ai, ai gọi người thay? Quản lý ca, thu ngân hoặc pha chế nghỉ thì ai làm thay, có cấp quyền tạm thời không? Ngày đó lịch ca và chấm công ghi thế nào? (QT-NV-05 đang giả định quản lý ca gọi người cùng vị trí và xếp thẳng vào ca.)

## 4. Dữ liệu đầu vào

| Nhóm dữ liệu | Trường cần khảo sát | Nguồn |
| --- | --- | --- |
| Hồ sơ nhân viên | Mã, họ tên, ngày sinh, số điện thoại, CCCD, vị trí, hình thức, ngày vào làm, ngày nghỉ việc, trạng thái | Chủ quán |
| Tài khoản | Loại (cá nhân hoặc máy của quán), tên đăng nhập, trạng thái. Tài khoản cá nhân: nhân viên gắn với, vai trò, mã PIN trực máy. Tài khoản máy: vai trò của máy, thiết bị được gắn (QT-NV-07) | Chủ quán |
| Người trực máy | Tài khoản máy, nhân viên trực, giờ nhận máy, giờ giao máy | Nhân viên nhận máy (QT-NV-07) |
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
| Trang cá nhân của nhân viên | Lịch ca đã công bố, giờ công, lỗi đang ghi nhận (QT-NV-08) | Nhân viên đó |
| Báo cáo doanh thu | Theo ngày kinh doanh, ca, khu vực, phương thức thanh toán: số hóa đơn, lượt khách, doanh thu trước giảm, giảm giá, phụ thu, hoàn tiền, doanh thu thuần | Chủ quán |
| Thống kê món bán chạy | Top món theo số lượng và doanh thu, theo nhóm, theo kỳ | Chủ quán, bếp trưởng |
| Danh sách món bán chạy hiển thị | Món ăn và đồ uống được chọn theo QT-BC-06: thứ hạng, số lượng 30 ngày, tỷ lệ order có món, hạng trong nhóm món, lý do hiển thị | App gọi món của khách (NV05), app gọi món của phục vụ (NV01) |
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
| QT-NV-01 | Hiện trạng có bổ sung | Mỗi nhân viên có một **tài khoản cá nhân** gắn với hồ sơ, được cấp một hoặc nhiều trong sáu vai trò: **Chủ quán**, **Quản lý ca**, **Thu ngân**, **Phục vụ**, **Bếp và bar**, **Kho**. Chủ quán và quản lý ca cùng dùng hệ thống con Quản lý nhưng khác thẩm quyền: chỉ chủ quán ban hành thực đơn, giá bán, định mức, chương trình giảm giá, phụ thu, gói decor; cấp và khóa tài khoản; duyệt lịch ca tuần; duyệt các khoản vượt quyền quản lý ca (giảm giá ngoài chương trình trên 20%, chênh lệch kiểm kê vượt ngưỡng, hoàn tiền quá ngày kinh doanh, phụ kiện decor ngoài bảng giá). **Bếp trưởng** là quyền bổ sung trên vai trò Bếp và bar để đề xuất thời gian chế biến chuẩn và xác nhận định mức. Vai phụ trách bàn hoặc thanh toán của thu ngân và khu vực của phục vụ không phải vai trò riêng mà là phân công theo lịch ca (QT-NV-06). Chủ quán và quản lý ca thao tác bằng tài khoản cá nhân. Nghiệp vụ của vai trò Thu ngân, Phục vụ, Bếp và bar, Kho làm trên **tài khoản máy** đặt tại quán, nhân viên đăng nhập qua người trực máy (QT-NV-07); tài khoản cá nhân của nhân viên các vai trò này chỉ mở trang của mình (QT-NV-08), đăng ký ca, xin đổi ca và chấm công. Ngoại lệ là **bếp trưởng** *(đề xuất)*: các việc quản lý bếp (đề xuất thời gian chuẩn, lập định mức, tình trạng bán của món, đề nghị nhập hàng, hủy hàng tươi cuối ngày, báo cáo thời gian ra món) làm trên tài khoản cá nhân, trong ca bếp trưởng hoặc theo danh sách đóng quán (QT-NV-04); khi đứng bếp thì bếp trưởng trực máy bếp như các đầu bếp khác. Nhân viên nghỉ việc thì tài khoản bị khóa từ ngày nghỉ, không xóa. Số CCCD chỉ chủ quán xem. | Thu ngân nghỉ việc ngày 20/11. Quản lý ca duyệt giảm giá ngoài chương trình 25%: bị từ chối, đề nghị chuyển chủ quán duyệt. |
| QT-NV-02 | Hiện trạng | Lịch ca tuần công bố trước 20:00 thứ Sáu. Mỗi ca tối thiểu *(giả định)*: 1 quản lý ca, 1 pha chế; thu ngân ca A 1 người giữ cả vai phụ trách bàn và thanh toán, ca B 2 người, mỗi người được gán đúng một vai (QT-BG-01); ca A 3 phục vụ, ca B 5 phục vụ (thứ Sáu–Chủ nhật 7). Một nhân viên không được xếp trùng giờ hai ca. Xếp thu ngân mà chưa chọn vai thì hệ thống gán vai còn trống của ca và hiện ngay trên lịch. Các ca nối nhau quá 12 giờ liên tục thì cảnh báo, vẫn cho xếp *(giả định)*. Mỗi người có 1 ngày nghỉ tuần, người làm thay từng vị trí theo [Tổng quan §4](00-tong-quan-quan-nhau.md#4-cơ-cấu-nhân-sự). | Lịch ca B thứ Bảy chỉ có 6 phục vụ. |
| QT-NV-03 | Hiện trạng có bổ sung | Chấm công bằng giờ hệ thống. Vào sau giờ bắt đầu ca quá 10 phút *(giả định)* ghi `Đi muộn`. Quên chấm công thì quản lý ca bổ sung, có lý do, lưu người sửa. Giờ công tính từ giờ bắt đầu ca hoặc giờ vào thực tế nếu muộn hơn, đến giờ ra thực tế hoặc giờ kết thúc ca nếu sớm hơn; làm thêm sau ca chỉ tính khi quản lý ca xác nhận. Người được gọi vào thay sau giờ bắt đầu ca (QT-NV-05) không bị ghi đi muộn, giờ công tính từ giờ vào thực tế. | Phục vụ vào 16:12, ra 00:14. |
| QT-NV-04 | Đề xuất | Chỉ nhân viên có ca đang hiệu lực và đã chấm công vào mới thao tác được nghiệp vụ của vai trò (xếp bàn, gọi món, thu tiền, nhập kho, kiểm kê). Ca đang hiệu lực là khoảng từ giờ bắt đầu đến giờ kết thúc của ca được xếp trong lịch: ca A, ca B hoặc ca theo vị trí (ca kho 07:00–15:00 của thủ kho, ca bếp trưởng 14:00–23:30). Chấm công vào sớm hay chưa chấm ra không kéo dài ca. **Gia hạn đóng quán:** quản lý ca B lập danh sách người ở lại đóng quán kèm việc được giao (thanh toán các bàn cuối, phục vụ bàn cuối, chốt ca, kiểm kê, hủy hàng tươi cuối ngày); quản lý ca B luôn có tên trong danh sách. **Phục vụ bàn cuối** giao cho phục vụ, bếp hoặc pha chế ở lại khi còn khách: người đó làm tiếp đúng việc thường ngày của mình (yêu cầu thanh toán, bưng món, nhận trả bia, làm nốt món đã gọi). Việc được giao cấp quyền tạm trên đúng chức năng đó, kể cả khi chức năng thuộc hệ thống con khác vai trò thường ngày (pha chế nhập số đếm kiểm kê đồ uống, bếp trưởng lập phiếu hủy hàng tươi trên hệ thống con Kho). Người có tên được thao tác đúng việc được giao sau giờ kết thúc ca, cho đến khi quản lý ca B chốt báo cáo ngày (QT-BC-04) và chậm nhất 02:00; việc phục vụ bàn cuối còn hết khi người đó chấm công ra. Quản lý ca B giữ đủ quyền duyệt của mình (hủy món, giảm giá, hoàn tiền) trong khoảng đó. **Chốt ca trễ:** thu ngân mọi ca được chốt ca trong 30 phút sau giờ kết thúc ca *(giả định)*, chỉ để chốt ca (QT-HD-07). Thời gian làm thêm đến lúc xong việc được tính là đã xác nhận (QT-NV-03). Riêng chủ quán không bị giới hạn ca. | Phục vụ ca A chưa chấm ra, gọi món lúc 16:30: bị từ chối vì ca A đã kết thúc lúc 16:00. Thu ngân thanh toán ca B có tên trong danh sách đóng quán thu tiền bàn cuối lúc 00:20: được nhận. Phục vụ ở lại nhận trả 2 chai bia lúc 00:10, quản lý ca B duyệt giảm giá lúc 00:15: đều được nhận. Thủ kho nhận hàng lúc 07:35 trong ca kho: được nhận. |
| QT-NV-05 | Hiện trạng có bổ sung | Đổi ca cần người nhận cùng vị trí, không trùng ca khác, và quản lý ca duyệt. **Báo nghỉ đột xuất** *(đề xuất)*: người nghỉ chỉ cần gọi cho quản lý ca; quản lý ca gọi người khác rồi xếp thẳng người đó vào ca, ghi lý do, không cần người nghỉ lập phiếu. Làm được trước giờ ca hoặc khi ca đã bắt đầu mà người nghỉ chưa chấm công vào. Người thay cùng vị trí, không trùng ca, nhận luôn vai hoặc khu vực của ca đó và có quyền thao tác ngay. Quản lý ca không tự xếp người thay ca của mình: chủ quán hoặc quản lý ca kia xếp. Hai người đều được báo. Lịch sử đổi ca và thay ca được lưu. | Phục vụ A đổi ca B thứ Bảy cho phục vụ C đang làm ca A cùng ngày. Phục vụ ca B báo ốm lúc 16:15: quản lý ca xếp ngay một phục vụ đang nghỉ vào thay, người thay vào 16:50 không bị ghi đi muộn. |
| QT-NV-06 | Đề xuất | Lịch ca ghi **vai trong ca** cho thu ngân và **khu vực phụ trách** cho phục vụ; quản lý ca gán khi lập lịch, chủ quán duyệt cùng lịch tuần. Thu ngân ca A một người giữ cả hai vai phụ trách bàn và thanh toán; ca B hai người, mỗi người đúng một vai (QT-BG-01). Mỗi phục vụ phụ trách một khu vực (tầng 1, sân, tầng 2); mỗi khu vực đang phục vụ khách có ít nhất một phục vụ. Trong ca, chỉ quản lý ca được đổi vai hoặc điều chuyển khu vực, có lưu người đổi, giờ và lý do; quyền xếp bàn và gọi món thay đổi ngay theo phân công mới (QT-BG-08). Đổi ca (QT-NV-05) thì người nhận nhận luôn vai hoặc khu vực của người xin. | Trời mưa lúc 19:00, sân ngừng phục vụ: quản lý ca điều chuyển hai phục vụ khu sân vào tầng 1, từ 19:00 họ gọi món được cho bàn tầng 1. |
| QT-NV-07 | Đề xuất | Máy đặt tại quán dùng **tài khoản máy**: máy thu ngân, máy phục vụ (máy tính bảng), máy bếp, máy quầy bar, máy kho. Mỗi tài khoản máy chỉ mở chức năng của một vai trò (máy bếp chỉ mở việc chế biến, đề nghị nhập và xác nhận nhận hàng; việc của quyền Bếp trưởng làm trên tài khoản cá nhân, QT-NV-01) và chỉ đăng nhập được trên thiết bị chủ quán đã gắn. Khi nhận máy, nhân viên chọn tên mình làm **người trực máy** và nhập mã PIN cá nhân; chỉ chọn được người có lịch ca cùng vị trí trong ngày hoặc có tên trong danh sách đóng quán với việc tương ứng (QT-NV-04). Mọi chứng từ và thao tác trên máy ghi người trực là người thực hiện (NFR-03); quyền theo ca, vai trong ca và khu vực (QT-NV-04, 06, QT-BG-01, 08) xét theo người trực. Giao ca thì đổi người trực, không đăng xuất máy. Máy thu ngân, máy phục vụ, máy kho tự khóa màn hình sau 15 phút không thao tác, mở lại bằng mã PIN của người trực; màn hình bếp và bar không tự khóa (NFR-02). | Lê Thị Hoa (thu ngân thanh toán) đang trực máy thu ngân bấm xếp khách vào B03: bị từ chối vì xếp bàn thường chỉ cho thu ngân phụ trách bàn; đổi người trực sang Đặng Thu Hằng thì xếp được. Thủ kho chọn mình làm người trực máy bếp: không có trong danh sách. Phục vụ ca A chưa giao máy lúc 16:05: máy đòi chọn người trực ca B. |
| QT-NV-08 | Đề xuất | Tài khoản cá nhân của nhân viên mở **trang cá nhân**, chỉ xem dữ liệu của chính mình: lịch ca đã công bố, các lần chấm công và giờ công (QT-NV-03), **lỗi đang ghi nhận** trong tháng (đi muộn, về sớm, quên chấm đã được bổ sung, hủy món sau chế biến do mình đề nghị đã được duyệt). Lỗi chỉ để ghi nhận; ảnh hưởng duy nhất là phút đi muộn, về sớm không được tính giờ công. | Trần Văn Nam chấm vào 16:05 ngày 10/11: trang của Nam hiện lỗi đi muộn 5 phút, giờ công ngày đó 7 giờ 55 phút. Nam mở trang của Mai: bị từ chối. |
| QT-BC-01 | Hiện trạng có bổ sung | Doanh thu chỉ tính hóa đơn `Đã thanh toán`, theo ngày kinh doanh (06:00 hôm nay đến 05:59 hôm sau). Doanh thu thuần = tạm tính − giảm giá + phụ thu + phí decor − hoàn tiền + cọc decor bị giữ. Hoàn tiền tính vào ngày của phiếu hoàn. Cọc decor đang giữ và cọc đã hoàn không phải doanh thu; cọc bị giữ khi hủy muộn hoặc khách không đến tính vào ngày hủy (QT-HD-09, QT-HD-11). | Hóa đơn thanh toán 00:30 ngày 15/11 thuộc ngày 14/11. |
| QT-BC-02 | Đề xuất | Món bán chạy tính trên dòng hóa đơn đã thanh toán, không tính món hủy, đồ uống trả lại. Món đã phục vụ rồi hoàn tiền vẫn tính số lượng (nguyên liệu đã dùng) nhưng doanh thu của món trừ số tiền hoàn. Xếp hạng theo số lượng và theo doanh thu riêng. | Ngô chiên bơ hủy sau chế biến không vào thống kê. |
| QT-BC-03 | Đề xuất | Báo cáo tồn kho: tồn cuối = tồn đầu + nhập − xuất bán − xuất hủy ± điều chỉnh kiểm kê đã duyệt. Giá trị tồn theo giá vốn bình quân (QT-KH-01). Chênh lệch kiểm kê chưa duyệt hiển thị riêng. | Kiểm kê tôm sú lệch 0,6 kg đang chờ chủ quán duyệt. |
| QT-BC-04 | Đề xuất | Báo cáo ngày được quản lý ca chốt sau khi ca B chốt tiền. Báo cáo đã chốt không sửa; phát sinh sau đó (hoàn tiền muộn, duyệt kiểm kê) ghi vào ngày phát sinh và có ghi chú tham chiếu. | Chủ quán duyệt chênh lệch kiểm kê ngày 14/11 vào sáng 15/11. |
| QT-BC-05 | Đề xuất | Thời gian ra món của một dòng = giờ `Đã xong` − giờ gọi. Dòng trễ hạn là dòng có giờ `Đã xong` sau hạn ra món (QT-BG-09). Báo cáo không tính dòng bị hủy trước khi chế biến. | Gà rang muối gọi 18:45, xong 19:06, chuẩn 20 phút: trễ 1 phút. |
| QT-BC-06 | Đề xuất | **Danh sách món bán chạy hiển thị** cho khách và phục vụ được tính lại mỗi ngày, sau khi báo cáo ngày được chốt (QT-BC-04), trên 30 ngày kinh doanh đã chốt gần nhất *(giả định)*. Số liệu lấy theo cách đếm của QT-BC-02. Món ăn và đồ uống xếp riêng theo **số lượng bán**, không theo doanh thu; lấy 6 món ăn và 2 đồ uống *(giả định)*. Món được xét phải đang ở trạng thái `Đang bán`, đã có trên thực đơn từ 7 ngày và bán được từ 30 phần trong kỳ *(giả định)*. Món `Tạm ngưng` vẫn giữ thứ hạng nhưng hiện là hết món. Chủ quán được ẩn một món khỏi danh sách trên form món (QT-NV-01) nhưng không được thêm tay một món không đủ điều kiện. Chưa đủ 7 ngày đã chốt thì không lập danh sách. | Ngày 14/11 nem chua rán bán 38 đĩa, đứng đầu món ăn; bia hơi 240 cốc, đứng đầu đồ uống ([mẫu 05](forms/mau-05-bao-cao-ngay.md)). Lẩu thái hải sản có doanh thu cao nhất ngày nhưng đứng thứ 4 theo số lượng. Món thêm vào thực đơn ngày 10/11 chưa được xét trong danh sách lập sau khi chốt ngày 14/11. |

## 8. Hạn chế của quy trình hiện tại

- Mật khẩu máy tính tiền dùng chung, không biết ai thao tác.
- Lịch ca và đổi ca không lưu lịch sử, khó giải quyết tranh chấp.
- Sổ chấm công dễ ghi bù, ghi hộ; cộng giờ tay cuối tháng mất thời gian.
- Chủ quán chỉ có tổng tiền theo ngày qua tin nhắn, không có món bán chạy, không thấy hủy món và giảm giá.
- Tồn kho xem theo tuần, phát hiện thất thoát chậm.

## 9. Yêu cầu đối với hệ thống mới

| Mã | Yêu cầu đề xuất |
| --- | --- |
| YC-NV-01 | Quản lý hồ sơ nhân viên, tài khoản cá nhân và vai trò theo QT-NV-01. Mật khẩu băm, khóa tài khoản khi nghỉ việc. |
| YC-NV-02 | Lập lịch ca tuần, cảnh báo thiếu định biên và trùng ca theo QT-NV-02, gán vai trong ca và khu vực phụ trách theo QT-NV-06, công bố cho nhân viên xem trên hệ thống. |
| YC-NV-06 | Điều chuyển vai hoặc khu vực trong ca có lưu vết (QT-NV-06). Lập danh sách đóng quán cho ca B và tự khóa quyền khi đã chốt báo cáo ngày hoặc quá 02:00 (QT-NV-04). |
| YC-NV-03 | Chấm công vào và ra bằng tài khoản trên máy tại quầy, bổ sung có lý do theo QT-NV-03. Tổng hợp công tháng, xuất Excel. |
| YC-NV-04 | Đổi ca có duyệt và xếp người thay khi có người báo nghỉ theo QT-NV-05. |
| YC-NV-05 | Kiểm tra ca khi thao tác nghiệp vụ theo QT-NV-04. |
| YC-NV-07 | Tài khoản máy của quán gắn với thiết bị, chọn và đổi người trực bằng mã PIN, ghi người thực hiện theo người trực, tự khóa màn hình theo QT-NV-07. |
| YC-NV-08 | Trang cá nhân của nhân viên: lịch ca, giờ công và lỗi đang ghi nhận theo QT-NV-08. |
| YC-BC-01 | Báo cáo doanh thu theo ngày, ca, khu vực, phương thức thanh toán, khoảng thời gian tùy chọn, có so sánh kỳ trước. |
| YC-BC-02 | Thống kê món bán chạy theo số lượng, doanh thu, nhóm món, kỳ. |
| YC-BC-03 | Báo cáo tồn kho và giá trị tồn, cảnh báo dưới mức tối thiểu. |
| YC-BC-04 | Báo cáo kiểm soát thất thoát theo người thực hiện và người duyệt. |
| YC-BC-05 | Chốt báo cáo ngày theo QT-BC-04. Xuất Excel hoặc PDF không lỗi phông tiếng Việt. |
| YC-BC-06 | Báo cáo thời gian ra món và món trễ hạn theo QT-BC-05, kèm số lần gọi món bị chặn do hết tồn để thủ kho điều chỉnh lượng nhập. |
| YC-BC-07 | Tự lập danh sách món bán chạy hiển thị sau mỗi lần chốt báo cáo ngày theo QT-BC-06, cung cấp cho app khách (QT-KQ-09) và app phục vụ. Báo cáo món bán chạy đánh dấu món đang có trong danh sách. |
