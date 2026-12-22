# Báo cáo kiểm thử API backend

**Kết luận: API đạt hồi quy; hệ thống chưa đủ điều kiện phát hành** vì giao diện còn 2 lỗi mức Cao (E-01, E-02 trong [báo cáo E2E](bao-cao-kiem-thu-e2e.md)) và mục 9 còn việc chưa xong. Cả 26 lỗi L-01 đến L-26 đã sửa ngày 22 và 23/12/2026. Không có lỗi nào khiến khách bị thu tiền hai lần, bàn bị mở hai lần hay tồn kho âm, kể cả khi nhiều máy gửi yêu cầu cùng lúc.

### Hồi quy ngày 23/12/2026

Chạy lại cả hai bộ sau khi sửa 26 lỗi và trộn nhánh `main` vào `noi-backend`:

| | Tổng | Đạt | Fail |
|---|---|---|---|
| Test mới (`backend/tests/api/`) | 2.409 | 2.409 | 0 |
| Test cũ (`backend/tests/`) | 92 | 92 | 0 |

- Trộn `main` đổi hành vi một API: tra cứu đặt bàn online phải có mã OTP gửi về số điện thoại. Các ca cũ được sửa theo và thêm ca dò mã, dùng mã của mục đích khác.
- Hồi quy giao diện cho thấy L-16 mới sửa ở API: màn F1.5.1 vẫn gửi số điện thoại có dấu cách như mã thành viên. Đã sửa nốt.
- **CSDL đang dùng cần nâng cấp** (L-10 và mã OTP tra cứu đặt bàn): `chay.bat` tự làm và tự sao lưu. Đã thử trên bản chép của `quan_nhau.db`, chạy hai lần, lần sau không đổi gì.

### Lần chạy tìm lỗi, trước khi sửa

| | Tổng | Đạt | Fail | Bỏ qua |
|---|---|---|---|---|
| Test mới (`backend/tests/api/`) | 2.390 | 2.327 | 63 | 0 |
| Test cũ (`backend/tests/`) | 91 | 91 | 0 | 0 |

- 63 ca fail gom về **26 lỗi**: 5 Cao, 7 Trung bình, 14 Thấp. Đều là hệ thống sai hoặc làm khác tài liệu; riêng L-25 và L-26 nhóm đã chọn làm theo thiết kế.
- Đợt bổ sung thêm 1.502 ca, phủ mọi API từ biên đến giữa miền. Đợt này tìm thêm 5 lỗi Thấp (L-22 đến L-26) và cho thấy L-14, L-19, L-20 rộng hơn đã ghi. Không có thêm lỗi Cao.
- Chạy ngày 22/12/2026 trên nhánh `noi-backend`, gồm cả thay đổi chưa commit lúc đó.
- Mỗi ca dùng một CSDL tạm và tự xóa. `backend/quan_nhau.db` giống hệt trước và sau khi chạy.

### Độ phủ API

Đo bằng cách ghi lại mọi request mà bộ test mới gửi, rồi đối chiếu với danh sách API của ứng dụng.

| Mỗi API có ít nhất một ca | Trước khi bổ sung | Hiện tại |
|---|---|---|
| Thành công (2xx) | 235 / 325 | **325 / 325** |
| Dữ liệu sai (422), API có thân request | 67 / 154 | **154 / 154** |
| Bản ghi không có (404), API có tham số trên đường dẫn | 50 / 177 | **169 / 177** |
| Xung đột trạng thái (409) | 127 API | 166 API |

8 API chưa trả 404: 5 API là lỗi hệ thống (L-18, L-19), 3 API báo cáo ngày nhận ngày chứ không nhận mã bản ghi nên không có khái niệm "không tìm thấy".

## 1. Lỗi mức Cao (đã sửa, hồi quy đạt)

Số dòng ở phần nguyên nhân là của mã trước khi sửa.

### L-01. Dùng được voucher của khách mà khách không quét QR

- **Quy tắc:** QT-KQ-02: gắn bằng số điện thoại chỉ để tích điểm, dùng voucher phải quét QR trên app của khách.
- **Tái hiện:**
  1. Thu ngân gọi `GET /api/khach-hang/tra-cuu?sdt=<số của khách>`, lấy `maThanhVien`.
  2. Gọi `POST /api/order/{id}/hoa-don` với `maThanhVien` đó (không có chữ ký) và `voucherId`.
