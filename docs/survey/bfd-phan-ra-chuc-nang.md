# Sơ đồ phân rã chức năng (BFD)

> BFD của hệ thống quản lý quán nhậu, dựng từ khảo sát NV01–NV05, các hệ thống con ở [README §5](README.md) và yêu cầu `YC-xx` của từng nghiệp vụ. Cây được phân rã theo hướng **mỗi chức năng lá là một form (màn hình) riêng**, không theo hướng mỗi use case là một màn hình. Nhánh cấp 2 `F1.0`–`F1.8` khớp với [README §8.1](README.md); nhánh F1.8 Khách hàng thân thiết (NV05, TV2) được thêm sau, các nhánh cũ giữ nguyên mã.

## 1. Nguyên tắc phân rã

| Nguyên tắc | Cách áp dụng |
| --- | --- |
| Một lá, một form | Mỗi chức năng lá ứng với đúng một màn hình có một đối tượng dữ liệu chính: một danh mục, một loại chứng từ, một màn thao tác, một hàng chờ duyệt, một màn tra cứu hoặc một báo cáo. Thêm, sửa, tìm, lọc, in trên cùng đối tượng nằm trong lá đó, không tách thành lá con. |
| Không phân rã theo use case | Một use case thường đi qua nhiều form: thanh toán (UC-08) đi qua hóa đơn bàn F1.5.1, có thể tách hóa đơn F1.5.2, chờ duyệt giảm giá F1.5.4, rồi thanh toán F1.5.3. Ngược lại, một form có thể phục vụ nhiều use case: form order F1.2.2 dùng cho gọi món (UC-13) và hủy món (UC-04). Bảng đối chiếu ở mục 5.2. |
| Duyệt trên form của chứng từ | Chứng từ, hoặc danh mục cần duyệt như định mức, có form riêng thì người duyệt mở đúng form đó và bấm duyệt theo quyền: định mức, thời gian chuẩn của món, biên bản kiểm kê, phiếu hủy, phiếu xuất vật tư decor, phiếu hoàn tiền, phiếu hoàn cọc, phiếu chốt ca, lịch ca tuần, phiếu đổi ca. |
| Hàng chờ duyệt riêng | Khi thứ cần duyệt chỉ là một dòng hoặc một khoản phát sinh rải rác trong các chứng từ đang vận hành của người khác (order, hóa đơn, yêu cầu decor), người duyệt có màn hàng chờ riêng gom từ mọi chứng từ đó: hủy món sau chế biến (F1.2.3), giảm giá ngoài chương trình (F1.5.4), phụ kiện decor ngoài bảng giá (F1.1.6). Biên bản kiểm kê lập theo đợt, nên chênh lệch được duyệt từng dòng ngay trên biên bản (F1.4.10), người duyệt lọc các dòng chờ mình theo ngưỡng (QT-KH-04). |
| Tách theo thiết bị | Màn hình chạy trên thiết bị khác nhau là lá khác nhau dù cùng dữ liệu: app phục vụ trên máy tính bảng, màn hình bếp và bar cố định, máy quầy thu ngân, máy chấm công, web của quán cho khách trên điện thoại. |
| Tài khoản theo người và theo máy | Vai trò (QT-NV-01) quyết định ai được làm gì; tài khoản quyết định đăng nhập ở đâu. Chủ quán, quản lý ca và từng nhân viên có **tài khoản cá nhân**. Máy đặt sẵn tại quán (thu ngân, phục vụ, bếp, quầy bar, kho) dùng **tài khoản máy**, nhân viên trong ca dùng chung và chọn **người trực máy** khi nhận máy; mọi thao tác ghi theo người trực (QT-NV-07). Bếp trưởng làm các việc quản lý bếp (đề xuất thời gian chuẩn, lập định mức, tình trạng bán của món, hủy hàng tươi cuối ngày, báo cáo ra món) bằng tài khoản cá nhân, còn khi đứng bếp thì trực máy bếp như các đầu bếp khác (QT-NV-01). Tài khoản cá nhân của nhân viên mở trang lịch ca, công và lỗi của mình (QT-NV-08). Bảng tài khoản và form ở đầu mục 3. *(Đề xuất)* |
| Xử lý tự động không thành lá | Các bước hệ thống tự làm, không có form (giữ tồn, trừ kho khi thanh toán, nhả bàn quá hạn, khóa lô hết hạn…), được ghi ở mục 4 cùng form kích hoạt. |
| Danh mục theo nghiệp vụ | Danh mục dùng chung (khu vực, bàn, ca, phương thức thanh toán, tham số) ở F1.0. Danh mục gắn với một nghiệp vụ nằm ở nhánh nghiệp vụ đó: món ở F1.3, nguyên liệu ở F1.4, gói decor ở F1.1, chương trình giảm giá ở F1.5, chính sách điểm và mẫu voucher ở F1.8. |

**Loại form** dùng trong các bảng:

| Loại | Ý nghĩa |
| --- | --- |
| Danh mục | Form một bảng: thêm, sửa, ngừng dùng một mục danh mục hoặc tham số. |
| Danh mục MD | Danh mục dạng Master-Detail, ví dụ món – định mức nguyên liệu. |
| Chứng từ | Phiếu một phần, có số phiếu, trạng thái và người lập. |
| Chứng từ MD | Phiếu dạng Master-Detail (đầu phiếu – các dòng), ví dụ phiếu nhập – dòng nhập theo lô. |
| Thao tác | Màn hình làm việc trên dữ liệu đã có, đổi trạng thái theo quy tắc: sơ đồ bàn, màn hình bếp, chấm công. |
| Duyệt | Hàng chờ duyệt các dòng hoặc khoản do người khác đề nghị. |
| Tra cứu | Xem, lọc dữ liệu hiện tại để làm việc, không chỉnh sửa. |
| Báo cáo | Tổng hợp theo kỳ, có in hoặc xuất Excel. |

## 2. Sơ đồ tổng quát

```mermaid
flowchart TD
    F1["F1 Hệ thống quản lý quán nhậu"]
    F1 --> F10["F1.0 Quản trị hệ thống (Chung, 6 form)"]
    F1 --> F11["F1.1 Quản lý bàn và đặt phòng VIP (TV1, 10 form)"]
    F1 --> F12["F1.2 Gọi món và chế biến (TV1, 5 form)"]
    F1 --> F13["F1.3 Thực đơn (TV1, 5 form)"]
    F1 --> F14["F1.4 Kho (TV1, 15 form)"]
    F1 --> F15["F1.5 Hóa đơn và thanh toán (TV2, 11 form)"]
    F1 --> F16["F1.6 Nhân viên (TV2, 10 form)"]
    F1 --> F17["F1.7 Báo cáo (TV2, 6 form)"]
    F1 --> F18["F1.8 Khách hàng thân thiết (TV2, 10 form)"]
```

## 3. Phân rã từng nhánh

Cột **Người dùng** ghi vai trò theo QT-NV-01 và vai trong ca theo QT-NV-06. Form nghiệp vụ của vai trò (xếp bàn, gọi món, thu tiền, nhập kho, kiểm kê…) chỉ cho thao tác khi người dùng, hoặc người trực máy nếu dùng tài khoản máy, có ca đang hiệu lực và đã chấm công vào, hoặc có tên trong danh sách đóng quán với đúng việc được giao (QT-NV-04); chủ quán không bị giới hạn ca. Đăng nhập (F1.0.1), chấm công (F1.6.6), đăng ký ca (F1.6.10), xin đổi ca (F1.6.5) và trang lịch ca, công của mình (F1.6.8) không kiểm tra ca. Khách đặt bàn (F1.8.4) và gọi món qua QR (F1.8.5) không cần tài khoản; tài khoản thành viên (F1.8.1–F1.8.3) chỉ dành cho khách muốn tích điểm (QT-KQ-01).

**Tài khoản và form** *(đề xuất, QT-NV-01, 07, 08, QT-KQ-01)*. Mỗi tài khoản chỉ thấy các form trong cột phải; menu của hệ thống lọc theo bảng này.

