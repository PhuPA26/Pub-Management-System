# Khảo sát nghiệp vụ và phân chia hệ thống con

> Hồ sơ khảo sát theo kịch bản mô phỏng. Tên quán, số liệu, con người và biểu mẫu đều do nhóm xây dựng để phục vụ phân tích. Cách chia hệ thống con là phương án của nhóm. Cấu trúc trình bày theo hướng dẫn xây dựng HTTTQL và checklist bài tập lớn (mục 3.1 và 3.3), giống cách nhóm đã làm ở đề tài quản lý trường mầm non.

## Đặt vấn đề và ý nghĩa của hệ thống

**Đặt vấn đề.** Trong kịch bản, Quán nhậu Sông Quê (tên giả định) có 30 bàn, khoảng 150 chỗ ngồi và 23 nhân viên chia hai ca. Trung bình mỗi ngày quán phục vụ 55–70 lượt bàn. Thông tin hiện được ghi ở nhiều nơi: phiếu order giấy ba liên cho phục vụ, bếp và thu ngân, bảng trắng cho sơ đồ bàn, Excel cho kho, sổ giấy cho chấm công, Zalo và điện thoại cho đặt bàn. Cách làm này gây ra các vấn đề sau:

- Phiếu order bị thất lạc hoặc ghi sai số bàn, nên bếp làm nhầm bàn, món lên chậm, thu ngân tính thiếu món.
- Khi chuyển hoặc gộp bàn, phiếu không đi theo bàn mới, nên hóa đơn thiếu món hoặc bị tính hai lần.
- Việc hủy món và giảm giá không có người duyệt và không lưu lý do. Chủ quán khó phát hiện thất thoát.
- Kho bia và đồ mồi theo dõi bằng Excel cập nhật cuối ngày, số sổ sách lệch với thực tế mà không biết lệch từ lúc nào.
- Doanh thu cuối ngày phải cộng tay từ hóa đơn giấy và sao kê chuyển khoản. Báo cáo món bán chạy và tồn kho làm thủ công, chậm và hay sai.
- Chấm công ghi sổ, dễ ghi bù hoặc ghi hộ. Phân ca dán trên bảng tin, đổi ca bằng lời.
- Khách quen chỉ được nhận ra nhờ trí nhớ và danh bạ của quản lý ca. Ưu đãi cho khách quen là giảm giá miệng, không có tiêu chí, và quán không biết khách nào chi tiêu bao nhiêu.

**Ý nghĩa của hệ thống.** Hệ thống thông tin quản lý quán nhậu giúp quán:

- **Xếp bàn tập trung tại thu ngân**: thu ngân thấy ngay số bàn còn trống và xếp khách trên hệ thống, không xếp trùng, không bỏ sót bàn trống.
- Có **một order điện tử cho mỗi bàn**, phục vụ gọi món trên app. Món chỉ được nhận khi tồn kho còn đủ, nên không còn cảnh khách chờ rồi mới biết món đã hết.
- **Món lên thẳng màn hình bếp** kèm hạn ra món, bếp và quản lý ca thấy món sắp trễ để xử lý, khách không phải chờ quá lâu.
- **Kiểm soát thất thoát**: mọi lần hủy món, giảm giá, hoàn tiền và chênh lệch kiểm kê đều có lý do, người thực hiện và người duyệt.
- **Tồn kho theo thời gian thực**: kho bị trừ theo định mức của món đã bán, nên kiểm kê chỉ còn là việc đối chiếu.
- **Tính tiền đúng và nhanh**: hóa đơn lập từ order, tự áp chương trình giảm giá và phụ thu, nhận nhiều phương thức thanh toán.
- **Báo cáo tức thì** về doanh thu, món bán chạy, tồn kho và công nhân viên, dùng cho chủ quán ra quyết định.
- **Giữ chân khách quen**: khách có tài khoản để tích điểm, lên hạng và nhận voucher; khách quen được nhận diện theo hạng thay vì trí nhớ. Khách cũng tự đặt bàn và gọi món qua mã QR tại bàn.

## 1. Thông tin khảo sát

Nhóm chưa khảo sát trực tiếp tại một quán cụ thể, nên phần hiện trạng mô tả quy trình giả định, dựa trên cách vận hành phổ biến của quán nhậu quy mô vừa. Ngày, tên và số tiền trong biểu mẫu chỉ để minh họa và đối chiếu giữa các nghiệp vụ. Con số đánh dấu *(giả định)* trong quy tắc nghiệp vụ là giá trị chưa xác minh, quy ước ở [NV01](01-quan-ly-ban-va-goi-mon.md).

Câu trả lời 4W+1H của từng nghiệp vụ được tổng hợp ở [Mindmap 4W+1H](mindmap-4w1h.md).

**Minh chứng còn thiếu.** Checklist mục 3.1 yêu cầu ánh xạ khảo sát với biểu mẫu thật, trong khi mẫu 01–06 là biểu mẫu mô phỏng. Trước khi nộp, nhóm cần một trong hai việc: thu thập bản chụp chứng từ thật của một quán ăn uống (thực đơn in, hóa đơn bán hàng, phiếu giao hàng của nhà cung cấp, sổ hoặc bảng chấm công) để đối chiếu với các trường ở mẫu 01–05, hoặc được giảng viên xác nhận chấp nhận biểu mẫu mô phỏng.

| Mục | Nội dung |
| --- | --- |
| Cơ sở mô phỏng | Quán nhậu Sông Quê (tên giả định), một cơ sở tại Hà Nội, hộ kinh doanh do chủ quán trực tiếp điều hành. |
| Quy mô | 30 bàn, khoảng 150 chỗ ngồi: tầng 1 có 16 bàn, sân trước 10 bàn, tầng 2 có 4 phòng riêng. Mở cửa 10:00–24:00, bếp nhận món đến 23:30. Chi tiết tại [00. Tổng quan quán nhậu](00-tong-quan-quan-nhau.md). |
| Nhân sự | 23 người: 1 chủ quán, 2 quản lý ca, 3 thu ngân (ca A 1 người, ca B 2 người: một phụ trách bàn, một phụ trách thanh toán), 8 phục vụ, 1 bếp trưởng, 3 phụ bếp, 2 pha chế quầy bar, 1 thủ kho kiêm mua hàng và 2 bảo vệ kiêm giữ xe. |
| Người thực hiện | TV1, TV2 |
| Công cụ trong kịch bản | Phiếu order giấy ba liên, bảng trắng sơ đồ bàn, máy tính tiền in hóa đơn đơn giản, Excel cho kho, sổ chấm công giấy, Zalo và điện thoại để đặt bàn. |
| Phương pháp xây dựng hồ sơ | Mô tả quy trình theo vị trí công việc, dựng biểu mẫu mô phỏng và kiểm tra chéo số liệu giữa các nghiệp vụ theo mã bàn, mã order, mã hóa đơn, ngày kinh doanh và ca. |

**Phụ lục biểu mẫu mô phỏng**

Mẫu 01–05 dùng chung một ca minh họa: bàn B05, tối ngày 14/11/2026. Số liệu khớp nhau giữa các mẫu. Mẫu 06 là một tiệc ở phòng VIP vào ngày khác, không ảnh hưởng số liệu ngày 14/11.

| Mẫu | Nghiệp vụ đối chiếu | Nội dung minh họa |
| --- | --- | --- |
| [01. Phiếu order và màn hình bếp](forms/mau-01-phieu-order.md) | 01, 02, 03 | Thu ngân phụ trách bàn xếp bàn từ số bàn trống, gọi món trên app có kiểm tra tồn, món bị chặn do hết tồn, hạn ra món trên màn hình bếp. |
| [02. Phiếu nhập kho và biên bản kiểm kê](forms/mau-02-nhap-kho-kiem-ke.md) | 02, 04 | Nhập hàng tươi và hàng có hạn sử dụng theo lô, kiểm kê cuối ngày, chênh lệch phải duyệt, hàng cận hạn, hủy hết hạn và hủy hàng tươi cuối ngày. |
| [03. Hóa đơn thanh toán và phiếu chốt ca](forms/mau-03-hoa-don-chot-ca.md) | 03, 01 | Hóa đơn bàn B05 có giảm giá, thanh toán bằng hai phương thức, kèm chốt ca thu ngân. |
| [04. Lịch phân ca và bảng chấm công](forms/mau-04-phan-ca-cham-cong.md) | 04 | Phân ca tuần, vai và khu vực trong ca, danh sách đóng quán, đổi ca và chấm công trễ. |
| [05. Báo cáo kinh doanh ngày](forms/mau-05-bao-cao-ngay.md) | 04, 02, 03 | Doanh thu, món bán chạy, tồn kho và các khoản kiểm soát thất thoát. |
| [06. Đặt phòng VIP và yêu cầu decor](forms/mau-06-dat-phong-vip-decor.md) | 01, 03 | Đặt phòng P02 cho tiệc sinh nhật kèm gói decor, phiếu thu cọc, việc decor có kiểm tra và hóa đơn trừ cọc. |

## 2. Danh sách nghiệp vụ khảo sát

