# Báo cáo kiểm thử E2E

**Kết luận: mọi lỗi tìm thấy (E-01 đến E-16, L-01, L-05, L-16) đã sửa.** Hồi quy cả bộ không thấy lỗi mới của ứng dụng. Các luồng chính chạy trọn vẹn trên giao diện: xếp bàn, gọi món, bếp làm, thanh toán, chốt ca, đặt phòng VIP, nhập kho, tích điểm. Số liệu ngày 14/11/2026 khớp biểu mẫu khảo sát (48.650.000 đồng, 186 chai bia Hà Nội, tồn 172).

### Sửa E-04 đến E-16 và hồi quy cả bộ, ngày 23/12/2026

| Mức | Số ca | Đạt | Fail |
|---|---|---|---|
| P0 | 274 | 274 | 0 |
| P1 | 225 | 225 | 0 |
| P2 | 111 | 110 | 1 |
| P3 | 68 | 68 | 0 |
| **Tổng** | **678** | **677** | **1** |

- **Ca fail là lỗi của ca thử, không phải của ứng dụng:** `test_dinh_muc_moi_hieu_luc_tu_ngay_kinh_doanh_sau` tìm dòng chữ chỉ còn trên màn tới lúc danh sách tải lại. Đã đổi sang kiểm dòng "Bản 2, từ 15/11 06:00" trong lịch sử bản đã duyệt. Chạy lặp 20 lần đều đạt, cả file 17 ca đạt. Sau lần sửa ca thử này không chạy lại cả bộ, mã ứng dụng không đổi.
- **Bộ test API:** 2.514 ca đều đạt.
- **Thêm 6 ca E2E:** ghi nhớ đăng nhập (3), chuyển yêu cầu VIP (2), món ra bàn trong lúc đang đếm kho (1).

### Hồi quy trước khi sửa giao diện, ngày 23/12/2026

| Mức | Số ca | Đạt | Fail |
|---|---|---|---|
| P0 | 264 | 257 | 7 |
| P1 | 224 | 219 | 5 |
| P2 | 111 | 110 | 1 |
| P3 | 68 | 58 | 10 |
| **Tổng** | **667** | **644** | **23** |

- Chạy sau khi sửa 26 lỗi API và trộn `main`. **Không có lỗi mới:** 23 ca fail đúng là 15 lỗi giao diện chưa sửa, E-01, E-02 và E-04 đến E-16.
- **Đã hết:** L-01, L-05, L-16 và E-03 (trên `main` đã lọc người nhận máy theo việc được giao).
- Lượt chạy cả bộ đầu tiên có 26 ca fail. Ba ca gắn khách bằng số điện thoại (L-16) đạt sau khi sửa màn F1.5.1.
- **Chạy lại cả bộ trên bản đã sửa (commit `d171ade`, 00:51 ngày 23/12/2026, 4 phút 17 giây):** đúng 644 đạt, 23 fail như bảng trên. Đã đối chiếu lý do fail của từng ca với các lỗi E-01, E-02, E-04 đến E-16, không có lỗi phát sinh. Nhật ký backend không có phản hồi 5xx.

### Sửa E-01, E-02 ngày 23/12/2026

- Chạy các ca đăng nhập, khóa màn hình và trang chung (gồm 6 ca tương phản): mọi ca của E-01, E-02 đạt; chỉ còn E-09 và E-13 fail như cũ.
- Thêm 5 ca cho màn khóa: mở tab mới, đóng tab rồi mở lại (14 và 16 phút), mở máy mà chưa nhập PIN, đăng nhập lại sau khi khóa.
- Quét mọi chữ đang hiện ở các màn của máy bếp và máy quầy bar: không chữ nào dưới 4,5:1 (mức WCAG AA cho chữ thường).

### Lần chạy tìm lỗi, trước khi sửa

| Mức | Phạm vi | Số ca | Đạt | Fail |
|---|---|---|---|---|
| P0 | Đăng nhập, quyền, bán hàng, hóa đơn, thanh toán, chốt ca | 264 | 251 | 13 |
| P1 | Đặt bàn, VIP và decor, kho, khách hàng, QR | 224 | 219 | 5 |
| P2 | Nhân viên, thực đơn, quản trị | 111 | 110 | 1 |
| P3 | Báo cáo, Excel, trang chủ, thiết bị nhỏ, độ đọc được | 68 | 58 | 10 |
| | **Tổng** | **667** | **638** | **29** |