- **Mong đợi:** không áp voucher.
- **Thực tế:** 201, voucher được áp. API tra cứu và tạo nhanh còn trả luôn `maQr` đủ chữ ký, nên thu ngân tự tạo được mã QR của khách.
- **Nguyên nhân:** [tinh_tien.py:156](../../backend/app/hoa_don/tinh_tien.py) chỉ kiểm chữ ký khi mã *có* chữ ký; thiếu chữ ký vẫn tính là "QR".
- **Gợi ý sửa:** thiếu chữ ký thì coi như gắn bằng số điện thoại (chỉ tích điểm). Bỏ `maQr` khỏi hai API dành cho thu ngân.
- **Đã sửa:** theo QT-KQ-02. Mã không có chữ ký chỉ tính là gắn bằng số điện thoại: tích điểm được, voucher bị từ chối. `maQr` chỉ còn ở API app của chính khách; mọi API của nhân viên, kể cả hồ sơ khách, không trả nữa. Đã sửa câu mâu thuẫn trong thiết kế backend.
- **Test (4 ca):** `test_chi_co_sdt_khong_dung_duoc_voucher`, `test_ma_qr_chu_ky_sai_bi_tu_choi[TV-000001.]`, `test_tra_cuu_bang_sdt_khong_tra_ma_qr_thanh_vien`, `test_tao_nhanh_khong_tra_ma_qr_thanh_vien`

### L-02. API trả luôn mã OTP, chiếm được tài khoản khách

- **Tái hiện:** không đặt `HIEN_MA_OTP`, gọi `POST /api/app-khach/otp` với số của người khác và mục đích "Quên mật khẩu".
- **Mong đợi:** phản hồi không chứa mã.
- **Thực tế:** có trường `maThu`. Ai biết số điện thoại cũng đặt lại được mật khẩu.
- **Nguyên nhân:** [cau_hinh.py:62](../../backend/app/chung/cau_hinh.py) mặc định là bật.
- **Gợi ý sửa:** đổi mặc định thành tắt, chỉ bật trong môi trường demo.
- **Ghi chú:** thiết kế cho phép để demo. Nếu chỉ nộp bản demo thì đây là rủi ro đã biết, không phải lỗi chặn.
- **Đã sửa:** không cấu hình gì thì tắt. `.env.example` vẫn đặt `HIEN_MA_OTP=1` để demo, kèm cảnh báo. Khi tắt mà chưa có cổng SMS thì khách không nhận được mã, nên không tự đăng ký được.
- **Test:** `test_mac_dinh_phan_hoi_khong_duoc_chua_ma_otp`

### L-03. Hoàn tiền sau khi chốt báo cáo ngày không hiện ở báo cáo nào

- **Quy tắc:** QT-BC-04: phát sinh sau khi chốt phải có ghi chú tham chiếu.
- **Tái hiện:** hóa đơn 180.000 trả chuyển khoản, chốt báo cáo ngày, rồi lập và duyệt phiếu hoàn chuyển khoản 36.000 trong cùng ngày kinh doanh.
- **Mong đợi:** bị chặn, hoặc được hoàn và có ghi chú trên báo cáo.
- **Thực tế:** được duyệt. Báo cáo đã chốt vẫn ghi hoàn tiền 0 và không có ghi chú nào.
- **Nguyên nhân:** [dich_vu.py:439](../../backend/app/hoa_don/dich_vu.py) chỉ ghi chú khi hóa đơn thuộc ngày *trước* ngày của phiếu hoàn. `lap_hoan_tien` (dòng 304) và `duyet_hoan_tien` (dòng 391) không gọi `_ca_con_mo` như lúc thu tiền.
- **Gợi ý sửa:** chặn khi báo cáo của ngày hiện tại đã chốt, hoặc ghi chú cho cả trường hợp cùng ngày.
- **Đã sửa:** chọn cách chặn, vì CSDL không cho ghi chú cùng ngày. Báo cáo của ngày trên phiếu đã chốt thì không lập, không duyệt được; vẫn từ chối được để lập phiếu mới ngày sau, khi đó báo cáo cũ có ghi chú tham chiếu.
- **Test:** `test_hoan_tien_sau_khi_chot_bao_cao_ngay`

### L-04. Không duyệt được phiếu hoàn khi khách đã tiêu điểm