| Loại | Tài khoản | Ai dùng | Form |
| --- | --- | --- | --- |
| Cá nhân | Chủ quán | Chủ quán | F1.0.2–F1.0.6, F1.1.6, F1.1.9, F1.1.10, F1.3.1–F1.3.4, F1.4.10 (duyệt), F1.5.4 (trên 20%), F1.5.6 (quá ngày kinh doanh), F1.5.10, F1.5.11, F1.6.1, F1.6.2 (duyệt, công bố), F1.6.5, F1.6.9, F1.7.1–F1.7.6, F1.8.6–F1.8.10 |
| Cá nhân | Quản lý ca | Hai quản lý ca | F1.1.1 (phòng VIP), F1.1.3–F1.1.5, F1.1.7, F1.2.3, F1.2.5, F1.3.1, F1.3.2, F1.3.5, F1.4.6–F1.4.11, F1.4.13, F1.5.4, F1.5.5, F1.5.6, F1.5.8, F1.5.9 (xác nhận), F1.6.2–F1.6.5, F1.6.7–F1.6.10, F1.7.1, F1.7.2, F1.7.5, F1.7.6, F1.8.6 |
| Cá nhân | Bếp trưởng | Bếp trưởng | F1.3.2 (đề xuất thời gian chuẩn), F1.3.4 (lập định mức), F1.3.5, F1.4.3, F1.4.8, F1.7.5; cùng các form của nhân viên ở dòng dưới |
| Cá nhân | Nhân viên | Mỗi nhân viên một tài khoản | F1.6.5 (đề nghị), F1.6.8, F1.6.10; chấm công F1.6.6 bằng tài khoản này |
| Máy | Máy thu ngân | Thu ngân trực quầy | F1.1.1–F1.1.4, F1.5.1–F1.5.3, F1.5.5–F1.5.9 |
| Máy | Máy phục vụ | Phục vụ trực khu vực (máy tính bảng) | F1.1.8, F1.2.1, F1.2.2 |
| Máy | Máy bếp | Bếp (cả bếp trưởng khi đứng bếp) | F1.2.4 (trạm bếp), F1.4.3, F1.4.4 (xác nhận nhận hàng) |
| Máy | Máy quầy bar | Pha chế | F1.2.4 (trạm bar), F1.4.3, F1.4.4 (xác nhận nhận hàng), F1.4.10 (nhập số đếm), F1.4.13 |
| Máy | Máy kho | Thủ kho | F1.4.1–F1.4.7, F1.4.10–F1.4.15, F1.7.3, F1.7.5 (phần món bị chặn) |
| Máy | Máy chấm công | Mọi nhân viên, chấm bằng tài khoản cá nhân | F1.6.6 |
| Khách | Không cần tài khoản | Khách đặt bàn, khách ngồi tại bàn | F1.8.4, F1.8.5 |
| Khách | Thành viên | Khách muốn tích điểm | F1.8.1–F1.8.3; đặt bàn F1.8.4 được điền sẵn thông tin |

Người trực máy chỉ chọn được trong số nhân viên có lịch ca cùng vị trí trong ngày; quyền theo vai trong ca (ví dụ xếp bàn thường chỉ cho thu ngân phụ trách bàn, QT-BG-01) xét theo người trực.

### 3.1. F1.0 Quản trị hệ thống (Chung)

```mermaid
flowchart LR
    F10["F1.0 Quản trị hệ thống"]
    F10 --> F101["F1.0.1 Đăng nhập, đổi mật khẩu và người trực máy"]
    F10 --> F102["F1.0.2 Tài khoản và phân quyền"]
    F10 --> F103["F1.0.3 Khu vực và bàn"]
    F10 --> F104["F1.0.4 Ca làm việc và định biên"]
    F10 --> F105["F1.0.5 Phương thức thanh toán"]
    F10 --> F106["F1.0.6 Tham số hệ thống"]
```

| Mã | Form | Loại | Người dùng | Nội dung chính trên form | Quy tắc, yêu cầu |
| --- | --- | --- | --- | --- | --- |
| F1.0.1 | Đăng nhập, đổi mật khẩu và người trực máy | Thao tác | Mọi nhân viên | Hai cách đăng nhập: tài khoản cá nhân (tên đăng nhập, mật khẩu) hoặc tài khoản máy của quán (máy, mật khẩu máy, chọn người trực máy theo lịch ca hôm nay). Đổi mật khẩu tài khoản cá nhân. Đổi người trực khi giao ca bằng mã PIN cá nhân, khóa máy. Tự khóa màn hình sau 15 phút không thao tác trên máy dùng chung (trừ màn hình bếp và bar). | QT-NV-07, NFR-02, YC-NV-07 |
| F1.0.2 | Tài khoản và phân quyền | Danh mục MD | Chủ quán | Hai danh sách. Tài khoản cá nhân gắn hồ sơ nhân viên: loại (nhân viên, quản lý ca, chủ quán), mã PIN trực máy, khóa từ ngày nghỉ việc. Tài khoản máy của quán – các thiết bị được gắn, chức năng của máy, vị trí được nhận máy, thời gian tự khóa, mật khẩu máy. | QT-NV-01, 07, YC-NV-01, 07 |
| F1.0.3 | Khu vực và bàn | Danh mục MD | Chủ quán | Khu vực (tầng 1, sân, tầng 2) – các bàn: mã bàn, số chỗ tiêu chuẩn, bàn liền kề ghép được, mã QR cố định của bàn (in để dán tại bàn) cho khách gọi món. | NV01 §5, QT-KQ-08 |
| F1.0.4 | Ca làm việc và định biên | Danh mục MD | Chủ quán | Ca (A, B, ca kho, ca bếp trưởng), giờ bắt đầu, giờ kết thúc – định biên tối thiểu theo vị trí. | QT-NV-02, QT-NV-04 |
| F1.0.5 | Phương thức thanh toán | Danh mục | Chủ quán | Tiền mặt, chuyển khoản, thẻ, ví điện tử; tài khoản nhận chuyển khoản để sinh QR. | QT-HD-04 |
| F1.0.6 | Tham số hệ thống | Danh mục | Chủ quán | Giờ mở cửa, giờ đóng bếp, mốc ngày kinh doanh, thời gian giữ bàn, ngưỡng duyệt giảm giá, ngưỡng chênh lệch kiểm kê, ngưỡng chênh lệch chốt ca, giờ khóa danh sách đóng quán. | NFR-07 |

### 3.2. F1.1 Quản lý bàn và đặt phòng VIP (TV1)

```mermaid
flowchart LR
    F11["F1.1 Quản lý bàn và đặt phòng VIP"]
    F11 --> F111["F1.1.1 Sơ đồ bàn và xếp bàn"]
    F11 --> F112["F1.1.2 Phiếu đặt bàn và danh sách chờ"]
    F11 --> F113["F1.1.3 Chuyển và gộp bàn"]
    F11 --> F114["F1.1.4 Tách bàn"]
    F11 --> F115["F1.1.5 Phiếu đặt phòng VIP và yêu cầu decor"]
    F11 --> F116["F1.1.6 Duyệt phụ kiện decor ngoài bảng giá"]
    F11 --> F117["F1.1.7 Lịch decor và giao việc decor"]
    F11 --> F118["F1.1.8 Thực hiện việc decor"]
    F11 --> F119["F1.1.9 Gói decor và danh mục vật tư"]
    F11 --> F1110["F1.1.10 Bảng giá phụ kiện decor"]
```

