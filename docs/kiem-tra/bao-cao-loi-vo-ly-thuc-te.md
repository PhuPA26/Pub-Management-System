# Báo cáo lỗi vô lý so với thực tế

**Kết luận: có 51 lỗi, gồm 20 nặng, 25 vừa, 6 nhẹ. 20 lỗi nặng, 6 lỗi nhẹ và VL-21, VL-22, VL-23 đã sửa ngày 28–29/12/2026; còn 22 lỗi vừa chưa sửa. Sau khi sửa đã chạy lại cả bộ kiểm thử: 2.645 ca backend và 698 ca E2E đều đạt.**

"Vô lý" ở đây là chỗ khảo sát, thiết kế hoặc phần mềm làm khác cách một quán nhậu ngoài đời vận hành. Ví dụ: khách xin đổi bàn mà hệ thống chỉ báo bếp, không báo phục vụ và thu ngân.

| Mức độ | Nghĩa là | Đợt 1 | Đợt 2 | Tổng |
| --- | --- | ---: | ---: | ---: |
| Nặng | Quy trình sai người, sai tiền, hoặc quán không làm việc được | 12 | 8 | **20** |
| Vừa | Thiếu bước hoặc thiếu người, vẫn có cách làm vòng | 12 | 13 | **25** |
| Nhẹ | Tài liệu ghi sai hoặc mâu thuẫn, ít ảnh hưởng | 0 | 6 | **6** |
| | | **24** | **27** | **51** |

- **Đợt 1** (ngày 25 và 26/12/2026): đọc khảo sát, BFD, biểu mẫu, sơ đồ, đối chiếu code ở chỗ nghi ngờ.
- **Đợt 2** (ngày 26/12/2026): rà lại 3 vòng từ đầu, đọc thêm thiết kế CSDL, backend, báo cáo LaTeX, rồi chạy thử tình huống. Mức độ của lỗi đợt 1 giữ nguyên.
- **Đã chạy thử** nghĩa là đã tái hiện bằng API trên CSDL tạm, không đụng `backend/quan_nhau.db`. Lỗi không có dấu này được xác nhận bằng cách đọc tài liệu và code.
- Vị trí ghi dạng `tên file:dòng`, theo mã ở commit `84e2048`. `hinh.pdf` là [docs/bao-cao/hinh.pdf](../bao-cao/hinh.pdf).

## 1. Danh sách nhanh

| Mã | Lỗi | Mức độ | Nhóm |
| --- | --- | --- | --- |
| VL-01 | Chuyển, gộp, tách bàn không báo đủ người | Nặng, **đã sửa** | Bàn |
| VL-02 | Hủy món, bếp không được báo | Nặng, **đã sửa** | Gọi món |
| VL-03 | Bếp đặt hàng thẳng nhà cung cấp | Nặng, **đã sửa** | Kho |
| VL-04 | Sơ đồ thanh toán không có thu ngân | Nặng, **đã sửa** | Hóa đơn |
| VL-05 | Quán hủy tiệc mà vẫn giữ cọc của khách | Nặng, **đã sửa** | Phòng VIP |
| VL-06 | Từ chối phiếu hoàn cọc thì cọc thành doanh thu | Nặng, **đã sửa** | Phòng VIP |
| VL-07 | Thu ngân tự nhập tiền đầu ca lúc chốt ca | Nặng, **đã sửa** | Hóa đơn |
| VL-08 | Khách bỏ về thì không đóng được order | Nặng, **đã sửa** | Bàn |
| VL-09 | Không bỏ được món lỗi đã bưng ra khỏi hóa đơn | Nặng, **đã sửa** | Gọi món |
| VL-10 | Bếp trưởng nhận hàng khi chưa vào ca | Nặng, **đã sửa** | Nhân sự |
| VL-11 | Buổi trưa bếp chỉ có 1 phụ bếp | Nặng, **đã sửa** | Nhân sự |
| VL-12 | Không đủ người để nghỉ tuần | Nặng, **đã sửa** | Nhân sự |
| VL-13 | Gộp bàn thì bàn bị gộp thành trống | Nặng, **đã sửa** | Bàn |
| VL-14 | Bếp báo hết món nhưng món đã gọi vẫn treo | Nặng, **đã sửa** | Gọi món |
| VL-15 | Sau 24:00 phục vụ, bếp, quản lý ca mất quyền | Nặng, **đã sửa** | Nhân sự |
| VL-16 | Ca A không chốt ca được sau 16:00 | Nặng, **đã sửa** | Hóa đơn |
| VL-17 | Nhân viên ốm đột xuất, không thay được người | Nặng, **đã sửa** | Nhân sự |
| VL-18 | Người phải gọi khách không thấy số điện thoại | Nặng, **đã sửa** | Đặt bàn |
| VL-19 | Hoàn chuyển khoản phải chuyển tiền trước khi duyệt | Nặng, **đã sửa** | Hóa đơn |
| VL-20 | Đổi giờ hoặc đổi gói tiệc phải hủy rồi đặt lại | Nặng, **đã sửa** | Phòng VIP |
| VL-21 | Thanh toán thiếu bước kiểm đồ uống và hóa đơn | Vừa, **đã sửa** | Hóa đơn |
| VL-22 | Nhập kho thiếu kiểm chất lượng | Vừa, **đã sửa** | Kho |
| VL-23 | Sơ đồ kiểm kê chỉ có thủ kho đếm | Vừa, **đã sửa** | Kho |
| VL-24 | Tính cọc trước khi chốt giá phụ kiện | Vừa | Phòng VIP |
| VL-25 | Sơ đồ đặt online sai người gửi mã, thiếu gọi khách | Vừa | Đặt bàn |
| VL-26 | Gói Sự kiện không ai đi đặt phông và hoa | Vừa | Phòng VIP |
| VL-27 | Khảo sát và code lệch nhau về hủy muộn | Vừa | Phòng VIP |
| VL-28 | Món nướng ngoài sân hiện chung màn hình bếp | Vừa | Gọi món |
| VL-29 | Trả bia không có pha chế xác nhận | Vừa | Gọi món |
| VL-30 | Khung chặn trùng 2 giờ quá ngắn | Vừa | Đặt bàn |
| VL-31 | Phòng VIP "bắt buộc đặt trước" nhưng vẫn cho vào ngay | Vừa | Phòng VIP |
| VL-32 | Lỗi hủy món tính hết cho phục vụ | Vừa | Nhân sự |
| VL-33 | Bếp ngừng nhận món 23:30 nhưng không ai chặn | Vừa | Gọi món |
| VL-34 | Món đã nấu xong vẫn cộng lại nguyên liệu vào kho | Vừa | Kho |
| VL-35 | Yêu cầu đặt online quá giờ hẹn không ai xử lý | Vừa | Đặt bàn |
| VL-36 | Buổi tối vỡ chai không ai ghi được | Vừa | Kho |
| VL-37 | Bia hơi bán chạy nhất nhưng không trừ kho | Vừa | Kho |
| VL-38 | Nhóm đông đặt trước chỉ giữ được một bàn | Vừa | Đặt bàn |
| VL-39 | Bàn bị khóa ngay khi nhận đặt trước | Vừa | Đặt bàn |
| VL-40 | Khách trễ 15 phút thì tự nhả bàn, không ai gọi | Vừa | Đặt bàn |
| VL-41 | Mất khâu xuất hàng từ kho sang bếp và bar | Vừa | Kho |
| VL-42 | Chưa có quy tắc cho chuyển khoản lỗi | Vừa | Hóa đơn |
| VL-43 | Trời mưa chỉ điều người, không chuyển khách | Vừa | Bàn |
| VL-44 | Tạo tài khoản cho khách mà không hỏi đồng ý | Vừa | Khách hàng |
| VL-45 | Use case sai hoặc thiếu người tham gia | Vừa | Sơ đồ |
| VL-46 | Hàng bị khóa ngay trong ngày hết hạn | Nhẹ, **đã sửa** | Kho |
| VL-47 | Báo cáo mẫu giảm giá lý do "khách quen" | Nhẹ, **đã sửa** | Hóa đơn |
| VL-48 | Quản lý ca thiếu chức năng tách bàn | Nhẹ, **đã sửa** | Bàn |
| VL-49 | Tra cứu đặt bàn: khảo sát và thiết kế khác nhau | Nhẹ, **đã sửa** | Đặt bàn |
| VL-50 | Quy tắc mở bán lại món thiếu ngoại lệ | Nhẹ, **đã sửa** | Gọi món |
| VL-51 | Vài chỗ tài liệu tự mâu thuẫn | Nhẹ, **đã sửa** | Tài liệu |

