# Báo cáo kiểm tra giao diện so với BFD

Hệ thống thông tin quản lý quán nhậu Sông Quê. Ngày kiểm tra: 12/12/2026. Nhánh mã: `docs/giao-dien-he-thong`, commit `ae2f27d`.

Kiểm tra theo 3 giai đoạn: (1) đối chiếu BFD với giao diện, (2) kiểm tra chi tiết, (3) kiểm chéo và khóa kết quả. Báo cáo cuối nằm ở **Phần D**. Phần A, B, C là kết quả của từng giai đoạn.

> **Cập nhật 12/12/2026, sau khi khóa kết quả**
>
> - **CN-01 và CN-02 đã sửa** (`screens/F1-1-1.jsx`, `api/services.js`, `api/mock/index.js`, `api/mock/db.js`). Đã kiểm lại khi chạy:
>   - Quản lý ca xếp được phòng VIP P02.
>   - Quản lý ca nhận khách đặt P03, thu ngân nhận khách đặt B09 và B13, sau khi tích "Đúng khách đã đặt bàn này đã đến".
>   - Máy thu ngân vẫn bị khóa ở phòng VIP.
>   - API giả lập trả 409 nếu xếp bàn Đã đặt mà không có xác nhận.
>   - Build đạt.
> - **Sửa một kết luận sai:** console **có** lỗi. Chuyển sang tab "Máy của quán" ở F1.0.1 sinh cảnh báo React (UI-22). Lỗi này có từ trước, không do bản sửa. Lần kiểm đầu chỉ đọc 30 dòng log cuối, không lọc riêng lỗi.
> - Các số liệu trong báo cáo đã cập nhật: 146 lỗi; 2 lỗi Critical đã sửa.
>
> **Cập nhật 12/12/2026 (lần 2): 13 lỗi High đã sửa và kiểm lại khi chạy.** Cả 13 lỗi đều nằm ở giao diện, có backend cũng không tự hết, nên đều được sửa. Cột cuối ghi phần chỉ backend làm được, phần này chưa làm.
>
> | Lỗi | Đã sửa | Kiểm khi chạy | Phần còn lại cho backend |
> |---|---|---|---|
> | CN-03 | F1.1.1: bàn thường chỉ thu ngân phụ trách bàn xếp. Thu ngân thanh toán ca B và quản lý ca bị khóa, có ghi lý do | Lê Thị Hoa: nút khóa, hiện lý do | API xếp bàn phải tự kiểm vai người trực theo phiên |
> | CN-04 | Mở màn không có quyền thì hiện màn "Không có quyền / Cần đăng nhập" (`shell/NoAccess.jsx`), không tự đổi tài khoản. Đăng nhập xong quay về đúng màn định mở | Chưa đăng nhập mở F1.0.5 → Cần đăng nhập → đăng nhập chủ quán → về F1.0.5. Chủ quán mở F1.1.1 → Không có quyền | Mã phiên thật và kiểm quyền ở mọi API |
> | CN-05 | F1.1.1: chọn được bàn liền kề đang Trống để ghép; API giả lập kiểm liền kề và trạng thái; bàn ghép hiện "Ghép với B05" | Ghép B05 + B06 (đặt B06 Trống khi kiểm) | Lưu nhóm bàn ghép ở máy chủ |
> | CN-06 | F1.2.4 theo trạm: máy bar chỉ thấy Bar, máy bếp chọn Bếp nóng/Bếp nướng; tiêu đề, số phiếu, báo hết món theo trạm; cột xếp theo giờ gọi (sửa luôn CN-20) | Bar: 3 phiếu bar. Bếp: Đang làm P01 18:52, S03 18:58, B01 19:00 | Phiếu thật theo trạm từ order đã gửi. Phiếu bếp nướng và bar hiện là dữ liệu minh họa |
> | CN-07 | F1.3.4: chủ quán có Duyệt / Từ chối (bắt buộc lý do); bếp trưởng có Rút lại / Gửi duyệt theo trạng thái (sửa luôn CN-21) | Chủ quán duyệt → "Hiệu lực" | Lưu phiên bản định mức và lịch sử duyệt |
> | CN-08 | F1.4.10: chủ quán có thẻ duyệt dòng tôm sú (Duyệt / Từ chối, đếm lại) | "Chờ tôi duyệt 1" → duyệt → "Đã duyệt hết", ĐC-20261115-01 | Lập phiếu điều chỉnh thật |
> | CN-09 | F1.5.1: "Tách hóa đơn" → F1.5.2, "Thanh toán" → F1.5.3; "Đề nghị giảm giá" mở form số tiền + lý do, tự báo người duyệt theo ngưỡng 20%, khóa thanh toán khi đang chờ duyệt | Bấm Thanh toán → F1.5.3; 250.000 đ → "24,6%… chủ quán duyệt" | Gửi đề nghị vào hàng đợi F1.5.4 |
> | CN-10 | F1.6.8 "Xin đổi ca" → F1.6.5 dạng form: ca xin đổi, người nhận cùng vị trí, ca nhận lại, lý do; quản lý ca mở từ menu vẫn thấy màn duyệt | Nhân viên gửi phiếu → "Đã gửi phiếu DOICA-20261115-01…" | Kiểm trùng ca, định biên từ lịch thật; người nhận đồng ý trên app |
> | CN-11 | F1.6.2: chủ quán có "Duyệt và công bố" / "Trả lại sửa" (bắt buộc lý do); quản lý ca chỉ gửi khi nháp hoặc bị trả lại | Chủ quán → "Đã công bố" | Lưu trạng thái lịch, gửi thông báo cho nhân viên |
> | CN-12 | F1.8.4: cọc = 50% gói đang chọn; bấm lại gói để bỏ trang trí (không cọc) | Cơ bản 150.000, Sinh nhật 400.000, Sự kiện 750.000 | — |
> | CN-13 | F1.8.4: khách chưa đăng nhập thấy ô trống; danh sách đặt bàn chỉ hiện sau khi tra cứu đúng số | Ô tên/SĐT trống; tra số khác → "Không có đặt bàn nào…" | Tra cứu thật theo SĐT |
> | CN-14 | F1.8.5: tab "Món đã gọi" và "Gọi thanh toán" chạy được, gọi thanh toán có xác nhận và hủy | Hai tab đổi nội dung, gửi được yêu cầu | Gửi thông báo thật cho phục vụ và thu ngân |
> | CN-15 | Trang Thực đơn bỏ link vào bàn B05, thay bằng hướng dẫn quét QR trên bàn | Không còn link tới F1.8.5 | Mã QR riêng từng bàn có mã bí mật để máy chủ kiểm |
>
> Sửa kèm (cùng chỗ code):
>
> - CN-16: cảnh báo số khách vượt số chỗ (kể cả sau ghép);
> - CN-20: sắp theo giờ gọi;
> - CN-21: nút Gửi theo trạng thái;
> - CN-35: chip khu vực theo loại chỗ;
> - UI-20: banner VIP ẩn với quản lý ca.
>
> Build đạt; không có lỗi console mới.
>
> **Cập nhật 12/12/2026 (lần 3): 44 lỗi Medium.** Đã sửa hết phần làm được ở giao diện: 42 lỗi sửa xong, 2 lỗi (CN-19, CN-47) sửa một phần. Phần chỉ backend làm được thì để lại, ghi ở cột cuối. Trước đó đã sửa kèm 4 lỗi: CN-16, CN-20, CN-21, CN-35.
>
> | Lỗi | Đã sửa | Phần còn lại |
> |---|---|---|
> | CN-17, DL-01 | B09 về Trống, có khách đặt 19:15 (đúng mẫu 01 lúc 18:40). Xếp khách vãng lai thì hiện cảnh báo "còn 35 phút", phải tích "Đã báo khách" mới xếp được. Ô Khách đặt trước chọn được khách đã đặt. Xếp vãng lai xong thì nhắc chuyển đặt trước sang bàn khác | Backend: lưu đặt trước cần chuyển bàn |
> | CN-18 | Nút "← Bàn" ở F1.2.2 về F1.2.1 | — |
> | CN-19 | Gửi dòng "Lạc rang tỏi" thì dòng thành Chờ làm, có nút Hủy món; hủy xong ghi Đã hủy | **Một phần:** chưa hiện dòng Đang làm/Đã xong ("Đề nghị hủy", "Đã phục vụ"). Lúc 20:38 mọi món của B05 đã phục vụ; thêm dòng sẽ lệch số liệu mẫu 01 |
> | CN-22 | F1.3.2: quản lý ca thấy "Đang hiện · chỉ chủ quán bật/tắt", không có toggle | — |
> | CN-23 | F1.4.3: chỉ máy kho có "Lập phiếu nhập từ đề nghị"; bếp, bar, bếp trưởng có "Rút lại đề nghị" | — |
> | CN-24 | F1.4.4: máy bếp, máy bar có ô ghi chú và nút "Đã nhận đủ" / "Báo thiếu hoặc hỏng"; không thấy nút lưu phiếu của thủ kho | Backend: lưu xác nhận |
> | CN-25, CN-28, CN-29 | F1.4.6, F1.5.6, F1.5.9: chỉ quản lý ca có nút xác nhận/duyệt; người lập thấy "Đã gửi, chờ quản lý ca…" | Backend: kiểm quyền duyệt |
> | CN-26 | F1.4.7: nút theo trạng thái (Chờ xác nhận → Rút lại sửa; Nháp → Gửi; quản lý ca → Xác nhận/Trả lại) | — |
> | CN-27 | F1.5.5: "Lập phiếu hoàn tiền" mở F1.5.6 | — |
> | CN-30 | Thêm tài khoản máy chấm công `may.chamcong` vào ROLES, form đăng nhập máy, danh sách máy F1.0.2. F1.6.6 phải đăng nhập máy mới mở; link ở F1.0.1 chỉ chọn sẵn máy | — |
> | CN-31 | F1.7.3: đậu phộng và tôm sú có nhãn "Dưới tối thiểu" | — |
> | CN-32 | F1.7.5: máy kho chỉ thấy bảng món bị chặn | — |
> | CN-33 | F1.7.6: chỉ quản lý ca có "Chốt và khóa" | — |
> | CN-34 | F1.8.6: chỉ chủ quán có "Khóa tài khoản" | — |
> | CN-36 | F1.8.4: Hủy đặt bàn mở ô nhập mã 6 số, nhập đủ mới hủy được | Backend: gửi và kiểm mã SMS |
> | CN-37, CN-38, CN-39 | F1.8.2: tab Hóa đơn có dữ liệu; form đổi mật khẩu kiểm độ dài, kiểm khớp; xóa tài khoản cần mật khẩu và ô xác nhận | Backend: kiểm mật khẩu, xóa thật |
> | CN-40 | F1.8.1: form đăng ký là ô nhập thật, có kiểm tra. Tạo xong báo đúng tên vừa nhập, không vào tài khoản anh Huy. Đăng nhập số chưa đăng ký thì báo lỗi | Backend: SMS, tạo tài khoản, trang tài khoản của số mới |
> | CN-41 | F1.1.5: có danh sách đặt phòng sắp tới, nút "Lập đặt phòng mới", màn xác nhận/từ chối yêu cầu VIP online 28/11 | Backend: danh sách thật, chặn trùng phòng |
> | CN-42 | Đổi người trực máy thì phải nhập PIN 4 số | Backend: kiểm PIN đúng |
> | CN-43 | Không thao tác 15 phút thì khóa màn hình; mở bằng PIN người trực (máy) hoặc mật khẩu (tài khoản cá nhân) | Backend: kiểm PIN/mật khẩu |
> | CN-44 | F1.0.1: đổi mật khẩu gửi giá trị đã nhập, kiểm ≥ 8 ký tự, có chữ và số, khác cũ, nhập lại khớp; bỏ mật khẩu điền sẵn | Backend: kiểm mật khẩu hiện tại |
> | CN-45 | Trang thành viên (F1.8.2, F1.8.3) không tự đăng nhập khách mẫu; hiện "Cần đăng nhập thành viên", đăng nhập xong quay lại | Backend: phiên khách thật |
> | CN-46 | F1.0.5, F1.3.5: hộp thoại đóng sẵn, mở bằng nút Sửa/Tạm ngưng của từng dòng, đóng bằng state. Bỏ đoạn đóng hộp thoại trực tiếp trên DOM trong `behaviors.js` | — |
> | CN-47 | 151 ô nhập/ô ghi chú tĩnh trên 51 màn thành ô gõ được (`input`/`textarea`). Form trang chủ, F1.8.4 và các form mới có ô chọn thật | **Một phần:** ô chọn có danh sách lấy từ dữ liệu (nhân viên, lô, nhà cung cấp…) và nút Lưu/Gửi gọi API vẫn chỉ để hiển thị. Phần này cần backend |
> | CN-48 | Trang chủ: form "Đặt bàn nhanh" là ô chọn thật; "Tiếp tục" mở F1.8.4 với ngày, giờ, số khách, khu vực đã chọn | — |
> | DL-02 | B03, B11, B16 đổi thành 4 chỗ. B16 thành Chờ dọn để vẫn còn 9/30 bàn trống và 5 bàn trong nhà ≥ 4 chỗ như mẫu 01 | — |
> | DL-05 | F1.0.4: ca bếp trưởng 14:00–23:30 | — |
> | DL-07 | F1.4.14: KPI hủy cuối ngày cả tuần 0,5 kg | — |
> | DL-09 | F1.7.4: B10 Nem chua rán 20:12, S03 Gà rang muối 20:17, B05 Ngô chiên bơ 20:20 (duyệt 20:22) | — |
> | DL-16 | F1.8.2 đổi số hóa đơn của anh Huy thành HD-20261114-0028 | — |
> | UI-01 | Nút `is-disabled` ở F1.1.5, F1.1.8 có thêm thuộc tính `disabled` | — |
> | UI-02 | Tab F1.0.1, F1.8.1, F1.8.2; chip và stepper F1.1.1, F1.8.4; chip trang KiemTraBfd đổi thành `button` (có `aria-pressed`, viền focus) | Chip lọc chỉ để hiển thị trên các màn khác thuộc phần còn lại của CN-47 |
> | UI-03 | F1.8.1 ở 375 px không còn tràn ngang (`scrollWidth = 375`) | — |
> | VB-01 | F1.4.11 bỏ chữ "khớp mẫu 01" | — |
> | VB-02 | F1.5.3: toast chỉ hiện sau khi bấm Thanh toán, bỏ chữ "Sau khi bấm:" | — |
>
> Sửa kèm UI-22 (Low): thêm `key` cho hai form ở F1.0.1 nên đổi tab không còn cảnh báo controlled/uncontrolled.
>
> Phát hiện mới, chưa sửa: P02 trong `api/mock/db.js` có 10 chỗ, còn mẫu 06 và F1.1.5 ghi 12 chỗ. *(Đã sửa ở lần 4, cùng DL-04.)*
>
> Kiểm khi chạy:
>
> - bấm thử từng lỗi ở trên với đúng tài khoản;
> - mở lần lượt 121 lượt (mọi màn của mọi tài khoản và 5 màn khách): không có lỗi chạy;
> - lúc kiểm, tạm hạ mốc tự khóa xuống 3 giây rồi trả lại 15 phút.
>
> Build đạt.
>
> **Cập nhật 12/12/2026 (lần 4): 87 lỗi Low.** 84 lỗi đã sửa xong. CN-62 sửa một phần. 2 lỗi để lại: CN-51 (cần backend) và UI-19 (cần ảnh thật của quán). Phần chỉ backend làm được ghi ở cột cuối. Không sửa BFD hay tài liệu khảo sát; tên và số liệu được chỉnh theo BFD, tổng quan và các mẫu 01–06.
>
> | Lỗi | Đã sửa | Phần còn lại |
> |---|---|---|
> | CN-49, CN-50 | F1.0.1: để trống thì báo "Nhập tên đăng nhập." hoặc "Nhập mật khẩu."; gõ lại thì lỗi mất | Backend: kiểm mật khẩu |
> | CN-51 | Không sửa | **Để lại:** nút "Tài khoản dùng thử" chỉ có trong bản demo. Khi có backend thì bỏ nút này, mọi đăng nhập đều qua API cấp mã phiên |
> | CN-52, DL-23 | Thông báo máy thu ngân không còn yêu cầu VIP; thông báo quản lý ca bỏ dòng hủy Ngô chiên bơ đã duyệt (sửa ở lần 3, khi viết lại `notes`) | Backend: thông báo theo trạng thái thật |
> | CN-53 | F1.1.10: chip Tất cả / Đang dùng / Ngừng dùng lọc được bảng | — |
> | CN-54 | F1.3.5: chip Cần chú ý / Tạm ngưng / Sắp hết lọc được bảng; số đếm trên chip và tiêu đề tính theo dữ liệu | — |
> | CN-55 | F1.2.1: B02 chỉ thành Chờ thanh toán sau khi bấm "Báo thu ngân"; B07 thành Trống sau khi bấm "Dọn xong" | Backend: gửi báo thu ngân thật |
> | CN-56 | F1.4.13: "Lập phiếu hủy lô hết hạn" mở F1.4.7 | — |
> | CN-57 | F1.5.1: phím F2 chuyển tới danh sách bàn chờ thanh toán, phím F9 mở F1.5.3. Khi đang chờ duyệt giảm giá thì F9 không chạy | — |
> | CN-58 | F1.6.6: Chấm vào / Chấm ra chọn được; kết quả chấm đếm lùi 10 giây rồi màn tự xóa ô và về trạng thái chờ | Backend: ghi giờ chấm |
> | CN-59 | F1.2.4: dòng món bấm được để báo hết hoặc mở bán lại | Backend: chặn gọi món đã hết |
> | CN-60 | F1.7.4: bấm hoặc nhấn Enter trên một dòng thì bảng chứng từ bên phải đổi theo khoản đó | Backend: chứng từ thật |
> | CN-61 | F1.6.2: quản lý ca bấm một ô (khi lịch đang nháp hoặc bị trả lại) để đổi lần lượt ca và khu; chủ quán chỉ xem | Backend: lưu lịch, kiểm định biên |
> | CN-62 | F1.7.6: thêm nút "Xuất Excel" cạnh "Xuất PDF" | **Một phần:** hai nút chưa tạo file. Cần backend xuất báo cáo |
> | CN-63 | F1.4.4: "Lưu phiếu nhập" khóa khi dòng Coca-Cola thiếu hạn sử dụng; nhập ngày thì lỗi, banner và khóa đều mất | — |
> | CN-64 | F1.1.2: bỏ nút "Hủy đặt bàn" ở yêu cầu online chưa xác nhận, chỉ còn Xác nhận / Từ chối | — |
> | CN-65 | F1.5.2: tách "Khăn lạnh" (4 × 3.000) và "Đá viên" (2 × 10.000) thành hai dòng như mẫu 03 | — |
> | CN-66 | F1.2.2: tách các dòng gộp thành Khăn lạnh, Đá viên, Gà rang muối (nửa con), Nem chua rán | — |
> | CN-67 | F1.1.3: gộp vào B08 vượt 4 chỗ thì hiện cảnh báo | — |
> | DL-03, DL-04 | P04, P02 đều 12 chỗ trong db; F1.1.5, trang chủ, F1.8.4 ghi phòng VIP 10–12 khách | — |
> | DL-06 | db: B04 liền kề B05, B05 liền kề B04 và B06, giống F1.0.3 (sửa ở lần 3) | — |
> | DL-08 | F1.1.8: Cổng bóng xong 18:10 như mẫu 06; đồng hồ màn 18:12. Hai hạng mục còn lại đánh dấu xong được; đủ 5 thì nút "Báo quản lý ca kiểm tra" mở | Backend: lưu tiến độ và ảnh |
> | DL-10 | F1.2.1: số trên chuông bằng số thông báo trong danh sách | — |
> | DL-11, DL-12, DL-13, DL-14 | F1.1.2: danh sách đặt bàn theo giờ hẹn; chị Thảo giữ S05 + S09 (liền kề trong db); danh sách chờ chỉ còn nhóm không có bàn hợp; anh Tú "5 khách (đặt 4) · B06 · nhận bàn 18:20" | — |
> | DL-15 | F1.5.8: số phiếu chốt ca đổi thành HCOC-20261113-01, không trùng tiền tố HC- của phiếu hủy hàng tươi | — |
> | DL-17 | F1.8.9: "36 khách (1 khách bị bỏ khỏi đợt)" | — |
> | DL-18, DL-19 | F1.3.1: số món theo nhóm cộng ra 80 món ăn và 30 đồ uống như tổng quan, cộng 3 đồ dùng tại bàn. F1.3.2 ghi "113 món · 110 đang kinh doanh, 3 ngừng"; F1.3.5 tính trên 110 món; trang chủ ghi 110 món ăn và đồ uống | — |
> | DL-20 | F1.1.6: tiệc P03 hẹn 19:00 như db | — |
> | DL-21 | F1.2.1: khách vãng lai 19:04 ngồi B12; B14 Trống, ghi "Giữ cho chị Linh 20:00" | — |
> | DL-22 | F1.4.1: tách "Bóng bay" thành Bóng bay xanh dương và Bóng bay trắng, mỗi mã tối thiểu 50 như F1.4.11; F1.1.9 ghi rõ bóng theo màu lấy từ các mã này | — |
> | DL-24, VB-14 | Thực đơn: Rau muống xào tỏi và Lẩu riêu cua ghi "Hết món" như F1.3.5; đổi "Lẩu riêu cua bắp bò" thành "Lẩu riêu cua" | Backend: thực đơn lấy trạng thái thật |
> | DL-25 | F1.1.5: SĐT anh Huy 0912 345 678 như F1.8.x | — |
> | DL-26 | Thực đơn: "phụ thu 10% trên tiền món sau giảm giá (không tính phí trang trí)" như QT-HD-03 và F1.5.11 | — |
> | DL-27 | F1.5.2 ghi rõ đây là trường hợp khách xin tách; hôm 14/11 B05 trả chung 1.018.000 đ (mẫu 03). "Hủy tách" về F1.5.1 | — |
> | UI-04, UI-05 | Dưới 480 px: thanh đầu chỉ còn avatar, hàng nút trong thẻ xuống dòng. Ở 375 px, F1.2.1 rộng 356 px, F1.2.2 rộng 371 px (không còn tràn) | — |
> | UI-06, UI-07 | F1.6.8 dưới 640 px: số KPI xuống dòng trong thẻ, hàng chọn tuần xuống dòng gọn; 375 px rộng 356 px | — |
> | UI-08 | Chữ tắt lấy chữ đầu của họ và tên (Trần Văn Nam → TN), giống thẻ hồ sơ | — |
> | UI-09 | Bỏ class `focus` giả ở F1.1.5, F1.5.7, F1.6.6 | — |
> | UI-10 | F1.7.1: biểu đồ khung giờ có trục giá trị (0 / 7 / 14 triệu), số trên từng cột 14/11, tooltip cả hai ngày. Tổng các cột 48,6 triệu khớp mẫu 05 | — |
> | UI-11 | F1.3.2: ô bị lỗi có viền đỏ; thông báo lỗi có biểu tượng và `role="alert"` | — |
> | UI-12 | F1.1.4: dòng Khăn lạnh được tô như các dòng đã chọn | — |
> | UI-13 | F1.1.3: thẻ P02 ghi "12 chỗ · phòng VIP" | — |
> | UI-14 | F1.8.5: danh sách Bán chạy có tiêu đề nhóm "Món ăn" và "Bia và đồ uống" | — |
> | UI-15 | F1.1.1: chỉ hiện "Ghép được với…" cho bàn liền kề đang Trống | — |
> | UI-16 | F1.0.2: mở màn thì tab "Tài khoản cá nhân" được chọn | — |
> | UI-17 | F1.1.2: tag dùng một kiểu `s-*` | — |
> | UI-18 | F1.0.1, F1.8.1: "Ghi nhớ đăng nhập", "Giữ đăng nhập trên máy này" là checkbox thật | Backend: phiên dài hạn |
> | UI-19 | Không đổi | **Để lại:** ảnh vẫn tải từ `images.unsplash.com`. Cần nhóm chọn ảnh thật của quán để đặt vào `public/` |
> | UI-20, UI-22 | Đã sửa ở lần 2 và lần 3 | — |
> | UI-21 | F1.2.4: bỏ giờ lặp ở đầu màn bếp | — |
> | VB-03 | F1.0.5, F1.5.3: "Ngân hàng giả lập" → "ngân hàng nhận tiền của quán" | — |
> | VB-04 | F1.4.4, F1.5.11, F1.6.1: ô ngày "dd/MM/yyyy" thành ô chọn ngày (`type="date"`) | — |
> | VB-05 | Ngày trên thanh đầu ghi "Thứ Bảy 14/11/2026"; màn sau nửa đêm ghi "Chủ nhật 15/11/2026 · Ngày kinh doanh 14/11/2026" (F1.4.10, F1.5.9, F1.6.4, F1.6.7, F1.7.6) | — |
> | VB-06, VB-12 | Quy ước: khách thấy "Sông Quê Club" (web, menu trang khách, F1.0.1); nhân viên thấy "Khách hàng thân thiết" như BFD. Nhóm menu theo tên nhánh BFD: Quản trị hệ thống, Bàn và đặt phòng VIP, Gọi món và chế biến, Hóa đơn và thanh toán, Nhân viên, Khách hàng thân thiết | — |
> | VB-07 | Tên khu "Sân" và "Phòng VIP" ở F1.0.3, F1.8.4, trang chủ | — |
> | VB-08 | Quy ước: trang của khách ghi "phí trang trí"; màn nhân viên ghi "phí decor" như BFD. Đã rà, không còn chỗ trộn hai kiểu trong cùng một phía | — |
> | VB-09, VB-27 | F1.3.1: "Bia và đồ uống"; loại "Phụ phí bàn" đổi thành "Đồ dùng tại bàn" | — |
> | VB-10 | Trạm chế biến chỉ còn "Bếp nóng", "Bếp nướng", "Bar" (F1.3.2, F1.3.5) | — |
> | VB-11 | Tiêu đề F1.1.1, F1.1.2, F1.1.7 theo tên lá BFD | — |
> | VB-13 | "/ đĩa" và "Hết món" ở F1.2.2, trang chủ, thực đơn | — |
> | VB-15 | Thực đơn: nhóm "Nướng" | — |
> | VB-16 | "10–12 khách" (trang chủ, F1.8.4) | — |
> | VB-17, VB-18 | "Trễ 30 giây" / "Trễ 1 phút"; "1 giờ 11 phút" | — |
> | VB-19, VB-20 | Viết hoa thứ ("Thứ Hai – Thứ Năm", "Thứ Sáu, Thứ Bảy, Chủ nhật"); cột F1.0.4 dùng cùng tên với nút chọn; bảng F1.4.14 ghi "Chủ nhật 08/11", "Thứ Hai 09/11"… | — |
> | VB-21 | Ghi tên người: "Phạm Quốc Hưng (chủ quán)" ở F1.3.3, "Hoàng Văn Bình (bếp trưởng)" ở F1.4.3, F1.6.4; "Đỗ Minh Tuấn (quản lý ca A)" ở F1.4.7 | — |
> | VB-22, VB-23 | "Khách gửi từ web"; ô ghi chú trống có gợi ý "Thêm ghi chú" | — |
> | VB-24 | F1.8.9 che SĐT kiểu "09xx xxx 112" như các màn khác | — |
> | VB-25 | F1.6.4: "Xác nhận hủy hàng tươi" | — |
> | VB-26 | F1.7.6: mọi mục "Khi bấm chốt" có dấu chấm cuối | — |
> | VB-28 | F1.1.7: "Bộ chữ dán HAPPY BIRTHDAY MINH ANH" như F1.1.8 và mẫu 06 | — |
> | VB-29, VB-30 | Trang chủ: "Gà rang muối (nửa con)" "/ đĩa"; "Bia hơi" | — |
>
> Sửa kèm: thông báo máy phục vụ đổi "B09: Nem chua rán…" thành B11, vì B09 nay là bàn Trống chờ khách đặt 19:15.
>
> Kiểm khi chạy:
>
> - F1.1.8: 3/5 → đánh dấu 2 hạng mục → 5/5, nút báo mở, bấm thành "Đã báo…";
> - F1.6.6: hiện "Màn quay về sau 9 giây" và đếm lùi;
> - F1.5.1: F2 đưa focus vào "Bàn chờ thanh toán", F9 mở F1.5.3;
> - F1.7.4: bấm dòng Hoàn tiền thì bảng phải hiện HT-20261114-01;
> - F1.6.2: quản lý ca bấm ô "B · Tầng 1" thì đổi thành "B · Sân";
> - F1.4.4: nút Lưu khóa; chọn hạn dùng thì nút mở, banner mất;
> - F1.3.2: bếp trưởng gửi đề xuất thiếu lý do thì ô lý do viền đỏ;
> - F1.7.1: biểu đồ có trục và số;
> - đo bề rộng ở 375 px cho F1.2.1, F1.2.2, F1.6.8;
> - quét lại mọi màn của mọi tài khoản: không có lỗi chạy.
>
> Build đạt.