- **Quy tắc:** QT-KQ-03: điểm không đủ thì về 0.
- **Tái hiện:** khách tích 108 điểm, thu ngân lập phiếu hoàn toàn bộ, khách đổi 100 điểm lấy voucher, quản lý ca duyệt phiếu.
- **Mong đợi:** duyệt được, điểm về 0.
- **Thực tế:** 422 "Dữ liệu không hợp lệ. Kiểm tra lại các ô đã nhập". Người duyệt không có ô nào để sửa; muốn hoàn phải từ chối rồi lập phiếu mới.
- **Nguyên nhân:** `diem_tru` tính lúc lập phiếu ([dich_vu.py:339](../../backend/app/hoa_don/dich_vu.py)), lúc duyệt dùng lại số cũ (dòng 430).
- **Gợi ý sửa:** tính lại `min(diem_tru, điểm hiện có)` trong giao dịch duyệt.
- **Đã sửa:** lúc duyệt trừ theo điểm khách đang có; phiếu và sổ điểm ghi cùng số đã trừ thật.
- **Test:** `test_hoan_tien_sau_khi_khach_da_tieu_het_diem`

### L-05. Hoàn tiền món đã phục vụ vẫn cộng lại vào kho

- **Quy tắc:** thiết kế F1.5.6: chỉ món *chưa* phục vụ mới hoàn nhập kho.
- **Tái hiện:** gọi 4 bia, bar làm xong, phục vụ đánh dấu đã ra bàn, thanh toán. Lập phiếu hoàn 2 bia với `daPhucVu: false`, quản lý ca duyệt.
- **Mong đợi:** tồn không đổi.
- **Thực tế:** tồn bia từ 83 lên 85, dù 2 chai đã ra bàn. Dùng được để che thất thoát.
- **Nguyên nhân:** [dich_vu.py:326](../../backend/app/hoa_don/dich_vu.py) tin giá trị client gửi. Màn hoàn tiền cũng cho thu ngân tự chọn.
- **Gợi ý sửa:** món đã có giờ phục vụ thì bỏ qua giá trị client. Nếu muốn nhận lại đồ uống chưa mở thì cần lý do riêng và hiện rõ cho người duyệt.
- **Đã sửa:** món đã ghi giờ phục vụ thì bỏ qua giá trị client gửi, và kiểm lại lúc duyệt (hóa đơn tách, món ra bàn sau khi lập phiếu). Màn F1.5.6 khóa ô "Đã phục vụ" với món này. **Còn lại:** nếu phục vụ quên bấm "Đã phục vụ" thì hệ thống không biết, vẫn theo lựa chọn của thu ngân.
- **Test:** `test_mon_da_phuc_vu_khong_duoc_hoan_nhap_kho`

## 2. Lỗi mức Trung bình (đã sửa, hồi quy đạt)

Bảng ghi lỗi như lúc tìm thấy, số dòng là của mã trước khi sửa. Cách sửa ở ngay dưới bảng.