VL-01 đến VL-12 và VL-21 đến VL-32 là lỗi đợt 1. Các mã còn lại là lỗi đợt 2.

## 2. Lỗi nặng

Phần "Hiện tại" mô tả lúc phát hiện lỗi; dòng "Đã sửa" là trạng thái bây giờ, kèm commit sửa phần mềm. Tài liệu của cả 20 lỗi sửa trong cùng một đợt.

### VL-01. Chuyển, gộp, tách bàn không báo đủ người

- **Hiện tại:** sơ đồ kết thúc ở bước "màn bếp tự hiện số bàn mới". Không có bước phục vụ nhận yêu cầu của khách, không báo phục vụ khu cũ và khu mới. Code đã báo phục vụ, nhưng chưa báo thu ngân thanh toán khi hóa đơn tạm bị hủy. Sơ đồ còn hủy hóa đơn tạm trước khi kiểm bàn đích có trống không.
- **Ngoài đời:** khách nói với phục vụ, phục vụ báo thu ngân. Phục vụ hai khu phải biết để bưng món đúng bàn, thu ngân phải biết để tính tiền đúng bàn. Bếp chỉ cần thấy số bàn mới trên phiếu.
- **Vị trí:** [hd-03-chuyen-gop-tach.puml:16, 44](../design/uml/hd-03-chuyen-gop-tach.puml), [chuong4.tex:120](../bao-cao/chuong/chuong4.tex), [01:226, 234](../survey/01-quan-ly-ban-va-goi-mon.md), [dich_vu_ban.py:240, 268, 336](../../backend/app/ban/dich_vu_ban.py)
- **Cách sửa:** thêm phục vụ vào sơ đồ, thêm bước báo phục vụ hai khu và thu ngân thanh toán. Kiểm bàn đích trước, hủy hóa đơn tạm sau.
- **Đã sửa (`058864d`):** Báo thêm thu ngân thanh toán; kiểm bàn đích trước, hủy hóa đơn tạm sau. Sơ đồ UC-03 có thêm phục vụ.

### VL-02. Hủy món, bếp không được báo

- **Hiện tại:** sơ đồ và code chỉ báo quản lý ca và phục vụ. Trong lúc chờ duyệt hủy, bếp vẫn nấu tiếp.
- **Ngoài đời:** hủy món thì việc đầu tiên là báo bếp dừng tay. Quy trình giấy hiện tại cũng ghi "gạch phiếu, báo bếp".
- **Vị trí:** [hd-04-huy-mon.puml:20](../design/uml/hd-04-huy-mon.puml), [chuong4.tex:133](../bao-cao/chuong/chuong4.tex), [01:45](../survey/01-quan-ly-ban-va-goi-mon.md), [goi_mon/dich_vu.py:189, 236, 303](../../backend/app/goi_mon/dich_vu.py)
- **Cách sửa:** báo màn hình bếp hoặc bar ngay khi có đề nghị hủy (dòng hiện "chờ hủy, tạm dừng"), và báo lại khi đã duyệt hoặc từ chối.
- **Đã sửa (`058864d`):** Bếp hoặc bar được báo khi hủy, khi có đề nghị hủy (dòng hiện tạm dừng) và khi duyệt hoặc từ chối.

### VL-03. Bếp đặt hàng thẳng nhà cung cấp

- **Hiện tại:** sơ đồ luồng dữ liệu kho cho đề nghị nhập của bếp thành đơn đặt hàng gửi nhà cung cấp, không qua thủ kho.
- **Ngoài đời:** bếp báo thiếu gì, thủ kho kiểm tồn rồi mới gọi nhà cung cấp.
- **Vị trí:** `hinh.pdf` trang 9. Sơ đồ hoạt động [hd-06-nhap-kho.puml:16](../design/uml/hd-06-nhap-kho.puml) vẽ đúng.
- **Cách sửa:** vẽ lại luồng: bếp → thủ kho → nhà cung cấp.
- **Đã sửa (chỉ tài liệu):** Vẽ lại sơ đồ luồng dữ liệu 1.4: bếp → thủ kho → nhà cung cấp. Sơ đồ ngữ cảnh sửa theo.

### VL-04. Sơ đồ thanh toán không có thu ngân

- **Hiện tại:** ở sơ đồ luồng dữ liệu hóa đơn, khách đưa tiền thẳng vào hệ thống. Ô thu, hoàn cọc không nối với ai. Ở sơ đồ mức đỉnh, phục vụ không nhận lại thông tin nào.
- **Ngoài đời:** khách trả tiền cho thu ngân, thu ngân mới ghi vào máy. Phục vụ phải nhận được thông báo bàn mới và món đã xong.
- **Vị trí:** `hinh.pdf` trang 8 (hóa đơn) và trang 6 (mức đỉnh)
- **Cách sửa:** thêm thu ngân vào sơ đồ hóa đơn, nối ô cọc với thu ngân và quản lý ca, thêm luồng trả về cho phục vụ.
- **Đã sửa (chỉ tài liệu):** Vẽ lại sơ đồ 1.5: khách trả tiền cho thu ngân, ô cọc nối với thu ngân và quản lý ca. Mức đỉnh có luồng trả về cho phục vụ.

### VL-05. Quán hủy tiệc mà vẫn giữ cọc của khách

- **Hiện tại:** code xử lý "Quán hủy" như khách hủy: còn dưới 24 giờ thì cọc thành doanh thu của quán. Khảo sát chưa có quy tắc cho trường hợp quán hủy.
- **Ngoài đời:** quán hủy thì phải trả đủ cọc, bất kể còn bao lâu.
- **Vị trí:** [dich_vu_dat_ban.py:208](../../backend/app/ban/dich_vu_dat_ban.py), [thiet-ke-backend.md:2227](../design/thiet-ke-backend.md), [01:232](../survey/01-quan-ly-ban-va-goi-mon.md)
- **Cách sửa:** bổ sung vào QT-BG-11: quán hủy thì luôn hoàn đủ cọc. Sửa code theo.
- **Đã sửa (`b5114af`):** Quán hủy thì luôn hoàn đủ cọc (QT-BG-11).