| STT | Nghiệp vụ | Phụ trách | Nội dung khảo sát | Tài liệu |
| --- | --- | --- | --- | --- |
| 00 | Tổng quan quán nhậu | TV1, TV2 | Quy mô, mô hình kinh doanh, cơ cấu nhân sự, các vị trí và nhiệm vụ | [00-tong-quan-quan-nhau.md](00-tong-quan-quan-nhau.md) |
| 01 | Quản lý bàn và gọi món | TV1 | Sơ đồ bàn, trạng thái bàn, đăng ký và xếp bàn tại thu ngân, đặt phòng VIP kèm yêu cầu decor, chuyển bàn, gọi món trên app có kiểm tra tồn kho, món lên thẳng màn hình bếp, thêm món, hủy món | [01-quan-ly-ban-va-goi-mon.md](01-quan-ly-ban-va-goi-mon.md) |
| 02 | Quản lý thực đơn và kho | TV1 | Danh mục món ăn, đồ uống, giá bán, nguyên liệu, nhập kho, xuất kho, kiểm kê | [02-quan-ly-thuc-don-va-kho.md](02-quan-ly-thuc-don-va-kho.md) |
| 03 | Quản lý hóa đơn và thanh toán | TV2 | Lập hóa đơn, tính tiền, giảm giá, phụ thu, thanh toán, hoàn tiền | [03-quan-ly-hoa-don-va-thanh-toan.md](03-quan-ly-hoa-don-va-thanh-toan.md) |
| 04 | Quản lý nhân viên và báo cáo | TV2 | Chấm công, phân ca, phân quyền, doanh thu, thống kê món bán chạy, báo cáo tồn kho | [04-quan-ly-nhan-vien-va-bao-cao.md](04-quan-ly-nhan-vien-va-bao-cao.md) |
| 05 | Quản lý khách hàng thân thiết | TV2 | Tài khoản khách, tích điểm, hạng thành viên, voucher khách quen, đặt bàn online, gọi món qua QR tại bàn | [05-quan-ly-khach-hang-than-thiet.md](05-quan-ly-khach-hang-than-thiet.md) |

Phân công TV1/TV2 là phương án đề xuất cho nhóm 2 người: TV1 phụ trách NV01–NV02, TV2 phụ trách NV03–NV05, cùng làm phần tổng quan. NV05 được bổ sung sau để cân số nhánh BFD giữa hai thành viên (mỗi người 4 nhánh). Nhóm có thể đổi lại khi chốt đề tài.

## 3. Thuật ngữ

| Thuật ngữ | Nghĩa trong tài liệu |
| --- | --- |
| Bàn | Một vị trí phục vụ có mã (B01–B16 tầng 1, S01–S10 sân, P01–P04 phòng riêng tầng 2) và số chỗ tiêu chuẩn. |
| Trạng thái bàn | `Trống`, `Đã đặt`, `Đang phục vụ`, `Chờ thanh toán`, `Chờ dọn`. Chi tiết ở NV01. |
| Order | Phiếu gọi món điện tử gắn với một lượt khách tại một bàn. Mỗi bàn có tối đa một order đang mở. |
| Dòng order | Một món trong order, kèm số lượng, ghi chú, giờ gọi, người gọi và trạng thái chế biến. |
| Phiếu chế biến | Phần order hiện trên màn hình bếp (món ăn) hoặc quầy bar (đồ uống) ngay khi phục vụ gửi món. |
| Tồn khả dụng | Tồn sổ sách trừ lượng đang giữ cho các dòng order đã gửi nhưng chưa thanh toán. Dùng để quyết định có nhận món hay không. |
| Hạn ra món | Giờ gọi cộng thời gian chế biến chuẩn của món. Quá hạn thì món bị đánh dấu trễ trên màn hình bếp. |
| Yêu cầu decor | Yêu cầu trang trí phòng VIP gắn với một lần đặt trước phòng: gói decor (Cơ bản, Sinh nhật, Sự kiện), phụ kiện thêm, chữ, màu chủ đạo, giờ phải xong. Có phí decor và tiền cọc 50%. |
| Hủy món | Bỏ một dòng order hoặc giảm số lượng. Trước khi bếp/bar nhận thì phục vụ tự hủy. Sau khi đã chế biến thì cần quản lý ca duyệt và ghi hao hụt. |
| Trả lại đồ uống | Khách trả đồ uống đóng chai chưa mở trước khi thanh toán. Không tính tiền, không tính hao hụt, hàng quay lại tồn. |
| Định mức | Lượng nguyên liệu dùng cho một đơn vị món, ví dụ mực nướng sa tế 300 g mực/đĩa, bia chai 1 chai/chai. |
| Ngày kinh doanh | Từ 06:00 hôm nay đến 05:59 hôm sau. Hóa đơn thanh toán lúc 00:30 ngày 15/11 thuộc ngày kinh doanh 14/11. |
| Ca | Ca A 10:00–16:00, ca B 16:00–24:00, cùng hai ca theo vị trí: ca kho 07:00–15:00 (thủ kho) và ca bếp trưởng 14:00–23:30. Sau 24:00 quản lý ca B và những người có tên trong danh sách đóng quán ở lại thanh toán bàn cuối, chốt ca, kiểm kê, tối đa đến 02:00 (QT-NV-04). |
| Vai trò | Một trong sáu vai trò hệ thống cấp cho tài khoản: Chủ quán, Quản lý ca, Thu ngân, Phục vụ, Bếp và bar, Kho. Bếp trưởng là quyền bổ sung trên vai trò Bếp và bar (QT-NV-01). |
| Vai trong ca | Phân công trong một ca cụ thể, ghi trên lịch ca: vai phụ trách bàn hoặc thanh toán của thu ngân, khu vực phụ trách của phục vụ (QT-NV-06). |
| Chốt ca | Thu ngân đếm tiền mặt, đối chiếu với số hệ thống, ghi chênh lệch và bàn giao cho quản lý ca. |
| Đã chốt | Số liệu đã được người có quyền xác nhận và khóa. Muốn sửa phải theo quy trình điều chỉnh. |
| Tài khoản khách | Tài khoản của khách hàng theo số điện thoại, dùng trên app web của khách. Tách khỏi tài khoản nhân viên, không có vai trò nhân viên (QT-KQ-01). |
| Hạng thành viên, khách quen | Thành viên, Bạc, Vàng, xét hằng tháng theo chi tiêu 12 tháng. Khách quen là khách hạng Bạc trở lên (QT-KQ-04). |
| Điểm | Điểm tích theo tiền món đã thanh toán, đổi được lấy voucher, có hạn (QT-KQ-03). |
| Voucher | Phiếu giảm giá điện tử gắn với một tài khoản, dùng một lần, không cộng dồn với chương trình giảm giá (QT-KQ-05, 06). |

**Tập trạng thái**

Gom các trạng thái đã dùng trong NV01–NV05 và biểu mẫu. Tên có nhãn *(tên đề xuất)* chưa xuất hiện trong các nghiệp vụ, nhóm đặt để tập trạng thái đủ; sẽ chốt khi vẽ sơ đồ trạng thái ở giai đoạn phân tích.