---

## Phạm vi, căn cứ và giới hạn

**Căn cứ đối chiếu**

- `docs/survey/bfd-phan-ra-chuc-nang.md`: 78 lá BFD, bảng tài khoản (§3), xử lý tự động (§4), use case (§5.2).
- `docs/survey/README.md`, `00-tong-quan-quan-nhau.md`, `01`–`05-*.md` (quy tắc `QT-*`).
- Các biểu mẫu kịch bản `docs/survey/forms/mau-01`…`mau-06`, cùng các bất biến trong `CLAUDE.md`: bàn B05 = 1.018.000 đ, doanh thu thuần ngày 14/11 = 48.650.000 đ, bia 240 + 120 − 2 hỏng → 172 chai đếm, mực hết lúc 20:31.

**Đối tượng kiểm tra**

- `frontend/`: React 19 + Vite. Gồm:
  - 78 màn `src/screens/F1-x-y.jsx`;
  - 4 trang `src/pages/`: TrangChu, ThucDon, KiemTraBfd, NotFound;
  - các khung trang `src/shell/`: AppFrame, SiteFrame, KioskFrame, ScreenPage, common, session, behaviors;
  - lớp API giả lập `src/api/`;
  - dữ liệu `src/data/bfd.js`.

**Cách làm**

1. Đọc toàn bộ mã của 78 màn, 4 trang và các khung.
2. Chạy ứng dụng thật (`npm run dev`, cổng 5173) trên trình duyệt tích hợp. Đăng nhập bằng các tài khoản của dự án, thao tác trên 10 màn: F1.0.1, F1.0.5, F1.1.1, F1.2.2, F1.2.4, F1.3.2, F1.3.5, F1.6.8, F1.8.1, F1.8.4.
3. Quét tràn ngang tự động cả 78 màn ở khổ 768 px (máy tính bảng) và 375 px (điện thoại).
4. Chạy `npm run build`: đạt. Đọc lỗi console: có 1 cảnh báo React ở F1.0.1 (UI-22).

**Giới hạn**

- **Không có ảnh giao diện tham chiếu.** Yêu cầu nhắc tới "ảnh giao diện được cung cấp" nhưng không kèm ảnh nào. Vì vậy không đối chiếu được chi tiết hình ảnh (khoảng cách, màu, kích thước) với bản thiết kế. Bố cục chỉ được đánh giá theo tính nhất quán nội bộ và theo ảnh chụp lúc chạy.
- **76/78 màn là JSX tĩnh** (README frontend đã nói rõ). Chỉ F1.0.1 và F1.1.1 gọi API giả lập. F1.0.2, F1.3.2, F1.6.8, F1.8.1 và F1.8.4 có trạng thái cục bộ. Với màn tĩnh, "chức năng" được đánh giá theo việc giao diện có thể hiện đủ thành phần và quy tắc của lá BFD hay không. Tính năng không chạy được ghi là "Có giao diện nhưng chưa có xử lý".
- Dữ liệu giả lập nằm trong bộ nhớ và mất khi tải lại trang. Ví dụ: xếp B05 xong, tải lại thì B05 về Trống.
- Chưa đo độ tương phản màu (WCAG). Chưa đọc hết `components.css` và `tokens.css`. Phần này được bù một phần bằng quét tràn ngang khi chạy.
- Không sửa mã, không sửa BFD hay tài liệu nghiệp vụ.

---

## Phần A. Giai đoạn 1 – Đối chiếu BFD với giao diện

### A.1 Kết quả đọc BFD

| Nhánh | Tên nhánh BFD | Số lá | Thành viên |
|---|---|---|---|
| F1.0 | Quản trị hệ thống và danh mục chung | 6 | chung |
| F1.1 | Bàn, đặt bàn và decor | 10 | TV1 |
| F1.2 | Gọi món và chế biến | 5 | TV1 |
| F1.3 | Thực đơn | 5 | TV1 |
| F1.4 | Kho | 15 | TV1 |
| F1.5 | Hóa đơn và thanh toán | 11 | TV2 |
| F1.6 | Nhân viên và ca làm | 10 | TV2 |
| F1.7 | Báo cáo | 6 | TV2 |
| F1.8 | Khách hàng thân thiết | 10 | TV2 |
| **Tổng** | | **78** | |

Mỗi lá là đúng một màn hình. Giao diện có đúng 78 file màn, khớp 1:1 với 78 lá. Không có lá nào thiếu màn và không có màn nào không thuộc lá.

### A.2 Danh sách màn, trang, popup đã khảo sát

- 78 màn `F1-x-y.jsx`, đọc toàn bộ mã.
- 4 trang ngoài BFD:
  - `TrangChu` (trang giới thiệu);
  - `ThucDon` (thực đơn công khai);
  - `KiemTraBfd` (bảng đối chiếu nội bộ);
  - `NotFound` (404).
- Khung trang:
  - AppFrame: màn nhân viên, menu theo tài khoản, chuông thông báo, menu tài khoản và đổi người trực;
  - SiteFrame: web khách và trang QR;
  - KioskFrame: máy chấm công;
  - khung trống (bare);
  - đăng nhập.
- Popup và modal:
  - modal "Sửa phương thức" (F1.0.5);
  - modal "Tạm ngưng món" (F1.3.5);
  - danh sách thông báo (chuông);
  - menu tài khoản và đổi người trực;
  - `window.alert` ở "Xóa tài khoản" (F1.8.2);
  - toast tĩnh ở F1.5.3.
- Tab:
  - F1.0.1: Tài khoản cá nhân / Máy của quán (hoạt động);
  - F1.0.2: hoạt động;
  - F1.6.8: Lịch làm / Công và lỗi (hoạt động);
  - các tab còn lại (F1.1.2, F1.8.2, F1.8.3, F1.8.5…) là tĩnh.

### A.3 Master Checklist

Cột: ID | Đối tượng | Loại | GĐ1 (đối chiếu) | GĐ2 (kiểm chi tiết) | GĐ3 (kiểm chéo).

Ký hiệu:

- ✔ đã làm.
- ✔R đã kiểm bằng cách chạy thực tế (ngoài việc đọc mã).
- ✔Q chỉ kiểm bằng quét tràn ngang tự động.