| Mã | Form | Loại | Người dùng | Nội dung chính trên form | Quy tắc, yêu cầu |
| --- | --- | --- | --- | --- | --- |
| F1.1.1 | Sơ đồ bàn và xếp bàn | Thao tác | Thu ngân phụ trách bàn (bàn thường), quản lý ca (phòng VIP) | Sơ đồ theo khu vực, màu theo trạng thái, đếm bàn trống theo số chỗ, lọc bàn hợp số khách, xếp khách một chạm và mở order, ghép hai bàn liền kề ghép được (theo F1.0.3) khi nhóm khách đông hơn số chỗ của một bàn, cảnh báo bàn có đặt trước trong 60 phút. Yêu cầu phòng VIP chuyển cho quản lý ca. | QT-BG-01, 02, YC-BG-01 |
| F1.1.2 | Phiếu đặt bàn và danh sách chờ | Chứng từ | Thu ngân phụ trách bàn | Đặt bàn thường cho khách gọi điện, Zalo hoặc đến quầy: giờ hẹn, số khách, bàn giữ; hủy đặt; danh sách chờ khi hết bàn; chặn đặt trùng bàn trong khung 2 giờ. Yêu cầu đặt bàn online `Chờ xác nhận` hiện trong cùng danh sách để chọn bàn hoặc từ chối. Yêu cầu phòng VIP từ app xác nhận trên F1.1.5. | QT-BG-02, QT-KQ-07, YC-BG-02, 12 |
| F1.1.3 | Chuyển và gộp bàn | Thao tác | Người có quyền xếp loại bàn đó; quản lý ca khi chuyển giữa bàn thường và phòng VIP | Chọn bàn nguồn, bàn đích `Trống` (chuyển) hoặc bàn đang phục vụ (gộp, chọn khách dồn sang hay kê chung hai bàn liền kề), xác nhận một lần. | QT-BG-05, YC-BG-08 |
| F1.1.4 | Tách bàn | Thao tác | Người có quyền xếp loại bàn đó; có phòng VIP thì quản lý ca | Chọn bàn đích `Trống`, chọn dòng order hoặc một phần số lượng của dòng để chuyển, kiểm tra order nguồn còn ít nhất một dòng. | QT-BG-13, YC-BG-08 |
| F1.1.5 | Phiếu đặt phòng VIP và yêu cầu decor | Chứng từ MD | Quản lý ca | Đặt phòng P01–P04 (giờ hẹn, số khách) kèm yêu cầu decor tùy chọn: gói, chữ, màu, ghi chú – các phụ kiện đã chọn. Tự tính phí decor, tiền cọc 50%, hạn cọc, kiểm tra thời gian đặt trước tối thiểu của gói, chặn đặt trùng phòng từ giờ bắt đầu chuẩn bị decor đến giờ hẹn + 2 giờ, lưu lịch sử thay đổi. Đổi giờ hẹn, đổi gói mà giữ cọc. Ghi nhận khách hủy hoặc quán hủy. Xác nhận `Không đến` cho đặt phòng có cọc đã quá giờ hẹn + 60 phút, sau khi liên hệ khách. Xác nhận yêu cầu phòng VIP gửi từ app và hoàn thiện yêu cầu decor. | QT-BG-02, 10, 11, QT-KQ-07, YC-BG-10 |
| F1.1.6 | Duyệt phụ kiện decor ngoài bảng giá | Duyệt | Chủ quán | Hàng chờ các phụ kiện ngoài bảng giá trên yêu cầu decor: nhập giá, duyệt hoặc từ chối. Yêu cầu decor chỉ xác nhận được khi không còn dòng chờ duyệt. | QT-BG-10, QT-NV-01 |
| F1.1.7 | Lịch decor và giao việc decor | Thao tác | Quản lý ca | Lịch decor theo ngày, giao việc cho phục vụ, theo dõi tiến độ, báo đỏ khi chưa xong trước giờ khách đến 30 phút, xác nhận `Hoàn tất` theo danh sách hạng mục và ảnh. | QT-BG-12, YC-BG-11 |
| F1.1.8 | Thực hiện việc decor | Thao tác | Phục vụ (app) | Việc decor được giao: đánh dấu bắt đầu, đánh dấu từng hạng mục, tải ảnh phòng. | QT-BG-12, YC-BG-11 |
| F1.1.9 | Gói decor và danh mục vật tư | Danh mục MD | Chủ quán | Gói Cơ bản, Sinh nhật, Sự kiện: giá, thời gian đặt trước tối thiểu, thời gian chuẩn bị – danh mục vật tư tiêu hao mỗi lần dùng. | QT-BG-10, QT-KH-12 |
| F1.1.10 | Bảng giá phụ kiện decor | Danh mục | Chủ quán | Phụ kiện thêm, đơn giá, vật tư kho tương ứng (nếu có). | QT-BG-10 |

### 3.3. F1.2 Gọi món và chế biến (TV1)

```mermaid
flowchart LR
    F12["F1.2 Gọi món và chế biến"]
    F12 --> F121["F1.2.1 Bàn trong khu vực"]
    F12 --> F122["F1.2.2 Order của bàn"]
    F12 --> F123["F1.2.3 Duyệt hủy món sau chế biến"]
    F12 --> F124["F1.2.4 Màn hình chế biến bếp và bar"]
    F12 --> F125["F1.2.5 Theo dõi ra món trong ca"]
```

| Mã | Form | Loại | Người dùng | Nội dung chính trên form | Quy tắc, yêu cầu |
| --- | --- | --- | --- | --- | --- |
| F1.2.1 | Bàn trong khu vực | Thao tác | Phục vụ (app) | Các bàn thuộc khu vực của mình trong ca, thông báo bàn mới được xếp, món đã xong, dòng gọi qua QR chờ xác nhận và khách bấm gọi thanh toán, yêu cầu thanh toán (bàn sang `Chờ thanh toán`), xác nhận dọn xong (bàn về `Trống`); đóng bàn khi khách đi mà chưa gọi món; báo khách bỏ về không trả tiền. | QT-BG-07, 08, QT-HD-12, YC-BG-06, YC-HD-10 |
| F1.2.2 | Order của bàn | Chứng từ MD | Phục vụ (app) | Order – các dòng order. Chọn món theo nhóm (có nhóm lọc Bán chạy, QT-KQ-09) hoặc tìm kiếm, xem số phần còn bán, ghi chú, gửi nhiều món một lần; hủy dòng `Chờ làm`; đề nghị hủy dòng đã chế biến kèm lý do; báo khách trả món đã bưng ra (làm lại hoặc bỏ khỏi hóa đơn); trả lại đồ uống chưa mở; xác nhận hoặc từ chối các dòng khách gọi qua QR đang `Chờ xác nhận`; xác nhận `Đã phục vụ` cho dòng `Đã xong` khi bưng món ra (mở từ thông báo món đã xong trên F1.2.1). Không hiện giá vốn. | QT-BG-03, 04, 06, 07, 14, QT-KQ-08, 09, YC-BG-03, 04, 07, 09, 12, NV01 §4.3 |
| F1.2.3 | Duyệt hủy món sau chế biến | Duyệt | Quản lý ca | Hàng chờ các đề nghị hủy dòng `Đang làm`, `Đã xong`, khách trả món đã bưng ra và khách bỏ về không trả tiền: bàn, món, số lượng hoặc số tiền, lý do, người đề nghị; duyệt hoặc từ chối. | QT-BG-04, 14, QT-HD-12, YC-BG-07, YC-HD-10 |
| F1.2.4 | Màn hình chế biến bếp và bar | Thao tác | Bếp và bar | Phiếu chế biến theo trạm (bếp hoặc bar), xếp theo giờ gọi, hạn ra món, màu vàng và đỏ, chuyển `Đang làm`, `Đã xong` một chạm, dòng đang chờ duyệt hủy hiện tạm dừng, báo hết món (kèm báo phục vụ các bàn đang chờ món) và mở bán lại món mình đã báo hết. Không hiện giá bán. | QT-BG-09, QT-TD-03, YC-BG-05, YC-TD-02 |
| F1.2.5 | Theo dõi ra món trong ca | Tra cứu | Quản lý ca | Các dòng đỏ (quá hạn ra món) và vàng của mọi bàn, dòng gọi qua QR chờ xác nhận quá 5 phút, món đang bị chặn do hết tồn, để điều phối bếp và báo khách. | QT-BG-09, QT-KQ-08 |

### 3.4. F1.3 Thực đơn (TV1)

```mermaid
flowchart LR
    F13["F1.3 Thực đơn"]
    F13 --> F131["F1.3.1 Nhóm món"]
    F13 --> F132["F1.3.2 Món"]
    F13 --> F133["F1.3.3 Phiếu ban hành giá bán"]
    F13 --> F134["F1.3.4 Định mức món"]
    F13 --> F135["F1.3.5 Tình trạng bán của món"]
```

