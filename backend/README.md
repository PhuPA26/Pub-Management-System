# Backend – quán nhậu Sông Quê

Máy chủ FastAPI dùng chung của nhóm, đọc ghi SQLite. Thiết kế và contract API: [docs/design/thiet-ke-backend.md](../docs/design/thiet-ke-backend.md).

Hiện có phần của **Người 2**: F1.3 Thực đơn, F1.4 Kho, F1.6 Nhân viên, F1.7 Báo cáo, cùng phần dùng chung trong `app/chung/` và `app/he_thong/`. Phần của Người 1 thêm module mới trong `app/`; `main.py` tự nạp, không phải sửa.

## Chạy

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env          # sửa GIO_GIA_LAP nếu muốn đổi giờ demo
python tao_csdl.py              # tạo quan_nhau.db: schema + sql/bo-sung.sql + seed
uvicorn app.main:app --port 8080 --reload
```

- Trang thử API: <http://localhost:8080/docs>
- Đồng hồ hệ thống: <http://localhost:8080/api/he-thong/dong-ho>
- Cổng 8080 đang bận thì chạy cổng khác (`--port 8099`) và sửa `VITE_API_PROXY` của giao diện cho khớp.

## Kiểm thử

```powershell
.venv\Scripts\python -m pytest -q
```

Mỗi ca thử dùng một CSDL mới chép từ dữ liệu mẫu, đồng hồ đặt ở `2026-11-14 20:00:00`, không chạy việc tự động nền.

## Token tạm khi chưa có phần đăng nhập

`app/chung/xac_thuc.py` là **bản tạm** (Người 1 sẽ thay phần đọc token và `xac_minh_pin`). Gửi header `Authorization: Bearer <token>`:

| Token | Người gọi |
| --- | --- |
| `nv001` | Chủ quán |
| `nv002` | Đỗ Minh Tuấn, quản lý ca B (trong ca 16:00–24:00 ngày 14/11, 15/11) |
| `nv003` | Bùi Thanh Sơn, quản lý ca A |
| `nv011` | Bếp trưởng (ca 14:00–23:30 ngày 14/11) |
| `nv007` | Trần Văn Nam, phục vụ |
| `may-kho@TB07#nv013` | Máy kho, người trực Vũ Văn Hải |
| `may-bep@TB05#nv011` | Máy bếp, người trực bếp trưởng |
| `may-quay-bar@TB06#nv012` | Máy quầy bar, người trực Ngô Thị Lan |
| `may-cham-cong@TB08` | Máy chấm công (PIN chưa đặt thì nhận mọi PIN) |

Quyền `QUAN_LY_CA`, `BEP_TRUONG` chỉ có khi người đó đang trong ca theo đồng hồ hệ thống (QT-NV-04). Gọi lúc ngoài ca sẽ nhận 403.

## Thay đổi schema

`sql/bo-sung.sql` chứa thay đổi S1–S6 của tài liệu thiết kế (mục 7), chạy sau `db/schema.sql`. Phần S1 đổi 8 chỗ lấy giờ thật trong view, trigger sang `v_bay_gio` do `app/chung/bo_sung_csdl.py` làm. Khi Người 1 duyệt, chuyển các thay đổi này vào `db/schema.sql` trên nhánh `database`.