| ID | Đối tượng | Loại | GĐ1 | GĐ2 | GĐ3 |
|---|---|---|---|---|---|
| CK-001 | F1.0.1 Đăng nhập, đổi mật khẩu và người trực máy | Màn | ✔ | ✔R | ✔ |
| CK-002 | F1.0.2 Tài khoản và phân quyền | Màn | ✔ | ✔Q | ✔ |
| CK-003 | F1.0.3 Khu vực và bàn | Màn | ✔ | ✔Q | ✔ |
| CK-004 | F1.0.4 Ca làm việc và định biên | Màn | ✔ | ✔Q | ✔ |
| CK-005 | F1.0.5 Phương thức thanh toán | Màn + modal | ✔ | ✔R | ✔ |
| CK-006 | F1.0.6 Tham số hệ thống | Màn | ✔ | ✔Q | ✔ |
| CK-007 | F1.1.1 Sơ đồ bàn và xếp bàn | Màn (API) | ✔ | ✔R | ✔ |
| CK-008 | F1.1.2 Phiếu đặt bàn và danh sách chờ | Màn | ✔ | ✔Q | ✔ |
| CK-009 | F1.1.3 Chuyển và gộp bàn | Màn | ✔ | ✔Q | ✔ |
| CK-010 | F1.1.4 Tách bàn | Màn | ✔ | ✔Q | ✔ |
| CK-011 | F1.1.5 Phiếu đặt phòng VIP và yêu cầu decor | Màn | ✔ | ✔Q | ✔ |
| CK-012 | F1.1.6 Duyệt phụ kiện decor ngoài bảng giá | Màn | ✔ | ✔Q | ✔ |
| CK-013 | F1.1.7 Lịch decor và giao việc decor | Màn | ✔ | ✔Q | ✔ |
| CK-014 | F1.1.8 Thực hiện việc decor | Màn | ✔ | ✔Q | ✔ |
| CK-015 | F1.1.9 Gói decor và danh mục vật tư | Màn | ✔ | ✔Q | ✔ |
| CK-016 | F1.1.10 Bảng giá phụ kiện decor | Màn | ✔ | ✔Q | ✔ |
| CK-017 | F1.2.1 Bàn trong khu vực | Màn | ✔ | ✔Q | ✔ |
| CK-018 | F1.2.2 Order của bàn | Màn | ✔ | ✔R | ✔ |
| CK-019 | F1.2.3 Duyệt hủy món sau chế biến | Màn | ✔ | ✔Q | ✔ |
| CK-020 | F1.2.4 Màn hình chế biến bếp và bar | Màn | ✔ | ✔R | ✔ |
| CK-021 | F1.2.5 Theo dõi ra món trong ca | Màn | ✔ | ✔Q | ✔ |
| CK-022 | F1.3.1 Nhóm món | Màn | ✔ | ✔Q | ✔ |
| CK-023 | F1.3.2 Món | Màn (state) | ✔ | ✔R | ✔ |
| CK-024 | F1.3.3 Phiếu ban hành giá bán | Màn | ✔ | ✔Q | ✔ |
| CK-025 | F1.3.4 Định mức món | Màn | ✔ | ✔Q | ✔ |
| CK-026 | F1.3.5 Tình trạng bán của món | Màn + modal | ✔ | ✔R | ✔ |
| CK-027 | F1.4.1 Nguyên liệu và vật tư | Màn | ✔ | ✔Q | ✔ |
| CK-028 | F1.4.2 Nhà cung cấp | Màn | ✔ | ✔Q | ✔ |
| CK-029 | F1.4.3 Phiếu đề nghị nhập hàng | Màn | ✔ | ✔Q | ✔ |
| CK-030 | F1.4.4 Phiếu nhập kho | Màn | ✔ | ✔Q | ✔ |
| CK-031 | F1.4.5 Phiếu trả nhà cung cấp | Màn | ✔ | ✔Q | ✔ |
| CK-032 | F1.4.6 Phiếu xuất hủy hàng hỏng | Màn | ✔ | ✔Q | ✔ |
| CK-033 | F1.4.7 Phiếu hủy lô hết hạn | Màn | ✔ | ✔Q | ✔ |
| CK-034 | F1.4.8 Phiếu hủy hàng tươi cuối ngày | Màn | ✔ | ✔Q | ✔ |
| CK-035 | F1.4.9 Phiếu xuất vật tư decor | Màn | ✔ | ✔Q | ✔ |
| CK-036 | F1.4.10 Biên bản kiểm kê | Màn | ✔ | ✔Q | ✔ |
| CK-037 | F1.4.11 Tồn kho hiện tại | Màn | ✔ | ✔Q | ✔ |
| CK-038 | F1.4.12 Thẻ kho | Màn | ✔ | ✔Q | ✔ |
| CK-039 | F1.4.13 Lô cận hạn và hết hạn | Màn | ✔ | ✔Q | ✔ |
| CK-040 | F1.4.14 Hủy hàng tươi và giờ hết tồn | Màn | ✔ | ✔Q | ✔ |
| CK-041 | F1.4.15 Phiếu điều chỉnh kho | Màn | ✔ | ✔Q | ✔ |
| CK-042 | F1.5.1 Hóa đơn bàn | Màn | ✔ | ✔Q | ✔ |
| CK-043 | F1.5.2 Tách hóa đơn | Màn | ✔ | ✔Q | ✔ |
| CK-044 | F1.5.3 Thanh toán hóa đơn | Màn + toast | ✔ | ✔Q | ✔ |
| CK-045 | F1.5.4 Duyệt giảm giá ngoài chương trình | Màn | ✔ | ✔Q | ✔ |
| CK-046 | F1.5.5 Tra cứu và in lại hóa đơn | Màn | ✔ | ✔Q | ✔ |
| CK-047 | F1.5.6 Phiếu hoàn tiền | Màn | ✔ | ✔Q | ✔ |
| CK-048 | F1.5.7 Phiếu thu cọc decor | Màn | ✔ | ✔Q | ✔ |
| CK-049 | F1.5.8 Phiếu hoàn cọc decor | Màn | ✔ | ✔Q | ✔ |
| CK-050 | F1.5.9 Phiếu chốt ca thu ngân | Màn | ✔ | ✔Q | ✔ |
| CK-051 | F1.5.10 Chương trình giảm giá | Màn | ✔ | ✔Q | ✔ |
| CK-052 | F1.5.11 Phụ thu và ngày lễ | Màn | ✔ | ✔Q | ✔ |
| CK-053 | F1.6.1 Hồ sơ nhân viên | Màn | ✔ | ✔Q | ✔ |
| CK-054 | F1.6.2 Lịch ca tuần | Màn | ✔ | ✔Q | ✔ |
| CK-055 | F1.6.3 Điều chuyển vai và khu vực trong ca | Màn | ✔ | ✔Q | ✔ |
| CK-056 | F1.6.4 Danh sách đóng quán | Màn | ✔ | ✔Q | ✔ |
| CK-057 | F1.6.5 Phiếu đổi ca | Màn | ✔ | ✔Q | ✔ |
| CK-058 | F1.6.6 Chấm công | Màn (kiosk) | ✔ | ✔Q | ✔ |
| CK-059 | F1.6.7 Bổ sung chấm công và xác nhận làm thêm | Màn | ✔ | ✔Q | ✔ |
| CK-060 | F1.6.8 Lịch ca và công của tôi | Màn (tab) | ✔ | ✔R | ✔ |
| CK-061 | F1.6.9 Bảng công tháng | Màn | ✔ | ✔Q | ✔ |
| CK-062 | F1.6.10 Đăng ký ca mong muốn | Màn | ✔ | ✔Q | ✔ |
| CK-063 | F1.7.1 Báo cáo doanh thu | Màn | ✔ | ✔Q | ✔ |
| CK-064 | F1.7.2 Món bán chạy | Màn | ✔ | ✔Q | ✔ |
| CK-065 | F1.7.3 Tồn kho tổng hợp và giá trị tồn | Màn | ✔ | ✔Q | ✔ |
| CK-066 | F1.7.4 Kiểm soát thất thoát | Màn | ✔ | ✔Q | ✔ |
| CK-067 | F1.7.5 Thời gian ra món và món bị chặn | Màn | ✔ | ✔Q | ✔ |
| CK-068 | F1.7.6 Chốt báo cáo ngày | Màn | ✔ | ✔Q | ✔ |
| CK-069 | F1.8.1 Đăng ký và đăng nhập tài khoản khách | Màn (state) | ✔ | ✔R | ✔ |
| CK-070 | F1.8.2 Tài khoản của tôi | Màn + alert | ✔ | ✔Q | ✔ |
| CK-071 | F1.8.3 Ví voucher và đổi điểm | Màn | ✔ | ✔Q | ✔ |
| CK-072 | F1.8.4 Đặt bàn online | Màn (state) | ✔ | ✔R | ✔ |
| CK-073 | F1.8.5 Gọi món qua QR tại bàn | Màn | ✔ | ✔Q | ✔ |
| CK-074 | F1.8.6 Hồ sơ khách hàng | Màn | ✔ | ✔Q | ✔ |
| CK-075 | F1.8.7 Chính sách điểm và hạng thành viên | Màn | ✔ | ✔Q | ✔ |
| CK-076 | F1.8.8 Mẫu voucher | Màn | ✔ | ✔Q | ✔ |
| CK-077 | F1.8.9 Đợt phát voucher khách quen | Màn | ✔ | ✔Q | ✔ |
| CK-078 | F1.8.10 Báo cáo khách hàng thân thiết | Màn | ✔ | ✔Q | ✔ |
| CK-079 | Trang chủ (`TrangChu.jsx`) | Trang ngoài BFD | ✔ | ✔R | ✔ |
| CK-080 | Thực đơn công khai (`ThucDon.jsx`) | Trang ngoài BFD | ✔ | ✔ | ✔ |
| CK-081 | Bảng đối chiếu BFD (`KiemTraBfd.jsx`) | Trang nội bộ | ✔ | ✔ | ✔ |
| CK-082 | Trang 404 (`NotFound.jsx`) | Trang | ✔ | ✔ | ✔ |
| CK-083 | AppFrame: menu, chuông, menu tài khoản, đổi người trực, quay lại | Khung | ✔ | ✔R | ✔ |
| CK-084 | SiteFrame: web khách, khung QR | Khung | ✔ | ✔R | ✔ |
| CK-085 | KioskFrame: máy chấm công | Khung | ✔ | ✔ | ✔ |
| CK-086 | Phiên và phân quyền (`session.js`, `resolveAccount`) | Logic chung | ✔ | ✔R | ✔ |
| CK-087 | Hành vi DOM chung (`behaviors.js`) | Logic chung | ✔ | ✔R | ✔ |
| CK-088 | Lớp API giả lập (`api/`) | Logic chung | ✔ | ✔R | ✔ |
| CK-089 | Build (`npm run build`) | Kỹ thuật | – | ✔R đạt | ✔ |
| CK-090 | Console trình duyệt | Kỹ thuật | – | ✔R 1 lỗi (UI-22) | ✔ |
| CK-091 | Responsive 768 px, cả 78 màn | Bố cục | – | ✔Q đạt | ✔ |
| CK-092 | Responsive 375 px, màn khách hàng và màn dùng trên điện thoại | Bố cục | – | ✔R | ✔ |
| CK-093 | Đối chiếu số liệu với `mau-01`…`mau-06` và tổng quan | Dữ liệu | ✔ | ✔ | ✔ |
| CK-094 | Thuật ngữ, chính tả, định dạng toàn hệ thống | Văn bản | ✔ | ✔ | ✔ |
| CK-095 | Tương phản màu (WCAG) | Bố cục | – | ✘ chưa đo | tồn đọng |
| CK-096 | So sánh với ảnh thiết kế tham chiếu | Bố cục | ✘ không có ảnh | ✘ | tồn đọng |

### A.4 Ma trận đối chiếu xuôi (BFD → Giao diện)

Trạng thái dùng đúng 6 mức trong yêu cầu. Khi một lá có nhiều vấn đề, ghi mức nặng nhất theo thứ tự:

1. Sai nghiệp vụ
2. Thiếu một phần
3. Chưa có xử lý

Màn ở mức "Sai nghiệp vụ" hay "Thiếu một phần" cũng là màn tĩnh (trừ F1.1.1). Cột "Bằng chứng" trỏ tới mã lỗi ở Phần D.