### VL-06. Từ chối phiếu hoàn cọc thì cọc thành doanh thu

- **Hiện tại:** sơ đồ hủy phòng VIP và mục O-20 của thiết kế backend ghi: quản lý ca từ chối phiếu hoàn thì cọc chuyển doanh thu. Code làm đúng.
- **Ngoài đời:** từ chối thường vì phiếu ghi sai. Khách đủ điều kiện thì quán vẫn nợ khách tiền cọc, như QT-HD-11 đã ghi.
- **Vị trí:** [hd-14b-huy-phong-vip.puml:30](../design/uml/hd-14b-huy-phong-vip.puml), [thiet-ke-backend.md:2131](../design/thiet-ke-backend.md), [03:108](../survey/03-quan-ly-hoa-don-va-thanh-toan.md)
- **Cách sửa:** sửa sơ đồ và O-20: từ chối thì cọc vẫn chờ hoàn, thu ngân lập lại phiếu.
- **Đã sửa (chỉ tài liệu):** Sửa sơ đồ hủy phòng VIP và O-20: từ chối thì cọc vẫn `Đang giữ`, thu ngân sửa phiếu gửi lại. Phần mềm vốn đã đúng.

### VL-07. Thu ngân tự nhập tiền đầu ca lúc chốt ca

- **Hiện tại:** đến cuối ca thu ngân mới tự nhập số tiền đầu ca.
- **Ngoài đời:** thu ngân thiếu két chỉ cần khai tiền đầu ca thấp xuống là khớp. Vì vậy số này phải được ghi và ký nhận lúc giao két.
- **Vị trí:** [hd-10-chot-ca.puml:12](../design/uml/hd-10-chot-ca.puml), [thiet-ke-backend.md:2286](../design/thiet-ke-backend.md)
- **Cách sửa:** thêm bước mở ca: quản lý ca giao tiền, thu ngân xác nhận. Lúc chốt chỉ hiện, không cho sửa.
- **Đã sửa (`b5114af`):** Quản lý ca giao tiền đầu ca, thu ngân xác nhận; lúc chốt ca chỉ hiện, không khai được.

### VL-08. Khách bỏ về thì không đóng được order

- **Hiện tại:** order chỉ đóng khi thanh toán hoặc gộp bàn. Khách ngồi rồi đi mà chưa gọi món, hoặc ăn xong bỏ về, thì order treo mãi. Còn order mở thì không chốt được báo cáo ngày.
- **Ngoài đời:** cả hai trường hợp đều hay gặp. Quán vẫn phải trả bàn và ghi khoản mất.
- **Vị trí:** [dich_vu_ban.py:187](../../backend/app/ban/dich_vu_ban.py), [03:54](../survey/03-quan-ly-hoa-don-va-thanh-toan.md) (mới là câu hỏi phỏng vấn), cột `ly_do_dong` ở [thiet-ke-co-so-du-lieu.md:1286](../design/thiet-ke-co-so-du-lieu.md)
- **Cách sửa:** thêm hai lý do đóng: "Khách đi, chưa gọi món" và "Khách bỏ về không trả tiền". Trường hợp sau phải có quản lý ca duyệt, trừ kho và ghi vào báo cáo thất thoát.
- **Đã sửa (`058864d`):** Hai lý do đóng order mới; khách bỏ về cần quản lý ca duyệt, trừ kho, vào báo cáo thất thoát (QT-HD-12).

### VL-09. Không bỏ được món lỗi đã bưng ra khỏi hóa đơn

- **Hiện tại:** món đã phục vụ thì không nhận hủy. Chỉ có thể xin giảm giá, hoặc chờ khách trả tiền rồi hoàn lại.
- **Ngoài đời:** món mặn, có tóc hay làm nhầm thì khách trả lại ngay tại bàn, quán đổi món hoặc bỏ món đó khỏi hóa đơn.
- **Vị trí:** [chuong4.tex:134](../bao-cao/chuong/chuong4.tex)
- **Cách sửa:** thêm luồng "khách trả món": phục vụ báo, quản lý ca duyệt, chọn làm lại hoặc bỏ khỏi hóa đơn, ghi hao hụt.
- **Đã sửa (`058864d`):** Thêm luồng khách trả món: làm lại hoặc bỏ khỏi hóa đơn, quản lý ca duyệt (QT-BG-14).

### VL-10. Bếp trưởng nhận hàng khi chưa vào ca

- **Hiện tại:** bếp trưởng làm 14:00–23:30, nhưng lịch trong ngày lại giao nhận hàng tươi lúc 07:00–09:30 cùng thủ kho.
- **Ngoài đời:** không ai kiểm được hàng khi chưa đi làm.
- **Vị trí:** [00:63 và 00:90](../survey/00-tong-quan-quan-nhau.md)
- **Cách sửa:** để thủ kho nhận một mình theo danh sách bếp trưởng dặn từ tối trước, hoặc cho một phụ bếp vào sớm.
- **Đã sửa (chỉ tài liệu):** Thủ kho nhận hàng một mình theo danh sách bếp trưởng dặn từ tối trước *(giả định)*.

### VL-11. Buổi trưa bếp chỉ có 1 phụ bếp

- **Hiện tại:** từ 10:00 đến 14:00, bếp chỉ có 1 phụ bếp, bếp trưởng chưa vào ca, mà quán vẫn bán đủ thực đơn 80 món.
- **Ngoài đời:** một phụ bếp không thể tự nấu cả thực đơn cho khách trưa.
- **Vị trí:** [00:63, 64](../survey/00-tong-quan-quan-nhau.md)
- **Cách sửa:** thêm một bếp chính ca A, hoặc ghi rõ buổi trưa chỉ bán thực đơn rút gọn.
- **Đã sửa (chỉ tài liệu):** Trước 14:00 chỉ bán thực đơn rút gọn *(giả định)*. Phần mềm chưa tự đổi thực đơn theo giờ.

### VL-12. Không đủ người để nghỉ tuần

- **Hiện tại:** 2 quản lý ca, 3 thu ngân, 2 pha chế và 1 bếp trưởng vừa đủ kín ca mỗi ngày, nên phải làm cả 7 ngày. Khảo sát chỉ tính ngày nghỉ và người bù cho phục vụ.
- **Ngoài đời:** nhân viên phải có ngày nghỉ tuần, và luôn có người ốm hoặc bận.
- **Vị trí:** [00:60–65](../survey/00-tong-quan-quan-nhau.md)
- **Cách sửa:** thêm người, hoặc ghi rõ ai làm thay ngày nghỉ của từng vị trí. Tổng 23 người và 3 thu ngân dùng chung trong các biểu mẫu, đổi thì phải sửa đồng bộ.
- **Đã sửa (chỉ tài liệu):** Ghi rõ người làm thay ngày nghỉ của từng vị trí *(giả định)*, giữ nguyên 23 người.

### VL-13. Gộp bàn thì bàn bị gộp thành trống (đã chạy thử)

