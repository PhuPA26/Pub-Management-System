# 03. Quản lý hóa đơn và thanh toán

> Hiện trạng mô phỏng tại Quán nhậu Sông Quê (tên giả định) theo kịch bản ở [README §1](README.md#1-thông-tin-khảo-sát). Mục 1–8 mô tả cách quán đang làm trong kịch bản, trừ nội dung có nhãn *(đề xuất)*. Cột **Loại** ở mục 7 theo quy ước ở [NV01](01-quan-ly-ban-va-goi-mon.md). Mục 9 là yêu cầu cho hệ thống mới. Phụ trách: TV2.

## 1. Mục đích nghiệp vụ

Lập hóa đơn cho từng lượt khách từ các món đã gọi, tính đúng tiền gồm giảm giá và phụ thu, nhận thanh toán theo nhiều phương thức, xử lý hoàn tiền khi có sai sót và chốt tiền theo ca. Hóa đơn đã thanh toán là căn cứ của doanh thu (NV04), trừ kho (NV02) và giải phóng bàn (NV01).

## 2. Đối tượng tham gia

| Đối tượng | Công việc |
| --- | --- |
| Khách hàng | Yêu cầu thanh toán, kiểm tra hóa đơn tạm, trả tiền, yêu cầu tách hóa đơn hoặc hoàn tiền. |
| Phục vụ | Báo thu ngân khi khách gọi thanh toán, mang hóa đơn tạm ra bàn, nhận tiền mặt mang về quầy nếu khách không ra quầy. |
| Thu ngân | Lập hóa đơn, áp giảm giá và phụ thu, nhận tiền, in hóa đơn, đối chiếu chuyển khoản, chốt ca. |
| Quản lý ca | Duyệt giảm giá ngoài chương trình, hoàn tiền, nhận bàn giao tiền cuối ca. |
| Chủ quán | Ban hành chương trình giảm giá, mức phụ thu. Xem chênh lệch chốt ca. |

## 3. Quy trình nghiệp vụ hiện tại

| Bước | Ai, ở đâu và khi nào | Công việc và cách thực hiện | Kết quả |
| --- | --- | --- | --- |
| 1. Yêu cầu thanh toán | Phục vụ báo thu ngân khi khách gọi "tính tiền" | Phục vụ đếm lại vỏ chai, đồ uống chưa mở, báo số thực dùng. | Thu ngân biết bàn cần tính. |
| 2. Tổng hợp món | Thu ngân tại quầy | Lấy các liên 3 trong kẹp bàn, nhập từng món vào máy tính tiền, trừ món đã gạch và số chai trả lại. | Hóa đơn tạm. |
| 3. Giảm giá, phụ thu | Thu ngân | Áp chương trình đang chạy. Giảm cho khách quen theo lời quản lý ca. Cộng phụ thu phòng riêng tầng 2 hoặc ngày lễ. Tính tay rồi nhập số tiền giảm. | Tổng phải trả. |
| 4. Khách kiểm tra | Phục vụ mang hóa đơn tạm ra bàn | Khách xem, nếu thắc mắc thì phục vụ về quầy để thu ngân sửa và in lại. | Khách đồng ý. |
| 5. Thanh toán | Thu ngân tại quầy hoặc phục vụ tại bàn | Tiền mặt: đếm, trả tiền thừa. Chuyển khoản: khách quét mã QR của quán, thu ngân xem thông báo trên điện thoại chủ quán hoặc điện thoại quầy. Thẻ: quẹt máy POS. Có thể trả một phần tiền mặt, phần còn lại chuyển khoản. | Hóa đơn in, khách ra về. |
| 6. Hoàn tiền | Thu ngân, quản lý ca, khi tính thừa và khách quay lại hoặc phát hiện ngay | Trả lại tiền mặt, ghi chú vào sổ. Không có phiếu riêng. | Khách nhận lại tiền. |
| 7. Chốt ca | Thu ngân và quản lý ca, cuối ca A (16:00) và cuối ca B (sau 24:00) | Đếm tiền mặt trong két, trừ tiền đầu ca, so với tổng tiền mặt trên máy tính tiền. Cộng chuyển khoản theo thông báo ngân hàng. Ghi sổ bàn giao, quản lý ca ký nhận. | Sổ bàn giao ca, tiền nộp chủ quán. |

```mermaid
flowchart LR
    A["Khách gọi tính tiền"] --> B["Phục vụ đếm vỏ, báo thu ngân"]
    B --> C["Thu ngân gom liên 3, nhập máy"]
    C --> D["Áp giảm giá, phụ thu"]
    D --> E["In hóa đơn tạm"]
    E --> F{"Khách đồng ý?"}
    F -- "Không" --> C
    F -- "Có" --> G["Thanh toán: tiền mặt / CK / thẻ"]
    G --> H["In hóa đơn, khách về"]
    H --> I["Phục vụ dọn bàn"]
    G --> J["Cuối ca: chốt tiền, bàn giao"]
```

**Câu hỏi xác minh khi phỏng vấn chủ quán và thu ngân**

- Quán đang có chương trình giảm giá nào? Điều kiện áp dụng (giờ vàng, hóa đơn tối thiểu, nhóm món)? Có cộng dồn nhiều chương trình không?
- Quản lý ca được giảm tối đa bao nhiêu phần trăm hoặc bao nhiêu tiền? Trên mức đó ai duyệt?
- Mức phụ thu phòng riêng và ngày lễ là bao nhiêu, tính trên tổng hay chỉ món ăn?
- Có làm tròn tiền không? Làm tròn lên hay xuống, đến hàng nghìn hay chục nghìn?
- Khách có thường xin tách hóa đơn hoặc xuất hóa đơn công ty không? Khi tách, khuyến mãi xét trên cả bàn hay từng hóa đơn?
- Chuyển khoản vào tài khoản của ai, thu ngân đối chiếu bằng cách nào?
- Khách chuyển khoản nhưng tiền chưa về, hoặc chuyển nhầm số tiền, nhầm tài khoản thì thu ngân xử lý thế nào? Có cho khách về trước khi thấy thông báo ngân hàng không?
- Khách bỏ về không trả tiền thì ai chịu, ghi nhận ở đâu? Order và nguyên liệu đã dùng xử lý thế nào? (QT-HD-12 đang giả định quản lý ca duyệt, quán chịu khoản mất và ghi vào báo cáo thất thoát.)
- Phục vụ nhận tiền mặt tại bàn mang về quầy: ai đếm, ai ký nhận, nếu lệch thì quy trách nhiệm cho ai?
- Hoàn cọc decor sau nhiều ngày do ai duyệt, hoàn bằng phương thức gì và trong bao lâu? (QT-HD-11 đang giả định hoàn đúng phương thức đã cọc trong 3 ngày.)

## 4. Dữ liệu đầu vào

| Nhóm dữ liệu | Trường cần khảo sát | Nguồn |
| --- | --- | --- |
| Order của bàn | Các dòng món, số lượng, giá tại thời điểm gọi, trạng thái (đã phục vụ, đã hủy, trả lại) | NV01, chỉ đọc |
| Khu vực bàn | Bàn thuộc phòng riêng hay không (để tính phụ thu) | Danh mục bàn |
| Chương trình giảm giá | Tên, điều kiện (hóa đơn tối thiểu, nhóm món, khung giờ), mức giảm (% hoặc số tiền), thời gian hiệu lực | Chủ quán |
| Phụ thu | Loại (phòng riêng, ngày lễ), cách tính, ngày áp dụng | Chủ quán |
| Phí decor và tiền cọc *(đề xuất)* | Yêu cầu decor của đặt phòng VIP, phí decor, các phiếu thu cọc | NV01, chỉ đọc; phiếu thu cọc do thu ngân lập |
| Giảm giá ngoài chương trình | Mức giảm, lý do, người duyệt | Thu ngân đề nghị, quản lý ca duyệt |
| Tài khoản khách và voucher *(đề xuất)* | Tài khoản gắn vào hóa đơn, hạng, điểm, voucher khách chọn | NV05, chỉ đọc; thu ngân gắn tài khoản |
| Thanh toán | Phương thức, số tiền, mã giao dịch (CK, thẻ), tiền khách đưa | Khách, thu ngân |
| Tiền đầu ca | Số tiền mặt lẻ để trả tiền thừa | Quản lý ca giao, thu ngân đếm và xác nhận khi nhận két |

## 5. Dữ liệu đầu ra

| Đầu ra | Nội dung chính | Nơi sử dụng |
| --- | --- | --- |
| Hóa đơn tạm | Bàn, các món, tạm tính, giảm giá, phụ thu, tổng | Khách kiểm tra |
| Hóa đơn thanh toán | Số hóa đơn, ngày kinh doanh, bàn, các món, giảm giá, phụ thu, tổng, phương thức và số tiền, thu ngân, giờ | Khách, lưu tại quán; doanh thu (NV04); trừ kho (NV02) |
| Phiếu hoàn tiền | Hóa đơn gốc, số tiền, lý do, người duyệt, người chi, mã giao dịch | Quản lý, báo cáo thất thoát (NV04) |
| Phiếu thu cọc decor | Đặt phòng, số tiền cọc, phương thức, thu ngân, trạng thái (giữ, trừ vào hóa đơn, hoàn, giữ do hủy muộn) | Quản lý ca, chốt ca, báo cáo (NV04) |
| Phiếu chốt ca | Tổng theo phương thức, tiền mặt hệ thống, tiền mặt thực đếm, chênh lệch, lý do | Quản lý ca, chủ quán |
| Nhật ký giảm giá | Hóa đơn, chương trình hoặc lý do, số tiền giảm, người duyệt | Báo cáo kiểm soát (NV04) |
| Phiếu khách bỏ về *(đề xuất)* | Bàn, order, số tiền không thu được, lý do, người báo, người duyệt | Báo cáo kiểm soát thất thoát (NV04) |

## 6. Biểu mẫu và hồ sơ sử dụng

Phụ lục mô phỏng: [Mẫu 03 · Hóa đơn thanh toán và phiếu chốt ca](forms/mau-03-hoa-don-chot-ca.md).

| Mã tham chiếu | Biểu mẫu hoặc hồ sơ | Nội dung cần đối chiếu |
| --- | --- | --- |
| HD-01 | Hóa đơn in từ máy tính tiền | Thông tin in, cách thể hiện giảm giá và phụ thu. |
| HD-02 | Thông báo chương trình giảm giá | Điều kiện, mức giảm, thời gian. |
| HD-03 | Sổ ghi hoàn tiền (nếu có) | Lý do, người quyết định. |
| HD-04 | Sổ bàn giao ca | Tiền đầu ca, tiền mặt, chuyển khoản, thẻ, chênh lệch, chữ ký. |

## 7. Quy tắc nghiệp vụ

| Mã | Loại | Quy tắc | Trường hợp cần thử |
| --- | --- | --- | --- |
| QT-HD-01 | Hiện trạng có bổ sung | Mỗi order có một hóa đơn (hoặc nhiều nếu tách, QT-HD-10). Hóa đơn lập từ order đang mở, gồm mọi dòng chưa hủy với số lượng sau khi trừ đồ uống trả lại. Thu ngân không thêm hoặc bớt món trên hóa đơn; muốn đổi phải sửa order ở NV01 và lập lại hóa đơn tạm. | Phục vụ báo thêm 2 chai bia sau khi đã in hóa đơn tạm. |
| QT-HD-02 | Hiện trạng có bổ sung | Chương trình giảm giá đang hiệu lực được tự áp khi đủ điều kiện. Mỗi hóa đơn áp tối đa một chương trình (chọn mức có lợi nhất cho khách) *(giả định)*. Voucher của khách thân thiết không cộng dồn với chương trình: hóa đơn áp chương trình hoặc voucher, mức nào lợi hơn cho khách (QT-KQ-06). Giảm giá ngoài chương trình không nhận lý do "khách quen" (QT-KQ-04), cần quản lý ca duyệt, tối đa 20% tổng tạm tính *(giả định)*; trên mức đó chủ quán duyệt. Tổng sau giảm không âm. | Hóa đơn B05 món ăn 640.000, chương trình giảm 5% món ăn với hóa đơn từ 1.000.000. |
| QT-HD-03 | Hiện trạng | Phụ thu phòng riêng 10% *(giả định)* trên tổng tạm tính khi bàn thuộc khu phòng riêng (tầng 2, P01–P04). Xét theo khu vực của bàn, không theo chữ cái đầu của mã bàn. Phụ thu ngày lễ theo danh sách ngày do chủ quán cấu hình. Giảm giá tính trước, phụ thu tính trên số sau giảm *(giả định)*. Mức phụ thu có thể bằng 0 (có khai nhưng không thu thêm). | Phòng P02 ngày 02/09 có cả hai phụ thu. |
| QT-HD-04 | Hiện trạng | Một hóa đơn được trả bằng một hoặc nhiều phương thức. Tổng các khoản thanh toán bằng tổng phải trả. Tiền mặt ghi số khách đưa và tiền thừa. Chuyển khoản và thẻ ghi mã giao dịch. | B05 trả 500.000 tiền mặt, 518.000 chuyển khoản. |
| QT-HD-05 | Hiện trạng có bổ sung | Hóa đơn đã thanh toán không được sửa hoặc xóa. Sai sót xử lý bằng phiếu hoàn tiền tham chiếu hóa đơn gốc, có lý do và quản lý ca duyệt. Hoàn tiền chỉ trong ngày kinh doanh của hóa đơn, quá hạn thì chủ quán duyệt. Tiền hoàn mỗi dòng gợi ý theo phần khách đã trả, làm tròn như QT-HD-08, cả phiếu không vượt số còn lại của hóa đơn. Hoàn tiền đi hai bước *(đề xuất)*: người duyệt **duyệt** phiếu trước, sau đó thu ngân mới **chi tiền** cho khách; hoàn bằng chuyển khoản hoặc thẻ thì nhập mã giao dịch lúc chi. Doanh thu giảm từ lúc duyệt, tiền trừ vào ca của người chi. Phiếu bị từ chối lưu lại lý do và không chi tiền. | Phát hiện tính thừa 1 đĩa nem sau khi khách đã trả. Phiếu hoàn bằng chuyển khoản bị quản lý ca từ chối: chưa có đồng nào chuyển đi. |
| QT-HD-06 | Đề xuất | Khi hóa đơn thanh toán đủ, trong cùng một giao dịch: hóa đơn chuyển `Đã thanh toán`, order đóng, kho bị trừ theo định mức (QT-KH-03), bàn chuyển `Chờ dọn` (QT-BG-07); nếu hóa đơn gắn tài khoản khách thì cộng điểm và voucher đã áp chuyển `Đã dùng` (QT-KQ-03, QT-KQ-06). Lỗi ở bất kỳ bước nào thì hoàn tác toàn bộ. Hoàn tiền món chưa phục vụ thì hoàn nhập kho; hoàn tiền hóa đơn có gắn tài khoản thì trừ điểm theo số tiền hoàn. | Thanh toán B05 khi kho bia đang được kiểm kê. |
| QT-HD-07 | Hiện trạng có bổ sung | Đầu ca quản lý ca **giao tiền đầu ca**, thu ngân đếm két rồi **xác nhận** trên hệ thống *(đề xuất)*; số này không sửa được lúc chốt ca, chưa giao hoặc chưa xác nhận thì không chốt được (vai phụ trách bàn không giữ tiền thì không cần). Chốt ca: tiền mặt hệ thống = tiền đầu ca + tiền mặt thu theo hóa đơn + tiền cọc decor thu bằng tiền mặt − tiền mặt hoàn tiền − tiền cọc hoàn bằng tiền mặt. Cọc thu và hoàn bằng chuyển khoản cộng vào dòng chuyển khoản của ca. Tiền cọc có trong két nhưng không phải doanh thu (QT-HD-09). Chênh lệch với số đếm thực tế phải ghi lý do. Chênh lệch trên 50.000 đồng báo chủ quán. Sau khi chốt, hóa đơn của ca không hoàn tiền được bằng tiền mặt của ca đó. Thu ngân còn được chốt ca trong 30 phút sau giờ kết thúc ca *(giả định)*, chỉ để chốt ca, không thu tiền thêm; quá giờ thì cần có tên trong danh sách đóng quán (QT-NV-04). | Ca B 14/11 thiếu 20.000 đồng. Thu ngân ca A đếm két và chốt ca lúc 16:05: được nhận. |
| QT-HD-08 | Hiện trạng | Tổng phải trả làm tròn đến 1.000 đồng theo quy tắc làm tròn thông thường *(giả định)*. | Giảm 5% của 645.000 = 32.250 → 32.000. |
| QT-HD-09 | Đề xuất | Tiền cọc decor phòng VIP (QT-BG-11) được thu bằng phiếu thu cọc gắn với đặt phòng, chưa tính vào doanh thu cho tới khi tiệc thanh toán. Hóa đơn của phòng tự có dòng **Phí decor** (không áp giảm giá theo chương trình, không tính phụ thu phòng riêng) và dòng **Trừ tiền cọc**. Cọc còn dư sau khi trừ hết hóa đơn (khách đổi sang gói rẻ hơn) thì trả lại khách bằng tiền mặt lúc thanh toán, trừ vào tiền mặt của ca *(giả định)*. Khách hủy và bị giữ cọc thì cọc chuyển thành doanh thu dịch vụ decor của ngày hủy. Hoàn cọc theo QT-HD-11. | Phí decor 900.000, cọc 450.000 thu ngày 10/11, tiệc thanh toán ngày 15/11. |
| QT-HD-10 | Đề xuất | Tách hóa đơn: khách cùng một bàn trả riêng. Thu ngân chia các dòng order, hoặc số lượng của một dòng, thành nhiều hóa đơn; mỗi đơn vị món chỉ vào đúng một hóa đơn và tổng số lượng các hóa đơn bằng số lượng tính tiền của order. Điều kiện chương trình giảm giá xét trên cả order; số tiền giảm (theo chương trình hoặc ngoài chương trình) phân bổ cho từng hóa đơn theo tỷ lệ giá trị món thuộc diện giảm, phần lẻ do làm tròn (QT-HD-08) dồn vào hóa đơn cuối. Phụ thu phòng riêng tính trên từng hóa đơn sau giảm. Phí decor và dòng trừ cọc chỉ vào một hóa đơn, mặc định hóa đơn đầu tiên. Mỗi hóa đơn tách thanh toán và trừ kho riêng theo QT-HD-06; order chỉ đóng và bàn chỉ chuyển `Chờ dọn` khi mọi hóa đơn tách đã thanh toán đủ. Không có gộp hóa đơn: gộp bàn đã gộp order ở NV01 (QT-BG-05) nên chỉ lập một hóa đơn. | Nếu bàn B05 xin tách 2 hóa đơn: hóa đơn 1 gồm lẩu thái và gà rang muối (460.000), hóa đơn 2 gồm nem, ngô chiên bơ và đồ uống (180.000 món ăn + 410.000). KM-11 xét trên cả order 1.050.000 nên được áp: giảm 23.000 và 9.000; hai hóa đơn còn 437.000 và 581.000, cộng 1.018.000 như hóa đơn không tách. |
| QT-HD-11 | Đề xuất | Hoàn cọc decor không có hóa đơn gốc nên không theo QT-HD-05: thu ngân thanh toán lập **phiếu hoàn cọc** tham chiếu phiếu thu cọc, ghi giờ hủy để hệ thống kiểm tra điều kiện hoàn của QT-BG-11; quản lý ca duyệt, không giới hạn trong ngày kinh doanh của phiếu thu. Hoàn bằng đúng phương thức đã cọc (chuyển khoản thì chuyển về tài khoản khách đã chuyển) *(giả định)*, trong 3 ngày kể từ khi hủy *(giả định)*. Phiếu cọc chuyển `Đã hoàn`; hoàn bằng tiền mặt thì trừ vào tiền mặt của ca đang mở (QT-HD-07). Hoàn cọc không phải hoàn tiền hóa đơn nên không giảm doanh thu (QT-BC-01). Quản lý ca từ chối thì phiếu trả về thu ngân kèm lý do để sửa và gửi duyệt lại; cọc vẫn là tiền phải hoàn cho khách, không chuyển thành doanh thu *(đề xuất)*. | Khách hủy tiệc P02 lúc 10:00 ngày 13/11: hoàn 450.000 chuyển khoản theo phiếu TC-20261110-01. |
| QT-HD-12 | Đề xuất | Order đóng mà không thu tiền chỉ trong hai trường hợp. **Khách đi, chưa gọi món:** order không còn món phải tính tiền, phục vụ hoặc người có quyền xếp bàn đóng ngay, ghi lý do. **Khách bỏ về không trả tiền:** phục vụ hoặc thu ngân báo, quản lý ca duyệt, người báo không tự duyệt. Khi duyệt: món chưa làm trả tồn giữ, món đã làm ghi xuất hao hụt theo định mức, số tiền không thu được vào báo cáo thất thoát, không vào doanh thu. Cả hai trường hợp bàn chuyển `Chờ dọn`. Quản lý ca từ chối thì order vẫn mở để tính tiền; khách quay lại trả tiền trước khi duyệt thì phiếu tự hủy. | Nếu khách bàn S04 đã dùng 4 chai bia, 1 đĩa nem rồi rời đi không trả tiền: phục vụ báo, quản lý ca duyệt, bàn S04 về `Chờ dọn`, chốt được báo cáo ngày. |

## 8. Hạn chế của quy trình hiện tại

- Thu ngân nhập lại món từ giấy, dễ sót phiếu thêm hoặc tính món đã hủy.
- Giảm giá tính tay, không lưu ai cho phép, chủ quán không thống kê được tổng giảm.
- Hoàn tiền chỉ ghi chú, không gắn hóa đơn gốc.
- Đối chiếu chuyển khoản dựa vào thông báo trên điện thoại, dễ nhầm khi nhiều bàn chuyển cùng lúc.
- Chốt ca cộng tay, chênh lệch không rõ nguyên nhân.

## 9. Yêu cầu đối với hệ thống mới

| Mã | Yêu cầu đề xuất |
| --- | --- |
| YC-HD-01 | Lập hóa đơn tạm từ order của bàn một chạm, in khổ 80 mm. Tự hủy hóa đơn tạm khi order thay đổi. |
| YC-HD-02 | Tự áp chương trình giảm giá hoặc voucher của khách (không cộng dồn) và phụ thu theo QT-HD-02, QT-HD-03, QT-KQ-06. Giảm giá ngoài chương trình gửi duyệt và chờ quản lý ca xác nhận trên hệ thống. |
| YC-HD-03 | Thanh toán nhiều phương thức, tính tiền thừa. Tạo mã QR chuyển khoản có nội dung là số hóa đơn để đối chiếu. |
| YC-HD-04 | Tách hóa đơn theo món hoặc theo số lượng, tự phân bổ giảm giá và phụ thu theo QT-HD-10. Gộp bàn xử lý ở order (QT-BG-05), không gộp hóa đơn. |
| YC-HD-05 | Thanh toán là một giao dịch trọn vẹn theo QT-HD-06. Không thanh toán trùng một order. |
| YC-HD-06 | Phiếu hoàn tiền có duyệt, chi tiền sau khi duyệt theo QT-HD-05. |
| YC-HD-07 | Giao và xác nhận tiền đầu ca, chốt ca theo QT-HD-07: tổng hợp tự động theo phương thức, thu ngân nhập số đếm, ghi chênh lệch, quản lý ca xác nhận. |
| YC-HD-08 | Hệ thống con Thu ngân không sửa được order, giá bán, chương trình giảm giá. |
| YC-HD-09 | Lập phiếu thu cọc decor gắn với đặt phòng VIP, tự đưa phí decor và trừ cọc vào hóa đơn của phòng, xử lý giữ cọc khi hủy muộn (QT-HD-09) và phiếu hoàn cọc có duyệt (QT-HD-11). |
| YC-HD-10 | Đóng order khi khách đi mà chưa gọi món, báo và duyệt khách bỏ về không trả tiền, ghi khoản mất vào báo cáo thất thoát (QT-HD-12). |