| ID | Nhánh lá BFD | Màn hình | Chức năng UI thể hiện | Trạng thái | Bằng chứng |
|---|---|---|---|---|---|
| CK-001 | F1.0.1 | `F1-0-1.jsx` | Đăng nhập cá nhân và máy qua API; chọn người trực; đổi mật khẩu; tài khoản dùng thử | Có nhưng thiếu một phần | CN-42, CN-43, CN-44, CN-49, CN-50, CN-51, UI-18 |
| CK-002 | F1.0.2 | `F1-0-2.jsx` | Danh sách tài khoản cá nhân/máy, quyền theo màn; tab hoạt động | Có nhưng thiếu một phần | CN-30, UI-16, CXM-07 |
| CK-003 | F1.0.3 | `F1-0-3.jsx` | Khu vực, bàn, số chỗ, bàn liền kề, mã QR | Có giao diện nhưng chưa có xử lý | DL-02, DL-03, DL-04, DL-06, VB-07 |
| CK-004 | F1.0.4 | `F1-0-4.jsx` | Ca làm, định biên theo ngày | Có giao diện nhưng chưa có xử lý | DL-05, VB-19 |
| CK-005 | F1.0.5 | `F1-0-5.jsx` | Danh sách phương thức, modal sửa | Có giao diện nhưng chưa có xử lý | CN-46, VB-03 |
| CK-006 | F1.0.6 | `F1-0-6.jsx` | Đủ các tham số BFD nêu | Có giao diện nhưng chưa có xử lý | Đạt về nội dung |
| CK-007 | F1.1.1 | `F1-1-1.jsx` | Sơ đồ bàn theo khu, lọc theo số khách, xếp bàn qua API, ghép bàn, cảnh báo đặt trước | **Có nhưng sai nghiệp vụ** | CN-01, CN-02, CN-03, CN-05, CN-16, CN-17, UI-15, UI-20, DL-01 |
| CK-008 | F1.1.2 | `F1-1-2.jsx` | Phiếu đặt bàn, yêu cầu online, danh sách chờ | Có giao diện nhưng chưa có xử lý | DL-11…DL-14, CN-64, UI-17, VB-11, VB-22 |
| CK-009 | F1.1.3 | `F1-1-3.jsx` | Chọn chế độ Chuyển/Gộp, bàn nguồn, bàn đích | Có giao diện nhưng chưa có xử lý | CN-67, UI-13 |
| CK-010 | F1.1.4 | `F1-1-4.jsx` | Chọn món chuyển sang bàn mới | Có giao diện nhưng chưa có xử lý | UI-12 |
| CK-011 | F1.1.5 | `F1-1-5.jsx` | Một phiếu đặt phòng VIP và yêu cầu decor | Có nhưng thiếu một phần | CN-41, CN-52, UI-01, UI-09, DL-25 |
| CK-012 | F1.1.6 | `F1-1-6.jsx` | Danh sách phụ kiện chờ duyệt, nút duyệt/từ chối | Có giao diện nhưng chưa có xử lý | DL-20 |
| CK-013 | F1.1.7 | `F1-1-7.jsx` | Lịch decor theo giờ, giao việc | Có giao diện nhưng chưa có xử lý | VB-11, VB-28, CXM-03 |
| CK-014 | F1.1.8 | `F1-1-8.jsx` | Danh sách hạng mục decor, đánh dấu xong | Có giao diện nhưng chưa có xử lý | DL-08, UI-01, VB-05 |
| CK-015 | F1.1.9 | `F1-1-9.jsx` | Gói decor, vật tư theo gói | Có giao diện nhưng chưa có xử lý | DL-22 (khớp `mau-06`) |
| CK-016 | F1.1.10 | `F1-1-10.jsx` | Bảng giá phụ kiện, bộ lọc | Có giao diện nhưng chưa có xử lý | CN-53 |
| CK-017 | F1.2.1 | `F1-2-1.jsx` | Thẻ bàn của khu, thông báo phục vụ | Có giao diện nhưng chưa có xử lý | CN-55, DL-10, DL-21, UI-04, VB-18 |
| CK-018 | F1.2.2 | `F1-2-2.jsx` | Chọn món, giữ tồn, gửi bếp, dòng QR chờ xác nhận | Có nhưng thiếu một phần | CN-18, CN-19, CN-66, UI-05, VB-23, CXM-05 |
| CK-019 | F1.2.3 | `F1-2-3.jsx` | Hàng đợi đề nghị hủy món | Có giao diện nhưng chưa có xử lý | DL-23 |
| CK-020 | F1.2.4 | `F1-2-4.jsx` | Phiếu theo trạng thái, hạn ra món, mốc 80%, báo hết món | **Có nhưng sai nghiệp vụ** | CN-06, CN-20, CN-59, UI-21, VB-17 |
| CK-021 | F1.2.5 | `F1-2-5.jsx` | Bảng ra món trong ca | Có giao diện nhưng chưa có xử lý | VB-17 |
| CK-022 | F1.3.1 | `F1-3-1.jsx` | Danh sách nhóm món, thứ tự | Có giao diện nhưng chưa có xử lý | DL-18, DL-19, VB-27 |
| CK-023 | F1.3.2 | `F1-3-2.jsx` | Form món; bếp trưởng đề xuất và chủ quán duyệt thời gian chuẩn (chạy được) | Có giao diện nhưng chưa có xử lý (phần duyệt đề xuất đạt) | CN-22, UI-11, VB-10 |
| CK-024 | F1.3.3 | `F1-3-3.jsx` | Phiếu ban hành giá | Có giao diện nhưng chưa có xử lý | VB-21 |
| CK-025 | F1.3.4 | `F1-3-4.jsx` | Định mức món, gửi duyệt | Có nhưng thiếu một phần | CN-07, CN-21 |
| CK-026 | F1.3.5 | `F1-3-5.jsx` | Danh sách trạng thái bán, modal tạm ngưng | Có giao diện nhưng chưa có xử lý | CN-46, CN-54 |
| CK-027 | F1.4.1 | `F1-4-1.jsx` | Danh mục nguyên liệu, vật tư | Có giao diện nhưng chưa có xử lý | DL-22 |
| CK-028 | F1.4.2 | `F1-4-2.jsx` | Danh mục nhà cung cấp | Có giao diện nhưng chưa có xử lý | Đạt về nội dung |
| CK-029 | F1.4.3 | `F1-4-3.jsx` | Phiếu đề nghị nhập | **Có nhưng sai nghiệp vụ** | CN-23, VB-21 |
| CK-030 | F1.4.4 | `F1-4-4.jsx` | Phiếu nhập theo lô, hạn sử dụng | Có nhưng thiếu một phần | CN-24, CN-63, VB-04 |
| CK-031 | F1.4.5 | `F1-4-5.jsx` | Phiếu trả nhà cung cấp | Có giao diện nhưng chưa có xử lý | Đạt về nội dung (giá vốn 9.167 khớp) |
| CK-032 | F1.4.6 | `F1-4-6.jsx` | Phiếu hủy hàng hỏng, xác nhận | **Có nhưng sai nghiệp vụ** | CN-25, CXM-06 |
| CK-033 | F1.4.7 | `F1-4-7.jsx` | Phiếu hủy lô hết hạn | Có giao diện nhưng chưa có xử lý | CN-26, VB-21 |
| CK-034 | F1.4.8 | `F1-4-8.jsx` | Phiếu hủy hàng tươi | Có giao diện nhưng chưa có xử lý | Đạt về nội dung (khớp HC-20261114-01) |
| CK-035 | F1.4.9 | `F1-4-9.jsx` | Phiếu xuất vật tư decor | Có giao diện nhưng chưa có xử lý | Đạt về nội dung (khớp `mau-06`) |
| CK-036 | F1.4.10 | `F1-4-10.jsx` | Biên bản kiểm kê, dòng chênh lệch | Có nhưng thiếu một phần | CN-08, VB-05 |
| CK-037 | F1.4.11 | `F1-4-11.jsx` | Tồn sổ, giữ, khả dụng | Có giao diện nhưng chưa có xử lý | VB-01, DL-22 |
| CK-038 | F1.4.12 | `F1-4-12.jsx` | Thẻ kho bia | Có giao diện nhưng chưa có xử lý | Đạt về nội dung (240 + 120 − 188 = 172) |
| CK-039 | F1.4.13 | `F1-4-13.jsx` | Lô cận hạn, hết hạn | Có giao diện nhưng chưa có xử lý | CN-56 |
| CK-040 | F1.4.14 | `F1-4-14.jsx` | Hủy hàng tươi theo ngày, giờ hết tồn | Có giao diện nhưng chưa có xử lý | DL-07, VB-20 |
| CK-041 | F1.4.15 | `F1-4-15.jsx` | Phiếu điều chỉnh | Có giao diện nhưng chưa có xử lý | Đạt về nội dung |
| CK-042 | F1.5.1 | `F1-5-1.jsx` | Hóa đơn bàn B05, giảm giá, voucher, nút sang tách/thanh toán | Có nhưng thiếu một phần | CN-09, CN-57 |
| CK-043 | F1.5.2 | `F1-5-2.jsx` | Tách hóa đơn | Có giao diện nhưng chưa có xử lý | CN-65, DL-27 |
| CK-044 | F1.5.3 | `F1-5-3.jsx` | Thanh toán nhiều phương thức | Có giao diện nhưng chưa có xử lý | VB-02, VB-03 |
| CK-045 | F1.5.4 | `F1-5-4.jsx` | Hàng đợi duyệt giảm giá | Có giao diện nhưng chưa có xử lý | CXM-09 |
| CK-046 | F1.5.5 | `F1-5-5.jsx` | Tra cứu, in lại hóa đơn | Có nhưng thiếu một phần | CN-27, DL-16, CXM-04 |
| CK-047 | F1.5.6 | `F1-5-6.jsx` | Phiếu hoàn tiền | **Có nhưng sai nghiệp vụ** | CN-28 |
| CK-048 | F1.5.7 | `F1-5-7.jsx` | Phiếu thu cọc decor | Có giao diện nhưng chưa có xử lý | Đạt về nội dung |
| CK-049 | F1.5.8 | `F1-5-8.jsx` | Phiếu hoàn cọc decor | Có giao diện nhưng chưa có xử lý | DL-15 |
| CK-050 | F1.5.9 | `F1-5-9.jsx` | Phiếu chốt ca thu ngân | **Có nhưng sai nghiệp vụ** | CN-29, VB-05 |
| CK-051 | F1.5.10 | `F1-5-10.jsx` | Chương trình giảm giá | Có giao diện nhưng chưa có xử lý | Đạt về nội dung |
| CK-052 | F1.5.11 | `F1-5-11.jsx` | Phụ thu, ngày lễ | Có giao diện nhưng chưa có xử lý | VB-04, DL-26 |
| CK-053 | F1.6.1 | `F1-6-1.jsx` | Hồ sơ nhân viên | Có giao diện nhưng chưa có xử lý | VB-04 |
| CK-054 | F1.6.2 | `F1-6-2.jsx` | Lịch ca tuần, gửi duyệt | Có nhưng thiếu một phần | CN-11, CN-61 |
| CK-055 | F1.6.3 | `F1-6-3.jsx` | Điều chuyển vai trong ca | Có giao diện nhưng chưa có xử lý | Đạt về nội dung |
| CK-056 | F1.6.4 | `F1-6-4.jsx` | Danh sách đóng quán | Có giao diện nhưng chưa có xử lý | VB-21, VB-25 |
| CK-057 | F1.6.5 | `F1-6-5.jsx` | Một phiếu đổi ca đang chờ duyệt | Có nhưng thiếu một phần | CN-10 |
| CK-058 | F1.6.6 | `F1-6-6.jsx` | Màn chấm công tại quầy | Có nhưng thiếu một phần | CN-30, CN-58 |
| CK-059 | F1.6.7 | `F1-6-7.jsx` | Bổ sung chấm công, xác nhận làm thêm | Có giao diện nhưng chưa có xử lý | CXM-12 |
| CK-060 | F1.6.8 | `F1-6-8.jsx` | Lịch làm và công của tôi (tab chạy được), nút xin đổi ca | Có nhưng thiếu một phần | CN-10, UI-06, UI-07, UI-08 |
| CK-061 | F1.6.9 | `F1-6-9.jsx` | Bảng công tháng | Có giao diện nhưng chưa có xử lý | Đạt về nội dung (khớp `mau-04`) |
| CK-062 | F1.6.10 | `F1-6-10.jsx` | Đăng ký ca mong muốn | Có giao diện nhưng chưa có xử lý | Đạt về nội dung |
| CK-063 | F1.7.1 | `F1-7-1.jsx` | Báo cáo doanh thu | Có giao diện nhưng chưa có xử lý | UI-10 (số liệu khớp `mau-05`) |
| CK-064 | F1.7.2 | `F1-7-2.jsx` | Món bán chạy | Có giao diện nhưng chưa có xử lý | Đạt về nội dung |
| CK-065 | F1.7.3 | `F1-7-3.jsx` | Tồn kho tổng hợp, cảnh báo | Có nhưng thiếu một phần | CN-31 |
| CK-066 | F1.7.4 | `F1-7-4.jsx` | Thất thoát: hủy món, hủy hàng, chênh kiểm kê | Có giao diện nhưng chưa có xử lý | DL-09, CN-60 |
| CK-067 | F1.7.5 | `F1-7-5.jsx` | Thời gian ra món, món bị chặn | **Có nhưng sai nghiệp vụ** | CN-32 |
| CK-068 | F1.7.6 | `F1-7-6.jsx` | Chốt báo cáo ngày, xuất file | **Có nhưng sai nghiệp vụ** | CN-33, CN-62, VB-26 |
| CK-069 | F1.8.1 | `F1-8-1.jsx` | Đăng ký, đăng nhập khách | Có giao diện nhưng chưa có xử lý | CN-40, UI-03, VB-06 |
| CK-070 | F1.8.2 | `F1-8-2.jsx` | Điểm, hạng, lịch sử, cài đặt tài khoản | Có nhưng thiếu một phần | CN-37, CN-38, CN-39, CN-45, DL-16, VB-08 |
| CK-071 | F1.8.3 | `F1-8-3.jsx` | Ví voucher, đổi điểm | Có giao diện nhưng chưa có xử lý | Đạt về nội dung (270 điểm, thiếu 30) |
| CK-072 | F1.8.4 | `F1-8-4.jsx` | Đặt bàn/phòng, gói decor, tra cứu đặt bàn | **Có nhưng sai nghiệp vụ** | CN-12, CN-13, CN-35, CN-36, UI-19, VB-16 |
| CK-073 | F1.8.5 | `F1-8-5.jsx` | Thực đơn QR, giỏ món, gọi thanh toán | Có nhưng thiếu một phần | CN-14, UI-14, VB-09, VB-13 |
| CK-074 | F1.8.6 | `F1-8-6.jsx` | Hồ sơ khách, khóa tài khoản | **Có nhưng sai nghiệp vụ** | CN-34 |
| CK-075 | F1.8.7 | `F1-8-7.jsx` | Chính sách điểm, hạng | Có giao diện nhưng chưa có xử lý | Đạt về nội dung (Bạc 5 tr, Vàng 20 tr) |
| CK-076 | F1.8.8 | `F1-8-8.jsx` | Mẫu voucher | Có giao diện nhưng chưa có xử lý | Đạt về nội dung (VC-01…05 khớp F1.8.3) |
| CK-077 | F1.8.9 | `F1-8-9.jsx` | Đợt phát voucher | Có giao diện nhưng chưa có xử lý | DL-17, VB-24 |
| CK-078 | F1.8.10 | `F1-8-10.jsx` | Báo cáo khách hàng thân thiết | Có giao diện nhưng chưa có xử lý | CXM-11 |

**Tổng hợp trạng thái 78 lá**

| Trạng thái | Số lá |
|---|---|
| Đầy đủ và phù hợp | 0 |
| Có nhưng thiếu một phần | 16 |
| Có nhưng sai nghiệp vụ | 10 |
| Chưa có trên giao diện | 0 |
| Có giao diện nhưng chưa có xử lý | 52 |
| Không xác định được do thiếu căn cứ | 0 |

Không lá nào đạt "Đầy đủ và phù hợp", vì mọi màn đều có ít nhất một thao tác chính chưa chạy. F1.3.2 gần nhất: luồng đề xuất/duyệt thời gian chuẩn chạy đúng, nhưng "Lưu món" và "Thêm món" là tĩnh.

### A.5 Ma trận đối chiếu ngược (Giao diện → BFD)

Cả 78 màn đều thuộc đúng một lá. Bảng dưới liệt kê các thành phần **ngoài** chức năng chính của lá, hoặc các thành phần có ánh xạ đáng chú ý.

| Màn hình | Thành phần | Nhánh BFD | Kết quả |
|---|---|---|---|
| TrangChu | Toàn trang giới thiệu, form "Đặt bàn nhanh" | Không có lá; cổng vào F1.8.4 | Ngoài BFD, chấp nhận được (trang công khai). Form đặt bàn không chạy (CN-48) |
| ThucDon | Thực đơn công khai | Không có lá | Ngoài BFD, chấp nhận được |
| ThucDon | Nút "Gọi món tại bàn" | F1.8.5 | **Sai**: vào thẳng bàn B05, bỏ qua QR (CN-15) |
| KiemTraBfd | Bảng đối chiếu lá ↔ màn ↔ tài khoản | Không có lá (công cụ nội bộ) | Ngoài BFD. Ghi cứng "Máy chấm công" cho F1.6.6, tài khoản này không có trong ROLES (CN-30) |
| NotFound | Trang 404 | Không có lá | Đạt |
| F1.0.1 | "Tài khoản cá nhân dùng thử / Máy của quán dùng thử: bấm để vào ngay" | Ngoài F1.0.1 | Thành phần demo, bỏ qua mật khẩu (CN-51) |
| F1.0.1 | Link "Mở máy chấm công tại quầy" | F1.6.6 | Mở F1.6.6 không cần đăng nhập máy (CN-30) |
| F1.0.1 | "Quên mật khẩu?" | F1.0.1 | Có, `href="#"`, chưa có xử lý |
| AppFrame | Chuông thông báo | BFD §4 (xử lý tự động) | Có. Có thông báo gửi sai người nhận (CN-52), có thông báo không còn đúng (DL-23) |
| AppFrame | Menu tài khoản: đổi người trực, khóa máy | F1.0.1 | Có, nhưng không hỏi PIN (CN-42) và không tự khóa (CN-43) |
| AppFrame | Nút "Quay lại" trên thanh đầu | Điều hướng chung | Đạt (có ở mọi màn không phải màn chính) |
| F1.1.1 | "Chuyển yêu cầu VIP" | F1.1.1 → F1.1.5 | Có giao diện, chưa có xử lý. Vẫn hiện với quản lý ca (UI-20) |
| F1.2.4 | Khối "Báo hết món" | F1.2.4 (QT-TD-03) | Đúng lá. Máy bar thấy món của bếp (CN-06) |
| F1.3.2 | Khối đề xuất thời gian chuẩn | F1.3.2 | Đúng lá, chạy đúng |
| F1.5.1 | Gợi ý phím tắt "F2 tìm bàn · F9 thanh toán" | Không có trong BFD | Ngoài BFD, chưa cài (CN-57) |
| F1.5.3 | Toast "Sau khi bấm: …" | F1.5.3 | Lời chú thích mockup lộ ra giao diện (VB-02) |
| F1.4.11 | Ghi chú "khớp mẫu 01" | Không thuộc nghiệp vụ | Ghi chú tài liệu lộ ra giao diện (VB-01) |
| F1.8.2 | `window.alert` "Xóa tài khoản" | F1.8.2 | Có, nhưng thiếu ô nhập mật khẩu (CN-38) |
| F1.8.4 | Khối "Đặt bàn của bạn" (tra cứu theo SĐT) | F1.8.4 | Đúng lá. Lộ dữ liệu người khác (CN-13) |
| SiteFrame | Tự đăng nhập thành viên mẫu | Không có trong BFD | Ngoài BFD, sai so với luồng đăng nhập F1.8.1 (CN-45) |

**Kết luận GĐ1:** độ bao phủ lá → màn đạt 78/78. Không có màn mồ côi. Có 26 lá thiếu hoặc sai nghiệp vụ. 52 lá chỉ có giao diện.

**Điều kiện chuyển GĐ2 (đạt):**

- đã đọc đủ 78 lá và 78 màn;
- Master Checklist có ID cho mọi đối tượng;
- hai ma trận đã lập;
- các giới hạn (không có ảnh, màn tĩnh) đã ghi nhận.

---

## Phần B. Giai đoạn 2 – Kiểm tra chi tiết

### B.1 Phạm vi đã kiểm

- **Chức năng và nghiệp vụ:** đối chiếu từng màn với quy tắc `QT-*` liên quan và cột "Người dùng" của lá BFD. Riêng phân quyền, kiểm xem tài khoản nào thấy nút nào.
- **Trạng thái:** trạng thái phiếu so với nút hiển thị; bộ lọc so với dữ liệu; disabled; modal.
- **Điều hướng:** mọi nút và link dẫn tới màn khác; luồng giữa các màn.
- **Bố cục và responsive:** quét 78 màn ở 768 px và 375 px; chụp màn khi chạy.
- **Văn bản:** thuật ngữ, định dạng ngày và thời lượng, viết hoa, ghi chú nội bộ lộ ra.
- **Dữ liệu:** đối chiếu chéo giữa các màn, với `mau-01`…`mau-06` và với tổng quan.

### B.2 Thao tác đã chạy thực tế

| Thao tác | Kết quả quan sát | Mã |
|---|---|---|
| F1.0.1: bấm Đăng nhập khi để trống | Báo "Sai tên đăng nhập hoặc mật khẩu." | CN-49 |
| F1.0.1: tên sai "abc" | Báo lỗi đúng | Đạt |
| F1.0.1: mở máy thu ngân, người trực Lê Thị Hoa (thu ngân thanh toán) | Vào F1.1.1, menu đủ nhóm thu ngân | Đạt (đăng nhập) |
| F1.1.1 (Lê Thị Hoa): chọn B05 → "Xếp khách, mở order" | "Đã xếp 4 khách vào B05", số trống 9 → 8 | CN-03 |
| F1.1.1: chọn B09 (Đã đặt, khách hẹn 19:15) | "Bàn không ở trạng thái Trống nên không xếp khách mới được.", nút khóa | CN-01, CN-17 |
| Đăng nhập quản lý ca (tuan.dm) → F1.1.1 → Phòng VIP → P02 Trống | "Phòng VIP chỉ quản lý ca xếp.", nút `disabled=true` | CN-02, UI-20 |
| Quản lý ca mở URL `/man-hinh/F1-0-5` | `sq-role` thành `chuquan`, avatar "QH". `sq-token` vẫn là `mock-thungan` | CN-04 |
| F1.0.5: bấm "Đóng" modal, rồi "Thêm phương thức", rồi "Sửa" | Modal đóng, không mở lại được | CN-46 |
| F1.3.5: bấm "Giữ bán" rồi "Tạm ngưng" | Modal đóng, không mở lại được | CN-46 |
| F1.2.2: bấm "← Bàn" | Đường dẫn không đổi | CN-18 |
| Máy quầy bar (Ngô Thị Lan) → F1.2.4 | Tiêu đề "BẾP NÓNG", món ăn của bếp; bấm chip "Bar" không đổi | CN-06 |
| Chủ quán → F1.3.2 → "Duyệt 22 phút" | "Đã duyệt lúc 11:30: thời gian chuẩn 20 → 22 phút", danh sách cập nhật 22 phút | Đạt |
| F1.8.4: chọn gói "Cơ bản" (300.000 đ) | Banner vẫn "Đặt cọc 400.000 đ (50% phí trang trí)" | CN-12 |
| F1.8.4: chọn "Bàn thường" | Phần trang trí ẩn đúng; chip khu vực vẫn bật "Phòng VIP" | CN-35 |
| F1.8.4: khách chưa đăng nhập | Thấy họ tên, SĐT và 3 lượt đặt bàn của Nguyễn Quang Huy | CN-13 |
| 375 px: F1.8.1 | Trang rộng 385 px (tràn 10 px) do `.join-art` và `.panel` | UI-03 |
| 375 px: F1.6.8 | Chữ "16:00 hôm nay" tràn khỏi thẻ KPI; nút chọn tuần xuống dòng lệch | UI-06, UI-07 |
| 375 px: F1.2.1, F1.2.2 | Tràn 513 px và 382 px | UI-04, UI-05 |
| 768 px: cả 78 màn | Không màn nào tràn ngang | Đạt |
| `npm run build` | Build xong trong 2,2 giây, không lỗi | Đạt |
| Console, lọc riêng lỗi | Chuyển sang tab "Máy của quán" ở F1.0.1 → "A component is changing a controlled input to be uncontrolled". Các màn khác đã chạy không có lỗi | UI-22 |