| Mã | Form | Loại | Người dùng | Nội dung chính trên form | Quy tắc, yêu cầu |
| --- | --- | --- | --- | --- | --- |
| F1.3.1 | Nhóm món | Danh mục | Chủ quán; quản lý ca cập nhật theo quyết định của chủ quán | Nhóm món ăn, đồ uống, thứ tự hiện trên app gọi món. | QT-NV-01, YC-TD-01 |
| F1.3.2 | Món | Danh mục | Chủ quán; quản lý ca cập nhật theo quyết định của chủ quán; bếp trưởng đề xuất thời gian chuẩn | Tên món, nhóm, đơn vị bán, trạm chế biến (bếp hoặc bar), thời gian chế biến chuẩn, ngừng kinh doanh (ẩn, không xóa), ẩn khỏi danh sách món bán chạy hiển thị (chỉ chủ quán). Bếp trưởng gửi đề xuất thời gian chuẩn kèm lý do, rút lại được khi còn chờ; chủ quán duyệt hoặc từ chối ngay trên form món. | QT-TD-03, QT-BG-09, QT-BC-06, YC-TD-01 |
| F1.3.3 | Phiếu ban hành giá bán | Chứng từ MD | Chủ quán | Phiếu ban hành (ngày giờ hiệu lực, lý do) – các dòng món và giá mới. Không sửa giá cũ. | QT-TD-01, YC-TD-01 |
| F1.3.4 | Định mức món | Danh mục MD | Bếp trưởng lập, chủ quán duyệt | Món – các nguyên liệu và lượng dùng cho một đơn vị món. Định mức mới có hiệu lực sau khi duyệt. | QT-TD-02, YC-TD-01 |
| F1.3.5 | Tình trạng bán của món | Thao tác | Quản lý ca, bếp trưởng | Danh sách món `Đang bán`, `Tạm ngưng` kèm số phần còn bán và lý do tạm ngưng (hết tồn, bếp báo hết, lô hết hạn, quản lý ca tạm ngưng); quản lý ca tạm ngưng món trong ca có lý do; mở bán lại món do bếp báo hết hoặc do quản lý ca tạm ngưng; in thực đơn đang bán (nhóm, món, giá hiện hành). | QT-TD-03, QT-KH-06, YC-TD-02, YC-KH-06 |

### 3.5. F1.4 Kho (TV1)

```mermaid
flowchart LR
    F14["F1.4 Kho"]
    F14 --> F141["F1.4.1 Nguyên liệu và vật tư"]
    F14 --> F142["F1.4.2 Nhà cung cấp"]
    F14 --> F143["F1.4.3 Phiếu đề nghị nhập hàng"]
    F14 --> F144["F1.4.4 Phiếu nhập kho"]
    F14 --> F145["F1.4.5 Phiếu trả nhà cung cấp"]
    F14 --> F146["F1.4.6 Phiếu xuất hủy hàng hỏng"]
    F14 --> F147["F1.4.7 Phiếu hủy lô hết hạn"]
    F14 --> F148["F1.4.8 Phiếu hủy hàng tươi cuối ngày"]
    F14 --> F149["F1.4.9 Phiếu xuất vật tư decor"]
    F14 --> F1410["F1.4.10 Biên bản kiểm kê"]
    F14 --> F1411["F1.4.11 Tồn kho hiện tại"]
    F14 --> F1412["F1.4.12 Thẻ kho"]
    F14 --> F1413["F1.4.13 Lô cận hạn và hết hạn"]
    F14 --> F1414["F1.4.14 Hủy hàng tươi và giờ hết tồn"]
    F14 --> F1415["F1.4.15 Phiếu điều chỉnh kho"]
```

| Mã | Form | Loại | Người dùng | Nội dung chính trên form | Quy tắc, yêu cầu |
| --- | --- | --- | --- | --- | --- |
| F1.4.1 | Nguyên liệu và vật tư | Danh mục | Thủ kho | Tên, loại (`Tươi trong ngày`, `Có hạn sử dụng`, `Vật tư`), đơn vị và quy đổi, mức tồn tối thiểu, ngưỡng cảnh báo cận hạn. | QT-KH-05, 07, 09, YC-KH-01, 07 |
| F1.4.2 | Nhà cung cấp | Danh mục | Thủ kho | Tên, liên hệ, mặt hàng cung cấp. | YC-KH-01 |
| F1.4.3 | Phiếu đề nghị nhập hàng | Chứng từ MD | Bếp và bar, thủ kho | Đề nghị – các nguyên liệu và lượng cần, ngày cần hàng. Thủ kho dùng làm căn cứ đặt hàng. | README §5.3 |
| F1.4.4 | Phiếu nhập kho | Chứng từ MD | Thủ kho lập; bếp, bar xác nhận phần hàng đã nhập trong ngày | Phiếu theo nhà cung cấp, ngày – dòng nhập: số lượng, đơn giá, mã lô và hạn sử dụng (bắt buộc với hàng có hạn sử dụng). Hàng không đạt trả ngay, ghi lượng trả và lý do; lượng trả hết không cần lô/hạn và không chờ bếp/bar nhận. Báo thiếu/hỏng sau nhập có hướng dẫn mở phiếu điều chỉnh F1.4.15 hoặc trả nhà cung cấp F1.4.5. | QT-KH-01, 02, 07, YC-KH-02, 07 |
| F1.4.5 | Phiếu trả nhà cung cấp | Chứng từ MD | Thủ kho | Phiếu trả – dòng trả theo lô, lý do. Trừ lô theo hết hạn trước, xuất trước. | QT-KH-02, 08, YC-KH-02 |
| F1.4.6 | Phiếu xuất hủy hàng hỏng | Chứng từ MD | Thủ kho lập, quản lý ca xác nhận | Phiếu hủy hàng hỏng, đổ vỡ phát sinh trong ngày (ví dụ chai bia vỡ) – dòng nguyên liệu, lượng, lý do. Không cho hủy làm tồn sổ sách nhỏ hơn lượng đang giữ. | QT-KH-03, YC-KH-02 |
| F1.4.7 | Phiếu hủy lô hết hạn | Chứng từ MD | Thủ kho lập, quản lý ca xác nhận | Phiếu hủy – các lô đã chuyển `Hết hạn`, lượng hủy, giá trị hủy. | QT-KH-10, YC-KH-08 |
| F1.4.8 | Phiếu hủy hàng tươi cuối ngày | Chứng từ MD | Bếp trưởng (danh sách đóng quán) lập, quản lý ca B xác nhận | Phiếu hủy – các nguyên liệu tươi: lượng hủy theo sổ sách (tồn sổ sách − đang giữ), số cân thực tế, phần lệch chuyển thành chênh lệch kiểm kê. | QT-KH-11, YC-KH-09 |
| F1.4.9 | Phiếu xuất vật tư decor | Chứng từ MD | Hệ thống lập, quản lý ca xác nhận | Phiếu xuất gắn việc decor – các vật tư theo danh mục của gói và phụ kiện, số thực xuất, xuất thêm ngoài danh mục kèm lý do. | QT-KH-12, YC-KH-10 |
| F1.4.10 | Biên bản kiểm kê | Chứng từ MD | Thủ kho, pha chế và quản lý ca B (danh sách đóng quán) nhập; quản lý ca hoặc chủ quán duyệt | Biên bản (ngày, phạm vi) – dòng kiểm kê theo nguyên liệu và lô: số thực tế, tồn sổ sách hiện sau khi nhập số, lượng đang giữ đã ra món, chênh lệch, lý do, người đếm, người duyệt từng dòng theo ngưỡng. Người duyệt lọc các dòng đang chờ mình duyệt; không duyệt dòng do chính mình nhập số đếm. | QT-KH-04, 08, YC-KH-04 |
| F1.4.11 | Tồn kho hiện tại | Tra cứu | Thủ kho, quản lý ca | Tồn sổ sách, lượng đang giữ, tồn khả dụng theo nguyên liệu và lô; cảnh báo dưới mức tối thiểu; cảnh báo thiếu vật tư cho các tiệc decor đã xác nhận. | QT-KH-05, 06, 12, YC-KH-06, 10 |
| F1.4.12 | Thẻ kho | Báo cáo | Thủ kho | Nhập, xuất, tồn theo một nguyên liệu và khoảng thời gian, từng chứng từ phát sinh, xuất Excel. | YC-KH-05 |
| F1.4.13 | Lô cận hạn và hết hạn | Tra cứu | Thủ kho, quản lý ca, pha chế | Danh sách lô `Cận hạn` và `Hết hạn` cập nhật hằng ngày, số ngày còn lại, lượng còn. | QT-KH-09, 10, YC-KH-08 |
| F1.4.14 | Hủy hàng tươi và giờ hết tồn | Báo cáo | Thủ kho | Lượng hủy cuối ngày và giờ hết tồn khả dụng theo nguyên liệu tươi và theo ngày, để chỉnh lượng nhập. | QT-KH-05, 11, YC-KH-09 |
| F1.4.15 | Phiếu điều chỉnh kho | Chứng từ MD | Thủ kho | Phiếu điều chỉnh (chứng từ gốc bị ghi sai: phiếu nhập, phiếu trả nhà cung cấp hoặc phiếu hủy; lý do) – dòng điều chỉnh: nguyên liệu, lô, số lượng hoặc đơn giá chênh so với chứng từ gốc. Không sửa, không xóa chứng từ gốc. Phiếu điều chỉnh tồn sinh từ chênh lệch kiểm kê đã duyệt (F1.4.10) cũng xem tại đây. | QT-KH-01, 04, YC-KH-02 |