| Mã | Lỗi và bước tái hiện | Mong đợi | Thực tế | Gợi ý sửa |
|---|---|---|---|---|
| L-06 | Mã món được ghép thẳng vào tên tệp ảnh. Quản lý tạo món mã `../../x` rồi tải ảnh lên. | Mã bị từ chối, hoặc ảnh nằm trong thư mục ảnh | Tệp ghi ra **ngoài** thư mục ảnh hai cấp. Mã `A/B`, `A\B`, `A:B` gây lỗi 500. Nội dung vẫn phải là JPEG hoặc PNG và cần quyền quản lý, nên không xếp mức Cao. | [thuc_don/dich_vu.py:96](../../backend/app/thuc_don/dich_vu.py): đặt tên theo `mon_id`, và giới hạn ký tự của mã món |
| L-07 | Bất kỳ nhân viên nào gọi `GET /nhan-vien/doi-ca/{id}` của người khác | 403 hoặc 404 (thiết kế 10.6) | 200, kèm lý do riêng tư | [nhan_vien/router.py:275](../../backend/app/nhan_vien/router.py): chỉ cho người xin, người nhận và người duyệt |
| L-08 | Khoản thanh toán gửi `phuongThucTtId: 1` (tiền mặt) cùng `ma: "CK"` | 422 | 200. Tiền có thể ghi sai phương thức, làm lệch két khi chốt ca. | [hoa_don/dich_vu.py:169](../../backend/app/hoa_don/dich_vu.py): câu lệnh dùng `OR`; chỉ nhận một trong hai, hoặc bắt buộc khớp |
| L-09 | Hủy đặt phòng, rồi chủ quán duyệt phụ kiện của yêu cầu decor đó | 409 | 200. Phí decor của yêu cầu **đã hủy** tăng từ 300.000 lên 350.000. | [dich_vu_decor.py:69](../../backend/app/ban/dich_vu_decor.py): kiểm trạng thái yêu cầu trong giao dịch |
| L-10 | Điểm tính theo sai chính sách: (a) hoàn tiền khi có chính sách mới đã ban hành nhưng chưa tới ngày hiệu lực; (b) thanh toán lúc 00:20, vẫn thuộc ngày kinh doanh cũ | (a) trừ 9 điểm; (b) cộng 18 điểm | (a) trừ thiếu vì dùng mức tương lai; (b) cộng 9 điểm | [hoa_don/dich_vu.py:186 và 337](../../backend/app/hoa_don/dich_vu.py): dùng chung hàm `chinh_sach_hien_hanh` |
| L-11 | Từ chối phiếu hoàn tiền hoặc phiếu hoàn cọc mà không gửi lý do | 422 (QT-HD-05, QT-HD-11) | 200, `lyDoTuChoi: null` | [hoa_don/router.py:187 và 227](../../backend/app/hoa_don/router.py): bắt buộc `lyDo` |
| L-12 | Chủ quán ngừng dùng bàn B05, thu ngân xếp B06 và ghép B05 | 409 | 200, khách được xếp vào bàn ngừng dùng | [dich_vu_ban.py:132](../../backend/app/ban/dich_vu_ban.py): kiểm thêm `dang_dung` của bàn ghép |

**Đã sửa:**

- **L-06:** tên tệp ảnh đặt theo id món. Mã món mới chỉ nhận chữ không dấu, số và dấu gạch ngang.
- **L-07:** người không có tên trong phiếu nhận 404. Người xin, người nhận, quản lý ca và chủ quán vẫn xem được.
- **L-08:** mỗi khoản phải gửi đúng một trong hai trường, gửi cả hai hoặc không gửi thì 422.
- **L-09:** yêu cầu decor đã hủy thì không duyệt, không từ chối phụ kiện được nữa (409).
- **L-10:** cộng điểm theo chính sách của ngày kinh doanh. Trừ điểm khi hoàn tiền theo mức đã dùng để cộng cho hóa đơn đó, nên đổi chính sách ở giữa thì hoàn hết tiền vẫn thu lại đủ điểm. Trigger `trg_hoa_don_thanh_toan` trong CSDL cũng tính theo ngày lịch nên phải đổi: **CSDL đang dùng cần nâng cấp**, `chay.bat` tự làm và tự sao lưu; bật tay thì chạy `python tao_csdl.py --nang-cap`.
- **L-11:** từ chối phiếu hoàn tiền, phiếu hoàn cọc đều bắt buộc lý do.
- **L-12:** bàn ngừng dùng không nhận khách ở mọi đường. Khi sửa thấy chuyển bàn, tách bàn và đặt trước cũng mắc lỗi này nên sửa cùng.

## 3. Lỗi mức Thấp (đã sửa, hồi quy đạt)

Bảng ghi lỗi như lúc tìm thấy, số dòng là của mã trước khi sửa. Cách sửa ở ngay dưới bảng.