- 29 ca fail gom về **19 lỗi**: 4 Cao, 7 Trung bình, 8 Thấp. 16 lỗi mới (E-01 đến E-16), 3 lỗi đã có trong [báo cáo API](bao-cao-kiem-thu-api.md) nay thấy cả trên giao diện.
- Hai lượt chạy cuối của cả bộ cho đúng 29 ca fail giống nhau, không có ca chập chờn.
- Chạy ngày 22/12/2026 trên nhánh `noi-backend`, gồm cả thay đổi chưa commit lúc đó, bằng Google Chrome.
- Mỗi ca bắt đầu từ CSDL mẫu riêng trong `e2e/.tam`. Test không kết nối tới `backend/quan_nhau.db`. Không sửa mã nguồn.

Giờ trong các bước tái hiện là giờ giả lập của hệ thống, ngày 14/11/2026 nếu không ghi khác.

## 1. Lỗi mức Cao

### E-01 (đã sửa). Màn đã khóa thì chỉ cần tải lại trang là vào được, không cần PIN

- **Quy tắc:** NFR-02, QT-NV-07: máy dùng chung tự khóa sau 15 phút, mở lại bằng PIN của người trực.
- **Tái hiện:**
  1. Đăng nhập máy thu ngân, mở F1.1.1, để yên 15 phút cho màn khóa hiện ra.
  2. Bấm F5.
- **Mong đợi:** màn khóa vẫn còn, phải nhập PIN.
- **Thực tế:** vào thẳng sơ đồ bàn với tên người trực cũ. Người khác thao tác được dưới tên người đó.
- **Nguyên nhân:** [AppFrame.jsx:61](../../frontend/src/shell/AppFrame.jsx): trạng thái khóa chỉ nằm trong bộ nhớ của trang, mất khi tải lại.
- **Đã sửa:** cờ khóa và giờ thao tác cuối lưu trong `localStorage` ([session.js](../../frontend/src/shell/session.js)), dùng chung cho mọi tab. Chỉ nhập đúng PIN, đăng nhập lại hoặc đăng xuất mới gỡ khóa.
- **Còn lại:** khóa nằm ở trình duyệt, máy chủ chưa tự từ chối phiên quá 15 phút. Người biết dùng công cụ lập trình của trình duyệt vẫn xóa được cờ khóa.
- **Test:** `test_tai_lai_trang_khong_lot_qua_man_khoa`

### E-02 (đã sửa). Máy quầy bar và máy bếp: chữ trùng màu nền, không đọc được

- **Tái hiện:** đăng nhập máy quầy bar, mở F1.4.13 (lô cận hạn) hoặc F1.4.10 (kiểm kê).
- **Mong đợi:** đọc được chữ. Mức thấp nhất của WCAG AA cho chữ lớn là tỷ lệ tương phản 3:1.
- **Thực tế:** các dòng cần chú ý (lô cận hạn, nguyên liệu lệch kho) có tỷ lệ 1,00: chữ gần trắng trên nền vàng nhạt, coi như không thấy. Tiêu đề màn 1,48; nút "In biên bản" 1,62.
- **Ảnh:** [lô cận hạn trên máy bar](anh-e2e/e-02-lo-can-han-may-bar.png), [kiểm kê trên máy bar](anh-e2e/e-02-kiem-ke-may-bar.png).
- **Nguyên nhân:** `.theme-dark` ở [tokens.css:59](../../frontend/src/styles/tokens.css) chưa ghi đè màu nền cảnh báo và màu tiêu đề; [components.css:245](../../frontend/src/styles/components.css) tô nền sáng cho dòng cảnh báo.
- **Đã sửa:** `.theme-dark` có đủ bản tối của các màu trạng thái và nền nhạt; tiêu đề, liên kết, nút viền dùng `--text-brand`, `--text-brand-2` đổi theo nền. Bản in luôn dùng bộ màu sáng.
- **Test (4 ca):** `test_chu_du_tuong_phan`

### L-01 (đã có, đã sửa). Gõ tay mã thành viên vẫn dùng được voucher