| Đối tượng | Trạng thái | Chuyển trạng thái chính | Quy tắc |
| --- | --- | --- | --- |
| Bàn | `Trống`, `Đã đặt`, `Đang phục vụ`, `Chờ thanh toán`, `Chờ dọn` | `Trống` → `Đã đặt` khi nhận đặt trước; `Trống` hoặc `Đã đặt` → `Đang phục vụ` khi xếp khách; → `Chờ thanh toán` khi phục vụ yêu cầu thanh toán; → `Chờ dọn` khi mọi hóa đơn của bàn đã thanh toán đủ, khi order đóng mà không thu tiền (QT-HD-12), hoặc khi bàn là bàn nguồn của chuyển bàn, gộp bàn theo cách khách dồn sang (kê chung thì vẫn `Đang phục vụ`); → `Trống` khi phục vụ xác nhận dọn xong. Đặt bàn quá hạn thì `Đã đặt` → `Trống`. | QT-BG-01, 02, 05, 07, QT-HD-10, 12 |
| Đặt bàn, đặt phòng VIP | `Chờ xác nhận` *(tên đề xuất)*, `Bị từ chối` *(tên đề xuất)*, `Chờ đến` *(tên đề xuất)*, `Đã nhận bàn` *(tên đề xuất)*, `Đã hủy` *(tên đề xuất)*, `Không đến` | Đặt online: `Chờ xác nhận` → `Chờ đến` khi người có quyền xếp chọn bàn, → `Bị từ chối` khi từ chối có lý do (QT-KQ-07). `Chờ đến` → `Đã nhận bàn` khi khách tới và được xếp; → `Đã hủy` khi khách hủy hoặc quá hạn cọc decor; → `Không đến` khi quá giờ hẹn + 15 phút (phòng VIP có cọc: quản lý ca xác nhận sau giờ hẹn + 60 phút). | QT-BG-02, 11, QT-KQ-07 |
| Order | `Đang mở` *(tên đề xuất)*, `Đã đóng` | `Đang mở` → `Đã đóng` khi hóa đơn thanh toán đủ, trong cùng giao dịch thanh toán. Order bị gộp vào order khác, khách đi mà chưa gọi món, khách bỏ về đã được quản lý ca duyệt cũng đóng. | QT-BG-01, 05, QT-HD-06, 12 |
| Dòng order | `Chờ xác nhận` *(tên đề xuất)*, `Chờ làm`, `Đang làm`, `Đã xong`, `Đã phục vụ`, `Đã hủy` *(tên đề xuất)*, `Hủy sau chế biến` | Dòng khách gọi qua QR bắt đầu ở `Chờ xác nhận`, → `Chờ làm` khi phục vụ xác nhận, → `Đã hủy` khi khách tự hủy hoặc phục vụ từ chối, trả tồn giữ (QT-KQ-08). `Chờ làm` → `Đang làm` → `Đã xong` → `Đã phục vụ`. `Chờ làm` → `Đã hủy` do phục vụ tự hủy, trả tồn giữ. `Đang làm` hoặc `Đã xong` → `Hủy sau chế biến` khi quản lý ca duyệt, ghi hao hụt; `Đã phục vụ` → `Hủy sau chế biến` khi khách trả món và quản lý ca duyệt. Trả lại đồ uống chỉ giảm số lượng, không đổi trạng thái. | QT-BG-04, 06, 09, 14, QT-KQ-08 |
| Món | `Đang bán`, `Tạm ngưng`, `Ngừng kinh doanh` *(tên đề xuất)* | `Đang bán` ⇄ `Tạm ngưng`: tự động khi số phần còn bán về 0 hoặc bếp `Báo hết`, món hết tồn tự mở lại khi có nhập hoặc tồn giữ được trả; quản lý ca tạm ngưng trong ca có lý do; món đã báo hết hoặc tạm ngưng tay thì bếp hoặc quản lý ca phải mở bán lại bằng tay. Chủ quán cho ngừng kinh doanh: món ẩn khỏi thực đơn, không xóa. | QT-BG-03, QT-TD-03 |
| Yêu cầu decor | `Chờ cọc`, `Đã xác nhận`, `Đang làm`, `Hoàn tất`, `Đã hủy` *(tên đề xuất)* | `Chờ cọc` → `Đã xác nhận` khi có phiếu thu cọc; → `Đang làm` ở giờ bắt đầu chuẩn bị (xuất vật tư); → `Hoàn tất` khi quản lý ca xác nhận, chậm nhất 30 phút trước giờ khách đến. `Chờ cọc` → `Đã hủy` khi quá hạn cọc; `Đã xác nhận` → `Đã hủy` khi khách hủy; quán hủy thì được cả khi `Đang làm`, `Hoàn tất`. | QT-BG-10, 11, 12, QT-KH-12 |
| Phiếu cọc decor | `Đang giữ`, `Đã trừ vào hóa đơn`, `Đã hoàn`, `Đã chuyển doanh thu` *(tên đề xuất)* | `Đang giữ` → `Đã trừ vào hóa đơn` khi tiệc thanh toán; → `Đã hoàn` khi hủy đủ sớm và phiếu hoàn cọc được duyệt; → `Đã chuyển doanh thu` khi hủy muộn hoặc khách không đến. | QT-HD-09, 11 |
| Hóa đơn | `Tạm` *(tên đề xuất)*, `Đã hủy` *(tên đề xuất)*, `Đã thanh toán` | `Tạm` khi in hóa đơn tạm; → `Đã hủy` khi order thay đổi, chuyển, gộp hoặc tách bàn; → `Đã thanh toán` khi tổng các khoản thanh toán khớp tổng phải trả. Hóa đơn đã thanh toán không sửa, chỉ điều chỉnh bằng phiếu hoàn tiền. | QT-HD-01, 04, 05, 06, QT-BG-07 |
| Lô hàng | `Bình thường`, `Cận hạn`, `Hết hạn` | `Bình thường` → `Cận hạn` khi số ngày còn lại ≤ ngưỡng cảnh báo; → `Hết hạn` từ ngày kinh doanh sau ngày ghi trên hạn sử dụng, lô bị khóa và chờ phiếu hủy. | QT-KH-09, 10 |
| Chênh lệch kiểm kê | `Chờ duyệt`, `Đã duyệt` *(tên đề xuất)* | `Chờ duyệt` → `Đã duyệt` khi quản lý ca (trong ngưỡng) hoặc chủ quán (vượt ngưỡng) duyệt, lập phiếu điều chỉnh. Chưa duyệt thì không trừ vào tồn. | QT-KH-04, QT-BC-03 |
| Tài khoản khách | `Chưa kích hoạt` *(tên đề xuất)*, `Hoạt động` *(tên đề xuất)*, `Đã khóa` *(tên đề xuất)* | `Chưa kích hoạt` (thu ngân tạo nhanh) → `Hoạt động` khi khách tự đăng ký đúng số đó (xác nhận SMS, đặt mật khẩu); tự đăng ký thì vào thẳng `Hoạt động`. → `Đã khóa` khi chủ quán khóa. Khách xóa tài khoản thì bỏ liên kết số điện thoại khỏi hóa đơn cũ. | QT-KQ-01 |
| Voucher | `Còn hiệu lực` *(tên đề xuất)*, `Đang dùng` *(tên đề xuất)*, `Đã dùng` *(tên đề xuất)*, `Hết hạn` *(tên đề xuất)* | `Còn hiệu lực` → `Đang dùng` khi in hóa đơn tạm có voucher; → `Đã dùng` khi hóa đơn thanh toán; về `Còn hiệu lực` khi hóa đơn tạm bị hủy. `Còn hiệu lực` → `Hết hạn` qua hạn dùng. | QT-KQ-05, 06 |
| Báo cáo ngày | `Chưa chốt` *(tên đề xuất)*, `Đã chốt` | `Chưa chốt` → `Đã chốt` khi quản lý ca chốt sau khi ca B chốt tiền. Phát sinh sau đó ghi vào ngày phát sinh. | QT-BC-04 |

Bàn, dòng order, yêu cầu decor, hóa đơn, phiếu cọc và voucher có từ 3 trạng thái trở lên và nhiều điều kiện chuyển, là ứng viên cho sơ đồ trạng thái (checklist mục 4.2).

## 4. Nguyên tắc chia hệ thống con

Mỗi hệ thống con phục vụ **một bộ phận** và chỉ chứa những chức năng bộ phận đó thực sự làm hằng ngày.

- **Làm chủ dữ liệu:** mỗi loại dữ liệu chỉ có một hệ thống con được tạo và sửa. Order do Phục vụ tạo, thực đơn và giá do Quản lý ban hành, tồn kho do Kho quản lý, hóa đơn do Thu ngân lập.
- **Nhận căn cứ, không nhận chức năng:** khi cần dữ liệu của bộ phận khác, hệ thống con chỉ đọc số liệu đã có. Ví dụ, Thu ngân đọc order của bàn để lập hóa đơn nhưng không thêm món. Bếp xem phiếu chế biến nhưng không xem giá tiền.
- **Duyệt ở cấp quản lý:** các thao tác có nguy cơ thất thoát gồm hủy món sau chế biến, giảm giá ngoài chương trình, hoàn tiền và chênh lệch kiểm kê đều cần quản lý ca hoặc chủ quán duyệt.
- **Một người, nhiều vai trò:** nếu một người kiêm nhiều việc (ví dụ quản lý ca kiêm thu ngân khi thiếu người), người đó được cấp thêm vai trò theo ca, không gộp chức năng hai bộ phận vào một hệ thống con.
- **Khách chỉ gửi yêu cầu, nhân viên quyết định:** hệ thống con Khách hàng cho khách tự đặt bàn và gọi món, nhưng không thay quyền của nhân viên. Bàn vẫn do người có quyền xếp loại bàn đó chọn (QT-BG-01); món khách gọi vẫn qua kiểm tra tồn và chờ phục vụ xác nhận trước khi lên bếp.

## 5. Các hệ thống con và chức năng

Quyền dùng hệ thống con cấp theo sáu vai trò (QT-NV-01). Hai vai trò Chủ quán và Quản lý ca cùng dùng hệ thống con Quản lý nhưng khác thẩm quyền như ghi ở 5.1. Bếp trưởng là quyền bổ sung trên vai trò Bếp và bar; việc quản lý bếp của bếp trưởng làm trên tài khoản cá nhân (QT-NV-01). Vai phụ trách bàn hoặc thanh toán của thu ngân và khu vực của phục vụ là phân công theo lịch ca (QT-NV-06), không phải vai trò riêng. Chủ quán và quản lý ca dùng tài khoản cá nhân; các hệ thống con Thu ngân, Phục vụ, Bếp và quầy bar, Kho chạy trên tài khoản máy đặt tại quán, nhân viên trong ca chọn mình làm người trực máy (QT-NV-07). Tài khoản cá nhân của các nhân viên khác chỉ mở trang của mình: lịch ca, giờ công, lỗi (QT-NV-08). Khách đặt bàn và gọi món qua QR không cần tài khoản; khách muốn tích điểm dùng tài khoản thành viên (QT-KQ-01), không nằm trong sáu vai trò nhân viên.

| Vai trò | Hệ thống con | Đăng nhập bằng |
| --- | --- | --- |
| Chủ quán | Quản lý (toàn quyền, không giới hạn ca) | Tài khoản cá nhân |
| Quản lý ca | Quản lý (trong ca, theo ngưỡng duyệt) | Tài khoản cá nhân |
| Thu ngân | Thu ngân | Máy thu ngân, người trực là thu ngân trong ca |
| Phục vụ | Phục vụ | Máy phục vụ (máy tính bảng), người trực là phục vụ trong ca |
| Bếp và bar | Bếp và quầy bar: chế biến, đề nghị nhập, xác nhận nhận hàng | Máy bếp, máy quầy bar |
| Bếp và bar có quyền Bếp trưởng | Quản lý bếp: đề xuất thời gian chuẩn, lập định mức, tình trạng bán của món, hủy hàng tươi cuối ngày, báo cáo ra món | Tài khoản cá nhân |
| Kho | Kho | Máy kho |
| Mọi nhân viên | Trang cá nhân, đăng ký ca, xin đổi ca, chấm công (QT-NV-08) | Tài khoản cá nhân |
| Khách hàng (không phải vai trò nhân viên) | Khách hàng | Không cần tài khoản khi đặt bàn, gọi món QR; tài khoản thành viên khi tích điểm (QT-KQ-01) |

### 5.1. Hệ thống con Quản lý (chủ quán, quản lý ca)