### B.3 Các mục đã kiểm tra và đạt

- Lá ↔ màn khớp 1:1 (78/78). Menu của mỗi tài khoản chỉ liệt kê các màn tài khoản đó được dùng.
- F1.0.1:
  - đăng nhập sai báo lỗi;
  - đăng nhập đúng vào màn chính theo tài khoản;
  - chọn người trực ghi đúng tên lên thanh đầu.
- F1.1.1:
  - số bàn trống cập nhật sau khi xếp;
  - "Chỉ bàn hợp 4 khách" làm mờ các bàn 2 chỗ;
  - đếm theo trạng thái đúng (5 + 2 + 7 + 1 + 1 = 16 bàn tầng 1);
  - "Còn 9/30 bàn trống" khớp `mau-01`.
- F1.3.2: luồng bếp trưởng đề xuất → chủ quán duyệt chạy đúng. Quản lý ca chỉ thấy dòng "Chỉ chủ quán duyệt hoặc từ chối".
- F1.8.4: chọn "Bàn thường" thì ẩn phần trang trí phòng VIP. Chọn gói decor thì gói được đánh dấu.
- F1.2.4: hạn ra món = giờ gọi + thời gian chuẩn; mốc vàng 80% và đỏ khi quá hạn đúng QT-BG-09.
- F1.6.8:
  - tab Lịch làm / Công và lỗi chạy được;
  - 86 g 30 + 7 g 48 = 94 g 18 khớp F1.6.9.
- Số liệu khớp kịch bản:
  - B05 = 1.050.000 − 32.000 = 1.018.000 (F1.5.1, F1.5.3);
  - tạm tính 1.054.000 (F1.2.1);
  - 1.104.000 (F1.2.2, F1.8.5);
  - bia 240 + 120 − 188 = 172 (F1.4.12);
  - các tổng của `mau-05` (F1.7.1, F1.7.2);
  - `mau-04` (F1.6.7, F1.6.9);
  - `mau-06` (F1.1.9, F1.4.9, F1.5.7, F1.5.11 = 407.000);
  - điểm 270, thiếu 30 (F1.8.2, F1.8.3);
  - ngưỡng hạng Bạc 5 tr, Vàng 20 tr (F1.8.7, F1.8.8).
- F1.4.14: tổng lượt chặn 5 + 3 + 9 = 17 và 3/7 ngày hết tồn trước 22:00 đúng với bảng.
- F1.0.6 có đủ tham số BFD nêu.
- Build đạt, khổ 768 px đạt cho cả 78 màn.

### B.4 Kết quả

Toàn bộ bảng lỗi nằm ở Phần D, mục 3 đến mục 5. Số lỗi: 2 Critical (đã sửa sau khi khóa kết quả), 13 High, 44 Medium, 87 Low (tổng 146). Có 13 mục chưa xác minh (Phần D, mục 6).

**Điều kiện chuyển GĐ3 (đạt):** mọi mục CK-001…CK-094 đã có kết quả GĐ2. CK-095 và CK-096 ghi rõ là không làm được và lý do.

---

## Phần C. Giai đoạn 3 – Kiểm chéo, kiểm toán và khóa kết quả

### C.1 Kiểm toán độ bao phủ

| Hạng mục | Đã kiểm | Tổng | Ghi chú |
|---|---|---|---|
| Lá BFD đọc mã và đối chiếu | 78 | 78 | |
| Màn chạy thực tế có thao tác | 10 | 78 | 68 màn còn lại là tĩnh. Đọc mã cho kết quả tương đương, quét bố cục tự động |
| Màn quét tràn ngang 768 px | 78 | 78 | |
| Màn quét tràn ngang 375 px | 78 | 78 | Kết quả quét trong iframe có lệch 7 px do thanh cuộn (xem C.3). Màn dùng trên điện thoại được kiểm lại bằng giả lập thiết bị |
| Trang ngoài BFD | 4 | 4 | |
| Khung và logic chung | 6 | 6 | |
| Biểu mẫu kịch bản | 6 | 6 | `mau-04` chỉ tra cứu theo từ khóa |
| Tương phản màu | 0 | 1 | Tồn đọng |
| Ảnh thiết kế tham chiếu | 0 | 1 | Không được cung cấp |

### C.2 Kiểm chéo theo 5 hướng

**1. BFD → UI.** Cả 78 lá đều có màn. Đối chiếu lại cột "Người dùng" của từng lá với ROLES và với nút hiển thị. Kết quả: 10 lá sai về tách quyền lập, duyệt và xem:

- F1.1.1, F1.4.3, F1.4.6, F1.5.6, F1.5.9, F1.7.5, F1.7.6, F1.8.6 (người không có quyền thấy nút thao tác);
- F1.3.4, F1.4.10, F1.6.2 (người duyệt không có nút duyệt);
- F1.2.4 (trạm bar thấy màn bếp).

Gốc chung: màn không hiển thị theo tài khoản, chỉ F1.3.2 làm việc này.

**2. UI → BFD.** Không có màn mồ côi. Các thành phần ngoài BFD đã liệt kê ở A.5:

- tài khoản dùng thử;
- tự đăng nhập thành viên;
- phím tắt F2/F9;
- ghi chú tài liệu lộ ra giao diện.

**3. Theo luồng nghiệp vụ** (đi hết từng luồng qua các màn):

| Luồng | Đường đi | Điểm đứt hoặc sai |
|---|---|---|
| NV01: khách vãng lai | F1.1.1 → F1.2.1 → F1.2.2 → F1.2.4 → F1.2.2 → F1.5.1 | Xếp bàn chạy được, nhưng không chặn thu ngân thanh toán (CN-03). Order "← Bàn" chết (CN-18). F1.5.1 không sang tách, thanh toán, giảm giá (CN-09) |
| NV01: khách đặt trước đến | F1.1.2 → F1.1.1 | **Đứt**: bàn Đã đặt không xếp được (CN-01) |
| NV01: phòng VIP | F1.1.5 → F1.1.1 (quản lý ca) | **Đứt**: không ai xếp được phòng VIP (CN-02) |
| NV01: decor | F1.8.4 / F1.1.5 → F1.5.7 → F1.1.7 → F1.1.8 → F1.4.9 → F1.5.1 | Tiền cọc hiển thị sai trên web (CN-12). F1.1.5 thiếu danh sách và xác nhận yêu cầu online (CN-41). Giờ cổng bóng lệch (DL-08) |
| NV01: hủy món | F1.2.2 → F1.2.3 → F1.7.4 | Không có nút đề nghị hủy trên dòng (CN-19). F1.7.4 lệch giờ và bàn (DL-09) |
| NV02: nhập kho | F1.4.3 → F1.4.4 → (bếp/bar xác nhận nhận hàng) | Bếp và bar không có thao tác xác nhận (CN-24) |
| NV02: kiểm kê | F1.4.10 → duyệt → F1.4.15 | **Đứt**: không có nút duyệt (CN-08) |
| NV02: định mức | F1.3.4 (bếp trưởng) → chủ quán duyệt | **Đứt**: chủ quán không có nút duyệt (CN-07) |
| NV03: thanh toán | F1.5.1 → F1.5.2 → F1.5.3 | **Đứt** điều hướng (CN-09) |
| NV03: hoàn tiền | F1.5.5 → F1.5.6 | **Đứt** điều hướng (CN-27). Người lập thấy nút duyệt (CN-28) |
| NV04: lịch ca | F1.6.10 → F1.6.2 → chủ quán duyệt, công bố → F1.6.8 | **Đứt**: chủ quán không duyệt được (CN-11) |
| NV04: đổi ca | F1.6.8 → F1.6.5 | **Đứt**: nhân viên không có form đề nghị (CN-10) |
| NV05: thành viên | F1.8.1 → F1.8.2 → F1.8.3 → F1.5.1 | Đăng ký tên A vào tài khoản B (CN-40). F1.5.1 chỉ minh họa trường hợp "chưa gắn tài khoản" |
| NV05: QR | Quét QR → F1.8.5 → F1.2.2 (chờ xác nhận) | Trang Thực đơn vào thẳng B05 (CN-15). "Gọi thanh toán" chết (CN-14) |

**4. Theo loại thành phần.**

| Loại | Kết quả |
|---|---|
| Ô nhập | Chỉ F1.0.1, F1.8.1 và một phần F1.1.1 là ô thật. Còn lại là `div.input` (CN-47) |
| Nút | Phần lớn không có xử lý. Nút "is-disabled" giả (UI-01) |
| Tab, chip, segment | Chỉ F1.0.1, F1.0.2, F1.6.8 và chip khu ở F1.1.1 chạy. Chip lọc đang bật không khớp dữ liệu (CN-53, CN-54) |
| Modal | Mở sẵn, không mở lại được (CN-46) |
| Checkbox, toggle, stepper | Tĩnh. Riêng stepper F1.1.1 chạy, nhưng không có giới hạn trên (CN-16) |
| Bảng | Hiển thị tốt, cuộn ngang trong khung ở 375 px |
| Thông báo | Có. Số trên badge sai (DL-10), thông báo cũ không cập nhật (DL-23), gửi sai người nhận (CN-52) |
| Bàn phím | Chip, segment, stepper là `span onClick`, không dùng được bằng bàn phím (UI-02) |

**5. Theo văn bản.** Rà lại toàn hệ thống các nhóm thuật ngữ:

- tên chương trình thành viên;
- tên khu;
- tên trạm;
- tên nhóm đồ uống;
- phí trang trí/decor;
- định dạng ngày và thời lượng;
- tên món và đơn vị.

Mỗi nhóm có một mã VB ở Phần D, mục 5.

### C.3 Đối chiếu giữa các giai đoạn (điều chỉnh kết luận)

| Nội dung | GĐ1/GĐ2 ban đầu | Sau kiểm chéo | Lý do |
|---|---|---|---|
| F1.3.5: bếp trưởng thấy nút "Tạm ngưng" | Ghi là lỗi phân quyền | **Rút lại** | Lá F1.3.5 ghi người dùng là "Quản lý ca, bếp trưởng" |
| F1.1.8: chữ lặp "Ca B · Sân · Khu Sân" | Nghi ngờ khi đọc mã | **Rút lại** | Tìm trong mã không thấy chuỗi "Khu Sân" |
| 375 px: gần như mọi màn nhân viên rộng 382 px | Kết quả quét lần 1 | **Rút lại**, chỉ giữ F1.2.2 (7 px) | Quét lần 1 trong iframe có thanh cuộn 7 px. Quét lại khi giả lập thiết bị thì F1.6.8, F1.8.2–F1.8.5, F1.6.6 rộng đúng 375 |
| F1.1.1: banner "…chuyển cho ." thiếu tên | Thấy qua công cụ đọc trang | **Rút lại** | Công cụ bỏ phần chữ đậm. Màn thật hiện đủ "Đỗ Minh Tuấn" |
| F1.1.1: bấm "Xếp" 2 lần trả 409 | Ghi là lỗi khi đọc mã | Chuyển sang **chưa xác minh** (CXM-02) | Khi chạy, nút khóa ngay sau khi xếp xong, không tái hiện được |
| CN-01, CN-02 | High | **Nâng lên Critical** | Chạy thực tế xác nhận luồng chính bị chặn hoàn toàn, không có đường vòng |
| CN-04: đổi tài khoản qua URL | Ghi chú "thiết kế demo" | **Giữ, High** | Chạy thực tế: vai trò bị ghi đè, mã phiên không khớp vai trò |
| F1.4.14: KPI hủy cả tuần | Đạt ở lần đọc đầu | **Đổi thành lỗi** DL-07 | Kiểm lại: 0,3 + 0,2 = 0,5 kg, màn ghi 0,2 kg |
| Console trình duyệt | "Không có lỗi" | **Đổi thành lỗi** UI-22 (bổ sung sau khi khóa kết quả) | Lần đầu chỉ đọc 30 dòng log cuối. Lọc riêng lỗi thì thấy cảnh báo React ở F1.0.1 |

### C.4 Mở rộng lỗi hệ thống

- **Không hiển thị theo tài khoản** (gốc của CN-07, 08, 10, 11, 22, 23, 25, 28, 29, 32, 33, 34): mọi màn có cả người lập và người duyệt, hoặc người chỉ xem, đều bị ảnh hưởng. Đã rà hết các lá có cột "Người dùng" gồm hai vai trở lên. Các màn còn lại đều trung tính, không lộ nút sai: F1.1.6, F1.2.3, F1.4.8, F1.4.9, F1.5.8, F1.6.7, F1.6.9.
- **Màn tĩnh** (CN-47): áp dụng cho 76 màn. Không lặp lại thành từng lỗi riêng. Chỉ tách riêng những chỗ mà chữ trên màn hứa một hành vi không có (CN-57 đến CN-61).
- **Định dạng ngày** (VB-05) và **thuật ngữ** (VB-06 đến VB-10): đã rà toàn bộ thư mục `src`.

### C.5 Kiểm lại các mục "đạt"

Đã kiểm lại các mục đạt về số liệu: F1.4.12, F1.5.1, F1.5.3, F1.6.9, F1.7.1, F1.8.3, F1.8.7. Kết quả giữ nguyên.

F1.4.14 đổi từ đạt sang lỗi (DL-07). F1.3.2 chạy lại vẫn đạt.

### C.6 Khóa kết quả

Kết quả khóa tại commit `ae2f27d`. Bảng lỗi Phần D là bản cuối, gồm 145 lỗi và 13 mục chưa xác minh. Sau khi khóa, bổ sung UI-22 thành 146 lỗi; CN-01 và CN-02 đã sửa.

Mọi lỗi Critical và High đều có bằng chứng ở dạng số dòng trong mã. Các lỗi CN-01, CN-02, CN-03, CN-04, CN-06, CN-12, CN-13 còn có thêm bằng chứng chạy thực tế.

### C.7 Danh sách tồn đọng

1. Chưa so với ảnh thiết kế, vì không có ảnh (CK-096).
2. Chưa đo tương phản màu, kể cả chủ đề tối của màn bếp (CK-095).
3. 13 mục chưa xác minh ở Phần D, mục 6.
4. 68 màn tĩnh chưa thể kiểm hành vi thật. Cần kiểm lại khi có xử lý hoặc có backend.

---

## Phần D. Báo cáo cuối

### 1. Tổng quan

| Chỉ số | Giá trị |
|---|---|
| Số nhánh lá BFD | 78 (9 nhánh F1.0–F1.8) |
| Số màn hình | 78 màn theo lá + 4 trang ngoài BFD |
| Popup, modal, tab có xử lý | 2 modal, 1 alert, 1 toast tĩnh, 3 nhóm tab chạy được |
| Số chức năng UI đã đối chiếu | 78 lá; mỗi lá được tách theo thao tác chính khi kiểm |
| Lá đầy đủ và phù hợp | 0 |
| Lá thiếu một phần | 16 |
| Lá sai nghiệp vụ | 10 |
| Lá chỉ có giao diện | 52 |
| Lỗi Critical | 2 (đã sửa: CN-01, CN-02) |
| Lỗi High | 13 (đã sửa cả 13) |
| Lỗi Medium | 44 (đã sửa 42, sửa một phần 2: CN-19, CN-47) |
| Lỗi Low | 87 (đã sửa 84, sửa một phần 1: CN-62; để lại 2: CN-51, UI-19) |
| **Tổng lỗi** | **146** |
| Mục chưa xác minh | 13 |

Số lỗi theo nhóm:

| Nhóm | Critical | High | Medium | Low | Tổng |
|---|---|---|---|---|---|
| Chức năng và nghiệp vụ (CN) | 2 | 13 | 33 | 19 | 67 |
| Dữ liệu và kịch bản (DL) | 0 | 0 | 6 | 21 | 27 |
| Giao diện và trải nghiệm (UI) | 0 | 0 | 3 | 19 | 22 |
| Văn bản (VB) | 0 | 0 | 2 | 28 | 30 |

Mức độ:

- **Critical**: chặn hoàn toàn một luồng nghiệp vụ chính, không có đường vòng.
- **High**: sai quy tắc nghiệp vụ hoặc phân quyền, đứt luồng giữa các màn, sai tiền, lộ dữ liệu cá nhân.
- **Medium**: thiếu thao tác BFD yêu cầu, sai trạng thái, lệch dữ liệu ảnh hưởng hiểu nghiệp vụ.
- **Low**: lệch nhỏ về hiển thị, văn bản hoặc dữ liệu minh họa.

### 2. Kết quả đối chiếu

Xem ma trận xuôi (A.4) và ma trận ngược (A.5). Tóm tắt:

- **Độ phủ:** 78/78 lá có màn; không có màn mồ côi.
- **Luồng bị đứt hoàn toàn:**
  - khách đặt trước đến;
  - xếp phòng VIP;
  - duyệt định mức;
  - duyệt kiểm kê;
  - thanh toán từ hóa đơn;
  - hoàn tiền;
  - duyệt lịch ca;
  - nhân viên xin đổi ca.
- **Gốc chung lớn nhất:** màn không hiển thị theo tài khoản; 76 màn tĩnh.

### 3. Lỗi chức năng và nghiệp vụ