### 3.6. F1.5 Hóa đơn và thanh toán (TV2)

```mermaid
flowchart LR
    F15["F1.5 Hóa đơn và thanh toán"]
    F15 --> F151["F1.5.1 Hóa đơn bàn"]
    F15 --> F152["F1.5.2 Tách hóa đơn"]
    F15 --> F153["F1.5.3 Thanh toán hóa đơn"]
    F15 --> F154["F1.5.4 Duyệt giảm giá ngoài chương trình"]
    F15 --> F155["F1.5.5 Tra cứu và in lại hóa đơn"]
    F15 --> F156["F1.5.6 Phiếu hoàn tiền"]
    F15 --> F157["F1.5.7 Phiếu thu cọc decor"]
    F15 --> F158["F1.5.8 Phiếu hoàn cọc decor"]
    F15 --> F159["F1.5.9 Phiếu chốt ca thu ngân"]
    F15 --> F1510["F1.5.10 Chương trình giảm giá"]
    F15 --> F1511["F1.5.11 Phụ thu và ngày lễ"]
```

| Mã | Form | Loại | Người dùng | Nội dung chính trên form | Quy tắc, yêu cầu |
| --- | --- | --- | --- | --- | --- |
| F1.5.1 | Hóa đơn bàn | Chứng từ MD | Thu ngân thanh toán | Danh sách bàn `Chờ thanh toán`, kèm cảnh báo món chưa ra (tên, lượng, trạng thái), không chặn lập hóa đơn; hóa đơn – dòng hóa đơn lấy từ order. Gắn tài khoản khách bằng quét QR thành viên hoặc số điện thoại, tạo nhanh tài khoản; hiện hạng, điểm, voucher dùng được. Tự áp chương trình giảm giá hoặc voucher (không cộng dồn), phụ thu, dòng phí decor và trừ cọc; làm tròn; in hóa đơn tạm 80 mm để khách kiểm tra; đề nghị giảm giá ngoài chương trình. Không thêm, bớt món. | QT-HD-01, 02, 03, 08, 09, QT-KQ-01, 02, 06, YC-HD-01, 02, 08, YC-KQ-03 |
| F1.5.2 | Tách hóa đơn | Thao tác | Thu ngân thanh toán | Chia dòng order hoặc số lượng của dòng vào nhiều hóa đơn, xem phân bổ giảm giá, phụ thu và hóa đơn nhận phí decor. | QT-HD-10, YC-HD-04 |
| F1.5.3 | Thanh toán hóa đơn | Chứng từ MD | Thu ngân thanh toán | Hóa đơn – các khoản thanh toán: phương thức, số tiền, tiền khách đưa và tiền thừa, mã giao dịch, QR chuyển khoản theo số hóa đơn. Xác nhận khi tổng khoản bằng tổng phải trả; in hóa đơn thanh toán khổ 80 mm. | QT-HD-04, 06, YC-HD-03, 05 |
| F1.5.4 | Duyệt giảm giá ngoài chương trình | Duyệt | Quản lý ca (đến 20%), chủ quán (trên 20%) | Hàng chờ đề nghị giảm giá: hóa đơn, mức giảm, lý do, người đề nghị; duyệt hoặc từ chối. | QT-HD-02, QT-NV-01, YC-HD-02 |
| F1.5.5 | Tra cứu và in lại hóa đơn | Tra cứu | Thu ngân, quản lý ca | Tìm hóa đơn theo số, bàn, ngày kinh doanh, ca; xem chi tiết và khoản thanh toán; in lại; mở phiếu hoàn tiền từ hóa đơn gốc. | QT-HD-05 |
| F1.5.6 | Phiếu hoàn tiền | Chứng từ MD | Thu ngân lập và chi tiền; quản lý ca duyệt, chủ quán nếu quá ngày kinh doanh | Phiếu hoàn tham chiếu hóa đơn gốc – các dòng hoàn (món, số lượng, số tiền, món đã phục vụ hay chưa), lý do, phương thức hoàn. Duyệt xong mới chi tiền, nhập mã giao dịch lúc chi. | QT-HD-05, 06, YC-HD-06 |
| F1.5.7 | Phiếu thu cọc decor | Chứng từ | Thu ngân thanh toán | Phiếu thu gắn đặt phòng VIP: số tiền cọc, phương thức, mã giao dịch, hạn cọc. | QT-BG-11, QT-HD-09, YC-HD-09 |
| F1.5.8 | Phiếu hoàn cọc decor | Chứng từ | Thu ngân thanh toán lập, quản lý ca duyệt | Phiếu hoàn tham chiếu phiếu thu cọc, giờ khách hủy, kết quả kiểm tra điều kiện hoàn 24 giờ, phương thức hoàn. | QT-BG-11, QT-HD-11, YC-HD-09 |
| F1.5.9 | Phiếu chốt ca thu ngân | Chứng từ MD | Thu ngân lập, quản lý ca xác nhận | Phiếu chốt ca – tổng theo từng phương thức (hệ thống tính, gồm cọc thu và hoàn), tiền đầu ca, số đếm tiền mặt, chênh lệch và lý do. Đầu ca quản lý ca giao tiền, thu ngân xác nhận trên cùng form; lúc chốt chỉ hiện, không sửa. | QT-HD-07, YC-HD-07 |
| F1.5.10 | Chương trình giảm giá | Danh mục | Chủ quán | Điều kiện, mức giảm, phạm vi món, thời gian hiệu lực. | QT-HD-02 |
| F1.5.11 | Phụ thu và ngày lễ | Danh mục | Chủ quán | Phụ thu phòng riêng, danh sách ngày lễ và mức phụ thu. | QT-HD-03 |

### 3.7. F1.6 Nhân viên (TV2)

```mermaid
flowchart LR
    F16["F1.6 Nhân viên"]
    F16 --> F161["F1.6.1 Hồ sơ nhân viên"]
    F16 --> F162["F1.6.2 Lịch ca tuần"]
    F16 --> F163["F1.6.3 Điều chuyển vai và khu vực trong ca"]
    F16 --> F164["F1.6.4 Danh sách đóng quán"]
    F16 --> F165["F1.6.5 Phiếu đổi ca"]
    F16 --> F166["F1.6.6 Chấm công"]
    F16 --> F167["F1.6.7 Bổ sung chấm công và xác nhận làm thêm"]
    F16 --> F168["F1.6.8 Lịch ca và công của tôi"]
    F16 --> F169["F1.6.9 Bảng công tháng"]
    F16 --> F1610["F1.6.10 Đăng ký ca mong muốn"]
```