| Có | Không có |
| --- | --- |
| Tài khoản, vai trò, phân quyền. Khóa tài khoản khi nhân viên nghỉ việc (NV04). | Trực tiếp gọi món cho khách (trừ khi được cấp thêm vai trò Phục vụ trong ca). |
| Danh mục dùng chung: khu vực, bàn, ca làm việc, phương thức thanh toán, cấu hình giờ mở cửa, giờ đóng bếp, ngưỡng duyệt. | Thu tiền tại quầy (trừ khi được cấp thêm vai trò Thu ngân trong ca). |
| Ban hành thực đơn, giá bán, chương trình giảm giá và phụ thu (chủ quán). Quản lý ca cập nhật nhóm món, món theo quyết định của chủ quán và tạm ngưng món trong ca (NV02). | Lập phiếu nhập, xuất kho. |
| Duyệt hủy món sau chế biến, khách trả món, khách bỏ về không trả tiền, giảm giá ngoài chương trình, hoàn tiền, chênh lệch kiểm kê, đổi ca. | |
| Quản lý ca nhận đặt và xếp phòng VIP (P01–P04) kèm yêu cầu decor, giao việc decor và xác nhận phòng đã trang trí xong, chuyển khách vào hoặc ra phòng VIP (NV01). Chủ quán ban hành gói decor và duyệt phụ kiện ngoài bảng giá. | |
| Phân ca, xếp người thay khi có người báo nghỉ, sửa chấm công có lý do, giao tiền đầu ca, nhận bàn giao chốt ca. | |
| Xem báo cáo doanh thu, món bán chạy, tồn kho, công và kiểm soát thất thoát. | |
| Chủ quán ban hành chính sách điểm, hạng thành viên, mẫu voucher, lập đợt phát voucher cho khách quen, xem hồ sơ và báo cáo khách hàng thân thiết (NV05). Quản lý ca xác nhận yêu cầu đặt phòng VIP gửi từ app. | Giảm giá ngoài chương trình với lý do "khách quen" (QT-KQ-04). |

### 5.2. Hệ thống con Phục vụ

| Có | Không có |
| --- | --- |
| Xem sơ đồ và trạng thái bàn, nhận thông báo bàn mới được xếp (NV01). Nhận và đánh dấu việc decor phòng VIP được giao. | Xếp bàn, chuyển, gộp bàn (báo thu ngân làm). Sửa giá, áp giảm giá. |
| Gọi món, thêm món, ghi chú món, trả lại đồ uống chưa mở, xác nhận `Đã phục vụ` khi bưng món ra. Xác nhận hoặc từ chối dòng khách gọi qua QR ở bàn thuộc khu vực mình (QT-KQ-08). | Lập hóa đơn, thu tiền. |
| Hủy món chưa chế biến. Đề nghị hủy món đã chế biến. | Duyệt hủy món. |
| Yêu cầu thanh toán, mang hóa đơn tạm do thu ngân thanh toán lập ra bàn cho khách xem. | Lập, in hóa đơn tạm. Kho, nhân sự, báo cáo doanh thu. |
| Đăng ký ca mong muốn, xem lịch ca và chấm công của mình. | |

### 5.3. Hệ thống con Bếp và quầy bar

| Có | Không có |
| --- | --- |
| Nhận phiếu chế biến theo thứ tự, cập nhật trạng thái `Đang làm`, `Đã xong`. | Giá bán, hóa đơn, doanh thu. |
| Báo hết món, khi đó món chuyển sang `Tạm ngưng` và phục vụ không gọi được; mở bán lại món mình đã báo hết (YC-TD-02). | Sửa thực đơn, giá bán. |
| Bếp trưởng (quyền bổ sung, QT-NV-01) lập định mức món và đề xuất thời gian chế biến chuẩn để chủ quán duyệt. | Ban hành định mức, thời gian chuẩn. |
| Đề nghị nhập nguyên liệu, xác nhận đã nhận hàng nhập trong ngày. | Lập phiếu nhập kho chính thức. |
| Khi có tên trong danh sách đóng quán (QT-NV-04): pha chế nhập số đếm kiểm kê đồ uống cuối ngày, bếp trưởng lập phiếu hủy hàng tươi cuối ngày, thao tác trên chức năng của hệ thống con Kho. | Duyệt chênh lệch kiểm kê, xác nhận phiếu hủy. |

### 5.4. Hệ thống con Thu ngân

| Có | Không có |
| --- | --- |
| Lập hóa đơn từ order, áp chương trình giảm giá và phụ thu theo cấu hình (NV03). Gắn tài khoản khách, tạo nhanh tài khoản bằng số điện thoại, áp voucher (NV05). | Thêm hoặc hủy món trong order. Cộng, trừ điểm bằng tay. |
| Đề nghị giảm giá ngoài chương trình và hoàn tiền để quản lý duyệt. | Duyệt giảm giá, hoàn tiền. |
| Nhận thanh toán tiền mặt, chuyển khoản, thẻ hoặc ví điện tử, tách hóa đơn. | Kho, phân ca. |
| Vai **phụ trách bàn**: đăng ký bàn cho khách đến trực tiếp và đặt trước qua điện thoại/Zalo, xếp bàn thường (tầng 1, sân) từ số bàn còn trống, chuyển, gộp, tách bàn (NV01). Xác nhận yêu cầu đặt bàn thường gửi từ app (QT-KQ-07). Yêu cầu phòng VIP chuyển cho quản lý ca. | Xếp phòng VIP. |
| Vai **thanh toán**: lập hóa đơn và thu tiền, thu cọc decor phòng VIP, lập phiếu hoàn cọc để quản lý ca duyệt (NV03, QT-HD-11). Ca A một thu ngân giữ cả hai vai; ca B hai thu ngân, mỗi người một vai. | Thu ngân thanh toán không xếp bàn. |
| Đếm và xác nhận tiền đầu ca, chốt ca thu ngân. Chi tiền hoàn sau khi phiếu được duyệt. | |

### 5.5. Hệ thống con Kho

| Có | Không có |
| --- | --- |
| Danh mục nguyên liệu, nhà cung cấp, đơn vị tính (NV02). | Bán hàng, hóa đơn. |
| Lập phiếu nhập kho (hàng có hạn sử dụng nhập theo lô), phiếu xuất hủy/hao hụt, phiếu trả nhà cung cấp, phiếu điều chỉnh khi chứng từ đã ghi sai (QT-KH-01). Quản lý vật tư decor; phiếu xuất vật tư decor do hệ thống lập khi việc decor bắt đầu (QT-KH-12). | Sửa định mức món (bếp trưởng lập, chủ quán duyệt). |
| Theo dõi hàng cận hạn và hết hạn, lập phiếu hủy hết hạn và phiếu hủy hàng tươi cuối ngày. | |
| Kiểm kê, ghi chênh lệch và trình duyệt. Rà biên bản kiểm kê cuối ngày (do pha chế và quản lý ca B nhập sau giờ đóng quán) vào sáng hôm sau. | Duyệt chênh lệch kiểm kê. |
| Xem tồn kho, cảnh báo dưới mức tối thiểu. | |

### 5.6. Hệ thống con Khách hàng (app web của khách)

| Có | Không có |
| --- | --- |
| Đăng ký, đăng nhập tài khoản bằng số điện thoại, kích hoạt tài khoản thu ngân tạo nhanh, xóa tài khoản (NV05). | Truy cập bất kỳ hệ thống con nào của nhân viên. |
| Xem điểm, hạng, sổ điểm, lịch sử hóa đơn của mình, mã QR thành viên. | Tự cộng điểm, tự áp voucher lên hóa đơn (thu ngân áp khi khách đưa mã QR). |
| Ví voucher, đổi điểm lấy voucher. | |
| Gửi yêu cầu đặt bàn hoặc phòng VIP (kèm gói decor), theo dõi và hủy. | Chọn bàn cụ thể, xác nhận đặt bàn. |
| Gọi món qua mã QR của bàn đang phục vụ, tự hủy dòng chưa được xác nhận, xem tạm tính, báo gọi thanh toán. | Gọi món cho bàn chưa được xếp, hủy dòng đã xác nhận, thanh toán trực tuyến. |
| Xem nhóm món Bán chạy đứng đầu thực đơn, mỗi món kèm lý do có số liệu (QT-KQ-09). | Xem doanh thu, số liệu bán hàng chi tiết. |

### 5.7. Đối tượng ngoài hệ thống

Nhà cung cấp **không dùng hệ thống**. Khách hàng dùng hệ thống con Khách hàng để đặt bàn và gọi món qua QR mà không cần tài khoản; tài khoản thành viên chỉ cần khi muốn tích điểm và dùng voucher (QT-KQ-01, 07, 08). Khách không dùng web vẫn được phục vụ như trước, thông tin do nhân viên nhập.

| Thông tin | Kênh | Ai nhập vào hệ thống |
| --- | --- | --- |
| Đăng ký bàn, đặt bàn | Đến quầy thu ngân, điện thoại, Zalo; hoặc khách tự gửi trên app | Thu ngân hoặc quản lý ca (NV01); khách gửi yêu cầu, nhân viên xác nhận (NV05) |
| Gọi món, thêm món, trả đồ uống | Nói trực tiếp với phục vụ; hoặc quét QR tại bàn | Phục vụ (NV01); khách gửi, phục vụ xác nhận (NV05) |
| Tích điểm, dùng voucher | Đưa mã QR thành viên hoặc đọc số điện thoại tại quầy | Thu ngân thanh toán (NV05) |
| Yêu cầu thanh toán, khiếu nại, đề nghị hoàn tiền | Tại bàn hoặc tại quầy | Phục vụ báo, thu ngân lập, quản lý duyệt (NV03) |
| Giao hàng, hóa đơn mua vào | Nhà cung cấp giao tận quán | Thủ kho (NV02) |

## 6. Dữ liệu dùng chung

**Danh mục và cấu hình**