- **Quy tắc:** QT-KQ-02: muốn dùng voucher phải quét QR trên app của khách.
- **Tái hiện:** ở F1.5.1 lập hóa đơn bàn B05, gõ `TV-000001` vào ô gắn khách, bấm "Gắn".
- **Mong đợi:** chỉ tích điểm, nút "Dùng" của voucher bị khóa.
- **Thực tế:** nút "Dùng" bấm được. Mã thành viên không phải bí mật, ai biết mã cũng tiêu được voucher của khách.
- **Test:** `test_go_tay_ma_thanh_vien_khong_duoc_coi_la_quet_qr`

### L-05 (đã có, đã sửa). Hoàn tiền món đã phục vụ vẫn cộng lại vào kho

- **Tái hiện:** bán bia Hà Nội, phục vụ đã bấm "Đã phục vụ", thanh toán. Thu ngân lập hoàn 1 chai ở F1.5.6, bỏ tích "Đã phục vụ", gửi duyệt; quản lý ca duyệt.
- **Mong đợi:** tồn kho giữ nguyên: hệ thống đã biết chai bia được mang ra bàn nên không tin ô tích của thu ngân.
- **Thực tế:** tồn tăng thêm 1 chai (82 thành 83).
- **Test:** `test_mon_da_phuc_vu_khong_duoc_hoan_nhap_kho`

## 2. Lỗi mức Trung bình

### E-03 (đã sửa). Người trong danh sách đóng quán nhận được mọi máy

- **Quy tắc:** QT-NV-07: chỉ chọn được người có tên trong danh sách đóng quán *với việc tương ứng*.
- **Tái hiện:** lúc 00:10 ngày 15/11, đăng nhập máy thu ngân, xem danh sách người trực. Danh sách đóng quán 14/11 giao pha chế việc kiểm kê, bếp trưởng việc hủy hàng tươi.
- **Mong đợi:** chỉ có thu ngân được giao thanh toán, chốt ca.
- **Thực tế:** có cả pha chế và bếp trưởng.
- **Nguyên nhân:** [dich_vu_dang_nhap.py:87](../../backend/app/quan_tri/dich_vu_dang_nhap.py): câu truy vấn không lọc theo việc được giao.
- **Test:** `test_danh_sach_dong_quan_chi_nhan_may_dung_viec_duoc_giao`

### E-04 (đã sửa). Người đếm kho bị bắt ghi lý do lệch dù không lệch

- **Quy tắc:** QT-KH-04: số thực tế so với tồn sổ sách *trừ* hàng đã ra bàn mà chưa thanh toán.
- **Tái hiện (22:45 ngày 15/11):** tồn sổ bia Hà Nội 87, có 24 chai đã phục vụ ở bàn chưa trả tiền. Ở F1.4.10 nhập số đếm 63.
- **Mong đợi:** không coi là lệch, lưu được ngay.
- **Thực tế:** màn đòi lý do và khóa nút "Lưu biên bản". Máy chủ thì tính đúng là không lệch.
- **Nguyên nhân:** [F1-4-10.jsx:80](../../frontend/src/screens/F1-4-10.jsx) so thẳng với tồn sổ sách.
- **Gợi ý sửa:** API `can-dem` trả thêm lượng đã ra món, hoặc để máy chủ quyết định dòng nào cần lý do.
- **Đã sửa:** API `can-dem` trả thêm `luongDaRaMon`, màn trừ phần này trước khi tính lệch. Màn tự lấy lại số mỗi 20 giây và ngay khi máy chủ từ chối lưu.
- **Test:** `test_man_dem_khong_doi_ly_do_khi_lech_do_hang_da_ra_ban`

### E-05 (đã sửa). Nút "Chuyển yêu cầu VIP" không làm gì