- **Hiện tại:** gộp B06 vào B05, mỗi bàn 6 khách. Hệ thống ghi 12 khách ngồi B05 (6 chỗ), B06 chuyển `Chờ dọn`. Dọn xong là xếp được khách khác vào B06.
- **Ngoài đời:** gộp bàn thường là kê hai bàn sát nhau. Khách vẫn ngồi ở B06, không thể xếp nhóm khác vào.
- **Vị trí:** [01:226](../survey/01-quan-ly-ban-va-goi-mon.md) (QT-BG-05), [README khảo sát:103](../survey/README.md), [dich_vu_ban.py:246](../../backend/app/ban/dich_vu_ban.py)
- **Cách sửa:** khi gộp, hỏi "khách dồn sang" hay "kê chung bàn". Kê chung thì B06 thành bàn ghép của B05 và vẫn `Đang phục vụ`.
- **Đã sửa (`058864d`):** Khi gộp phải chọn dồn sang hay kê chung; kê chung thì bàn kia vẫn `Đang phục vụ`.

### VL-14. Bếp báo hết món nhưng món đã gọi vẫn treo (đã chạy thử)

- **Hiện tại:** bếp bấm báo hết thì món ngừng nhận thêm. Các bàn đã gọi món đó vẫn ở `Chờ làm`. Phục vụ chỉ nhận tin món tạm ngưng, không biết bàn nào đang chờ.
- **Ngoài đời:** hết nguyên liệu thì việc gấp nhất là báo các bàn đang chờ để khách đổi món.
- **Vị trí:** [01:131](../survey/01-quan-ly-ban-va-goi-mon.md), [bfd-phan-ra-chuc-nang.md:139](../survey/bfd-phan-ra-chuc-nang.md), [goi_mon/dich_vu.py:491](../../backend/app/goi_mon/dich_vu.py)
- **Cách sửa:** báo phục vụ kèm danh sách bàn đang chờ món. Phục vụ hỏi khách rồi đổi hoặc hủy món.
- **Đã sửa (`058864d`):** Báo hết món thì phục vụ từng khu nhận danh sách bàn đang chờ món đó.

### VL-15. Sau 24:00 phục vụ, bếp, quản lý ca mất quyền (đã chạy thử)

- **Hiện tại:** ca B hết lúc 24:00. Sau đó chỉ người có tên trong danh sách đóng quán làm được 5 việc: thanh toán, chốt ca, kiểm kê, hủy hàng tươi, chốt báo cáo. Lúc 00:10, phục vụ không yêu cầu thanh toán được, bếp không bấm món được, quản lý ca không duyệt hủy món được.
- **Ngoài đời:** theo mẫu 04, các bàn cuối thanh toán xong lúc 00:40. Đến lúc đó vẫn phải có người phục vụ, nhận trả bia và duyệt giảm giá.
- **Vị trí:** [04:135](../survey/04-quan-ly-nhan-vien-va-bao-cao.md) (QT-NV-04), [dong_quan.py:9](../../backend/app/nhan_vien/dong_quan.py), [xac_thuc.py:175](../../backend/app/chung/xac_thuc.py), [chuong5.tex:204](../bao-cao/chuong/chuong5.tex), [mẫu 04:37, 40](../survey/forms/mau-04-phan-ca-cham-cong.md)
- **Cách sửa:** thêm việc "Phục vụ bàn cuối" vào danh sách đóng quán, và cho quản lý ca B duyệt đến khi chốt báo cáo ngày.
- **Đã sửa (`5c7ddd8`):** Thêm việc `Phục vụ bàn cuối`; quản lý ca B giữ quyền đến khi chốt báo cáo hoặc 02:00.

### VL-16. Ca A không chốt ca được sau 16:00 (đã chạy thử)

- **Hiện tại:** thu ngân ca A bị khóa quyền từ đúng 16:00. Chốt trước 16:00 thì quầy không còn ai thu tiền, vì thu ngân ca B chưa vào ca. Danh sách đóng quán chỉ dành cho ca B.
- **Ngoài đời:** giờ giao ca ghi trong khảo sát là 15:45–16:15. Dữ liệu mẫu cũng chốt ca A lúc 16:05, nhận lúc 16:10.
- **Vị trí:** [00:93](../survey/00-tong-quan-quan-nhau.md), [03:29](../survey/03-quan-ly-hoa-don-va-thanh-toan.md), [04:135](../survey/04-quan-ly-nhan-vien-va-bao-cao.md), [hoa_don/router.py:23](../../backend/app/hoa_don/router.py), [seed.sql:2272](../../db/seed.sql)
- **Cách sửa:** cho thu ngân ca A thêm khoảng 30 phút sau giờ kết thúc, chỉ để chốt ca.
- **Đã sửa (`b5114af`):** Thu ngân chốt ca được thêm 30 phút sau giờ kết thúc ca.

### VL-17. Nhân viên ốm đột xuất, không thay được người (đã chạy thử)

- **Hiện tại:** lịch đã duyệt thì khóa. Phiếu đổi ca phải do chính người nghỉ lập và người nhận đồng ý. Quản lý ca không tự xếp người thay được, nên người vào thay cũng không có quyền thao tác.
- **Ngoài đời:** nhân viên gọi điện báo ốm trước giờ làm, quản lý ca gọi ngay người khác vào.
- **Vị trí:** [04:79](../survey/04-quan-ly-nhan-vien-va-bao-cao.md) (mới là câu hỏi), [04:136](../survey/04-quan-ly-nhan-vien-va-bao-cao.md) (QT-NV-05), [dich_vu_lich_ca.py:210, 587](../../backend/app/nhan_vien/dich_vu_lich_ca.py)
- **Cách sửa:** thêm việc "báo nghỉ và xếp người thay" cho quản lý ca, có lý do và lưu lịch sử.
- **Đã sửa (`5c7ddd8`):** Quản lý ca hoặc chủ quán xếp thẳng người thay, có lý do, lưu lịch sử.

### VL-18. Người phải gọi khách không thấy số điện thoại (đã chạy thử)

- **Hiện tại:** quy tắc bắt thu ngân hoặc quản lý ca gọi điện báo kết quả đặt bàn. Nhưng số điện thoại bị che với mọi người trừ chủ quán, chỉ hiện `0912***111`.
- **Ngoài đời:** không có số thì không gọi được.
- **Vị trí:** [05:168](../survey/05-quan-ly-khach-hang-than-thiet.md) (QT-KQ-07), [README khảo sát:467](../survey/README.md) (NFR-10), [chuong5.tex:233](../bao-cao/chuong/chuong5.tex), [ban/router.py:34](../../backend/app/ban/router.py)
- **Cách sửa:** hiện đủ số cho người có quyền xử lý đặt bàn đó, chỗ khác vẫn che.
- **Đã sửa (`5c7ddd8`):** Người có quyền xử lý đặt bàn đó thấy đủ số điện thoại, chỗ khác vẫn che.

### VL-19. Hoàn chuyển khoản phải chuyển tiền trước khi duyệt (đã chạy thử)

