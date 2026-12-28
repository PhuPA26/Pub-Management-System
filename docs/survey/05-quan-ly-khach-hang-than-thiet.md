# 05. Quản lý khách hàng thân thiết

> Hiện trạng mô phỏng tại Quán nhậu Sông Quê (tên giả định) theo kịch bản ở [README §1](README.md#1-thông-tin-khảo-sát). Mục 3 mô tả cách quán đang làm trong kịch bản. Mục 4 là quy trình thiết kế lại cho hệ thống mới, theo cách trình bày của [NV01](01-quan-ly-ban-va-goi-mon.md). Cột **Loại** ở mục 8 và nhãn *(giả định)* theo quy ước ở NV01. Phụ trách: TV2.

## 1. Mục đích nghiệp vụ

Nhận diện khách quen bằng dữ liệu thay vì trí nhớ của nhân viên, ghi nhận chi tiêu của từng khách để tích điểm và xếp hạng, trao ưu đãi cho khách quen bằng voucher có kiểm soát thay cho giảm giá miệng. Tài khoản khách cũng là cửa để khách tự đặt bàn và tự gọi món tại bàn, giảm tải cho thu ngân và phục vụ giờ cao điểm.

Trong hệ thống mới, nghiệp vụ được thiết kế lại theo bốn ý chính:

1. **Tài khoản khách hàng.** Khách tự đăng ký trên app web bằng số điện thoại. Mỗi tài khoản có điểm, hạng thành viên, lịch sử hóa đơn và ví voucher. Khách quen là khách có hạng từ Bạc trở lên, hệ thống tự xét theo chi tiêu.
2. **Tích điểm và voucher tại quầy.** Thu ngân gắn tài khoản khách vào hóa đơn trước khi thanh toán. Hóa đơn thanh toán thì khách được cộng điểm; khách dùng voucher trong ví để được giảm giá, không cộng dồn với chương trình giảm giá.
3. **Đặt bàn online.** Khách gửi yêu cầu đặt bàn hoặc phòng VIP trên app. Người có quyền xếp loại bàn đó vẫn là người xác nhận và chọn bàn (QT-BG-01).
4. **Gọi món qua QR tại bàn.** Khách quét mã QR ở bàn đã được xếp để gọi món. Món vẫn được kiểm tra và giữ tồn như khi phục vụ gọi (QT-BG-03), và chỉ lên bếp khi phục vụ khu vực xác nhận.

## 2. Đối tượng tham gia

Bảng dưới mô tả công việc trong hệ thống mới *(đề xuất)*. Cách các đối tượng đang làm theo hiện trạng nằm ở mục 3.

| Đối tượng | Công việc trong hệ thống mới |
| --- | --- |
| Khách hàng | Đặt bàn online và gọi món qua QR tại bàn, không cần tài khoản. Khách muốn tích điểm thì đăng ký thành viên bằng số điện thoại và mật khẩu, rồi xem điểm, hạng, lịch sử, ví voucher, đổi điểm lấy voucher, đưa mã QR thành viên khi thanh toán. |
| Thu ngân thanh toán | Gắn tài khoản khách vào hóa đơn, áp voucher, tạo nhanh tài khoản bằng số điện thoại cho khách chưa có app. |
| Thu ngân phụ trách bàn | Xác nhận yêu cầu đặt bàn thường gửi từ app, chọn bàn hoặc từ chối có lý do. |
| Phục vụ | Xác nhận hoặc từ chối các dòng món khách gọi qua QR ở bàn thuộc khu vực mình. |
| Quản lý ca | Xác nhận yêu cầu đặt phòng VIP gửi từ app, hoàn thiện yêu cầu decor nếu có. |
| Chủ quán | Ban hành chính sách điểm, hạng thành viên, mẫu voucher; lập đợt phát voucher cho khách quen; xem báo cáo khách hàng thân thiết. |

## 3. Quy trình nghiệp vụ hiện tại

| Bước | Ai, ở đâu và khi nào | Công việc và cách thực hiện | Kết quả |
| --- | --- | --- | --- |
| 1. Nhận diện khách quen | Quản lý ca, chủ quán, thu ngân lâu năm, khi khách đến | Nhận mặt, nhớ tên hoặc số điện thoại. Số điện thoại khách quen nằm trong danh bạ và Zalo cá nhân của quản lý ca hoặc chủ quán. | Biết "đây là khách quen" nếu người nhớ đang có mặt. |
| 2. Đặt bàn | Khách quen gọi hoặc nhắn Zalo thẳng cho quản lý ca | Quản lý ca giữ bàn đẹp, ghi sổ đặt bàn hoặc báo thu ngân. | Bàn được giữ, nhưng thu ngân có thể không biết. |
| 3. Ưu đãi khi thanh toán | Quản lý ca báo thu ngân | Giảm vài phần trăm hoặc bớt số lẻ theo lời quản lý ca, có khi tặng đĩa lạc hoặc vài chai bia. Thu ngân ghi lý do "khách quen". | Giảm giá ngoài chương trình, mức giảm tùy người. |
| 4. Chăm sóc | Chủ quán, không định kỳ | Nhắn Zalo chúc sinh nhật hoặc báo chương trình mới cho những khách mình nhớ. | Không có danh sách, không đo được hiệu quả. |

```mermaid
flowchart LR
    A["Khách đến"] --> B{"Có người nhận ra khách quen?"}
    B -- "Không" --> C["Tính tiền như khách vãng lai"]
    B -- "Có" --> D["Quản lý ca báo thu ngân giảm giá"]
    D --> E["Thu ngân giảm theo lời, ghi lý do khách quen"]
    C --> F["Khách về, không lưu chi tiêu"]
    E --> F
```

### 3.1. Hạn chế của quy trình hiện tại

| # | Hạn chế | Hậu quả |
| ---: | --- | --- |
| H1 | Khách quen nhận diện bằng trí nhớ và danh bạ cá nhân | Quản lý ca nghỉ hoặc nghỉ việc là mất thông tin khách. Khách quen đến ca khác không được nhận ra. |
| H2 | Ưu đãi khách quen là giảm giá miệng | Mức giảm tùy người, không có tiêu chí. Sổ bàn giao chỉ ghi lý do "khách quen", chủ quán không kiểm tra được ai thật là khách quen. |
| H3 | Không lưu chi tiêu theo khách | Không biết khách nào chi nhiều, bao lâu chưa quay lại, chương trình nào kéo khách về. |
| H4 | Đặt bàn và gọi món phụ thuộc hoàn toàn vào nhân viên | Giờ cao điểm khách gọi điện không ai nghe, khách ngồi chờ phục vụ tới ghi món. |

**Câu hỏi xác minh khi phỏng vấn chủ quán**

- Chủ quán muốn thưởng khách quen theo tiêu chí nào: số lần ghé, tổng chi tiêu hay cả hai? Mức nào thì được coi là khách quen? (QT-KQ-04 đang giả định theo chi tiêu 12 tháng.)
- Tỷ lệ tích điểm và giá trị đổi điểm bao nhiêu là hợp lý so với biên lợi nhuận? Điểm có hết hạn không?
- Voucher có được dùng cùng chương trình giảm giá đang chạy không? (Nhóm đã chốt: không cộng dồn, QT-KQ-06.)
- Quán có sẵn sàng in mã QR tại từng bàn, và chịu chi phí gửi mã xác nhận qua SMS khi khách đăng ký hoặc quên mật khẩu không?
- Khách gọi món qua QR thì phục vụ có cần xác nhận từng lần không, hay chỉ xác nhận lần đầu của lượt khách?
- Khách có được tự hủy đặt bàn trên app không? Khách hủy nhiều lần hoặc đặt mà không đến thì xử lý thế nào?
- Quán có cần khách đồng ý cho lưu số điện thoại và ngày sinh không, lưu bao lâu? Khách xin xóa tài khoản thì làm gì với lịch sử?

## 4. Quy trình thiết kế lại cho hệ thống mới *(đề xuất)*

### 4.1. Đăng ký tài khoản và nhận diện khách quen

| Bước | Ai | Công việc trên hệ thống | Kết quả |
| --- | --- | --- | --- |
| 1. Đăng ký | Khách muốn tích điểm, trên web của quán (quét QR ở bàn hoặc quầy) | Nhập số điện thoại, nhận mã xác nhận qua SMS, đặt mật khẩu, nhập họ tên, ngày sinh (tùy chọn), đồng ý điều khoản dữ liệu. Lần sau đăng nhập bằng số điện thoại và mật khẩu (QT-KQ-01). | Tài khoản `Hoạt động`, hạng Thành viên. |
| 1b. Tạo nhanh tại quầy | Thu ngân thanh toán | Khách chưa đăng ký thì thu ngân nhập số điện thoại để tạo tài khoản và tích điểm ngay. Khách kích hoạt sau bằng cách tự đăng ký đúng số đó (xác nhận SMS, đặt mật khẩu). | Tài khoản `Chưa kích hoạt`, vẫn tích điểm. |
| 2. Xét hạng | Hệ thống, ngày 1 hằng tháng | Tính chi tiêu 12 tháng gần nhất, xếp hạng Thành viên, Bạc, Vàng. Khách lên hạng nhận voucher theo mẫu (QT-KQ-04, 05). | Khách quen (Bạc, Vàng) được nhận diện tự động. |

### 4.2. Tích điểm và dùng voucher khi thanh toán

| Bước | Ai | Công việc trên hệ thống | Kết quả |
| --- | --- | --- | --- |
| 1. Gắn khách | Thu ngân thanh toán trên hóa đơn bàn | Quét mã QR thành viên trong tài khoản của khách hoặc nhập số điện thoại. Hệ thống hiện tên, hạng, điểm, voucher dùng được. Order khách gọi qua QR khi đã đăng nhập thì đã gắn sẵn. | Hóa đơn gắn một tài khoản. |
| 2. Chọn ưu đãi | Khách chọn voucher, hệ thống so sánh | Hệ thống so số tiền giảm của chương trình đủ điều kiện với của voucher khách chọn, áp mức có lợi hơn cho khách (QT-KQ-06). | Hóa đơn tạm có một ưu đãi. |
| 3. Thanh toán | Thu ngân thanh toán | Thanh toán như QT-HD-06. Trong cùng giao dịch: cộng điểm, voucher đã áp chuyển `Đã dùng`. | Khách thấy điểm mới trên app. |

```mermaid
flowchart LR
    A["Thu ngân mở hóa đơn bàn"] --> B["Quét QR thành viên / nhập SĐT"]
    B --> C{"Khách chọn voucher?"}
    C -- "Không" --> D["Áp chương trình nếu đủ điều kiện"]
    C -- "Có" --> E{"Voucher lợi hơn chương trình?"}
    E -- "Có" --> F["Áp voucher"]
    E -- "Không" --> D
    D --> G["Thanh toán: cộng điểm, voucher Đã dùng"]
    F --> G
```

### 4.3. Đặt bàn online

| Bước | Ai | Công việc trên hệ thống | Kết quả |
| --- | --- | --- | --- |
| 1. Gửi yêu cầu | Khách trên web của quán, không cần tài khoản | Chọn ngày giờ, số khách, khu vực (tầng 1, sân, phòng VIP), nhập họ tên, số điện thoại, ghi chú; thành viên đã đăng nhập thì được điền sẵn. Phòng VIP có thể chọn gói decor; hệ thống kiểm tra thời gian đặt trước tối thiểu (QT-BG-10). | Yêu cầu `Chờ xác nhận`. |
| 2. Xác nhận | Thu ngân phụ trách bàn (bàn thường) hoặc quản lý ca (phòng VIP) | Chọn bàn theo QT-BG-01, QT-BG-02 hoặc từ chối có lý do. Quản lý ca hoàn thiện yêu cầu decor (phụ kiện, chữ, màu) như NV01 §4.4. | Đặt bàn `Chờ đến`, bàn `Đã đặt`; báo khách qua số điện thoại đã để lại. |
| 3. Cọc decor | Khách chuyển khoản theo QR, thu ngân thanh toán ghi nhận | Lập phiếu thu cọc theo QT-HD-09. | Yêu cầu decor `Đã xác nhận`. |

### 4.4. Gọi món qua QR tại bàn

| Bước | Ai | Công việc trên hệ thống | Kết quả |
| --- | --- | --- | --- |
| 1. Quét mã | Khách tại bàn | Mã QR của bàn chỉ mở thực đơn khi bàn `Đang phục vụ` và có order mở; phiên gọi món gắn với order đó. Thực đơn mở đầu bằng nhóm **Bán chạy**, mỗi món kèm một dòng lý do có số liệu (QT-KQ-09). | Thực đơn đang bán. |
| 2. Gửi món | Khách | Chọn món, số lượng, ghi chú, gửi. Hệ thống kiểm tra và giữ tồn như QT-BG-03; dòng thiếu tồn bị chặn ngay. | Dòng order `Chờ xác nhận`. |
| 3. Xác nhận | Phục vụ khu vực trên app | Xem dòng mới của bàn, xác nhận hoặc từ chối. | Dòng `Chờ làm`, lên màn hình bếp và bar kèm hạn ra món. |
| 4. Theo dõi | Khách | Xem order và tạm tính, bấm "Gọi thanh toán" để báo phục vụ. | Phục vụ đếm vỏ và yêu cầu thanh toán như QT-BG-07. |

### 4.5. Thiết kế mới giải quyết các hạn chế như thế nào

| Hạn chế | Cách hệ thống mới giải quyết |
| --- | --- |
| H1. Khách quen nằm trong trí nhớ và danh bạ cá nhân | Tài khoản khách theo số điện thoại thuộc về quán. Hạng thành viên tự xét theo chi tiêu, ca nào cũng thấy (QT-KQ-01, 04). |
| H2. Ưu đãi khách quen là giảm giá miệng | Ưu đãi khách quen chuyển thành voucher do chủ quán ban hành, gắn với một tài khoản, dùng một lần. Lý do "khách quen" không còn dùng cho giảm giá ngoài chương trình (QT-KQ-04, 05, 06). |
| H3. Không lưu chi tiêu theo khách | Mỗi hóa đơn gắn tài khoản lưu chi tiêu, điểm, voucher đã dùng; có báo cáo khách hàng thân thiết (QT-KQ-02, 03). |
| H4. Đặt bàn, gọi món phụ thuộc nhân viên | Khách tự gửi yêu cầu đặt bàn và tự gọi món; nhân viên chỉ xác nhận, vẫn giữ nguyên người có quyền xếp bàn và kiểm tra tồn (QT-KQ-07, 08). |

## 5. Dữ liệu đầu vào

| Nhóm dữ liệu | Trường cần khảo sát | Nguồn |
| --- | --- | --- |
| Tài khoản khách | Số điện thoại, mật khẩu (lưu dạng băm), họ tên, ngày sinh, ngày đăng ký, đồng ý điều khoản, trạng thái | Khách tự nhập, hoặc thu ngân tạo nhanh |
| Chính sách điểm và hạng | Tỷ lệ tích điểm, hạn điểm, ngưỡng chi tiêu từng hạng, kỳ xét hạng | Chủ quán |
| Mẫu voucher | Loại giảm (số tiền hoặc %), mức trần, hóa đơn tối thiểu, phạm vi món, số ngày hiệu lực, nguồn phát, số điểm đổi | Chủ quán |
| Đợt phát voucher | Mẫu voucher, điều kiện chọn khách (hạng, chi tiêu, lần ghé gần nhất), danh sách khách nhận (bớt hoặc thêm đích danh) | Chủ quán |
| Hóa đơn đã thanh toán | Số hóa đơn, tổng phải trả, phí decor, ưu đãi đã áp, hoàn tiền | NV03, chỉ đọc |
| Yêu cầu đặt bàn online | Ngày giờ, số khách, khu vực, gói decor, họ tên, số điện thoại, tài khoản thành viên nếu có, ghi chú | Khách trên web |
| Dòng gọi qua QR | Bàn, món, số lượng, ghi chú, giờ gửi | Khách trên app |
| Bàn, thực đơn, tồn khả dụng | Trạng thái bàn, order mở, món đang bán, số phần còn bán | NV01, NV02, chỉ đọc |
| Danh sách món bán chạy hiển thị | Món, thứ hạng, số lượng 30 ngày, tỷ lệ order có món, hạng trong nhóm món (QT-BC-06) | NV04, chỉ đọc |

## 6. Dữ liệu đầu ra

| Đầu ra | Nội dung chính | Nơi sử dụng |
| --- | --- | --- |
| Hồ sơ khách và hạng | Tài khoản, hạng hiện tại, chi tiêu 12 tháng, lần ghé gần nhất | Thu ngân, quản lý ca, chủ quán |
| Sổ điểm | Từng lần tích, tiêu, trừ do hoàn tiền, hết hạn, kèm hóa đơn tham chiếu | Khách, chủ quán |
| Ví voucher | Voucher đã phát, nguồn, hạn, trạng thái, hóa đơn đã dùng | Khách, thu ngân |
| Yêu cầu đặt bàn online | Trạng thái, bàn được xếp, người xác nhận, lý do từ chối | Khách, thu ngân, quản lý ca (NV01) |
| Dòng order gọi qua QR | Dòng `Chờ xác nhận`, người xác nhận, giờ xác nhận | Phục vụ, bếp và bar (NV01) |
| Báo cáo khách hàng thân thiết | Số thành viên theo hạng, điểm phát và tiêu, voucher phát và dùng, giá trị giảm, doanh thu từ thành viên | Chủ quán (NV04) |

## 7. Biểu mẫu và hồ sơ sử dụng

Hiện trạng chưa có biểu mẫu riêng cho khách quen. Hồ sơ cần thu thập để đối chiếu:

| Mã tham chiếu | Biểu mẫu hoặc hồ sơ | Nội dung cần đối chiếu |
| --- | --- | --- |
| KQ-01 | Danh bạ và nhóm Zalo khách quen của quản lý ca, chủ quán | Có bao nhiêu khách quen, thông tin nào đang được lưu. |
| KQ-02 | Các dòng giảm giá ngoài chương trình lý do "khách quen" trong sổ bàn giao và báo cáo ngày | Mức giảm thường dùng, tần suất. |
| KQ-03 | Thẻ tích điểm, phiếu giảm giá của các quán cùng khu vực (nếu thu thập được) | Tỷ lệ tích điểm, giá trị voucher phổ biến. |

## 8. Quy tắc nghiệp vụ

| Mã | Loại | Quy tắc | Trường hợp cần thử |
| --- | --- | --- | --- |
| QT-KQ-01 | Đề xuất | Tài khoản thành viên chỉ dành cho khách muốn tích điểm và dùng voucher; đặt bàn online (QT-KQ-07) và gọi món qua QR (QT-KQ-08) không cần tài khoản. Mỗi số điện thoại có một tài khoản khách. Khách tự đăng ký bằng số điện thoại, xác nhận bằng mã gửi qua SMS *(giả định)*, và đặt mật khẩu ít nhất 8 ký tự, có cả chữ và số *(giả định)*; đăng nhập bằng số điện thoại và mật khẩu; quên mật khẩu thì đặt lại sau khi xác nhận mã SMS. Thu ngân được tạo nhanh tài khoản `Chưa kích hoạt` bằng số điện thoại: tài khoản này tích điểm được nhưng chỉ dùng điểm và voucher sau khi khách tự đăng ký đúng số đó. Tài khoản khách tách khỏi tài khoản nhân viên (QT-NV-01) và không vào được hệ thống con nào của nhân viên. Khách xóa tài khoản (nhập lại mật khẩu) thì điểm và voucher bị hủy, hóa đơn cũ giữ nguyên nhưng bỏ liên kết với số điện thoại. | Khách đăng ký lại bằng số điện thoại đã có tài khoản `Hoạt động`: bị chặn, chuyển sang đăng nhập. Khách đăng ký số thu ngân đã tạo nhanh ngày 07/11: đăng ký được, giữ 58 điểm đã tích. Khách nhập mật khẩu `12345678`: bị chặn vì không có chữ. |
| QT-KQ-02 | Đề xuất | Tài khoản khách gắn vào hóa đơn trước khi thanh toán, tối đa một tài khoản mỗi hóa đơn. Gắn bằng số điện thoại chỉ để tích điểm; muốn dùng điểm hoặc voucher phải quét mã QR thành viên trên app của khách. Khách cùng bàn muốn tích riêng thì tách hóa đơn (QT-HD-10), mỗi hóa đơn gắn một tài khoản. Không gắn bổ sung sau khi hóa đơn đã thanh toán *(giả định)*. | Hai khách cùng bàn đều có tài khoản, chỉ lập một hóa đơn: chỉ một người được tích điểm. |
| QT-KQ-03 | Đề xuất | Điểm tích = (tổng phải trả − phí decor + phần trừ cọc) ÷ 10.000, làm tròn xuống *(giả định)*, tức tính trên tiền món sau giảm giá và phụ thu, không tính phí decor. Điểm được cộng trong cùng giao dịch thanh toán (QT-HD-06). Phiếu hoàn tiền được duyệt thì trừ điểm theo số tiền hoàn; điểm không đủ thì về 0. Điểm hết hạn sau 12 tháng kể từ ngày tích *(giả định)*. | Nếu hóa đơn B05 (1.018.000) gắn tài khoản: cộng 101 điểm. |
| QT-KQ-04 | Đề xuất | Hạng xét ngày 1 hằng tháng theo chi tiêu 12 tháng gần nhất (tổng phải trả không tính phí decor, đã trừ hoàn tiền): Thành viên dưới 5.000.000, Bạc từ 5.000.000, Vàng từ 20.000.000 *(giả định)*. **Khách quen** là khách hạng Bạc trở lên. Hạng hiện trên hóa đơn bàn và khi xác nhận đặt bàn online. Ưu đãi khách quen chỉ trao qua voucher (QT-KQ-05); giảm giá ngoài chương trình (QT-HD-02) không nhận lý do "khách quen". | Khách đạt 5.200.000 ngày 20/11: lên Bạc ngày 01/12. Quản lý ca đề nghị giảm 10% lý do "khách quen": bị từ chối. |
| QT-KQ-05 | Đề xuất | Voucher phát từ mẫu do chủ quán ban hành, gắn với đúng một tài khoản, dùng một lần, không chuyển nhượng, có hạn dùng. Nguồn phát: đổi điểm (100 điểm lấy voucher 50.000 cho hóa đơn từ 300.000 *(giả định)*, trừ điểm ngay khi đổi), sinh nhật (phát đầu tháng sinh cho tài khoản đã kích hoạt), lên hạng, đợt phát do chủ quán lập: lọc khách theo hạng, chi tiêu hoặc lần ghé gần nhất, rồi bỏ bớt hoặc thêm đích danh từng khách (tìm theo số điện thoại) trước khi phát. Chỉ tài khoản `Hoạt động` nhận được voucher của đợt phát. Phạm vi của voucher là mọi món, chỉ món ăn, chỉ đồ uống hoặc chỉ một nhóm món. | Khách có 80 điểm bấm đổi voucher 100 điểm: bị chặn. Đợt phát lọc được 36 khách, chủ quán bỏ 1 khách và thêm đích danh 1 khách hạng Thành viên: phát 36 voucher. |
| QT-KQ-06 | Đề xuất | Mỗi hóa đơn áp tối đa một ưu đãi: một chương trình giảm giá **hoặc** một voucher, không cộng dồn. Khi khách chọn voucher, hệ thống so số tiền giảm của voucher với chương trình đủ điều kiện (nếu tách hóa đơn thì so với phần chương trình phân bổ cho hóa đơn đó theo QT-HD-10) và áp mức lợi hơn cho khách; voucher không được áp vẫn ở trong ví. Voucher không áp cùng giảm giá ngoài chương trình *(giả định)* và không giảm phí decor; phụ thu tính trên số sau giảm (QT-HD-03). Voucher chuyển `Đang dùng` khi in hóa đơn tạm, `Đã dùng` khi hóa đơn thanh toán, về `Còn hiệu lực` nếu hóa đơn tạm bị hủy. Hoàn tiền không trả lại voucher. | Nếu B05 có voucher 50.000 cho hóa đơn từ 300.000: voucher giảm 50.000 lợi hơn KM-11 giảm 32.000, hóa đơn áp voucher và không áp KM-11. |
| QT-KQ-07 | Đề xuất | Khách gửi yêu cầu đặt bàn online trên web của quán, **không cần tài khoản**: nhập họ tên và số điện thoại; thành viên đã đăng nhập thì được điền sẵn và xem kết quả trong tài khoản. Khách không chọn bàn cụ thể, giờ hẹn cách lúc gửi ít nhất 1 giờ *(giả định)*. Kết quả xác nhận báo qua số điện thoại khách để lại: người xác nhận gọi điện, vì hệ thống chỉ gửi SMS mã xác nhận *(giả định)*, nên người có quyền xử lý loại bàn đó thấy đủ số điện thoại, người khác vẫn thấy số đã che (NFR-10); khách cũng xem được khi tra cứu. Khách không đăng nhập muốn tra cứu hoặc hủy yêu cầu thì nhập số điện thoại và mã xác nhận gửi qua SMS về số đó *(giả định)*, nên người chỉ biết số điện thoại không xem được lịch của khách; thành viên đã đăng nhập xem và hủy ngay trong tài khoản. Yêu cầu bàn thường do thu ngân phụ trách bàn, phòng VIP do quản lý ca xác nhận và chọn bàn theo QT-BG-01, QT-BG-02, hoặc từ chối có lý do. Yêu cầu gửi ngoài giờ mở cửa được xử lý khi ca A bắt đầu. Đặt phòng VIP kèm decor theo QT-BG-10, QT-BG-11; mốc hoàn cọc tính theo giờ khách hủy trên web. | Khách gửi yêu cầu lúc 18:30 cho 19:00: bị chặn. Khách gửi yêu cầu phòng P02 lúc 01:00: chờ quản lý ca ca A xác nhận. Khách không có tài khoản đặt sân 6 người ngày 21/11: gửi được, thu ngân phụ trách bàn xác nhận bàn S04 và báo khách qua số điện thoại. |
| QT-KQ-08 | Đề xuất | Mỗi bàn có mã QR cố định, nhưng chỉ gọi món được khi bàn `Đang phục vụ` và có order mở; phiên gọi món gắn với order đó và hết hiệu lực khi order đóng. Khi khách gửi, mỗi dòng được kiểm tra và giữ tồn như QT-BG-03, rồi ở trạng thái `Chờ xác nhận`. Phục vụ khu vực của bàn (QT-BG-08) xác nhận thì dòng chuyển `Chờ làm` và hạn ra món tính từ giờ xác nhận (QT-BG-09); từ chối thì dòng chuyển `Đã hủy` và trả tồn giữ. Dòng chờ quá 5 phút *(giả định)* được báo quản lý ca. Khách chỉ tự hủy được dòng `Chờ xác nhận`; sau đó hủy theo QT-BG-04 qua phục vụ. Nút "Gọi thanh toán" trên app chỉ báo phục vụ, bàn vẫn do phục vụ chuyển `Chờ thanh toán` (QT-BG-07). | Khách đã thanh toán và rời đi quét lại mã QR của bàn B05: không gọi được vì order cũ đã đóng. |
| QT-KQ-09 | Đề xuất | Thực đơn trên app khách mở đầu bằng nhóm **Bán chạy** lấy từ danh sách món bán chạy hiển thị (QT-BC-06), không có nhóm "Món nên thử" do quán tự chọn. Mỗi món trong nhóm có **một dòng lý do**, hệ thống chọn lý do đầu tiên đúng với món theo thứ tự: (1) thứ hạng 1–3 trong món ăn hoặc đồ uống ("Top 1 món ăn 30 ngày qua"); (2) đứng đầu nhóm món ("Bán chạy nhất nhóm Lẩu"); (3) tỷ lệ order có món, chỉ dùng khi kỳ có từ 100 order đã thanh toán *(giả định)* ("Cứ 10 bàn có 4 bàn gọi", làm tròn xuống); (4) số lượng kèm đơn vị bán ("Đã bán 820 đĩa trong 30 ngày"); (5) món có nhiều hóa đơn của khách quen nhất ("Khách quen gọi lại nhiều nhất"). Dòng lý do luôn có số hoặc thứ hạng và kỳ tính, không dùng lời khen chung. Ở các nhóm món khác, món bán chạy chỉ có nhãn "Bán chạy". Món `Tạm ngưng` trong nhóm hiện là hết món, không gọi được. App phục vụ (F1.2.2) có nhóm lọc Bán chạy và nhãn nhưng không hiện dòng lý do. | Lẩu thái hải sản đứng thứ 4 món ăn nhưng đứng đầu nhóm Lẩu: hiện "Bán chạy nhất nhóm Lẩu". Kỳ mới có 80 order: không dùng lý do tỷ lệ, chuyển sang lý do số lượng. Mực nướng sa tế hết tồn lúc 20:31: vẫn ở nhóm Bán chạy nếu đủ điều kiện, hiện hết món. |

## 9. Yêu cầu đối với hệ thống mới

| Mã | Yêu cầu đề xuất |
| --- | --- |
| YC-KQ-01 | Web cho khách chạy trên trình duyệt, không cần cài đặt: đăng ký thành viên bằng số điện thoại (xác nhận qua SMS) và mật khẩu, đăng nhập bằng số điện thoại và mật khẩu, đặt lại mật khẩu qua SMS, xem điểm, hạng, lịch sử hóa đơn, mã QR thành viên (QT-KQ-01). |
| YC-KQ-02 | Ví voucher: xem voucher còn hạn, đổi điểm lấy voucher theo mẫu (QT-KQ-05). |
| YC-KQ-03 | Trên hóa đơn bàn, gắn tài khoản khách bằng quét QR hoặc số điện thoại, hiện hạng, điểm và voucher dùng được, tự chọn ưu đãi lợi hơn cho khách (QT-KQ-02, 06). |
| YC-KQ-04 | Cộng và trừ điểm, đổi trạng thái voucher trong cùng giao dịch thanh toán hoặc duyệt hoàn tiền (QT-KQ-03, 06, QT-HD-06). |
| YC-KQ-05 | Tự xét hạng hằng tháng, tự phát voucher sinh nhật và lên hạng, chủ quán lập đợt phát voucher cho khách quen theo điều kiện lọc hoặc cho khách chọn đích danh (QT-KQ-04, 05). |
| YC-KQ-06 | Đặt bàn online không cần tài khoản, có xác nhận của người có quyền xếp loại bàn đó, báo kết quả qua số điện thoại khách để lại; tra cứu và hủy bằng số điện thoại kèm mã xác nhận gửi về số đó (QT-KQ-07). |
| YC-KQ-07 | Gọi món qua QR tại bàn có kiểm tra và giữ tồn, dòng chờ phục vụ xác nhận trước khi lên bếp (QT-KQ-08). |
| YC-KQ-08 | Báo cáo khách hàng thân thiết: thành viên theo hạng, khách quen lâu chưa quay lại, điểm phát và tiêu, voucher phát và dùng, giá trị giảm do voucher. |
| YC-KQ-09 | Thực đơn trên app khách có nhóm Bán chạy đứng đầu, mỗi món kèm dòng lý do có số liệu theo QT-KQ-09; nhãn Bán chạy ở các nhóm khác. |
