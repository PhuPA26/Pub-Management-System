# Báo cáo kiểm toán CSDL SQLite, chuẩn BCNF và đồng bộ BFD – UI – Database

Hệ thống thông tin quản lý quán nhậu Sông Quê. Ngày kiểm toán: 12/12/2026.

**Đối tượng kiểm toán**

| Thành phần | Nguồn | Phiên bản |
| --- | --- | --- |
| Cơ sở dữ liệu | nhánh `origin/database`: `db/schema.sql`, `db/seed.sql`, `docs/design/thiet-ke-co-so-du-lieu.md` | commit `5de8065` |
| BFD, giao diện | nhánh `docs/giao-dien-he-thong`: `docs/survey/`, `frontend/` | commit `ff0a709` |
| Cơ sở dữ liệu sau chuẩn hóa BCNF (kiểm lại Phần 3) | nhánh `database` cục bộ, cùng 3 tệp | commit `e4628b1` (chưa đẩy lên `origin`) |
| Cơ sở dữ liệu sau sửa nhóm A (kiểm lại Phần 7.3) | nhánh `database` cục bộ: `db/schema.sql`, `db/seed.sql`, `db/ket-noi.sql` | commit `46ff62c` (chưa đẩy lên `origin`) |
| Cơ sở dữ liệu sau sửa đồng bộ và thanh toán (kiểm lại Phần 4.8, 7.4) | nhánh `database` cục bộ: `db/schema.sql`, `db/seed.sql` | commit `4e88101` (chưa đẩy lên `origin`) |
| Cơ sở dữ liệu sau sửa dữ liệu mẫu (kiểm lại Phần 7.5) | nhánh `database` cục bộ: `db/schema.sql`, `db/seed.sql`, thiết kế | commit ngay sau `39e6417` |
| Giao diện sau sửa đồng bộ (kiểm lại Phần 4.8) | nhánh `docs/giao-dien-he-thong` cục bộ: `F1-0-1.jsx`, `F1-0-6.jsx` | commit `906b7ce` (chưa đẩy lên `origin`) |

Báo cáo này **thay thế phần cơ sở dữ liệu** của [báo cáo kiểm toán trước](bao-cao-kiem-toan-csdl-bcnf.md). Báo cáo trước chỉ xét nhánh giao diện, nên kết luận "không có DBMS" (KT-01) là sai. Mã lỗi tiếp tục dãy `KT-nn` của báo cáo trước. Các mã cũ còn giá trị được đánh giá lại ở Phần 7.2, không mở mã mới trùng nội dung.

**Lần kiểm tra lại (12/12/2026).** Nhóm xác nhận giao diện và CSDL **chỉ cần đồng bộ về chức năng**, không cần nối dữ liệu: backend mới nối với CSDL, chưa nối giao diện. Báo cáo được kiểm lại đủ 3 giai đoạn theo tiêu chí này:

- Giai đoạn 1 chạy lại 66 ca thử trên nhánh `database` (vẫn commit `5de8065`): kết quả trùng từng dòng với lần trước, nên Phần 2, 3 giữ nguyên.
- Giai đoạn 2 viết lại toàn bộ (Phần 4): bỏ các tiêu chí về nối dữ liệu, thêm đối chiếu nút thao tác và nhãn trạng thái của 78 màn với miền giá trị 79 cột trạng thái của CSDL.
- Giai đoạn 3 phân loại lại lỗi (Phần 7): đóng KT-33 và 15 mã cũ về dữ liệu giả lập; viết lại KT-41, KT-65; mở KT-68 … KT-71.

**Lần kiểm lại BCNF (12/12/2026, sau chuẩn hóa).** Nhóm xử lý các vi phạm V1–V14 của Phần 3 trên nhánh `database`: commit `793b45d`, `52fa9e0` làm phần lớn, commit `72e5b2c`, `e4628b1` làm nốt `dat_ban`, `hoa_don.loai_uu_dai`, chốt ca, cột hằng hoàn cọc. Kết quả kiểm lại ở **Phần 3.5**. Phần 3.1–3.4 và Phụ lục A giữ nguyên làm hồ sơ của bản `5de8065`. Các phần khác chưa kiểm lại trên bản mới, trừ trạng thái các mã lỗi BCNF ở Phần 7.

**Lần sửa nhóm A (13/12/2026).** Nhóm sửa 13 mã về ràng buộc CSDL: KT-34 … KT-39, KT-51, KT-54 … KT-58, KT-66, ở commit `46ff62c`. Kết quả kiểm lại ở **Phần 7.3**: 62/62 ca thử nhóm A đạt, 39/39 ca thử BCNF vẫn đạt, số liệu kịch bản 14/11 không đổi. Đóng 11 mã; KT-39 còn phần T47 (vướng KT-59), KT-57 còn chờ backend. Phần 2 giữ nguyên làm hồ sơ của bản `5de8065`.

**Lần sửa đồng bộ và thanh toán (13/12/2026).** Nhóm sửa toàn bộ lỗi đồng bộ BFD – UI – CSDL và hai lỗi giao dịch, không cần backend: KT-02, KT-40, KT-41, KT-61 … KT-63, KT-65, KT-67 … KT-71. CSDL ở commit `4e88101`, giao diện ở commit `906b7ce`; nhánh `database` đã trộn `main` (commit `5b2c563`, BFD 78 lá). Kết quả kiểm lại ở **Phần 4.8** và **Phần 7.4**: 78/78 lá đồng bộ chức năng; 57/57 ca thử mới đạt, 62/62 ca thử nhóm A và 39/39 ca thử BCNF vẫn đạt; số liệu kịch bản 14/11 không đổi. Đóng 12 mã.

**Lần sửa dữ liệu mẫu và tài liệu thiết kế (15/12/2026).** Seed ghi đủ 62 hóa đơn ngày 14/11 nên mọi số của mẫu 02, 03, 05 tính lại được từ chứng từ (KT-59); nhờ đó bật được trigger ảnh chụp kiểm kê, phần còn lại của KT-39. Thiết kế 6.3, 6.5, 11 sửa theo bản SQLite (KT-60). KT-61, KT-63 kiểm lại, vẫn đóng. Kết quả ở **Phần 7.5**: 28/28 ca thử kịch bản mới đạt; 57/57, 62/62, 39/39 ca thử cũ vẫn đạt. Đóng 3 mã.

**Lần sửa ba mã cũ (15/12/2026).** Sửa KT-21 (lịch ca), KT-25 (mã lô, mã bàn), KT-30 (NFR-07). Kết quả ở **Phần 7.6**: 24/24 ca thử mới đạt, bốn bộ cũ vẫn đạt. Đóng 3 mã.

**Kết luận ngắn**

1. **Database đạt BCNF sau chuẩn hóa** (bản `e4628b1`, 101 bảng; Phần 3.5).
   - Bản kiểm toán gốc `5de8065` có 16/100 bảng vi phạm, 8 bảng vi phạm hình thức, 1 bảng chưa đủ căn cứ.
   - Cả 25 bảng đã sửa hoặc kết luận lại: bỏ cột suy diễn sang view, phân rã, khai báo khóa ứng viên, trigger giữ các phụ thuộc bị tách. 39/39 ca thử BCNF đạt; số liệu kịch bản 14/11 không đổi.
   - Còn một điểm để nhóm chốt: cột phân loại kiểu con (`giao_dich_kho.loai`, `phieu_xuat.loai`, `phieu_dieu_chinh.loai`), xếp là đạt theo quy tắc của báo cáo này (Phần 3.5.4).
2. **Tầng ràng buộc đã vá phần lớn lỗ hổng ở thao tác UPDATE** (bản `46ff62c`, Phần 7.3).
   - Bản `5de8065`: 60/66 ca thử ghi dữ liệu sai được SQLite nhận, như chèn thẳng hóa đơn `Đã thanh toán` không có khoản nào, sửa khoản thanh toán sau khi thanh toán, sửa giá đã ban hành.
   - Bản `46ff62c`: chứng từ lập ở trạng thái đầu và khóa sau trạng thái cuối; 38 bảng thêm trigger chặn xóa (29 luôn chặn, 9 có điều kiện); cache chỉ đổi qua nguồn; quy tắc tiền, điểm, kho liên bảng có trigger. Các ca thử tương ứng nay bị chặn đúng quy tắc.
   - Ảnh chụp tồn sổ sách khi kiểm kê (T47) đã có trigger sau khi sửa seed (Phần 7.5). Còn mở: việc bật khóa ngoại ở mã kết nối của backend (KT-57).
   - **Hậu điều kiện thanh toán do CSDL tự làm** (bản `4e88101`, KT-02, KT-40): khi hóa đơn chuyển `Đã thanh toán`, cùng câu lệnh đó xuất kho theo định mức và lô hết hạn trước, tích điểm, chốt voucher và cọc, đóng order khi đủ hóa đơn, chuyển bàn sang `Chờ dọn`; thiếu tồn ở lô còn hạn thì cả lần thanh toán bị hủy. Trạng thái bàn luôn khớp order đang mở.
3. **BFD – UI – Database đồng bộ chức năng ở 78/78 lá** (bản `4e88101` và `906b7ce`; tiêu chí: chỉ xét chức năng, không xét nối dữ liệu).
   - Bản kiểm toán: 43 lá đồng bộ, 19 lá thiếu cột cho trường phụ, 16 lá không đồng bộ (lưu nháp, trả lại, từ chối, rút lại, ghép nhiều bàn, người nhận ca đồng ý, vật tư phụ kiện, ô PIN).
   - Lần sửa: CSDL thêm trạng thái `Nháp` và các bước quay lui có người, lý do cho 13 chứng từ, bảng `order_ban_ghep`, 27 cột và bảng `phu_thu_khu_vuc` cho trường trên màn; giao diện thêm ô PIN và 8 tham số. Chi tiết ở Phần 4.8.
4. **1 mục lỗi đang mở:** KT-57 (Medium), chờ mã mở kết nối của backend. Lần kiểm lại BCNF đóng 15 mã (KT-05, 07, 22, 42 … 50, 52, 53, 64); lần sửa nhóm A đóng 11 mã (KT-34 … 38, 51, 54, 55, 56, 58, 66); lần sửa đồng bộ và thanh toán đóng 12 mã (KT-02, 40, 41, 61, 62, 63, 65, 67 … 71); lần sửa dữ liệu mẫu đóng 3 mã (KT-39, 59, 60); lần sửa ba mã cũ đóng KT-21, 25, 30. Chi tiết ở Phần 1 và Phần 7.

---

## Phạm vi, cách làm và giới hạn

**Căn cứ nghiệp vụ** (dùng để xác định phụ thuộc hàm, không suy từ dữ liệu mẫu):

- BFD 78 lá ở `docs/survey/bfd-phan-ra-chuc-nang.md` (nhánh giao diện).
- README §3, §6, §8, §10; NV01–NV05; mẫu 01–06.
- Tài liệu thiết kế CSDL trên nhánh `database`, đặc biệt các ghi chú "chép từ", "chụp lúc", "*(cache)*", mục 1.3 (ngày kinh doanh), mục 6 (ràng buộc) và mục 7 (giao dịch).

**Cách làm**

1. Lấy 5 tệp của nhánh `database` bằng `git show` vào thư mục tạm. Không chuyển nhánh, không sửa nhánh nào.
2. Tạo CSDL bằng `sqlite3` 3.50.1 (`.read schema.sql`, `.read seed.sql`). Chạy `PRAGMA integrity_check` và `PRAGMA foreign_key_check`.
3. Đọc toàn bộ `schema.sql` (2.509 dòng: 100 bảng, 17 view, 117 trigger), các mục 1, 2, 4–11 của thiết kế và mục 3 bằng script đối chiếu cột.
4. Chạy 66 ca thử ràng buộc và 11 ca thử cơ chế. Mỗi ca chạy trên một bản sao trong bộ nhớ của CSDL, có `PRAGMA foreign_keys = ON`, nên không đổi dữ liệu nào. Script và kết quả ở [phu-luc-kiem-toan-csdl](phu-luc-kiem-toan-csdl/):
   - `run_tests.py`: T01–T65
   - `run_engine_tests.py`: E1–E11 (khóa ngoại theo kết nối, giao dịch, chỉ mục, kế hoạch truy vấn)
   - T66–T74: chạy tay trên bản sao, câu lệnh ghi ở Phụ lục B

   > **Ghi chú 17/12/2026:** `run_tests.py` và `run_engine_tests.py` viết cho schema của lần kiểm toán này, trước khi chuẩn hóa BCNF. Schema sau đó bỏ các cột `hoa_don.ban_id`, `loai_uu_dai`, `voucher_id` và đổi `tai_khoan_khach.ngay_dang_ky` sang ngày giờ, nên hai script dừng ở bước dựng dữ liệu. Chúng được giữ cùng `ket-qua-ca-thu.txt` làm minh chứng cho lần kiểm toán 12/12. Kiểm schema hiện tại bằng năm bộ `run_bcnf_tests.py`, `run_dong_bo_tests.py`, `run_kich_ban_tests.py`, `run_ma_cu_tests.py`, `run_nhom_a_tests.py` (kết quả ở [báo cáo kiểm thử trước khi gộp main](bao-cao-kiem-thu-truoc-merge-main.md) mục 2.1).
5. Trích tự động trường nhập, cột bảng và lời gọi API của 78 màn (`extract_ui.py`), rồi đối chiếu với cột CSDL. Đọc tay các màn có nghi vấn: F1.0.1, F1.0.2, F1.0.6, F1.1.9, F1.7.6.
   - Lần kiểm lại: trích nút thao tác, nhãn trạng thái của 78 màn (`extract_actions.py`) và miền giá trị 79 cột trạng thái, loại, nguồn của CSDL (`enums.py`), rồi đối chiếu từng lá. Đọc tay mọi màn có "Lưu nháp", "Trả lại", "Từ chối", "Rút lại".
6. Chạy `npm run build` trong `frontend/`: đạt.

**Giới hạn**

- **Không có tầng ứng dụng (backend).** Thiết kế giao cho ứng dụng các giao dịch ở mục 7, xử lý theo giờ ở mục 8 và kiểm tra quyền theo ca ở mục 6.6. Các phần này không có mã để kiểm. Phần 8 ghi rõ từng mục.
- **Không có tình huống đồng thời thật.** Thiết kế dựa vào `BEGIN IMMEDIATE`. Báo cáo chỉ kiểm được thứ tự ghi và hành vi rollback trên một kết nối (E4–E8).
- **Không có hai ảnh giao diện tham chiếu** mà yêu cầu nhắc tới. Phần UI/UX dẫn lại [báo cáo kiểm tra giao diện](bao-cao-kiem-tra-giao-dien.md) (146 lỗi) và chỉ kiểm lại các điểm do dữ liệu sinh ra.
- Lần kiểm toán gốc **không sửa** schema, seed, mã hay tài liệu nghiệp vụ. Lần kiểm lại BCNF có sửa `schema.sql`, `seed.sql` và thiết kế trên nhánh `database` (commit `72e5b2c`, `e4628b1`), không sửa tài liệu nghiệp vụ hay giao diện.

---

## Master Checklist

Ký hiệu: ✔ đã kiểm, có bằng chứng; ✔R đã kiểm bằng chạy thực tế; ✗ không đạt; ? chưa đủ căn cứ; N/A không có đối tượng.

| ID | Hạng mục | GĐ1 | GĐ2 | GĐ3 | Kết quả |
| --- | --- | --- | --- | --- | --- |
| MC-01 | Xác định DBMS, nguồn schema | ✔ | ✔ | ✔ | SQLite, nhánh `database`. KT-01 đóng vì đánh giá sai |
| MC-02 | Tạo CSDL từ script, toàn vẹn vật lý | ✔R | | ✔R | Đạt: 100 bảng, `integrity_check` ok, không vi phạm khóa ngoại |
| MC-03 | Hồ sơ 100 bảng (mục đích, cột, khóa, quan hệ) | ✔ | ✔ | ✔ | Phụ lục A |
| MC-04 | Khóa chính, khóa ứng viên | ✔ | | ✔R | Đạt ở `46ff62c` (KT-54 đóng, A54) |
| MC-05 | Khóa ngoại, quan hệ, ON DELETE | ✔R | | ✔R | 274 khóa ngoại, NO ACTION, chặn xóa cha (E3). Khóa ngoại tắt nếu kết nối quên PRAGMA: có `db/ket-noi.sql`, còn chờ backend (KT-57) |
| MC-06 | Kiểu dữ liệu, CHECK, DEFAULT, miền | ✔R | | ✔R | Đạt ở `46ff62c` (KT-51, KT-55 đóng) |
| MC-07 | Toàn vẹn liên bảng (trigger) | ✔R | ✔R | ✔R | Đạt: KT-34 … KT-38, KT-56 đóng ở `46ff62c`, KT-39 đóng ở lần sửa dữ liệu mẫu (T47a … T47e) |
| MC-08 | Transaction | ✔R | ✔R | ✔R | Giao dịch thanh toán 7.7 chạy trọn trong trigger, nguyên tử (`4e88101`, D01 … D16). Các giao dịch khác: ràng buộc dữ liệu có trigger, trình tự thao tác thuộc backend (Phần 8 mục 1) |
| MC-09 | Truy vấn, view, chỉ mục | ✔R | | ✔R | Đạt ở `46ff62c` (KT-37, KT-58 đóng) |
| MC-10 | BCNF 100 bảng: FD, khóa, bao đóng | ✔ | ✔ | ✔R | Bản `5de8065`: 16 vi phạm, 8 hình thức, 1 chưa đủ căn cứ, 75 đạt. Bản `e4628b1`: đạt 101/101 (Phần 3.5) |
| MC-11 | Phân rã: lossless, bảo toàn phụ thuộc | ✔ | | ✔R | Phần 3.4 (đề xuất), 3.5 (đã thực hiện, B01–B14) |
| MC-12 | Đối chiếu thiết kế với schema thật | ✔R | | ✔R | Cột khớp; các điểm lệch của thiết kế đã sửa (KT-60 đóng) |
| MC-13 | Dữ liệu mẫu với kịch bản 14/11 | ✔R | | ✔R | Đạt sau sửa (KT-59 đóng, K01 … K23) |
| MC-14 | Ma trận 78 lá BFD – UI – DB theo chức năng | | ✔ | ✔R | Bản kiểm toán: 43 Đ, 19 Đ\*, 16 KĐ. Sau sửa (`4e88101`, `906b7ce`): 78 Đ (Phần 4.8) |
| MC-15 | Chiều DB → UI (bảng, cột không có nơi dùng) | | ✔ | ✔R | Đạt sau sửa (KT-41, KT-63 đóng) |
| MC-16 | Chiều UI → DB (trường không có cột) | | ✔ | ✔R | Đạt sau sửa (KT-62 đóng, D49) |
| MC-17 | Lớp API giả lập với schema | | N/A | N/A | Ngoài tiêu chí: giao diện chưa cần nối CSDL. KT-33 đóng |
| MC-23 | Nút thao tác, nhãn trạng thái của màn với miền trạng thái CSDL | | ✔R | ✔R | Đạt sau sửa (KT-65, KT-67 … KT-71 đóng, D17 … D48) |
| MC-18 | BFD của hai nhánh | | ✔ | ✔R | Đạt: nhánh `database` đã trộn `main`, 78 lá (KT-61 đóng) |
| MC-19 | Luồng nhiều bảng (thanh toán, đóng order) | | ✔R | ✔R | Đạt sau sửa: trigger hậu điều kiện thanh toán (KT-40 đóng, D01 … D16) |
| MC-20 | Lỗi liên đới: rà mọi trigger cùng mẫu lỗi | | | ✔ | KT-36 liệt kê 26 trigger |
| MC-21 | UI/UX | | | ✔ | Dẫn lại báo cáo giao diện; không có ảnh tham chiếu |
| MC-22 | Build frontend | | | ✔R | Đạt |

---

# PHẦN 1 – Tổng quan

| Hạng mục | Số lượng |
| --- | ---: |
| Nhánh lá BFD (nhánh giao diện) | 78 |
| Nhánh lá BFD (tệp trên nhánh `database`) | 76 |
| Màn hình UI (`screens/F1-*.jsx`) | 78 |
| Chức năng (lá) | 78 |
| Bảng | 100 |
| View | 17 |
| Trigger | 117, gồm 49 trigger chặn xóa |
| Chỉ mục | 110 (25 khai báo, 85 tự sinh cho PK/UNIQUE) |
| Khóa ngoại | 274 |
| Hạng mục BCNF (bảng) | 100 |
| Luồng nghiệp vụ phức hợp trong thiết kế (mục 7) | 19 |
| Ca thử chạy thực tế | 66 ràng buộc (60 nhận dữ liệu sai, 6 chặn đúng) + 11 cơ chế |
| Cột trạng thái, loại, nguồn có miền giá trị (đối chiếu với màn) | 79 |

**Phân bố lỗi** (sau lần kiểm lại theo tiêu chí đồng bộ chức năng). Mã mới KT-34 … KT-71 cộng các mã cũ còn mở, mỗi mã đếm một lần:

| Mức | Mã mới | Mã cũ còn mở | Cộng | Trước sửa ba mã cũ | Trước sửa dữ liệu mẫu | Trước sửa đồng bộ | Trước sửa nhóm A | Trước chuẩn hóa BCNF | Lần đầu |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Critical | 0 | 0 | 0 | 0 | 0 | 1 | 3 | 3 | 4 |
| High | 0 | 0 | 0 | 0 | 1 | 2 | 5 | 10 | 17 |
| Medium | 1 | 0 | 1 | 2 | 4 | 12 | 17 | 25 | 29 |
| Low | 0 | 0 | 0 | 2 | 2 | 4 | 5 | 7 | 7 |
| **Cộng** | **1** | **0** | **1** | **4** | **7** | **19** | **30** | **45** | **57** |

Thay đổi sau lần sửa ba mã cũ (Phần 7.6):

- **Đóng 3 mã:** KT-21 (Medium), KT-25, KT-30 (Low). Còn mở: KT-57 (Medium, chờ backend).

Thay đổi sau lần sửa dữ liệu mẫu và tài liệu thiết kế (Phần 7.5):

- **Đóng 3 mã:** KT-39 (High, phần T47); KT-59, KT-60 (Medium).
- Còn mở lúc đó: KT-57 (Medium, chờ backend); mã cũ KT-21 (Medium), KT-25, KT-30 (Low).

Thay đổi sau lần sửa đồng bộ và thanh toán (Phần 4.8, 7.4):

- **Đóng 12 mã:** KT-02 (Critical, mã cũ); KT-40 (High); KT-41, 61, 62, 65, 67, 68, 69, 70 (Medium); KT-63, 71 (Low).
- Còn mở lúc đó: KT-39 (High, T47), KT-57, KT-59, KT-60 (Medium); mã cũ KT-21 (Medium), KT-25, KT-30 (Low).

Thay đổi sau lần sửa nhóm A (Phần 7.3):

- **Đóng 11 mã:** KT-34, 35 (Critical); KT-36, 37, 38 (High); KT-51, 54, 55, 56, 58 (Medium); KT-66 (Low).
- **Thu hẹp, còn mở:** KT-39 (chỉ còn T47: dòng kiểm kê chụp tồn sổ sách tùy ý, phải sửa seed theo KT-59 trước), KT-57 (đã có `db/ket-noi.sql`; còn chờ mã mở kết nối của backend).

Thay đổi sau lần kiểm lại BCNF (Phần 3.5):

- **Đóng 12 mã mới:** KT-42, 43, 44, 45 (High); KT-46, 47, 48, 49, 50, 52 (Medium); KT-53, 64 (Low).
- **Đóng 3 mã cũ:** KT-05 (High), KT-07, KT-22 (Medium).
- **Thu hẹp, còn mở:** KT-51 (chỉ còn CHECK giờ, T18), KT-54 (chỉ còn `hang_muc_decor`), KT-60 (thiết kế đã có mục 12 về BCNF, còn các điểm khác).