- **Hiện tại:** phiếu hoàn tiền bằng chuyển khoản hoặc thẻ phải có mã giao dịch thì quản lý ca mới duyệt được. Muốn có mã thì phải chuyển tiền rồi.
- **Ngoài đời:** duyệt trước, chi tiền sau. Nếu bị từ chối thì tiền đã đi mất.
- **Vị trí:** [03:102](../survey/03-quan-ly-hoa-don-va-thanh-toan.md) (QT-HD-05), [chuong4.tex:198](../bao-cao/chuong/chuong4.tex), [hoa_don/dich_vu.py:433](../../backend/app/hoa_don/dich_vu.py). Sơ đồ [hd-09-hoan-tien.puml:44](../design/uml/hd-09-hoan-tien.puml) vẽ chi tiền sau khi duyệt.
- **Cách sửa:** tách thành hai bước như hoàn cọc: duyệt, rồi chi tiền và nhập mã giao dịch.
- **Đã sửa (`b5114af`):** Duyệt trước; thu ngân chi tiền và nhập mã giao dịch sau.

### VL-20. Đổi giờ hoặc đổi gói tiệc phải hủy rồi đặt lại

- **Hiện tại:** phòng VIP có decor thì không đổi được giờ hẹn. Đổi sang gói có tổng phí thấp hơn số cọc đang giữ cũng không được. Cả hai đều phải hủy rồi đặt lại, còn dưới 24 giờ là mất cọc.
- **Ngoài đời:** khách xin lùi tiệc 30 phút thì quán chỉ sửa giờ, không ai bắt hủy và mất cọc.
- **Vị trí:** [01:232](../survey/01-quan-ly-ban-va-goi-mon.md) (QT-BG-11), [dich_vu_dat_ban.py:143, 343](../../backend/app/ban/dich_vu_dat_ban.py)
- **Cách sửa:** cho quản lý ca đổi giờ (hệ thống kiểm lại phòng và giờ chuẩn bị) và đổi gói, giữ nguyên cọc. Phần cọc dư trừ vào hóa đơn hoặc hoàn lại.
- **Đã sửa (`b5114af`):** Đổi được giờ và đổi sang gói rẻ hơn mà giữ cọc; cọc dư trừ vào hóa đơn hoặc trả lại khách.

## 3. Lỗi vừa

### VL-21. Thanh toán thiếu bước kiểm đồ uống và hóa đơn

- **Hiện tại:** sơ đồ đi thẳng từ in hóa đơn tạm sang nhận tiền. Khi bàn còn món chưa ra, code chỉ nhắc phục vụ lúc yêu cầu thanh toán, thu ngân không được báo.
- **Ngoài đời:** phục vụ đếm lại chai lon, nhận trả chai chưa mở, khách xem hóa đơn rồi mới trả tiền.
- **Vị trí:** [hd-08-thanh-toan.puml:32](../design/uml/hd-08-thanh-toan.puml), [dich_vu_ban.py:201](../../backend/app/ban/dich_vu_ban.py)
- **Cách sửa:** thêm ba bước trên vào sơ đồ, trước bước nhận tiền.
- **Đã sửa:** sơ đồ có đối chiếu đồ uống, nhận trả chai/lon chưa mở, in lại hóa đơn sau khi khách yêu cầu sửa; truy vấn/câu cảnh báo món chưa ra dùng chung cho phục vụ và thu ngân.

### VL-22. Nhập kho thiếu kiểm chất lượng

- **Hiện tại:** nhận hàng xong là lập phiếu nhập. Bếp báo thiếu hàng thì không có bước xử lý tiếp.
- **Ngoài đời:** hàng tươi phải xem, cân, hàng ươn trả lại ngay cho người giao.
- **Vị trí:** [hd-06-nhap-kho.puml:17](../design/uml/hd-06-nhap-kho.puml)
- **Cách sửa:** thêm nhánh kiểm chất lượng: đạt thì nhập, không đạt thì trả tại chỗ và ghi lý do.
- **Đã sửa:** ghi lý do trả, cho phép trả hết dòng/phiếu; không tạo giao dịch kho hoặc lô cho lượng nhập bằng 0; lọc chờ nhận và điều chỉnh theo lượng thực nhập; có hướng dẫn khi bếp/bar báo thiếu hoặc hỏng.

### VL-23. Sơ đồ kiểm kê chỉ có thủ kho đếm

- **Hiện tại:** sơ đồ chỉ vẽ thủ kho. Kiểm kê cuối ngày làm sau 24:00, trong khi thủ kho về lúc 15:00.
- **Ngoài đời, và theo QT-KH-04:** pha chế đếm đồ uống, quản lý ca B đếm hàng giá trị cao, thủ kho rà lại sáng hôm sau.
- **Vị trí:** [hd-07-kiem-ke.puml:14](../design/uml/hd-07-kiem-ke.puml), [02:165](../survey/02-quan-ly-thuc-don-va-kho.md)
- **Cách sửa:** vẽ lại sơ đồ theo QT-KH-04.
- **Đã sửa:** hai lượt đếm được ghi lần lượt kèm chú thích song song; sơ đồ có phân quyền duyệt, đếm lại và rà soát sáng hôm sau.

### VL-24. Tính cọc trước khi chốt giá phụ kiện

- **Hiện tại:** sơ đồ tính phí và tiền cọc rồi chủ quán mới chốt giá phụ kiện ngoài bảng giá. Sơ đồ cũng không có khách.
- **Ngoài đời:** phải có đủ giá mới báo được tổng tiền, khách đồng ý rồi mới cọc.
- **Vị trí:** [hd-14-dat-phong-vip.puml:23](../design/uml/hd-14-dat-phong-vip.puml)
- **Cách sửa:** chuyển bước duyệt giá lên trước, thêm bước khách đồng ý báo giá.

### VL-25. Sơ đồ đặt online sai người gửi mã, thiếu gọi khách

- **Hiện tại:** sơ đồ đặt bước "Gửi mã OTP" ở phần khách hàng, và không có bước gọi báo kết quả.
- **Ngoài đời:** hệ thống gửi mã, khách nhập mã. Người xác nhận gọi điện cho khách, như QT-KQ-07 đã ghi.
- **Vị trí:** [hd-16-dat-ban-online.puml:40](../design/uml/hd-16-dat-ban-online.puml)
- **Cách sửa:** chuyển bước gửi mã sang hệ thống, thêm bước gọi khách.

### VL-26. Gói Sự kiện không ai đi đặt phông và hoa

- **Hiện tại:** gói Sự kiện có phông in chữ và hoa tươi, nhưng không ai được giao đi đặt. Việc trang trí giao cho ca có giờ tiệc, nên tiệc 17:00 phải chuẩn bị khi ca B chưa vào làm.
- **Ngoài đời:** phông phải đặt in trước, hoa phải mua trong ngày, và phải có người trang trí trước giờ tiệc.
- **Vị trí:** [01:155, 163](../survey/01-quan-ly-ban-va-goi-mon.md)
- **Cách sửa:** thêm việc đặt mua ngoài có người phụ trách và hạn. Giao việc trang trí cho ca đang làm vào giờ bắt đầu chuẩn bị.

### VL-27. Khảo sát và code lệch nhau về hủy muộn

- **Hiện tại:** khảo sát cho khách hủy muộn và quán giữ cọc. Code lại chặn hủy khi đã bắt đầu trang trí.
- **Ngoài đời:** khách hủy lúc nào quán cũng phải nhận, chỉ là mất cọc.
- **Vị trí:** [01:232](../survey/01-quan-ly-ban-va-goi-mon.md), [dich_vu_dat_ban.py:236](../../backend/app/ban/dich_vu_dat_ban.py)
- **Cách sửa:** cho hủy cả khi đã trang trí, giữ cọc, dừng việc trang trí.