- **Quy tắc:** QT-BG-01: thu ngân xếp phòng VIP thì yêu cầu được chuyển cho quản lý ca.
- **Tái hiện:** máy thu ngân, F1.1.1, bấm "Chuyển yêu cầu VIP".
- **Mong đợi:** quản lý ca nhận được yêu cầu, thu ngân thấy xác nhận.
- **Thực tế:** không có gì xảy ra. Nút không gắn hành động; tên quản lý ca "Đỗ Minh Tuấn" viết cứng trong mã nên sai ở ca khác.
- **Nguyên nhân:** [F1-1-1.jsx:172](../../frontend/src/screens/F1-1-1.jsx) và dòng 174.
- **Đã sửa:** thêm `POST /ban/yeu-cau-vip`, gửi thông báo cho quản lý ca đang trong ca kèm số khách và phòng đang chọn; thu ngân thấy tên người nhận. Chỉ thu ngân phụ trách bàn có nút. Không có quản lý ca trong ca thì báo lỗi.
- **Test:** `test_chuyen_yeu_cau_vip_cho_quan_ly_ca`

### E-06 (đã sửa). Bấm "Thêm phụ kiện" sớm làm sập màn F1.1.10

- **Tái hiện:** mở F1.1.10 khi mạng chậm, bấm "Thêm phụ kiện" trước khi danh sách tải xong.
- **Mong đợi:** nút bị khóa hoặc hộp nhập mở ra và chờ dữ liệu.
- **Thực tế:** cả màn thay bằng "Màn này gặp lỗi".
- **Nguyên nhân:** [F1-1-10.jsx:27](../../frontend/src/screens/F1-1-10.jsx) đọc `q.data.vatTu` khi `q.data` còn rỗng.
- **Đã sửa:** hộp nhập chờ dữ liệu về rồi mới mở.
- **Test:** `test_bam_them_phu_kien_khi_du_lieu_chua_tai_xong`

### E-07 (đã sửa). Quá hạn cọc mà màn vẫn ghi còn hạn và mở nút thu

- **Quy tắc:** QT-BG-11: quá hạn cọc thì không thu.
- **Tái hiện (15/11):** đặt phòng P01 lúc 21:30, gói Cơ bản, hạn cọc 20:00. Lúc 20:05 mở F1.5.7 trong khi API giờ hệ thống trả lời chậm hơn API danh sách chờ cọc.
- **Mong đợi:** "đã quá hạn", nút "Thu cọc" bị khóa.
- **Thực tế:** "còn 0 giờ 0 phút", nút mở. Đồng hồ về rồi màn vẫn không tính lại, phải đợi lượt làm mới sau (20 giây). Máy chủ có kiểm hạn nên cọc không bị thu nhầm. Lỗi lúc có lúc không, tùy hai lượt tải về theo thứ tự nào.
- **Nguyên nhân:** [dongHo.js](../../frontend/src/shell/dongHo.js): `phutTu` trả 0 khi chưa có giờ máy chủ, và có giờ rồi thì các màn không vẽ lại. Mọi màn dùng `phutTu` đều có thể hiện sai số phút trong 20 giây đầu.
- **Gợi ý sửa:** trả `null` khi chưa có giờ, và để màn vẽ lại khi đồng hồ về.
- **Đã sửa:** chưa có giờ máy chủ thì `phutTu`, `phutToi` trả `null`, nút thu bị khóa và màn không ghi số phút; có giờ thì màn vẽ lại ngay. Đã sửa ở cả 6 màn dùng hàm này. Lần đầu không lấy được giờ thì 5 giây sau hỏi lại.
- **Test:** `test_qua_han_coc_ma_dong_ho_ve_cham_van_khong_cho_thu`

### E-08 (đã sửa). Duyệt dòng đếm lại đã hết lệch thì báo lỗi lập trình

- **Tái hiện (22:45 ngày 15/11):** pha chế đếm sai bia, quản lý ca bấm "Đếm lại", pha chế đếm lại đúng 87 bằng tồn sổ. Quản lý ca bấm "Duyệt".
- **Mong đợi:** "Đã duyệt".
- **Thực tế:** thông báo đỏ "Cannot read properties of null (reading 'soPhieu')", dù máy chủ đã ghi duyệt. Người dùng tưởng chưa duyệt được.
- **Ảnh:** [thông báo lỗi khi duyệt](anh-e2e/e-08-duyet-dong-dem-lai.png).
- **Nguyên nhân:** [F1-4-10.jsx:56](../../frontend/src/screens/F1-4-10.jsx) đọc `r.phieuDieuChinh.soPhieu`; dòng không lệch thì không có phiếu điều chỉnh.
- **Đã sửa:** không có phiếu điều chỉnh thì báo "Đã duyệt, đếm lại không lệch nên không điều chỉnh tồn".
- **Test:** `test_tu_choi_dem_lai`