Thay đổi ở lần kiểm lại theo tiêu chí đồng bộ chức năng (từ 57 xuống 45):

- **Đóng vì ngoài tiêu chí:** KT-33 (Critical) và 15 mã cũ về dữ liệu giả lập, màn viết cứng: KT-03, 04, 08, 09, 10, 11, 12, 13, 14, 15, 16, 26, 27, 28, 29.
- **Hạ mức:** KT-41 từ High xuống Medium, nội dung đổi thành thiếu ô PIN trên màn.
- **Mở mới:** KT-68, KT-69, KT-70 (Medium), KT-71 (Low).

Không còn mã cũ nào mở trong 32 mã của báo cáo trước: KT-02 đóng ở lần sửa đồng bộ và thanh toán, KT-21, 25, 30 đóng ở lần sửa ba mã cũ (7.6). KT-01 đóng vì đánh giá sai, 11 mã đã được CSDL giải quyết (3 trong số đó ở lần kiểm lại BCNF: KT-05, 07, 22), KT-19 gộp vào KT-53, 15 mã đóng vì ngoài tiêu chí (Phần 7.2). Bảng không đếm các mã `CN-`, `DL-`, `UI-`, `VB-` của báo cáo giao diện, vì lần này không kiểm lại.

**Mục chưa xác minh:** 9 (Phần 8; mục 8 đã kết luận ở lần kiểm lại BCNF).

---

# PHẦN 2 – Database Audit (Giai đoạn 1)

## 2.1. Tổng quan cấu trúc

- **DBMS:** SQLite, mọi bảng `STRICT`. Một CSDL, không chia schema. Đặt `PRAGMA journal_mode = WAL`, và chế độ này còn sau khi tạo (E2).
- **Quy ước:**
  - Khóa thay thế `id INTEGER PRIMARY KEY`, mã nghiệp vụ `UNIQUE`.
  - Tiền `INTEGER` (đồng), số lượng kho `REAL` làm tròn 3 chữ số.
  - Thời điểm là `TEXT 'YYYY-MM-DD HH:MM:SS'`.
- **9 nhóm bảng:** danh mục 10, nhân viên 16, thực đơn 7, kho 18, bàn và decor 12, gọi món 6, hóa đơn 15, khách hàng thân thiết 11, báo cáo 5.
- **Cơ chế ngoài bảng:**
  - 17 view (giá hiện hành, tồn khả dụng, thẻ kho, doanh thu ngày…).
  - 9 trigger cập nhật cột cache.
  - 59 trigger ràng buộc liên bảng hoặc khóa chứng từ.
  - 49 trigger chặn xóa cứng.
  - 15 cột sinh `STORED`.
- **Dữ liệu mẫu:** 81 bảng có dữ liệu, 19 bảng rỗng: `de_nghi_giam_gia`, `dieu_chuyen_trong_ca`, `dong_dang_ky_ca`, `dong_de_nghi_nhap`, `dong_dot_phat`, `dong_ds_ban_chay`, `dong_hoan`, `dot_phat_voucher`, `ds_ban_chay`, `ghi_chu_bao_cao`, `giao_dich_diem`, `lich_su_hang`, `ma_xac_nhan_sms`, `nhat_ky_thao_tac`, `phieu_dang_ky_ca`, `phieu_de_nghi_nhap`, `phieu_hoan_coc`, `phieu_hoan_tien`, `voucher`.

Danh sách 100 bảng kèm khóa và kết luận BCNF ở Phụ lục A. Cột chi tiết của từng bảng đúng như `schema.sql` dòng 50–1563.

## 2.2. Khóa chính và khóa ứng viên

- Mọi bảng có khóa chính. Không bảng nào có khóa chính NULL hoặc trùng (`integrity_check` đạt).
- Khóa ứng viên khai báo đủ cho mã nghiệp vụ (`ma`, `so_phieu`, `so_hoa_don`…). Các bảng 1–1 cũng có `UNIQUE` đúng:
  - `cham_cong.phan_ca_id`
  - `viec_decor.yeu_cau_decor_id`
  - `yeu_cau_decor.dat_ban_id`
  - `phieu_hoan_coc.phieu_thu_coc_id`
- Khóa ứng viên có điều kiện dùng chỉ mục duy nhất có `WHERE`:
  - một order đang mở mỗi bàn;
  - một hóa đơn còn hiệu lực mỗi phần tách;
  - một voucher trên một hóa đơn còn hiệu lực;
  - mỗi số điện thoại một tài khoản khách.
- **Thiếu** (KT-54), cả 2 đã chạy thử:
  - `lo_hang.dong_nhap_id`: mỗi dòng nhập tạo đúng một lô (thiết kế 7.9), nhưng không có UNIQUE. T29 tạo được 2 lô cho cùng một dòng nhập.
  - `hang_muc_decor (viec_decor_id, thu_tu)`: T30 tạo được 2 hạng mục cùng thứ tự.
- **Thiếu, suy từ thiết kế, chưa chạy:**
  - `giao_dich_kho.dong_nhap_id` và `dong_xuat_id`: mỗi dòng chứng từ sinh đúng một giao dịch.
  - `giao_dich_diem.hoa_don_id` với loại `Tích`: mỗi hóa đơn tích điểm một lần.

## 2.3. Khóa ngoại và quan hệ

- 274 khóa ngoại. Kiểu hai phía tương thích (`INTEGER` → `INTEGER PRIMARY KEY`). Riêng `bao_cao_ngay_pttt.ngay_kd` và `ghi_chu_bao_cao.ngay_kd` là `TEXT` → `TEXT PRIMARY KEY`, đúng kiểu.
- Không khai báo `ON DELETE` hay `ON UPDATE`, nên mặc định là `NO ACTION`. E3 xác nhận xóa danh mục cha còn con bị chặn (`khu_vuc`, `nhom_mon`, `phuong_thuc_tt`, `goi_decor`, `vi_tri`). Như vậy không có nguy cơ xóa dây chuyền.
- **Khóa ngoại phụ thuộc từng kết nối (KT-57).** E1:
  - Kết nối mới có `PRAGMA foreign_keys = 0`.
  - Chèn `ban` với `khu_vuc_id = 999` được nhận khi chưa bật PRAGMA.
  - Bật PRAGMA rồi thì bị chặn.
  - `schema.sql` có dòng `PRAGMA foreign_keys = ON`, nhưng lệnh này chỉ có hiệu lực trong phiên chạy script.
- **Quan hệ lưu hai lần:**
  - `voucher.hoa_don_id` và `hoa_don.voucher_id` là cùng một quan hệ 1–1. T11 cho hai phía lệch nhau (KT-22).
  - `dong_dot_phat (dot, tài khoản, voucher)` lặp `voucher.dot_phat_voucher_id` và `voucher.tai_khoan_khach_id` (T12).
  - `ban_lien_ke` lưu đối xứng hai chiều, nhưng trigger ghép bàn chỉ xét một chiều. T67: B01→B02 ghép được, B02→B01 bị chặn khi chỉ khai báo một chiều (KT-66).
- **Bảng trung gian:** 23 quan hệ n–n có thuộc tính, cùng 5 quan hệ n–n không thuộc tính, đủ khóa. Không phát hiện bảng trung gian bị thiếu.
- **Dữ liệu mồ côi:** `foreign_key_check` không có dòng nào. `nhat_ky_thao_tac (bang, ban_ghi_id)` và `thong_bao (bang_lien_quan, ban_ghi_lien_quan_id)` là tham chiếu đa hình, không có khóa ngoại. Đây là lựa chọn có chủ đích cho nhật ký, ghi nhận ở mức Low (KT-66).

## 2.4. Kiểu dữ liệu và ràng buộc

| Vấn đề | Bằng chứng | Mã |
| --- | --- | --- |
| Ngày, giờ lưu `TEXT` nhưng không CHECK định dạng (trừ `ca_lam_viec` và hai cột `tuan_bat_dau`). So sánh chuỗi sai nếu lệch định dạng | T45: `ngay_kd = '14/11/2026'`, `thoi_diem_het = 'abc'` được nhận | KT-55 |
| `ca_lam_viec`: GLOB `[0-2][0-9]:[0-5][0-9]` nhận `25:30`; `qua_nua_dem = 1` cho ca 08:00–12:00 | T18, T19 | KT-51 |
| `tham_so.kieu = 'so'` nhận `gia_tri = 'abc'` | T46 | KT-55 |
| `dieu_chuyen_trong_ca.vai_cu`, `vai_moi` không có CHECK miền, trong khi `phan_ca.vai_thu_ngan` có | T31 | KT-55 |
| `dong_chot_ca.thu_hoa_don`, `so_he_thong` và `phieu_nhap.tong_tien` không chặn số âm | Đọc schema | KT-55 |
| Số lượng `REAL`: CHECK `luong_dang_giu <= ton_so_sach + 0.0005` có sai số; các trigger đều làm tròn 3 chữ số | Đọc schema | Chấp nhận |
| Tiền `INTEGER` (đồng): không tràn trong phạm vi 2^63 | | Đạt |

## 2.5. Toàn vẹn dữ liệu

**Entity, Domain, Unique.** Đạt ở mức khóa chính. Miền và khóa ứng viên có lỗ hổng như 2.2 và 2.4.

**Ràng buộc nghiệp vụ liên bảng.** Đây là nhóm lỗi nặng nhất. Kết quả các ca thử:

| Nhóm | Ca thử | Kết quả | Mã |
| --- | --- | --- | --- |
| Hóa đơn và tiền | T60 chèn hóa đơn `Đã thanh toán` với tạm tính 999.999, không có khoản nào | **Nhận** | KT-34 |
| | T21, T22, E7 sửa số tiền hoặc chuyển khoản thanh toán sang hóa đơn khác sau khi đã thanh toán | Nhận. Tổng khoản 95.001 ≠ tổng phải trả 195.000 | KT-35 |
| | T23 sửa số tiền hoàn của phiếu hoàn đã duyệt (10.000 → 900.000) | Nhận | KT-35 |
| | T24, T25 sửa phiếu chốt ca và dòng chốt ca đã `Đã nhận` | Nhận | KT-35 |
| | T71, T72 sửa, xóa `bao_cao_ngay_pttt` của ngày đã chốt | Nhận | KT-35 |
| | T20 sửa đơn giá dòng hóa đơn Tạm khác giá lúc gọi | Nhận | KT-05 |
| | T59 sửa thẳng `hoa_don.tam_tinh` của hóa đơn Tạm | Nhận | KT-38 |
| | T33–T37 tiền cọc ≠ 50% phí; phiếu thu cọc ≠ tiền cọc; hoàn cọc gấp 10 lần cọc; dòng hoàn vượt số lượng; tổng hoàn gấp 5 lần tổng trả | Nhận cả 5 | KT-39 |
| | T39 tỷ lệ giảm ghi 5% cho mức giảm 900.000 trên tạm tính 1.050.000, nên lọt qua ngưỡng 20% | Nhận | KT-39 |
| Giá bán | T01 giá trong phiếu `Nháp` thành giá hiện hành (v_gia_hien_hanh trả 1 đồng) | Nhận | KT-37 |
| | T03, T04 sửa giá, thêm dòng giá vào phiếu đã ban hành | Nhận | KT-37 |
| | T02 `gia_ban.hieu_luc_tu` khác hiệu lực của phiếu | Nhận | KT-45 |
| Kho | T07 sửa lô của dòng xuất sang lô của nguyên liệu khác | Nhận | KT-36, KT-47 |
| | T08 sửa đơn giá dòng nhập: `phieu_nhap.tong_tien` lệch −2.100; sổ cái không đổi | Nhận | KT-38 |
| | T47 dòng kiểm kê chụp tồn sổ sách 9.999 tùy ý | Nhận | KT-39 |
| | T48 xuất bán nguyên liệu không có trong định mức của món | Nhận | KT-39 |
| | T57 sửa thẳng `nguyen_lieu.ton_so_sach` | Nhận | KT-38 |
| | T27 `giu_ton.luong_giu` không khớp số lượng × định mức | Nhận | KT-38 |
| | T29 hai lô cho một dòng nhập | Nhận | KT-54 |
| Gọi món | T26 tăng `so_luong_huy` không có `huy_mon` | Nhận | KT-38 |
| | T32 dòng `Đã phục vụ` lùi về `Chờ làm` | Nhận | KT-56 |
| | T40 sửa số lượng hủy món đã duyệt | Nhận | KT-35 |
| Bàn, đặt bàn | T09 đặt bàn loại `Thường` cho phòng VIP P01 | Nhận | KT-42 |
| | T54 đổi đặt phòng VIP có decor sang `Thường` | Nhận | KT-42 |
| | T53 chuyển yêu cầu decor sang đặt bàn thường | Nhận | KT-36 |
| Nhân viên, tài khoản | T05 dòng lịch ngày 20/11 gắn lịch tuần 09/11 | Nhận | KT-46 |
| | T06 sửa dòng lịch thành ca trùng giờ | Nhận | KT-36 |
| | T14 sửa người trực của lượt trực khác chủ dòng lịch | Nhận | KT-44 |
| | T15 đổi máy bếp sang vai trò thu ngân | Nhận | KT-50 |
| | T16, T17 cấp quyền bếp trưởng cho phục vụ; chuyển vai trò sang tài khoản máy | Nhận | KT-36 |
| | T28 nhân viên `Đang làm` có ngày nghỉ việc đã qua | Nhận | KT-56 |
| | T42 sửa giờ chấm công do máy ghi | Nhận | KT-35 |
| | T66 phiếu đổi ca có người nhận khác chủ của ca nhận lại | Nhận | KT-49 |
| Khách hàng thân thiết | T10 đổi khách của hóa đơn Tạm đang áp voucher của khách khác | Nhận | KT-43 |
| | T11–T13 voucher, đợt phát, dòng đợt phát lệch nhau | Nhận | KT-22 |
| | T38 tích điểm cho khách không gắn với hóa đơn | Nhận | KT-39 |
| | T52 lịch sử hạng ghi chính sách chưa hiệu lực ở kỳ xét | Nhận | KT-48 |
| | T58 sửa thẳng `diem_hien_co` | Nhận | KT-38 |
| Thực đơn | T43 sửa lượng định mức đã duyệt | Nhận | KT-35 |
| | T44 sửa thẳng thời gian chuẩn, bỏ qua đề xuất và duyệt | Nhận | KT-36 |
| Ca bị chặn đúng | T62, T63, T64, T65, T69 và E1b, E3, E4 | Chặn | – |

T41 (voucher `Đã dùng` quay lại `Còn hiệu lực`), T50 và T51 không chạy được vì seed không có dữ liệu phù hợp (Phần 8).

**Dữ liệu hiện có.** Các cột cache khớp sổ cái (6 truy vấn đối chiếu không ra dòng lệch). Tuy vậy, seed không khớp kịch bản (KT-59):

- Sổ cái bia Hà Nội ngày 14/11: tồn đầu 240, nhập 120, xuất bán 21, điều chỉnh −2. Tồn sau kiểm kê là **337**, trong khi kịch bản là 172. Đến 15/11 xuất thêm 85, nên tồn 252.
- `dong_kiem_ke` của bia chụp `ton_so_sach = 174`, trong khi sổ cái lúc đếm là 339. Hai dòng kiểm kê hàng có hạn sử dụng (bia, tôm) không ghi lô.
- `bao_cao_ngay` 14/11 ghi 62 hóa đơn và doanh thu thuần 48.650.000. CSDL chỉ có 1 hóa đơn của ngày 14/11, nên `v_doanh_thu_ngay` cho 1.018.000. Báo cáo ghi hoàn tiền 150.000 nhưng `phieu_hoan_tien` rỗng.

## 2.6. Transaction

- **Thiết kế:** mỗi nghiệp vụ mục 7 chạy trong một giao dịch `BEGIN IMMEDIATE … COMMIT`, lỗi thì ROLLBACK. Không có mã ứng dụng nào thực hiện điều này (KT-02 cũ, KT-40).
- **E4:** khi không bọc giao dịch, trigger chặn đổi trạng thái hóa đơn, nhưng khoản thanh toán 100.000 đã ghi trước đó **vẫn còn**. `RAISE(ABORT)` chỉ hoàn tác câu lệnh đang chạy. Toàn vẹn của nghiệp vụ nhiều bước hoàn toàn phụ thuộc ứng dụng.
- **E5–E8:** thanh toán thành công nhưng CSDL không bảo đảm các hậu điều kiện ở mục 7.7:
  - không sinh `giao_dich_kho` `Xuất bán` (0 dòng);
  - order vẫn `Đang mở`;
  - đóng được order với lý do `Thanh toán` khi dòng 8003 (100.000 đồng) chưa vào hóa đơn nào, trái thiết kế 6.3 "khi order đóng thì phải bằng";
  - bàn vẫn `Trống` trong suốt quá trình (E9).
- **Thứ tự ghi:** thiết kế 7.7 ghi "đổi trạng thái trước, thêm khoản thanh toán sau". Thiết kế 1.7 và trigger lại yêu cầu ngược lại (KT-60). Làm theo 7.7 thì thanh toán luôn bị chặn.

## 2.7. Truy vấn, view, chỉ mục

| Hạng mục | Kết quả | Mã |
| --- | --- | --- |
| `v_gia_hien_hanh` | Không nối `phieu_ban_hanh_gia`, nên không lọc `Đã ban hành`. Giá nháp thành giá bán (T01) | KT-37 |
| `v_doanh_thu_ngay` | Đúng công thức QT-BC-01; `luot_khach` chỉ cộng phần tách 1. Đạt | – |
| `v_mon_ban_chay` | Trừ hoàn tiền theo dòng. Không trừ phụ thu phân bổ, đúng QT-BC-02 | – |
| `v_ton_kha_dung`, `v_so_phan_con_ban` | Đúng QT-KH-06, 10 | – |
| `v_the_kho` | Hàm cửa sổ theo `id`, đúng thứ tự ghi sổ | – |
| `v_thoi_gian_ra_mon` | Loại `Đã hủy`, giữ `Hủy sau chế biến` | Đạt |
| SQL injection | Không có mã ứng dụng, không có câu truy vấn ghép chuỗi để kiểm | N/A |
| N+1 | Không có mã ứng dụng | N/A |
| Chỉ mục khóa ngoại | 228/274 khóa ngoại không có chỉ mục bắt đầu bằng cột đó; bỏ qua `tao_boi`, `sua_boi` còn 193. Các truy vấn trong trigger quét toàn bảng (E11): `khoan_thanh_toan` theo hóa đơn, `hoa_don` theo order khi không lọc trạng thái, `giao_dich_diem` theo hóa đơn, `huy_mon` theo dòng order, `dong_nhap` theo phiếu, `lo_hang` theo dòng nhập | KT-58 |
| Chỉ mục dư | Không có chỉ mục trùng cột đầu với khóa chính hay UNIQUE | Đạt |

## 2.8. Đối chiếu thiết kế với schema thật

Script `compare_design.py` so cột ở mục 3 của thiết kế với `PRAGMA table_xinfo`:

- **Bảng và cột:** 99 mục thiết kế khớp 100 bảng. `dong_de_nghi_nhap` nằm chung mục với `phieu_de_nghi_nhap`. Các chênh lệch còn lại đều do thiết kế gộp nhiều cột trong một ô, hoặc đã ghi rõ ở 1.7 (`giao_dich_kho.ton_sau` chuyển sang view). Kết luận: **cột khớp**.
- **Ràng buộc thiết kế 6.3 với trigger thật:**
  - "Hóa đơn `Đã thanh toán` không sửa: `INSTEAD OF UPDATE` chặn mọi cột". Thực tế:
    - trigger không chặn INSERT ở trạng thái cuối (KT-34);
    - trigger bỏ qua `tai_khoan_khach_id`, `so_lan_in`, `phien_ban`. Ngoại lệ này có ghi chú trong schema, chấp nhận.
  - "Không xóa cứng chứng từ": 49 bảng có trigger chặn xóa. **51 bảng không có**, gồm cả bảng lịch sử và chứng từ: `nhat_ky_trang_thai_mon`, `nhat_ky_het_ton`, `lich_su_hang`, `bao_cao_ngay_pttt`, `phieu_dang_ky_ca`, `phieu_de_nghi_nhap`, `danh_sach_dong_quan`, `lich_ca_tuan`, `dot_phat_voucher`, `nguong_hang`, `chinh_sach_diem`, `anh_xac_nhan_decor`… T72–T74 xóa được (KT-35).
  - "Định mức theo hiệu lực, không sửa": không có trigger khóa định mức đã duyệt (T43).
- **Thiết kế không có mục nào nói về chuẩn hóa hay BCNF.** Các cột chép ghi lý do hiệu năng, ví dụ `gia_ban.hieu_luc_tu` "để truy vấn giá hiện hành không cần nối bảng" (dòng 733). Đây là phi chuẩn hóa có chủ đích nhưng chưa được đánh giá là vi phạm BCNF (KT-45, KT-60). *Bản `e4628b1`: thiết kế đã có mục 12 "Chuẩn hóa BCNF", `gia_ban.hieu_luc_tu` đã bỏ.*

---

# PHẦN 3 – BCNF Audit

## 3.1. Quy tắc xác định phụ thuộc hàm

1. **Phụ thuộc khóa:** mỗi khóa chính và UNIQUE có căn cứ nghiệp vụ xác định mọi thuộc tính.
2. **Phụ thuộc nghiệp vụ:** lấy từ quy tắc `QT-*`, cấu trúc bảng tham chiếu (ví dụ một lô thuộc đúng một nguyên liệu vì `lo_hang.nguyen_lieu_id NOT NULL`) và chú thích thiết kế.
3. **Phụ thuộc công thức:** cột sinh `GENERATED ALWAYS AS (f(X))` cho FD X → cột đó.
4. **Không tính là FD:**
   - **Ảnh chụp** của dữ liệu nguồn có thể đổi theo thời gian: `gia_luc_goi`, `han_ra_mon`, `phut_hien_tai`, các cột `voucher` chép từ mẫu (thiết kế dòng 1790), `he_so_quy_doi`, `hoa_don.ban_id`, `ton_so_sach` lúc đếm. Nguồn đổi được nên không có X → Y cố định.
   - **Giá trị tính theo tham số đổi được:**
     - `ngay_kd` từ thời điểm: mốc `tham_so.MOC_NGAY_KD` đổi thì dữ liệu cũ không đổi (thiết kế 1.3);
     - `chan_tu`, `chan_den` theo `GIO_KHUNG_DAT_TRUNG`;
     - `tien_coc` theo `TY_LE_COC_DECOR`;
     - `gio_phai_xong` theo `PHUT_DECOR_XONG_TRUOC`.
   - **Giá trị phụ thuộc ngày hiện tại:** `nhan_vien.trang_thai` theo `ngay_nghi_viec`, `voucher.trang_thai` `Hết hạn`.
   - **Dư thừa liên bảng** (cache, bản sao giữa hai bảng): không vi phạm BCNF của một quan hệ, nhưng được ghi riêng (KT-07, KT-22, KT-38, KT-52).
5. **Thuộc tính có NULL:** FD xét trên các dòng mà vế trái khác NULL.
6. Không suy FD từ dữ liệu mẫu. Ví dụ seed có 3 khu, khu VIP là khu duy nhất có phòng riêng, nhưng không có quy tắc nào nói `loai_xep → la_phong_rieng`, nên không coi là FD.

## 3.2. Bảng kết luận BCNF

Bảng đầy đủ 100 dòng (tập thuộc tính tóm tắt, khóa ứng viên, FD, kết luận) ở **Phụ lục A**. Tổng hợp:

