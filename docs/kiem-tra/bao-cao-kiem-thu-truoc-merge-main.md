# Báo cáo kiểm thử trước khi gộp vào `main`

Ngày kiểm thử: 16/12/2026. Bản kiểm thử: `origin/main` tại commit `cc154f3` ("feat(frontend): noi toan bo 78 man, trang chu va thuc don voi backend that"), dựng trong thư mục tạm, không đụng thư mục làm việc.

## 1. Tình trạng các nhánh

| Nhánh | Đã nằm trọn trong `main`? |
| --- | --- |
| `database` (`4a9c04e`) | Có |
| `backend` (`4a55ad2`) | Có |
| `docs/giao-dien-he-thong` (`906b7ce`) | Có |
| `noi-backend` (`cc154f3`) | Có, trùng `main` |

`main` trên GitHub đã chứa cả ba phần CSDL, backend, giao diện (PhuPA26 gộp qua nhánh `noi-backend` ngày 16/12, kèm nối 78 màn với backend thật và 18 file backend được sửa). Không còn nhánh nào cần gộp. Nhánh `main` ở máy đang chậm 9 commit so với GitHub.

Rà repo: không có file CSDL, `.env`, `node_modules`, `dist`, file log hay khóa bí mật trong `main`. `frontend/.gitignore` và `backend/.gitignore` đã chặn các loại file này.

## 2. Kết quả

### 2.1. Cơ sở dữ liệu

| Kiểm tra | Kết quả |
| --- | --- |
| Dựng `db/ket-noi.sql` + `db/schema.sql` + `db/seed.sql` | Không lỗi. 103 bảng, 38 view, 334 trigger, 228 chỉ mục |
| `PRAGMA integrity_check`, `foreign_key_check` | `ok`, không vi phạm khóa ngoại |
| Bất biến kịch bản 14/11 | 62 hóa đơn, doanh thu thuần 48.650.000 |
| `run_bcnf_tests.py` | 39/39 |
| `run_dong_bo_tests.py` | 57/57 |
| `run_kich_ban_tests.py` | 28/28 |
| `run_ma_cu_tests.py` | 24/24 |
| `run_nhom_a_tests.py` | 62/62 |
| Năm bộ trên, chạy trên CSDL do backend dựng (thêm `backend/sql/bo-sung.sql`) | 209/210. Lệch K23 vì ca này liệt kê bảng còn trống sau seed và chưa biết bảng `lan_chay_viec` của backend; không phải lỗi |
| `run_tests.py` (T01–T65), `run_engine_tests.py` (E1–E11) | Dừng ngay ở bước dựng dữ liệu: hai bộ này viết cho schema trước khi chuẩn hóa BCNF (ghi vào cột đã bỏ `hoa_don.ban_id`, `loai_uu_dai`, `voucher_id`; `ngay_dang_ky` dạng ngày). Lỗi ở bộ ca thử, không ở CSDL (mục 3, V-4) |

### 2.2. Backend

| Kiểm tra | Kết quả |
| --- | --- |
| `pytest` (`backend/tests`) | 72/72 đạt |
| Gọi mọi đường dẫn GET (1.089 lần) với 8 vai: chủ quán, quản lý ca, phục vụ, thu ngân, bếp trưởng, máy kho, máy bar, khách, không token | Không có lỗi 5xx. Mã trả về: 200 (346), 401 (258), 403 (450), 404 (15), 409 (9), 422 (11) |
| Máy chủ thật với đăng nhập thật | Đăng nhập, mở máy, nhận máy bằng PIN, xếp bàn, gọi món, lập hóa đơn, thanh toán, khách xem điểm đều chạy |
| Luồng chưa có ca thử, chạy tay | Hoàn cọc đủ vòng (đặt phòng → thu cọc → khách hủy trước 24 giờ → lập phiếu → thu ngân tự duyệt bị chặn → quản lý ca duyệt → chi → phiếu thu `Đã hoàn`); thêm phụ thu theo ngày; tra cứu đặt bàn; thực đơn công khai |
| Rà 18 file backend do PhuPA26 sửa | Đã sửa đúng hai lỗi định dạng ngày của phần Người 1 (hạn hoàn cọc, ngày hiệu lực phụ thu). Thêm đường dẫn phục vụ giao diện (`/decor/phuc-vu`, `GET /hoan-coc`, `/app-khach/thuc-don`, `/app-khach/dat-ban/tra-cuu`, `/kho/kiem-ke/{id}/can-dem`, phát voucher cho khách chọn đích danh), che số điện thoại khách với người không phải chủ quán, đồng hồ giả lập chạy tiếp sau khi tắt máy chủ. Tài liệu chung đã ghi các thay đổi này |