### VL-28. Món nướng ngoài sân hiện chung màn hình bếp

- **Hiện tại:** bếp nướng đặt ngoài sân, nhưng món nướng chỉ hiện trên màn hình bếp trong nhà.
- **Ngoài đời:** người nướng ngoài sân không nhìn thấy phiếu.
- **Vị trí:** [00:26](../survey/00-tong-quan-quan-nhau.md), [02:45, 46](../survey/02-quan-ly-thuc-don-va-kho.md)
- **Cách sửa:** thêm trạm "Bếp nướng" có màn hình hoặc máy in phiếu riêng.

### VL-29. Trả bia không có pha chế xác nhận

- **Hiện tại:** khách trả chai chưa mở thì phục vụ tự giảm số lượng, không ai kiểm.
- **Ngoài đời:** chai trả lại phải về quầy bar, pha chế nhận và đếm. Nếu không, dễ khai trả nhiều hơn thực tế.
- **Vị trí:** [01:227](../survey/01-quan-ly-ban-va-goi-mon.md) (QT-BG-06)
- **Cách sửa:** thêm bước pha chế xác nhận đã nhận chai.

### VL-30. Khung chặn trùng 2 giờ quá ngắn

- **Hiện tại:** hai đặt bàn cùng bàn chỉ cần cách nhau 2 giờ.
- **Ngoài đời:** khách nhậu ngồi lâu hơn. Tiệc mẫu của nhóm hẹn 19:00, đến 22:40 mới thanh toán.
- **Vị trí:** [01:223](../survey/01-quan-ly-ban-va-goi-mon.md) (QT-BG-02), [mẫu 06:68](../survey/forms/mau-06-dat-phong-vip-decor.md)
- **Cách sửa:** tăng khung, ví dụ 3 giờ cho bàn thường và 4 giờ cho phòng VIP.

### VL-31. Phòng VIP "bắt buộc đặt trước" nhưng vẫn cho vào ngay

- **Hiện tại:** tổng quan ghi phòng riêng bắt buộc đặt trước. Quy trình lại cho quản lý ca xếp khách vào phòng trống ngay.
- **Ngoài đời:** phòng trống mà có khách thì quán vẫn bán.
- **Vị trí:** [00:35](../survey/00-tong-quan-quan-nhau.md), [01:98](../survey/01-quan-ly-ban-va-goi-mon.md)
- **Cách sửa:** sửa tổng quan thành "nên đặt trước; riêng decor bắt buộc đặt trước".

### VL-32. Lỗi hủy món tính hết cho phục vụ

- **Hiện tại:** món hủy sau chế biến được ghi là lỗi của phục vụ đề nghị hủy. Ví dụ muộn 5 phút bị ghi lỗi, trong khi QT-NV-03 chỉ tính muộn khi quá 10 phút.
- **Ngoài đời:** món bị hủy có thể do bếp làm sai hoặc khách đổi ý.
- **Vị trí:** [04:134, 139](../survey/04-quan-ly-nhan-vien-va-bao-cao.md) (QT-NV-03, QT-NV-08)
- **Cách sửa:** khi duyệt hủy, quản lý ca chọn nguyên nhân: phục vụ, bếp hoặc khách. Sửa ví dụ thành muộn trên 10 phút.

### VL-33. Bếp ngừng nhận món 23:30 nhưng không ai chặn (đã chạy thử)

- **Hiện tại:** gọi lẩu lúc 23:45 vẫn gửi được, đặt bàn hẹn 23:50 cũng nhận. Tham số giờ đóng bếp có trong hệ thống nhưng không chỗ nào dùng.
- **Ngoài đời:** sau 23:30 bếp dọn, chỉ còn bán đồ uống.
- **Vị trí:** [00:95](../survey/00-tong-quan-quan-nhau.md), [seed.sql:40](../../db/seed.sql), [chuong5.tex:313](../bao-cao/chuong/chuong5.tex)
- **Cách sửa:** sau giờ đóng bếp thì chặn món của bếp, vẫn cho gọi đồ uống. Đặt bàn sát giờ đóng bếp thì cảnh báo.

### VL-34. Món đã nấu xong vẫn cộng lại nguyên liệu vào kho (đã chạy thử)

- **Hiện tại:** hoàn tiền món chưa bưng ra thì nguyên liệu được hoàn nhập kho, kể cả món bếp đã nấu xong.
- **Ngoài đời:** nguyên liệu đã nấu thì không trở lại kho được, phải ghi hao hụt.
- **Vị trí:** [03:103](../survey/03-quan-ly-hoa-don-va-thanh-toan.md) (QT-HD-06), [hd-09-hoan-tien.puml:36](../design/uml/hd-09-hoan-tien.puml), [hoa_don/dich_vu.py:319](../../backend/app/hoa_don/dich_vu.py)
- **Cách sửa:** chỉ hoàn nhập món còn `Chờ làm` và đồ uống chưa mở. Món `Đang làm`, `Đã xong` ghi hao hụt.

### VL-35. Yêu cầu đặt online quá giờ hẹn không ai xử lý (đã chạy thử)

- **Hiện tại:** yêu cầu `Chờ xác nhận` quá giờ hẹn vẫn nằm nguyên, không nhắc ai. Yêu cầu gửi ngoài giờ ca cũng không báo ai.
- **Ngoài đời:** khách tưởng đã đặt được, đến nơi thì không có bàn.
- **Vị trí:** [viec_tu_dong.py](../../backend/app/ban/viec_tu_dong.py), [khach_hang/dich_vu.py:373](../../backend/app/khach_hang/dich_vu.py), [05:168](../survey/05-quan-ly-khach-hang-than-thiet.md)
- **Cách sửa:** đặt hạn xử lý, sắp quá hạn thì nhắc người có quyền xác nhận. Đầu ca A nhắc các yêu cầu gửi trong đêm.

### VL-36. Buổi tối vỡ chai không ai ghi được (đã chạy thử)

- **Hiện tại:** chỉ máy kho lập được phiếu hủy hàng hỏng và phiếu nhập. Thủ kho về lúc 15:00. Pha chế, bếp, quản lý ca, chủ quán đều bị từ chối.
- **Ngoài đời:** vỡ chai và mua gấp đa số xảy ra buổi tối. Mẫu kiểm kê cũng có 2 chai vỡ lúc 21:10 chưa lập phiếu.
- **Vị trí:** [quy_tac_xuat.py:8](../../backend/app/kho/quy_tac_xuat.py), [router_nhap.py:19](../../backend/app/kho/router_nhap.py), [mẫu 02:104](../survey/forms/mau-02-nhap-kho-kiem-ke.md)
- **Cách sửa:** cho pha chế và bếp lập phiếu hủy hàng hỏng, quản lý ca xác nhận. Quản lý ca ghi được phiếu nhập gấp.

### VL-37. Bia hơi bán chạy nhất nhưng không trừ kho (đã chạy thử)