| Kết luận | Số bảng | Bảng |
| --- | ---: | --- |
| **Vi phạm** (FD có căn cứ, vế trái không là siêu khóa) | 16 | `ca_lam_viec`, `tai_khoan`, `luot_truc_may`, `phan_ca`, `phieu_doi_ca`, `gia_ban`, `dong_xuat`, `dong_kiem_ke`, `dong_dieu_chinh`, `giao_dich_kho`, `dat_ban`, `hoa_don`, `dong_hoa_don`, `dong_chot_ca`, `lich_su_hang`, `voucher` |
| **Vi phạm hình thức**: chỉ do cột sinh `STORED`, cột hằng hoặc cột tính có CHECK bảo vệ; không gây bất thường | 8 | `phieu_dang_ky_ca`, `dong_nhap`, `giu_ton`, `dong_order`, `khoan_thanh_toan`, `phieu_hoan_coc`, `phieu_chot_ca`, `bao_cao_ngay` |
| **Chưa đủ căn cứ** | 1 | `dong_ds_ban_chay`: chưa rõ `hang_trong_nhom` khác `thu_hang` thế nào |
| **Đạt** | 75 | Còn lại |

**Kết luận toàn bộ database bản `5de8065`: CÒN BẢNG VI PHẠM BCNF.** Không đạt yêu cầu bắt buộc. *Bản `e4628b1` sau chuẩn hóa: đạt, xem 3.5.*

## 3.3. Phân tích các bảng vi phạm

Ký hiệu: `R` là quan hệ, `F` là tập FD không tầm thường đã nêu, `X⁺` là bao đóng của X theo F. Thuộc tính không nêu được gom thành "…".

### V1. `gia_ban` (KT-45)

- **R** = {id, phieu_ban_hanh_gia_id (P), mon_id (M), gia (G), hieu_luc_tu (H)}
- **F** = {id → P M G H; M H → id; P → H}
  - Căn cứ M H → id: `UNIQUE (mon_id, hieu_luc_tu)`.
  - Căn cứ P → H: thiết kế dòng 733 "Chép từ phiếu".
- **Bao đóng:**
  - {P}⁺ = {P, H}. Không chứa id, M, G, nên P **không là siêu khóa**.
  - {P, M}⁺ = {P, M, H} → (M H → id) → {P, M, H, id, G}. Như vậy {P, M} là khóa ứng viên ẩn, chưa khai báo.
- **Khóa ứng viên:** {id}, {M, H}, {P, M}.
- **Vi phạm:** P → H.
- **Bất thường:**
  - Cập nhật: đổi giờ hiệu lực của phiếu phải sửa mọi dòng giá; sót một dòng là lệch (T02).
  - Chèn: dòng mới ghi được H khác phiếu.
  - Xóa: không phát sinh (có trigger chặn xóa).
- **Phân rã:**
  - R1 = `gia_ban`(id, P, M, G), khóa {id}, {P, M}; FK P → `phieu_ban_hanh_gia`.
  - R2 = `phieu_ban_hanh_gia`(id, …, H), đã có sẵn.
- **Lossless:** R1 ∩ R2 = {P}, là khóa của R2. Đạt.
- **Bảo toàn phụ thuộc:**
  - M H → id nằm vắt qua R1 và R2, nên mất.
  - Khôi phục bằng `UNIQUE (hieu_luc_tu)` trên R2 (mỗi thời điểm một phiếu, cần nhóm chốt). Khi đó H → P (ở R2) và P M → id (ở R1) suy ra M H → id. Bảo toàn.
- **Sửa kèm:** `v_gia_hien_hanh` nối R2 và lọc `trang_thai = 'Đã ban hành'` (KT-37).

### V2. `phan_ca` (KT-46)

- **R** = {id, lich_ca_tuan_id (L), nhan_vien_id, ngay (N), ca_lam_viec_id, vi_tri_id, vai_thu_ngan, khu_vuc_id, trang_thai}
- **F** = {id → mọi thuộc tính; N → L}
  - Căn cứ: `lich_ca_tuan.tuan_bat_dau UNIQUE`, mỗi tuần một lịch; một ngày thuộc đúng một tuần.
  - (nhan_vien_id, N, ca) chỉ duy nhất khi `trang_thai = 'Hiệu lực'`, nên không là FD toàn cục.
- **Bao đóng:** {N}⁺ = {N, L}. Không là siêu khóa.
- **Khóa ứng viên:** {id}.
- **Vi phạm:** N → L. T05 ghi được ngày 20/11 vào lịch tuần 09/11.
- **Bất thường:**
  - Dòng lịch nằm ngoài tuần, nên duyệt lịch tuần sai phạm vi.
  - Lịch tuần chưa tạo thì không thêm được dòng của ngày đó (chèn).
- **Phân rã:**
  - R1 = `phan_ca`(id, nhan_vien_id, N, …), bỏ L.
  - R2 = `ngay_lich_ca`(N PK, L FK).
- **Lossless:** R1 ∩ R2 = {N}, là khóa của R2. Đạt.
- **Bảo toàn:** N → L nằm trọn trong R2. Ràng buộc "N thuộc tuần của L" là ràng buộc trong R2 với `lich_ca_tuan`, cài bằng trigger như `trg_dong_dang_ky_ca_them`.

### V3. `dat_ban` (KT-42)

- **R** = {id, so_phieu, loai, kenh, loai_ban (LB), tai_khoan_khach_id, ten_khach, sdt_khach, so_khach, khu_vuc_mong_muon_id (KV), goi_decor_mong_muon_id, gio_hen, ban_id (B), chan_tu, chan_den, trang_thai, …}
- **F** = {id → …; so_phieu → id; B → LB; KV → LB}
  - Căn cứ: QT-BG-01, loại bàn do khu quyết định (`ban.khu_vuc_id` → `khu_vuc.loai_xep`). Bàn đặt trước dùng vào ngày hẹn, nên không có lý do chụp loại bàn.
- **Bao đóng:** {B}⁺ = {B, LB}, {KV}⁺ = {KV, LB}. Không là siêu khóa.
- **Vi phạm:** B → LB, KV → LB.
- **Bất thường:**
  - T09: phòng VIP P01 ghi là đặt bàn `Thường`. Quyền xếp phụ thuộc loại bàn (QT-BG-01), nên thu ngân có thể nhận đặt phòng VIP.
  - T54: đổi `loai_ban` của đặt phòng có decor sang `Thường`. CHECK `goi_decor_mong_muon_id` cũng không bắt được vì cột đó NULL.
- **Phân rã:**
  - R1 = `dat_ban` bỏ LB.
  - R2 = `dat_ban_loai_yeu_cau`(dat_ban_id PK, LB), chỉ cho yêu cầu chưa có bàn và chưa có khu.
  - Loại bàn hiệu lực = loại khu của `ban_id`, nếu không có thì của `khu_vuc_mong_muon_id`, nếu không có thì `R2.LB`. Tính trong view.
- **Lossless:** R1 ∩ R2 = {dat_ban_id}, là khóa. Đạt.
- **Bảo toàn:** B → LB và KV → LB chuyển về `ban`, `khu_vuc` (đã có). Ràng buộc "bàn được xếp đúng loại khách yêu cầu" là ràng buộc liên bảng, cần trigger khi gán `ban_id`.

### V4. `hoa_don` (KT-43)

- **R** = {id, so_hoa_don, don_goi_mon_id, thu_tu_tach, …, loai_uu_dai (LU), chuong_trinh_giam_gia_id (C), voucher_id (V), tai_khoan_khach_id (K), …}
- **F** = {id → …; so_hoa_don → id; V → K; C V → LU}
  - V → K: voucher thuộc đúng một khách (`voucher.tai_khoan_khach_id NOT NULL`, QT-KQ-02).
  - C V → LU: CHECK `ck_hoa_don_mot_uu_dai` cho mỗi tổ hợp NULL/không NULL của (C, V) đúng một LU.
- **Bao đóng:**
  - {V}⁺ = {V, K}. Không là siêu khóa: hóa đơn bị hủy giữ `voucher_id`, nên một voucher xuất hiện ở nhiều dòng.
  - {C, V}⁺ = {C, V, LU, K}. Không là siêu khóa.
- **Vi phạm:** V → K (bất thường thật), C V → LU (CHECK bảo vệ, hình thức).
- **Bất thường:** T10, hóa đơn Tạm áp voucher của khách 9001 rồi đổi `tai_khoan_khach_id` sang 9002, được nhận. Trigger `trg_hoa_don_voucher_sua` chỉ chạy khi `voucher_id` đổi.
- **Phân rã:**
  - R1 = `hoa_don` bỏ V và LU.
  - R2 = `hoa_don_voucher`(hoa_don_id PK, V). R2 cũng thay `voucher.hoa_don_id` (KT-22).
  - LU tính trong view từ sự có mặt của C hoặc dòng R2.
- **Lossless:** giao là hoa_don_id, khóa của R2. Đạt.
- **Bảo toàn:** V → K mất, vì K ở R1 còn V ở R2. Cài trigger trên R2 (INSERT, UPDATE) và trên `hoa_don` (UPDATE OF `tai_khoan_khach_id`).

### V5. `dong_hoa_don` (KT-05, mã cũ, nay xác nhận trên schema thật)

- **R** = {id, hoa_don_id (HD), dong_order_id (D), so_luong (SL), don_gia (DG), thanh_tien (TT), thuoc_dien_giam, giam_gia_phan_bo, phu_thu_phan_bo}
- **F** = {id → …; HD D → id; D → DG; SL DG → TT}
  - D → DG: `trg_dhd_them` buộc DG = `dong_order.gia_luc_goi`, mà `gia_luc_goi` bị khóa không sửa.
- **Bao đóng:** {D}⁺ = {D, DG}. {SL, DG}⁺ = {SL, DG, TT}. Không là siêu khóa.
- **Vi phạm:** D → DG (một dòng order chia nhiều hóa đơn tách và hóa đơn hủy), SL DG → TT (cột sinh).
- **Bất thường:** T20, UPDATE `don_gia = 1` trên hóa đơn Tạm được nhận. Trigger kiểm giá chỉ có ở INSERT.
- **Phân rã:** bỏ DG và TT. Đơn giá lấy từ `dong_order.gia_luc_goi`, thành tiền tính trong view.
- **Lossless:** D là khóa của `dong_order`. Đạt.
- **Bảo toàn:** D → `gia_luc_goi` nằm trong `dong_order`. Đạt. Trigger tạm tính đổi sang nối `dong_order`.

### V6. `luot_truc_may` (KT-44)

- **R** = {id, thiet_bi_id, nhan_vien_id (NV), phan_ca_id (PC), danh_sach_dong_quan_id (DS), gio_nhan, gio_giao}
- **F** = {id → …; PC → NV}. Căn cứ: dòng lịch thuộc đúng một nhân viên (`phan_ca.nhan_vien_id NOT NULL`).
- **Bao đóng:** {PC}⁺ = {PC, NV}. Một dòng lịch có nhiều lượt trực, nên không là siêu khóa.
- **Vi phạm:** PC → NV.
- **Bất thường:** T14, đổi NV của lượt trực sang người khác chủ dòng lịch, được nhận. Mọi chứng từ ghi theo người trực (QT-NV-07, NFR-03), nên truy vết sai người.
- **Phân rã:**
  - R1 = `luot_truc_may`(id, thiet_bi_id, gio_nhan, gio_giao).
  - R2 = `luot_truc_theo_ca`(luot_id PK, PC).
  - R3 = `luot_truc_dong_quan`(luot_id PK, DS, NV).
- **Lossless:** các phép nối qua luot_id, là khóa của R2 và R3. Đạt.
- **Bảo toàn:** PC → NV nằm ở `phan_ca`. Ràng buộc "đúng một trong R2, R3" cần trigger. Chỉ mục duy nhất "mỗi thiết bị một lượt mở" giữ ở R1.

### V7. Nhóm kho: `dong_xuat`, `dong_kiem_ke`, `dong_dieu_chinh`, `giao_dich_kho` (KT-47)

- **FD chung:** lo_hang_id (LO) → nguyen_lieu_id (NL). Căn cứ: `lo_hang.nguyen_lieu_id NOT NULL`, lô thuộc đúng một nguyên liệu (QT-KH-07). Cả 4 bảng có khóa {id}, và {LO}⁺ = {LO, NL}, nên vi phạm.
- **`dong_dieu_chinh` thêm:**
  - dong_nhap_id → NL (và LO qua `lo_hang.dong_nhap_id`);
  - dong_xuat_id → NL, LO;
  - {so_luong_truoc, so_luong_sau, dong_xuat_id} → thay_doi_ton (do `trg_dong_dieu_chinh_them` buộc).
- **Cột sinh:**
  - `dong_xuat.gia_tri`: {so_luong, gia_von} → gia_tri;
  - `dong_kiem_ke.chenh_lech`: {so_thuc_te, ton_so_sach, luong_da_ra_mon} → chenh_lech;
  - `giao_dich_kho.gia_tri`.
- **Bất thường:**
  - T07 đổi lô của dòng xuất sang lô của nguyên liệu khác. Trigger kiểm lô chỉ ở INSERT.
  - Nếu sửa được dòng gốc thì dòng điều chỉnh lệch nguyên liệu với dòng gốc.
- **Phân rã, phương án A (giữ cấu trúc, đạt BCNF):** NL chỉ ghi khi LO là NULL, có CHECK `(LO IS NULL) <> (NL IS NULL)`. Nguyên liệu hiệu lực = `coalesce(NL, lo_hang.nguyen_lieu_id)`, tính trong view.
  - Không còn dòng nào có cả LO và NL, nên FD LO → NL chỉ còn ở `lo_hang`.
  - Lossless: nối với `lo_hang` theo LO, LO là khóa của `lo_hang`.
  - Bảo toàn: đạt.
  - Đánh đổi: thẻ kho theo nguyên liệu (`ix_gdk_the_kho`) phải nối `lo_hang` (NFR-06).
- **Phương án B:** mỗi nguyên liệu không theo lô có một lô mặc định. Bảng chi tiết chỉ còn LO, bỏ hẳn NL.
- **`dong_dieu_chinh`:** tách theo loại. Bảng cha (id, phiếu, số trước, số sau, lý do) và ba bảng con: sửa nhập (dong_nhap_id), sửa xuất (dong_xuat_id), kiểm kê (LO hoặc NL). `thay_doi_ton` tính trong view.

### V8. `lich_su_hang` (KT-48)

- **R** = {id, tai_khoan_khach_id (K), ky_xet (KX), chinh_sach_diem_id (CS), chi_tieu_12_thang, hang_cu_id, hang_moi_id}
- **F** = {id → …; K KX → id; KX → CS}. Căn cứ: "chính sách có hiệu lực ở kỳ xét", tức chính sách có `hieu_luc_tu` lớn nhất ≤ ngày xét (thiết kế mục 8).
- **Bao đóng:** {KX}⁺ = {KX, CS}. Không là siêu khóa.
- **Vi phạm:** KX → CS. T52 ghi được chính sách hiệu lực năm 2030 cho kỳ 2026-10.
- **Bất thường:** hai khách cùng kỳ có thể ghi hai chính sách khác nhau, nên báo cáo hạng sai ngưỡng.
- **Phân rã:**
  - R1 = `lich_su_hang` bỏ CS.
  - R2 = `ky_xet_hang`(KX PK, CS, thoi_diem_chay).
- **Lossless:** giao là KX, khóa của R2. Đạt.
- **Bảo toàn:** đạt.

### V9. `phieu_doi_ca` (KT-49)

- **R** = {id, so_phieu, phan_ca_xin_id, nguoi_nhan_id (NN), phan_ca_nhan_id (PCN), ly_do, trang_thai, …}
- **F** = {id → …; so_phieu → id; PCN → NN}. Căn cứ: ca nhận lại là ca của người nhận (QT-NV-05).
- **Bao đóng:** {PCN}⁺ = {PCN, NN}. Phiếu bị từ chối rồi lập lại dùng lại cùng ca, nên không là siêu khóa.
- **Vi phạm:** PCN → NN. T66 ghi người nhận là nhân viên 13 cho ca của nhân viên 3.
- **Phân rã:**
  - R1 = phiếu bỏ PCN.
  - R2 = `phieu_doi_ca_ca_nhan_lai`(phieu_id PK, PCN).
- **Lossless:** đạt.
- **Bảo toàn:** NN ở R1 phải bằng chủ của PCN. Đây là ràng buộc liên bảng, mất khi phân rã; cần trigger.

### V10. `tai_khoan` (KT-50)

- **R** = {id, loai (LO), nhan_vien_id, ten_dang_nhap, mat_khau_bam, ma_pin_bam, loai_may (LM), vai_tro_id (VT), phut_tu_khoa, trang_thai, …}
- **F** = {id → …; ten_dang_nhap → id; nhan_vien_id → id; LM → VT; LM → LO}
  - LM → VT: `trg_tai_khoan_may` ánh xạ cố định Thu ngân→THU_NGAN, Phục vụ→PHUC_VU, Bếp và Quầy bar→BEP_BAR, Kho→KHO.
  - LM → LO: theo CHECK.
- **Bao đóng:** {LM}⁺ = {LM, VT, LO}. Không là siêu khóa: Bếp và Quầy bar cùng vai trò, và một loại máy có thể có nhiều tài khoản.
- **Vi phạm:** LM → VT (bất thường thật, T15), LM → LO (CHECK bảo vệ).
- **Phân rã:**
  - Bảng tra `loai_may`(LM PK, VT).
  - Tách kiểu con: `tai_khoan`(id, ten_dang_nhap, mat_khau_bam, trang_thai, …), `tk_ca_nhan`(tk_id PK, nhan_vien_id UQ, ma_pin_bam), `tk_may`(tk_id PK, LM FK, phut_tu_khoa).
  - Bỏ LO, vì kiểu suy từ việc dòng nằm ở bảng con nào.
- **Lossless:** đạt (khóa tk_id).
- **Bảo toàn:** LM → VT nằm ở `loai_may`. "Đúng một bảng con" cần trigger.

### V11. `ca_lam_viec` (KT-51)