| Mã | Lỗi và bước tái hiện | Mong đợi | Thực tế | Gợi ý sửa |
|---|---|---|---|---|
| L-13 | Gửi token có ký tự ngoài ASCII. Không cần đăng nhập. | 401 | 500 | [xac_thuc.py:132](../../backend/app/chung/xac_thuc.py): so sánh trên bytes |
| L-14 | Gửi `Infinity` vào trường số lẻ. Gặp ở 7 API: đề nghị nhập (tạo và sửa), phiếu xuất (`soCanThucTe`), sửa nguyên liệu (`tonToiThieu`), định mức món (`luongDung`), sửa gói decor và phụ kiện decor | 422 | 500 | Cấm `NaN` và vô hạn một lần ở [MoHinh](../../backend/app/chung/kieu.py) (`allow_inf_nan=False`) |
| L-15 | `GET /api/tep/anh/%00` | 404 | 500 | Bắt `ValueError` khi ghép đường dẫn |
| L-16 | Gắn khách bằng `0900 000 001` hoặc `+84900000001` | Tìm ra khách, như khi tạo nhanh | 422 "Không tìm thấy" | [tinh_tien.py:160](../../backend/app/hoa_don/tinh_tien.py): dùng `chuan_sdt` |
| L-17 | Lý do giảm giá "Khách&nbsp;&nbsp;quen" (hai dấu cách) | Bị cấm (QT-KQ-04) | Được nhận | Gộp khoảng trắng trước khi so |
| L-18 | `PATCH /mau-voucher/0`; `PATCH /dot-phat/{không có}` | 404 | 200 kèm dữ liệu mẫu voucher **khác** (CSDL không đổi); 409 | Kiểm `is not None` thay cho `if id_`, kiểm tồn tại trước |
| L-19 | Bản ghi trên đường dẫn không tồn tại, ở 5 API: gọi món, lập hóa đơn, đề nghị giảm giá cho order; xác nhận làm thêm cho ca; xem bảng công của nhân viên | 404 | Gọi món 403 "bàn không thuộc khu vực"; lập hóa đơn, giảm giá, làm thêm 409; bảng công 200 với danh sách rỗng | Kiểm bản ghi tồn tại trước khi kiểm quyền và trạng thái |
| L-20 | Danh sách tài khoản và đặt bàn bỏ qua `trang`, `soDong`; các danh sách khác gửi `trang=0` hoặc `-1`; `GET /kho/ton-kho` không gửi `soDong` | Chia trang như thiết kế 4.3; `trang` từ 1; mặc định 50 dòng | Trả hết mọi dòng; phản hồi ghi `trang: 0` nhưng dữ liệu là trang 1; tồn kho mặc định 200 dòng | Thêm tham số, dùng `Query(ge=1)`, thống nhất mặc định 50 |
| L-21 | Đặt bàn online, không đăng nhập, `ghiChu` dài 100.000 ký tự | 422 | 201, lưu nguyên | Giới hạn độ dài, như ghi chú món (200) |
| L-22 | Chủ quán sửa thiết bị, gửi `dangDung: null` | 422 | 500 | [quan_tri/dich_vu_danh_muc.py:196](../../backend/app/quan_tri/dich_vu_danh_muc.py): không nhận null cho trường này |
| L-23 | `GET /quan-tri/tai-khoan/0` | 404 | 200, trả tài khoản số 1 (chủ quán). Chỉ chủ quán gọi được nên không lộ dữ liệu. | [quan_tri/dich_vu_danh_muc.py:37](../../backend/app/quan_tri/dich_vu_danh_muc.py): kiểm `is not None` thay cho `if id_` |
| L-24 | `GET /quan-tri/ban?khuVucId=3` | Chỉ 4 phòng VIP | Trả đủ 30 bàn. Tham số thật tên `khu_vuc_id`, khác mọi API khác. Giao diện hiện không dùng bộ lọc này. | [quan_tri/router.py:301](../../backend/app/quan_tri/router.py): thêm `alias="khuVucId"` |
| L-25 | Bấm rà soát xong biên bản kiểm kê khi còn dòng lệch `Chờ duyệt` | 409 (thiết kế 9.11: mọi dòng lệch phải `Đã duyệt`) | 200, biên bản ghi là đã rà soát | Mã nguồn cố ý cho qua, có chú thích ở [dich_vu_kiem_ke.py:356](../../backend/app/kho/dich_vu_kiem_ke.py). Chọn một cách rồi sửa mã hoặc sửa thiết kế |
| L-26 | Đếm bia khớp sổ, sau đó cùng người đếm phát hiện đếm nhầm và ghi lại số lệch trên cùng biên bản | 200, dòng thành `Chờ duyệt` (thiết kế 9.11, bước 1) | 409, phải lập biên bản giữa ca để ghi lại | [dich_vu_kiem_ke.py:224](../../backend/app/kho/dich_vu_kiem_ke.py). Cho phép chuyển, hoặc sửa thiết kế |

**Đã sửa:**