- **Hiện tại:** 40 trong 47 món của dữ liệu mẫu chưa có định mức, gồm bia hơi, bia lon, nước suối và rượu. Bán bao nhiêu kho cũng không đổi.
- **Ngoài đời, và theo QT-TD-02:** đồ uống chai, lon phải trừ 1:1. Bia hơi nhập theo bom, phải đổi ra số cốc và trừ hao bọt. Mẫu 05 ghi bán 240 cốc một ngày.
- **Vị trí:** [seed.sql:206](../../db/seed.sql), [02:108, 160](../survey/02-quan-ly-thuc-don-va-kho.md), [mẫu 05:49](../survey/forms/mau-05-bao-cao-ngay.md)
- **Cách sửa:** thêm định mức cho đồ uống trước, thêm quy tắc đổi bom ra cốc. Bổ sung dần cho món ăn.

### VL-38. Nhóm đông đặt trước chỉ giữ được một bàn (đã chạy thử)

- **Hiện tại:** một đặt bàn chỉ gắn một bàn. Đặt 12 người vào bàn 4 chỗ vẫn nhận, chỉ có cảnh báo.
- **Ngoài đời:** nhóm 12 người thì quán giữ sẵn hai, ba bàn liền nhau.
- **Vị trí:** [dich_vu_dat_ban.py:32, 91](../../backend/app/ban/dich_vu_dat_ban.py)
- **Cách sửa:** cho chọn nhiều bàn liền kề khi đặt trước, giống lúc xếp khách.

### VL-39. Bàn bị khóa ngay khi nhận đặt trước

- **Hiện tại:** khảo sát ghi bàn chuyển `Đã đặt` ngay khi nhận đặt. Phòng P02 đặt trước 5 ngày thì bị khóa cả 5 ngày. Thiết kế CSDL và code làm đúng: gần giờ mới giữ.
- **Ngoài đời:** bàn đặt cho tối thứ Bảy vẫn bán bình thường từ thứ Hai đến thứ Sáu.
- **Vị trí:** [README khảo sát:103](../survey/README.md), [01:97, 98, 162](../survey/01-quan-ly-ban-va-goi-mon.md), [05:102](../survey/05-quan-ly-khach-hang-than-thiet.md), [mẫu 06:38](../survey/forms/mau-06-dat-phong-vip-decor.md), [chuong2.tex:394, 442](../bao-cao/chuong/chuong2.tex)
- **Cách sửa:** sửa tài liệu theo code: bàn chỉ chuyển `Đã đặt` khi tới mốc giữ.

### VL-40. Khách trễ 15 phút thì tự nhả bàn, không ai gọi

- **Hiện tại:** quá 15 phút, hệ thống tự ghi `Không đến` và nhả bàn, không nhắc thu ngân gọi khách. Khách đến đúng giờ mà bàn cũ chưa trống, quá 15 phút chưa đổi được bàn, cũng bị ghi `Không đến`.
- **Ngoài đời:** thu ngân gọi hỏi khách tới đâu rồi mới quyết định bỏ bàn.
- **Vị trí:** [01:223](../survey/01-quan-ly-ban-va-goi-mon.md) (QT-BG-02), [viec_tu_dong.py:32, 47](../../backend/app/ban/viec_tu_dong.py)
- **Cách sửa:** đến hạn thì báo thu ngân gọi khách, thu ngân bấm giữ thêm hoặc `Không đến`. Thêm nút "khách đã đến, chờ bàn".

### VL-41. Mất khâu xuất hàng từ kho sang bếp và bar

- **Hiện tại:** quy trình giấy có phiếu lĩnh cho bếp và ghi số két cho bar. Thiết kế mới bỏ khâu này, kho chỉ trừ khi bán. Báo cáo vẫn ghi là đã biết thất thoát ở khâu nào.
- **Ngoài đời:** thiếu 5 chai thì phải biết thiếu trong kho hay ở tủ mát quầy bar.
- **Vị trí:** [02:69, 70, 80](../survey/02-quan-ly-thuc-don-va-kho.md), [chuong7.tex:25](../bao-cao/chuong/chuong7.tex)
- **Cách sửa:** thêm phiếu xuất nội bộ từ kho sang bếp và bar. Nếu để ngoài phạm vi thì ghi rõ, và sửa lại câu ở chương 7.

### VL-42. Chưa có quy tắc cho chuyển khoản lỗi

- **Hiện tại:** tiền chưa về, chuyển nhầm số tiền hoặc nhầm tài khoản mới chỉ là câu hỏi phỏng vấn.
- **Ngoài đời:** ngày nào cũng có thể gặp. Mẫu 03 có hơn một nửa doanh thu là chuyển khoản.
- **Vị trí:** [03:53](../survey/03-quan-ly-hoa-don-va-thanh-toan.md)
- **Cách sửa:** thêm quy tắc: thấy tiền về mới xác nhận; quá vài phút thì gọi quản lý ca; chuyển thừa thì hoàn, chuyển thiếu thì thu bù.

### VL-43. Trời mưa chỉ điều người, không chuyển khách

- **Hiện tại:** quy tắc chỉ nói điều phục vụ từ sân vào trong nhà.
- **Ngoài đời:** phải chuyển khách ngoài sân vào trong, ngừng xếp khách ra sân, và gọi khách đã đặt bàn sân.
- **Vị trí:** [04:137](../survey/04-quan-ly-nhan-vien-va-bao-cao.md) (QT-NV-06)
- **Cách sửa:** thêm thao tác "ngừng phục vụ khu sân": khóa bàn trống, liệt kê bàn cần chuyển và đặt bàn bị ảnh hưởng.

### VL-44. Tạo tài khoản cho khách mà không hỏi đồng ý

- **Hiện tại:** thu ngân nhập số điện thoại là tạo được tài khoản, sơ đồ không có bước hỏi khách. Thu ngân cũng có thể nhập số của mình để hưởng điểm.
- **Ngoài đời:** phải hỏi khách có muốn tích điểm không. NFR-10 cũng đòi khách đồng ý mới lưu thông tin.
- **Vị trí:** [hd-15-tich-diem.puml:22](../design/uml/hd-15-tich-diem.puml), [05:74, 163](../survey/05-quan-ly-khach-hang-than-thiet.md), [README khảo sát:467](../survey/README.md)
- **Cách sửa:** thêm bước khách đồng ý và nhánh khách từ chối. Báo cáo cho chủ quán các số tích điểm bất thường, ví dụ một số tích nhiều hóa đơn trong ngày.

### VL-45. Use case sai hoặc thiếu người tham gia

- **Hiện tại:**
  - UC-05 (thực đơn, giá) ghi Thủ kho. Đúng ra là chủ quán và bếp trưởng.
  - UC-06 (nhập kho) thiếu bếp và bar, là người đề nghị nhập.
  - UC-07 (kiểm kê) thiếu pha chế và quản lý ca.
  - UC-03 (chuyển, gộp, tách bàn) thiếu phục vụ, là người nhận yêu cầu của khách.
  - UC-14 (đặt phòng VIP) thiếu thu ngân thu cọc và chủ quán duyệt giá.
  - UC-14 dùng «include» cho thu cọc và việc decor. Decor là tùy chọn nên phải là «extend».
- **Vị trí:** [README khảo sát:329–334](../survey/README.md), [chuong4.tex:46, 49, 51, 69](../bao-cao/chuong/chuong4.tex), [uc-01-ban-goi-mon.puml:53](../design/uml/uc-01-ban-goi-mon.puml)
- **Cách sửa:** sửa bảng use case ở README, sơ đồ và chương 4 cho khớp nhau.