| Dữ liệu | Tạo và sửa | Duyệt | Nghiệp vụ dùng |
| --- | --- | --- | --- |
| Khu vực, bàn, số chỗ | Quản lý | — | 01, 03, 04 |
| Ca làm việc, giờ mở cửa, giờ đóng bếp, ngày kinh doanh | Chủ quán | — | 01, 03, 04 |
| Nhóm món, món | Chủ quán; quản lý ca cập nhật theo quyết định của chủ quán (NV02) | — | 01, 03, 04 |
| Giá bán theo hiệu lực | Chủ quán ban hành (NV02) | — | 01, 03, 04 |
| Nguyên liệu, đơn vị tính | Thủ kho (NV02) | — | 02, 03, 04 |
| Định mức món | Bếp trưởng lập (NV02) | Chủ quán | 01 (số phần còn bán), 02, 04 |
| Nhà cung cấp | Thủ kho (NV02) | — | 02 |
| Chương trình giảm giá, phụ thu | Chủ quán (NV03) | — | 03, 04 |
| Gói decor, bảng giá phụ kiện decor, danh mục vật tư của gói | Chủ quán (NV01) | — | 01, 02 (xuất vật tư), 03 |
| Phương thức thanh toán | Chủ quán | — | 03 |
| Nhân viên, tài khoản, vai trò | Chủ quán (NV04) | — | Tất cả |
| Chính sách điểm, hạng thành viên, mẫu voucher | Chủ quán (NV05) | — | 03 (áp voucher), 05 |

**Dữ liệu nghiệp vụ**

| Dữ liệu | Tạo và sửa | Duyệt hoặc xác nhận | Nghiệp vụ dùng |
| --- | --- | --- | --- |
| Đăng ký, đặt bàn và xếp bàn | Thu ngân phụ trách bàn (bàn thường), quản lý ca (phòng VIP) (NV01) | — | 01 |
| Yêu cầu decor và việc decor | Quản lý ca (NV01) | Chủ quán duyệt phụ kiện ngoài bảng giá; quản lý ca xác nhận hoàn tất | 01, 02 (xuất vật tư), 03 (phí decor) |
| Phiếu thu cọc decor | Thu ngân thanh toán (NV03) | Quản lý ca duyệt hoàn cọc | 01, 03, 04 |
| Order và dòng order | Phục vụ (NV01) | Quản lý ca duyệt hủy món sau chế biến, khách trả món, khách bỏ về | 02 (trừ kho), 03 (hóa đơn), 04 (món bán chạy, hủy món) |
| Trạng thái chế biến, báo hết món | Bếp, quầy bar (NV01, NV02) | — | 01 |
| Phiếu nhập, xuất, kiểm kê | Thủ kho (NV02) | Chủ quán duyệt chênh lệch vượt ngưỡng | 04 (báo cáo tồn kho) |
| Hóa đơn, thanh toán, hoàn tiền | Thu ngân (NV03) | Quản lý ca duyệt giảm giá ngoài chương trình và hoàn tiền | 01 (giải phóng bàn), 02 (trừ kho), 04 |
| Tiền đầu ca | Quản lý ca giao (NV03) | Thu ngân đếm và xác nhận | 03 |
| Phiếu chốt ca | Thu ngân (NV03) | Quản lý ca | 04 |
| Lịch phân ca (gồm vai trong ca của thu ngân, khu vực phụ trách của phục vụ), đổi ca, thay ca, điều chuyển trong ca | Quản lý ca (NV04) | Chủ quán duyệt lịch tuần | 01 (quyền xếp bàn, gọi món theo vai và khu vực), 02, 03 (quyền thao tác trong ca) |
| Danh sách đóng quán | Quản lý ca B (NV04) | — | 02, 03, 04 (thao tác sau 24:00) |
| Chấm công | Nhân viên tự chấm, quản lý ca sửa có lý do (NV04) | — | 04 |
| Báo cáo ngày đã chốt | Hệ thống tổng hợp, quản lý ca chốt (NV04) | — (chủ quán xem; phát sinh sau khi chốt ghi vào ngày phát sinh, QT-BC-04) | 04 |
| Tài khoản khách | Khách tự đăng ký; thu ngân thanh toán tạo nhanh (NV05) | Chủ quán khóa khi vi phạm | 03, 05 |
| Điểm, hạng, voucher của khách | Hệ thống ghi khi thanh toán, hoàn tiền, xét hạng; khách đổi điểm; chủ quán lập đợt phát (NV05) | — | 03, 05 |
| Yêu cầu đặt bàn online | Khách (NV05) | Thu ngân phụ trách bàn hoặc quản lý ca xác nhận, chọn bàn (NV01) | 01, 05 |
| Dòng order gọi qua QR | Khách (NV05) | Phục vụ khu vực xác nhận (NV01) | 01, 02 (giữ tồn), 03 |

## 7. Ma trận nghiệp vụ và hệ thống con

Ký hiệu: **T** tạo và sửa, **D** duyệt, **X** chỉ xem hoặc nhận số liệu, **—** không có.

| Nghiệp vụ | Quản lý | Phục vụ | Bếp và bar | Thu ngân | Kho | Khách hàng |
| --- | --- | --- | --- | --- | --- | --- |
| 00 Danh mục, tài khoản | T | — | — | — | T (nguyên liệu, NCC) | — |
| 01 Bàn và gọi món | T (xếp phòng VIP), X (món trễ hạn), D (hủy món sau chế biến, đặt phòng VIP online) | T (gọi món, thêm món), D (dòng gọi qua QR) | X (phiếu chế biến), T (trạng thái chế biến) | T (vai phụ trách bàn: đăng ký, xếp, chuyển bàn thường), D (đặt bàn thường online), X (order) | — | T (yêu cầu đặt bàn, dòng gọi qua QR) |
| 02 Thực đơn và kho | T (thực đơn, giá), D (định mức, chênh lệch) | X (thực đơn đang bán) | T (báo hết món, mở bán lại; bếp trưởng lập định mức), X (định mức đã duyệt) | X (giá) | T | X (thực đơn đang bán) |
| 03 Hóa đơn và thanh toán | D (giảm giá ngoài chương trình, hoàn tiền), T (chương trình giảm giá, phụ thu) | T (yêu cầu thanh toán), X (hóa đơn tạm) | — | T | — | X (tạm tính, hóa đơn của mình) |
| 04 Nhân viên và báo cáo | T (phân ca, sửa công), X (mọi báo cáo) | T (đăng ký ca), X (ca, công của mình) | T (đăng ký ca), X (ca, công của mình) | T (đăng ký ca), X (ca, công của mình; báo cáo ca) | T (đăng ký ca), X (ca, công của mình; báo cáo tồn, món bị chặn) | — |
| 05 Khách hàng thân thiết | T (chính sách điểm, hạng, mẫu voucher, đợt phát), X (hồ sơ khách, báo cáo) | — | — | T (gắn tài khoản, tạo nhanh, áp voucher) | — | T (tài khoản, đổi điểm), X (điểm, hạng, voucher) |

**Câu hỏi xác minh khi phỏng vấn chủ quán**

- Quản lý ca có được kiêm thu ngân khi thiếu người không? Khi đó ai duyệt giảm giá do chính người đó đề nghị?
- Khách gọi món qua mã QR tại bàn (đã đưa vào phạm vi, NV05): phục vụ có cần xác nhận từng lần gửi không, hay chỉ lần đầu của lượt khách?
- Chủ quán muốn xem báo cáo trên điện thoại hằng ngày hay chỉ xem tại quán?
- Có tính lương trong hệ thống không, hay chỉ cần tổng giờ công để kế toán ngoài tính lương?

## 8. Đối chiếu với checklist (mục 1.1, 1.2, 3.1, 3.2 và 3.3)

Mã chức năng dùng dạng `F1.x.y`, với `x` là nhánh cấp 2.

### 8.1. Sơ đồ phân rã chức năng (BFD) đề xuất

```mermaid
flowchart TD
    F1["F1 Hệ thống quản lý quán nhậu"]
    F1 --> F10["F1.0 Quản trị hệ thống"]
    F1 --> F11["F1.1 Quản lý bàn và đặt phòng VIP (TV1)"]
    F1 --> F12["F1.2 Gọi món và chế biến (TV1)"]
    F1 --> F13["F1.3 Thực đơn (TV1)"]
    F1 --> F14["F1.4 Kho (TV1)"]
    F1 --> F15["F1.5 Hóa đơn và thanh toán (TV2)"]
    F1 --> F16["F1.6 Nhân viên (TV2)"]
    F1 --> F17["F1.7 Báo cáo (TV2)"]
    F1 --> F18["F1.8 Khách hàng thân thiết (TV2)"]
```

BFD được phân rã theo hướng **mỗi chức năng lá là một form riêng**, không theo use case. Sơ đồ từng nhánh, nội dung từng form, các xử lý tự động không có form và bảng use case – form ở [Sơ đồ phân rã chức năng](bfd-phan-ra-chuc-nang.md).