- **L-13, L-15, L-22:** token, tên ảnh, `dangDung: null` không còn gây lỗi 500; trả 401, 404, 422.
- **L-14:** cấm `Infinity`, `NaN` một lần cho mọi API.
- **L-16:** gắn khách vào hóa đơn nhận cùng các cách viết số điện thoại như khi tạo nhanh, ở cả API và màn F1.5.1.
- **L-17:** gộp khoảng trắng trước khi so "khách quen".
- **L-18, L-23:** id 0 là "không có" nên trả 404. Sửa ở mọi hàm có cùng cách viết, gồm gói decor, phụ kiện, chương trình giảm giá, phụ thu, chính sách điểm.
- **L-19:** kiểm bản ghi tồn tại trước, trả 404.
- **L-20:** `trang` nhỏ hơn 1 thì 422; tài khoản và đặt bàn chia trang; mọi danh sách mặc định 50 dòng. Màn F1.0.2, F1.1.2, F1.1.5 gửi `soDong: 200` để vẫn thấy đủ.
- **L-21:** theo thiết kế CSDL: ghi chú 300 ký tự, tên khách 100 (cả khi đăng ký tài khoản). Màn F1.8.4 chặn gõ quá.
- **L-24:** tham số lọc là `khuVucId`. Một ca trong `test_16` gọi tên cũ `khu_vuc_id` nên đã đổi theo.
- **L-25:** còn dòng `Chờ duyệt` hoặc `Đếm lại` thì không rà soát xong được, báo rõ còn mấy dòng. Màn F1.4.10 trước đây chỉ ẩn nút khi còn dòng `Đếm lại`, nay ẩn cả khi còn dòng `Chờ duyệt`.
- **L-26:** cùng người đếm ghi lại số lệch thì dòng thành `Chờ duyệt` và vẫn phải qua duyệt. Bản trước của báo cáo ghi trigger `trg_dong_kiem_ke_dem_lai` cũng chặn là sai: thử trực tiếp thì trigger cho qua, nên không phải nâng cấp CSDL.

## 4. Rủi ro đã ghi nhận, không tính là lỗi

Theo cách xử lý mặc định trong [kế hoạch](ke-hoach-kiem-thu-api.md) đã duyệt:

- **Không giới hạn số lần nhập sai mật khẩu và PIN.** PIN ngắn nên dò được. Riêng OTP đã có giới hạn.
- Quản lý ca tự bổ sung giờ công và tự xác nhận làm thêm cho chính mình được.
- Ảnh decor của khách xem được không cần đăng nhập nếu biết tên tệp.
- Đặt phòng VIP quá số chỗ: lập phiếu thì chỉ cảnh báo, xác nhận đơn online thì chặn.

## 5. Chỗ yêu cầu chưa rõ, cần quyết định

1. **Hoàn chuyển khoản sau khi ca đã chốt.** Đặc tả chỉ cấm tiền mặt nên hệ thống cho hoàn. Phiếu chốt giữ số cũ (5.107.000) trong khi khoản hoàn 36.000 vẫn gắn vào ca đó, nên không phiếu chốt nào thể hiện nó.
2. **Gộp bàn khi bàn nguồn đã được duyệt giảm giá.** Khoản giảm 18.000 biến mất, không có cảnh báo. Thiết kế chỉ nói về đề nghị đang chờ duyệt.
3. **Phục vụ gọi thêm món vào order đã đóng.** Bị chặn đúng, nhưng thông báo là "bàn không thuộc khu vực bạn phụ trách", dễ gây hiểu nhầm.
4. **Trang QR của bàn trả số phần còn bán** cho bất kỳ ai mở được trang.

## 6. Các ca fail do test sai, đã sửa

Trong lúc viết, một số ca fail vì test kỳ vọng sai. Mỗi chỗ được đối chiếu với tài liệu rồi mới sửa. Ví dụ:

- Đi muộn có dung sai 10 phút (QT-NV-03), gói decor cơ bản đặt trước đúng 4 giờ là hợp lệ.
- Phiếu nhập nháp được phép rỗng; bếp và bar được xem đơn giá nhập.
- Hoàn chuyển khoản sau khi chốt ca: chuyển từ "phải chặn" sang mục 5, vì đặc tả không cấm.
- Đợt bổ sung: kiểm kê so với tồn tính từ sổ cái đến giờ đếm (bia 277 chai lúc 20:00), không so với tồn đang lưu ở nguyên liệu; xóa bản nháp trả 204; hàng đếm theo chai không nhận số lẻ; người không có ca ngày tiệc không nằm trong danh sách giao việc decor.
- Vài ca bỏ hẳn vì không có căn cứ trong tài liệu, như tên đăng nhập có dấu cách.

## 7. Phần đã kiểm và đạt