| ID lỗi | Màn hình | Thành phần | Loại lỗi | Mô tả | Bằng chứng | Mức độ |
|---|---|---|---|---|---|---|
| CN-01 | F1.1.1 | Nút "Xếp khách, mở order" với bàn Đã đặt | Nghiệp vụ | Bàn "Đã đặt" không xếp được cho chính khách đã đặt. QT-BG-01 cho phép xếp "Đã đặt cho đúng khách đã đặt". Giao diện khóa nút và API giả lập trả 409 | `F1-1-1.jsx:199`, `api/mock/index.js:31`. Chạy: chọn B09 → "Bàn không ở trạng thái Trống…". **Đã sửa:** panel bàn Đã đặt hiện tên khách, số khách và ô "Đúng khách đã đặt bàn này đã đến"; API nhận `nhanDatTruoc` | Critical |
| CN-02 | F1.1.1 | Nút xếp ở khu Phòng VIP | Phân quyền | Phòng VIP bị khóa với mọi tài khoản, kể cả quản lý ca, là người duy nhất được xếp VIP (QT-BG-01). Hệ quả: không ai xếp được phòng VIP | `F1-1-1.jsx:43, 189, 199`. Chạy: tuan.dm → P02 → "Phòng VIP chỉ quản lý ca xếp.", `disabled=true`. **Đã sửa:** chỉ khóa khi tài khoản không phải quản lý ca | Critical |
| CN-03 | F1.1.1 | Xếp bàn | Phân quyền | Thu ngân thanh toán ca B (Lê Thị Hoa) vẫn xếp được bàn. QT-BG-01 quy định ca B tách thu ngân phụ trách bàn với thu ngân thanh toán | Chạy: máy thu ngân, người trực Lê Thị Hoa → B05 → "Đã xếp 4 khách vào B05" | High |
| CN-04 | Toàn hệ thống | `resolveAccount` | Phân quyền | Mở URL một màn mà tài khoản hiện tại không có quyền thì hệ thống lặng lẽ chuyển sang tài khoản của màn đó và lưu lại. Ai biết URL cũng thành chủ quán. `sq-token` không đổi theo, nên phiên không nhất quán | `shell/AppFrame.jsx:16, 37`. Chạy: quản lý ca mở `/man-hinh/F1-0-5` → `sq-role=chuquan`, `sq-token=mock-thungan` | High |
| CN-05 | F1.1.1 | Ghép bàn liền kề | Chức năng | Ô "Ghép bàn liền kề" là span tĩnh, không chọn được và không gửi yêu cầu ghép. BFD và QT-BG-01 có ghép bàn khi nhóm đông | `F1-1-1.jsx` (khối ghép bàn, `span.check` không có xử lý). Khi chạy, panel B05 chỉ hiện chữ "B06 (6 chỗ, đang phục vụ – không ghép được)", không có trường hợp ghép nào thao tác được | High |
| CN-06 | F1.2.4 | Tiêu đề trạm, chip trạm | Nghiệp vụ | Máy quầy bar hiện màn "BẾP NÓNG" với món ăn của bếp. Bấm chip "Bar" không chuyển. BFD F1.2.4 chia màn theo trạm | `F1-2-4.jsx:11`. Chạy: Ngô Thị Lan → F1.2.4 → "BẾP NÓNG" | High |
| CN-07 | F1.3.4 | Khu nút cuối phiếu | Phân quyền | Chủ quán mở màn chỉ thấy "Rút lại đề xuất / Gửi chủ quán duyệt", kèm chú thích "Nút Duyệt và Từ chối chỉ hiện với tài khoản chủ quán". Chủ quán không duyệt được định mức (lá: "bếp trưởng lập, chủ quán duyệt") | `F1-3-4.jsx:167, 171` | High |
| CN-08 | F1.4.10 | Duyệt dòng chênh lệch | Chức năng | Không tài khoản nào có nút duyệt chênh lệch kiểm kê. Chủ quán thấy "Chờ tôi duyệt 0" trong khi dòng tôm sú −0,6 kg đang chờ | `F1-4-10.jsx:30` | High |
| CN-09 | F1.5.1 | "Tách hóa đơn", "Thanh toán 1.018.000 đ", "Đề nghị giảm giá ngoài chương trình" | Điều hướng | Các nút là `<button>` không dẫn sang F1.5.2, F1.5.3, F1.5.4. Luồng thanh toán bị đứt ngay ở màn đầu | `F1-5-1.jsx:185, 197, 201` | High |
| CN-10 | F1.6.8 → F1.6.5 | "Xin đổi ca" | Nghiệp vụ, điều hướng | Nhân viên bấm "Xin đổi ca" thì sang màn duyệt phiếu của người khác (Long ↔ Trang), có nút Duyệt/Từ chối. Không có form để nhân viên lập phiếu (lá F1.6.5: "Nhân viên đề nghị, quản lý ca duyệt") | `F1-6-8.jsx:26` | High |
| CN-11 | F1.6.2 | Khu nút lịch ca | Phân quyền | Chủ quán chỉ thấy "Lưu nháp / Gửi chủ quán duyệt", không có Duyệt hay Công bố. Lá: "Quản lý ca lập, chủ quán duyệt và công bố" | `F1-6-2.jsx:188` | High |
| CN-12 | F1.8.4 | Banner tiền cọc | Nghiệp vụ (tiền) | Tiền cọc ghi cứng 400.000 đ, không đổi theo gói. Cọc phải bằng 50% phí gói: Cơ bản 150.000, Sinh nhật 400.000, Sự kiện 750.000 | `F1-8-4.jsx:146`. Chạy: chọn "Cơ bản" (gói được đánh dấu) → vẫn 400.000 đ | High |
| CN-13 | F1.8.4 | Họ tên, SĐT, "Đặt bàn của bạn" | Bảo mật dữ liệu | Khách chưa đăng nhập ("đặt bàn với tư cách khách") vẫn thấy họ tên, SĐT và các lượt đặt bàn của thành viên Nguyễn Quang Huy điền sẵn | Chạy: F1.8.4 khi chưa đăng nhập → "Nguyễn Quang Huy · 0912 345 678", 3 lượt đặt | High |
| CN-14 | F1.8.5 | "Món đã gọi", "Gọi thanh toán" | Chức năng | Hai mục là thẻ `<a>` không có `href` và không có xử lý. Khách không xem được món đã gọi và không gọi thanh toán được (YC-KQ-07) | `F1-8-5.jsx:223, 227` | High |
| CN-15 | ThucDon | "Đang ngồi tại quán? Gọi món tại bàn" | Nghiệp vụ, bảo mật | Link thẳng tới F1.8.5 của bàn B05. Bất kỳ ai cũng gọi món vào bàn B05 mà không quét QR (BFD: QR cố định từng bàn) | `pages/ThucDon.jsx:32` | High |
| CN-16 | F1.1.1 | Stepper số khách | Kiểm tra dữ liệu | Không giới hạn trên. Số khách vượt số chỗ vẫn xếp được, không cảnh báo (bàn 6 chỗ, 8 khách) | `F1-1-1.jsx` (stepper, hàm `xep`) | Medium |
| CN-17 | F1.1.1 | Cảnh báo đặt trước 60 phút | Nghiệp vụ | QT-BG-02 yêu cầu cảnh báo khi xếp khách vãng lai vào bàn có đặt trước trong 60 phút. Banner nói "sẽ bị cảnh báo" nhưng màn khóa hẳn B09; với bàn Trống không có cảnh báo nào | Chạy: banner B09 so với panel B09 | Medium |
| CN-18 | F1.2.2 | Nút "← Bàn" | Điều hướng | Nút không có xử lý, bấm không về F1.2.1 | `F1-2-2.jsx:17`. Chạy: bấm, URL không đổi | Medium |
| CN-19 | F1.2.2 | Thao tác theo dòng | Chức năng | Không dòng nào ở trạng thái Chờ làm/Đang làm/Đã xong. Vì vậy các nút "Hủy món", "Đề nghị hủy", "Đã phục vụ" mà BFD yêu cầu không được thể hiện, chỉ có chú thích | `F1-2-2.jsx` | Medium |
| CN-20 | F1.2.4 | Cột "Đang làm" | Nghiệp vụ | Phiếu xếp theo hạn ra món (S03 18:58, B01 19:00, P01 18:52), không theo giờ gọi như QT-BG-09 | Chạy: thứ tự cột Đang làm | Medium |
| CN-21 | F1.3.4 | Trạng thái so với nút | Trạng thái | Phiếu đang "Chờ duyệt" nhưng nút "Gửi chủ quán duyệt" vẫn bật | `F1-3-4.jsx:171` | Medium |
| CN-22 | F1.3.2 | Toggle "Ẩn khỏi Bán chạy (Chỉ chủ quán)" | Phân quyền | Quản lý ca thấy toggle và có thể bật như chủ quán, không bị khóa | `F1-3-2.jsx` | Medium |
| CN-23 | F1.4.3 | "Lập phiếu nhập từ đề nghị" | Phân quyền | Bếp trưởng, bếp và bar mở màn đề nghị vẫn thấy nút lập phiếu nhập, là việc của thủ kho | `F1-4-3.jsx` | Medium |
| CN-24 | F1.4.4 | Xác nhận nhận hàng | Chức năng | Lá ghi "bếp, bar xác nhận đã nhận hàng trong ngày", nhưng màn chỉ có giao diện lập phiếu của thủ kho, không có thao tác xác nhận | `F1-4-4.jsx` | Medium |
| CN-25 | F1.4.6 | "Xác nhận hủy", "Trả lại thủ kho sửa" | Phân quyền | Máy kho (người lập) thấy nút xác nhận của quản lý ca. Không tách quyền lập và xác nhận | `F1-4-6.jsx` | Medium |
| CN-26 | F1.4.7 | Trạng thái so với nút | Trạng thái | Tag "Chờ xác nhận" nhưng nút "Gửi quản lý ca xác nhận" vẫn hiện | `F1-4-7.jsx` | Medium |
| CN-27 | F1.5.5 | "Lập phiếu hoàn tiền" | Điều hướng | Nút không mở F1.5.6 từ hóa đơn gốc như BFD | `F1-5-5.jsx:138` | Medium |
| CN-28 | F1.5.6 | Duyệt, Từ chối | Phân quyền | Máy thu ngân (người lập) thấy nút duyệt của quản lý ca | `F1-5-6.jsx` | Medium |
| CN-29 | F1.5.9 | "Xác nhận nhận bàn giao" | Phân quyền | Máy thu ngân thấy nút xác nhận của quản lý ca | `F1-5-9.jsx` | Medium |
| CN-30 | F1.6.6, F1.0.1, F1.0.2 | Tài khoản máy chấm công | Thiếu chức năng | BFD §3 có "Máy chấm công", nhưng ROLES, form đăng nhập máy và danh sách máy ở F1.0.2 đều không có. Link "Mở máy chấm công tại quầy" mở F1.6.6 không qua đăng nhập máy | `data/bfd.js` (ROLES), `pages/KiemTraBfd.jsx` (ghi cứng) | Medium |
| CN-31 | F1.7.3 | Cột Cảnh báo | Nghiệp vụ | Đậu phộng 6 túi (< tối thiểu 12) và tôm sú 1,4 kg (< 2 kg) không được cảnh báo "Dưới tối thiểu", trong khi chip báo có 3 mục | `F1-7-3.jsx` | Medium |
| CN-32 | F1.7.5 | Toàn màn | Phân quyền | Máy kho thấy cả báo cáo; BFD chỉ cho thủ kho xem phần món bị chặn | `F1-7-5.jsx` | Medium |
| CN-33 | F1.7.6 | "Chốt và khóa" | Phân quyền | Chủ quán (lá: "chủ quán xem") vẫn thấy nút chốt | `F1-7-6.jsx:26` | Medium |
| CN-34 | F1.8.6 | "Khóa tài khoản" | Phân quyền | Quản lý ca (lá: "xem") vẫn thấy nút khóa tài khoản khách | `F1-8-6.jsx:62` | Medium |
| CN-35 | F1.8.4 | Chip khu vực | Trạng thái | Chọn "Bàn thường" nhưng chip khu vực vẫn bật "Phòng VIP" | `F1-8-4.jsx:105`. Chạy: `opt-card on` = Bàn thường, `chip on` = Phòng VIP | Medium |
| CN-36 | F1.8.4 | "Hủy yêu cầu" | Chức năng | Link `#`, không có bước nhập mã xác nhận gửi về SĐT như chính màn mô tả | `F1-8-4.jsx` | Medium |
| CN-37 | F1.8.2 | Tab "Hóa đơn" | Chức năng | Tab tĩnh, không xem được lịch sử hóa đơn (BFD F1.8.2) | `F1-8-2.jsx` | Medium |
| CN-38 | F1.8.2 | "Xóa tài khoản" | Chức năng | Chỉ hiện `window.alert` bảo "nhập mật khẩu để xác nhận", nhưng không có ô nhập | `F1-8-2.jsx:9` | Medium |
| CN-39 | F1.8.2 | "Đổi mật khẩu" | Chức năng | `href="#"`, không có màn hay form đổi mật khẩu cho khách | `F1-8-2.jsx` | Medium |
| CN-40 | F1.8.1 | "Tạo tài khoản" | Dữ liệu, luồng | Form đăng ký điền "Trần Minh Đức", bấm tạo thì vào tài khoản "Nguyễn Quang Huy" | `F1-8-1.jsx` | Medium |
| CN-41 | F1.1.5 | Danh sách phiếu | Thiếu chức năng | Màn chỉ có một phiếu. Không có danh sách phiếu đặt phòng, lập phiếu mới, hay xác nhận yêu cầu VIP gửi online (F1.1.2 và F1.8.4 chuyển sang đây) | `F1-1-5.jsx` | Medium |
| CN-42 | F1.0.1, AppFrame | Đổi người trực máy | Bảo mật | Đổi người trực không hỏi PIN như BFD F1.0.1 yêu cầu | `shell/AppFrame.jsx:67` (`setDuty`) | Medium |
| CN-43 | AppFrame | Tự khóa máy | Thiếu chức năng | Không có tự khóa sau 15 phút không thao tác | `shell/AppFrame.jsx` | Medium |
| CN-44 | F1.0.1 | Đổi mật khẩu | Chức năng | Gọi `doiMatKhau("", "")` bỏ qua giá trị nhập; không kiểm khớp hay độ dài ≥ 8; ô điền sẵn mật khẩu hiện tại "12345678" | `F1-0-1.jsx` | Medium |
| CN-45 | SiteFrame | Phiên khách | Phân quyền | Mở F1.8.2 hoặc F1.8.3 khi chưa đăng nhập thì tự đăng nhập thành viên mẫu, bỏ qua F1.8.1 | `shell/SiteFrame.jsx:36` | Medium |
| CN-46 | F1.0.5, F1.3.5 | Modal | Trạng thái | Modal mở sẵn khi vào màn. Đóng xong không mở lại được vì nút "Sửa"/"Tạm ngưng" không có xử lý và việc đóng làm thẳng trên DOM | `shell/behaviors.js:61`. Chạy ở cả hai màn | Medium |
| CN-47 | 76 màn | Ô nhập, nút | Chưa có xử lý | Ô nhập là `div.input`/`div.select`, nút không có `onClick`. Không thao tác được trên 76/78 màn | `frontend/README.md`; mọi `F1-*.jsx` trừ F1.0.1, F1.1.1 | Medium |
| CN-48 | TrangChu | Form "Đặt bàn nhanh" | Chức năng | `onSubmit` chỉ `preventDefault`, nút "Tiếp tục" không chuyển sang F1.8.4 | `pages/TrangChu.jsx` | Medium |
| CN-49 | F1.0.1 | Kiểm tra form | Kiểm tra dữ liệu | Để trống mà bấm đăng nhập thì báo "Sai tên đăng nhập hoặc mật khẩu", thay vì nhắc nhập | Chạy | Low |
| CN-50 | F1.0.1 | Thông báo lỗi | Trạng thái | Lỗi không xóa khi người dùng gõ lại | `F1-0-1.jsx` | Low |
| CN-51 | F1.0.1 | "Tài khoản dùng thử: bấm để vào ngay" | Bảo mật | Vào bất kỳ tài khoản nào không cần mật khẩu; không gọi API nên không cấp mã phiên mới (`go()` chỉ ghi `sq-role`). Chỉ chấp nhận được trong bản demo | `F1-0-1.jsx:30-34`. Chạy | Low |
| CN-52 | AppFrame | Thông báo "Đặt bàn online 28/11 phòng VIP chờ xác nhận" | Nghiệp vụ | Gửi tới máy thu ngân, trong khi máy thu ngân không mở được F1.1.5 (chỉ quản lý ca) | `data/bfd.js` (notes) | Low |
| CN-53 | F1.1.10 | Chip "Đang dùng" | Trạng thái | Chip đang bật nhưng bảng vẫn có dòng Ngừng dùng (Pháo giấy) | `F1-1-10.jsx` | Low |
| CN-54 | F1.3.5 | Chip "Tạm ngưng" | Trạng thái | Chip đang bật nhưng bảng có 2 dòng Đang bán | `F1-3-5.jsx` | Low |
| CN-55 | F1.2.1 | Bàn B02 | Nghiệp vụ | B02 đã "Chờ thanh toán", trong khi thông báo "khách bấm gọi thanh toán" vẫn chờ phục vụ bấm "Báo thu ngân" | `F1-2-1.jsx` | Low |
| CN-56 | F1.4.13 | "Lập phiếu hủy lô hết hạn" | Điều hướng | Không dẫn sang F1.4.7 | `F1-4-13.jsx` | Low |
| CN-57 | F1.5.1 | "F2 tìm bàn · F9 thanh toán" | Chức năng | Gợi ý phím tắt nhưng không có phím tắt nào được cài | `F1-5-1.jsx` | Low |
| CN-58 | F1.6.6 | "Màn này tự quay về sau 10 giây" | Chức năng | Chữ hứa hành vi không được cài | `F1-6-6.jsx` | Low |
| CN-59 | F1.2.4 | "Báo hết món: chạm một lần" | Chức năng | Dòng món không bấm được | `F1-2-4.jsx` | Low |
| CN-60 | F1.7.4 | "Bấm một khoản ở bảng trái" | Chức năng | Dòng không bấm được | `F1-7-4.jsx` | Low |
| CN-61 | F1.6.2 | "Bấm một ô để xếp ca" | Chức năng | Ô lịch không bấm được | `F1-6-2.jsx` | Low |
| CN-62 | F1.7.6 | Xuất báo cáo | Thiếu chức năng | Chỉ có "Xuất PDF"; BFD yêu cầu Excel hoặc PDF | `F1-7-6.jsx:22` | Low |
| CN-63 | F1.4.4 | "Lưu phiếu nhập" | Trạng thái | Nút vẫn bật khi form đang hiện lỗi | `F1-4-4.jsx` | Low |
| CN-64 | F1.1.2 | "Hủy đặt bàn" trên yêu cầu online chờ xác nhận | Nghiệp vụ | Trùng nghĩa với "Từ chối" cho yêu cầu chưa xác nhận | `F1-1-2.jsx` | Low |
| CN-65 | F1.5.2 | Dòng "Khăn lạnh · Đá viên 4 · 2" | Chức năng | Hai món gộp một dòng nên không tách riêng sang hóa đơn khác được | `F1-5-2.jsx` | Low |
| CN-66 | F1.2.2 | Dòng gộp "Khăn lạnh × 4 · Đá viên × 2", "Gà rang muối × 1 · Nem chua rán × 2" | Chức năng | Nhiều món một dòng nên mất thao tác theo từng dòng (mẫu 01 là các dòng riêng) | `F1-2-2.jsx` | Low |
| CN-67 | F1.1.3 | Gộp vào B08 | Kiểm tra dữ liệu | B08 4 chỗ có 2 khách, gộp thêm 3 thành 5 khách, không cảnh báo vượt chỗ | `F1-1-3.jsx` | Low |