| Nhánh cấp 2 | Chức năng lá (cấp 3, mỗi lá một form) | Hệ thống con |
| --- | --- | --- |
| F1.0 Quản trị hệ thống | F1.0.1 Đăng nhập, đổi mật khẩu và người trực máy. F1.0.2 Tài khoản và phân quyền. F1.0.3 Khu vực và bàn. F1.0.4 Ca làm việc và định biên. F1.0.5 Phương thức thanh toán. F1.0.6 Tham số hệ thống. | Quản lý, mọi nhân viên (đăng nhập) |
| F1.1 Quản lý bàn và đặt phòng VIP | F1.1.1 Sơ đồ bàn và xếp bàn. F1.1.2 Phiếu đặt bàn và danh sách chờ. F1.1.3 Chuyển và gộp bàn. F1.1.4 Tách bàn. F1.1.5 Phiếu đặt phòng VIP và yêu cầu decor. F1.1.6 Duyệt phụ kiện decor ngoài bảng giá. F1.1.7 Lịch decor và giao việc decor. F1.1.8 Thực hiện việc decor. F1.1.9 Gói decor và danh mục vật tư. F1.1.10 Bảng giá phụ kiện decor. | Thu ngân, Quản lý, Phục vụ (việc decor) |
| F1.2 Gọi món và chế biến | F1.2.1 Bàn trong khu vực. F1.2.2 Order của bàn. F1.2.3 Duyệt hủy món sau chế biến. F1.2.4 Màn hình chế biến bếp và bar. F1.2.5 Theo dõi ra món trong ca. | Phục vụ, Bếp và bar, Quản lý |
| F1.3 Thực đơn | F1.3.1 Nhóm món. F1.3.2 Món. F1.3.3 Phiếu ban hành giá bán. F1.3.4 Định mức món. F1.3.5 Tình trạng bán của món. | Quản lý, Bếp và bar |
| F1.4 Kho | F1.4.1 Nguyên liệu và vật tư. F1.4.2 Nhà cung cấp. F1.4.3 Phiếu đề nghị nhập hàng. F1.4.4 Phiếu nhập kho. F1.4.5 Phiếu trả nhà cung cấp. F1.4.6 Phiếu xuất hủy hàng hỏng. F1.4.7 Phiếu hủy lô hết hạn. F1.4.8 Phiếu hủy hàng tươi cuối ngày. F1.4.9 Phiếu xuất vật tư decor. F1.4.10 Biên bản kiểm kê. F1.4.11 Tồn kho hiện tại. F1.4.12 Thẻ kho. F1.4.13 Lô cận hạn và hết hạn. F1.4.14 Hủy hàng tươi và giờ hết tồn. F1.4.15 Phiếu điều chỉnh kho. | Kho, Bếp và bar, Quản lý xác nhận |
| F1.5 Hóa đơn và thanh toán | F1.5.1 Hóa đơn bàn. F1.5.2 Tách hóa đơn. F1.5.3 Thanh toán hóa đơn. F1.5.4 Duyệt giảm giá ngoài chương trình. F1.5.5 Tra cứu và in lại hóa đơn. F1.5.6 Phiếu hoàn tiền. F1.5.7 Phiếu thu cọc decor. F1.5.8 Phiếu hoàn cọc decor. F1.5.9 Phiếu chốt ca thu ngân. F1.5.10 Chương trình giảm giá. F1.5.11 Phụ thu và ngày lễ. | Thu ngân, Quản lý duyệt |
| F1.6 Nhân viên | F1.6.1 Hồ sơ nhân viên. F1.6.2 Lịch ca tuần. F1.6.3 Điều chuyển vai và khu vực trong ca. F1.6.4 Danh sách đóng quán. F1.6.5 Phiếu đổi ca. F1.6.6 Chấm công. F1.6.7 Bổ sung chấm công và xác nhận làm thêm. F1.6.8 Lịch ca và công của tôi. F1.6.9 Bảng công tháng. F1.6.10 Đăng ký ca mong muốn. | Quản lý, mọi nhân viên (chấm công, xem lịch, công, lỗi, đăng ký ca) |
| F1.7 Báo cáo | F1.7.1 Báo cáo doanh thu. F1.7.2 Món bán chạy. F1.7.3 Tồn kho tổng hợp và giá trị tồn. F1.7.4 Kiểm soát thất thoát. F1.7.5 Thời gian ra món và món bị chặn. F1.7.6 Chốt báo cáo ngày. | Quản lý, Kho (F1.7.3, phần món bị chặn của F1.7.5) |
| F1.8 Khách hàng thân thiết | F1.8.1 Đăng ký và đăng nhập tài khoản khách. F1.8.2 Tài khoản của tôi. F1.8.3 Ví voucher và đổi điểm. F1.8.4 Đặt bàn online. F1.8.5 Gọi món qua QR tại bàn. F1.8.6 Hồ sơ khách hàng. F1.8.7 Chính sách điểm và hạng thành viên. F1.8.8 Mẫu voucher. F1.8.9 Đợt phát voucher khách quen. F1.8.10 Báo cáo khách hàng thân thiết. | Khách không cần tài khoản (F1.8.4, F1.8.5), thành viên (F1.8.1–F1.8.3), Quản lý |

Checklist yêu cầu ≥6 nhánh cấp 2, mỗi thành viên ≥3. Bản đề xuất có 4 nhánh của TV1 (35 form) và 4 nhánh của TV2 (37 form), cùng 6 form quản trị dùng chung.

Hai điểm lệch của bản BFD trước với yêu cầu "mỗi lá một form" đã được xử lý: hủy món trên form order (F1.2.2) và duyệt hủy của quản lý ca (F1.2.3) là hai form riêng; danh mục dùng chung tách thành từng form trong F1.0 (F1.0.3–F1.0.6). Danh mục gắn với một nghiệp vụ vẫn nằm ở nhánh của nghiệp vụ đó (món ở F1.3, nguyên liệu ở F1.4, gói decor ở F1.1.9, chương trình giảm giá ở F1.5.10).

### 8.2. Use case cốt lõi

Checklist yêu cầu ≥8 use case cho cả nhóm, mỗi thành viên ≥4, trong đó ≥4 giao dịch phức hợp và ≥2 luồng liên phân hệ TV1↔TV2.

| Mã | Use case | Thành viên | Tác nhân | Giao dịch phức hợp | Liên phân hệ |
| --- | --- | --- | --- | --- | --- |
| UC-01 | Đăng nhập và phân quyền | Chung | Mọi nhân viên | — | — |
| UC-02 | Đăng ký và xếp bàn | TV1 | Thu ngân phụ trách bàn, Quản lý ca (phòng VIP) | Có: kiểm tra bàn trống, đổi trạng thái bàn, mở order, báo phục vụ | Kiểm tra ca làm việc của thu ngân (NV04, TV2) |
| UC-13 | Gọi món trên app | TV1 | Phục vụ, Bếp và bar | Có: kiểm tra và giữ tồn nhiều dòng, sinh phiếu bếp và bar có hạn ra món | Kiểm tra ca của phục vụ (NV04, TV2). Thời gian ra món cho báo cáo (NV04, TV2) |
| UC-14 | Đặt phòng VIP kèm yêu cầu decor | TV1 | Quản lý ca, Phục vụ | Có: đặt phòng, yêu cầu decor nhiều hạng mục, việc decor và xuất vật tư | Phiếu thu cọc, phí decor và trừ cọc trên hóa đơn (NV03, TV2) |
| UC-03 | Chuyển, gộp, tách bàn | TV1 | Thu ngân phụ trách bàn, Quản lý ca (phòng VIP) | Có: chuyển dòng order và đổi trạng thái hai bàn trong một lần | Hủy hóa đơn tạm đã in (NV03, TV2) |
| UC-04 | Hủy món và duyệt hủy | TV1 | Phục vụ, Quản lý ca | Có: cập nhật dòng order và ghi hao hụt | Món đã hủy không vào hóa đơn (NV03, TV2) |
| UC-05 | Quản lý thực đơn, giá và định mức | TV1 | Quản lý, Bếp trưởng, Thủ kho | Có: món kèm danh sách định mức nguyên liệu | — |
| UC-06 | Nhập kho | TV1 | Thủ kho | Có: phiếu nhiều dòng, cập nhật tồn và giá vốn | — |
| UC-07 | Kiểm kê và xử lý chênh lệch | TV1 | Thủ kho, Chủ quán | Có: biên bản nhiều dòng, phiếu điều chỉnh tồn | Báo cáo tồn kho (NV04, TV2) |
| UC-08 | Lập hóa đơn và thanh toán | TV2 | Thu ngân | Có: hóa đơn nhiều dòng, nhiều phương thức, trừ kho, giải phóng bàn | Đọc order, trừ kho theo định mức, đổi trạng thái bàn (NV01, NV02, TV1) |
| UC-09 | Hoàn tiền và điều chỉnh hóa đơn | TV2 | Thu ngân, Quản lý ca | Có: phiếu hoàn, nhập lại kho nếu có | Hoàn nhập kho (NV02, TV1) |
| UC-10 | Chốt ca thu ngân | TV2 | Thu ngân, Quản lý ca | Có: đối chiếu tiền mặt và thanh toán điện tử | — |
| UC-11 | Phân ca và chấm công | TV2 | Quản lý ca, mọi nhân viên | Có: lịch tuần nhiều dòng | Quyền thao tác order theo ca (NV01, TV1) |
| UC-12 | Lập báo cáo doanh thu, món bán chạy, tồn kho | TV2 | Quản lý, Chủ quán | Có: tổng hợp và chốt báo cáo ngày | Lấy dữ liệu order, thực đơn, kho (TV1) |
| UC-15 | Tích điểm và dùng voucher | TV2 | Khách hàng, Thu ngân thanh toán | Có: gắn tài khoản, so ưu đãi, cộng điểm và đổi trạng thái voucher trong giao dịch thanh toán | — |
| UC-16 | Đặt bàn online | TV2 | Khách hàng, Thu ngân phụ trách bàn, Quản lý ca | — | Xác nhận và chọn bàn theo QT-BG-01, QT-BG-02 (NV01, TV1) |
| UC-17 | Gọi món qua QR tại bàn | TV2 | Khách hàng, Phục vụ | Có: kiểm tra và giữ tồn nhiều dòng, chờ phục vụ xác nhận | Giữ tồn (NV02), xác nhận dòng và màn hình bếp (NV01, TV1) |
| UC-18 | Phát voucher cho khách quen | TV2 | Chủ quán | Có: đợt phát nhiều khách theo điều kiện lọc, bớt hoặc thêm đích danh | — |

Sơ đồ use case và sơ đồ hoạt động của 18 use case: [Sơ đồ use case và sơ đồ hoạt động](../design/so-do-use-case-va-hoat-dong.md).

### 8.3. Quy tắc nghiệp vụ liên phân hệ