| Mã | Form | Loại | Người dùng | Nội dung chính trên form | Quy tắc, yêu cầu |
| --- | --- | --- | --- | --- | --- |
| F1.6.1 | Hồ sơ nhân viên | Danh mục | Chủ quán | Họ tên, vị trí, hình thức (chính thức, bán thời gian), ngày vào làm, ngày nghỉ việc, liên hệ, số CCCD (chỉ chủ quán xem). | QT-NV-01, YC-NV-01 |
| F1.6.2 | Lịch ca tuần | Chứng từ MD | Quản lý ca lập, chủ quán duyệt và công bố | Lịch tuần – dòng phân ca: ngày, ca, nhân viên, vị trí, vai trong ca của thu ngân, khu vực của phục vụ. Xem các ca nhân viên đã đăng ký (F1.6.10) khi xếp. Cảnh báo thiếu định biên và trùng ca. | QT-NV-02, 06, YC-NV-02 |
| F1.6.3 | Điều chuyển vai và khu vực trong ca | Thao tác | Quản lý ca | Đổi vai của thu ngân hoặc khu vực của phục vụ trong ca đang diễn ra, ghi giờ và lý do. | QT-NV-06, YC-NV-06 |
| F1.6.4 | Danh sách đóng quán | Chứng từ MD | Quản lý ca B | Ngày kinh doanh – các nhân viên ở lại và việc được giao (thanh toán bàn cuối, phục vụ bàn cuối, chốt ca, kiểm kê, hủy hàng tươi), giờ xong việc. | QT-NV-04, YC-NV-06 |
| F1.6.5 | Phiếu đổi ca | Chứng từ | Nhân viên đề nghị, quản lý ca duyệt; quản lý ca hoặc chủ quán xếp người thay | Ca xin đổi, người nhận cùng vị trí, kiểm tra trùng ca, lý do. Có người báo nghỉ thì quản lý ca chọn ca đó, chọn người thay, ghi lý do và xếp luôn. | QT-NV-05, YC-NV-04 |
| F1.6.6 | Chấm công | Thao tác | Mọi nhân viên (máy chấm công tại quầy) | Chấm vào, chấm ra bằng tài khoản cá nhân theo giờ hệ thống, tự ghi `Đi muộn`. | QT-NV-03, YC-NV-03 |
| F1.6.7 | Bổ sung chấm công và xác nhận làm thêm | Thao tác | Quản lý ca | Bổ sung giờ vào, ra khi nhân viên quên chấm, có lý do; xác nhận giờ làm thêm sau ca. | QT-NV-03, YC-NV-03 |
| F1.6.8 | Lịch ca và công của tôi | Tra cứu | Nhân viên, quản lý ca (tài khoản cá nhân) | Trang cá nhân: ca tiếp theo; lịch ca đã công bố, vai và khu vực của mình; các lần chấm công và giờ công; lỗi đang ghi nhận (đi muộn, về sớm, quên chấm, hủy món sau chế biến do mình đề nghị). | QT-NV-08, YC-NV-02, 03, 08 |
| F1.6.9 | Bảng công tháng | Báo cáo | Quản lý ca, chủ quán | Theo nhân viên và ngày: giờ vào, giờ ra, số giờ, đi muộn, về sớm, bổ sung; tổng giờ công, số ca, số lần đi muộn, giờ làm thêm theo nhân viên trong tháng, xuất Excel. | QT-NV-03, YC-NV-03 |
| F1.6.10 | Đăng ký ca mong muốn | Chứng từ MD | Mọi nhân viên | Phiếu đăng ký cho tuần sau (nhân viên, tuần) – các ca có thể làm: ngày, ca, ghi chú. Gửi trước thứ Năm để quản lý ca lập lịch tuần. | NV04 §2, §4, YC-NV-02 |

### 3.8. F1.7 Báo cáo (TV2)

```mermaid
flowchart LR
    F17["F1.7 Báo cáo"]
    F17 --> F171["F1.7.1 Báo cáo doanh thu"]
    F17 --> F172["F1.7.2 Món bán chạy"]
    F17 --> F173["F1.7.3 Tồn kho tổng hợp và giá trị tồn"]
    F17 --> F174["F1.7.4 Kiểm soát thất thoát"]
    F17 --> F175["F1.7.5 Thời gian ra món và món bị chặn"]
    F17 --> F176["F1.7.6 Chốt báo cáo ngày"]
```

| Mã | Form | Loại | Người dùng | Nội dung chính trên form | Quy tắc, yêu cầu |
| --- | --- | --- | --- | --- | --- |
| F1.7.1 | Báo cáo doanh thu | Báo cáo | Quản lý ca, chủ quán | Doanh thu thuần theo ngày kinh doanh, ca, khu vực, phương thức thanh toán, khoảng thời gian, so sánh kỳ trước. | QT-BC-01, YC-BC-01 |
| F1.7.2 | Món bán chạy | Báo cáo | Quản lý ca, chủ quán | Xếp hạng món theo số lượng và theo doanh thu, lọc theo nhóm món và kỳ; đánh dấu món đang có trong danh sách bán chạy hiển thị cho khách và món chủ quán đã ẩn. | QT-BC-02, 06, YC-BC-02, 07 |
| F1.7.3 | Tồn kho tổng hợp và giá trị tồn | Báo cáo | Chủ quán, thủ kho | Tồn đầu, nhập, xuất bán, xuất hủy, điều chỉnh, tồn cuối, giá trị theo giá vốn bình quân; chênh lệch chờ duyệt hiện riêng; cảnh báo dưới mức tối thiểu; danh sách lô cận hạn và hết hạn. | QT-BC-03, YC-BC-03 |
| F1.7.4 | Kiểm soát thất thoát | Báo cáo | Chủ quán | Hủy món sau chế biến, giảm giá ngoài chương trình, hoàn tiền, chênh lệch kiểm kê, hủy hết hạn, hủy hàng tươi cuối ngày, chênh lệch chốt ca, theo người thực hiện và người duyệt. | YC-BC-04 |
| F1.7.5 | Thời gian ra món và món bị chặn | Báo cáo | Quản lý ca, chủ quán, bếp trưởng; thủ kho (phần món bị chặn) | Thời gian ra món trung bình và số dòng trễ hạn theo món, trạm, khung giờ; số lần gọi bị chặn do hết tồn. | QT-BC-05, YC-BC-06 |
| F1.7.6 | Chốt báo cáo ngày | Thao tác | Quản lý ca B chốt, chủ quán xem | Báo cáo kinh doanh ngày (mẫu 05) tổng hợp sau khi ca B chốt tiền; kiểm tra các việc còn mở; chốt và khóa; xuất Excel hoặc PDF. | QT-BC-04, YC-BC-05 |

### 3.9. F1.8 Khách hàng thân thiết (TV2)

Năm form đầu chạy trên web của quán cho khách, năm form sau dành cho nhân viên. Khách không cần tài khoản để đặt bàn (F1.8.4) hay gọi món qua QR (F1.8.5); ai muốn tích điểm thì đăng ký thành viên bằng số điện thoại và mật khẩu (F1.8.1). Trang chủ và thực đơn công khai trên web chỉ hiện thông tin lấy từ F1.3 và danh sách món bán chạy, không có dữ liệu nhập nên không là lá. Gắn tài khoản và áp voucher khi thanh toán nằm trên form hóa đơn bàn F1.5.1; xác nhận đặt bàn online nằm trên F1.1.2 và F1.1.5; xác nhận dòng gọi qua QR nằm trên F1.2.2.

```mermaid
flowchart LR
    F18["F1.8 Khách hàng thân thiết"]
    F18 --> F181["F1.8.1 Đăng ký và đăng nhập tài khoản khách"]
    F18 --> F182["F1.8.2 Tài khoản của tôi"]
    F18 --> F183["F1.8.3 Ví voucher và đổi điểm"]
    F18 --> F184["F1.8.4 Đặt bàn online"]
    F18 --> F185["F1.8.5 Gọi món qua QR tại bàn"]
    F18 --> F186["F1.8.6 Hồ sơ khách hàng"]
    F18 --> F187["F1.8.7 Chính sách điểm và hạng thành viên"]
    F18 --> F188["F1.8.8 Mẫu voucher"]
    F18 --> F189["F1.8.9 Đợt phát voucher khách quen"]
    F18 --> F1810["F1.8.10 Báo cáo khách hàng thân thiết"]
```