### 3b. Lỗi dữ liệu và kịch bản

| ID lỗi | Màn hình | Thành phần | Loại lỗi | Mô tả | Bằng chứng | Mức độ |
|---|---|---|---|---|---|---|
| DL-01 | F1.1.1 (db) | Bàn B09 | Lệch kịch bản | db để B09 "Đã đặt". Theo `mau-01` và QT-BG-02, lúc 18:40 B09 là bàn Trống có khách đặt 19:15 (tình huống cảnh báo) | `api/mock/db.js`; `forms/mau-01` | Medium |
| DL-02 | F1.0.3, F1.1.1 | Số chỗ B03, B11, B16 | Lệch tổng quan | 2 chỗ, trong khi tổng quan ghi bàn tầng 1 có 4–6 chỗ | `api/mock/db.js`; `00-tong-quan` §2 | Medium |
| DL-03 | F1.1.1 | P04 | Lệch tổng quan | 16 chỗ, tổng quan ghi phòng VIP 10–12 chỗ | `api/mock/db.js` | Low |
| DL-04 | F1.1.1 | P02 | Lệch kịch bản | 10 chỗ, `mau-06` và F1.1.5 ghi 12 chỗ | `api/mock/db.js`; `F1-1-5.jsx` | Low |
| DL-05 | F1.0.4 | Ca bếp trưởng | Lệch tổng quan | "09:00–22:00", đúng là 14:00–23:30 (tổng quan §4, ROLES) | `F1-0-4.jsx:45` | Medium |
| DL-06 | F1.0.3 | Bàn liền kề | Lệch dữ liệu | B05 liền kề B04, B06 ở đây, nhưng db chỉ B06; B04 ghi liền kề B05, db không có | `F1-0-3.jsx`; `api/mock/db.js` | Low |
| DL-07 | F1.4.14 | KPI "Hủy cuối ngày cả tuần" | Sai số | Ghi 0,2 kg; bảng cùng màn có 0,3 kg (10/11) + 0,2 kg (12/11) = 0,5 kg | `F1-4-14.jsx:39, 81, 97` | Medium |
| DL-08 | F1.1.8 | Cổng bóng | Lệch kịch bản | Ghi xong 18:04 (3/5 hạng mục); `mau-06` và F1.1.7 ghi 18:10 | `F1-1-8.jsx`; `F1-1-7.jsx` | Low |
| DL-09 | F1.7.4 | Bảng hủy món | Lệch kịch bản | "19:42 B05 Ngô chiên bơ" (đúng: đề nghị 20:20, duyệt 20:22); "19:58 S03 Gà rang muối" (F1.2.3: 20:17); "20:20 B09 Nem chua rán" (F1.2.3: B10, 20:12) | `F1-7-4.jsx:119`; `F1-2-3.jsx`; `mau-01` | Medium |
| DL-10 | F1.2.1 | Badge chuông | Sai số | Badge ghi 4, danh sách có 5 thông báo | `F1-2-1.jsx` (meta.bell) | Low |
| DL-11 | F1.1.2 | "Theo giờ hẹn" | Sắp xếp | Thứ tự 20:00, 19:15, 19:30, 20:30, 18:00, 17:30, không theo giờ | `F1-1-2.jsx` | Low |
| DL-12 | F1.1.2 | Chị Thảo "S04 + S05 (ghép)" | Lệch dữ liệu | S04 không liền kề S05 (db chỉ có S02↔S03); S04 đang phục vụ 8 khách | `F1-1-2.jsx`; `api/mock/db.js` | Low |
| DL-13 | F1.1.2 | Danh sách chờ | Lệch nghiệp vụ | Nhóm chị Vy 5 khách tầng 1 phải chờ trong khi B05, B14 (6 chỗ) đang Trống | `F1-1-2.jsx`; F1.1.1 | Low |
| DL-14 | F1.1.2 | Anh Tú B06 | Lệch dữ liệu | Đặt 4 khách lúc 18:00; db ghi B06 vào 18:20 với 5 khách | `F1-1-2.jsx`; `api/mock/db.js` | Low |
| DL-15 | F1.5.8 | Số phiếu "HC-CK-20261113-01" | Quy ước mã | Tiền tố "HC-" trùng với phiếu hủy hàng tươi "HC-20261114-01" | `F1-5-8.jsx`; `F1-4-8.jsx` | Low |
| DL-16 | F1.8.2, F1.5.5 | HD-20261114-0012 | Mâu thuẫn | Cùng số hóa đơn: F1.8.2 ghi "Sân · 642.000 đ", F1.5.5 ghi "S07 · 14:20 · ca A · 486.000 đ" | `F1-8-2.jsx`; `F1-5-5.jsx` | Medium |
| DL-17 | F1.8.9 | "Danh sách khách nhận · 37 khách" | Sai số | Có 1 khách bị bỏ khỏi đợt, số thực nhận là 36 | `F1-8-9.jsx:74` | Low |
| DL-18 | F1.3.1 | Tổng món | Mâu thuẫn nội bộ | Cột "Số món đang bán" cộng ra 58, trong khi F1.3.2 và F1.3.5 nói 55 món đang kinh doanh (3 ngừng) | `F1-3-1.jsx` | Low |
| DL-19 | F1.3.1, TrangChu | Số món | Lệch tổng quan | 58 món (TrangChu "58 món trên thực đơn"), tổng quan ghi khoảng 80 món ăn và 30 đồ uống | `pages/TrangChu.jsx:107`; `00-tong-quan` | Low |
| DL-20 | F1.1.6 | Tiệc P03 | Lệch dữ liệu | 14/11 19:30; db và thông báo quản lý ca ghi P03 hẹn 19:00 | `F1-1-6.jsx` | Low |
| DL-21 | F1.2.1 | B14 | Mâu thuẫn kịch bản | B14 xếp khách vãng lai 19:04, trong khi F1.1.2 đề xuất giữ B14 cho chị Linh 20:00 | `F1-2-1.jsx`; `F1-1-2.jsx` | Low |
| DL-22 | F1.4.1, F1.4.11, F1.4.9, F1.1.9 | Bóng bay | Danh mục không thống nhất | F1.4.1: một mã "Bóng bay", tối thiểu 100. F1.4.11: "Bóng bay xanh dương", tối thiểu 50. F1.4.9: tách xanh dương/trắng. F1.1.9: "theo màu chủ đạo" | Các file tương ứng | Low |
| DL-23 | AppFrame (thông báo quản lý ca) | "Hủy món Ngô chiên bơ B05 chờ duyệt" | Trạng thái thông báo | Vẫn hiện ở mọi màn có giờ ≥ 20:31, dù đã duyệt lúc 20:22 | `data/bfd.js` (notes) | Low |
| DL-24 | ThucDon | Rau muống xào tỏi, Lẩu riêu cua | Lệch trạng thái | Không ghi tạm ngưng, trong khi F1.3.5 tạm ngưng 3 món; riêng mực có ghi "Hết món" | `pages/ThucDon.jsx`; `F1-3-5.jsx` | Low |
| DL-25 | F1.1.5 | SĐT khách "Anh Huy 09xx xxx 512" | Lệch dữ liệu | Thành viên Nguyễn Quang Huy có SĐT 0912 345 678 (F1.8.x) | `F1-1-5.jsx` | Low |
| DL-26 | ThucDon | "Phòng VIP phụ thu 10% tiền món" | Lệch quy tắc | F1.5.11 và QT-HD-03 tính 10% trên tổng sau giảm | `pages/ThucDon.jsx`; `F1-5-11.jsx` | Low |
| DL-27 | F1.5.2 → F1.5.3 | Kịch bản tách B05 | Mâu thuẫn kịch bản | F1.5.2 minh họa tách B05, nhưng F1.5.3 thanh toán nguyên 1.018.000 đ | `F1-5-2.jsx`; `F1-5-3.jsx` | Low |

### 4. Lỗi giao diện và trải nghiệm (theo nhóm)

**Nhóm trạng thái và truy cập bàn phím**

| ID lỗi | Màn hình | Thành phần | Loại lỗi | Mô tả | Bằng chứng | Mức độ |
|---|---|---|---|---|---|---|
| UI-01 | F1.1.5, F1.1.8 | Nút `is-disabled` | Trạng thái | Nút chỉ có class `is-disabled`, không có thuộc tính `disabled`, nên vẫn focus và bấm được | `F1-1-5.jsx` ("Xác nhận Không đến"), `F1-1-8.jsx` ("Báo quản lý ca kiểm tra") | Medium |
| UI-02 | Toàn hệ thống | Segment, chip, stepper | Truy cập | Dùng `span onClick` thay cho `button`, nên không dùng được bằng bàn phím và trình đọc màn hình. Ví dụ: tab F1.0.1, chip khu và stepper F1.1.1 | `F1-0-1.jsx`, `F1-1-1.jsx` | Medium |
| UI-18 | F1.0.1, F1.8.1 | "Ghi nhớ đăng nhập", "Giữ đăng nhập trên máy này" | Trạng thái | Checkbox là span tĩnh, không bật tắt được | `F1-0-1.jsx:105, 140`; `F1-8-1.jsx:134` | Low |
| UI-09 | F1.1.5 | Ô "Màu chủ đạo" | Hiển thị | `div.input` vẽ giả con trỏ đang nhập, dễ hiểu nhầm là đang có ô được focus | `F1-1-5.jsx` | Low |
| UI-22 | F1.0.1 | Ô mật khẩu khi đổi tab | Lỗi console | Chuyển từ "Tài khoản cá nhân" sang "Máy của quán" sinh cảnh báo React "changing a controlled input to be uncontrolled". Ô mật khẩu cá nhân (`value={p}`) và ô mật khẩu máy (`defaultValue`) nằm cùng vị trí trong cây và không có `key`, nên React dùng lại một phần tử | `F1-0-1.jsx:101, 127`. Chạy: tải F1.0.1 → bấm "Máy của quán" → console có lỗi | Low |
| UI-16 | F1.0.2 | Tab | Trạng thái mặc định | Mở màn thì tab "Máy của quán" được chọn, dù tab đầu là "Tài khoản cá nhân" | `F1-0-2.jsx` | Low |

**Nhóm responsive**

| ID lỗi | Màn hình | Thành phần | Loại lỗi | Mô tả | Bằng chứng | Mức độ |
|---|---|---|---|---|---|---|
| UI-03 | F1.8.1 | `.join-art`, `.panel` | Tràn ngang | Ở 375 px, trang rộng 385 px. Đây là màn của khách trên điện thoại | Chạy: giả lập 375 px, `scrollWidth=385` | Medium |
| UI-04 | F1.2.1 | `.row`, nút lớn | Tràn ngang | Ở 375 px, trang rộng 513 px. Thiết bị mục tiêu là máy tính bảng (768 px đạt). Chỉ ảnh hưởng nếu phục vụ dùng điện thoại | Chạy: quét iframe 375 px | Low |
| UI-05 | F1.2.2 | Nút tài khoản trên thanh đầu, hàng chip nhóm món | Tràn ngang | Ở 375 px, trang rộng 382 px | Chạy: quét iframe 375 px | Low |
| UI-06 | F1.6.8 | KPI "Ca tiếp theo" | Tràn chữ | "16:00 hôm nay" tràn ra ngoài thẻ màu xanh ở 375 px | Chạy: ảnh chụp giả lập điện thoại | Low |
| UI-07 | F1.6.8 | Chọn tuần "‹ Tuần này / Tuần sau ›" | Bố cục | Xuống dòng lệch ở 375 px | Chạy: ảnh chụp | Low |

**Nhóm hiển thị và nhất quán**

| ID lỗi | Màn hình | Thành phần | Loại lỗi | Mô tả | Bằng chứng | Mức độ |
|---|---|---|---|---|---|---|
| UI-08 | Thanh đầu (AppFrame) | Avatar chữ tắt | Nhất quán | Trần Văn Nam hiện "VN" trên thanh đầu nhưng "TN" trong thẻ hồ sơ cùng màn. Chữ tắt lấy hai từ cuối | Chạy: F1.6.8 | Low |
| UI-10 | F1.7.1 | Biểu đồ khung giờ | Đọc số liệu | Không có trục giá trị hay nhãn số | `F1-7-1.jsx` | Low |
| UI-11 | F1.3.2 | Lỗi form | Phản hồi | Lỗi chỉ hiện chữ nhỏ, không đánh dấu ô bị lỗi | `F1-3-2.jsx` | Low |
| UI-12 | F1.1.4 | Dòng "Khăn lạnh" | Trạng thái chọn | Có số lượng chuyển = 2 nhưng không được tô như hai dòng đã chọn khác | `F1-1-4.jsx` | Low |
| UI-13 | F1.1.3 | Thẻ P02 | Nhất quán | Ghi "Phòng VIP" ở vị trí các thẻ khác ghi số chỗ | `F1-1-3.jsx` | Low |
| UI-14 | F1.8.5 | Danh sách "Bán chạy" | Nhóm thông tin | Đồ uống đánh hạng lại từ 1 ngay sau món ăn, không có tiêu đề nhóm | `F1-8-5.jsx` | Low |
| UI-15 | F1.1.1 | Tag "Ghép được với B06" trên B05 | Trạng thái | Vẫn hiện khi B06 đang phục vụ (không ghép được) | Chạy: sơ đồ tầng 1 | Low |
| UI-17 | F1.1.2 | Tag trạng thái | Nhất quán | Class lẫn kiểu (`s-neutral red-t`) | `F1-1-2.jsx` | Low |
| UI-19 | F1.8.4, TrangChu, ThucDon | Ảnh | Phụ thuộc ngoài | Ảnh tải từ `images.unsplash.com`; mất mạng ngoài hay link hỏng thì mất ảnh | `pages/ThucDon.jsx:63…`; `pages/TrangChu.jsx:75…` | Low |
| UI-20 | F1.1.1 | Banner "Phòng VIP chỉ quản lý ca xếp…" và nút "Chuyển yêu cầu VIP" | Ngữ cảnh | Vẫn hiện với chính quản lý ca, là người nhận yêu cầu | Chạy: tuan.dm → F1.1.1 | Low |
| UI-21 | F1.2.4 | Giờ "19:05" ở đầu màn bếp | Lặp thông tin | Lặp với giờ trên thanh đầu | `F1-2-4.jsx` | Low |

### 5. Lỗi văn bản