### 2.3. Giao diện

| Kiểm tra | Kết quả |
| --- | --- |
| `npm ci`, `npm run build` | Thành công, 78 màn tách gói riêng |
| Đối chiếu tĩnh lời gọi API trong `frontend/src` với OpenAPI của backend | 263 lời gọi khác nhau, tất cả khớp đường dẫn và phương thức của backend (kể cả đường ghép động) |
| Mở từng màn với backend thật, theo đúng vai trong `ROLES` | 116 lượt mở của 10 vai nội bộ (chủ quán 31, quản lý ca 34, bếp trưởng 9, nhân viên 3, máy thu ngân 12, phục vụ 3, bếp 3, quầy bar 5, kho 15, chấm công 1); thêm 5 màn khách F1.8.1–F1.8.5 và 3 trang công khai. Không màn nào hiện lỗi, kẹt "Đang tải…" hay báo lỗi trong console |
| Thao tác đầu–cuối bằng giao diện | Khách gọi Lạc rang tỏi qua QR (F1.8.5) → máy phục vụ xác nhận dòng QR và yêu cầu thanh toán (F1.2.1, F1.2.2) → máy thu ngân lập hóa đơn tạm `HD-20261114-0063` và thanh toán tiền mặt (F1.5.1, F1.5.3). Kiểm CSDL: bàn B05 `Chờ dọn`, order đóng lý do `Thanh toán`, sổ cái xuất bán 0,5 kg đậu phộng lô `DP-261101`, toàn vẹn vẫn sạch |

## 3. Vấn đề phát hiện

| # | Mức | Vấn đề | Nơi | Đề xuất |
| --- | --- | --- | --- | --- |
| V-1 | Trung bình | Danh sách người được nhận máy liệt kê mọi người trong danh sách đóng quán, không lọc theo việc: máy phục vụ hiện cả quản lý ca, thu ngân, bếp trưởng, pha chế. Thiết kế CSDL 7.18 yêu cầu "với việc tương ứng"; trigger `trg_luot_truc_them` cũng không kiểm | `backend/app/quan_tri/dich_vu_dang_nhap.py`, `nguoi_co_the_truc` | Chỉ nhận người có vị trí thuộc `vi_tri_nhan_may` của máy, hoặc ánh xạ việc → máy (Thanh toán bàn cuối, Chốt ca → máy thu ngân; Kiểm kê → máy kho, quầy bar; Hủy hàng tươi cuối ngày → máy bếp) |
| V-2 | Trung bình (riêng tư, NFR-10) | `POST /app-khach/dat-ban/tra-cuu` trả các đặt bàn theo số điện thoại mà không cần OTP hay đăng nhập: ai biết số điện thoại đều xem được giờ hẹn, phòng, số khách, trạng thái | `backend/app/khach_hang/router.py` | Bắt mã OTP (mục đích mới hoặc dùng `Hủy đặt bàn`) hoặc token khách |
| V-3 | Thấp – trung bình | Dữ liệu mẫu sinh mã QR bàn ngẫu nhiên (`'QR-' \|\| hex(randomblob(6))`): mỗi lần dựng lại CSDL, mã QR đổi, QR in dán ở bàn và đường dẫn demo hết hiệu lực | `db/seed.sql`, bảng `ban` | Ghi mã QR cố định trong seed |
| V-4 | Thấp | `run_tests.py`, `run_engine_tests.py` không chạy được với schema hiện tại, trong khi báo cáo kiểm toán vẫn ghi là bộ ca thử đang dùng | `docs/kiem-tra/phu-luc-kiem-toan-csdl/` | Sửa dữ liệu dựng sẵn theo schema mới, hoặc ghi rõ là bộ cũ, thay bằng năm bộ còn lại |
| V-5 | Thấp | Đồng hồ giả lập ghi mốc vào CSDL mỗi vòng việc nền (30 giây) và chạy tiếp sau khi khởi động lại; muốn quay về `GIO_GIA_LAP` thì phải dựng lại CSDL. Khi `BAT_VIEC_TU_DONG=0` thì không ghi mốc | `backend/app/chung/dong_ho.py` (`moc_tiep_tuc`, `ghi_moc`) | Ghi vào `backend/README.md` cách quay về giờ demo |
| V-6 | Ghi chú | Trang thực đơn công khai chưa có món bán chạy: danh sách bán chạy cần đủ 7 ngày đã chốt; dữ liệu mẫu chưa có ảnh món | Dữ liệu mẫu | Đúng thiết kế; thêm dữ liệu nếu muốn demo |