| Mã | Form | Loại | Người dùng | Nội dung chính trên form | Quy tắc, yêu cầu |
| --- | --- | --- | --- | --- | --- |
| F1.8.1 | Đăng ký và đăng nhập tài khoản khách | Thao tác | Khách muốn tích điểm (web) | Đăng ký bằng số điện thoại (xác nhận bằng mã gửi qua SMS), họ tên, ngày sinh, mật khẩu, đồng ý điều khoản; số đã được thu ngân tạo nhanh thì đăng ký xong dùng ngay điểm đã tích; đăng nhập bằng số điện thoại và mật khẩu; quên mật khẩu lấy lại qua SMS; đổi mật khẩu; xóa tài khoản. | QT-KQ-01, YC-KQ-01 |
| F1.8.2 | Tài khoản của tôi | Tra cứu | Thành viên (web) | Hạng, chi tiêu 12 tháng và mức còn thiếu để lên hạng, điểm hiện có và sổ điểm, lịch sử hóa đơn, mã QR thành viên. | QT-KQ-03, 04, YC-KQ-01 |
| F1.8.3 | Ví voucher và đổi điểm | Thao tác | Thành viên (web) | Voucher còn hạn, đã dùng, hết hạn; danh sách mẫu đổi điểm và nút đổi. | QT-KQ-05, YC-KQ-02 |
| F1.8.4 | Đặt bàn online | Chứng từ | Khách, không cần tài khoản; thành viên (web) | Yêu cầu đặt bàn: loại chỗ (bàn thường hoặc phòng VIP), ngày giờ, số khách, khu vực, gói decor nếu là phòng VIP, họ tên và số điện thoại (thành viên đã đăng nhập thì điền sẵn), ghi chú; tra cứu trạng thái và hủy đặt bằng số điện thoại kèm mã xác nhận gửi về số đó (thành viên xem và hủy ngay trong tài khoản). | QT-KQ-07, QT-BG-10, 11, YC-KQ-06 |
| F1.8.5 | Gọi món qua QR tại bàn | Chứng từ MD | Khách tại bàn, không cần tài khoản (quét QR ở bàn) | Order của bàn – các dòng: thực đơn đang bán mở đầu bằng nhóm Bán chạy kèm dòng lý do, bấm vào món xem chi tiết (mô tả, thời gian chế biến trung bình), gửi món, dòng `Chờ xác nhận` tự hủy được, tạm tính, nút gọi thanh toán. | QT-KQ-08, 09, QT-BG-03, YC-KQ-07, 09 |
| F1.8.6 | Hồ sơ khách hàng | Thao tác | Chủ quán, quản lý ca (xem) | Tra cứu khách theo số điện thoại, hạng, chi tiêu, lần ghé gần nhất; sổ điểm và voucher của khách; khóa tài khoản vi phạm. | QT-KQ-01, 04 |
| F1.8.7 | Chính sách điểm và hạng thành viên | Danh mục MD | Chủ quán | Chính sách (tỷ lệ tích điểm, hạn điểm, kỳ xét hạng, ngày hiệu lực) – các hạng và ngưỡng chi tiêu, voucher tặng khi lên hạng. | QT-KQ-03, 04 |
| F1.8.8 | Mẫu voucher | Danh mục | Chủ quán | Loại giảm, mức trần, hóa đơn tối thiểu, phạm vi món, số ngày hiệu lực, nguồn phát (đổi điểm, sinh nhật, lên hạng, đợt phát), số điểm đổi. | QT-KQ-05 |
| F1.8.9 | Đợt phát voucher khách quen | Chứng từ MD | Chủ quán | Đợt phát (mẫu voucher, điều kiện lọc theo hạng, chi tiêu, lần ghé gần nhất) – danh sách khách nhận, bỏ bớt hoặc thêm đích danh từng khách bằng số điện thoại; phát và gửi thông báo trên app. | QT-KQ-05, YC-KQ-05 |
| F1.8.10 | Báo cáo khách hàng thân thiết | Báo cáo | Chủ quán | Thành viên theo hạng, khách quen lâu chưa quay lại, điểm phát và tiêu, voucher phát và dùng, giá trị giảm do voucher, doanh thu từ thành viên. | YC-KQ-08 |

## 4. Xử lý tự động gắn với form

Các xử lý dưới đây không có màn hình riêng nên không phải chức năng lá. Mỗi xử lý chạy khi người dùng xác nhận trên form kích hoạt, hoặc chạy theo giờ.

| Xử lý | Kích hoạt | Quy tắc |
| --- | --- | --- |
| Kiểm tra tồn khả dụng, giữ tồn, chặn dòng thiếu tồn và ghi nhật ký gọi bị chặn | Gửi món trên F1.2.2 | QT-BG-03, QT-KH-06 |
| Sinh phiếu chế biến kèm hạn ra món, đổi màu vàng và đỏ | Gửi món trên F1.2.2, hiện ở F1.2.4 và F1.2.5 | QT-BG-09 |
| Báo phục vụ khu vực khi bàn được xếp và khi dòng chuyển `Đã xong` | Xếp khách trên F1.1.1; `Đã xong` trên F1.2.4; hiện ở F1.2.1 | YC-BG-06 |
| Báo thu ngân phụ trách bàn khi danh sách chờ còn khách và có bàn chuyển `Trống` | Xác nhận dọn xong trên F1.2.1; nhả đặt bàn quá hạn | QT-BG-02, YC-BG-02 |
| Tự tạm ngưng và mở bán lại món theo số phần còn bán | Mọi thay đổi tồn khả dụng: giữ và trả tồn (F1.2.2, F1.8.5), nhập kho (F1.4.4), trả nhà cung cấp (F1.4.5), hủy hàng hỏng (F1.4.6), hủy hàng tươi cuối ngày (F1.4.8), điều chỉnh tồn sau kiểm kê (F1.4.10), phiếu điều chỉnh (F1.4.15), hoàn nhập kho (F1.5.6), khóa lô hết hạn | QT-TD-03, QT-KH-06 |
| Ghi giờ hết tồn khả dụng của hàng tươi trong ngày; báo thủ kho khi hàng có hạn sử dụng hoặc vật tư có tồn sổ sách dưới mức tối thiểu | Cùng các thay đổi tồn ở dòng trên | QT-KH-05 |
| Trả lại tồn giữ | Hủy dòng `Chờ làm`, trả đồ uống hoặc từ chối dòng gọi qua QR trên F1.2.2; khách tự hủy dòng `Chờ xác nhận` trên F1.8.5 | QT-BG-04, 06, QT-KQ-08 |
| Xuất hao hụt theo định mức | Duyệt trên F1.2.3 | QT-BG-04, 14, QT-HD-12, QT-KH-03, YC-KH-03 |
| Báo bếp hoặc bar khi có đề nghị hủy, khi duyệt, từ chối và khi dòng `Chờ làm` bị hủy | F1.2.2, F1.2.3; hiện ở F1.2.4 | QT-BG-04 |
| Báo phục vụ từng khu các bàn đang chờ món vừa hết | `Báo hết` trên F1.2.4; hiện ở F1.2.1 | QT-TD-03, YC-BG-06 |
| Chuyển dòng order, đổi số bàn trên màn hình bếp, hủy hóa đơn tạm, báo phục vụ hai khu và thu ngân thanh toán | Xác nhận trên F1.1.3, F1.1.4 | QT-BG-05, 13 |
| Hủy hóa đơn tạm khi order thay đổi | Gọi thêm, hủy, trả món trên F1.2.2 khi bàn `Chờ thanh toán` | QT-BG-07, QT-HD-01 |
| Giao dịch thanh toán: hóa đơn `Đã thanh toán`, đóng order, xuất bán theo định mức và theo lô hết hạn trước, bàn `Chờ dọn`, phiếu cọc `Đã trừ vào hóa đơn` | Xác nhận trên F1.5.3 | QT-HD-06, 09, QT-KH-03, 08, QT-BG-07, YC-KH-03 |
| Hoàn nhập kho món chưa phục vụ | Duyệt trên F1.5.6 | QT-HD-06 |
| Ghi thời gian chuẩn mới cho món; dòng order đã gửi giữ hạn ra món cũ | Chủ quán duyệt đề xuất của bếp trưởng trên F1.3.2 | QT-BG-09 |
| Tính giá vốn bình quân, mở bán lại món | Lưu phiếu trên F1.4.4; phiếu điều chỉnh đơn giá trên F1.4.15 | QT-KH-01, QT-TD-03 |
| Lập phiếu điều chỉnh tồn | Duyệt dòng chênh lệch trên F1.4.10 | QT-KH-04 |
| Lập phiếu xuất vật tư decor chờ xác nhận | Đánh dấu bắt đầu trên F1.1.8 | QT-KH-12 |
| Kiểm tra tồn vật tư cho ngày tiệc, cảnh báo thủ kho | Yêu cầu decor chuyển `Đã xác nhận` (sau F1.5.7) | QT-KH-12 |
| Tạo việc decor cho ngày tiệc (hạng mục, giờ bắt đầu = giờ phải xong − thời gian chuẩn bị của gói); báo đỏ quản lý ca khi việc chưa `Hoàn tất` lúc 30 phút trước giờ khách đến | Theo giờ, với yêu cầu decor `Đã xác nhận`; hiện ở F1.1.7 | QT-BG-12, YC-BG-11 |
| Nhả đặt bàn quá giờ hẹn + 15 phút; báo quản lý ca với phòng VIP có cọc sau 60 phút | Theo giờ | QT-BG-02 |
| Hủy đặt phòng và yêu cầu decor quá hạn cọc | Theo giờ | QT-BG-11 |
| Chuyển cọc thành doanh thu decor khi hủy muộn hoặc khách không đến | Ghi nhận hủy hoặc xác nhận `Không đến` trên F1.1.5 | QT-HD-09 |
| Đánh dấu lô `Cận hạn`, khóa lô `Hết hạn` | Hằng ngày đầu ngày kinh doanh | QT-KH-09, 10 |
| Kiểm tra ca đang hiệu lực, vai và khu vực trong ca | Form nghiệp vụ của vai trò (phạm vi ở đầu mục 3) | QT-NV-04, 06, QT-BG-08, YC-NV-05 |
| Chuyển ca, vai trong ca và khu vực của người xin (hoặc người nghỉ) sang người nhận trên lịch ca | Duyệt hoặc xếp người thay trên F1.6.5 | QT-NV-05, 06 |
| Báo chủ quán khi chênh lệch chốt ca vượt ngưỡng (50.000 đồng) | Xác nhận trên F1.5.9 | QT-HD-07 |
| Khóa quyền tạm của danh sách đóng quán | Chốt trên F1.7.6 hoặc 02:00 | QT-NV-04 |
| Lập danh sách món bán chạy hiển thị và dòng lý do của từng món; hiện ở F1.8.5 và F1.2.2 | Chốt trên F1.7.6 | QT-BC-06, QT-KQ-09, YC-BC-07 |
| Kiểm tra và giữ tồn dòng gọi qua QR, báo phục vụ khu vực; báo quản lý ca khi chờ quá 5 phút | Gửi món trên F1.8.5 | QT-KQ-08, QT-BG-03 |
| Cộng điểm, voucher `Đã dùng` | Xác nhận trên F1.5.3 (cùng giao dịch thanh toán) | QT-KQ-03, 06, YC-KQ-04 |
| Trừ điểm theo số tiền hoàn | Duyệt trên F1.5.6 | QT-KQ-03, YC-KQ-04 |
| Voucher `Đang dùng` khi in hóa đơn tạm, trả về `Còn hiệu lực` khi hóa đơn tạm bị hủy | F1.5.1 | QT-KQ-06 |
| Xét hạng, phát voucher lên hạng và sinh nhật | Ngày 1 hằng tháng | QT-KQ-04, 05 |
| Hết hạn điểm và voucher | Hằng ngày | QT-KQ-03, 05 |
| Báo khách kết quả xác nhận đặt bàn online (qua số điện thoại đã để lại; thành viên thấy thêm trên F1.8.4) | Xác nhận hoặc từ chối trên F1.1.2, F1.1.5 | QT-KQ-07 |
| Ghi người thao tác là người trực máy trên mọi chứng từ và thao tác lập từ tài khoản máy; kiểm tra người trực có lịch ca cùng vị trí trong ngày | Mọi form mở bằng tài khoản máy; đổi người trực trên F1.0.1 | QT-NV-04, 06, 07, YC-NV-07 |
| Ghi lỗi đi muộn, về sớm, quên chấm, hủy món sau chế biến vào trang của nhân viên | Chấm công F1.6.6, bổ sung F1.6.7, duyệt hủy F1.2.3; hiện ở F1.6.8 | QT-NV-03, 08, YC-NV-08 |