- **F** chứa {gio_bat_dau, gio_ket_thuc} → qua_nua_dem. Căn cứ: ca qua nửa đêm khi và chỉ khi giờ kết thúc ≤ giờ bắt đầu.
- **Vi phạm:** vế trái không là siêu khóa (hai ca A và A' cùng giờ vẫn hợp lệ).
- **Bất thường:** T19, ca 08:00–12:00 ghi `qua_nua_dem = 1`. Khi đó `v_phan_ca_khung_gio` tính kết thúc là 12:00 hôm sau, nên kiểm trùng ca (`trg_phan_ca_them`) sai.
- **Sửa:** đổi thành cột sinh `VIRTUAL` hoặc bỏ cột và tính trong view. Sửa luôn GLOB giờ (T18).

### V12. `dong_chot_ca` (KT-52)

- **F** chứa {thu_hoa_don, hoan_tien, thu_coc, hoan_coc} → so_he_thong với dòng không phải tiền mặt. Dòng tiền mặt còn cộng `phieu_chot_ca.tien_dau_ca`, ở bảng khác.
- **Vi phạm:** vế trái không là siêu khóa, và không có CHECK.
- **Bất thường:** T25 sửa được số liệu sau khi phiếu chốt đã nhận.
- **Dư thừa liên bảng:** `phieu_chot_ca.tien_mat_he_thong` và `tien_mat_thuc_te` lặp dòng tiền mặt của `dong_chot_ca`.
- **Sửa:**
  - Thêm cột `tien_dau_ca` vào dòng (0 với phương thức khác tiền mặt).
  - `so_he_thong` thành cột sinh `VIRTUAL`.
  - Bỏ hai cột lặp ở đầu phiếu, đọc từ dòng tiền mặt.

### V13. `voucher` (KT-22, mã cũ, nay xác nhận)

- **F** chứa dot_phat_voucher_id → mau_voucher_id. Căn cứ: đợt phát có đúng một mẫu (`dot_phat_voucher.mau_voucher_id NOT NULL`).
- **Bao đóng:** {dot}⁺ = {dot, mau, nguon}. Không là siêu khóa.
- **Vi phạm:** T13 tạo voucher thuộc đợt phát mẫu A nhưng ghi mẫu B.
- **Dư thừa liên bảng:**
  - `dong_dot_phat` lặp đợt và khách của voucher (T12).
  - `voucher.hoa_don_id` lặp `hoa_don.voucher_id` (T11).
  - `tien_giam_thuc_te` lặp `hoa_don.tien_giam_uu_dai`.
- **Phân rã:**
  - Bỏ `voucher.dot_phat_voucher_id`, vì quan hệ đã có ở `dong_dot_phat.voucher_id UNIQUE`.
  - Bỏ `dong_dot_phat.tai_khoan_khach_id`, khóa đổi thành (dot, voucher_id).
  - Bỏ `voucher.hoa_don_id` và `tien_giam_thuc_te`, dùng R2 của V4.
- **Lossless:** mọi phép nối đi qua khóa. Đạt.
- **Bảo toàn:** "voucher của đợt dùng đúng mẫu của đợt" và "mỗi khách một voucher mỗi đợt" thành ràng buộc liên bảng, cần trigger.

### V14. Vi phạm hình thức (KT-53, Low)

- **15 cột sinh `STORED`** trong 12 bảng, mỗi cột cho một FD từ thuộc tính không khóa:

  | Bảng | Cột |
  | --- | --- |
  | `phieu_dang_ky_ca` | `dung_han` |
  | `dong_nhap` | `so_luong_nhap`, `so_luong_kho`, `thanh_tien` |
  | `dong_xuat` | `gia_tri` |
  | `dong_kiem_ke` | `chenh_lech` |
  | `giu_ton` | `luong_con_giu` |
  | `giao_dich_kho` | `gia_tri` |
  | `dong_order` | `so_luong_tinh` |
  | `hoa_don` | `tong_cong`, `tong_phai_tra` |
  | `dong_hoa_don` | `thanh_tien` |
  | `khoan_thanh_toan` | `tien_thua` |
  | `phieu_chot_ca` | `chenh_lech` |
  | `dong_chot_ca` | `chenh_lech` |

  SQLite tự tính nên không có bất thường cập nhật. Muốn đạt BCNF chặt thì đổi sang `VIRTUAL` (không lưu, tương đương thuộc tính của view) hoặc chuyển vào view.
- **`bao_cao_ngay.doanh_thu_thuan`:** FD từ 6 chỉ tiêu. Có CHECK nên không lệch được. Sửa: cột sinh `VIRTUAL`.
- **`hoa_don.loai_uu_dai`:** xem V4.
- **`phieu_hoan_coc.du_dieu_kien_hoan`:** CHECK `= 1` nên là hằng, tức FD ∅ → cột. Bỏ cột.
- **`tai_khoan.loai`:** xem V10.

## 3.4. Tổng hợp phân rã

| Vi phạm | Quan hệ mới hoặc thay đổi | Lossless | Bảo toàn phụ thuộc | Phụ thuộc phải giữ bằng trigger |
| --- | --- | --- | --- | --- |
| V1 `gia_ban` | Bỏ `hieu_luc_tu`; UNIQUE `phieu_ban_hanh_gia.hieu_luc_tu` | Đạt | Đạt, nếu nhóm chốt UNIQUE | – |
| V2 `phan_ca` | `ngay_lich_ca` | Đạt | Đạt | ngày thuộc tuần của lịch |
| V3 `dat_ban` | `dat_ban_loai_yeu_cau` | Đạt | Đạt | bàn xếp đúng loại yêu cầu |
| V4 `hoa_don` | `hoa_don_voucher`, bỏ `loai_uu_dai` | Đạt | **Không**: voucher → khách | trigger hai phía |
| V5 `dong_hoa_don` | Bỏ `don_gia`, `thanh_tien` | Đạt | Đạt | – |
| V6 `luot_truc_may` | Tách 3 bảng | Đạt | Đạt | đúng một căn cứ trực |
| V7 Kho | NL loại trừ LO; tách kiểu dòng điều chỉnh | Đạt | Đạt | – |
| V8 `lich_su_hang` | `ky_xet_hang` | Đạt | Đạt | – |
| V9 `phieu_doi_ca` | Tách ca nhận lại | Đạt | **Không**: ca nhận → người nhận | trigger |
| V10 `tai_khoan` | `loai_may`, kiểu con | Đạt | Đạt | đúng một kiểu con |
| V11 `ca_lam_viec` | Cột `VIRTUAL` | – | Đạt | – |
| V12 `dong_chot_ca` | Cột `VIRTUAL`, bỏ cột lặp ở đầu phiếu | Đạt | Đạt | – |
| V13 `voucher` | Bỏ 4 cột lặp | Đạt | **Không**: đợt → mẫu, một voucher mỗi khách mỗi đợt | trigger |

**Ở bản `5de8065`, phân rã chưa được thực hiện, nên schema thật chưa đạt BCNF.** Phần lớn vi phạm vẫn có trigger bảo vệ ở INSERT. Lỗi thực tế đến từ UPDATE (KT-36), nên nếu nhóm quyết định giữ phi chuẩn hóa vì hiệu năng thì phải:

- ghi rõ trong thiết kế là *không đạt BCNF có chủ đích*;
- bổ sung trigger `BEFORE UPDATE` tương ứng.

Nhóm đã chọn phân rã. Cách làm thực tế khác đề xuất ở vài bảng (V3, V6, V9, V10, V12, V13), xem 3.5.

## 3.5. Kiểm lại sau chuẩn hóa (bản `e4628b1`)

### 3.5.1. Cách kiểm

1. Tạo CSDL mới từ `schema.sql`, `seed.sql` của commit `e4628b1`: 101 bảng, 34 view, 123 trigger, không còn cột sinh. `integrity_check` ok, `foreign_key_check` không lỗi.
2. Rà lại từng bảng của V1–V14 và các bảng "hình thức", "chưa đủ căn cứ" ở 3.2 theo đúng quy tắc 3.1: liệt kê FD còn lại, xác định vế trái có là siêu khóa không.
3. Chạy [`run_bcnf_tests.py`](phu-luc-kiem-toan-csdl/run_bcnf_tests.py): 33 ca ghi dữ liệu (mỗi ca trên một bản sao trong bộ nhớ, bật khóa ngoại) và 6 truy vấn kiểm số liệu. Ca "chặn" lỗi vì "no such column" nghĩa là cột gây vi phạm đã bị bỏ, bất thường không còn ghi được. Ca "nhận" kiểm thao tác hợp lệ không bị chặn nhầm. Kết quả: [ket-qua-ca-thu-bcnf.txt](phu-luc-kiem-toan-csdl/ket-qua-ca-thu-bcnf.txt), **39/39 đạt**.

### 3.5.2. Kết quả từng vi phạm

| Vi phạm | Mã | Cách sửa trong schema | Phụ thuộc còn lại | Ca thử | KL |
| --- | --- | --- | --- | --- | --- |
| V1 `gia_ban` | KT-45 | Bỏ `hieu_luc_tu`; UNIQUE (`phieu_ban_hanh_gia_id`, `mon_id`); `phieu_ban_hanh_gia.hieu_luc_tu` UNIQUE | P M → id ở R1; H → P ở phiếu, nên M H → id vẫn suy được | B01a, B01b | Đ |
| V2 `phan_ca` | KT-46 | Bỏ `lich_ca_tuan_id`; lịch tuần suy từ ngày (`v_phan_ca`); trigger buộc tuần đã lập lịch | Không còn N → L | B02, B02b | Đ |
| V3 `dat_ban` | KT-42 | `loai_ban` đổi thành `loai_ban_yeu_cau`, chỉ ghi khi chưa có bàn và chưa có khu (CHECK). Loại hiệu lực tính ở `v_dat_ban`. Trigger: bàn cùng loại với khu; không đổi loại khi xếp, đổi bàn, đổi khu; gói decor chỉ cho VIP. Không cần bảng `dat_ban_loai_yeu_cau` như đề xuất | B → LB, KV → LB chỉ còn ở `ban`, `khu_vuc` | B03a … B03h | Đ |
| V4 `hoa_don` | KT-43 | Bỏ `voucher_id` (liên kết một chiều ở `voucher.hoa_don_id` UNIQUE) và `loai_uu_dai` (tính ở `v_hoa_don`). Trigger giữ V → K: đổi khách của hóa đơn đang áp voucher bị chặn; voucher không áp cùng chương trình, giảm ngoài chương trình | `voucher.hoa_don_id` là khóa ứng viên của `voucher` | B04a … B04e | Đ |
| V5 `dong_hoa_don` | KT-05 | Bỏ `don_gia`, `thanh_tien`; `v_dong_hoa_don` lấy giá lúc gọi | – | B05 | Đ |
| V6 `luot_truc_may` | KT-44 | Bỏ `phan_ca_id`, `danh_sach_dong_quan_id`, thay bằng `can_cu`; dòng lịch suy từ người và ngày. Không tách 3 bảng như đề xuất | Không còn PC → NV | B06 | Đ |
| V7 kho | KT-47 | Lô dùng khóa tự nhiên (`nguyen_lieu_id`, `ma_lo`); các bảng tham chiếu lô bằng khóa ngoại kép thay cho `lo_hang_id`; `dong_dieu_chinh` bỏ NL, LO, `thay_doi_ton`; nguồn của `giao_dich_kho` UNIQUE | NL là một phần khóa ngoại kép, không còn LO → NL | B07 | Đ |
| V8 `lich_su_hang` | KT-48 | Bỏ `chinh_sach_diem_id`; `v_lich_su_hang` tìm theo `ky_xet` | – | B08 | Đ |
| V9 `phieu_doi_ca` | KT-49 | `phan_ca_nhan_id` và `nguoi_nhan_id` loại trừ nhau (CHECK): đổi qua lại thì ghi ca, nhận không đổi lại thì ghi người | Không dòng nào có cả PCN và NN | B09 | Đ |
| V10 `tai_khoan` | KT-50 | `loai_may` UNIQUE (mỗi loại máy một tài khoản, nhiều thiết bị dùng chung qua `thiet_bi`), nên là khóa ứng viên. `loai` suy từ `nhan_vien_id`, `loai_may`, đều UNIQUE | LM → VT, LO có vế trái là khóa | B10 | Đ |
| V11 `ca_lam_viec` | KT-51 | Bỏ `qua_nua_dem`, tính ở `v_ca_lam_viec` | – | B11 | Đ (GLOB giờ còn lỗi T18, không thuộc BCNF) |
| V12 `dong_chot_ca`, `phieu_chot_ca` | KT-52 | Bỏ `so_he_thong` (tính ở `v_dong_chot_ca`, tiền mặt cộng tiền đầu ca của phiếu) và `tien_mat_he_thong`, `tien_mat_thuc_te` ở đầu phiếu (đọc từ dòng tiền mặt qua `v_phieu_chot_ca`). Không thêm `tien_dau_ca` vào dòng như đề xuất, vì cột đó phụ thuộc riêng `phieu_chot_ca_id` (một phần khóa) và tạo vi phạm mới. CHECK "lệch thì có lý do" thành 3 trigger | – | B12a … B12e, S5 | Đ |
| V13 `voucher` | KT-22 | Bỏ `voucher.dot_phat_voucher_id`; đợt ghi ở `dong_dot_phat.voucher_id` UNIQUE; `hoa_don.voucher_id` đã bỏ nên `voucher.hoa_don_id` không còn lặp | `dong_dot_phat.voucher_id → tai_khoan_khach_id`: vế trái UNIQUE. Khớp với chủ voucher là ràng buộc liên bảng (trigger ở INSERT, UPDATE thuộc KT-36) | B13 | Đ |
| V14 hình thức | KT-53 | Bỏ 15 cột `STORED` và `bao_cao_ngay.doanh_thu_thuan`, tính ở các view `v_<bảng>` (`v_dong_nhap`, `v_hoa_don`, `v_bao_cao_ngay`…); bỏ cột hằng `phieu_hoan_coc.du_dieu_kien_hoan`, thay bằng trigger kiểm mốc `GIO_HUY_HOAN_COC` | – | B14a … B14c, S1 | Đ |
| `dong_ds_ban_chay` (chưa đủ căn cứ) | KT-64 | Không đổi cấu trúc, ghi rõ nghĩa cột. QT-BC-06 xếp món ăn, đồ uống riêng: `thu_hang` là hạng trong danh sách của `loai_nhom` (UNIQUE cùng `ngay_kd`, `loai_nhom`, nên là khóa ứng viên). `hang_trong_nhom` là hạng trong nhóm thực đơn (`nhom_mon`), tính trên mọi món của nhóm kể cả món không vào danh sách, nên không suy được từ các dòng của bảng | Chỉ phụ thuộc khóa | – | Đ |

Số liệu kịch bản không đổi (S2–S6): hóa đơn B05 1.018.000, P02 4.927.000, loại ưu đãi B05 `Chương trình`, ca B tiền mặt 19.700.000 / 19.680.000 / −20.000, loại bàn của 3 đặt bàn mẫu đúng.

### 3.5.3. Bảo toàn phụ thuộc

Ba phân rã ở 3.4 không bảo toàn phụ thuộc, và bản mới giữ chúng bằng trigger như đề xuất:

| Phụ thuộc bị tách | Trigger | Ca thử |
| --- | --- | --- |
| Voucher → khách (V4) | `trg_voucher_gan_hoa_don`, `trg_hoa_don_doi_khach_voucher` | B04a, B04b |
| Ca nhận lại → người nhận (V9) | Không cần: hai cột loại trừ nhau, người nhận suy từ ca | B09 |
| Đợt → mẫu, một voucher mỗi khách mỗi đợt (V13) | `trg_dong_dot_phat_them`; khóa chính (`dot_phat_voucher_id`, `tai_khoan_khach_id`) | – |

Thêm hai phụ thuộc phải giữ bằng trigger do cách sửa mới: loại bàn của đặt bàn (`trg_dat_ban_loai_them`, `trg_dat_ban_loai_sua`) và "tiền mặt lệch thì có lý do" (`trg_chot_ca_ly_do_them`, `_sua`, `_phieu`).

### 3.5.4. Điểm còn để nhóm chốt

**Cột phân loại kiểu con.** `giao_dich_kho.loai`, `phieu_xuat.loai`, `phieu_dieu_chinh.loai` không suy được từ các cột còn lại, vì cùng một mẫu cột nguồn ứng với nhiều loại (dòng xuất sinh `Xuất hủy`, `Trả NCC` hoặc `Xuất decor`). Nhưng vài cột nguồn không UNIQUE kéo theo đúng một loại, ví dụ `giao_dich_kho.dong_hoa_don_id → 'Xuất bán'`, `phieu_xuat.nha_cung_cap_id → 'Trả nhà cung cấp'`. Báo cáo này (Phụ lục A) xếp các bảng đó là Đ: đây là ràng buộc kiểu con có CHECK bảo vệ, không gây bất thường. Nếu nhóm muốn BCNF chặt theo quy tắc 5 ở 3.1 (FD xét trên dòng có vế trái khác NULL) thì phải tách mỗi kiểu con thành bảng riêng, và thẻ kho phải hợp nhiều bảng (NFR-06). Thiết kế ghi điểm này ở mục 11 vấn đề 20.

**Kết luận bản `e4628b1`: ĐẠT BCNF** theo tiêu chí của Phần 3.1, với điểm trên để nhóm chốt.

---

# PHẦN 4 – BFD – UI – Database Audit (Giai đoạn 2)

**Tiêu chí (sửa ngày 12/12/2026 theo yêu cầu của nhóm).** Giao diện và CSDL **không cần nối dữ liệu với nhau**: backend chỉ nối với CSDL, chưa nối giao diện. Giai đoạn 2 vì vậy chỉ kiểm **đồng bộ chức năng**: mỗi thao tác, trạng thái và dữ liệu nhập trên màn của một lá BFD phải có chỗ lưu và trạng thái tương ứng trong CSDL, và ngược lại. Các điểm sau **không còn tính là lỗi đồng bộ**:

- màn viết cứng dữ liệu, không gọi API;
- dữ liệu giả lập (`frontend/src/api/mock`) khác seed về số chỗ, liền kề, mã khu, tên người;
- mã trạng thái kỹ thuật khác nhau (`phuc-vu` với `Đang phục vụ`);
- cách lớp API giả lập truyền tham số.

**Cách kiểm lần này**

1. Trích từ 78 màn: trường nhập (`extract_ui.py`), nút thao tác và nhãn trạng thái (`extract_actions.py`).
2. Trích miền giá trị của 79 cột trạng thái, loại, nguồn trong CSDL (`CHECK … IN (…)`, `enums.py`).
3. Với từng lá: mỗi nút ghi phải ứng với một chuyển trạng thái hoặc một bản ghi CSDL lưu được; mỗi nhãn trạng thái phải có giá trị CSDL tương ứng hoặc suy ra được từ cột khác; mỗi trường nhập phải có cột. Đọc tay mọi màn có nút "Lưu nháp", "Trả lại", "Từ chối", "Rút lại".
4. Kiểm cột `NOT NULL` của các bảng có bản nháp trên màn (`pragma_table_info`).

Ký hiệu cột Mức:

- **Đ** đồng bộ chức năng: mọi thao tác, trạng thái, trường trên màn đều lưu được.
- **Đ\*** đồng bộ chức năng, nhưng một số trường phụ (ghi chú, lý do, cờ hiển thị) không có cột. Nghiệp vụ chính vẫn chạy được.
- **KĐ** không đồng bộ: màn có thao tác hoặc trạng thái mà CSDL không biểu diễn được, hoặc CSDL đòi dữ liệu mà màn không thu.

## 4.1. Ma trận truy vết 78 lá

| ID | Chức năng | DB: bảng chính | Lệch chức năng UI ↔ DB | Mức |
| --- | --- | --- | --- | --- |
| F1.0.1 | Đăng nhập, người trực | `tai_khoan`, `thiet_bi`, `luot_truc_may` | Thiết kế 7.18 bước 3: người nhận máy chọn tên **và nhập PIN**, so với `tai_khoan.ma_pin_bam`. Màn "Máy của quán" chỉ có chọn người trực, không có ô PIN (`F1-0-1.jsx:148-158`; PIN chỉ nhắc trong gợi ý đổi người) (KT-41) | **Đ** (sửa ở 4.8; trước: KĐ) |
| F1.0.2 | Tài khoản, phân quyền | `tai_khoan`, `phan_quyen`, `thiet_bi`, `vi_tri_nhan_may` | "Khi đổi người trực" không có cột | **Đ** (sửa ở 4.8; trước: Đ\*) |
| F1.0.3 | Khu vực và bàn | `khu_vuc`, `ban`, `ban_lien_ke` | "Tiền tố mã bàn" không có cột | **Đ** (sửa ở 4.8; trước: Đ\*) |
| F1.0.4 | Ca, định biên | `ca_lam_viec`, `dinh_bien` | "Ca có danh sách đóng quán" không có cột | **Đ** (sửa ở 4.8; trước: Đ\*) |
| F1.0.5 | Phương thức TT | `phuong_thuc_tt` | "Mẫu nội dung chuyển khoản", "Hiện trên màn thanh toán" không có cột | **Đ** (sửa ở 4.8; trước: Đ\*) |
| F1.0.6 | Tham số | `tham_so` | 8 khóa CSDL không có trên màn; màn 1 ngưỡng kiểm kê, CSDL 2 (KT-63) | **Đ** (sửa ở 4.8; trước: Đ\*) |
| F1.1.1 | Sơ đồ, xếp bàn | `ban`, `don_goi_mon`, `lich_su_ban_order`, `dat_ban` | Màn cho ghép **nhiều** bàn liền kề (danh sách ô chọn, `F1-1-1.jsx:57, 223-239`). `don_goi_mon.ban_ghep_id` chỉ lưu **một** bàn ghép (KT-65) | **Đ** (sửa ở 4.8; trước: KĐ) |
| F1.1.2 | Đặt bàn, danh sách chờ | `dat_ban` | – | Đ |
| F1.1.3 | Chuyển, gộp bàn | `don_goi_mon`, `lich_su_ban_order` | – | Đ |
| F1.1.4 | Tách bàn | `don_goi_mon`, `dong_order.tach_tu_dong_id`, `giu_ton` | – | Đ |
| F1.1.5 | Đặt phòng VIP, decor | `dat_ban`, `yeu_cau_decor`, `yc_decor_phu_kien` | – | Đ |
| F1.1.6 | Duyệt phụ kiện ngoài bảng giá | `yc_decor_phu_kien` | Màn duyệt kèm "vật tư kho tương ứng"; `yc_decor_phu_kien` không có cột vật tư, nên F1.4.9 không lấy được lượng xuất cho phụ kiện này (KT-62) | **Đ** (sửa ở 4.8; trước: KĐ) |
| F1.1.7 | Lịch, giao việc decor | `viec_decor`, `phan_cong_decor`, `hang_muc_decor`, `anh_xac_nhan_decor` | Nút "Trả lại" (`F1-1-7.jsx:164`) không có trạng thái, người, lý do trả lại. "Chờ xác nhận" suy ra được (mọi hạng mục `da_xong`, `nguoi_xac_nhan_id` rỗng) (KT-69) | **Đ** (sửa ở 4.8; trước: KĐ) |
| F1.1.8 | Thực hiện decor | `hang_muc_decor`, `anh_xac_nhan_decor` | "Báo hoàn tất" suy ra từ hạng mục; không lưu giờ báo | Đ |
| F1.1.9 | Gói decor, vật tư | `goi_decor`, `vat_tu_goi`, `hang_muc_goi_decor` | – | Đ |
| F1.1.10 | Bảng giá phụ kiện | `phu_kien_decor` | "Đơn vị" không có cột | **Đ** (sửa ở 4.8; trước: Đ\*) |
| F1.2.1 | Bàn trong khu vực | `ban`, `phan_ca.khu_vuc_id`, `thong_bao` | – | Đ |
| F1.2.2 | Order | `dong_order`, `giu_ton`, `huy_mon`, `tra_lai_do_uong`, `nhat_ky_goi_bi_chan` | 7 trạng thái dòng trên màn khớp 7 giá trị `dong_order.trang_thai` | Đ |
| F1.2.3 | Duyệt hủy món | `huy_mon` | "Lý do từ chối" không có cột | **Đ** (sửa ở 4.8; trước: Đ\*) |
| F1.2.4 | Màn bếp, bar | `dong_order`, `mon.ly_do_tam_ngung`, `nhat_ky_trang_thai_mon` | "Báo hết", "Mở bán" khớp `Bếp báo hết`, `Mở bán lại` | Đ |
| F1.2.5 | Theo dõi ra món | `v_thoi_gian_ra_mon`, `dong_order` | – | Đ |
| F1.3.1 | Nhóm món | `nhom_mon` | "Hiện trên app", "Trạng thái" không có cột | **Đ** (sửa ở 4.8; trước: Đ\*) |
| F1.3.2 | Món, đề xuất thời gian | `mon`, `de_xuat_thoi_gian_chuan` | "Mô tả cho khách" không có cột. Duyệt, từ chối, rút lại khớp 4 trạng thái đề xuất | **Đ** (sửa ở 4.8; trước: Đ\*) |
| F1.3.3 | Phiếu ban hành giá | `phieu_ban_hanh_gia`, `gia_ban` | Màn bắt buộc "Lý do", CSDL chỉ có `ghi_chu` không bắt buộc | **Đ** (sửa ở 4.8; trước: Đ\*) |
| F1.3.4 | Định mức | `dinh_muc` | "Từ chối" kèm lý do, "Rút lại đề xuất" không biểu diễn được: `dinh_muc` không có cột trạng thái (KT-67) | **Đ** (sửa ở 4.8; trước: KĐ) |
| F1.3.5 | Tình trạng bán | `mon`, `v_thuc_don`, `nhat_ky_trang_thai_mon` | – | Đ |
| F1.4.1 | Nguyên liệu | `nguyen_lieu`, `quy_doi_dvt` | 3 loại trên màn khớp `nguyen_lieu.loai` | Đ |
| F1.4.2 | Nhà cung cấp | `nha_cung_cap`, `ncc_nguyen_lieu` | "Người liên hệ", "Ghi chú" không có cột | **Đ** (sửa ở 4.8; trước: Đ\*) |
| F1.4.3 | Đề nghị nhập | `phieu_de_nghi_nhap`, `dong_de_nghi_nhap` | "Ghi chú chung" không có cột. "Chờ thủ kho" ứng với `Mới` | **Đ** (sửa ở 4.8; trước: Đ\*) |
| F1.4.4 | Phiếu nhập | `phieu_nhap`, `dong_nhap`, `lo_hang`, `giao_dich_kho` | "Lưu nháp", "Xóa nháp", nhãn `Nháp` / "Đã nhập kho": `phieu_nhap` không có cột trạng thái (KT-68). "Lập phiếu nhập từ đề nghị" không có khóa ngoại tới `phieu_de_nghi_nhap` (KT-62). "Đã nhận đủ", "Báo thiếu" lưu được ở `dong_nhap` | **Đ** (sửa ở 4.8; trước: KĐ) |
| F1.4.5 | Trả nhà cung cấp | `phieu_xuat`, `dong_xuat` | "Lưu nháp", "Xóa nháp", nhãn `Nháp`: `phieu_xuat.trang_thai` không có `Nháp` (KT-68). "Phiếu nhập gốc" không có khóa ngoại (KT-62) | **Đ** (sửa ở 4.8; trước: KĐ) |
| F1.4.6 | Hủy hàng hỏng | `phieu_xuat`, `dong_xuat` | "Trả lại thủ kho sửa" không có trạng thái, lý do trả lại (KT-69). "Lý do" theo dòng, CSDL chỉ có lý do đầu phiếu | **Đ** (sửa ở 4.8; trước: KĐ) |
| F1.4.7 | Hủy lô hết hạn | `phieu_xuat`, `dong_xuat`, `lo_hang` | Vòng `Nháp` → `Chờ xác nhận` → trả lại → `Nháp` (`F1-4-7.jsx:24, 106, 120`): CSDL không có `Nháp` (KT-68, KT-69) | **Đ** (sửa ở 4.8; trước: KĐ) |
| F1.4.8 | Hủy hàng tươi cuối ngày | `phieu_xuat`, `dong_kiem_ke` | "Lưu nháp" (KT-68). "Số cân thực tế" không lưu ở dòng xuất | **Đ** (sửa ở 4.8; trước: KĐ) |
| F1.4.9 | Xuất vật tư decor | `phieu_xuat`, `dong_xuat` | "Nguồn" (gói, phụ kiện) của dòng không có cột | **Đ** (sửa ở 4.8; trước: Đ\*) |
| F1.4.10 | Kiểm kê | `bien_ban_kiem_ke`, `dong_kiem_ke`, `phieu_dieu_chinh` | "Từ chối, đếm lại" có lý do bắt buộc (`F1-4-10.jsx:195-200`), nhãn `Đếm lại`. `dong_kiem_ke.trang_thai` chỉ có `Chờ duyệt`, `Đã duyệt`; không có cột lý do từ chối (KT-69) | **Đ** (sửa ở 4.8; trước: KĐ) |
| F1.4.11 | Tồn hiện tại | `v_ton_kha_dung`, `lo_hang` | – | Đ |
| F1.4.12 | Thẻ kho | `v_the_kho` | – | Đ |
| F1.4.13 | Lô cận hạn | `v_lo_hang_con_han`, `lo_hang.trang_thai` | – | Đ |
| F1.4.14 | Hủy tươi, giờ hết tồn | `nhat_ky_het_ton`, `phieu_xuat`, `nhat_ky_goi_bi_chan` | – | Đ |
| F1.4.15 | Phiếu điều chỉnh | `phieu_dieu_chinh`, `dong_dieu_chinh` | Nhãn `Nháp` / "Đã ghi sổ", "Xóa nháp": `phieu_dieu_chinh` không có cột trạng thái (KT-68). Lá không có trong BFD nhánh `database` (KT-61) | **Đ** (sửa ở 4.8; trước: KĐ) |
| F1.5.1 | Hóa đơn bàn | `hoa_don`, `dong_hoa_don`, `de_nghi_giam_gia` | – | Đ |
| F1.5.2 | Tách hóa đơn | `hoa_don.thu_tu_tach`, `dong_hoa_don` | – | Đ |
| F1.5.3 | Thanh toán | `khoan_thanh_toan`, `hoa_don` | Chức năng lưu được. Ràng buộc CSDL yếu (KT-34) là lỗi Giai đoạn 1 | Đ |
| F1.5.4 | Duyệt giảm giá | `de_nghi_giam_gia` | "Lý do từ chối" không có cột | **Đ** (sửa ở 4.8; trước: Đ\*) |
| F1.5.5 | Tra cứu hóa đơn | `hoa_don`, `khoan_thanh_toan` | 3 trạng thái khớp | Đ |
| F1.5.6 | Phiếu hoàn tiền | `phieu_hoan_tien`, `dong_hoan` | – | Đ |
| F1.5.7 | Thu cọc | `phieu_thu_coc` | – | Đ |
| F1.5.8 | Hoàn cọc | `phieu_hoan_coc`, `phieu_thu_coc` | – | Đ |
| F1.5.9 | Chốt ca | `phieu_chot_ca`, `dong_chot_ca` | "Trả lại thu ngân đếm lại" (`F1-5-9.jsx:120`): `phieu_chot_ca.trang_thai` chỉ có `Chờ nhận`, `Đã nhận` (KT-69) | **Đ** (sửa ở 4.8; trước: KĐ) |
| F1.5.10 | Chương trình giảm giá | `chuong_trinh_giam_gia`, `ctgg_*` | "Đang chạy / Sắp chạy / Đã kết thúc" suy ra từ ngày | Đ |
| F1.5.11 | Phụ thu, ngày lễ | `phu_thu`, `ngay_le` | "Áp dụng cho khu" dùng `khu_vuc.la_phong_rieng`, không có liên kết riêng | **Đ** (sửa ở 4.8; trước: Đ\*) |
| F1.6.1 | Hồ sơ nhân viên | `nhan_vien` | "Địa chỉ" không có cột | **Đ** (sửa ở 4.8; trước: Đ\*) |
| F1.6.2 | Lịch ca tuần | `lich_ca_tuan`, `phan_ca`, `v_dang_ky_ca` | "Trả lại sửa" về `Nháp` được; "Lý do trả lại" không có cột | **Đ** (sửa ở 4.8; trước: Đ\*) |
| F1.6.3 | Điều chuyển trong ca | `dieu_chuyen_trong_ca` | – | Đ |
| F1.6.4 | Danh sách đóng quán | `danh_sach_dong_quan`, `dong_dong_quan` | Tên việc trên màn ánh xạ được vào 5 giá trị `viec_duoc_giao` | Đ |
| F1.6.5 | Phiếu đổi ca | `phieu_doi_ca` | (1) Màn có bước "chờ người nhận đồng ý trên app, sau đó quản lý ca duyệt" (`F1-6-5.jsx:79`); CSDL không có trạng thái hay cột cho bước đồng ý (KT-70). (2) Nhãn `Nháp`, nút "Rút lại phiếu": CSDL không có `Nháp`, `Đã rút` (KT-69). (3) "Lý do từ chối" không có cột | **Đ** (sửa ở 4.8; trước: KĐ) |
| F1.6.6 | Chấm công | `cham_cong` | – | Đ |
| F1.6.7 | Bổ sung chấm công | `cham_cong` | "Ghi chú" không có cột | **Đ** (sửa ở 4.8; trước: Đ\*) |
| F1.6.8 | Lịch và công của tôi | `v_phan_ca_khung_gio`, `v_loi_nhan_vien` | – | Đ |
| F1.6.9 | Bảng công tháng | `cham_cong`, `phan_ca` | – | Đ |
| F1.6.10 | Đăng ký ca | `phieu_dang_ky_ca`, `dong_dang_ky_ca` | Lá không có trong BFD nhánh `database` (KT-61); chức năng có đủ bảng | Đ |
| F1.7.1 | Doanh thu | `v_doanh_thu_ngay`, `hoa_don.phan_ca_id` | – | Đ |
| F1.7.2 | Món bán chạy | `v_mon_ban_chay`, `ds_ban_chay` | – | Đ |
| F1.7.3 | Tồn tổng hợp | `giao_dich_kho`, `lo_hang` | – | Đ |
| F1.7.4 | Thất thoát | `huy_mon`, `de_nghi_giam_gia`, `phieu_hoan_tien`, `dong_kiem_ke`, `phieu_xuat`, `phieu_chot_ca` | – | Đ |
| F1.7.5 | Thời gian ra món | `v_thoi_gian_ra_mon`, `nhat_ky_goi_bi_chan` | – | Đ |
| F1.7.6 | Chốt báo cáo ngày | `bao_cao_ngay`, `bao_cao_ngay_pttt`, `ghi_chu_bao_cao` | – | Đ |
| F1.8.1 | Đăng ký khách | `tai_khoan_khach`, `ma_xac_nhan_sms` | – | Đ |
| F1.8.2 | Tài khoản của tôi | `tai_khoan_khach`, `giao_dich_diem`, `v_nguong_hang_hien_hanh` | "Xóa tài khoản" ứng với `Đã xóa` | Đ |
| F1.8.3 | Ví voucher | `voucher`, `mau_voucher` | – | Đ |
| F1.8.4 | Đặt bàn online | `dat_ban` (kênh Web), `ma_xac_nhan_sms` | – | Đ |
| F1.8.5 | Gọi món QR | `dong_order` (nguồn QR), `ban.ma_qr`, `thong_bao` | "Gọi nhân viên thanh toán" ghi được vào `thong_bao`; "Hủy yêu cầu" không có cách biểu diễn (KT-71) | **Đ** (sửa ở 4.8; trước: Đ\*) |
| F1.8.6 | Hồ sơ khách | `tai_khoan_khach` | – | Đ |
| F1.8.7 | Chính sách điểm, hạng | `chinh_sach_diem`, `hang_thanh_vien`, `nguong_hang` | "Lưu nháp" / "Ban hành": `chinh_sach_diem.hieu_luc_tu`, `nguoi_ban_hanh_id` là `NOT NULL`, không có trạng thái, nên không lưu được bản nháp (KT-68). "Hiện trên hóa đơn và đặt bàn" không có cột | **Đ** (sửa ở 4.8; trước: KĐ) |
| F1.8.8 | Mẫu voucher | `mau_voucher` | "Ngừng dùng" ứng với `dang_dung` | Đ |
| F1.8.9 | Đợt phát voucher | `dot_phat_voucher`, `dong_dot_phat` | "Lưu nháp": `thoi_diem_phat`, `so_khach_nhan` là `NOT NULL`, nên chỉ lưu được đợt đã phát (KT-68). "Hạn dùng", "Lời nhắn trên app" không có cột | **Đ** (sửa ở 4.8; trước: KĐ) |
| F1.8.10 | Báo cáo KHTT | `giao_dich_diem`, `voucher`, `hoa_don` | – | Đ |

**Tổng hợp:**

| Mức | Số lá | So với lần trước |
| --- | ---: | --- |
| Đồng bộ chức năng (Đ) | 43 | Lần trước 0 lá "hoàn toàn", vì tính cả việc nối dữ liệu |
| Đồng bộ, thiếu trường phụ (Đ\*) | 19 | |
| Không đồng bộ chức năng (KĐ) | 16 | Lần trước 2 lá, đều do mock; nay F1.1.1 giữ lại vì lý do khác, F1.0.1 đổi lý do, thêm 14 lá do đọc kỹ nút và trạng thái |
| Chưa đủ căn cứ | 0 | |

Lần trước xếp F1.4.4–F1.4.8, F1.4.10, F1.4.15, F1.5.9, F1.6.5, F1.8.7, F1.8.9 vào MP hoặc MP\* vì chỉ đối chiếu trường nhập, chưa đối chiếu nút và nhãn trạng thái. Đây là thiếu sót của lần trước, nay sửa.

Bảng tổng hợp trên và cột "Lệch chức năng" của 4.1 là hồ sơ của bản kiểm toán. Sau lần sửa đồng bộ, cả 35 lá Đ\* và KĐ đã lên **Đ**: cột Mức của 4.1 ghi mức mới và mức cũ, cách sửa từng lá ở **4.8**.

## 4.2. Chiều Database → UI → BFD

- **Mọi bảng đều có lá hoặc xử lý tự động làm căn cứ.** 17 view đều phục vụ màn báo cáo hoặc tra cứu. Bảng không có màn sửa trực tiếp có lý do: `vi_tri`, `vai_tro` là danh mục cố định; `nhat_ky_thao_tac`, `thong_bao`, `ma_xac_nhan_sms`, `giao_dich_kho`, `giao_dich_diem` do hệ thống ghi.
- **Giá trị trạng thái CSDL không có thao tác trên màn:**
  - `dat_ban.ben_huy = 'Hệ thống'`, `voucher 'Hết hạn'`, `lo_hang 'Hết hạn'`, `giao_dich_diem 'Hết hạn'`: do xử lý theo giờ (thiết kế mục 8), hợp lý.
  - `tham_so`: 8 khóa không có trên F1.0.6 (KT-63).
- **Cột CSDL đòi dữ liệu mà màn không thu:** `tai_khoan.ma_pin_bam` khi nhận máy (F1.0.1, KT-41).

## 4.3. Chiều UI → Database → BFD

Ba dạng lệch chức năng, theo mức nặng:

1. **Thao tác trên màn không có trạng thái trong CSDL** (KT-67, KT-68, KT-69, KT-70): 13 lá, F1.4.7 thuộc cả hai mẫu. Hai mẫu lặp lại:
   - **Bản nháp:** 7 màn có "Lưu nháp" hoặc nhãn `Nháp` (F1.4.4, F1.4.5, F1.4.7, F1.4.8, F1.4.15, F1.8.7, F1.8.9). Hai bảng không có cột trạng thái (`phieu_nhap`, `phieu_dieu_chinh`); `phieu_xuat.trang_thai` thiếu `Nháp`; hai bảng bắt buộc cột chỉ có khi đã phát hành (`chinh_sach_diem`, `dot_phat_voucher`).
   - **Trả lại, từ chối, rút lại:** 7 màn (F1.1.7, F1.3.4, F1.4.6, F1.4.7, F1.4.10, F1.5.9, F1.6.5) có nút đưa chứng từ về bước trước, nhưng CSDL không có giá trị trạng thái, người hay lý do cho bước đó. Ngược lại, các bảng đã làm đúng mẫu này: `de_xuat_thoi_gian_chuan` (`Đã rút`), `huy_mon`, `de_nghi_giam_gia`, `phieu_hoan_tien` (`Từ chối`).
2. **Quan hệ trên màn rộng hơn CSDL:** F1.1.1 ghép nhiều bàn (KT-65); F1.1.6 vật tư của phụ kiện ngoài bảng giá; F1.4.4, F1.4.5 chứng từ nguồn (KT-62).
3. **Trường phụ không có cột** (KT-62): 19 lá Đ\* và phần trường của một số lá KĐ. Nhóm nhiều nhất là "lý do từ chối" ở F1.2.3, F1.5.4, F1.6.2, F1.6.5.

**Không có chức năng UI nào thiếu căn cứ BFD.** 78 màn khớp 78 lá.

## 4.4. Đồng bộ thao tác dữ liệu (theo chức năng)

| Thao tác trên màn | CSDL hỗ trợ | Mã |
| --- | --- | --- |
| Thêm bản ghi chính thức | Đủ ở 78 lá | – |
| Lưu nháp, sửa nháp, xóa nháp | Thiếu ở 7 lá | KT-68 |
| Gửi duyệt, duyệt | Đủ | – |
| Từ chối, trả lại, rút lại | Thiếu ở 7 lá; có ở `de_xuat_thoi_gian_chuan`, `huy_mon`, `de_nghi_giam_gia`, `phieu_hoan_tien`, `lich_ca_tuan` | KT-67, KT-69 |
| Xác nhận của bên thứ hai (người nhận ca) | Thiếu | KT-70 |
| Đọc, báo cáo | Đủ (17 view); `v_gia_hien_hanh` sai logic là lỗi Giai đoạn 1 | KT-37 |

## 4.5. Đồng bộ với BCNF

- **Mọi phân rã ở Phần 3 đều chưa được cài:** schema thật còn nguyên các FD vi phạm.
- **Phân rã không làm mất chức năng nào trên màn.** Các màn hiển thị giá, voucher, lô, tiền chốt ca đều đọc được qua JOIN sau phân rã (Phần 3.4).
- **Khi bổ sung trạng thái cho KT-68, KT-69:** thêm `trang_thai`, `ly_do_tra_lai`, `nguoi_tra_lai_id` ngay trong bảng chứng từ; các cột này phụ thuộc vào khóa của chứng từ nên không tạo vi phạm BCNF mới. Không tách `trang_thai` sang bảng khác.

## 4.6. Trạng thái giữa các màn

Đối chiếu nhãn trạng thái của cùng một đối tượng trên các màn với miền giá trị CSDL:

| Đối tượng | Màn | Kết quả |
| --- | --- | --- |
| Bàn | F1.1.1, F1.2.1, F1.5.8 | 5 nhãn khớp 5 giá trị `ban.trang_thai` |
| Dòng order | F1.1.3, F1.1.4, F1.2.2, F1.2.3, F1.2.5, F1.8.5 | 7 nhãn khớp 7 giá trị |
| Đặt bàn | F1.1.2, F1.1.5 | Khớp, kể cả `Chờ xác nhận`, `Không đến` |
| Yêu cầu decor | F1.1.5, F1.1.6, F1.1.7, F1.5.7 | Khớp `Chờ cọc`, `Đã xác nhận`, `Đang làm`; `Chờ xác nhận` của việc decor suy ra được; `Trả lại` thiếu (KT-69) |
| Cọc decor | F1.5.7, F1.5.8 | Khớp |
| Phiếu xuất | F1.4.5–F1.4.9 | Thiếu `Nháp` (KT-68) |
| Phiếu nhập, điều chỉnh | F1.4.4, F1.4.15 | Không có cột trạng thái (KT-68) |
| Dòng kiểm kê | F1.4.10 | Thiếu `Đếm lại` (KT-69) |
| Phiếu đổi ca | F1.6.5 | Thiếu `Nháp`, chờ người nhận đồng ý, `Đã rút` (KT-69, KT-70) |
| Voucher, tài khoản khách | F1.8.2, F1.8.3, F1.8.6 | Khớp |

**Trong CSDL,** `ban.trang_thai` không đồng bộ với `don_goi_mon` (E9): bàn có order đang mở vẫn `Trống`. Đây là lỗi Giai đoạn 1 (KT-40), không phải lỗi đồng bộ với màn. *Đã sửa ở `4e88101`: mở, chuyển, ghép, đóng order tự đổi trạng thái bàn, và `trg_ban_trang_thai` chặn bàn lệch order (D13 … D16, S9).*

Sau lần sửa đồng bộ, các nhãn còn thiếu ở bảng trên đều có giá trị CSDL: phiếu xuất có `Nháp` và cột trả lại; phiếu nhập `Nháp`, `Đã nhập kho`; phiếu điều chỉnh `Nháp`, `Đã ghi sổ`; dòng kiểm kê `Đếm lại`; phiếu đổi ca `Nháp`, `Chờ người nhận`, `Đã rút`; việc decor có giờ báo xong và cột trả lại (4.8).

## 4.7. Danh sách dạng không đồng bộ

| Dạng | Có không | Mã |
| --- | --- | --- |
| Có trong BFD nhưng không có UI | Không | – |
| Có trong BFD và UI nhưng DB không hỗ trợ chức năng | Có, 16 lá KĐ | KT-41, KT-62, KT-65, KT-67 … KT-70 |
| Có UI nhưng không có BFD | Không | – |
| Có DB nhưng không có chức năng dùng | 8 khóa tham số | KT-63 |
| Có UI nhưng trường không có chỗ lưu | 19 lá Đ\* và một phần lá KĐ | KT-62 |
| Sai, thiếu khóa ngoại cho chức năng trên màn | Chứng từ nguồn của phiếu nhập, phiếu trả | KT-62 |
| Trạng thái UI không khớp DB | 6 nhóm đối tượng ở 4.6 | KT-68, KT-69, KT-70 |
| BFD giữa hai nhánh lệch nhau | 76 với 78 lá | KT-61 |
| UI viết cứng, mock khác seed, không gọi API | Có, **không tính lỗi** theo tiêu chí mới | KT-33 đóng |

Cột "Có không" là kết quả của bản kiểm toán. Sau lần sửa đồng bộ (4.8), mọi dòng trừ dòng cuối là **Không**.

## 4.8. Kiểm lại sau sửa đồng bộ (CSDL `4e88101`, giao diện `906b7ce`)

**Cách kiểm**

1. Dựng CSDL từ `schema.sql`, `seed.sql` của `4e88101` (`-bail`), đổi tên bảng tạm để SQLite phân tích lại mọi trigger và view: đạt. `integrity_check` ok, `foreign_key_check` rỗng. Schema có 103 bảng, 37 view, 323 trigger, 227 chỉ mục.
2. Chạy `run_dong_bo_tests.py` (mới): **57/57 đạt** ([ket-qua-ca-thu-dong-bo.txt](phu-luc-kiem-toan-csdl/ket-qua-ca-thu-dong-bo.txt)). Ca "nhận" đạt khi thao tác chạy được **và** câu kiểm cho đúng giá trị; ca "chặn" đạt khi lỗi chứa đúng mã quy tắc.
3. Chạy lại `run_nhom_a_tests.py` (62/62) và `run_bcnf_tests.py` (39/39). Sửa ca thử: A35b đổi chuỗi lỗi mong đợi theo câu báo mới của định mức; B10 ghi `cach_doi_nguoi_truc` để ca vẫn thử khóa ứng viên `loai_may` (không bị CHECK mới chặn trước).
4. Đọc lại hai màn đã sửa; `npm run build` trên nhánh giao diện: đạt.

**Kết quả 35 lá**

| Lá | Mức cũ | Cách sửa | Ca thử | Mã |
| --- | --- | --- | --- | --- |
| F1.0.1 | KĐ | Màn thêm ô "Mã PIN cá nhân của người trực" (4 số, bắt buộc) dưới chọn người trực, đúng thiết kế 7.18 | Đọc mã, build | KT-41 |
| F1.0.2 | Đ\* | `tai_khoan.cach_doi_nguoi_truc` (`PIN cá nhân`, `Mật khẩu cá nhân`), bắt buộc với máy nghiệp vụ | D49 | KT-62 |
| F1.0.3 | Đ\* | `khu_vuc.tien_to_ma_ban` (UNIQUE) | D49 | KT-62 |
| F1.0.4 | Đ\* | `ca_lam_viec.co_ds_dong_quan`; seed: ca B | D49 | KT-62 |
| F1.0.5 | Đ\* | `phuong_thuc_tt.mau_noi_dung_ck` (chỉ khi có tài khoản nhận), `hien_tren_man_tt` | D49 | KT-62 |
| F1.0.6 | Đ\* | Màn thêm 8 tham số còn thiếu (giờ đóng cửa, đặt online tối thiểu, đi muộn, ngưỡng vàng, làm tròn, tỷ lệ cọc, mốc hoàn cọc, decor xong trước); giờ đóng bếp sửa 23:30 cho khớp `tham_so`; ghi rõ tự khóa máy lưu theo tài khoản máy. Hai ngưỡng kiểm kê đã có trên màn | Đọc mã, build | KT-63 |
| F1.1.1 | KĐ | Bảng `order_ban_ghep` (order, bàn, giờ ghép, giờ bỏ, người); bỏ `don_goi_mon.ban_ghep_id`. Bàn ghép liền kề bàn chính hoặc một bàn đang ghép; không bàn nào thuộc hai order mở (`v_ban_dang_mo`) | D17 … D21 | KT-65 |
| F1.1.6 | KĐ | `yc_decor_phu_kien.nguyen_lieu_id`, `so_luong_vat_tu` (vật tư kho tương ứng của phụ kiện ngoài bảng giá), `ly_do_tu_choi` (bắt buộc khi từ chối) | D49 | KT-62 |
| F1.1.7 | KĐ | `viec_decor.thoi_diem_bao_xong` và bộ cột trả lại; trả lại chỉ khi đã báo xong, chưa hoàn tất, do quản lý ca | D42 | KT-69 |
| F1.1.10 | Đ\* | `phu_kien_decor.don_vi` | D49 | KT-62 |
| F1.2.3 | Đ\* | `huy_mon.ly_do_tu_choi` (bắt buộc khi từ chối) | D49 | KT-62 |
| F1.3.1 | Đ\* | `nhom_mon.hien_tren_app`, `dang_dung` | D49 | KT-62 |
| F1.3.2 | Đ\* | `mon.mo_ta` | D49 | KT-62 |
| F1.3.3 | Đ\* | `phieu_ban_hanh_gia.ly_do`, bắt buộc khi ban hành | D50 | KT-62 |
| F1.3.4 | KĐ | `dinh_muc.trang_thai` (`Nháp`, `Chờ duyệt`, `Đã duyệt`, `Từ chối`), `ly_do_tu_choi`; rút lại là `Chờ duyệt` → `Nháp`; chỉ chủ quán duyệt; chỉ bản `Đã duyệt` có hiệu lực | D22 … D26 | KT-67 |
| F1.4.2 | Đ\* | `nha_cung_cap.nguoi_lien_he`, `ghi_chu` | D49 | KT-62 |
| F1.4.3 | Đ\* | `phieu_de_nghi_nhap.ghi_chu` | D49 | KT-62 |
| F1.4.4 | KĐ | `phieu_nhap.trang_thai` (`Nháp`, `Đã nhập kho`), `phieu_de_nghi_nhap_id`; sổ cái chỉ nhận dòng của phiếu đã nhập kho; phiếu đã nhập kho không thêm, sửa dòng | D27, D28 | KT-68, KT-62 |
| F1.4.5 | KĐ | `phieu_xuat` thêm `Nháp`; `phieu_nhap_id` cho phiếu trả nhà cung cấp; `dong_xuat.ly_do` | D30, D49 | KT-68, KT-62 |
| F1.4.6 | KĐ | `phieu_xuat.ly_do_tra_lai`, `nguoi_tra_lai_id`, `thoi_diem_tra_lai`; `Chờ xác nhận` → `Nháp` do quản lý ca, có lý do; `dong_xuat.ly_do` theo dòng | D36, D37 | KT-69, KT-62 |
| F1.4.7 | KĐ | Vòng `Nháp` → `Chờ xác nhận` → `Nháp` (trả lại hoặc rút lại) → … → `Đã xác nhận` | D30, D36 | KT-68, KT-69 |
| F1.4.8 | KĐ | `Nháp` của phiếu xuất; `dong_xuat.so_can_thuc_te` | D30, D49 | KT-68, KT-62 |
| F1.4.9 | Đ\* | `dong_xuat.nguon` (`Gói decor`, `Phụ kiện thêm`) | D49 | KT-62 |
| F1.4.10 | KĐ | `dong_kiem_ke.trang_thai` thêm `Đếm lại`, `ly_do_tu_choi`; `Chờ duyệt` → `Đếm lại` → `Chờ duyệt` (giờ đếm mới) → `Đã duyệt` | D38, D39 | KT-69 |
| F1.4.15 | KĐ | `phieu_dieu_chinh.trang_thai` (`Nháp`, `Đã ghi sổ`); sổ cái chỉ nhận dòng của phiếu đã ghi sổ. Lá có trong BFD nhánh `database` sau khi trộn `main` | D29 | KT-68, KT-61 |
| F1.5.4 | Đ\* | `de_nghi_giam_gia.ly_do_tu_choi` (bắt buộc khi từ chối) | D49 | KT-62 |
| F1.5.9 | KĐ | `phieu_chot_ca.trang_thai` thêm `Trả lại`, bộ cột trả lại; không nhận thẳng phiếu đang trả lại | D40, D41 | KT-69 |
| F1.5.11 | Đ\* | Bảng `phu_thu_khu_vuc` (phụ thu phòng riêng – khu), chỉ khu phòng riêng | D51 | KT-62 |
| F1.6.1 | Đ\* | `nhan_vien.dia_chi` | D49 | KT-62 |
| F1.6.2 | Đ\* | `lich_ca_tuan.ly_do_tra_lai`, `nguoi_tra_lai_id`, `thoi_diem_tra_lai`; trả lại do chủ quán | D43 | KT-69 |
| F1.6.5 | KĐ | `phieu_doi_ca.trang_thai` (`Nháp`, `Chờ người nhận`, `Chờ duyệt`, `Đã duyệt`, `Từ chối`, `Đã rút`), `thoi_diem_dong_y`, `ly_do_tu_choi`, `thoi_diem_rut`; quản lý ca chỉ duyệt khi người nhận đã đồng ý | D44 … D46 | KT-69, KT-70 |
| F1.6.7 | Đ\* | `cham_cong.ghi_chu` | D49 | KT-62 |
| F1.8.5 | Đ\* | `thong_bao.da_huy`, `thoi_diem_huy`; hủy một lần, không bỏ hủy | D47, D48 | KT-71 |
| F1.8.7 | KĐ | `chinh_sach_diem.trang_thai` (`Nháp`, `Đã ban hành`); ngày hiệu lực, người ban hành NULL khi nháp; ban hành cần ngưỡng hạng; view chỉ đọc bản đã ban hành; `nguong_hang.hien_tren_hd_dat_ban` | D31 … D33, D49 | KT-68, KT-62 |
| F1.8.9 | KĐ | `dot_phat_voucher.trang_thai` (`Nháp`, `Đã phát`), `thoi_diem_phat` NULL khi nháp; `han_dung`, `loi_nhan`; chỉ phát voucher khi đợt đã phát, voucher mang hạn của đợt | D34, D35 | KT-68, KT-62 |

**Tổng hợp sau sửa:** 78/78 lá **Đ**. Các cột thêm phụ thuộc trực tiếp vào khóa của bảng chứa nó, bảng mới `order_ban_ghep`, `phu_thu_khu_vuc` có khóa là cả cặp, nên không phát sinh vi phạm BCNF (39/39 ca thử BCNF vẫn đạt).

---

# PHẦN 5 – UI/UX Audit

Phần bố cục, kích thước, căn chỉnh, màu sắc, responsive, văn bản và chính tả đã được kiểm trên 78 màn ở [báo cáo kiểm tra giao diện](bao-cao-kiem-tra-giao-dien.md): 146 lỗi, quét tràn ngang ở 768 px và 375 px. Lần này **không quét lại** vì giao diện không đổi kể từ commit `ff0a709`. Không có hai ảnh tham chiếu mà yêu cầu nhắc tới.

Các điểm UI phát sinh từ dữ liệu, kiểm lại lần này:

| Điểm | Kết quả | Mã |
| --- | --- | --- |
| F1.0.1 mở máy | Thiếu ô PIN của người nhận máy mà CSDL dùng (`ma_pin_bam`). Riêng việc gửi mật khẩu cố định `"********"` (`F1-0-1.jsx:67`) là lỗi nối lớp giả lập, ngoài tiêu chí đồng bộ; ghi lại để sửa khi nối backend | KT-41 |
| F1.0.6 tham số | Thiếu 8 tham số CSDL dùng; một ngưỡng kiểm kê so với hai trong CSDL | KT-63 |
| F1.1.1 ghép bàn | Cho chọn nhiều bàn ghép, CSDL lưu một. Số chỗ lệch seed không còn tính lỗi | KT-65 |
| F1.6.10 tiêu đề cột | "Ca B · 16:00–24:00"; CSDL lưu `00:00` kèm `qua_nua_dem`. Thống nhất cách viết giờ kết thúc | Low, gộp KT-51 |
| Build | `npm run build` đạt | – |

---

# PHẦN 6 – Business Logic Audit

Không có tầng nghiệp vụ trong mã. Logic nằm ở hai nơi: trigger SQLite và tài liệu thiết kế mục 7–8.

| Nhóm | Lỗi | Mã |
| --- | --- | --- |
| Điều kiện nghiệp vụ | Trigger chỉ ở INSERT (26 trigger); quy tắc tiền liên bảng thiếu (cọc 50%, hoàn ≤ đã trả, điểm đúng khách, xuất đúng định mức) | KT-36, KT-39 |
| Xử lý | Thanh toán không kéo xuất kho, không đóng order; đóng order khi còn dòng chưa tính tiền | KT-40 |
| Trạng thái | Không kiểm chuyển trạng thái (dòng order lùi, voucher, nhân viên); bàn không theo order | KT-56, KT-40 |
| Dữ liệu | Cache sửa thẳng được; cache không cập nhật khi sửa nguồn | KT-38 |
| Luồng | Thiết kế 7.7 và 1.7 ngược thứ tự ghi | KT-60 |
| Ngoại lệ | `RAISE(ABORT)` chỉ hoàn tác câu lệnh; ứng dụng phải ROLLBACK cả giao dịch, nhưng chưa có ứng dụng | KT-40, KT-02 |

---

# PHẦN 7 – Danh sách lỗi tổng hợp

Giai đoạn phát hiện: 1 = Database, 2 = đồng bộ, 3 = kiểm tra chéo. Nguyên nhân gốc:

- **G1** UI và DB phát triển ở hai nhánh, chưa đối chiếu chức năng với nhau (theo tiêu chí mới, việc chưa nối dữ liệu không còn là nguyên nhân lỗi).
- **G9** Mô hình trạng thái của chứng từ trong CSDL chỉ có đường đi thuận, thiếu nháp và các bước quay lui mà màn có.
- **G6** Trigger chỉ ràng buộc INSERT.
- **G7** Phi chuẩn hóa chưa được đánh giá BCNF.
- **G8** Quy tắc liên bảng giao cho ứng dụng, nhưng ứng dụng chưa có.

G2–G5 là nguyên nhân gốc của báo cáo trước.

## 7.1. Lỗi mới

| ID | Mức | Thành phần | Vị trí | Mô tả | Bằng chứng | Gốc | GĐ | Hướng khắc phục |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ~~KT-33~~ | **Đóng** (lần kiểm lại) | Tích hợp | `frontend/src/api/*`; `db/*` (nhánh khác) | UI và CSDL ở hai nhánh, không có backend. Mock có cấu trúc, mã khu, số chỗ, liền kề, mã trạng thái, tên người khác seed. 76/78 màn viết cứng | `services.js` chỉ có `authApi`, `banApi`; Phần 4.6 | G1 | 2 | Đóng: nhóm xác nhận giao diện chưa cần nối CSDL. Khi nối backend, sinh dữ liệu giả lập từ `seed.sql` |
| ~~KT-34~~ | **Đóng** (sửa nhóm A; trước: Critical) | DB, trigger | `trg_hoa_don_thanh_toan` (`schema.sql:2320`) | Kiểm tổng khoản chỉ ở UPDATE. INSERT thẳng hóa đơn `Đã thanh toán` không có khoản nào được nhận | T60 | G6 | 1 | Thêm `BEFORE INSERT ON hoa_don` chặn `trang_thai <> 'Tạm'` |
| ~~KT-35~~ | **Đóng** (sửa nhóm A; trước: Critical) | DB, trigger | `khoan_thanh_toan`, `phieu_hoan_tien`, `phieu_chot_ca`, `dong_chot_ca`, `huy_mon`, `cham_cong`, `dinh_muc`, `bao_cao_ngay_pttt`; 51 bảng không chặn xóa | Chứng từ tiền và chứng từ đã duyệt sửa, xóa được sau khi chốt. Trái QT-HD-05, QT-BC-04, NFR-03 | T21–T25, T40, T42, T43, T71–T74, E7 | G6 | 1, 3 | Trigger khóa sau trạng thái cuối cho từng chứng từ; chặn xóa bảng lịch sử |
| ~~KT-36~~ | **Đóng** (sửa nhóm A; trước: High) | DB, trigger | 26 trigger `BEFORE INSERT` không có bản UPDATE: `trg_lo_hang_chi_hsd`, `trg_dinh_muc_khong_vat_tu`, `trg_vat_tu_goi_la_vat_tu`, `trg_phu_kien_la_vat_tu`, `trg_dong_nhap_hsd`, `trg_dong_nhap_khong_hsd`, `trg_dong_xuat_lo`, `trg_dong_kiem_ke_lo`, `trg_ctgg_nhom_mon_them`, `trg_ctgg_mon_them`, `trg_de_xuat_tgc_them`, `trg_phieu_dieu_chinh_them`, `trg_dong_dieu_chinh_them`, `trg_dong_dang_ky_ca_them`, `trg_phan_quyen_ca_nhan`, `trg_phan_quyen_bep_truong`, `trg_tai_khoan_may`, `trg_thiet_bi_la_may`, `trg_vi_tri_nhan_may_la_may`, `trg_luot_truc_them`, `trg_dong_ds_ban_chay_them`, `trg_phan_ca_them`, `trg_yeu_cau_decor_them`, `trg_dat_ban_goi_decor`, `trg_hoan_tien_them`, `trg_dhd_them` | Mọi ràng buộc liên bảng của các trigger này bị vượt bằng UPDATE | T06, T07, T10, T14–T17, T20, T44, T53, T54 | G6 | 1, mở rộng ở 3 | Thêm `BEFORE UPDATE OF <cột liên quan>` cùng điều kiện, hoặc chặn UPDATE cột khóa |
| ~~KT-37~~ | **Đóng** (sửa nhóm A; trước: High) | DB, view, trigger | `v_gia_hien_hanh` (`schema.sql:1644`); `gia_ban` | Giá trong phiếu `Nháp` thành giá bán; sửa, thêm giá vào phiếu đã ban hành | T01, T03, T04 | G6 | 1 | Nối `phieu_ban_hanh_gia`, lọc `Đã ban hành`; trigger khóa `gia_ban` khi phiếu đã ban hành |
| ~~KT-38~~ | **Đóng** (sửa nhóm A; trước: High) | DB, cache | `phieu_nhap.tong_tien`, `phieu_xuat.tong_gia_tri`, `dong_order.so_luong_huy` và `so_luong_tra_lai`, `nguyen_lieu.*`, `tai_khoan_khach.diem_hien_co`, `hoa_don.tam_tinh`, `giu_ton.luong_giu` | Cache chỉ cập nhật khi INSERT nguồn; sửa thẳng cache được; hai cột số lượng của dòng order không có trigger từ nhật ký | T08, T26, T27, T57–T59 | G6, G8 | 1 | Trigger UPDATE cho nguồn; chặn UPDATE cột cache ngoài trigger, hoặc bỏ cache bằng view |
| ~~KT-39~~ | **Đóng** (sửa dữ liệu mẫu, 7.5; trước: High) | DB, quy tắc | `yeu_cau_decor`, `phieu_thu_coc`, `phieu_hoan_coc`, `dong_hoan`, `phieu_hoan_tien`, `giao_dich_diem`, `de_nghi_giam_gia`, `giao_dich_kho`, `dong_kiem_ke` | Thiếu ràng buộc tiền, điểm, kho liên bảng: QT-HD-09, 11, 05, 02; QT-KQ-03; QT-KH-03, 04 | T33–T39, T47, T48 | G8 | 1 | Trigger kiểm từng quy tắc, hoặc cài trong thủ tục ứng dụng kèm kiểm thử |
| ~~KT-40~~ | **Đóng** (sửa đồng bộ; trước: High) | Nghiệp vụ nhiều bảng | Thiết kế 7.7, 6.3; `don_goi_mon`, `ban` | CSDL không bảo đảm hậu điều kiện thanh toán: xuất kho, đóng order khi đủ hóa đơn, trạng thái bàn. Không có ứng dụng. Đóng order được khi còn dòng chưa tính tiền | E4–E9 | G1, G8 | 2 | Trigger đóng order kiểm đủ hóa đơn; viết thủ tục 7.7 trong backend có kiểm thử rollback |
| ~~KT-41~~ | **Đóng** (sửa đồng bộ; trước: Medium) | UI ↔ DB chức năng | `F1-0-1.jsx:148-158`; `tai_khoan.ma_pin_bam` (`schema.sql:191`); thiết kế 7.18 bước 3 | Màn "Máy của quán" cho chọn người trực nhưng không có ô PIN; CSDL và thiết kế xác thực người nhận máy bằng PIN. Phần gửi mật khẩu cố định ở `F1-0-1.jsx:67` là lỗi nối giả lập, ngoài tiêu chí | Đọc mã, đọc schema | G1 | 2, sửa ở 3 | Thêm ô PIN dưới "Người trực máy" |
| ~~KT-42~~ | **Đóng** (kiểm lại BCNF; trước: High) | DB, BCNF | `dat_ban` | B → LB, KV → LB: phòng VIP ghi được là bàn thường, sai quyền xếp (QT-BG-01) | T09, T54; nay B03a … B03h | G7 | 1 | Đã sửa ở `e4628b1` (3.5.2, V3) |
| ~~KT-43~~ | **Đóng** (kiểm lại BCNF; trước: High) | DB, BCNF | `hoa_don` | V → K: voucher của khách khác trên hóa đơn; `loai_uu_dai` suy diễn | T10; nay B04a … B04e | G7 | 1 | Đã sửa (3.5.2, V4) |
| ~~KT-44~~ | **Đóng** (kiểm lại BCNF; trước: High) | DB, BCNF | `luot_truc_may` | PC → NV: người trực khác chủ dòng lịch, nên truy vết sai người | T14; nay B06 | G7 | 1 | Đã sửa (3.5.2, V6) |
| ~~KT-45~~ | **Đóng** (kiểm lại BCNF; trước: High) | DB, BCNF | `gia_ban` | P → H, chép có chủ đích (thiết kế dòng 733) | T02; nay B01a, B01b | G7 | 1 | Đã sửa (3.5.2, V1) |
| ~~KT-46~~ | **Đóng** (trước: Medium) | DB, BCNF | `phan_ca` | N → L | T05; nay B02, B02b | G7 | 1 | Đã sửa (3.5.2, V2) |
| ~~KT-47~~ | **Đóng** (trước: Medium) | DB, BCNF | `dong_xuat`, `dong_kiem_ke`, `dong_dieu_chinh`, `giao_dich_kho` | LO → NL; dòng gốc → NL, LO; `thay_doi_ton` suy diễn | T07; nay B07 | G7 | 1 | Đã sửa (3.5.2, V7) |
| ~~KT-48~~ | **Đóng** (trước: Medium) | DB, BCNF | `lich_su_hang` | KX → CS | T52; nay B08 | G7 | 1 | Đã sửa (3.5.2, V8) |
| ~~KT-49~~ | **Đóng** (trước: Medium) | DB, BCNF | `phieu_doi_ca` | PCN → NN | T66; nay B09 | G7 | 3 (bỏ sót ở 1 vì chỉ xét FD có trigger) | Đã sửa (3.5.2, V9) |
| ~~KT-50~~ | **Đóng** (trước: Medium) | DB, BCNF | `tai_khoan` | LM → VT, LM → LO; một bảng chứa hai loại thực thể | T15; nay B10 | G7 | 1 | Đã sửa: `loai_may` UNIQUE (3.5.2, V10) |
| ~~KT-51~~ | **Đóng** (sửa nhóm A; trước: Medium) | DB, miền | `ca_lam_viec` (`schema.sql:99-111`) | Giờ nhận `25:30`. *Kiểm lại BCNF: phần `qua_nua_dem` đã sửa (B11); GLOB `[0-2][0-9]` vẫn nhận `25:30`* | T18, T19 | G7 | 1 | CHECK giờ `00:00`–`23:59` |
| ~~KT-52~~ | **Đóng** (trước: Medium) | DB, BCNF | `dong_chot_ca`, `phieu_chot_ca` | `so_he_thong` suy diễn không ràng buộc; số tiền mặt lặp ở đầu phiếu | T24, T25; nay B12a … B12e | G7 | 1 | Đã sửa (3.5.2, V12). Khóa dòng chốt ca sau `Đã nhận` vẫn thuộc KT-35 |
| ~~KT-53~~ | **Đóng** (trước: Low) | DB, BCNF hình thức | 15 cột `STORED`; `bao_cao_ngay.doanh_thu_thuan`; `phieu_hoan_coc.du_dieu_kien_hoan` | FD từ thuộc tính không khóa, có cơ chế bảo vệ | `pragma_table_xinfo`; T69; nay S1, B14a … B14c | G7 | 1 | Đã sửa: bỏ cột sang view, bỏ cột hằng (3.5.2, V14) |
| ~~KT-54~~ | **Đóng** (sửa nhóm A; trước: Medium) | DB, khóa | `lo_hang.dong_nhap_id`, `hang_muc_decor (viec_decor_id, thu_tu)`, `giao_dich_kho` theo nguồn, `giao_dich_diem` Tích theo hóa đơn | Khóa ứng viên có căn cứ nhưng không khai báo. *Kiểm lại BCNF: đã khai báo UNIQUE trừ `hang_muc_decor`* | T29, T30 | – | 1 | UNIQUE, có điều kiện khi cần |
| ~~KT-55~~ | **Đóng** (sửa nhóm A; trước: Medium) | DB, miền | Cột ngày giờ `TEXT`; `tham_so`; `dieu_chuyen_trong_ca.vai_*`; tiền không chặn âm | Không CHECK định dạng, miền | T31, T45, T46 | – | 1 | CHECK `date(x) IS x`, `datetime(x) IS x`; CHECK theo `kieu` |
| ~~KT-56~~ | **Đóng** (sửa nhóm A; trước: Medium) | DB, trạng thái | `dong_order`, `voucher`, `nhan_vien`, `hoa_don` | Không kiểm chuyển trạng thái hợp lệ | T28, T32 | G8 | 1 | Trigger bảng chuyển trạng thái theo README §3 |
| KT-57 | Medium (thu hẹp ở sửa nhóm A: còn chờ backend) | DB, khóa ngoại | Kết nối SQLite | Khóa ngoại tắt mặc định theo kết nối; không có tầng ứng dụng bảo đảm bật | E1 | G1 | 1 | Bật trong mã mở kết nối; kiểm `PRAGMA foreign_keys` khi khởi động |
| ~~KT-58~~ | **Đóng** (sửa nhóm A; trước: Medium) | DB, hiệu năng | 228/274 khóa ngoại không có chỉ mục (193 nếu bỏ `tao_boi`, `sua_boi`) | Trigger và truy vấn quét toàn bảng; ảnh hưởng NFR-06 khi dữ liệu lớn | E10, E11 | – | 1 | Chỉ mục cho khóa ngoại dùng trong trigger, view và lọc báo cáo, ưu tiên 6 cột ở E11 |
| ~~KT-59~~ | **Đóng** (sửa dữ liệu mẫu, 7.5; trước: Medium) | Dữ liệu mẫu | `seed.sql` | Tồn bia 337 sau kiểm kê, kịch bản 172; `ton_so_sach` chụp 174 ≠ 339; báo cáo ngày 62 hóa đơn và 48.650.000 không truy ngược được; hoàn 150.000 không có phiếu; dòng kiểm kê hàng có hạn sử dụng không có lô; 19 bảng rỗng | Truy vấn 2.5 | – | 1 | Bổ sung giao dịch đủ cho kịch bản, hoặc ghi rõ seed là trích; thêm dữ liệu cho 19 bảng |
| ~~KT-60~~ | **Đóng** (sửa dữ liệu mẫu, 7.5; trước: Medium) | Tài liệu thiết kế | Thiết kế 7.7, 1.7, 6.3, 6.5, 11 | Thứ tự ghi thanh toán ngược nhau; 6.3 nói chặn mọi cột; 6.5 còn `UPDLOCK`, `READ_COMMITTED_SNAPSHOT`; 11 "việc tiếp theo: viết script" đã làm; không có mục chuẩn hóa, BCNF. *Kiểm lại BCNF: đã có mục 12 "Chuẩn hóa BCNF". Sửa đồng bộ (`4e88101`): 7.7 viết lại theo trigger, ghi khoản trước rồi đổi trạng thái; thêm mục 13. 6.3, 6.5, 11 sửa ở 7.5* | Đọc tài liệu | – | 1, 3 | Sửa thiết kế; thêm chương chuẩn hóa từ Phần 3 |
| ~~KT-61~~ | **Đóng** (sửa đồng bộ; trước: Medium) | BFD giữa nhánh | `docs/survey/bfd-phan-ra-chuc-nang.md` | Nhánh `database` có 76 lá (thiếu F1.4.15, F1.6.10) trong khi thiết kế cùng nhánh viết theo 78 lá. Hai nhánh cùng sửa BFD (146 dòng khác) và README (73 dòng) | `git diff origin/database HEAD` | G1 | 2 | Rebase nhánh `database` lên `main` trước khi gộp; giải xung đột |
| ~~KT-62~~ | **Đóng** (sửa đồng bộ; trước: Medium) | UI ↔ DB | 18 lá Đ\* (trừ F1.0.6) và phần trường của F1.1.6, F1.4.4, F1.4.5, F1.4.6, F1.4.8, F1.8.7, F1.8.9 ở 4.1 | Trường trên màn không có cột: lý do từ chối (4 form), vật tư phụ kiện ngoài bảng giá, khóa ngoại chứng từ nguồn, mô tả món… | `extract_ui.py`; bảng 4.1 | G1 | 2 | Bổ sung cột hoặc bỏ trường trên màn |
| ~~KT-63~~ | **Đóng** (sửa đồng bộ; trước: Low) | DB ↔ UI | `tham_so`; F1.0.6 | 8 tham số CSDL dùng không có trên màn; ngưỡng kiểm kê một với hai; tự khóa máy lưu khác chỗ | 4.2 | G1 | 2 | Đồng bộ danh sách tham số |
| ~~KT-64~~ | **Đóng** (trước: Low) | DB | `dong_ds_ban_chay` | `thu_hang` (UNIQUE theo loại nhóm) và `hang_trong_nhom` cùng nghĩa "thứ hạng trong nhóm" | Thiết kế dòng mô tả hai cột | – | 1 | Đã làm rõ theo QT-BC-06: hạng trong danh sách và hạng trong nhóm thực đơn khác nhau, giữ cả hai (3.5.2) |
| ~~KT-65~~ | **Đóng** (sửa đồng bộ; trước: Medium) | UI ↔ DB chức năng | `F1-1-1.jsx:57, 223-239`; `don_goi_mon.ban_ghep_id` | Màn cho ghép nhiều bàn liền kề (danh sách ô chọn); CSDL chỉ lưu một bàn ghép cho mỗi order | Đọc mã, đọc schema | G1 | 2, sửa ở 3 | Chốt nghiệp vụ: ghép tối đa một bàn (sửa màn) hoặc thêm bảng `order_ban_ghep` |
| ~~KT-66~~ | **Đóng** (sửa nhóm A; trước: Low) | DB | `ban_lien_ke`; `nhat_ky_thao_tac`, `thong_bao` | Quan hệ đối xứng lưu hai chiều nhưng trigger xét một chiều; tham chiếu đa hình không có khóa ngoại | T67 | – | 3 | Lưu một chiều có thứ tự (`ban_id < ban_lien_ke_id`) và trigger xét cả hai |
| ~~KT-67~~ | **Đóng** (sửa đồng bộ; trước: Medium) | DB | `dinh_muc` | Không biểu diễn được định mức bị từ chối hay rút lại (F1.3.4); bản chờ duyệt và bản bị từ chối đều có `nguoi_duyet_id` NULL | Bảng 4.1 | G9 | 2 | Thêm `trang_thai`, `ly_do_tu_choi` |
| ~~KT-68~~ | **Đóng** (sửa đồng bộ; trước: Medium) | UI ↔ DB chức năng | `phieu_nhap`, `phieu_dieu_chinh` (không có cột trạng thái); `phieu_xuat.trang_thai` (không có `Nháp`); `chinh_sach_diem.hieu_luc_tu`, `nguoi_ban_hanh_id` và `dot_phat_voucher.thoi_diem_phat`, `so_khach_nhan` (`NOT NULL`) | 7 màn có "Lưu nháp", "Xóa nháp" hoặc nhãn `Nháp` (F1.4.4, F1.4.5, F1.4.7, F1.4.8, F1.4.15, F1.8.7, F1.8.9). CSDL không lưu được bản nháp, hoặc bản nháp không phân biệt được với chứng từ đã ghi sổ | `enums.py`; `pragma_table_info`; `F1-4-4.jsx:25`, `F1-4-7.jsx:24`, `F1-4-15.jsx:27`, `F1-8-7.jsx:18`, `F1-8-9.jsx:18` | G9 | 3 | Thêm `trang_thai` có `Nháp` cho 3 bảng; thêm `Nháp` vào `phieu_xuat`; cho các cột phát hành NULL khi `Nháp` (CHECK theo trạng thái). Hoặc bỏ nháp trên màn |
| ~~KT-69~~ | **Đóng** (sửa đồng bộ; trước: Medium) | UI ↔ DB chức năng | `phieu_xuat`, `dong_kiem_ke`, `phieu_chot_ca`, `phieu_doi_ca`, `viec_decor` | Màn có bước quay lui mà CSDL không có trạng thái, người, lý do: "Trả lại thủ kho sửa" (F1.4.6, F1.4.7), "Từ chối, đếm lại" có lý do bắt buộc (F1.4.10), "Trả lại thu ngân đếm lại" (F1.5.9), "Rút lại phiếu" (F1.6.5), "Trả lại" việc decor (F1.1.7) | `F1-4-7.jsx:106`, `F1-4-10.jsx:195-200`, `F1-5-9.jsx:120`, `F1-6-5.jsx:89`, `F1-1-7.jsx:164`; miền trạng thái ở 4.6 | G9 | 3 | Thêm giá trị trạng thái và cột `ly_do_tra_lai`, `nguoi_tra_lai_id`, theo mẫu đã có ở `de_xuat_thoi_gian_chuan`, `phieu_hoan_tien` |
| ~~KT-70~~ | **Đóng** (sửa đồng bộ; trước: Medium) | UI ↔ DB chức năng | `phieu_doi_ca` | F1.6.5 có bước người nhận ca đồng ý trên app trước khi quản lý ca duyệt; CSDL không có trạng thái hay cột cho bước này, nên không biết phiếu đang chờ ai | `F1-6-5.jsx:79` | G9 | 3 | Thêm trạng thái `Chờ người nhận` và `thoi_diem_dong_y`, hoặc bỏ bước trên màn nếu nghiệp vụ không cần |
| ~~KT-71~~ | **Đóng** (sửa đồng bộ; trước: Low) | UI ↔ DB chức năng | `thong_bao`; F1.8.5 | Khách "Gọi nhân viên thanh toán" ghi được vào `thong_bao`, nhưng "Hủy yêu cầu" không có cách biểu diễn | `F1-8-5.jsx` | G9 | 3 | Thêm cột `da_huy` hoặc bỏ nút hủy |

## 7.2. Đánh giá lại mã của báo cáo trước

| Mã | Kết luận cũ | Kết luận mới | Lý do bỏ sót hoặc thay đổi |
| --- | --- | --- | --- |
| KT-01 | Critical: không có DBMS | **Đóng, đánh giá sai.** Có SQLite trên nhánh `database` | Báo cáo trước chỉ xét nhánh đang làm việc. Thay bằng KT-33 |
| KT-02 | Critical: không có giao dịch nhiều bảng | **Đóng ở lần sửa đồng bộ và thanh toán** (trước: còn mở, thu hẹp, gộp với KT-40). Giao dịch thanh toán 7.7, luồng nhiều bảng nặng nhất, nay chạy trọn trong trigger của một câu UPDATE nên nguyên tử (D01 … D16, 7.4). Ràng buộc dữ liệu của các giao dịch khác đã có trigger từ lần sửa nhóm A; phần còn lại là trình tự thao tác của backend (Phần 8 mục 1), không còn là lỗi của CSDL | Gộp với KT-40 |
| KT-03, KT-04, KT-08 … KT-16, KT-26 … KT-29 | Lỗi mock và UI | **Đóng ở lần kiểm lại, ngoài tiêu chí.** Các mã này nói về cấu trúc dữ liệu giả lập, màn viết cứng và hợp đồng API giả lập; nhóm xác nhận giao diện chưa cần nối CSDL. Về chức năng, CSDL thật đã có cấu trúc đúng (`dat_ban` riêng, `phan_ca.khu_vuc_id`, tài khoản theo người) | Đổi tiêu chí |
| KT-05 | High: đơn giá dòng hóa đơn vi phạm BCNF | **Xác nhận trên schema thật** (V5, T20). **Đóng ở lần kiểm lại BCNF**: bỏ `don_gia`, `thanh_tien` (B05) | – |
| KT-06 | Khóa dòng order | **Đã giải quyết** (`dong_order.id`, `giu_ton`) | – |
| KT-07 | Mã lô, hạn lưu hai nơi | **Xác nhận**, thêm thiếu UNIQUE `lo_hang.dong_nhap_id` (T29). **Đóng ở lần kiểm lại BCNF**: dòng nhập bỏ mã lô, hạn; `lo_hang.dong_nhap_id` UNIQUE | – |
| KT-17 | Thiếu thực thể | **Đã giải quyết**: đủ 100 bảng | – |
| KT-18 | Định mức một phiên bản | **Đã giải quyết** (`hieu_luc_tu`, `hieu_luc_den`). Còn thiếu trạng thái từ chối (KT-67) | – |
| KT-19 | Chênh lệch kiểm kê lưu cứng | **Gộp vào KT-53** (Low): nay là cột sinh. Lô đã có. CHECK người duyệt đã có | – |
| KT-20 | Tài khoản một vai trò | **Đã giải quyết** (`phan_quyen` n–n); phát sinh KT-50 | – |
| KT-21 | Ràng buộc lịch ca | **Đóng** (7.6; trước: còn mở một phần) | KT-36 |
| KT-22 | Voucher, dòng đợt phát lặp | **Xác nhận, nâng lên Medium** (V13, T11–T13). **Đóng ở lần kiểm lại BCNF** (B13); sửa `dong_dot_phat` bằng UPDATE thuộc KT-36 | Có bất thường chạy được |
| KT-23 | Thuộc tính suy diễn chưa quyết định | **Đã quyết định**: cột sinh, cache, view. Phần BCNF hình thức chuyển sang KT-53 | – |
| KT-24 | Ảnh chụp chưa ghi rõ | **Đã giải quyết**: thiết kế ghi "Chép từ giá hiện hành" | – |
| KT-25 | Khóa thông minh | **Đóng** (7.6; trước: còn một phần). Phụ thu dùng `khu_vuc.la_phong_rieng`; mã lô trùng bị chặn, có quy tắc đặt mã | – |
| KT-30 | NFR-07 và F1.0.6 | **Đóng** (7.6; trước: còn mở). NFR-07 sửa theo bảng `tham_so` | – |
| KT-31 | Phụ kiện ngoài bảng giá | **Đã giải quyết** (`ten_ngoai_bang_gia`, `trang_thai_duyet`); còn thiếu vật tư (KT-62) | – |
| KT-32 | Khóa bảng liên kết | **Đã giải quyết** | – |

## 7.3. Kiểm lại sau sửa nhóm A (bản `46ff62c`)

**Cách kiểm**

1. Dựng CSDL mới từ `schema.sql` và `seed.sql` của commit `46ff62c` bằng `sqlite3` 3.50.1 (`-bail`). Đổi tên một bảng tạm để SQLite phân tích lại toàn bộ schema: mọi trigger và view biên dịch được. `integrity_check` ok, `foreign_key_check` rỗng. Schema có 287 trigger, 124 chỉ mục khai báo.
2. Chạy lại `run_bcnf_tests.py`: **39/39 đạt** ([ket-qua-ca-thu-bcnf.txt](phu-luc-kiem-toan-csdl/ket-qua-ca-thu-bcnf.txt)). Hai chỗ sửa ca thử:
   - fixture ghi `ngay_dang_ky` dạng ngày; cột này là thời điểm, nay có CHECK nên ghi `'2026-11-01 10:00:00'`;
   - B14a, B14b lập một cọc mới còn `Đang giữ` cho đặt bàn 3, vì phiếu cọc 1 đã trừ vào hóa đơn P02 và nay chỉ được hoàn cọc đang giữ.
3. Chạy `run_nhom_a_tests.py` (mới): **62/62 đạt** ([ket-qua-ca-thu-nhom-a.txt](phu-luc-kiem-toan-csdl/ket-qua-ca-thu-nhom-a.txt)). Ca "chặn" chỉ đạt khi lỗi chứa đúng mã quy tắc mong đợi, không nhận một lỗi bất kỳ. Có 8 ca "nhận" để chắc thao tác hợp lệ không bị chặn nhầm. Bất biến kịch bản (B05 1.018.000, P02 4.927.000, ca B −20.000, tồn bia bằng tổng sổ cái) giữ nguyên.

**Kết quả từng mã**

| Mã | Cách sửa | Ca thử | Kết luận |
| --- | --- | --- | --- |
| KT-34 | Trigger `BEFORE INSERT` buộc trạng thái đầu cho 11 chứng từ: hóa đơn `Tạm`, chốt ca `Chờ nhận`, báo cáo ngày `Chưa chốt`, hoàn tiền, hoàn cọc, giảm giá `Chờ duyệt`, phiếu xuất `Chờ xác nhận`, thu cọc `Đang giữ`, voucher `Còn hiệu lực`, hủy món, dòng kiểm kê. Seed lập phiếu giá, chốt ca, báo cáo ngày ở trạng thái đầu rồi mới chuyển | A34a … A34e | Đóng |
| KT-35 | Khóa sau trạng thái cuối: khoản thanh toán, hoàn tiền và dòng hoàn, chốt ca và dòng chốt ca, hủy món, giờ máy chấm công, định mức đã duyệt, `bao_cao_ngay_pttt`, thu cọc, hoàn cọc, dòng kiểm kê, giảm giá, đổi ca, phiếu và dòng xuất, dòng và phiếu nhập đã ghi sổ, phiếu và dòng điều chỉnh; 9 bảng nhật ký chỉ thêm. Chặn xóa thêm 29 bảng, xóa có điều kiện 9 bảng (nháp, chưa chốt, chưa dùng): từ 49 lên 87 trigger chặn xóa | A35a … A35m | Đóng |
| KT-36 | Bản `BEFORE UPDATE` cho các trigger chỉ kiểm INSERT ở danh sách 7.1, cộng các ràng buộc phía bảng cha: không đổi loại nguyên liệu đã dùng, mã vai trò, mã vị trí, giờ ca đã có lịch, loại xếp của khu còn đặt bàn chờ, nội dung voucher đã phát. Thời gian chuẩn của món chỉ đổi qua đề xuất đã duyệt | A36a … A36e | Đóng |
| KT-37 | `v_gia_ban` đã lọc `Đã ban hành` từ đợt BCNF. Thêm khóa `gia_ban` (thêm, sửa) và số phiếu, ngày hiệu lực khi phiếu đã ban hành | A37a, A37b | Đóng |
| KT-38 | Trigger cache tính lại từ nguồn (không cộng dồn); `so_luong_huy`, `so_luong_tra_lai` cập nhật từ `huy_mon`, `tra_lai_do_uong`. Chặn sửa thẳng mọi cột cache khi khác tổng nguồn; giá vốn chỉ đổi cùng `nguyen_lieu.gdk_da_ap_id` (cột mới: giao dịch kho áp gần nhất). `giu_ton.luong_giu` = số lượng × định mức hiệu lực lúc giữ | A38a … A38d | Đóng |
| KT-39 | Cọc decor bằng tỷ lệ × phí; thu cọc bằng tiền cọc; hoàn cọc bằng tiền đã thu, chỉ khi đang giữ; tổng hoàn ≤ tổng cộng, dòng hoàn đúng hóa đơn, không vượt số lượng và số đã trả; điểm tích, trừ, đổi đúng chứng từ; tỷ lệ giảm khớp tạm tính order; xuất bán, hao hụt, hoàn nhập theo định mức đã giữ; thanh toán kiểm phí decor và trừ cọc (QT-HD-09) | A39a … A39i | **Thu hẹp.** Còn T47: `dong_kiem_ke.ton_so_sach` phải bằng tồn sổ sách lúc đếm, nhưng seed chụp số theo biểu mẫu (174) khác sổ cái của seed. Bật quy tắc này thì seed lỗi, nên làm cùng KT-59 |
| KT-51 | CHECK giờ ca `00:00`–`23:59` | A51, A51b, A51c | Đóng |
| KT-54 | `UNIQUE (viec_decor_id, thu_tu)` cho `hang_muc_decor` | A54, S54 | Đóng |
| KT-55 | 179 CHECK định dạng trên 80 bảng: `date(x) IS x`, `datetime(x) IS x`, `HH:MM`, `YYYY-MM`; `tham_so` theo `kieu`; miền `vai_cu`, `vai_moi`; tiền, điểm, số lần không âm | A55a … A55d | Đóng |
| KT-56 | Trigger chuyển trạng thái: dòng order chỉ đi tới, hai trạng thái hủy đúng giai đoạn; voucher theo vòng đời, `Đã dùng` khi hóa đơn đã thanh toán đúng tiền giảm; nhân viên `Đang làm` không có ngày nghỉ đã qua | A56a … A56e | Đóng |
| KT-57 | Thêm `db/ket-noi.sql` (bật khóa ngoại, `trusted_schema = OFF`, dừng nếu chưa bật). Không dùng trigger: trigger đọc `pragma_foreign_keys` bị SQLite từ chối khi `trusted_schema = OFF` (mặc định của `sqlite3` 3.50.1), và khi đó mọi lệnh ghi đều lỗi | S57 | **Thu hẹp.** Còn chờ mã mở kết nối của backend chạy tệp này |
| KT-58 | 100 chỉ mục cho cột khóa ngoại chưa có (bỏ `tao_boi`, `sua_boi`, cột trỏ `nhan_vien`); khóa ngoại hai cột (nguyên liệu, lô) dùng chỉ mục hai cột | S58 | Đóng |
| KT-66 | `ban_lien_ke` lưu một chiều (`CHECK (ban_id < ban_lien_ke_id)`), trigger ghép bàn xét theo cặp đã sắp, view `v_ban_lien_ke` cho cả hai chiều. Nhật ký thao tác, thông báo kiểm tên bảng có thật và có đủ cặp (bảng, id) | A66a … A66d | Đóng |

**Ghi chú về ca thử cũ.** B07 và B12a nay bị chặn bởi khóa chứng từ (KT-35) trước khi tới ràng buộc BCNF mà ca thử nhắm. Kết quả vẫn đúng: thao tác sai bị chặn.

## 7.4. Kiểm lại sau sửa đồng bộ và thanh toán (CSDL `4e88101`, giao diện `906b7ce`)

Cách kiểm ở 4.8. Ca D01 … D51 và S2 … S9 ở [ket-qua-ca-thu-dong-bo.txt](phu-luc-kiem-toan-csdl/ket-qua-ca-thu-dong-bo.txt).

| Mã | Cách sửa | Ca thử | Kết luận |
| --- | --- | --- | --- |
| KT-40, KT-02 | Trigger `trg_hoa_don_sau_thanh_toan` (AFTER UPDATE `Tạm` → `Đã thanh toán`), cùng câu lệnh UPDATE nên nguyên tử: (1) cộng `giu_ton.luong_da_xuat` trước, rồi ghi `giao_dich_kho` `Xuất bán` theo định mức đã chép; hàng có hạn chia lô theo hạn sử dụng tăng dần (khoảng chồng nhau giữa lũy kế nhu cầu và lũy kế tồn lô), bỏ lô `Hết hạn`; thiếu tồn ở lô còn hạn thì báo `QT-KH-08` và hủy cả lần thanh toán; (2) tích điểm, hạn theo chính sách; (3) voucher `Đã dùng`; (4) cọc `Đã trừ vào hóa đơn`; (5) đóng order khi mọi dòng đã nằm đủ trên hóa đơn đã thanh toán và không còn hóa đơn `Tạm` (`v_dong_order_chua_tinh_tien`). `trg_hoa_don_thanh_toan` thêm kiểm điểm cộng đúng công thức và có giờ thanh toán. `trg_order_dong_kiem` chặn đóng order tay khi chưa tính tiền đủ. Trạng thái bàn: mở, chuyển, ghép, bỏ ghép, đóng order tự đổi; `trg_ban_trang_thai` chặn bàn lệch order. Seed bỏ 6 nhóm lệnh làm tay (xuất bán, giữ tồn, cọc, đóng order, bàn của B05 và P02): trigger ghi ra đúng 6 dòng xuất bán, đúng lô như biểu mẫu (S8) | D01 … D16, S8, S9 | Đóng |
| KT-41 | Ô PIN trên F1.0.1 | 4.8 | Đóng |
| KT-61 | Trộn `main` vào `database` (commit `5b2c563`), BFD 78 lá | 4.8 | Đóng |
| KT-62 | 27 cột và bảng `phu_thu_khu_vuc` cho 19 lá Đ\* và phần trường của các lá KĐ; 3 chỉ mục khóa ngoại mới | D49 … D51, S58 | Đóng |
| KT-63 | F1.0.6 thêm 8 tham số, sửa giờ đóng bếp | 4.8 | Đóng |
| KT-65 | Bảng `order_ban_ghep`, view `v_ban_dang_mo` | D17 … D21 | Đóng |
| KT-67 | Trạng thái, lý do từ chối của định mức | D22 … D26 | Đóng |
| KT-68 | `Nháp` cho phiếu nhập, phiếu xuất, phiếu điều chỉnh, chính sách điểm, đợt phát voucher | D27 … D35 | Đóng |
| KT-69 | Trả lại, rút lại, đếm lại có người và lý do cho phiếu xuất, dòng kiểm kê, chốt ca, đổi ca, việc decor, lịch ca tuần | D36 … D43, D46 | Đóng |
| KT-70 | `Chờ người nhận`, `thoi_diem_dong_y` của phiếu đổi ca | D44, D45 | Đóng |
| KT-71 | `thong_bao.da_huy`, `thoi_diem_huy` | D47, D48 | Đóng |

**Ghi chú.** Seed cũng đổi để đi đúng vòng đời mới: định mức lập `Chờ duyệt` rồi chủ quán duyệt; chính sách điểm lập `Nháp`, ghi ngưỡng rồi ban hành; phiếu nhập, phiếu điều chỉnh chuyển trạng thái trước khi ghi sổ; phiếu đổi ca qua bước người nhận đồng ý; việc decor có giờ báo xong. Giờ người nhận đồng ý (09:20 12/11) và giờ báo xong decor (18:20 15/11) là giả định. Bất biến kịch bản S2 … S7 giữ nguyên.

## 7.5. Kiểm lại sau sửa dữ liệu mẫu và tài liệu thiết kế (commit ngay sau `39e6417`)

Dựng CSDL mới từ `schema.sql`, `seed.sql`: `integrity_check` ok, `foreign_key_check` rỗng, 103 bảng, 325 trigger (thêm 2). Chạy bốn bộ ca thử: kịch bản 28/28 ([ket-qua-ca-thu-kich-ban.txt](phu-luc-kiem-toan-csdl/ket-qua-ca-thu-kich-ban.txt)), đồng bộ 57/57, nhóm A 62/62, BCNF 39/39.

| Mã | Cách sửa | Ca thử | Kết luận |
| --- | --- | --- | --- |
| KT-59 | Seed ghi đủ 62 hóa đơn ngày 14/11, theo đúng thứ tự thời gian quanh bàn B05. Tính từ chứng từ: 218 khách, tạm tính 49.060.000, giảm 1.240.000 (KM-11 19 hóa đơn, ngoài chương trình 3), phụ thu 980.000, hoàn 150.000 (HT-20261114-01, bàn S07), doanh thu thuần 48.650.000; tiền theo phương thức khớp cả hai ca. Tồn bia lúc đếm 174, sau điều chỉnh 172. Số món bán, số món và số lần trễ theo nơi làm, 9 lần gọi bị chặn, 6 lần hủy 410.000 đều khớp mẫu 05 | K01 … K23 | Đóng |
| KT-39 (T47) | Trigger `trg_dong_kiem_ke_anh_chup_them`, `trg_dong_kiem_ke_anh_chup_sua`: ảnh chụp tồn bằng tổng sổ cái của nguyên liệu, hoặc của lô, đến giờ đếm | T47a … T47e | Đóng |
| KT-60 | Thiết kế 6.5 viết theo SQLite (`BEGIN IMMEDIATE`, `changes()`, WAL), bỏ `UPDLOCK`, `READ_COMMITTED_SNAPSHOT`. Mục 11 bỏ việc viết script đã xong, đóng vấn đề 21. 6.3 ghi ba cột hóa đơn vẫn sửa được sau thanh toán và thêm ràng buộc ảnh chụp. Sửa kèm: phần mở đầu, 6.4, 7.10, `v_dinh_muc_hien_hanh` ở mục 9, 10.4, 10.6, 13.4 | Đọc tài liệu | Đóng |
| KT-61 | Kiểm lại: BFD nhánh `database` có 78 lá, có F1.4.15 và F1.6.10 | Đếm lá | Vẫn đóng |
| KT-63 | Kiểm lại: giá trị trên màn F1.0.6 khớp `tham_so`, giờ đóng bếp 23:30 | Đọc mã | Vẫn đóng |

**Phần giả định và giới hạn của seed**

- Biểu mẫu chỉ ghi chi tiết bàn B05 và phiếu hoàn bàn S07. Bàn, giờ, số khách, món của 61 hóa đơn còn lại là giả định, chia sao cho khớp số tổng. Seed thêm 35 món giả định, vì 10 món có số bán trong biểu mẫu chỉ cộng được 25.458.000 đồng trên 49.060.000.
- `v_mon_ban_chay` trừ giảm giá phân bổ, mẫu 05 ghi doanh thu món theo giá gộp. Số lượng khớp, doanh thu từng món thấp hơn phần giảm.
- Mẫu 05 xếp mực nướng (7 đĩa) hạng 6, nhưng mẫu 02 cho 8 đĩa lạc rang tỏi (4 túi đậu phộng). Seed theo mẫu 02, nên lạc rang đứng trên mực. Chưa sửa biểu mẫu.
- Hai lần giảm giá với lý do "khách quen" ghi nhóm lý do `Khác` kèm chi tiết, vì danh sách lý do không còn "khách quen" (QT-KQ-04).
- Bốn bảng vẫn trống: `ds_ban_chay`, `dong_ds_ban_chay` vì chưa đủ 7 ngày đã chốt (QT-BC-06); `order_ban_ghep`, `dong_order_tach` vì kịch bản không có ghép, tách bàn. Hai cơ chế sau: ghép bàn có ca thử D17 … D20, dòng tách chưa có ca thử riêng.
- Dòng kiểm kê hàng có hạn sử dụng không ghi lô là đúng thiết kế 7.10: mẫu 02 đếm cả nguyên liệu, lô bị trừ ghi ở `dong_dieu_chinh.ma_lo`.
- Tiệc P02 ngày 15/11 cần 1,0 kg ngô mà cuối ngày 14/11 còn 0,8 kg, nên seed thêm phiếu nhập PN-20261115-01 (giả định).

**Sửa ca thử theo seed mới.** Ca D01 … D11 nhập thêm một lô bia và thịt ngày 16/11 rồi mới thử; S8 chỉ xét hóa đơn B05, P02 và theo lô mới; S6 có thêm đặt phòng P03; hai ca nhóm A tra dòng xuất bia của B05 theo dòng hóa đơn, không theo id cố định.

## 7.6. Kiểm lại sau sửa ba mã cũ KT-21, KT-25, KT-30 (commit ngay sau `39e6417`)

Dựng CSDL mới: `integrity_check` ok, `foreign_key_check` rỗng, 103 bảng, 334 trigger (thêm 9), thêm 1 chỉ mục và 1 view. Chạy bộ mới `run_ma_cu_tests.py`: **24/24 đạt** ([ket-qua-ca-thu-ma-cu.txt](phu-luc-kiem-toan-csdl/ket-qua-ca-thu-ma-cu.txt)). Bốn bộ cũ vẫn đạt: kịch bản 28/28, đồng bộ 57/57, nhóm A 62/62, BCNF 39/39.

| Mã | Cách sửa | Ca thử | Kết luận |
| --- | --- | --- | --- |
| KT-21 | Chống trùng giờ khi sửa dòng lịch đã có từ KT-36, kiểm lại bằng C09. Chỉ mục duy nhất: mỗi ca mỗi ngày tối đa một người có quyền xếp bàn. Khi gửi duyệt và khi duyệt lịch tuần: mỗi ca A, B đã có người phải đúng một người phụ trách bàn, một người thanh toán, đúng số thu ngân của định biên. Lịch lập ở `Nháp`, chủ quán duyệt. Đổi vai, khu vực trong ca chỉ qua `dieu_chuyen_trong_ca`: do quản lý ca ghi, đúng giá trị cũ, trigger tự cập nhật `phan_ca`, dòng đã ghi không sửa | C01 … C17 | Đóng |
| KT-25 | Mã lô trùng bị chặn kèm câu báo cách đặt mã cho lần nhập sau trong ngày; mã viết hoa, không khoảng trắng thừa. QT-KH-07 thêm quy tắc này, QT-HD-03 đổi "khu P" thành khu phòng riêng. Phụ thu xét theo `khu_vuc`, không theo chữ cái của mã bàn | C18 … C21 | Đóng |
| KT-30 | NFR-07 sửa thành lưu trong cơ sở dữ liệu, sửa ở F1.0.6, có nhật ký. Trigger chỉ cho chủ quán sửa `tham_so` và tự ghi nhật ký giá trị cũ, mới | C22 … C24 | Đóng |

**Giới hạn**

- Ca chưa xếp ai không bị chặn khi duyệt, chỉ hiện ở `v_lich_ca_thieu_nguoi`. Seed là trích lịch theo mẫu 04 nên view này vẫn báo thiếu nhiều ca.
- Sau khi duyệt, đổi ca có thể làm một ca tạm thiếu người phụ trách bàn (dòng cũ `Đã đổi`, dòng mới chưa ghi). CSDL chặn có hai người, không chặn thiếu; backend ghi hai bước trong một giao dịch.
- Seed thêm Đặng Thu Hằng phụ trách bàn ca B 15/11 *(giả định)*, vì ca này trước đó chỉ có thu ngân thanh toán.
- Quy tắc mã lô trong ngày là *(đề xuất)*, cần nhóm xác nhận.

---

# PHẦN 8 – Những vấn đề chưa xác minh

| # | Nội dung | Nguyên nhân | Còn thiếu | Ảnh hưởng đến kết luận |
| --- | --- | --- | --- | --- |
| 1 | Giao dịch mục 7 (19 luồng) có đúng và rollback đủ không | Không có backend | Mã ứng dụng, kiểm thử | Thanh toán 7.7 đã kiểm trên CSDL (trigger, D01 … D16). 18 luồng còn lại: ràng buộc dữ liệu có trigger, trình tự thao tác chưa kiểm được |
| 2 | Xử lý theo giờ mục 8 (16 việc) | Không có bộ lập lịch | Mã job | Trạng thái lô, voucher, đặt bàn quá hạn chưa kiểm |
| 3 | Kiểm tra quyền theo ca (6.6) | Hàm do ứng dụng làm | Mã | QT-NV-04, 06, NFR-01 chưa kiểm |
| 4 | Đồng thời, NFR-05 | Không có hai kết nối ghi thật | Kịch bản tải | Chỉ biết SQLite khóa ghi toàn CSDL |
| 5 | SQL injection, N+1 | Không có mã truy vấn | Backend | N/A |
| 6 | T41, T50, T51 | Seed không có voucher đã dùng, dòng phù hợp, yêu cầu decor chưa tính | Dữ liệu | Kết luận về voucher và decor suy từ đọc schema, chưa chạy |
| 7 | Hai ảnh giao diện tham chiếu | Không được cung cấp | Ảnh | Phần 5 không đối chiếu ảnh |
| ~~8~~ | `hang_trong_nhom` và `thu_hang` | **Đã kết luận** ở lần kiểm lại BCNF theo QT-BC-06 (3.5.2) | – | `dong_ds_ban_chay` đạt BCNF |
| 9 | Phụ thuộc hàm `phan_ca.vi_tri_id` theo `nhan_vien.vi_tri_id` | Tài liệu không nói nhân viên có được làm ca ở vị trí khác vị trí hồ sơ không | Quy tắc nghiệp vụ | Nếu không được thì `phan_ca` thêm một vi phạm |
| ~~10~~ | KT-70, KT-71 là nghiệp vụ thật hay chỉ là chữ trên màn | **Đã kết luận:** nhóm giữ hai bước trên màn, CSDL bổ sung (7.4) | – | Hai mã đóng |

---

# PHẦN 9 – Kết luận tổng thể

| # | Khía cạnh | Đánh giá |
| --- | --- | --- |
| 1 | Database | **Tốt về cấu trúc và ràng buộc** (bản `4e88101`). Đủ bảng cho 78 lá, có sổ cái chỉ thêm. Chứng từ khóa sau trạng thái cuối, cache khớp nguồn, quy tắc tiền liên bảng có trigger; thanh toán tự làm hậu điều kiện trong một câu lệnh (62/62 ca thử nhóm A, 57/57 ca thử đồng bộ). Dữ liệu mẫu khớp biểu mẫu ngày 14/11 (28/28 ca thử kịch bản). Còn bật khóa ngoại ở backend (KT-57) |
| 2 | BCNF | **Đạt sau chuẩn hóa** (bản `e4628b1`, 39/39 ca thử). Bản `5de8065` có 16 bảng vi phạm, 8 bảng hình thức. Phân rã lossless; phụ thuộc bị tách giữ bằng trigger. Còn điểm cột phân loại kiểu con để nhóm chốt (3.5.4) |
| 3 | Đồng bộ BFD – UI – DB (theo chức năng) | **Đồng bộ hoàn toàn: 78/78 lá** (bản `4e88101`, `906b7ce`; Phần 4.8). Bản kiểm toán: 43 Đ, 19 Đ\*, 16 KĐ |
| 4 | Business Logic | **Một phần ở CSDL.** Thanh toán 7.7 do trigger làm trọn. 18 giao dịch khác và 16 xử lý theo giờ mới ở tài liệu, chờ backend |
| 5 | UI/UX | Theo báo cáo giao diện, cộng 4 điểm do dữ liệu ở Phần 5 |
| 6 | Toàn hệ thống | **Giai đoạn thiết kế.** Chưa chạy được luồng nghiệp vụ đầu–cuối nào trên dữ liệu thật |

**Thứ tự ưu tiên khắc phục**

Đã xong ở lần sửa nhóm A (`46ff62c`): KT-34 … KT-38, KT-51, KT-54, KT-55, KT-56, KT-58, KT-66. Đã xong ở lần sửa đồng bộ và thanh toán (`4e88101`, `906b7ce`): KT-02, KT-40, KT-41, KT-61 … KT-63, KT-65, KT-67 … KT-71. Đã xong ở lần sửa dữ liệu mẫu (7.5): KT-39, KT-59, KT-60. Đã xong ở lần sửa ba mã cũ (7.6): KT-21, KT-25, KT-30.

1. **Medium**
   - KT-57: mã mở kết nối của backend chạy `db/ket-noi.sql`.

---

# Phụ lục A – Hồ sơ BCNF 100 bảng

*Hồ sơ này là của bản `5de8065`. Kết luận của bản `e4628b1` sau chuẩn hóa ở Phần 3.5.*

Viết tắt: **Đ** đạt BCNF; **VP** vi phạm; **HT** vi phạm hình thức; **?** chưa đủ căn cứ. Cột "Phụ thuộc khác" ghi FD ngoài khóa có căn cứ; "–" là không có. "Cache" là dư thừa liên bảng, không ảnh hưởng BCNF của bảng. "Chép" là ảnh chụp, không là FD.

**3.1 Danh mục và hệ thống**

| # | Bảng | Mục đích | Khóa ứng viên | Phụ thuộc khác | KL |
| ---: | --- | --- | --- | --- | --- |
| 1 | `tham_so` | Tham số F1.0.6 | {ma} | – | Đ |
| 2 | `khu_vuc` | Khu, loại xếp | {id}, {ma} | – | Đ |
| 3 | `ban` | Bàn, QR | {id}, {ma}, {ma_qr} | – | Đ |
| 4 | `ban_lien_ke` | Bàn ghép được | {ban_id, ban_lien_ke_id} | – (lưu hai chiều, KT-66) | Đ |
| 5 | `vi_tri` | Vị trí công việc | {id}, {ma} | – | Đ |
| 6 | `ca_lam_viec` | Ca A, B, kho, bếp trưởng | {id}, {ma} | giờ BĐ, giờ KT → `qua_nua_dem` | VP |
| 7 | `dinh_bien` | Số người tối thiểu | {ca, vi_tri, loai_ngay} | – | Đ |
| 8 | `phuong_thuc_tt` | Phương thức TT | {id}, {ma} | – | Đ |
| 9 | `nhat_ky_thao_tac` | Nhật ký | {id} | – | Đ |
| 10 | `thong_bao` | Thông báo | {id} | – | Đ |

**3.2 Nhân viên**

| # | Bảng | Mục đích | Khóa ứng viên | Phụ thuộc khác | KL |
| ---: | --- | --- | --- | --- | --- |
| 11 | `nhan_vien` | Hồ sơ | {id}, {ma}, {so_cccd} | – (trạng thái theo ngày hiện tại, không là FD) | Đ |
| 12 | `tai_khoan` | Tài khoản cá nhân và máy | {id}, {ten_dang_nhap}, {nhan_vien_id} | `loai_may` → `vai_tro_id`, `loai` | VP |
| 13 | `vai_tro` | 6 vai trò | {id}, {ma} | – | Đ |
| 14 | `phan_quyen` | Tài khoản – vai trò | {tai_khoan_id, vai_tro_id} | – | Đ |
| 15 | `thiet_bi` | Thiết bị của máy | {id}, {ma}, {ma_dinh_danh} | – | Đ |
| 16 | `vi_tri_nhan_may` | Máy – vị trí | {tai_khoan_id, vi_tri_id} | – | Đ |
| 17 | `luot_truc_may` | Lượt trực | {id} | `phan_ca_id` → `nhan_vien_id` | VP |
| 18 | `phieu_dang_ky_ca` | Đăng ký ca | {id}, {nhan_vien_id, tuan_bat_dau} | (`thoi_diem_gui`, `tuan_bat_dau`) → `dung_han` (STORED) | HT |
| 19 | `dong_dang_ky_ca` | Dòng đăng ký | {phieu, ngay, ca} | – | Đ |
| 20 | `lich_ca_tuan` | Lịch tuần | {id}, {tuan_bat_dau} | – | Đ |
| 21 | `phan_ca` | Dòng lịch | {id} | `ngay` → `lich_ca_tuan_id` | VP |
| 22 | `dieu_chuyen_trong_ca` | Điều chuyển | {id} | – (vai cũ, khu cũ là chép) | Đ |
| 23 | `phieu_doi_ca` | Đổi ca | {id}, {so_phieu} | `phan_ca_nhan_id` → `nguoi_nhan_id` | VP |
| 24 | `danh_sach_dong_quan` | Danh sách đóng quán | {id}, {ngay_kd} | – | Đ |
| 25 | `dong_dong_quan` | Người, việc | {ds, nhan_vien, viec} | – | Đ |
| 26 | `cham_cong` | Chấm công | {id}, {phan_ca_id} | – (phút là cache theo ca) | Đ |

**3.3 Thực đơn**

| # | Bảng | Mục đích | Khóa ứng viên | Phụ thuộc khác | KL |
| ---: | --- | --- | --- | --- | --- |
| 27 | `nhom_mon` | Nhóm món | {id}, {ma} | – | Đ |
| 28 | `mon` | Món | {id}, {ma} | – | Đ |
| 29 | `phieu_ban_hanh_gia` | Phiếu giá | {id}, {so_phieu} | – | Đ |
| 30 | `gia_ban` | Dòng giá | {id}, {mon, hieu_luc_tu}, {phieu, mon} | `phieu` → `hieu_luc_tu` | VP |
| 31 | `dinh_muc` | Định mức | {id}, {mon, nl, hieu_luc_tu} | – | Đ |
| 32 | `nhat_ky_trang_thai_mon` | Lịch sử tạm ngưng | {id} | – | Đ |
| 33 | `de_xuat_thoi_gian_chuan` | Đề xuất | {id} | – (phút hiện tại là chép) | Đ |

**3.4 Kho**

| # | Bảng | Mục đích | Khóa ứng viên | Phụ thuộc khác | KL |
| ---: | --- | --- | --- | --- | --- |
| 34 | `nguyen_lieu` | Nguyên liệu | {id}, {ma} | – (cache) | Đ |
| 35 | `quy_doi_dvt` | Quy đổi | {nl, dvt_nhap} | – | Đ |
| 36 | `nha_cung_cap` | NCC | {id}, {ma} | – | Đ |
| 37 | `ncc_nguyen_lieu` | NCC – NL | {ncc, nl} | – | Đ |
| 38 | `lo_hang` | Lô | {id}, {nl, ma_lo}, {dong_nhap_id} (chưa khai báo) | – | Đ (thiếu khóa, KT-54) |
| 39 | `phieu_de_nghi_nhap` | Đề nghị nhập | {id}, {so_phieu} | – | Đ |
| 40 | `dong_de_nghi_nhap` | Dòng đề nghị | {phieu, nl} | – | Đ |
| 41 | `phieu_nhap` | Phiếu nhập | {id}, {so_phieu} | – (cache) | Đ |
| 42 | `dong_nhap` | Dòng nhập | {id} | 3 cột STORED | HT |
| 43 | `phieu_xuat` | Phiếu xuất, hủy | {id}, {so_phieu} | – (cache) | Đ |
| 44 | `dong_xuat` | Dòng xuất | {id} | `lo` → `nl`; `gia_tri` STORED | VP |
| 45 | `bien_ban_kiem_ke` | Biên bản | {id}, {so_bien_ban} | – | Đ |
| 46 | `dong_kiem_ke` | Dòng kiểm kê | {id} | `lo` → `nl`; `chenh_lech` STORED | VP |
| 47 | `phieu_dieu_chinh` | Phiếu điều chỉnh | {id}, {so_phieu}, {dong_kiem_ke_id} | – | Đ |
| 48 | `dong_dieu_chinh` | Dòng điều chỉnh | {id} | `lo`, `dong_nhap`, `dong_xuat` → `nl`; `thay_doi_ton` | VP |
| 49 | `giu_ton` | Giữ tồn | {dong_order, nl} | `luong_con_giu` STORED | HT |
| 50 | `giao_dich_kho` | Sổ cái kho | {id} | `lo` → `nl`; `gia_tri` STORED | VP |
| 51 | `nhat_ky_het_ton` | Hết tồn | {id} | – | Đ |

**3.5 Bàn, đặt bàn và decor**

| # | Bảng | Mục đích | Khóa ứng viên | Phụ thuộc khác | KL |
| ---: | --- | --- | --- | --- | --- |
| 52 | `dat_ban` | Đặt bàn | {id}, {so_phieu} | `ban_id` → `loai_ban`; `khu_vuc_mong_muon_id` → `loai_ban` | VP |
| 53 | `goi_decor` | Gói | {id}, {ma} | – | Đ |
| 54 | `vat_tu_goi` | Vật tư gói | {goi, nl} | – | Đ |
| 55 | `hang_muc_goi_decor` | Hạng mục mẫu | {goi, thu_tu} | – | Đ |
| 56 | `phu_kien_decor` | Phụ kiện | {id}, {ma} | – | Đ |
| 57 | `yeu_cau_decor` | Yêu cầu decor | {id}, {so_phieu}, {dat_ban_id} | – (cọc theo tham số) | Đ |
| 58 | `yc_decor_phu_kien` | Phụ kiện chọn | {id} | – | Đ |
| 59 | `lich_su_doi_decor` | Lịch sử đổi | {id} | – | Đ |
| 60 | `viec_decor` | Việc decor | {id}, {yeu_cau_decor_id} | – | Đ |
| 61 | `phan_cong_decor` | Giao việc | {viec, nv} | – | Đ |
| 62 | `hang_muc_decor` | Hạng mục | {id}, {viec, thu_tu} (chưa khai báo) | – | Đ (thiếu khóa) |
| 63 | `anh_xac_nhan_decor` | Ảnh | {id} | – | Đ |

**3.6 Gọi món**

| # | Bảng | Mục đích | Khóa ứng viên | Phụ thuộc khác | KL |
| ---: | --- | --- | --- | --- | --- |
| 64 | `don_goi_mon` | Order | {id}, {so_order}, {dat_ban_id} | – | Đ |
| 65 | `lich_su_ban_order` | Lịch sử bàn | {id} | – | Đ |
| 66 | `dong_order` | Dòng order | {id} | `so_luong_tinh` STORED | HT |
| 67 | `huy_mon` | Hủy món | {id} | – | Đ |
| 68 | `tra_lai_do_uong` | Trả lại | {id} | – | Đ |
| 69 | `nhat_ky_goi_bi_chan` | Gọi bị chặn | {id} | – | Đ |

**3.7 Hóa đơn và thanh toán**

| # | Bảng | Mục đích | Khóa ứng viên | Phụ thuộc khác | KL |
| ---: | --- | --- | --- | --- | --- |
| 70 | `chuong_trinh_giam_gia` | Chương trình | {id}, {ma} | – | Đ |
| 71 | `ctgg_nhom_mon` | Phạm vi nhóm | {ct, nhom} | – | Đ |
| 72 | `ctgg_mon` | Phạm vi món | {ct, mon} | – | Đ |
| 73 | `phu_thu` | Phụ thu | {id}, {ma} | – | Đ |
| 74 | `ngay_le` | Ngày lễ | {ngay} | – | Đ |
| 75 | `hoa_don` | Hóa đơn | {id}, {so_hoa_don} | `voucher` → `khach`; (`ct`, `voucher`) → `loai_uu_dai`; 2 STORED | VP |
| 76 | `dong_hoa_don` | Dòng hóa đơn | {id}, {hoa_don, dong_order} | `dong_order` → `don_gia`; `thanh_tien` STORED | VP |
| 77 | `khoan_thanh_toan` | Khoản TT | {id} | `tien_thua` STORED | HT |
| 78 | `de_nghi_giam_gia` | Đề nghị giảm | {id} | – | Đ |
| 79 | `phieu_hoan_tien` | Hoàn tiền | {id}, {so_phieu} | – | Đ |
| 80 | `dong_hoan` | Dòng hoàn | {id} | – | Đ |
| 81 | `phieu_thu_coc` | Thu cọc | {id}, {so_phieu} | – | Đ |
| 82 | `phieu_hoan_coc` | Hoàn cọc | {id}, {so_phieu}, {phieu_thu_coc_id} | ∅ → `du_dieu_kien_hoan` | HT |
| 83 | `phieu_chot_ca` | Chốt ca | {id}, {so_phieu}, {phan_ca_id} | `chenh_lech` STORED | HT |
| 84 | `dong_chot_ca` | Dòng chốt | {phieu, pttt} | 4 khoản → `so_he_thong`; `chenh_lech` STORED | VP |

**3.8 Khách hàng thân thiết**

| # | Bảng | Mục đích | Khóa ứng viên | Phụ thuộc khác | KL |
| ---: | --- | --- | --- | --- | --- |
| 85 | `tai_khoan_khach` | Thành viên | {id}, {ma_thanh_vien}, {sdt} | – (cache) | Đ |
| 86 | `chinh_sach_diem` | Chính sách | {id}, {hieu_luc_tu} | – | Đ |
| 87 | `hang_thanh_vien` | Hạng | {id}, {ma}, {thu_tu} | – | Đ |
| 88 | `nguong_hang` | Ngưỡng | {cs, hang}, {cs, chi_tieu} | – | Đ |
| 89 | `lich_su_hang` | Lịch sử hạng | {id}, {khach, ky_xet} | `ky_xet` → `chinh_sach_diem_id` | VP |
| 90 | `giao_dich_diem` | Sổ điểm | {id} | – (khách lặp liên bảng) | Đ |
| 91 | `mau_voucher` | Mẫu | {id}, {ma} | – | Đ |
| 92 | `voucher` | Voucher | {id}, {ma_voucher} | `dot` → `mau` | VP |
| 93 | `dot_phat_voucher` | Đợt phát | {id}, {so_dot} | – | Đ |
| 94 | `dong_dot_phat` | Dòng đợt | {dot, khach}, {voucher_id} | – (lặp liên bảng) | Đ |
| 95 | `ma_xac_nhan_sms` | Mã SMS | {id} | – | Đ |

**3.9 Báo cáo**

| # | Bảng | Mục đích | Khóa ứng viên | Phụ thuộc khác | KL |
| ---: | --- | --- | --- | --- | --- |
| 96 | `bao_cao_ngay` | Báo cáo ngày | {ngay_kd} | 6 chỉ tiêu → `doanh_thu_thuan` (có CHECK) | HT |
| 97 | `bao_cao_ngay_pttt` | Theo PTTT | {ngay, pttt} | – | Đ |
| 98 | `ghi_chu_bao_cao` | Ghi chú | {id} | – | Đ |
| 99 | `ds_ban_chay` | Danh sách bán chạy | {ngay_kd} | – | Đ |
| 100 | `dong_ds_ban_chay` | Dòng bán chạy | {ngay, mon}, {ngay, loai_nhom, thu_hang} | `hang_trong_nhom` chưa rõ | ? |

---

# Phụ lục B – Tái lập kiểm thử

Dùng `cmd /c` để giữ nguyên byte UTF-8. Lệnh `>` của PowerShell 5.1 ghi UTF-16, nên `sqlite3` không đọc được tệp.

```powershell
cmd /c "git show origin/database:db/schema.sql > schema.sql"
```

```powershell
cmd /c "git show origin/database:db/seed.sql > seed.sql"
```

```powershell
sqlite3 t.db ".read schema.sql"
```

```powershell
sqlite3 t.db ".read seed.sql"
```

```powershell
python -I docs/kiem-tra/phu-luc-kiem-toan-csdl/run_tests.py t.db
```

```powershell
python -I docs/kiem-tra/phu-luc-kiem-toan-csdl/run_engine_tests.py t.db
```

- Hai lệnh trên chỉ chạy được với schema ngày 12/12 (xem ghi chú ở mục Cách làm). Kết quả T01–T65 lưu ở `phu-luc-kiem-toan-csdl/ket-qua-ca-thu.txt`. `run_tests.py` dựng sẵn hai khách, một order đang mở trên B01 và một voucher, vì seed không có các dữ liệu này.
- Ca chạy tay trên bản sao `t.db`:
  - T66: `INSERT INTO phieu_doi_ca(...) VALUES('DOICA-T66',1,13,2,…)`, được nhận; chủ dòng lịch 2 là nhân viên 3.
  - T67: thêm `ban_lien_ke` (B01, B02) rồi mở order B02 ghép B01, bị chặn.
  - T69: `phieu_hoan_coc` với `du_dieu_kien_hoan = 0`, bị chặn bởi CHECK.
  - T71–T74: UPDATE, DELETE `bao_cao_ngay_pttt` ngày 14/11 và DELETE `nhat_ky_trang_thai_mon`, `nhat_ky_het_ton`, đều được nhận.