Không có lỗi chặn việc dùng `main`.

## 4. Cách chạy lại

```powershell
# CSDL gốc và các bộ ca thử kiểm toán
python -I docs/kiem-tra/phu-luc-kiem-toan-csdl/run_dong_bo_tests.py <quan_nhau.db>
# Backend
cd backend; .venv\Scripts\python -m pytest -q
# Giao diện
cd frontend; npm ci; npm run build
```

## 5. Đã sửa (16/12/2026, nhánh `backend`, chưa commit)

| # | Cách sửa | Kiểm lại |
| --- | --- | --- |
| V-1 | `nguoi_co_the_truc` chỉ lấy người trong danh sách đóng quán có việc làm trên máy đó (`VIEC_THEO_MAY`: máy thu ngân nhận `Thanh toán bàn cuối`, `Chốt ca`; máy kho, quầy bar nhận `Kiểm kê`). `nhan-may` dùng chính danh sách này nên cũng bị chặn | Ca thử mới `test_nguoi_co_the_truc_theo_viec_dong_quan`: máy phục vụ, máy bếp chỉ còn người có lịch ca; máy kho thêm Đỗ Minh Tuấn, Ngô Thị Lan (Kiểm kê) |
| V-2 | Thêm mục đích OTP `Tra cứu đặt bàn` (S9 trong `backend/app/chung/bo_sung_csdl.py`, nới `CHECK` của bảng `ma_xac_nhan_sms`); `POST /app-khach/dat-ban/tra-cuu` bắt `{ sdt, maOtp }`, mã dùng lại được trong 5 phút. Màn F1.8.4: nhập số → Gửi mã → nhập mã → Xem đặt bàn | Ca thử: thiếu mã 422, mã sai 409, mã đúng 200, mã của số khác 409, quá 5 phút 409. Trên trình duyệt: gửi mã, xem, hủy, danh sách tự tải lại hiện `Đã hủy` |
| V-3 | `db/seed.sql`: 30 mã QR bàn cố định, sinh ngẫu nhiên một lần (vẫn khó đoán) | Dựng lại CSDL: 30 mã khác nhau, B05 luôn là `QR-400C2C4C9100`, `GET /app-khach/ban/QR-400C2C4C9100` trả bàn B05 |

Sau khi sửa: `pytest` 73/73; năm bộ kiểm toán CSDL đạt như cũ (gốc 210/210, bản backend 209/210 do K23 như mục 2.1); `npm run build` thành công.

## 6. Rà soát trước khi nộp (17/12/2026)

- V-4: `run_tests.py`, `run_engine_tests.py` ghi rõ là bộ cũ của lần kiểm toán 12/12, ở đầu script và trong báo cáo kiểm toán CSDL SQLite.
- README gốc liệt kê đủ tài liệu khảo sát, thiết kế, kiểm tra, mã nguồn và cách chạy.
- Thiết kế backend mục 14 và thiết kế CSDL mục 11 chuyển từ "vấn đề còn mở" sang "đã chốt", ghi cách đã làm.
- `backend/README.md` mô tả S1–S9 và lý do tách `sql/bo-sung.sql` khỏi `db/schema.sql`.
- Bỏ file cấu hình công cụ `launch.json` khỏi repo; bỏ các tham chiếu tới file ghi chú dự án đã xóa khỏi repo.