## 5. Tổng hợp

### 5.1. Số form theo nhánh và loại

| Nhánh | Thành viên | Danh mục | Danh mục MD | Chứng từ | Chứng từ MD | Thao tác | Duyệt | Tra cứu | Báo cáo | Tổng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F1.0 Quản trị hệ thống | Chung | 2 | 3 | — | — | 1 | — | — | — | 6 |
| F1.1 Quản lý bàn và đặt phòng VIP | TV1 | 1 | 1 | 1 | 1 | 5 | 1 | — | — | 10 |
| F1.2 Gọi món và chế biến | TV1 | — | — | — | 1 | 2 | 1 | 1 | — | 5 |
| F1.3 Thực đơn | TV1 | 2 | 1 | — | 1 | 1 | — | — | — | 5 |
| F1.4 Kho | TV1 | 2 | — | — | 9 | — | — | 2 | 2 | 15 |
| F1.5 Hóa đơn và thanh toán | TV2 | 2 | — | 2 | 4 | 1 | 1 | 1 | — | 11 |
| F1.6 Nhân viên | TV2 | 1 | — | 1 | 3 | 3 | — | 1 | 1 | 10 |
| F1.7 Báo cáo | TV2 | — | — | — | — | 1 | — | — | 5 | 6 |
| F1.8 Khách hàng thân thiết | TV2 | 1 | 1 | 1 | 2 | 3 | — | 1 | 1 | 10 |
| **Tổng** | | **11** | **6** | **5** | **21** | **17** | **3** | **6** | **9** | **78** |

TV1 có 4 nhánh với 35 form, TV2 có 4 nhánh với 37 form, 6 form quản trị dùng chung. Mỗi thành viên có từ 3 nhánh cấp 2 trở lên theo checklist.

### 5.2. Use case và các form nó đi qua

Bảng cho thấy cây không chia theo use case: phần lớn use case đi qua nhiều form, và một form có thể nằm trong nhiều use case. Một số form không nằm trong use case cốt lõi nào ở [README §8.2](README.md): các form danh mục trừ F1.0.2, F1.3.2, F1.3.4, F1.8.8; các form tra cứu và báo cáo trừ F1.2.5, F1.5.5, F1.8.2, F1.8.10 và nhánh F1.7; cùng các phiếu kho F1.4.5–F1.4.7, F1.4.15, màn tình trạng bán F1.3.5 và màn hồ sơ khách hàng F1.8.6.

| Use case | Các form theo thứ tự thao tác |
| --- | --- |
| UC-01 Đăng nhập và phân quyền | F1.0.1, F1.0.2 |
| UC-02 Đăng ký và xếp bàn | F1.1.2 (nếu đặt trước) → F1.1.1 → F1.2.1 (phục vụ nhận thông báo) |
| UC-03 Chuyển, gộp, tách bàn | F1.1.3 hoặc F1.1.4 |
| UC-04 Hủy món và duyệt hủy | F1.2.2 (hủy hoặc đề nghị) → F1.2.3 (duyệt) |
| UC-05 Quản lý thực đơn, giá và định mức | F1.3.2 → F1.3.4 → F1.3.3 |
| UC-06 Nhập kho | F1.4.3 → F1.4.4 |
| UC-07 Kiểm kê và xử lý chênh lệch | F1.4.10 (nhập số, duyệt), F1.4.8 (phần lệch hàng tươi) |
| UC-08 Lập hóa đơn và thanh toán | F1.2.1 (yêu cầu thanh toán) → F1.5.1 → F1.5.2 (nếu tách) → F1.5.4 (nếu giảm giá ngoài chương trình) → F1.5.3 |
| UC-09 Hoàn tiền và điều chỉnh hóa đơn | F1.5.5 → F1.5.6 |
| UC-10 Chốt ca thu ngân | F1.5.9 |
| UC-11 Phân ca và chấm công | F1.6.10 → F1.6.2 → F1.6.3, F1.6.4, F1.6.5 → F1.6.6 → F1.6.7 |
| UC-12 Lập báo cáo doanh thu, món bán chạy, tồn kho | F1.7.1–F1.7.5 → F1.7.6 |
| UC-13 Gọi món trên app | F1.2.1 → F1.2.2 → F1.2.4 → F1.2.5 |
| UC-14 Đặt phòng VIP kèm yêu cầu decor | F1.1.5 → F1.1.6 (nếu có phụ kiện ngoài bảng giá) → F1.5.7 → F1.1.7 → F1.1.8 → F1.4.9 → F1.1.7 (xác nhận hoàn tất) → F1.5.1, F1.5.3 (phí decor và trừ cọc trên hóa đơn của phòng); hủy thì F1.5.8 |
| UC-15 Tích điểm và dùng voucher | F1.8.1 → F1.8.3 (đổi điểm, nếu có) → F1.5.1 (gắn tài khoản, áp voucher) → F1.5.3 → F1.8.2 |
| UC-16 Đặt bàn online | F1.8.4 → F1.1.2 hoặc F1.1.5 (xác nhận, chọn bàn) → F1.8.4 (khách xem kết quả) → F1.5.7 (thu cọc nếu đặt phòng VIP có decor) |
| UC-17 Gọi món qua QR tại bàn | F1.8.5 → F1.2.1 → F1.2.2 (phục vụ xác nhận) → F1.2.4 |
| UC-18 Phát voucher cho khách quen | F1.8.8 → F1.8.9 → F1.8.10 (theo dõi hiệu quả) |