## 4. Lỗi nhẹ

### VL-46. Hàng bị khóa ngay trong ngày hết hạn

- **Hiện tại:** hàng ghi hạn 14/11 bị khóa từ sáng 14/11.
- **Ngoài đời:** hạn 14/11 nghĩa là dùng được hết ngày 14/11.
- **Vị trí:** [02:171](../survey/02-quan-ly-thuc-don-va-kho.md) (QT-KH-10), [thiet-ke-co-so-du-lieu.md:2508](../design/thiet-ke-co-so-du-lieu.md), [chuong5.tex:490](../bao-cao/chuong/chuong5.tex), [ton_kho.py:25](../../backend/app/kho/ton_kho.py)
- **Cách sửa:** khóa từ ngày hôm sau.
- **Đã sửa:** Hạn sử dụng là ngày cuối còn dùng được, lô khóa từ ngày kinh doanh hôm sau (QT-KH-10). Sửa cả lúc bán, thanh toán, hủy món và phiếu hủy. CSDL cũ phải chạy `python tao_csdl.py --nang-cap`.

### VL-47. Báo cáo mẫu giảm giá lý do "khách quen"

- **Hiện tại:** mẫu 05 có 2 hóa đơn giảm giá với lý do "khách quen". Nhóm đã chốt khách quen chỉ được ưu đãi qua voucher.
- **Vị trí:** [mẫu 05:84](../survey/forms/mau-05-bao-cao-ngay.md)
- **Cách sửa:** đổi lý do, giữ nguyên số tiền để các mẫu vẫn khớp.
- **Đã sửa:** Đổi lý do hai hóa đơn thành "món mang nhầm bàn", giữ nguyên số tiền; dữ liệu mẫu và các chỗ dẫn mẫu 05 sửa theo.

### VL-48. Quản lý ca thiếu chức năng tách bàn

- **Hiện tại:** bảng phân quyền cho quản lý ca chuyển và gộp bàn (F1.1.3) nhưng không có tách bàn (F1.1.4). QT-BG-13 cho quản lý ca tách sang phòng VIP.
- **Vị trí:** [bfd-phan-ra-chuc-nang.md:56](../survey/bfd-phan-ra-chuc-nang.md), [chuong5.tex:213](../bao-cao/chuong/chuong5.tex)
- **Cách sửa:** thêm F1.1.4 vào dòng Quản lý ca.
- **Đã sửa:** Thêm F1.1.4 cho quản lý ca trong tài liệu và phần mềm. Sửa thêm một lỗi mã: trước đây không ai tách được từ phòng VIP sang bàn thường.

### VL-49. Tra cứu đặt bàn: khảo sát và thiết kế khác nhau

- **Hiện tại:** khảo sát ghi tra cứu chỉ cần số điện thoại. Thiết kế, code và báo cáo đòi thêm mã xác nhận.
- **Ngoài đời:** chỉ cần số điện thoại thì ai biết số cũng xem được lịch của khách, nên cách của thiết kế đúng hơn.
- **Vị trí:** [05:168](../survey/05-quan-ly-khach-hang-than-thiet.md) (QT-KQ-07), [chuong4.tex:23, 290](../bao-cao/chuong/chuong4.tex)
- **Cách sửa:** sửa khảo sát theo thiết kế.
- **Đã sửa:** Khảo sát ghi như thiết kế: tra cứu và hủy đều cần mã xác nhận gửi về số điện thoại.

### VL-50. Quy tắc mở bán lại món thiếu ngoại lệ

- **Hiện tại:** quy tắc ghi món tạm ngưng tự mở lại khi có phiếu nhập. Thiếu ngoại lệ: món do bếp báo hết phải mở bằng tay. Code làm đúng.
- **Vị trí:** [02:161](../survey/02-quan-ly-thuc-don-va-kho.md) (QT-TD-03), [chuong4.tex:395](../bao-cao/chuong/chuong4.tex)
- **Cách sửa:** thêm ngoại lệ vào quy tắc.
- **Đã sửa:** QT-TD-03 có ngoại lệ: món báo hết hoặc tạm ngưng tay phải mở bán lại bằng tay.

### VL-51. Vài chỗ tài liệu tự mâu thuẫn

- App chỉ hiện bàn `Đang phục vụ` ([01:117](../survey/01-quan-ly-ban-va-goi-mon.md)), nhưng QT-BG-07 cho gọi thêm khi bàn `Chờ thanh toán` ([01:228](../survey/01-quan-ly-ban-va-goi-mon.md)).
- README ghi khách phải có tài khoản mới dùng hệ thống ([README khảo sát:212, 439](../survey/README.md)), trái QT-KQ-07 cho đặt bàn không cần tài khoản.
- Báo cáo ghi ba nghiệp vụ "do ba thành viên phụ trách" ([chuong3.tex:235](../bao-cao/chuong/chuong3.tex)), trong khi khảo sát chia việc cho 2 người.
- **Cách sửa:** sửa từng câu cho khớp với quy tắc.
- **Đã sửa:** Sửa cả ba chỗ. Câu ở chương 3 chỉ nêu ba nghiệp vụ, không nêu số người, vì bảng phân công trong báo cáo ghi 5 thành viên còn khảo sát ghi 2.

## 5. Điểm dễ bị hỏi khi bảo vệ

Đây là các lựa chọn hoặc giới hạn của đề tài, không tính là lỗi. Nhóm nên chuẩn bị sẵn câu trả lời.

- Thịt, hải sản thừa sao bỏ hết mà không cấp đông? Khảo sát hiện trạng còn ghi hai kiểu: để lại bếp ([02:69](../survey/02-quan-ly-thuc-don-va-kho.md)) và bỏ đi ([02:98](../survey/02-quan-ly-thuc-don-va-kho.md)).
- Khách hủy trước 24 giờ được hoàn đủ cọc, kể cả khi phông đã in?
- Mất điện, mất mạng thì gọi món và tính tiền thế nào?
- Thủ kho vừa mua, vừa nhận, vừa tự điều chỉnh thì ai kiểm soát?
- Vì sao không có hóa đơn điện tử? Cần tra quy định thuế hiện hành trước khi trả lời.
- Hải sản bán theo cân, theo thời giá thì tính tiền thế nào?
- Quản lý ca duy nhất trong ca vắng mặt thì ai duyệt hủy món, ai xếp phòng VIP?
- Ba máy tính bảng có đủ cho 5–7 phục vụ ca tối không?
- Khách dưới 18 tuổi gọi bia qua mã QR thì sao?

## 6. Thứ tự sửa đề xuất

1. **Giống ví dụ đổi bàn nhất, dễ bị bắt lỗi nhất:** VL-01, VL-02, VL-13, VL-14, VL-03, VL-04.
2. **Liên quan đến tiền:** VL-05, VL-06, VL-07, VL-08, VL-09, VL-19, VL-20.
3. **Ca làm và nhân sự:** VL-10, VL-11, VL-12, VL-15, VL-16, VL-17, VL-18.
4. **Lỗi vừa, rồi lỗi nhẹ.** Các lỗi chỉ sửa tài liệu làm nhanh trước: VL-39, VL-45, VL-47, VL-48, VL-49, VL-50, VL-51.