### E-09 (đã sửa). Khu "Sân" khách chọn ở trang chủ bị mất khi sang màn đặt bàn

- **Tái hiện:** ở trang chủ giữ nguyên khu "Sân" (lựa chọn mặc định của biểu mẫu đặt nhanh), bấm "Tiếp tục".
- **Mong đợi:** F1.8.4 chọn sẵn khu "Sân trước".
- **Thực tế:** chọn sẵn "Quán xếp giúp". Khách không để ý thì yêu cầu gửi đi không có khu mong muốn. Chọn "Tầng 1" thì đúng.
- **Nguyên nhân:** [TrangChu.jsx:19](../../frontend/src/pages/TrangChu.jsx) gửi "Sân", còn [F1-8-4.jsx:51](../../frontend/src/screens/F1-8-4.jsx) so khớp với tên khu "Sân trước".
- **Đã sửa:** F1.8.4 khớp cả tên khu rút gọn với tên đầy đủ.
- **Test:** `test_khu_chon_o_trang_chu_duoc_chon_san_o_man_dat_ban[san-mac-dinh]`

## 3. Lỗi mức Thấp

| Mã | Lỗi và bước tái hiện | Mong đợi | Thực tế | Nguyên nhân, gợi ý sửa |
|---|---|---|---|---|
| E-10 (đã sửa) | F1.2.2: món lẩu còn 10 phần, gọi 11. Tương tự ở QR (F1.8.5) | Báo "còn 10 phần" | Báo "còn 9 phần"; giỏ QR tự hạ xuống 9 nên khách mất 1 phần | [dich_vu.py:133](../../backend/app/goi_mon/dich_vu.py): chia lấy nguyên số thực (4,0 // 0,4 = 9). Làm tròn kết quả chia trước khi lấy phần nguyên |
| E-11 (đã sửa) | F1.5.1: bill 200.000, đề nghị giảm 40.001 đ | Vượt 20%, chờ chủ quán duyệt (QT-HD-02) | Chờ quản lý ca duyệt | [dich_vu.py:229](../../backend/app/hoa_don/dich_vu.py) làm tròn tỷ lệ còn 2 chữ số rồi mới so. So bằng tiền: `so_tien * 100 > tam_tinh * 20` |
| E-12 (đã sửa) | F1.1.1: bấm đúp "Xếp khách, mở order" | Xếp một lần, báo thành công | Xếp đúng một lần nhưng hiện báo lỗi đỏ | `xep` ở [F1-1-1.jsx:77](../../frontend/src/screens/F1-1-1.jsx): khóa nút ngay khi bấm |
| E-13 (đã sửa) | Bỏ tích "Ghi nhớ đăng nhập", đăng nhập, đóng rồi mở lại trình duyệt | Phải đăng nhập lại | Vẫn đang đăng nhập | [F1-0-1.jsx:155](../../frontend/src/screens/F1-0-1.jsx): ô tích không nối với gì. Làm cho có tác dụng hoặc bỏ ô |
| E-14 (đã sửa) | F1.4.10 trên máy quầy bar, biên bản không còn dòng chờ duyệt | Không có nút "Rà soát xong" (thiết kế backend: chỉ quản lý ca, chủ quán) | Có nút, bấm thì báo không đủ quyền | [F1-4-10.jsx:49](../../frontend/src/screens/F1-4-10.jsx) không xét vai. [router_kiem_ke.py:19](../../backend/app/kho/router_kiem_ke.py) còn cho cả máy kho rà soát, khác thiết kế |
| E-15 (đã sửa) | F1.6.3: đổi thu ngân thanh toán sang "Phụ trách bàn" khi ca đã có người phụ trách | Nói rõ ca đã có người phụ trách bàn (QT-BG-01) | Chặn đúng nhưng chỉ báo "Dữ liệu bị trùng với bản ghi đã có" | [loi.py:70](../../backend/app/chung/loi.py) dùng câu chung cho lỗi trùng. Kiểm trước trong hàm điều chuyển |
| E-16 (đã sửa) | F1.7.1 đến F1.7.5: kỳ "Tùy chọn", từ ngày 15/11, đến ngày 14/11 | Báo khoảng ngày sai | Hiện "Đang tải…" mãi ([ảnh](anh-e2e/e-16-khoang-ngay-nguoc.png)) | [ky.jsx:20](../../frontend/src/shell/ky.jsx) trả `null` nhưng không màn nào giải thích |
| L-16 (đã có, đã sửa) | F1.5.1: gắn khách bằng `0900 000 001`, `0900.000.001`, `+84900000001` | Tìm ra khách | Báo không tìm thấy | Chuẩn hóa số điện thoại trước khi tra |

**Cách xử lý hai lỗi cần chọn hướng**

- **E-13:** ô tích nay có tác dụng, ở cả tài khoản cá nhân và máy của quán. Bỏ tích thì phiên chỉ nằm trong tab đó: tải lại trang vẫn còn, đóng tab hoặc mở tab khác thì phải đăng nhập lại. Cờ khóa màn đi theo phiên. Trình duyệt đang bật chế độ mở lại các tab cũ có thể khôi phục cả phiên này.
- **E-14:** nút "Rà soát xong" ẩn ở máy quầy bar. Quyền rà soát của máy kho được giữ, vì khảo sát giao thủ kho rà biên bản sáng hôm sau; thiết kế backend 9.11 đã sửa cho khớp.

## 4. Ghi nhận thêm

Nhìn thấy khi chạy test, chưa có ca riêng và không tính vào số lỗi:

- (Đã sửa cùng E-02) Danh sách bên trái (hóa đơn, biên bản, phiếu cọc) còn viền và nền xám mặc định của nút trình duyệt, các mục rộng hẹp không đều ([components.css:274](../../frontend/src/styles/components.css)). Thấy rõ trong ảnh của E-08.
- F1.4.13 hiện "Cập nhật lúc" mà không có giờ khi hệ thống chưa quét hạn lần nào.
- Khách đăng xuất hoặc xóa tài khoản bị đưa về trang đăng nhập, trong khi mã định đưa về trang chủ.
- Số phiếu đề nghị nhập hàng mới có dạng `DN-…`, còn dữ liệu mẫu là `DNN-…`.

## 5. Phạm vi

**Đã phủ**

- Ma trận quyền: 10 loại người dùng × 78 màn, đối chiếu BFD; màn không có quyền phải bị chặn.
- Luồng đúng và luồng lỗi của các màn có thao tác ghi, với mốc dưới, tại và trên ngưỡng: giảm giá 20%, chênh lệch chốt ca 50.000, voucher tối thiểu 300.000, tồn còn đúng số phần, hạn cọc, hạn hủy 24 giờ, khóa màn 15 phút, hạn ra món.
- Nhiều người cùng thao tác: hai máy cùng xếp một bàn, hai đầu bếp cùng nhận một phiếu, bấm đúp.
- Mất kết nối giữa chừng, kỳ báo cáo rỗng, thu tiền sau nửa đêm, file Excel mở ra khớp số trên màn.
- Điện thoại 360 và 390 px cho trang khách, máy tính bảng ngang và dọc cho phục vụ.

**Chưa phủ**

- Chỉ chạy trên Chrome; chưa thử Safari, Firefox và thiết bị thật.
- Quét QR bằng camera, máy in 80 mm: test thay bằng địa chỉ trong mã QR và nội dung gửi tới lệnh in.
- Gửi SMS, cổng thanh toán: hệ thống chưa nối dịch vụ thật.
- Tải cao và tốc độ phản hồi.
- Từng trường nhập của từng API: đã có trong [báo cáo API](bao-cao-kiem-thu-api.md), không lặp lại ở đây.

## 6. Chạy lại

Đứng trong thư mục `e2e`, sau khi cài theo [e2e/README.md](../../e2e/README.md):

```powershell
.venv\Scripts\python.exe -m pytest -n 8
```

Cả bộ mất khoảng 5 phút. Ảnh, trace của ca fail ở `e2e/ket-qua/anh-va-trace/`. Mọi lỗi đã sửa nên ca nào fail là lỗi mới hoặc ca thử chập chờn, cần xem lý do.
