# Pub-Management-System

Hệ thống thông tin quản lý quán nhậu gồm quản lý bàn và gọi món, thực đơn và kho, hóa đơn và thanh toán, nhân viên và báo cáo, khách hàng thân thiết. Đề tài bài tập lớn HTTTQL, nhóm 02 người.

Kịch bản mô phỏng: Quán nhậu Sông Quê (tên giả định), 30 bàn, 23 nhân viên, hai ca. Dữ liệu mẫu và giờ demo xoay quanh tối thứ Bảy 14/11/2026.

## Thành viên và phạm vi

| Thành viên | Nghiệp vụ phụ trách |
| --- | --- |
| TV1 | 01 Quản lý bàn và gọi món, 02 Quản lý thực đơn và kho |
| TV2 | 03 Quản lý hóa đơn và thanh toán, 04 Quản lý nhân viên và báo cáo, 05 Quản lý khách hàng thân thiết |
| Chung | 00 Tổng quan quán nhậu, F1.0 quản trị hệ thống |

## Chạy hệ thống

Cần có sẵn Python và Node.js. Mở cmd ở thư mục này rồi gõ:

```cmd
chay
```

Trong PowerShell thì gõ `.\chay`. Lệnh bật backend và giao diện ở hai cửa sổ riêng rồi mở <http://localhost:5173>. Lần đầu trên máy mới, lệnh tự cài thư viện và tạo cơ sở dữ liệu mẫu. Muốn tắt thì đóng hai cửa sổ đó.

Tài khoản mẫu và cách chạy từng phần: [backend/README.md](backend/README.md), [frontend/README.md](frontend/README.md).

## Tài liệu

| Giai đoạn | Tài liệu | Vị trí |
| --- | --- | --- |
| Khảo sát | Tổng quan khảo sát, phân chia hệ thống con, use case, ma trận phân quyền, phạm vi, yêu cầu phi chức năng | [docs/survey/README.md](docs/survey/README.md) |
| | Tổng quan quán nhậu | [docs/survey/00-tong-quan-quan-nhau.md](docs/survey/00-tong-quan-quan-nhau.md) |
| | Khảo sát nghiệp vụ 01–05 | [docs/survey/](docs/survey/) |
| | Sơ đồ phân rã chức năng (BFD, 78 chức năng lá, mỗi lá một form) | [docs/survey/bfd-phan-ra-chuc-nang.md](docs/survey/bfd-phan-ra-chuc-nang.md) |
| | Mindmap 4W+1H | [docs/survey/mindmap-4w1h.md](docs/survey/mindmap-4w1h.md) |
| | Biểu mẫu mô phỏng 01–06 | [docs/survey/forms/](docs/survey/forms/) |
| Thiết kế | Thiết kế cơ sở dữ liệu (ERD, lược đồ quan hệ, ràng buộc, trigger) | [docs/design/thiet-ke-co-so-du-lieu.md](docs/design/thiet-ke-co-so-du-lieu.md) |
| | Sơ đồ use case (6 sơ đồ) và sơ đồ hoạt động (19 sơ đồ, đủ 18 use case) | [docs/design/so-do-use-case-va-hoat-dong.md](docs/design/so-do-use-case-va-hoat-dong.md) |
| | Thiết kế backend và contract API | [docs/design/thiet-ke-backend.md](docs/design/thiet-ke-backend.md) |
| | Đề xuất thiết kế giao diện | [docs/ui/de-xuat-thiet-ke-giao-dien.md](docs/ui/de-xuat-thiet-ke-giao-dien.md) |
| | Phân tích giao diện tham khảo, nội dung và luồng thao tác | [docs/ui/phan-tich-giao-dien-tham-khao.md](docs/ui/phan-tich-giao-dien-tham-khao.md), [docs/ui/phan-tich-noi-dung-va-luong-thao-tac.md](docs/ui/phan-tich-noi-dung-va-luong-thao-tac.md) |
| Kiểm tra | Kiểm toán CSDL, chuẩn BCNF và đồng bộ BFD – giao diện – CSDL | [docs/kiem-tra/bao-cao-kiem-toan-csdl-bcnf.md](docs/kiem-tra/bao-cao-kiem-toan-csdl-bcnf.md), [docs/kiem-tra/bao-cao-kiem-toan-csdl-sqlite.md](docs/kiem-tra/bao-cao-kiem-toan-csdl-sqlite.md) |
| | Kiểm tra giao diện so với BFD | [docs/kiem-tra/bao-cao-kiem-tra-giao-dien.md](docs/kiem-tra/bao-cao-kiem-tra-giao-dien.md) |
| | Kiểm thử toàn hệ thống (CSDL, backend, giao diện) | [docs/kiem-tra/bao-cao-kiem-thu-truoc-merge-main.md](docs/kiem-tra/bao-cao-kiem-thu-truoc-merge-main.md) |
| | Lỗi vô lý so với thực tế trong khảo sát và thiết kế (51 lỗi) | [docs/kiem-tra/bao-cao-loi-vo-ly-thuc-te.md](docs/kiem-tra/bao-cao-loi-vo-ly-thuc-te.md) |
| Báo cáo | Báo cáo bài tập lớn (LaTeX, 159 trang); biên dịch: chạy `pdflatex main.tex` ba lần trong `docs/bao-cao` | [docs/bao-cao/main.pdf](docs/bao-cao/main.pdf), [docs/bao-cao/main.tex](docs/bao-cao/main.tex) |

## Mã nguồn

| Thư mục | Nội dung |
| --- | --- |
| [db/](db/) | `schema.sql` (bảng, view, trigger, chỉ mục), `seed.sql` (dữ liệu mẫu), `ket-noi.sql` (thiết lập kết nối SQLite) |
| [backend/](backend/) | Máy chủ FastAPI + SQLite cho cả 78 form, ca thử `pytest` |
| [frontend/](frontend/) | Giao diện React (Vite), 78 màn theo BFD, trang chủ và thực đơn cho khách |

## Chạy thử

Cần Python 3.11 trở lên và Node.js 20 trở lên. Chạy backend trước, ở một cửa sổ lệnh:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python tao_csdl.py
uvicorn app.main:app --port 8080
```

Rồi chạy giao diện ở cửa sổ lệnh khác:

```powershell
cd frontend
npm install
npm run dev
```

Mở <http://localhost:5173/>. Đăng nhập ở `/man-hinh/F1-0-1`; mọi tài khoản mẫu dùng mật khẩu `songque123` và PIN `123456`. Danh sách tài khoản, máy dùng chung và cách đổi giờ demo ở [backend/README.md](backend/README.md) và [frontend/README.md](frontend/README.md).

Kiểm thử backend: `cd backend` rồi `.venv\Scripts\python -m pytest -q`.