| Quy tắc | Phân hệ TV2 | Phân hệ TV1 | Nội dung nối |
| --- | --- | --- | --- |
| QT-HD-01 | 03 Hóa đơn | 01 Gọi món | Hóa đơn chỉ lập từ order đang mở của bàn. Dòng đã hủy hoặc đã trả lại không vào hóa đơn. |
| QT-HD-06, QT-KH-03 | 03 Hóa đơn | 02 Kho | Khi hóa đơn thanh toán, kho bị trừ theo định mức của từng món. Hoàn tiền món chưa phục vụ thì hoàn nhập kho. |
| QT-HD-10, QT-BG-05, QT-BG-13 | 03 Hóa đơn | 01 Bàn | Gộp bàn gộp order nên chỉ có một hóa đơn; tách bàn mở order mới; khách cùng bàn trả riêng thì tách hóa đơn, bàn chỉ `Chờ dọn` khi mọi hóa đơn tách đã thanh toán. |
| QT-BG-07 | 03 Hóa đơn | 01 Bàn | Bàn chỉ về `Chờ dọn` rồi `Trống` sau khi hóa đơn đã thanh toán đủ. |
| QT-HD-12 | 03 Hóa đơn | 01 Bàn và gọi món, 02 Kho | Khách bỏ về không trả tiền: phục vụ hoặc thu ngân báo, quản lý ca duyệt, order đóng, món đã làm ghi hao hụt, khoản mất vào báo cáo thất thoát. |
| QT-BG-11, QT-HD-09, QT-HD-11 | 03 Hóa đơn | 01 Đặt phòng VIP | Cọc decor thu theo đặt phòng VIP, giữ hoặc hoàn theo người hủy và thời điểm hủy (quán hủy thì luôn hoàn; hoàn bằng phiếu hoàn cọc riêng); khi tiệc thanh toán, phí decor và trừ cọc tự vào hóa đơn của phòng. |
| QT-BG-09, QT-BC-05 | 04 Báo cáo | 01 Gọi món | Thời gian ra món của từng dòng được tổng hợp thành báo cáo món trễ hạn theo món, bếp và khung giờ. |
| QT-NV-04, QT-NV-06 | 04 Nhân viên | 01 Bàn và gọi món, 02 Kho, 03 Thu ngân | Chỉ nhân viên có ca đang hiệu lực (ca A, ca B, ca kho, ca bếp trưởng hoặc danh sách đóng quán) và đã chấm công vào mới thao tác được. Vai phụ trách bàn hoặc thanh toán của thu ngân và khu vực của phục vụ lấy từ lịch ca, quyết định ai được xếp bàn và gọi món cho bàn nào. |
| QT-BC-02, QT-BC-03 | 04 Báo cáo | 01, 02 | Món bán chạy tính từ hóa đơn đã thanh toán theo danh mục món. Tồn kho báo cáo theo phiếu kho và kiểm kê đã duyệt. |
| QT-BC-06, QT-KQ-09 | 04 Báo cáo, 05 Khách hàng | 01 Gọi món, 02 Thực đơn | Sau khi chốt báo cáo ngày, danh sách món bán chạy hiển thị được lập từ hóa đơn đã thanh toán, chỉ gồm món `Đang bán` trên thực đơn (chủ quán ẩn món trên form món F1.3.2), rồi hiện ở app khách (kèm dòng lý do) và app gọi món của phục vụ. |
| QT-KQ-07, QT-BG-01, QT-BG-02 | 05 Khách hàng | 01 Bàn | Khách gửi yêu cầu đặt bàn online nhưng không chọn bàn; người có quyền xếp loại bàn đó xác nhận và chọn bàn như đặt bàn qua điện thoại. |
| QT-KQ-08, QT-BG-03, QT-BG-08, QT-KH-06 | 05 Khách hàng | 01 Gọi món, 02 Kho | Dòng khách gọi qua QR được kiểm tra và giữ tồn khi gửi, chờ phục vụ khu vực xác nhận rồi mới lên bếp; từ chối thì trả tồn giữ. |

### 8.4. Báo cáo và form nghiệp vụ dự kiến

Checklist yêu cầu ≥5 báo cáo (mỗi thành viên ≥2, ít nhất 1 báo cáo tổng hợp liên phân hệ), ≥9 form nghiệp vụ (mỗi thành viên ≥4) và ≥4 form Master-Detail (mỗi thành viên ≥2). Bảng dưới là phương án dự kiến từ khảo sát, sẽ chốt ở giai đoạn thiết kế.

**Báo cáo**

| Báo cáo | Thành viên | Nguồn dữ liệu | Liên phân hệ |
| --- | --- | --- | --- |
| F1.4.12 Thẻ kho, nhập–xuất–tồn theo nguyên liệu (YC-KH-05) | TV1 | Phiếu nhập, xuất, điều chỉnh (NV02) | — |
| F1.4.14 Hủy hàng tươi và giờ hết tồn (YC-KH-09) | TV1 | Phiếu hủy cuối ngày, giờ hết tồn khả dụng (NV02) | — |
| F1.6.9 Bảng công tháng (YC-NV-03) | TV2 | Chấm công, lịch ca (NV04) | — |
| F1.8.10 Khách hàng thân thiết (YC-KQ-08) | TV2 | Tài khoản, sổ điểm, voucher (NV05), hóa đơn (NV03) | — |
| F1.7.1 Doanh thu (YC-BC-01) | TV2 | Hóa đơn, hoàn tiền (NV03) | — |
| F1.7.2 Món bán chạy (YC-BC-02) | TV2 | Hóa đơn (NV03), thực đơn (NV02) | Có |
| F1.7.3 Tồn kho tổng hợp và giá trị tồn (YC-BC-03) | TV2 | Thẻ kho, kiểm kê (NV02) | Có |
| F1.7.4 Kiểm soát thất thoát (YC-BC-04) | TV2 | Hủy món, khách trả món (NV01), phiếu hủy và kiểm kê (NV02), giảm giá, hoàn tiền, khách bỏ về, chốt ca (NV03) | Có, báo cáo tổng hợp |
| F1.7.5 Thời gian ra món (YC-BC-06) | TV2 | Dòng order, nhật ký gọi bị chặn (NV01) | Có |

F1.4.12 phục vụ thủ kho theo dõi chi tiết từng nguyên liệu; F1.7.3 phục vụ chủ quán xem tổng hợp giá trị tồn và chênh lệch chờ duyệt. Danh sách lô cận hạn và hết hạn (F1.4.13, YC-KH-08) là màn tra cứu làm việc hằng ngày nên không tính là báo cáo.

**Form nghiệp vụ** (MD là form Master-Detail)

Bảng chọn các form nghiệp vụ chính để đối chiếu checklist. Toàn bộ 78 form theo BFD ở [Sơ đồ phân rã chức năng](bfd-phan-ra-chuc-nang.md) mục 5.1.

| Thành viên | Form nghiệp vụ |
| --- | --- |
| TV1 | Sơ đồ bàn và xếp bàn (F1.1.1). Phiếu đặt bàn (F1.1.2). Order – dòng order, **MD** (F1.2.2). Màn hình chế biến bếp và bar (F1.2.4). Đặt phòng VIP – phụ kiện decor đã chọn, **MD** (F1.1.5). Gói decor – danh mục vật tư, **MD** (F1.1.9). Món – định mức nguyên liệu, **MD** (F1.3.4). Phiếu nhập – dòng nhập theo lô, **MD** (F1.4.4). Biên bản kiểm kê – dòng kiểm kê, **MD** (F1.4.10). |
| TV2 | Hóa đơn – dòng hóa đơn, **MD** (F1.5.1). Thanh toán – các khoản thanh toán, **MD** (F1.5.3). Phiếu hoàn tiền – dòng hoàn, **MD** (F1.5.6). Phiếu thu cọc (F1.5.7). Phiếu hoàn cọc (F1.5.8). Phiếu chốt ca – tổng theo phương thức, **MD** (F1.5.9). Chương trình giảm giá (F1.5.10). Lịch ca tuần – dòng phân ca có vai và khu vực, **MD** (F1.6.2). Chấm công (F1.6.6). Đặt bàn online (F1.8.4). Gọi món qua QR – dòng order, **MD** (F1.8.5). Đợt phát voucher – khách nhận, **MD** (F1.8.9). |

TV1 có 9 form (6 MD), TV2 có 12 form (7 MD), tổng 21 form, 13 Master-Detail.

### 8.5. Ứng viên thực thể và quan hệ n–n

Danh sách rút từ dữ liệu đầu vào và đầu ra (mục 4–5) của các nghiệp vụ, dùng làm điểm xuất phát cho ERD (checklist mục 3.2: ≥3 quan hệ n–n có thuộc tính). Thiết kế đã chốt ở [Thiết kế cơ sở dữ liệu](../design/thiet-ke-co-so-du-lieu.md). Tên và thuộc tính sẽ chốt ở giai đoạn thiết kế.

**Thực thể**

| Nhóm | Thực thể | Thành viên |
| --- | --- | --- |
| Bàn và đặt bàn | Khu vực, Bàn, Đặt bàn, Gói decor, Phụ kiện decor, Yêu cầu decor, Việc decor | TV1 |
| Gọi món | Order, Dòng order, Nhật ký gọi món bị chặn | TV1 |
| Thực đơn | Nhóm món, Món, Giá bán theo hiệu lực | TV1 |
| Kho | Nguyên liệu (loại tươi, có hạn sử dụng, vật tư), Nhà cung cấp, Lô hàng, Phiếu nhập, Phiếu xuất và hủy, Phiếu xuất vật tư decor, Biên bản kiểm kê, Phiếu điều chỉnh | TV1 |
| Hóa đơn và thanh toán | Hóa đơn, Dòng hóa đơn, Phương thức thanh toán, Chương trình giảm giá, Phụ thu, Phiếu hoàn tiền, Phiếu thu cọc, Phiếu hoàn cọc, Phiếu chốt ca | TV2 |
| Nhân viên | Nhân viên, Tài khoản, Vai trò, Ca, Đăng ký ca, Lịch ca, Phiếu đổi ca, Chấm công, Danh sách đóng quán | TV2 |
| Báo cáo | Báo cáo ngày đã chốt (số liệu chốt, ghi chú) | TV2 |
| Khách hàng thân thiết | Tài khoản khách, Chính sách điểm, Hạng thành viên, Mẫu voucher, Voucher, Giao dịch điểm, Đợt phát voucher, Yêu cầu đặt bàn online | TV2 |

