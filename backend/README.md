# Backend – quán nhậu Sông Quê

Máy chủ FastAPI dùng chung của nhóm, đọc ghi SQLite. Thiết kế và contract API: [docs/design/thiet-ke-backend.md](../docs/design/thiet-ke-backend.md).

Có đủ 78 form:

| Module | Nhánh BFD |
| --- | --- |
| `app/quan_tri/` | F1.0 Quản trị hệ thống: đăng nhập, tài khoản, khu vực và bàn, ca, phương thức thanh toán, tham số |
| `app/ban/` | F1.1 Bàn, đặt bàn, phòng VIP và decor |
| `app/goi_mon/` | F1.2 Gọi món, bếp và bar |
| `app/thuc_don/` | F1.3 Thực đơn |
| `app/kho/` | F1.4 Kho |
| `app/hoa_don/` | F1.5 Hóa đơn và thanh toán |
| `app/nhan_vien/` | F1.6 Nhân viên |
| `app/bao_cao/` | F1.7 Báo cáo |
| `app/khach_hang/` | F1.8 Khách hàng thân thiết (app khách `/app-khach`, màn nhân viên `/khach-hang`) |
| `app/chung/`, `app/he_thong/` | Dùng chung: kết nối, đồng hồ giả lập, lỗi, đăng nhập, nhật ký, thông báo, việc tự động |

Module mới đặt trong `app/`; `main.py` tự nạp `router.py` và `viec_tu_dong.py`, không phải sửa.

## Chạy

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env          # sửa GIO_GIA_LAP nếu muốn đổi giờ demo
python tao_csdl.py              # tạo quan_nhau.db: schema + sql/bo-sung.sql + seed; đã có file thì thêm --ghi-de để xóa và tạo lại
uvicorn app.main:app --port 8080 --reload
```

- Trang thử API: <http://localhost:8080/docs>
- Đồng hồ hệ thống: <http://localhost:8080/api/he-thong/dong-ho>
- Cổng 8080 đang bận thì chạy cổng khác (`--port 8099`) và sửa `VITE_API_PROXY` của giao diện cho khớp.

### CSDL tạo từ bản trước

Máy chủ báo lỗi lúc khởi động nếu `quan_nhau.db` chưa có thay đổi S8, S9, S10. `chay.bat` tự nâng cấp trước khi bật máy chủ. Bật tay thì tắt máy chủ rồi nâng cấp, dữ liệu giữ nguyên:

```powershell
python tao_csdl.py --nang-cap
```

Lệnh tự chép bản cũ ra `quan_nhau.truoc-nang-cap-<giờ>.db` trước khi đổi; chạy lại lần nữa không đổi gì.

## Kiểm thử

```powershell
.venv\Scripts\python -m pytest -q
```

Mỗi ca thử dùng một CSDL mới chép từ dữ liệu mẫu, đồng hồ đặt ở `2026-11-14 20:00:00`, không chạy việc tự động nền.

## Đăng nhập

Mọi tài khoản mẫu có mật khẩu `songque123` và PIN `123456` (đổi bằng `MAT_KHAU_MAU`, `PIN_MAU` trước khi chạy `tao_csdl.py`).

| Cách đăng nhập | Ví dụ |
| --- | --- |
| Tài khoản cá nhân | `POST /api/auth/dang-nhap` `{"tenDangNhap": "nv002", "matKhau": "songque123"}` |
| Máy dùng chung | `POST /api/auth/may` `{"may": "may-thu-ngan", "maDinhDanh": "DEV-POS-01", "matKhau": "songque123", "nguoiTruc": "nv005", "maPin": "123456"}` |
| App khách | `POST /api/app-khach/dang-nhap` `{"sdt": "0900000001", "matKhau": "songque123"}`; đăng ký mới lấy mã OTP ở `POST /api/app-khach/otp` (khi `HIEN_MA_OTP=1` mã nằm trong phản hồi) |

Gửi token nhận được trong header `Authorization: Bearer <token>`. Trên trang `/docs`, bấm **Authorize** và dán token.

| Tên đăng nhập | Người, vai trong ca ngày 14/11 (giờ demo) |
| --- | --- |
| `nv001` | Chủ quán |
| `nv002` | Đỗ Minh Tuấn, quản lý ca B (16:00–24:00) |
| `nv003` | Bùi Thanh Sơn, quản lý ca A (10:00–16:00) |
| `nv004` | Vũ Thị Ngân, thu ngân ca A (cả hai vai) |
| `nv005` | Đặng Thu Hằng, thu ngân ca B phụ trách bàn |
| `nv006` | Lê Thị Hoa, thu ngân ca B thanh toán |
| `nv007` | Trần Văn Nam, phục vụ tầng 1 ca B |
| `nv011` | Bếp trưởng (14:00–23:30) |
| `nv012` | Ngô Thị Lan, pha chế |
| `nv013` | Vũ Văn Hải, thủ kho (ca kho 07:00–15:00) |

Máy mẫu: `may-thu-ngan` (thiết bị `DEV-POS-01`, `DEV-POS-02`), `may-phuc-vu` (`DEV-TAB-T1`, `DEV-TAB-SAN`, `DEV-TAB-T2`), `may-bep` (`DEV-KDS-BEP`), `may-quay-bar` (`DEV-KDS-BAR`), `may-kho` (`DEV-PC-KHO`), `may-cham-cong` (`DEV-CHAMCONG`).

Quyền theo ca (`QUAN_LY_CA`, `THU_NGAN_BAN`, `PHUC_VU`…) chỉ có khi người đó đang trong ca theo đồng hồ hệ thống (QT-NV-04). Gọi lúc ngoài ca sẽ nhận 403.

Trong ca thử, fixture `may` dùng token viết tắt (`nv002`, `may-kho@TB07#nv013`) cho gọn; xem `tests/conftest.py`.

## Thay đổi schema

`db/schema.sql` là thiết kế CSDL gốc, dùng chung với các bộ ca thử kiểm toán. Những thay đổi backend cần thêm nằm ở `sql/bo-sung.sql` (S1–S7), `sql/s10.sql` (bảng, trigger S10) và `app/chung/bo_sung_csdl.py` (S8, S9, cột S10, cùng phần đổi giờ của S1), theo tài liệu thiết kế mục 7. `tao_csdl.py` áp ngay sau `db/schema.sql`:

| # | Thay đổi |
| --- | --- |
| S1 | Đồng hồ giả lập `v_bay_gio`; `app/chung/bo_sung_csdl.py` đổi 8 chỗ lấy giờ thật trong view, trigger sang view này |
| S2 | Bảng `lan_chay_viec` để việc tự động không chạy hai lần trong một kỳ |
| S3 | Cho xóa bản ghi nháp |
| S4 | Kết quả nhận hàng của bếp, bar (báo thiếu hoặc hỏng) |
| S5 | Thủ kho tự xác nhận phiếu trả nhà cung cấp |
| S6 | Ghi chú của quản lý ca trên báo cáo ngày |
| S7 | Trigger không cho mở lại order đã đóng, không dùng lại yêu cầu decor đã hủy |
| S8 | Cột mới, CHECK nới thêm và trigger đổi để sửa các lỗi kiểm thử |
| S9 | Mã OTP mục đích `Tra cứu đặt bàn` |
| S10 | Bảng `phieu_khach_bo_ve`, `tien_dau_ca`, cột và trigger sửa lỗi vô lý so với thực tế |

Giữ tách khỏi `db/schema.sql` để bản thiết kế gốc và kết quả kiểm toán CSDL không đổi; CSDL backend dùng luôn là gốc cộng bổ sung.