- **Từng trường nhập của 154 API:** mỗi trường lần lượt bị bỏ trống, null, sai kiểu, ngay ngoài biên; và ở tại biên, sát biên, giữa miền. Trường sai đều bị từ chối với 422 chỉ đúng tên trường, CSDL không đổi.
- **Tham số đường dẫn và truy vấn:** mã bằng 0, âm, cực lớn, sai kiểu; ngày sai; khoảng ngày ngược; phân trang.
- **Ngưỡng nghiệp vụ:** đi muộn 10 phút, chấm công sớm 120 phút, bổ sung công ± 4 giờ, giảm giá 20%, kiểm kê 2%, hóa đơn tối thiểu, trần giảm, giờ hiệu lực của giá, hạn gửi đăng ký ca, 24 giá trị tham số hệ thống.
- **Phân quyền:** 306 endpoint cần token đều trả 401 khi thiếu hoặc sai token; ma trận 403 theo vai trò và theo ca.
- **Tiền:** làm tròn, tách hóa đơn, thanh toán thiếu, thanh toán hai lần, hoàn vượt, cọc, ngưỡng chênh lệch 50.000.
- **Đồng thời:** 16 tình huống, mỗi tình huống 4 đến 8 yêu cầu cùng lúc (thanh toán, mở bàn, giữ phần tồn cuối, đổi điểm, thu cọc, nhập kho, các loại duyệt).
- **Số liệu mẫu 14/11:** doanh thu 48.650.000 khớp theo ca và theo phương thức.
- **Chèn SQL, đọc tệp ngoài thư mục, chèn công thức Excel:** không khai thác được.

## 8. Phần chưa phủ

- Tổ hợp nhiều trường cùng sai một lúc: mỗi ca chỉ đổi một trường.
- Tải lớn và thời gian phản hồi khi dữ liệu nhiều. Danh sách hiện đọc hết rồi mới cắt trang, nên có thể chậm dần.
- Việc tự động chạy theo lịch: chỉ được kiểm qua test cũ.
- Đồng thời khi chốt ca và hoàn cọc.
- Hủy đặt bàn online bằng OTP khi lệnh hủy thất bại: OTP có bị mất không.
- Người không được giao có xem được việc decor không; hủy món và gọi thanh toán từ trang QR cũ của lượt khách trước.
- Giao diện, triển khai thật (HTTPS, sao lưu, khởi động lại giữa chừng), nâng cấp CSDL cũ.
- Chưa đo độ phủ dòng lệnh. Bảng độ phủ ở đầu báo cáo tính theo API, không theo nhánh mã.

## 9. Điều kiện để phát hành

1. Sửa L-01 đến L-05: đã xong. Khi chạy thật phải để `HIEN_MA_OTP=0` và có cổng SMS.
2. Sửa L-06 đến L-12: đã xong. Nâng cấp CSDL đang dùng trước khi chạy bản mới.
3. Sửa L-13 đến L-24: đã xong.
4. Thêm giới hạn số lần nhập sai mật khẩu và PIN nếu mở ra ngoài mạng nội bộ.
5. Quyết định 4 điểm ở mục 5.
6. Sửa L-25, L-26: đã xong, theo thiết kế.
7. Chạy lại cả hai bộ test, không còn ca fail: đã xong ngày 23/12/2026.
8. Sửa E-01, E-02 ở giao diện.

## 10. Cách chạy lại

Trong thư mục `backend`:

```powershell
.venv\Scripts\python.exe -m pytest tests/api -q
```

Chạy tuần tự cả bộ mất nhiều thời gian (chưa đo). Nên chạy từng tệp, hoặc mỗi tệp một tiến trình song song: cả hai bộ xong trong khoảng 4 phút trên máy 22 lõi, khi tách `test_10` và `test_11` theo từng hàm.

| Tệp | Nội dung |
|---|---|
| `test_01` đến `test_09` | Phân quyền, đăng nhập, tiền, điểm, thứ tự thao tác, đồng thời, kho, nhân viên, tệp ảnh |
| `test_10` | Từng trường nhập của mọi API có thân request. Thân mẫu khai báo ở `hop_le.py` |
| `test_11` | Tham số đường dẫn và truy vấn của mọi API |
| `test_12` đến `test_16` | Luồng đúng và ngưỡng nghiệp vụ, đối chiếu cả phản hồi lẫn CSDL |

Thêm API có thân request mà quên khai báo trong `hop_le.py` thì `test_10` báo fail. Ca fail được giữ nguyên, sửa xong lỗi nào thì ca của lỗi đó tự đạt.