**Quan hệ n–n có thuộc tính**

| Quan hệ | Bảng liên kết | Thuộc tính của liên kết | Quy tắc | Thành viên |
| --- | --- | --- | --- | --- |
| Món – Nguyên liệu | Định mức | Lượng dùng cho một đơn vị món | QT-TD-02 | TV1 |
| Order – Món | Dòng order | Số lượng gọi, số lượng tính, giá lúc gọi, giờ gọi, ghi chú, trạng thái, lượng đang giữ tồn | QT-BG-03, 04, 06 | TV1 |
| Phiếu nhập – Nguyên liệu | Dòng nhập (theo lô) | Số lượng, đơn giá, mã lô, hạn sử dụng | QT-KH-01, 07 | TV1 |
| Biên bản kiểm kê – Nguyên liệu | Dòng kiểm kê | Tồn sổ sách, số thực tế, chênh lệch, lý do, người đếm, người duyệt | QT-KH-04 | TV1 |
| Gói decor – Nguyên liệu (vật tư) | Danh mục vật tư của gói | Số lượng mỗi lần dùng | QT-KH-12 | TV1 |
| Yêu cầu decor – Phụ kiện decor | Phụ kiện đã chọn | Số lượng, giá lúc đặt | QT-BG-10 | TV1 |
| Hóa đơn – Phương thức thanh toán | Khoản thanh toán | Số tiền, mã giao dịch, tiền khách đưa | QT-HD-04 | TV2 |
| Hóa đơn – Dòng order | Dòng hóa đơn | Số lượng tính vào hóa đơn (một dòng order có thể chia cho nhiều hóa đơn tách), đơn giá, phần giảm giá và phụ thu được phân bổ | QT-HD-01, 10 | TV2 |
| Ngày kinh doanh (danh sách đóng quán) – Nhân viên | Dòng danh sách đóng quán | Việc được giao, giờ xong việc | QT-NV-04 | TV2 |
| Nhân viên – Ca | Lịch ca | Ngày, vị trí, vai trong ca, khu vực phụ trách | QT-NV-02, 06 | TV2 |
| Nhân viên – Vai trò | Phân quyền | Quyền bổ sung (bếp trưởng) | QT-NV-01 | TV2 |
| Tài khoản khách – Mẫu voucher | Voucher | Mã voucher, nguồn phát, ngày phát, hạn dùng, trạng thái, hóa đơn đã dùng | QT-KQ-05, 06 | TV2 |
| Đợt phát voucher – Tài khoản khách | Dòng đợt phát | Voucher được phát, đã gửi thông báo | QT-KQ-05 | TV2 |

Mỗi thành viên có từ 4 quan hệ n–n có thuộc tính trở lên, vượt mức ≥3 của checklist cho cả nhóm.

## 9. Phạm vi hệ thống mới

**Trong phạm vi**

| Nội dung | Phạm vi |
| --- | --- |
| Đơn vị sử dụng | Một quán, một cơ sở, dữ liệu theo ngày kinh doanh |
| Nghiệp vụ | 5 nghiệp vụ ở mục 2 (01–05), cùng quản trị tài khoản và danh mục (F1.0) |
| Người dùng | Nhân viên quán qua 5 hệ thống con nhân viên ở mục 5. Một người kiêm nhiều vai trò được cấp nhiều vai trò. Khách hàng dùng hệ thống con Khách hàng, có hoặc không có tài khoản (§5.6). |
| Đầu ra cho khách | Hóa đơn tạm và hóa đơn thanh toán in tại quán; app web của khách: điểm, hạng, voucher, lịch sử hóa đơn, đặt bàn, gọi món qua QR |

**Ngoài phạm vi**

| Nội dung | Lý do hoặc cách xử lý |
| --- | --- |
| Thanh toán trực tuyến trên app khách | Khách vẫn thanh toán tại quầy hoặc tại bàn qua thu ngân (NV03). |
| Ứng dụng cài đặt trên kho ứng dụng, kết nối Zalo OA hoặc mạng xã hội | App khách là web chạy trên trình duyệt điện thoại (YC-KQ-01). |
| Giao hàng, kết nối ứng dụng giao đồ ăn | Quán chỉ phục vụ tại chỗ trong kịch bản. |
| Tính lương, bảo hiểm, hợp đồng lao động | NV04 chỉ tổng hợp giờ công làm căn cứ. |
| Kế toán tài chính, sổ sách thuế, hóa đơn điện tử | Cần xác minh với chủ quán theo quy định hiện hành. Hệ thống chỉ in hóa đơn bán hàng nội bộ. |
| Kết nối máy POS ngân hàng, cổng thanh toán | Thu ngân ghi nhận và đối chiếu thủ công theo mã hóa đơn. |
| Nhiều chi nhánh | Quán có một cơ sở. |

## 10. Yêu cầu phi chức năng

| Mã | Nhóm | Yêu cầu |
| --- | --- | --- |
| NFR-01 | Phân quyền | Mỗi người dùng chỉ thấy và thao tác chức năng của vai trò được cấp, trong ca đang hiệu lực. Tài khoản máy chỉ mở chức năng của máy, ca và vai trong ca xét theo người trực máy (QT-NV-07). Quyền kiểm tra ở tầng nghiệp vụ, không chỉ ẩn nút. Sáu vai trò theo QT-NV-01, phân biệt thẩm quyền chủ quán và quản lý ca; vai và khu vực trong ca theo QT-NV-06. |
| NFR-02 | Bảo mật | Mật khẩu lưu dạng băm. Tài khoản khóa khi nhân viên nghỉ việc. Tài khoản máy chỉ đăng nhập được trên thiết bị chủ quán đã gắn. Máy dùng chung (máy thu ngân, máy phục vụ, máy kho) tự khóa màn hình sau 15 phút không thao tác, mở lại bằng mã PIN của người trực; máy chấm công tự quay về màn chấm công. Ngoại lệ: màn hình bếp và bar là thiết bị cố định, luôn bật trong giờ phục vụ, nên không tự khóa khi không thao tác; máy chỉ mở chức năng của hệ thống con Bếp và quầy bar (mục 5.3) và đòi chọn người trực mới khi ca của người trực hết hiệu lực (QT-NV-04). Mọi thao tác ghi theo người trực máy hoặc người đăng nhập tài khoản cá nhân (NFR-03, QT-NV-07). |
| NFR-03 | Truy vết | Không xóa cứng order, hóa đơn, phiếu kho, chấm công. Mọi hủy, sửa, giảm giá, hoàn tiền lưu người làm, người duyệt, lý do, thời điểm. |
| NFR-04 | Toàn vẹn giao dịch | Gọi nhiều món, chuyển/gộp bàn, thanh toán (hóa đơn + trừ kho + giải phóng bàn), nhập kho nhiều dòng, kiểm kê thành công trọn vẹn hoặc hoàn tác toàn bộ. |
| NFR-05 | Đồng thời | Nhiều phục vụ thao tác cùng lúc. Hai người không thể mở cùng một bàn hoặc thanh toán cùng một order hai lần. |
| NFR-06 | Hiệu năng | Phiếu chế biến hiện ở bếp và bar trong vòng 3 giây sau khi gọi. Kiểm tra tồn khi gửi món không quá 1 giây. Lập hóa đơn một bàn ≤ 2 giây. Báo cáo một tháng không treo giao diện. |
| NFR-07 | Cấu hình | Giờ hoạt động, ngày kinh doanh, ngưỡng duyệt giảm giá, ngưỡng chênh lệch kiểm kê, phụ thu được cấu hình, không sửa chương trình. Tham số chung lưu trong cơ sở dữ liệu, chủ quán sửa trên form F1.0.6, mỗi lần sửa có nhật ký (người, giờ, giá trị cũ và mới). |
| NFR-08 | Định dạng | Tiền dạng `#,##0` đồng, ngày `dd/MM/yyyy`, giờ `HH:mm`. In hóa đơn khổ 80 mm không lỗi phông tiếng Việt. |
| NFR-09 | Tính dễ dùng | Màn hình phục vụ dùng tốt trên máy tính bảng, thao tác gọi một món không quá 3 chạm. |
| NFR-10 | Dữ liệu khách hàng | Chỉ lưu số điện thoại, họ tên, ngày sinh khi khách đồng ý điều khoản. Nhân viên chỉ thấy số điện thoại khách đã che một phần, trừ chủ quán và người có quyền xử lý đặt bàn đó, vì phải gọi báo khách (thu ngân phụ trách bàn với bàn thường, quản lý ca với phòng VIP; QT-KQ-07). Khách xóa tài khoản thì xóa thông tin cá nhân, giữ hóa đơn không còn liên kết (QT-KQ-01). Cần xác minh với quy định bảo vệ dữ liệu cá nhân hiện hành. |
| NFR-11 | Web khách | Web của quán cho khách chạy trên trình duyệt, không cần cài đặt, đặt bàn và gọi món qua QR không cần tài khoản, mở thực đơn qua QR trong ≤ 3 giây. Phiên gọi món qua QR chỉ thao tác được trên order đang mở của bàn (QT-KQ-08). |