| ID | Màn hình | Nội dung hiện tại | Vấn đề | Nội dung đề xuất | Mức độ |
|---|---|---|---|---|---|
| VB-01 | F1.4.11 | "Số liệu bia lúc 18:44 khớp mẫu 01: 240 tồn đầu + 120 nhập − 26…" | Ghi chú đối chiếu tài liệu lộ ra giao diện người dùng | "Bia Hà Nội lúc 18:44: 240 tồn đầu + 120 nhập − 26 đã trừ theo hóa đơn = 334; các bàn đang giữ 66." | Medium |
| VB-02 | F1.5.3 | Toast "Sau khi bấm: "Đã thanh toán B05 · 1.018.000 đ" · In lại" | Lời chú thích mockup lộ ra | Toast: "Đã thanh toán B05 · 1.018.000 đ" kèm nút "In lại" | Medium |
| VB-03 | F1.0.5, F1.5.3 | "Ngân hàng giả lập" | Từ kỹ thuật lộ ra | Tên ngân hàng nhận tiền cụ thể của quán, hoặc "Ngân hàng nhận tiền" | Low |
| VB-04 | F1.4.4, F1.5.11, F1.6.1 | Placeholder "dd/MM/yyyy" | Định dạng của lập trình viên | "dd/mm/yyyy" hoặc "ngày/tháng/năm" | Low |
| VB-05 | F1.2.1, F1.2.2, F1.1.8, F1.4.10, F1.5.9, khung | "T7 14/11/2026", "CN 15/11/2026", "Thứ Bảy 14/11/2026", "15/11/2026 (ngày KD 14/11)", "(ngày kinh doanh 14/11)" | Năm cách ghi ngày cho cùng loại thông tin | Thống nhất "Thứ Bảy 14/11/2026"; ngày kinh doanh ghi "Ngày kinh doanh 14/11/2026" | Low |
| VB-06 | F1.8.x, menu, BFD | "Sông Quê Club" / "Khách hàng thành viên" / "Khách hàng thân thiết" | Ba tên cho cùng một chương trình | Chọn một tên, ví dụ "Sông Quê Club" cho khách và "Khách hàng thân thiết" cho nhân viên, rồi ghi rõ quy ước | Low |
| VB-07 | F1.0.3, F1.1.1, F1.8.4, TrangChu | "Sân" / "Sân vườn" / "Sân trước"; "Tầng 2 phòng riêng" / "Phòng VIP" | Tên khu không thống nhất | "Sân" và "Phòng VIP" như sơ đồ bàn F1.1.1 | Low |
| VB-08 | F1.8.2, F1.8.4, F1.1.x | "phí trang trí" / "phí decor" | Hai tên một khoản phí | Thống nhất "phí trang trí" (web khách) hoặc "phí decor" ở mọi nơi | Low |
| VB-09 | F1.8.5 so với F1.2.2, F1.3.1 | "Bia và đồ uống" / "Bia & đồ uống" | Tên nhóm món khác nhau | "Bia và đồ uống" | Low |
| VB-10 | F1.2.4, F1.3.2 | "Bếp nóng" / "bếp" / "bếp nướng"; trường "Trạm chế biến: Bếp" | Tên trạm không thống nhất | Danh sách trạm cố định: "Bếp nóng", "Bếp nướng", "Bar" | Low |
| VB-11 | F1.1.1, F1.1.2, F1.1.7 | Tiêu đề "Sơ đồ bàn", "Đặt bàn và danh sách chờ", "Lịch decor" | Khác tên lá BFD | "Sơ đồ bàn và xếp bàn", "Phiếu đặt bàn và danh sách chờ", "Lịch decor và giao việc decor" | Low |
| VB-12 | Menu (GROUPS) | "Thu ngân", "Nhân sự và ca làm", "Khách hàng thành viên", "Bàn và đặt phòng" | Tên nhóm menu khác tên nhánh BFD | "Hóa đơn và thanh toán", "Nhân viên và ca làm", "Khách hàng thân thiết", "Bàn, đặt bàn và decor" | Low |
| VB-13 | F1.8.5, ThucDon so với F1.2.2 | "/ đĩa" so với "/ Đĩa"; "Hết món" so với "Hết" | Viết hoa đơn vị và nhãn hết hàng không thống nhất | "/ đĩa"; "Hết món" | Low |
| VB-14 | ThucDon | "Lẩu riêu cua bắp bò" | Khác tên món ở F1.3.5 ("Lẩu riêu cua") | Dùng đúng tên trong danh mục món | Low |
| VB-15 | ThucDon | Tiêu đề nhóm "Nướng than hoa" | Khác tên tab "Nướng" | "Nướng" | Low |
| VB-16 | TrangChu, F1.8.4 | "10–20 khách mỗi phòng", "10–20 khách, nhận trang trí tiệc" | Sai so với tổng quan (10–12 chỗ) | "10–12 khách" | Low |
| VB-17 | F1.2.4, F1.2.5 | "Trễ 0:30", "Còn 2 phút", "−1 phút" | Ba cách ghi thời lượng trễ | "Trễ 30 giây" / "Trễ 1 phút"; "Còn 2 phút" | Low |
| VB-18 | F1.2.1 | "1g11" | Khác cách ghi "24 phút" ở cùng màn | "1 giờ 11 phút" | Low |
| VB-19 | F1.0.4 | "Thứ Hai – thứ Năm"; cột "Ngày thường" | Viết hoa thứ lệch; hai tên cho một nhóm ngày | "Thứ Hai – Thứ Năm" và dùng cùng tên ở cột bảng | Low |
| VB-20 | F1.4.14 | "Thứ Sáu, thứ Bảy, Chủ nhật"; bảng "CN 08/11", "T2 09/11" | Viết hoa thứ lệch; KPI và bảng ghi khác nhau | "Thứ Sáu, Thứ Bảy, Chủ nhật"; bảng dùng cùng kiểu | Low |
| VB-21 | F1.3.3, F1.4.3, F1.4.7, F1.6.4 | "Người lập: Chủ quán", "Người đề nghị: Bếp trưởng", "Người xác nhận: Quản lý ca A khi vào ca", dòng "Bếp trưởng" không ghi tên | Ghi vai trò thay vì tên người như các phiếu khác | "Người lập: Phạm Quốc Hưng", "Người đề nghị: Hoàng Văn Bình"… | Low |
| VB-22 | F1.1.2 | "Khách gửi từ app" | Mâu thuẫn với nguồn "Đặt online trên web" (F1.8.4 là web) | "Khách gửi từ web" | Low |
| VB-23 | F1.2.2 | "Ghi chú: thêm ghi chú" | Chữ gợi ý hiển thị như nội dung | Ô trống với placeholder "Thêm ghi chú" | Low |
| VB-24 | F1.8.9 | "0903 ••• 112" | Khác cách che SĐT "09xx xxx 406" ở các màn khác | Thống nhất một kiểu che | Low |
| VB-25 | F1.6.4 | "Duyệt hủy hàng tươi" | BFD dùng "xác nhận" (F1.4.8) | "Xác nhận hủy hàng tươi" | Low |
| VB-26 | F1.7.6 | Danh sách "Khi bấm chốt" | Dấu chấm cuối dòng chỗ có chỗ không | Thống nhất dấu câu cuối mục | Low |
| VB-27 | F1.3.1 | Loại "Phụ phí bàn" (khăn lạnh, đá viên) | Dễ nhầm với "Phụ thu" ở F1.5.11 | "Món phục vụ kèm" hoặc "Đồ dùng tại bàn" | Low |
| VB-28 | F1.1.7 so với F1.1.8 | "Bộ chữ HAPPY…" / "Bộ chữ dán HAPPY…" | Tên một hạng mục khác nhau | Dùng một tên theo danh mục vật tư | Low |
| VB-29 | TrangChu | "Gà rang muối" "/ nửa con" | Khác tên và đơn vị ở F1.3.2 ("Gà rang muối (nửa con)", "/ Đĩa") và ThucDon | "Gà rang muối (nửa con)" "/ đĩa" | Low |
| VB-30 | ThucDon so với TrangChu | "Bia hơi" / "Bia hơi tươi" | Một món hai tên | Dùng một tên theo danh mục món | Low |

### 6. Vấn đề chưa xác minh

| ID | Nội dung | Lý do chưa kết luận | Cách xác minh |
|---|---|---|---|
| CXM-01 | Chi tiết hình ảnh so với thiết kế | Không có ảnh tham chiếu | Cung cấp ảnh thiết kế |
| CXM-02 | F1.1.1: bấm "Xếp" hai lần nhanh thì lần 2 trả 409, đè thông báo thành công | Mã không có cờ "đang xử lý", nhưng khi chạy nút khóa ngay sau thành công | Giả lập độ trễ API rồi bấm liên tiếp |
| CXM-03 | F1.1.7: vạch "18:22 bây giờ" nằm ở mép trên làn 18:30; khối P03 (`top:-50px`) đè hàng 17:00 | Chỉ thấy qua mã, chưa chụp màn | Chụp F1.1.7 ở 1280 px |
| CXM-04 | F1.5.5: KM 5% × 670.000 = 33.500 nhưng hiện −34.000 | Tài liệu chưa có quy tắc làm tròn giảm giá | Hỏi nhóm hoặc bổ sung quy tắc làm tròn |
| CXM-05 | F1.2.2: dòng QR "Coca × 2" và "Lạc rang tỏi" không có trong `mau-01`/`mau-03` | Có thể là dòng QR minh họa chờ xác nhận, sẽ bị từ chối | Hỏi người viết kịch bản |
| CXM-06 | F1.4.6: tồn lô BHN-260926 = 52 ngày 16/11 chưa trừ điều chỉnh −2 và lượng bán 15/11; Coca giữ 46 lon lúc 11:05 thứ Hai | Cần dựng lại sổ kho nhiều ngày | Lập bảng tồn theo ngày |
| CXM-07 | F1.0.2: chỉ 3 loại tài khoản (Nhân viên, Quản lý ca, Chủ quán), Hoàng Văn Bình gắn "Nhân viên"; BFD §3 và ROLES có "Bếp trưởng" | Chính BFD mâu thuẫn (F1.0.2 ghi 3 loại) | Nhóm quyết định rồi sửa BFD, không thuộc phạm vi kiểm tra |
| CXM-08 | `mau-05` §5 ghi lý do giảm giá "khách quen" | Mâu thuẫn với quyết định thiết kế (QT-KQ, QT-HD-02). Lỗi ở tài liệu, không phải giao diện | Nhóm sửa biểu mẫu |
| CXM-09 | F1.5.4: chủ quán thấy "Chờ tôi duyệt 1" cho đề nghị giảm 1.400.000 đ | Cần biết tỉ lệ giảm so với hóa đơn để xác định ngưỡng 20% | Đối chiếu tổng hóa đơn của đề nghị |
| CXM-10 | Tương phản màu, nhất là chủ đề tối của màn bếp | Chưa đo | Đo bằng công cụ WCAG |
| CXM-11 | F1.8.10: doanh thu thành viên 142,6 tr = 31% doanh thu kỳ, suy ra khoảng 33 tr/ngày, thấp hơn mức 45–60 tr/ngày ở tổng quan | Chưa rõ kỳ báo cáo có trùng 14 ngày không | Xác định kỳ báo cáo |
| CXM-12 | F1.6.7: "Tất cả ca B 21" người | Có vẻ nhiều so với định biên ca B | Đối chiếu F1.0.4 và `mau-04` |
| CXM-13 | F1.1.1: nút "Xếp khách, mở order" có cần chuyển sang F1.2.2 không | BFD không nói rõ ai mở order sau khi xếp | Hỏi nhóm |

### 7. Kết luận và thứ tự ưu tiên

Giao diện **chưa hoàn thiện**. Bản hiện tại phủ đủ 78/78 lá về mặt màn hình, nhưng:

- không lá nào đạt mức "Đầy đủ và phù hợp";
- 26 lá thiếu hoặc sai nghiệp vụ;
- 52 lá chỉ có giao diện tĩnh.

Ngoài ra còn 13 mục chưa xác minh và 2 hạng mục chưa kiểm được (ảnh thiết kế, tương phản).

Thứ tự sửa đề xuất:

1. **Critical (CN-01, CN-02): đã sửa ngày 12/12/2026.** Sửa điều kiện khóa nút xếp ở F1.1.1 và kiểm tra 409 trong API giả lập:
   - cho xếp bàn "Đã đặt" khi gắn đúng phiếu đặt;
   - cho quản lý ca xếp phòng VIP.
2. **Phân quyền gốc (CN-04, CN-03, CN-45, CN-51).** CN-03, CN-04 đã sửa ngày 12/12/2026; còn CN-45, CN-51. Không đổi tài khoản qua URL mà hiện "không có quyền". Kiểm vai "phụ trách bàn" ở F1.1.1.
3. **Hiển thị theo tài khoản cho màn lập/duyệt** (CN-07, 08, 10, 11, 22, 23, 25, 28, 29, 32, 33, 34). Dùng cách của F1.3.2 làm mẫu. Ưu tiên ba màn đang chặn luồng: F1.3.4, F1.4.10, F1.6.2.
4. **Nối các luồng bị đứt** (CN-09, CN-10, CN-18, CN-27, CN-56): F1.5.1 → F1.5.2/3/4, F1.5.5 → F1.5.6, F1.6.8 → form đổi ca, F1.2.2 → F1.2.1.
5. **Web khách** (CN-12, CN-13, CN-14, CN-15, CN-35, CN-40, UI-03): tiền cọc theo gói; không điền sẵn dữ liệu thành viên cho khách; gọi thanh toán; bỏ link B05 cố định.
6. **Màn bếp** (CN-06, CN-20): tách trạm bar và sắp theo giờ gọi.
7. **Dữ liệu Medium** (DL-01, 02, 05, 07, 09, 16). Sau đó đến các mục Low về dữ liệu.
8. **Văn bản**: bỏ ghi chú nội bộ trước (VB-01, VB-02, VB-03), rồi thống nhất thuật ngữ và định dạng (VB-05 đến VB-12).
9. **Hệ thống** (CN-46, CN-47, UI-01, UI-02): chuyển modal sang state React; nút disabled thật; dùng `button` cho chip, segment, stepper.

### 8. Truy vết

Đường dẫn tính từ `frontend/src/`. Các lỗi không có trong bảng dưới đã ghi file hoặc dòng ở cột "Bằng chứng" của mục 3–5.

Tài khoản và mật khẩu dùng để chạy lấy từ dữ liệu mẫu của dự án:

- tài khoản: `data/bfd.js`, ROLES;
- mật khẩu: API giả lập nhận mọi mật khẩu khác rỗng (`api/mock/index.js:15`).

| ID | File:dòng | Thao tác tái hiện |
|---|---|---|
| CN-01 | `screens/F1-1-1.jsx:199`; `api/mock/index.js:31` | Mở máy thu ngân → F1.1.1 → Tầng 1 → bấm B09 → nút "Xếp khách, mở order" bị khóa, báo "Bàn không ở trạng thái Trống…" |
| CN-02 | `screens/F1-1-1.jsx:43, 189, 199` | Đăng nhập tuan.dm (Quản lý ca) → F1.1.1 → Phòng VIP → P02 → nút khóa, banner "Phòng VIP chỉ quản lý ca xếp." |
| CN-03 | `screens/F1-1-1.jsx` (không kiểm vai) | F1.0.1 → Máy của quán → người trực "Lê Thị Hoa · Thu ngân thanh toán" → Mở máy → B05 → Xếp → "Đã xếp 4 khách vào B05" |
| CN-04 | `shell/AppFrame.jsx:16, 37` | Đăng nhập Quản lý ca → gõ URL `/man-hinh/F1-0-5` → avatar "QH"; `localStorage.sq-role = "chuquan"` |
| CN-05 | `screens/F1-1-1.jsx` (khối "Ghép bàn liền kề") | Đọc mã: ô ghép là `span.check`, không có `onClick`, hàm `xep` không gửi bàn ghép |
| CN-06 | `screens/F1-2-4.jsx:11` | F1.0.1 → Máy của quán → thẻ "Máy quầy bar" → tiêu đề "BẾP NÓNG"; bấm "Bar" không đổi |
| CN-07 | `screens/F1-3-4.jsx:167, 171` | Đăng nhập hung.pq → F1.3.4 → chỉ có "Gửi chủ quán duyệt" |
| CN-08 | `screens/F1-4-10.jsx:30` | Đăng nhập hung.pq → F1.4.10 → "Chờ tôi duyệt 0", không có nút duyệt |
| CN-09 | `screens/F1-5-1.jsx:185, 197, 201` | F1.5.1 → bấm "Thanh toán 1.018.000 đ" → không chuyển màn |
| CN-10 | `screens/F1-6-8.jsx:26` | Đăng nhập nam.tv → F1.6.8 → "Xin đổi ca" → F1.6.5 phiếu Long ↔ Trang có nút Duyệt |
| CN-11 | `screens/F1-6-2.jsx:188` | Đăng nhập hung.pq → F1.6.2 → chỉ có "Lưu nháp / Gửi chủ quán duyệt" |
| CN-12 | `screens/F1-8-4.jsx:146` | F1.8.4 → Phòng VIP → chọn "Cơ bản 300.000 đ" → banner vẫn "Đặt cọc 400.000 đ" |
| CN-13 | `screens/F1-8-4.jsx` | Mở F1.8.4 khi chưa đăng nhập → ô họ tên/SĐT điền sẵn Nguyễn Quang Huy, danh sách đặt bàn của người này |
| CN-14 | `screens/F1-8-5.jsx:223, 227` | F1.8.5 → bấm "Gọi thanh toán" → không có gì xảy ra |
| CN-15 | `pages/ThucDon.jsx:32` | `/thuc-don` → "Gọi món tại bàn" → vào F1.8.5 bàn B05 |
| CN-18 | `screens/F1-2-2.jsx:17` | F1.2.2 → "← Bàn" → URL không đổi |
| CN-35 | `screens/F1-8-4.jsx:105` | F1.8.4 → chọn "Bàn thường" → chip khu vực vẫn bật "Phòng VIP" |
| CN-46 | `shell/behaviors.js:61` | F1.0.5 → "Đóng" → "Sửa" → modal không mở lại (tương tự F1.3.5 "Giữ bán" → "Tạm ngưng") |
| DL-05 | `screens/F1-0-4.jsx:45` | F1.0.4 → dòng "Ca bếp trưởng 09:00–22:00" |
| DL-07 | `screens/F1-4-14.jsx:39, 81, 97` | F1.4.14 → KPI 0,2 kg so với cột "Hủy cuối ngày" 0,3 + 0,2 |
| DL-09 | `screens/F1-7-4.jsx:119` | F1.7.4 → dòng "19:42 B05 Ngô chiên bơ" so với F1.2.3 |
| DL-17 | `screens/F1-8-9.jsx:74` | F1.8.9 → tiêu đề "37 khách" so với danh sách có 1 dòng bị bỏ |
| UI-03 | `screens/F1-8-1.jsx` (`.join-art`, `.panel`) | Giả lập 375 px → F1.8.1 → `document.documentElement.scrollWidth = 385` |
| VB-01 | `screens/F1-4-11.jsx:148` | F1.4.11 → banner cuối trang |
| VB-02 | `screens/F1-5-3.jsx:162` | F1.5.3 → toast cuối trang |
| VB-03 | `screens/F1-0-5.jsx:62, 133`; `screens/F1-5-3.jsx:102` | F1.0.5 dòng Chuyển khoản; F1.5.3 khối chuyển khoản |
| VB-04 | `screens/F1-4-4.jsx:101`; `screens/F1-5-11.jsx:97`; `screens/F1-6-1.jsx:116` | Ô ngày ở ba màn |
| VB-16 | `pages/TrangChu.jsx:301`; `screens/F1-8-4.jsx:69` | Trang chủ, khối Phòng riêng; F1.8.4, thẻ Phòng VIP |
