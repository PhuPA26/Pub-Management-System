# Thiết kế backend – hệ thống quản lý quán nhậu Sông Quê

Tài liệu này mô tả backend dùng chung của cả nhóm và contract API của toàn bộ 78 form: F1.0 Quản trị hệ thống (6), phần của Người 1 (F1.1, F1.2, F1.5, F1.8, 36 form) và phần của Người 2 (F1.3, F1.4, F1.6, F1.7, 36 form).

- **Phần dùng chung** (mục 1 đến 7) áp dụng cho cả hai thành viên.
- **Contract API phần Người 2** (mục 8 đến 12) và **phần Người 1, đăng nhập, F1.0** (mục 16 đến 21) là đặc tả các đường dẫn mà giao diện React gọi.

Phân công của nhóm:

| Thành viên | Phần việc | Nhánh BFD | Số form |
| --- | --- | --- | --- |
| **Người 1** | Vận hành và giao dịch | F1.1 Bàn và đặt phòng VIP (10), F1.2 Gọi món và chế biến (5), F1.5 Hóa đơn và thanh toán (11), F1.8 Khách hàng thân thiết (10) | 36 |
| **Người 2** | Quản lý nội bộ và dữ liệu | F1.3 Thực đơn (5), F1.4 Kho (15), F1.6 Nhân viên (10), F1.7 Báo cáo (6) | 36 |
| Viết cùng phần Người 1 (O-16) | Quản trị hệ thống | F1.0 (6): đăng nhập, tài khoản, khu vực và bàn, ca làm việc, phương thức thanh toán, tham số (mục 16) | 6 |

## 0. Căn cứ và phạm vi

### 0.1. Căn cứ

| Tài liệu | Dùng để |
| --- | --- |
| `docs/survey/bfd-phan-ra-chuc-nang.md` (bản trên nhánh `docs/giao-dien-he-thong`) | Danh sách 36 form, người dùng, quy tắc gắn với form, xử lý tự động (BFD §4) |
| `docs/survey/01`–`05`, `README.md` | Quy tắc nghiệp vụ `QT-*`, yêu cầu `YC-*`, `NFR-*` |
| `docs/design/thiet-ke-co-so-du-lieu.md` | Bảng, trạng thái, giao dịch phức hợp (mục 7), xử lý theo giờ (mục 8), view (mục 9) |
| `db/schema.sql`, `db/ket-noi.sql`, `db/seed.sql` | Tên bảng, cột, trigger, view thật; thiết lập kết nối; dữ liệu mẫu 14/11/2026 |
| `frontend/` (nhánh `docs/giao-dien-he-thong`) | Lớp gọi API (`src/api/client.js`), 36 màn `src/screens/F1-x-y.jsx` |
| `docs/kiem-tra/phu-luc-kiem-toan-csdl/nut-va-trang-thai-man.txt` | Nút bấm và trạng thái trên từng màn |

Khi các nguồn mâu thuẫn, thứ tự ưu tiên: quy tắc nghiệp vụ → schema → giao diện. Mọi mâu thuẫn còn lại ghi ở mục 14.

### 0.2. Phạm vi

**Trong phạm vi:**

- Máy chủ FastAPI dùng chung, các cơ chế chung (mục 3 đến 6).
- Contract API của 36 form F1.3, F1.4, F1.6, F1.7 và các đường dẫn hệ thống (mục 8 đến 12).
- Đăng nhập, token, người trực máy và F1.0.2–F1.0.6 (mục 16); 36 form của Người 1 (mục 17 đến 20).
- Các việc tự động của các nhánh (mục 6.8, 17, 18, 20).
- Các thay đổi schema cần thiết (mục 7).

**Ngoài phạm vi:**

- Cổng SMS thật cho mã OTP của app khách (mục 20): khi demo trả mã trong phản hồi.
- Triển khai lên máy chủ thật, HTTPS, sao lưu.

### 0.3. Quyết định đã chốt

| # | Quyết định | Lý do |
| --- | --- | --- |
| D1 | Hai người dùng **chung một máy chủ backend** | Giao diện chỉ gọi một địa chỉ (`VITE_API_PROXY`, mặc định cổng 8080) |
| D2 | **Python 3.11 + FastAPI + `sqlite3` có sẵn của Python**, viết SQL trực tiếp, không ORM | Schema đã có 103 bảng, 37 view, 323 trigger lo ràng buộc; ORM phải khai báo lại mà không thêm gì |
| D3 | Đăng nhập và kiểm tra người gọi do **Người 1** làm | Phân công của nhóm |
| D4 | Hệ thống **đóng băng ở ngày 14/11/2026** khi demo: giờ bắt đầu từ một mốc cấu hình rồi chạy tiếp | Dữ liệu mẫu thuộc ngày 14/11/2026 |
| D5 | **Sửa schema** để cơ sở dữ liệu dùng chung đồng hồ giả lập (mục 7.1) | Để view, trigger và DB Browser cũng thấy đúng ngày 14/11 |
| D6 | Việc tự động **tự chạy theo đồng hồ giả lập, kèm nút "chạy ngay"** cho chủ quán | Demo được mà không phải canh giờ |
| D7 | **Chia module theo người**, phần dùng chung có người chịu trách nhiệm từng file | Hai người ít sửa trùng file |

## 1. Kiến trúc tổng thể

```mermaid
flowchart LR
    subgraph Trinh_duyet["Trình duyệt"]
        UI["React (Vite)<br/>src/api/services.js"]
    end
    subgraph May_chu["Máy chủ FastAPI (cổng 8080)"]
        R["Router theo module<br/>/api/thuc-don, /api/kho, ..."]
        S["Xử lý nghiệp vụ<br/>(dich_vu.py)"]
        Q["Truy vấn SQL<br/>(truy_van.py)"]
        C["Dùng chung<br/>kết nối, đồng hồ, lỗi,<br/>nhật ký, việc tự động"]
        J["Bộ chạy việc tự động<br/>(luồng nền)"]
    end
    DB[("SQLite quan_nhau.db<br/>bảng, view, trigger")]
    UI -- "HTTP JSON, Bearer token" --> R
    R --> S --> Q --> DB
    S --> C
    J --> S
    C --> DB
```

Ba lớp trong mỗi module:

| Lớp | File | Làm gì | Không làm gì |
| --- | --- | --- | --- |
| Router | `router.py` | Khai báo đường dẫn, kiểu dữ liệu vào ra (Pydantic), quyền gọi | Không viết SQL, không mở giao dịch |
| Xử lý nghiệp vụ | `dich_vu.py` | Mở giao dịch, kiểm tra quy tắc mà trigger không kiểm, gọi truy vấn theo đúng thứ tự, ghi nhật ký | Không đọc request, không trả HTTP |
| Truy vấn | `truy_van.py` | Câu SQL đọc, ghi; đổi dòng SQLite sang `dict` | Không quyết định nghiệp vụ |

**Chia việc giữa backend và cơ sở dữ liệu:**

| Cơ sở dữ liệu tự làm (trigger) | Backend phải làm |
| --- | --- |
| Chặn chuyển trạng thái sai, chặn sửa chứng từ đã khóa, chặn xóa | Kiểm tra quyền theo người gọi; kiểm tra trước để báo lỗi dễ hiểu |
| Tính lại cột cache khi ghi `giao_dich_kho` (tồn sổ sách, tồn lô, giá vốn bình quân), khi ghi `dong_nhap`, `dong_xuat` (tổng phiếu) | **Ghi `giao_dich_kho`** khi nhập kho, xác nhận phiếu xuất, ghi sổ phiếu điều chỉnh. Trigger chỉ tự ghi sổ cái khi thanh toán (`trg_hoa_don_sau_thanh_toan`) |
| Ghi số phút mới vào món khi duyệt đề xuất thời gian chuẩn | Tạo lô hàng, phân lô hết hạn trước (FEFO), lập phiếu điều chỉnh từ kiểm kê |
| Kiểm tra người duyệt đúng vai (định mức, kiểm kê, phiếu xuất, đổi ca, lịch ca) | Tự tạm ngưng, mở bán món; ghi nhật ký hết tồn; báo dưới mức tối thiểu (mục 6.9) |
| | Sinh số chứng từ, ghi `nhat_ky_thao_tac`, gửi `thong_bao`, chạy việc tự động |

## 2. Cấu trúc thư mục và phân công

```
backend/
  requirements.txt            ← fastapi, uvicorn, pydantic, openpyxl, pytest, httpx
  .env.example                ← biến cấu hình (mục 3.3)
  tao_csdl.py                 ← tạo quan_nhau.db từ db/schema.sql + db/seed.sql
  app/
    main.py                   ← tạo app, nạp router của mọi module, khởi động việc tự động
    chung/                    ← dùng chung; mỗi file một người chịu trách nhiệm
      cau_hinh.py             ← đọc biến môi trường                          (Người 2)
      ket_noi.py              ← mở kết nối, chạy ket-noi.sql, giao dịch      (Người 2)
      dong_ho.py              ← bây giờ, ngày kinh doanh                     (Người 2)
      loi.py                  ← lớp lỗi, đổi lỗi SQLite sang HTTP            (Người 2)
      nhat_ky.py              ← ghi nhat_ky_thao_tac                         (Người 2)
      thong_bao.py            ← ghi thong_bao                                (Người 2)
      so_chung_tu.py          ← sinh số chứng từ                             (Người 2)
      viec_tu_dong.py         ← đăng ký và chạy việc tự động                 (Người 2)
      xuat_excel.py           ← dựng file .xlsx từ bảng dữ liệu              (Người 2)
      kieu.py                 ← kiểu Pydantic dùng chung (Trang, Loi, ...)   (Người 2)
      xac_thuc.py             ← token, người gọi, kiểm tra quyền             (Người 1)
    thuc_don/                 ← F1.3                                         (Người 2)
    kho/                      ← F1.4, kèm ton_kho.py dùng chung (mục 6.9)     (Người 2)
    nhan_vien/                ← F1.6, kèm dong_quan.py dùng chung (mục 5.4)   (Người 2)
    bao_cao/                  ← F1.7                                         (Người 2)
    he_thong/                 ← đồng hồ, việc tự động (mục 12)               (Người 2)
    ban/  goi_mon/  hoa_don/  khach_hang/              ← F1.1, F1.2, F1.5, F1.8      (Người 1)
    quan_tri/                 ← F1.0 (đăng nhập: Người 1; F1.0.2–F1.0.6 chưa phân công)
  tests/
    conftest.py               ← tạo CSDL tạm cho mỗi ca thử                  (Người 2)
    thuc_don/ kho/ nhan_vien/ bao_cao/ ...
```

**Người 1**, **Người 2** theo bảng phân công ở đầu tài liệu.

Mỗi module có:

| File | Nội dung |
| --- | --- |
| `__init__.py` | Trống |
| `router.py` | `router = APIRouter(prefix="/kho", tags=["Kho"])` |
| `kieu.py` | Kiểu Pydantic vào ra của module |
| `dich_vu.py` | Xử lý nghiệp vụ |
| `truy_van.py` | SQL |
| `viec_tu_dong.py` | Việc tự động của module (nếu có), đăng ký bằng decorator (mục 6.8) |

`main.py` tự tìm mọi `app/*/router.py` và `app/*/viec_tu_dong.py` rồi nạp. Thêm module mới không phải sửa `main.py`, nên hai người không đụng nhau ở file này.

**Quy tắc làm việc chung:**

1. **Contract trước, code sau.** Đường dẫn mới phải có trong tài liệu (mục 8 đến 12, hoặc tài liệu của Người 1) trước khi viết code. Đổi contract đã có thì báo người kia.
2. **Không ghi vào bảng của người kia.** Cần thay đổi dữ liệu của người kia thì gọi hàm dùng chung mà người đó cung cấp (mục 5). Đọc bảng của người kia thì được, chỉ đọc.
3. **Mọi thay đổi schema đi qua nhánh `database`** và báo người kia trước.
4. **Code backend làm thẳng trên nhánh `backend`**, không tách nhánh con theo người (quyết định khi gộp phần Người 2). Trước khi đẩy lên thì kéo bản mới và chạy đủ ca thử. File trong `app/chung/` của ai thì người đó duyệt.

## 3. Cấu hình, chạy và kiểm thử

### 3.1. Cài đặt và chạy

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python tao_csdl.py
uvicorn app.main:app --port 8080 --reload
```

- `tao_csdl.py` tạo `quan_nhau.db`; đã có file thì dừng, thêm `--ghi-de` mới xóa và tạo lại. Lệnh chạy `db/ket-noi.sql`, `db/schema.sql`, `db/seed.sql`, bật `PRAGMA journal_mode = WAL` (ghi một lần, lưu trong file).
- Trang thử API tự sinh: <http://localhost:8080/docs>.
- Giao diện React: tạo `frontend/.env.local` với `VITE_USE_MOCK=false`, `VITE_API_URL=/api`, `VITE_API_PROXY=http://localhost:8080` (đã mô tả trong `frontend/README.md`). Máy chủ Vite chuyển `/api/*` sang backend, nên **không cần CORS**.

### 3.2. Đường dẫn gốc

Mọi đường dẫn có tiền tố `/api`. Trong tài liệu, đường dẫn viết bỏ tiền tố: `GET /kho/ton-kho` nghĩa là `GET http://localhost:8080/api/kho/ton-kho`.

### 3.3. Biến cấu hình

| Biến | Mặc định | Ý nghĩa |
| --- | --- | --- |
| `DUONG_DAN_CSDL` | `quan_nhau.db` | File SQLite |
| `GIO_GIA_LAP` | trống | Mốc giờ giả lập, dạng `2026-11-14 08:00:00`. Trống: dùng giờ thật (mục 6.2) |
| `BAT_VIEC_TU_DONG` | `1` | `0`: không chạy việc tự động theo giờ (vẫn bấm "chạy ngay" được). Kiểm thử đặt `0` |
| `CHU_KY_VIEC_GIAY` | `30` | Bao lâu bộ chạy việc tự động kiểm tra một lần |
| `THU_MUC_ANH` | `du_lieu/anh` | Nơi lưu ảnh món (mục 8.2) |
| `MUC_NHAT_KY` | `INFO` | Mức log của máy chủ |
| `BI_MAT_TOKEN` | trống | Khóa ký token (16.1). Trống: sinh ngẫu nhiên mỗi lần chạy, khởi động lại là phải đăng nhập lại |
| `GIO_HET_HAN_TOKEN` | `12` | Số giờ (giờ thật) token còn hiệu lực |
| `HIEN_MA_OTP` | `0` | `1`: trả mã OTP trong phản hồi, chỉ để demo khi chưa có cổng SMS (`.env.example` đặt sẵn `1`). Chạy thật phải để `0`: ai biết số điện thoại cũng đặt lại được mật khẩu khách |
| `MAT_KHAU_MAU`, `PIN_MAU` | `songque123`, `123456` | Mật khẩu, PIN đặt cho tài khoản mẫu khi chạy `tao_csdl.py` |

### 3.4. Kiểm thử

- Dùng `pytest` và `fastapi.testclient.TestClient`.
- `tests/conftest.py` tạo một file CSDL tạm cho mỗi ca thử (chạy schema và seed), đặt `GIO_GIA_LAP` cố định, `BAT_VIEC_TU_DONG=0`.
- Token trong ca thử: fixture `may` ghi đè `nguoi_goi` bằng `app.dependency_overrides` với token viết tắt (`nv002`, `may-kho@TB07#nv013`, xem `tests/conftest.py`); fixture `may_that` dùng đăng nhập thật (mục 16.1).
- Mỗi đường dẫn có ít nhất: một ca đúng, một ca sai quyền, một ca vi phạm quy tắc. Các ca số liệu bắt buộc ghi ở cuối mỗi mục contract ("Ca thử bắt buộc").

## 4. Quy ước API

### 4.1. Đường dẫn và phương thức

| Quy ước | Ví dụ |
| --- | --- |
| Tiếng Việt không dấu, chữ thường, nối bằng gạch ngang | `/kho/phieu-nhap`, `/nhan-vien/lich-ca` |
| Danh từ số ít cho tài nguyên | `/kho/nguyen-lieu`, không phải `/kho/cac-nguyen-lieu` |
| Bản ghi xác định bằng `id` số trong đường dẫn. Mã, số phiếu trả trong dữ liệu | `/kho/phieu-nhap/12` |
| `GET` đọc, không đổi dữ liệu | `GET /kho/ton-kho` |
| `POST` tạo mới, trả `201` | `POST /kho/phieu-nhap` |
| `PUT` thay toàn bộ nội dung bản nháp (phần đầu và các dòng) | `PUT /kho/phieu-nhap/12` |
| `PATCH` sửa một phần danh mục | `PATCH /kho/nguyen-lieu/5` |
| `POST /…/{id}/<động-từ>` cho thao tác đổi trạng thái, trả `200` | `POST /kho/phieu-nhap/12/nhap-kho` |
| `DELETE` chỉ dùng để xóa bản nháp (cần thay đổi S3, mục 7.3) | `DELETE /kho/phieu-nhap/12` |

Không dùng `PUT`, `PATCH` để đổi trạng thái chứng từ. Mỗi lần đổi trạng thái là một thao tác riêng có quyền riêng.

### 4.2. Dữ liệu JSON

| Kiểu | Quy ước | Ví dụ |
| --- | --- | --- |
| Tên trường | camelCase, tiếng Việt không dấu, giống lớp giả lập hiện có (`tenDangNhap`, `soKhach`) | `nhaCungCapId`, `soLuongGiao` |
| Giá trị trạng thái, loại | **Giữ nguyên văn như trong CSDL**, có dấu | `"Đã nhập kho"`, `"Có hạn sử dụng"` |
| Ngày | `YYYY-MM-DD` | `"2026-11-14"` |
| Ngày giờ | `YYYY-MM-DD HH:MM:SS`, giờ địa phương, không múi giờ (giống CSDL) | `"2026-11-14 08:10:00"` |
| Giờ trong ngày | `HH:MM` | `"16:00"` |
| Tiền | Số nguyên, đơn vị đồng | `1940000` |
| Số lượng | Số thực, tối đa 3 chữ số lẻ, theo đơn vị ghi kèm (thường là ĐVT kho); không nhận `Infinity`, `NaN` | `0.6` |
| Giá vốn | Số thực, làm tròn 2 chữ số lẻ | `12222.22` |
| Trường không có giá trị | `null`, không bỏ trường | `"maLo": null` |
| Đối tượng liên kết | Trả kèm `id` và tên để màn hiện được ngay | `"nhaCungCap": {"id": 2, "ten": "Đại lý bia Minh Phát"}` |
| Người | `{ "id", "hoTen" }` | `"nguoiLap": {"id": 20, "hoTen": "Vũ Văn Hải"}` |

### 4.3. Danh sách

Đường dẫn trả danh sách luôn có dạng:

```json
{
  "duLieu": [ … ],
  "tongSo": 64,
  "trang": 1,
  "soDong": 50
}
```

- Tham số chung: `trang` (từ 1, mặc định 1; nhỏ hơn 1 thì 422), `soDong` (mặc định 50, tối đa 200), `tuKhoa` (tìm theo mã hoặc tên, không phân biệt hoa thường, có dấu hay không dấu đều khớp).
- Danh sách có bộ lọc đếm (ví dụ "Tất cả 64 · Tươi trong ngày 18") trả thêm `demTheo`: `{ "Tươi trong ngày": 18, … }`.

### 4.4. Xuất Excel và in

- Đường dẫn báo cáo, tra cứu có nút "Xuất Excel" nhận thêm `dinhDang=xlsx`. Khi đó trả file `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`, tên file trong `Content-Disposition`, ví dụ `the-kho_BIA-HN_2026-11-14.xlsx`. Cùng tham số lọc với bản JSON.
- **"In", "In phiếu", "In biên bản", "Xuất PDF"** dùng chức năng in của trình duyệt trên dữ liệu JSON đã có (mục 14, O-10). Backend không sinh PDF.

### 4.5. Lỗi

Mọi lỗi trả cùng một dạng. Trường `message` là bắt buộc vì `frontend/src/api/client.js` đọc `data.message` để hiện thông báo:

```json
{
  "message": "Phiếu nhập đã nhập kho không quay về Nháp; lập phiếu điều chỉnh",
  "ma": "VI_PHAM_QUY_TAC",
  "quyTac": "QT-KH-01",
  "chiTiet": [ { "truong": "dong[1].hanSuDung", "message": "Hàng có hạn sử dụng phải có hạn sử dụng" } ]
}
```

| HTTP | `ma` | Khi nào |
| --- | --- | --- |
| 401 | `CHUA_DANG_NHAP` | Không có token hoặc token hết hạn (do `xac_thuc.py` trả) |
| 403 | `KHONG_DU_QUYEN` | Người gọi không có quyền thao tác này, hoặc ngoài ca (QT-NV-04) |
| 404 | `KHONG_TIM_THAY` | Không có bản ghi với `id` trong đường dẫn |
| 409 | `XUNG_DOT_TRANG_THAI` | Thao tác không hợp với trạng thái hiện tại (ví dụ ghi sổ phiếu đã ghi sổ) |
| 409 | `VI_PHAM_QUY_TAC` | Vi phạm quy tắc nghiệp vụ, do backend phát hiện hoặc do trigger `RAISE` |
| 409 | `TRUNG_LAP` | Trùng mã, trùng số phiếu (`UNIQUE constraint failed`) |
| 422 | `KHONG_HOP_LE` | Dữ liệu gửi lên sai kiểu, thiếu trường, sai miền giá trị (Pydantic, `CHECK`, khóa ngoại) |
| 503 | `CSDL_BAN` | Chờ khóa ghi quá 5 giây (`database is locked`) |
| 500 | `LOI_HE_THONG` | Lỗi khác. `message` chung chung, chi tiết chỉ ghi log máy chủ |

**Đổi lỗi SQLite sang HTTP** (`chung/loi.py`):

1. Trigger báo lỗi bằng `RAISE(ABORT, '<mã quy tắc>: <nội dung>')`, ví dụ `'QT-KH-04: dòng này phải do chủ quán duyệt'`. Python nhận `sqlite3.IntegrityError`.
2. Nếu thông báo khớp `^((QT|YC|NFR|KT)-[A-Z0-9, -]+|F1\.[0-9.]+|Mục [0-9.]+): (.+)$` thì trả 409 `VI_PHAM_QUY_TAC`, `quyTac` là phần trước dấu hai chấm, `message` là phần sau, viết hoa chữ đầu.
3. `UNIQUE constraint failed` → 409 `TRUNG_LAP`. `CHECK constraint failed`, `FOREIGN KEY constraint failed`, `NOT NULL constraint failed` → 422 `KHONG_HOP_LE` (backend nên kiểm tra trước để có thông báo rõ hơn).
4. `sqlite3.OperationalError: database is locked` → 503 `CSDL_BAN`.
5. Lỗi nghiệp vụ do backend tự phát hiện: `raise LoiNghiepVu(quy_tac, message, ma=..., http=409)`.

### 4.6. Bảng quyền

Ký hiệu quyền dùng trong contract (mục 8 đến 12). `xac_thuc.yeu_cau_quyen(*ma)` cho qua khi người gọi có **ít nhất một** quyền trong danh sách.

| Mã quyền | Người gọi thỏa khi | Ghi chú |
| --- | --- | --- |
| `CHU_QUAN` | Tài khoản cá nhân có vai trò `CHU_QUAN` | Không giới hạn ca |
| `QUAN_LY_CA` | Tài khoản cá nhân có vai trò `QUAN_LY_CA`, đang trong ca hiệu lực (QT-NV-04) | |
| `BEP_TRUONG` | Tài khoản cá nhân có vai trò `BEP_BAR` và `quyen_bep_truong = 1`, đang trong ca | Bếp trưởng làm quản lý bếp trên tài khoản cá nhân |
| `MAY_KHO` | Tài khoản máy `Kho`, có người trực (thủ kho) | Người thao tác là người trực |
| `MAY_BEP` | Tài khoản máy `Bếp`, có người trực | |
| `MAY_BAR` | Tài khoản máy `Quầy bar`, có người trực (pha chế) | |
| `MAY_CHAM_CONG` | Tài khoản máy `Chấm công` | Không có người trực |
| `NHAN_VIEN` | Bất kỳ tài khoản cá nhân đang hoạt động | Dùng cho trang "của tôi" |
| `DONG_QUAN:<việc>` | Nhân viên có tên trong danh sách đóng quán của ngày kinh doanh với việc đó, danh sách chưa khóa (QT-NV-04) | Ví dụ `DONG_QUAN:Kiểm kê`. Hàm kiểm tra do Người 2 cung cấp (mục 5.4) |
| `DA_DANG_NHAP` | Bất kỳ ai đã đăng nhập | Dùng cho danh mục chỉ đọc |

## 5. Contract giữa hai thành viên

### 5.1. Người gọi (Người 1 cung cấp, `chung/xac_thuc.py`)

```python
@dataclass(frozen=True)
class NguoiGoi:
    tai_khoan_id: int
    loai_tai_khoan: str            # 'Cá nhân' | 'Máy'
    loai_may: str | None           # 'Thu ngân' | 'Phục vụ' | 'Bếp' | 'Quầy bar' | 'Kho' | 'Chấm công'
    thiet_bi_id: int | None        # máy cụ thể (tài khoản máy)
    nhan_vien_id: int | None       # người thao tác: chủ tài khoản cá nhân, hoặc người trực máy.
                                   # None với máy chấm công
    ho_ten: str | None
    vai_tro: frozenset[str]        # mã vai_tro: cá nhân lấy từ phan_quyen, máy lấy tai_khoan.vai_tro_id
    la_bep_truong: bool            # phan_quyen.quyen_bep_truong
    vi_tri: str | None             # mã vi_tri của nhân viên thao tác
    phan_ca_id: int | None         # ca đang hiệu lực của người thao tác lúc gọi (v_phan_ca_khung_gio), None nếu ngoài ca

def nguoi_goi(...) -> NguoiGoi: ...                 # dependency FastAPI; 401 khi chưa đăng nhập
def yeu_cau_quyen(*ma_quyen: str) -> Callable: ...  # dependency factory; 403 khi không đủ quyền
def xac_minh_pin(conn, ten_dang_nhap: str, ma_pin: str) -> int: ...   # trả nhan_vien_id hoặc raise 401
def khoa_tai_khoan_cua_nhan_vien(conn, nhan_vien_id: int, ly_do: str) -> None: ...
```

- Token gửi trong header `Authorization: Bearer <token>` (đã có trong `client.js`).
- Khi kiểm thử, ghi đè `nguoi_goi` bằng hàm trả `NguoiGoi` dựng sẵn.
- Trong mục 8 đến 12, "người thao tác" luôn là `nguoi.nhan_vien_id`. Mọi cột `nguoi_lap_id`, `nguoi_duyet_id`, `nhan_vien_id` ghi giá trị này.
- `xac_minh_pin` dùng cho chấm công (F1.6.6). `khoa_tai_khoan_cua_nhan_vien` dùng khi nhân viên nghỉ việc (F1.6.1). Cả hai ghi vào bảng `tai_khoan` của Người 1 nên do Người 1 viết.

### 5.2. Hàm Người 2 cung cấp cho Người 1

| Hàm | File | Người 1 gọi khi |
| --- | --- | --- |
| `dong_ho.bay_gio(conn) -> str`, `dong_ho.ngay_kd(conn) -> str` | `chung/dong_ho.py` | Mọi lúc cần giờ hiện tại. **Không dùng `datetime.now()`** |
| `ket_noi.ket_noi()`, `ket_noi.giao_dich(conn)` | `chung/ket_noi.py` | Mọi đường dẫn |
| `nhat_ky.ghi(...)`, `thong_bao.gui(...)`, `so_chung_tu.cap_so(...)` | `chung/` | Ghi nhật ký, gửi thông báo, sinh số chứng từ |
| `viec_tu_dong.viec_dinh_ky(...)` | `chung/viec_tu_dong.py` | Đăng ký việc tự động của nhánh mình |
| `ton_kho.sau_khi_doi_ton(conn, nguyen_lieu_ids, nguyen_nhan)` | `kho/ton_kho.py` | Sau **mọi** thay đổi tồn khả dụng ở phần Người 1: gửi món (giữ tồn), hủy dòng hoặc trả đồ uống (trả tồn), từ chối dòng QR, thanh toán (xuất bán), duyệt hủy món (xuất hao hụt), hoàn nhập. Mục 6.9 |
| `ton_kho.so_phan_con_ban(conn, mon_id) -> int \| None` | `kho/ton_kho.py` | Kiểm tra trước khi giữ tồn khi gửi món |
| `phieu_xuat.lap_phieu_xuat_decor(conn, viec_decor_id, nguoi) -> int` | `kho/dich_vu_phieu_xuat.py` | Phục vụ đánh dấu bắt đầu việc decor (F1.1.8, QT-KH-12) |
| `dong_quan.co_viec(conn, nhan_vien_id, viec, bay_gio) -> bool` | `nhan_vien/dong_quan.py` | `xac_thuc.yeu_cau_quyen` kiểm tra quyền tạm `DONG_QUAN:<việc>` |
| `dong_quan.danh_dau_xong(conn, nhan_vien_id, viec)` | `nhan_vien/dong_quan.py` | Thu ngân chốt ca xong (F1.5.9), thanh toán bàn cuối |

### 5.3. Đường dẫn Người 1 đã có (giữ nguyên)

Năm đường dẫn trong `frontend/src/api/mock/index.js` thuộc phần Người 1, giữ nguyên đường dẫn và kiểu dữ liệu: `POST /auth/dang-nhap`, `POST /auth/may`, `POST /auth/doi-mat-khau`, `GET /khu-vuc`, `GET /ban`, `POST /ban/{ma}/xep`.

Backend làm (O-14): `GET /ban` trả trạng thái đúng nhãn CSDL theo quy ước 4.2 (`Trống`, `Đang phục vụ`…) và trả về dạng danh sách (4.3); `POST /auth/dang-nhap` trả thêm thông tin người gọi; `POST /auth/may` nhận thêm `maDinhDanh` và `maPin` của người trực (mục 16.2). Lớp giả lập của giao diện đổi theo khi nối API (O-13).

### 5.4. Danh sách đóng quán (Người 2 cung cấp)

QT-NV-04: người có tên trong danh sách đóng quán được làm tạm một số việc sau giờ ca, đến khi chốt báo cáo ngày hoặc 02:00.

```python
VIEC_DONG_QUAN = ('Phục vụ bàn cuối', 'Thanh toán bàn cuối', 'Chốt ca', 'Kiểm kê',
                  'Hủy hàng tươi cuối ngày', 'Duyệt và chốt báo cáo')

def co_viec(conn, nhan_vien_id: int, viec: str, bay_gio: str) -> bool:
    """True khi danh sách của ngày kinh doanh chứa bay_gio có dòng (nhan_vien_id, viec)
       và danh_sach_dong_quan.thoi_diem_khoa còn trống hoặc > bay_gio."""

def ca_dang_lam(conn, bay_gio: str, nhan_vien_id: int | None = None, *viec: str) -> list[dict]:
    """Ca đang trong giờ, cộng ca đã hết giờ của người còn ở lại: quản lý ca của ca đóng quán,
       người có việc 'Phục vụ bàn cuối' (hoặc `viec`) và chưa chấm công ra. Cột o_lai = 1 là đang ở lại."""
```

Việc `Phục vụ bàn cuối` không gắn với một chức năng riêng mà giữ ca của phục vụ, bếp, bar còn hiệu lực. Vì vậy ca hiện tại của người gọi, phục vụ của khu, thu ngân trong ca và người nhận thông báo đều đọc qua `ca_dang_lam`.

`xac_thuc.yeu_cau_quyen('QUAN_LY_CA', 'DONG_QUAN:Duyệt và chốt báo cáo')` cho qua khi người gọi là quản lý ca trong ca, **hoặc** có việc đó trong danh sách đóng quán.

## 6. Cơ chế dùng chung

### 6.1. Kết nối và giao dịch (`chung/ket_noi.py`)

**Mở kết nối:** mỗi request một kết nối, không dùng chung cùng lúc. Xong request thì trả về `KhoKetNoi` cho request sau, vì mở một kết nối mất cỡ 10 ms để SQLite đọc lại schema; request lỗi thì đóng hẳn. Máy chủ mở sẵn 32 kết nối lúc bật và đóng hết lúc tắt (NFR-06).

```python
def ket_noi() -> Iterator[sqlite3.Connection]:       # dependency FastAPI
    conn = sqlite3.connect(cau_hinh.DUONG_DAN_CSDL,
                           isolation_level=None,      # tự quản BEGIN/COMMIT
                           check_same_thread=False)   # dependency và endpoint có thể chạy ở hai luồng
    conn.row_factory = sqlite3.Row
    conn.executescript(NOI_DUNG_KET_NOI_SQL)          # db/ket-noi.sql: foreign_keys, trusted_schema, busy_timeout
    try:
        yield conn
    finally:
        conn.close()
```

- `db/ket-noi.sql` bật `foreign_keys = ON`, `trusted_schema = OFF`, `busy_timeout = 5000` và dừng nếu khóa ngoại chưa bật. Đọc file một lần lúc khởi động.
- Endpoint viết bằng `def` (đồng bộ), không `async def`, vì `sqlite3` chặn luồng. FastAPI tự chạy chúng trong nhóm luồng.
- File CSDL bật WAL (`tao_csdl.py`), nên nhiều request đọc chạy song song với một request ghi.

**Giao dịch ghi:** mọi thao tác ghi chạy trọn trong một giao dịch (NFR-04, thiết kế CSDL mục 7).

```python
@contextmanager
def giao_dich(conn):
    conn.execute("BEGIN IMMEDIATE")      # lấy khóa ghi ngay, tránh hai request cùng đọc rồi cùng ghi
    try:
        yield conn
        conn.execute("COMMIT")
    except BaseException:
        conn.execute("ROLLBACK")
        raise
```

- `BEGIN IMMEDIATE` khiến các request ghi xếp hàng (chờ tối đa 5 giây theo `busy_timeout`). Kiểm tra số liệu (tồn khả dụng, trạng thái) phải đọc **bên trong** giao dịch, không đọc trước rồi mới mở giao dịch.
- Không lồng giao dịch. Hàm dùng chung (mục 5.2) nhận `conn` đang ở trong giao dịch của người gọi, không tự mở giao dịch.
- Đường dẫn chỉ đọc không mở giao dịch.

### 6.2. Đồng hồ hệ thống (`chung/dong_ho.py`)

Một nguồn giờ duy nhất cho backend và cơ sở dữ liệu, là view `v_bay_gio` (thay đổi S1, mục 7.1).

| Hàm | Trả về |
| --- | --- |
| `bay_gio(conn) -> str` | `SELECT bay_gio FROM v_bay_gio`, dạng `YYYY-MM-DD HH:MM:SS` |
| `ngay_kd(conn, thoi_diem=None) -> str` | Ngày kinh doanh chứa `thoi_diem` (mặc định bây giờ): `date(thoi_diem, '-6 hours')` |
| `khoang_ngay_kd(ngay) -> (str, str)` | `(ngay 06:00:00, ngay+1 05:59:59)` |
| `dat_moc(conn, gio_gia_lap: str \| None)` | Ghi `dong_ho_he_thong`: `moc_gia_lap` và `moc_thuc = datetime('now','localtime')` |

- Khi khởi động, `main.py` gọi `dat_moc(conn, moc_tiep_tuc(conn, cau_hinh.GIO_GIA_LAP))`. Giờ giả lập = `moc_gia_lap + (giờ thật hiện tại − moc_thuc)`, tức chạy tiếp với tốc độ thật kể từ lúc bật máy chủ.
- Bật lại máy chủ trên CSDL đang dùng dở thì đồng hồ chạy tiếp từ lúc tắt, không quay về mốc cấu hình, để giờ không lùi về trước dữ liệu đã ghi: vòng việc tự động gọi `ghi_moc(conn)` lưu giờ hiện tại, `moc_tiep_tuc` lấy mốc đó cộng 1 phút nếu nó muộn hơn cấu hình. Muốn demo từ một mốc sớm hơn (ví dụ `GIO_GIA_LAP=2026-11-14 18:00:00`) thì đổi cấu hình, chạy lại `python tao_csdl.py` rồi bật máy chủ.
- **Mọi cột thời điểm do backend ghi tường minh** bằng `bay_gio(conn)`, không dựa vào `DEFAULT (datetime('now','localtime'))` của cột (SQLite không cho `DEFAULT` đọc bảng, xem 7.1).
- Ngày kinh doanh 06:00 đến 05:59 hôm sau (tham số `MOC_NGAY_KD`). Thiết kế CSDL đã cố định mốc 6 giờ trong view (`'-6 hours'`); đổi tham số này không đổi view (mục 14, O-15).

### 6.3. Nhật ký thao tác (`chung/nhat_ky.py`)

NFR-03: mọi thao tác thêm, sửa, đổi trạng thái chứng từ và danh mục đều ghi `nhat_ky_thao_tac` trong cùng giao dịch.

```python
def ghi(conn, nguoi: NguoiGoi | None, bang: str, ban_ghi_id: int, hanh_dong: str,
        cu: dict | None = None, moi: dict | None = None, ly_do: str | None = None) -> None
```

- `hanh_dong`: `Thêm`, `Sửa`, `Đổi trạng thái`, `Xóa nháp`, `Xem CCCD`, `Chạy việc tự động`.
- `cu`, `moi` chỉ chứa các cột thay đổi, lưu JSON (`du_lieu_cu`, `du_lieu_moi`).
- `nguoi = None`: hệ thống làm (việc tự động), `nhan_vien_id` và `tai_khoan_id` để trống.
- Bảng chỉ thêm, không sửa, không xóa (trigger `trg_nktt_khong_sua`).

### 6.4. Thông báo (`chung/thong_bao.py`)

```python
def gui(conn, nhan_vien_ids: Iterable[int], loai: str, noi_dung: str,
        bang: str | None = None, ban_ghi_id: int | None = None, mot_lan_moi_ngay: bool = False) -> int
def nguoi_theo_vi_tri(conn, ma_vi_tri: str, chi_trong_ca: bool = False) -> list[int]
```

- `mot_lan_moi_ngay = True`: không gửi nếu đã có thông báo cùng `loai`, `bang`, `ban_ghi_id` trong ngày kinh doanh hiện tại (ví dụ báo dưới mức tối thiểu, QT-KH-05).
- Màn nhận thông báo (chuông 🔔 trên thanh trên cùng) thuộc phần chung. Đường dẫn đọc và đánh dấu đã đọc ở mục 12.3.

Loại thông báo của bốn nhánh F1.3, F1.4, F1.6, F1.7:

| `loai` | Người nhận | Khi |
| --- | --- | --- |
| `Dưới tối thiểu` | Thủ kho | Hàng có hạn sử dụng hoặc vật tư có tồn sổ sách < `ton_toi_thieu` (QT-KH-05) |
| `Lô cận hạn`, `Lô hết hạn` | Thủ kho, quản lý ca | Việc tự động đầu ngày (QT-KH-09, 10) |
| `Chờ xác nhận phiếu xuất` | Quản lý ca trong ca | Phiếu hủy, phiếu xuất decor chuyển `Chờ xác nhận` |
| `Phiếu bị trả lại` | Người lập | Quản lý ca trả phiếu xuất về `Nháp`, chủ quán trả lịch ca |
| `Chờ nhận hàng` | Bếp, bar trong ca | Phiếu nhập `Đã nhập kho` |
| `Báo thiếu hàng` | Thủ kho | Bếp, bar báo thiếu hoặc hỏng khi nhận (F1.4.4) |
| `Hàng bị trả lại` | Người lập đề nghị nhập | Phiếu nhập theo đề nghị có dòng bị trả; nội dung nêu mặt hàng, lượng trả và lý do (QT-KH-02) |
| `Chờ duyệt` | Chủ quán hoặc quản lý ca | Định mức, đề xuất thời gian chuẩn, lịch ca, dòng kiểm kê, phiếu đổi ca chờ duyệt |
| `Lịch ca đã công bố` | Nhân viên có ca trong tuần | Chủ quán duyệt lịch ca |
| `Đổi ca` | Người nhận, người xin | Có phiếu đổi ca gửi tới mình; phiếu được duyệt hoặc từ chối |
| `Món tạm ngưng` | Quản lý ca, phục vụ trong ca | Món tự tạm ngưng vì hết tồn hoặc lô hết hạn |
| `Lệch cache` | Chủ quán | Đối chiếu cache hằng đêm thấy lệch (mục 6.8) |

### 6.5. Số chứng từ (`chung/so_chung_tu.py`)

```python
def cap_so(conn, tien_to: str, ngay_kd: str, bang: str, cot: str = "so_phieu") -> str
```

- Dạng `<tiền tố>-<YYYYMMDD của ngày kinh doanh>-<số thứ tự 2 chữ số>`, ví dụ `PN-20261114-03`.
- Số thứ tự = 1 + số lớn nhất đang có cùng tiền tố và ngày. Gọi bên trong giao dịch `BEGIN IMMEDIATE`, nên không trùng.
- Cột `so_phieu` có `UNIQUE`; nếu vẫn trùng thì trả 409 `TRUNG_LAP`.

| Chứng từ | Tiền tố | Bảng |
| --- | --- | --- |
| Phiếu ban hành giá | `BHG` | `phieu_ban_hanh_gia` |
| Đề nghị nhập | `DN` | `phieu_de_nghi_nhap` |
| Phiếu nhập | `PN` | `phieu_nhap` |
| Trả nhà cung cấp | `TR` | `phieu_xuat` |
| Hủy hàng hỏng | `HU` | `phieu_xuat` |
| Hủy lô hết hạn | `HH` | `phieu_xuat` |
| Hủy hàng tươi cuối ngày | `HC` | `phieu_xuat` |
| Xuất vật tư decor | `XD` | `phieu_xuat` |
| Biên bản kiểm kê | `KK` | `bien_ban_kiem_ke.so_bien_ban` |
| Phiếu điều chỉnh | `ĐC` | `phieu_dieu_chinh` |
| Phiếu đổi ca | `DOICA` | `phieu_doi_ca` |

Tiền tố lấy theo dữ liệu mẫu (`BHG`, `HH`, `ĐC`…). Một số màn đang hiện tiền tố khác (`BG-`, `HU-` dùng cho hàng hỏng); xem mục 14, O-4.

### 6.6. Vòng đời chứng từ

Mọi chứng từ của bốn nhánh theo cùng một khuôn. Đường dẫn ở mục 8 đến 11 dùng đúng các động từ dưới đây.

| Động từ | Ý nghĩa | Ví dụ |
| --- | --- | --- |
| `POST /…` | Lập mới ở `Nháp` (hoặc gửi thẳng nếu gửi kèm `"gui": true`) | Lập phiếu nhập |
| `PUT /…/{id}` | Thay nội dung bản nháp. Dòng có `id` thì sửa, dòng không có `id` thì thêm, dòng cũ không gửi lên thì xóa (cần S3) | Sửa phiếu nhập nháp |
| `DELETE /…/{id}` | Xóa bản nháp (cần S3). Phiếu xuất không cần S3: chuyển `Đã hủy` | "Xóa nháp" |
| `/gui` | `Nháp` → chờ duyệt hoặc chờ xác nhận | Gửi chủ quán duyệt |
| `/rut-lai` | Người lập rút về `Nháp` khi còn chờ | Rút lại đề xuất |
| `/tra-lai` | Người duyệt trả về `Nháp`, bắt buộc `lyDo` | Trả lại thủ kho sửa |
| `/duyet`, `/xac-nhan` | Người duyệt chấp nhận; phát sinh ghi sổ nếu có | Xác nhận hủy |
| `/tu-choi` | Người duyệt từ chối, bắt buộc `lyDo` | Từ chối định mức |
| `/huy` | Hủy chứng từ chưa ghi sổ, bắt buộc `lyDo` | Hủy phiếu |

Quy tắc chung:

1. Chứng từ đã ghi sổ hoặc đã duyệt không sửa, không xóa. Sai thì lập chứng từ điều chỉnh (QT-KH-01, NFR-03).
2. Người duyệt khác người lập, khi quy tắc yêu cầu (kiểm kê, đề xuất thời gian chuẩn).
3. Mỗi lần đổi trạng thái ghi `nhat_ky_thao_tac` với `hanh_dong = 'Đổi trạng thái'`, kèm `lyDo` nếu có.
4. Chi tiết chứng từ trả thêm `thaoTacDuocPhep`: danh sách động từ người gọi được dùng lúc này, ví dụ `["sua", "gui", "xoa"]`. Màn dựa vào đó để hiện hoặc ẩn nút, không tự suy quyền.

### 6.7. Kiểm tra trước khi ghi

Trigger là lớp chặn cuối. Backend vẫn kiểm tra trước để thông báo rõ, theo thứ tự:

1. Pydantic: kiểu, trường bắt buộc, miền giá trị (số lượng > 0, ngày hợp lệ) → 422.
2. Quyền (`yeu_cau_quyen`) → 403.
3. Bản ghi tồn tại → 404.
4. Trạng thái hiện tại cho phép thao tác → 409 `XUNG_DOT_TRANG_THAI`.
5. Quy tắc nghiệp vụ cần đọc dữ liệu khác (tồn khả dụng, người duyệt khác người đếm) → 409 `VI_PHAM_QUY_TAC`. Đọc **trong** giao dịch.
6. Ghi. Lỗi từ trigger vẫn đổi sang HTTP theo 4.5.

Kiểm tra nhiều dòng thì gom mọi lỗi vào `chiTiet`, không dừng ở lỗi đầu tiên. Ví dụ màn phiếu nhập hiện "Còn 1 mục cần sửa".

### 6.8. Việc tự động (`chung/viec_tu_dong.py`)

**Đăng ký:** mỗi module khai báo việc của mình trong `viec_tu_dong.py` của module.

```python
@viec_dinh_ky(ma="kho.danh_dau_lo", ten="Đánh dấu lô cận hạn, khóa lô hết hạn",
              luc="06:00", ky="ngay")              # ky: 'ngay' | 'gio' | 'phut' | 'thang'
def danh_dau_lo(conn, ky: str, nguoi: NguoiGoi | None) -> dict: ...   # trả {"soBanGhi": n, ...}
```

**Chạy:** một luồng nền khởi động cùng máy chủ (khi `BAT_VIEC_TU_DONG=1`). Cứ `CHU_KY_VIEC_GIAY` giây:

1. Đọc `bay_gio` từ đồng hồ giả lập (không dùng giờ thật, nên không dùng thư viện hẹn giờ theo giờ thật như APScheduler).
2. Với mỗi việc, tính kỳ đến hạn gần nhất. Ví dụ việc `06:00` hằng ngày, lúc `2026-11-14 07:15` thì kỳ là `2026-11-14`.
3. Nếu `lan_chay_viec` chưa có lần `Xong` của (việc, kỳ) thì chạy trong một giao dịch riêng. Ghi `lan_chay_viec` (thay đổi S2, mục 7.2): bắt đầu, kết thúc, kết quả, số bản ghi, lỗi.
4. Lỗi thì ghi `Lỗi` kèm thông báo, chu kỳ sau thử lại; quá 3 lần lỗi trong cùng kỳ thì dừng và báo chủ quán.

**Chạy ngay:** `POST /he-thong/viec-tu-dong/{ma}/chay` (mục 12.2). Chạy cùng hàm với cùng quy tắc "mỗi kỳ một lần". Thêm `"chayLai": true` để chạy lại kỳ đã `Xong`; dùng khi demo, nhưng mọi việc phải viết sao cho chạy lại không sinh dữ liệu trùng.

**Việc tự động của bốn nhánh F1.3, F1.4, F1.6, F1.7:**

| Mã | Lúc | Làm gì | Quy tắc |
| --- | --- | --- | --- |
| `kho.danh_dau_lo` | 06:00 hằng ngày | Lô `han_su_dung` < ngày kinh doanh → `Hết hạn` (ngày ghi trên hạn vẫn dùng được). Còn lại, số ngày còn ≤ `nguong_can_han_ngay` → `Cận hạn`, ngược lại `Bình thường`. Gọi `ton_kho.sau_khi_doi_ton(..., 'Lô hết hạn')` cho nguyên liệu có lô vừa hết hạn. Báo thủ kho, quản lý ca | QT-KH-09, 10 |
| `nhan_vien.khoa_dong_quan` | 02:00 hằng ngày | Danh sách đóng quán của ngày kinh doanh trước, `thoi_diem_khoa` còn trống → ghi giờ chạy | QT-NV-04 |
| `nhan_vien.cap_nhat_nghi_viec` | 06:00 hằng ngày | Nhân viên `Đang làm` có `ngay_nghi_viec` ≤ ngày kinh doanh → `Đã nghỉ`; gọi `xac_thuc.khoa_tai_khoan_cua_nhan_vien` | QT-NV-01 |
| `kho.doi_chieu_cache` | 03:00 hằng ngày | So `ton_so_sach`, `luong_dang_giu`, `ton_lo` với tổng sổ cái và `giu_ton`. Lệch thì ghi `nhat_ky_thao_tac` và báo chủ quán. Không tự sửa | NFR-03, thiết kế CSDL 6.4 |

Việc tự động của Người 1 (nhả đặt bàn, báo món trễ, hết hạn điểm, xét hạng…) đăng ký cùng cách, trong module của Người 1.

### 6.9. Thay đổi tồn và tình trạng bán (`kho/ton_kho.py`)

Một chỗ duy nhất xử lý mọi hệ quả của việc tồn khả dụng thay đổi (BFD §4, các dòng "Tự tạm ngưng và mở bán lại món", "Ghi giờ hết tồn", "Báo thủ kho khi dưới mức tối thiểu").

```python
NGUYEN_NHAN = ('Nhập hàng', 'Xuất kho', 'Trả tồn giữ', 'Giữ tồn', 'Lô hết hạn', 'Điều chỉnh', 'Định mức mới')

def sau_khi_doi_ton(conn, nguyen_lieu_ids: Iterable[int], nguyen_nhan: str,
                    nguoi: NguoiGoi | None = None) -> KetQuaDoiTon
```

Gọi **cuối giao dịch**, sau khi đã ghi `giao_dich_kho` hoặc `giu_ton`. Hàm làm bốn việc:

1. **Món liên quan:** các món có định mức hiện hành dùng một trong các nguyên liệu này. Đọc `so_phan_con_ban` từ `v_so_phan_con_ban`.
2. **Tự tạm ngưng:** món `Đang bán` có `so_phan_con_ban = 0` → `Tạm ngưng`, `ly_do_tam_ngung = 'Lô hết hạn'` nếu `nguyen_nhan = 'Lô hết hạn'`, còn lại `'Hết tồn'`. Thêm `nhat_ky_trang_thai_mon` (`nguyen_nhan` cùng giá trị). Báo `Món tạm ngưng`.
3. **Tự mở bán lại:** món `Tạm ngưng` với lý do `Hết tồn` hoặc `Lô hết hạn` mà `so_phan_con_ban > 0` → `Đang bán`. Nhật ký `nguyen_nhan`: `Nhập hàng` (khi nhập), `Trả tồn giữ` (khi trả tồn), còn lại `Mở bán lại`. Món tạm ngưng vì `Bếp báo hết` hoặc `Quản lý ca tạm ngưng` **không** tự mở lại (QT-TD-03).
4. **Hàng tươi, giờ hết tồn (QT-KH-05):** với nguyên liệu `Tươi trong ngày`, tồn khả dụng ≤ 0 và chưa có dòng `nhat_ky_het_ton` mở trong ngày → thêm dòng (`thoi_diem_het = bây giờ`). Tồn khả dụng > 0 mà có dòng mở → ghi `thoi_diem_co_lai`.
5. **Dưới mức tối thiểu (QT-KH-05):** nguyên liệu `Có hạn sử dụng` hoặc `Vật tư` có `ton_so_sach < ton_toi_thieu` → `thong_bao.gui(..., 'Dưới tối thiểu', mot_lan_moi_ngay=True)` cho thủ kho.

Trả `KetQuaDoiTon(mon_tam_ngung=[...], mon_mo_ban=[...])` để đường dẫn trả kèm cho màn (ví dụ "Đã mở bán lại 2 món").

### 6.10. Ghi sổ cái kho và phân lô

```python
def ghi_so_cai(conn, *, nguyen_lieu_id, loai, so_luong, gia_von, ma_lo=None,
               dong_nhap_id=None, dong_xuat_id=None, dong_dieu_chinh_id=None,
               gia_tri_dieu_chinh=0, nguoi=None) -> int
def phan_lo_fefo(conn, nguyen_lieu_id, so_luong, cho_phep_het_han=False) -> list[tuple[str, float]]
```

- `ghi_so_cai` thêm một dòng `giao_dich_kho` với `thoi_diem = bay_gio`, `ngay_kd = ngay_kd()`, `nhan_vien_id = nguoi.nhan_vien_id`. Trigger cập nhật `ton_so_sach`, `ton_lo`, `gia_von_binh_quan` (thiết kế CSDL 6.4). Dấu của `so_luong`: nhập dương, xuất âm.
- **Giá vốn của dòng:** nhập = `don_gia ÷ he_so_quy_doi` (theo ĐVT kho); xuất, hủy, trả = `nguyen_lieu.gia_von_binh_quan` đọc trong giao dịch; điều chỉnh số lượng phiếu nhập = đơn giá của dòng nhập gốc (thiết kế CSDL 7.17).
- **Phân lô hết hạn trước (QT-KH-08):** lấy các lô `ton_lo > 0`, trạng thái `Bình thường` hoặc `Cận hạn`, sắp theo `han_su_dung` tăng dần rồi `ma_lo`, trừ dần đến đủ. Không đủ thì 409 `VI_PHAM_QUY_TAC` "Không đủ tồn lô". `ngay_goi` (ngày kinh doanh lúc gọi món) truyền vào khi xuất hao hụt của món đang giữ tồn: lô còn hạn vào ngày đó vẫn xuất được dù nay đã `Hết hạn` (QT-KH-10), sau khi dùng hết lô còn hạn.
- **Không để tồn sổ sách nhỏ hơn lượng đang giữ (QT-KH-03):** trước khi ghi xuất, kiểm tra `ton_so_sach − so_luong_xuat ≥ luong_dang_giu`. CHECK trên `nguyen_lieu` cũng chặn, nhưng backend kiểm tra trước để báo rõ tên nguyên liệu.

## 7. Thay đổi schema cần thống nhất

Các thay đổi dưới đây sửa `db/schema.sql` trên nhánh `database`. Người 2 soạn, **Người 1 duyệt** trước khi gộp. S1 và S2 bắt buộc; S7 là lớp chặn cuối, không đổi bảng hay cột; S3 đến S6 cần cho một số nút trên màn, nếu nhóm không đồng ý thì nút tương ứng bị bỏ (ghi ở từng đường dẫn).

| # | Thay đổi | Bắt buộc | Ảnh hưởng nếu không làm |
| --- | --- | --- | --- |
| S1 | Đồng hồ giả lập trong CSDL | Có | View, trigger dùng ngày thật 13/12/2026 thay vì 14/11/2026 |
| S2 | Bảng `lan_chay_viec` | Có | Việc tự động có thể chạy hai lần trong một kỳ |
| S3 | Cho xóa bản ghi nháp | Nên | Các nút "Xóa nháp", bỏ dòng khỏi bản nháp không làm được |
| S4 | Kết quả nhận hàng của bếp, bar | Nên | Nút "Báo thiếu hoặc hỏng" (F1.4.4) không lưu được |
| S5 | Thủ kho tự xác nhận phiếu trả nhà cung cấp | Nên | Phiếu trả NCC phải chờ quản lý ca xác nhận, khác BFD |
| S6 | Ghi chú của quản lý ca trên báo cáo ngày | Nên | Ô "Ghi chú của quản lý ca" (F1.7.6) không lưu được |
| S7 | Trigger `trg_order_khong_mo_lai`, `trg_yeu_cau_decor_da_huy` | Nên | Câu lệnh sửa thẳng CSDL có thể mở lại order đã đóng hoặc dùng lại yêu cầu decor đã hủy |
| S8 | Cột, CHECK và trigger ở mục 7.0 | Bắt buộc | Không sửa được các lỗi DEF-040, 092, 096, 132, 133, 137, 149, 212, 235 |
| S9 | Mã OTP mục đích `Tra cứu đặt bàn` | Có | Khách không đăng nhập tra cứu đặt bàn chỉ bằng số điện thoại: ai biết số đều xem được lịch hẹn (NFR-10) |
| S10 | Bảng, cột, trigger sửa lỗi vô lý thực tế ở mục 7.8 | Bắt buộc | Không sửa được VL-05, 07, 08, 09, 15, 17, 19, 20 trong [báo cáo lỗi vô lý](../kiem-tra/bao-cao-loi-vo-ly-thuc-te.md) |

### 7.0. S8 – Sửa các lỗi phải đổi schema

Nằm ở `app/chung/bo_sung_csdl.py` vì phải nới CHECK của bảng có sẵn. `python tao_csdl.py --nang-cap` áp cho CSDL đã có dữ liệu: tự sao lưu, chạy trong một giao dịch, kiểm `integrity_check` và `foreign_key_check`, chạy lại không đổi gì. Không dòng nào bị xóa; cột mới để trống với dữ liệu cũ. Các cột bị bỏ là cột suy được từ cột khác hoặc từ chứng từ gốc (`COT_BO`, thiết kế CSDL 12.2): dữ liệu được chuyển hoặc đối chiếu trước khi bỏ, có dòng lệch thì dừng và giữ nguyên CSDL. Máy chủ từ chối khởi động nếu CSDL chưa nâng cấp.

| Đối tượng | Thay đổi | Quy tắc |
| --- | --- | --- |
| `phieu_hoan_tien` | Thêm `ma_giao_dich`, `ly_do_tu_choi`; trigger trên `dong_hoan` nhận số tiền đã làm tròn | QT-HD-05, 08 |
| `phieu_hoan_coc` | Thêm `ly_do_tu_choi`; phiếu `Từ chối` được gửi lại `Chờ duyệt` | QT-HD-11 |
| `mau_voucher`, `voucher` | Thêm `nhom_mon_id`, phạm vi `Nhóm món` | QT-KQ-05 |
| `dong_xuat` | Thực xuất 0 với vật tư decor theo danh mục | QT-KH-12 |
| `phu_thu` | Giá trị 0 | QT-HD-03 |
| `trg_hoa_don_sau_thanh_toan`, `trg_gdk_lo` | Xuất bán, hao hụt lấy được lô `Hết hạn` nếu lúc gọi món lô còn hạn, sau khi dùng hết lô còn hạn | QT-KH-10 |
| `trg_hoa_don_thanh_toan` | Điểm cộng so theo chính sách của ngày kinh doanh, không phải ngày lịch | QT-KQ-03 |
| `trg_thu_coc_them`, `trg_yeu_cau_decor_coc_sua`, `trg_xoa_hang_muc_decor` | Đổi gói sau khi cọc, thu bù phần thiếu | QT-BG-11 |

### 7.1. S1 – Đồng hồ giả lập

```sql
CREATE TABLE dong_ho_he_thong (
    id          INTEGER PRIMARY KEY CHECK (id = 1),
    moc_gia_lap TEXT,                       -- NULL: dùng giờ thật
    moc_thuc    TEXT,                       -- giờ thật lúc đặt mốc
    CHECK ((moc_gia_lap IS NULL) = (moc_thuc IS NULL)),
    CHECK (datetime(moc_gia_lap) IS moc_gia_lap),
    CHECK (datetime(moc_thuc) IS moc_thuc)
) STRICT;
INSERT INTO dong_ho_he_thong (id) VALUES (1);

-- Giờ hiện tại của hệ thống: giờ giả lập chạy tiếp từ mốc, hoặc giờ thật
CREATE VIEW v_bay_gio AS
SELECT b.bay_gio, date(b.bay_gio, '-6 hours') AS ngay_kd
FROM (SELECT coalesce(
        (SELECT datetime(julianday(moc_gia_lap) + julianday('now', 'localtime') - julianday(moc_thuc))
           FROM dong_ho_he_thong WHERE id = 1 AND moc_gia_lap IS NOT NULL),
        datetime('now', 'localtime')) AS bay_gio) b;
```

Sửa 8 chỗ đang lấy giờ thật trong view và trigger:

| Chỗ | Đang là | Đổi thành |
| --- | --- | --- |
| `v_gia_hien_hanh` | `datetime('now', 'localtime')` | `(SELECT bay_gio FROM v_bay_gio)` |
| `v_dinh_muc_hien_hanh` (2 chỗ) | `datetime('now', 'localtime')` | `(SELECT bay_gio FROM v_bay_gio)` |
| `v_lo_hang_con_han` | `date('now', 'localtime', '-6 hours')` | `(SELECT ngay_kd FROM v_bay_gio)` |
| `v_nguong_hang_hien_hanh` | `date('now', 'localtime')` | `(SELECT date(bay_gio) FROM v_bay_gio)` |
| `trg_nguong_hang_khoa_them` | `date('now', 'localtime')` | `(SELECT date(bay_gio) FROM v_bay_gio)` |
| `trg_nhan_vien_trang_thai_them`, `trg_nhan_vien_trang_thai` | `date('now', 'localtime')` | `(SELECT date(bay_gio) FROM v_bay_gio)` |

**19 cột có `DEFAULT (datetime('now', 'localtime'))`** (`tao_luc` của 17 bảng danh mục, `nhat_ky_thao_tac.thoi_diem`, `thong_bao.thoi_diem`) **không đổi được**, vì SQLite không cho biểu thức `DEFAULT` đọc bảng hay view. Thay vào đó, quy ước cho **cả hai người**: backend luôn ghi giá trị các cột này tường minh bằng `dong_ho.bay_gio(conn)`. Giá trị mặc định chỉ còn tác dụng khi sửa dữ liệu bằng tay trong DB Browser.

Vì sao không dùng hàm tự định nghĩa `bay_gio()` đăng ký từ Python: `db/ket-noi.sql` đặt `trusted_schema = OFF`, khi đó SQLite chỉ cho view và trigger gọi hàm ứng dụng có cờ `SQLITE_INNOCUOUS`, mà `sqlite3` của Python không đặt được cờ này. Bảng một dòng tránh được vấn đề đó và DB Browser cũng thấy cùng giờ.

### 7.2. S2 – Lần chạy việc tự động

```sql
CREATE TABLE lan_chay_viec (
    id              INTEGER PRIMARY KEY,
    ma_viec         TEXT NOT NULL,              -- 'kho.danh_dau_lo'
    ky              TEXT NOT NULL,              -- '2026-11-14' (ngày), '2026-11-14 18:05' (phút), '2026-11' (tháng)
    kich_hoat       TEXT NOT NULL CHECK (kich_hoat IN ('Tự động', 'Bấm tay')),
    nhan_vien_id    INTEGER REFERENCES nhan_vien(id),     -- người bấm "chạy ngay"
    bat_dau         TEXT NOT NULL,
    ket_thuc        TEXT,
    trang_thai      TEXT NOT NULL CHECK (trang_thai IN ('Đang chạy', 'Xong', 'Lỗi')),
    so_ban_ghi      INTEGER,
    ket_qua         TEXT,                       -- JSON tóm tắt
    loi             TEXT,
    CHECK ((kich_hoat = 'Bấm tay') = (nhan_vien_id IS NOT NULL)),
    CHECK ((trang_thai = 'Đang chạy') = (ket_thuc IS NULL)),
    CHECK ((trang_thai = 'Lỗi') = (loi IS NOT NULL)),
    CHECK (datetime(bat_dau) IS bat_dau),
    CHECK (datetime(ket_thuc) IS ket_thuc)
) STRICT;
CREATE INDEX ix_lan_chay_viec ON lan_chay_viec (ma_viec, ky);
CREATE TRIGGER trg_xoa_lan_chay_viec BEFORE DELETE ON lan_chay_viec
BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa lần chạy việc tự động'); END;
```

Không đặt `UNIQUE (ma_viec, ky)`, vì "chạy lại" khi demo tạo thêm lần chạy cho cùng kỳ.

### 7.3. S3 – Cho xóa bản ghi nháp

Các trigger `trg_xoa_*` hiện chặn xóa mọi bản ghi, kể cả bản nháp chưa ảnh hưởng sổ sách. Trong khi đó giao diện có nút "Xóa nháp" (F1.3.3, F1.4.4, F1.4.5, F1.4.15) và các màn cho bỏ dòng khỏi bản nháp.

Đề xuất: mỗi trigger chỉ chặn khi bản ghi **không còn là nháp**. Ví dụ:

```sql
DROP TRIGGER trg_xoa_dong_nhap;
CREATE TRIGGER trg_xoa_dong_nhap BEFORE DELETE ON dong_nhap
WHEN (SELECT trang_thai FROM phieu_nhap WHERE id = OLD.phieu_nhap_id) <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa dòng nhập đã ghi sổ; lập phiếu điều chỉnh'); END;
```

| Bảng | Được xóa khi |
| --- | --- |
| `phieu_ban_hanh_gia`, `gia_ban` | Phiếu `Nháp` |
| `dinh_muc` | Dòng `Nháp` |
| `phieu_de_nghi_nhap`, `dong_de_nghi_nhap` | Phiếu `Mới` |
| `phieu_nhap`, `dong_nhap`, `lo_hang` (lô của dòng nhập) | Phiếu `Nháp` |
| `dong_xuat` | Phiếu `Nháp` (phiếu xuất thì chuyển `Đã hủy`, không xóa) |
| `phieu_dieu_chinh`, `dong_dieu_chinh` | Phiếu `Nháp` |
| `phan_ca` | Lịch ca tuần `Nháp` |
| `phieu_dang_ky_ca`, `dong_dang_ky_ca` | Phiếu `Nháp` |
| `dong_dong_quan` | Danh sách chưa khóa và dòng chưa có `gio_xong` |

Mỗi lần xóa vẫn ghi `nhat_ky_thao_tac` (`hanh_dong = 'Xóa nháp'`, `du_lieu_cu` = bản ghi bị xóa), nên không mất dấu vết (NFR-03).

Thêm hai trigger `AFTER DELETE` trên `dong_nhap`, `dong_xuat` tính lại `phieu_nhap.tong_tien`, `phieu_xuat.tong_gia_tri`, vì cache tổng phiếu trước đây chỉ tính lại khi thêm, sửa dòng.

Cách khác nếu nhóm không muốn xóa: thêm trạng thái `Đã hủy` cho từng chứng từ. Cách này cần sửa nhiều `CHECK` và trigger chuyển trạng thái hơn, và các dòng bị bỏ khỏi bản nháp vẫn phải xóa.

### 7.4. S4 – Kết quả nhận hàng

```sql
ALTER TABLE dong_nhap ADD COLUMN ket_qua_nhan TEXT CHECK (ket_qua_nhan IN ('Đủ', 'Thiếu hoặc hỏng'));
ALTER TABLE dong_nhap ADD COLUMN ghi_chu_nhan TEXT;
ALTER TABLE dong_nhap ADD COLUMN ly_do_tra_lai TEXT;
-- ket_qua_nhan có thì phải có nguoi_nhan_id; ket_qua_nhan = 'Thiếu hoặc hỏng' thì phải có ghi_chu_nhan
```

SQLite không thêm được `CHECK` nhiều cột bằng `ALTER TABLE`, nên hai ràng buộc trong chú thích là trigger `trg_dong_nhap_nhan_hang` (xem `backend/sql/bo-sung.sql`). Dữ liệu mẫu có dòng chỉ ghi người nhận, không có kết quả: hiểu là nhận đủ.

`ly_do_tra_lai` được thêm qua `COT_MOI`; `CHECK_NOI` nới `so_luong_tra_lai < so_luong_giao` thành `<=`. Trigger `trg_dong_nhap_khoa` khóa cả lý do khi phiếu đã nhập kho. Dòng thiếu lý do vẫn lưu nháp được, nhưng có lỗi trong `kiemTra` và không thể nhập kho.

### 7.5. S5 – Phiếu trả nhà cung cấp

BFD F1.4.5 chỉ có thủ kho, không có bước quản lý ca xác nhận. Trigger `trg_phieu_xuat_xac_nhan` hiện bắt mọi loại phiếu xuất do quản lý ca hoặc chủ quán xác nhận. Đề xuất thêm điều kiện `AND NEW.loai <> 'Trả nhà cung cấp'`. Thủ kho lưu phiếu trả thì phiếu đi thẳng `Nháp` → `Chờ xác nhận` → `Đã xác nhận` trong cùng giao dịch, `nguoi_xac_nhan_id` = thủ kho.

### 7.6. S6 – Ghi chú báo cáo ngày

```sql
ALTER TABLE bao_cao_ngay ADD COLUMN ghi_chu_quan_ly TEXT;
```

Thêm `ghi_chu_quan_ly` vào danh sách cột của `trg_bao_cao_ngay_khoa`, để sau khi chốt không sửa được.

### 7.7. S9 – Mã OTP tra cứu đặt bàn

Thêm `'Tra cứu đặt bàn'` vào `CHECK (muc_dich IN (...))` của `ma_xac_nhan_sms`; mục đích này không gắn `dat_ban_id`. Nới `CHECK` tại chỗ trong `app/chung/bo_sung_csdl.py` cùng cách với S8, nên `python tao_csdl.py --nang-cap` áp được cho CSDL đã có dữ liệu.

### 7.8. S10 – Sửa các lỗi vô lý so với thực tế

Bảng và trigger mới nằm ở `backend/sql/s10.sql`; cột mới, `CHECK` nới và trigger đổi nằm ở `app/chung/bo_sung_csdl.py`, áp cho CSDL đang có bằng `python tao_csdl.py --nang-cap` như S8.

| Đối tượng | Thay đổi | Quy tắc |
| --- | --- | --- |
| `phieu_khach_bo_ve` *(mới)* | Phiếu báo khách bỏ về không trả tiền: `Chờ duyệt`, `Đã duyệt`, `Từ chối`, `Đã hủy`; người duyệt khác người báo; `so_tien` chụp lúc duyệt | QT-HD-12 |
| `don_goi_mon.ly_do_dong` | Thêm `Khách đi, chưa gọi món`, `Khách bỏ về không trả tiền`; trigger đòi order không còn món phải tính tiền, bỏ về thì có phiếu đã duyệt | QT-HD-12 |
| `tien_dau_ca` *(mới)* | Mỗi dòng lịch ca một dòng: số tiền, người giao, giờ giao, giờ xác nhận; đã xác nhận thì khóa | QT-HD-07 |
| `phieu_hoan_tien` | Thêm `thoi_diem_chi` (trống: đã duyệt, chưa chi; người chi là chủ của `phan_ca_id`); kiểm ca đã chốt lúc chi thay vì lúc duyệt | QT-HD-05, 07 |
| `huy_mon.cach_xu_ly` | `Làm lại`, `Bỏ khỏi hóa đơn`, `Khách bỏ về`; trống là đề nghị hủy thường | QT-BG-14, QT-HD-12 |
| `dat_ban.qua_moc_hoan_coc` | 1 khi dời tiệc sau mốc 24 giờ của giờ hẹn cũ | QT-BG-11 |
| `hoa_don.coc_du_tra_khach` | Phần cọc lớn hơn cả hóa đơn, trả lại khách bằng tiền mặt | QT-HD-09 |
| `phieu_doi_ca.xep_thay` | 1 khi quản lý ca hoặc chủ quán xếp người thay; người xếp là `nguoi_duyet_id` | QT-NV-05 |
| `dong_dong_quan.viec_duoc_giao` | Thêm `Phục vụ bàn cuối` | QT-NV-04 |
| `trg_hoan_coc_them`, `trg_hoan_coc_sua` | Bên hủy là `Nhân viên` (quán) thì không xét mốc 24 giờ | QT-BG-11 |
| `tham_so` | Thêm `PHUT_CHOT_CA_SAU_GIO` = 30 | QT-HD-07 |

## 8. Contract API – F1.3 Thực đơn (`/thuc-don`)

Cách đọc mỗi đường dẫn:

- **Màn**: form BFD dùng đường dẫn. **Quyền**: mã ở 4.6. **Quy tắc**: mã quy tắc nghiệp vụ.
- **Gửi lên** và **Trả về**: JSON. Trường có `?` là không bắt buộc.
- **Xử lý**: các bước trong một giao dịch (với đường dẫn ghi), tên bảng và cột thật.
- **Lỗi riêng**: ngoài các lỗi chung ở 4.5.

### 8.1. F1.3.1 Nhóm món

**Đối tượng `NhomMon`**

```json
{ "id": 3, "ma": "MOI", "ten": "Mồi nhậu", "loai": "Món ăn", "thuTu": 2,
  "hienTrenApp": true, "dangDung": true, "soMonDangBan": 18 }
```

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /thuc-don/nhom-mon` | `DA_DANG_NHAP` | Danh sách nhóm món, sắp theo `thuTu` |
| `POST /thuc-don/nhom-mon` | `CHU_QUAN`, `QUAN_LY_CA` | Thêm nhóm |
| `PATCH /thuc-don/nhom-mon/{id}` | `CHU_QUAN`, `QUAN_LY_CA` | Sửa tên, loại, hiện trên app, ngừng dùng |
| `PUT /thuc-don/nhom-mon/thu-tu` | `CHU_QUAN`, `QUAN_LY_CA` | Đổi thứ tự hiện trên app |

**`GET /thuc-don/nhom-mon`**

- Tham số: `dangDung?` (`true`/`false`).
- Trả về: `{ "duLieu": [NhomMon], "tongSo", "nhomHeThong": [ { "ten": "Bán chạy", "moTa": "Lập sau khi chốt báo cáo ngày", "soMon": 8 } ] }`.
- `soMonDangBan` = số món `Đang bán` của nhóm. `nhomHeThong` là nhóm "Bán chạy" lấy từ `v_ban_chay_hien_hanh` (QT-KQ-09), không có trong `nhom_mon`, không sửa được.

**`POST /thuc-don/nhom-mon`**

- Gửi lên: `{ "ma", "ten", "loai": "Món ăn" | "Đồ uống" | "Khác", "thuTu?", "hienTrenApp?": true }`.
- Xử lý: thêm `nhom_mon` (`tao_boi`, `tao_luc`); `thuTu` trống thì lấy lớn nhất + 1; ghi nhật ký `Thêm`.
- Trả về: `201`, `NhomMon`.
- Lỗi riêng: 409 `TRUNG_LAP` khi trùng `ma`.

**`PATCH /thuc-don/nhom-mon/{id}`**

- Gửi lên: một hoặc nhiều trường `ten`, `loai`, `hienTrenApp`, `dangDung`.
- Xử lý: cập nhật, ghi `sua_boi`, `sua_luc`, nhật ký `Sửa`.
- Lỗi riêng: 409 `VI_PHAM_QUY_TAC` khi đặt `dangDung = false` mà nhóm còn món chưa `Ngừng kinh doanh` ("Chuyển các món sang nhóm khác hoặc ngừng kinh doanh trước").

**`PUT /thuc-don/nhom-mon/thu-tu`**

- Gửi lên: `{ "thuTu": [ { "id": 1, "thuTu": 1 }, { "id": 3, "thuTu": 2 } ] }`. Phải gồm mọi nhóm đang dùng.
- Trả về: danh sách `NhomMon` mới.

### 8.2. F1.3.2 Món và đề xuất thời gian chuẩn

**Đối tượng `MonTomTat`** (dòng danh sách)

```json
{ "id": 21, "ma": "M021", "ten": "Gà rang muối (nửa con)",
  "nhomMon": { "id": 3, "ten": "Mồi nhậu" }, "donViBan": "Đĩa", "noiCheBien": "Bếp",
  "thoiGianChuanPhut": 20, "giaHienHanh": 180000, "trangThai": "Đang bán", "lyDoTamNgung": null,
  "coDinhMuc": true, "anKhoiBanChay": false, "hinhAnh": "/api/tep/anh/M021.jpg",
  "deXuatDangCho": { "id": 4, "phutDeXuat": 22 } }
```

**Đối tượng `MonChiTiet`** = `MonTomTat` cộng:

```json
{ "moTa": "…", "taoLuc": "2025-01-05 09:00:00",
  "dinhMucHienHanh": { "soBan": 2, "tomTat": "Gà ta 0,5 con, Muối hạt 0,02 kg" },
  "thoiGianRaMonHomNay": { "soDong": 19, "trungBinhPhut": 21.4, "soTreHan": 6 },
  "lanDoiThoiGianGanNhat": { "thoiDiem": "2026-09-10 15:00:00", "tuPhut": 18, "denPhut": 20, "nguoiDuyet": { "id": 1, "hoTen": "Phạm Quốc Hưng" } },
  "deXuat": [ DeXuatThoiGian ],
  "thaoTacDuocPhep": ["sua", "ngungKinhDoanh", "deXuatThoiGian", "duyetDeXuat"] }
```

**Đối tượng `DeXuatThoiGian`**

```json
{ "id": 4, "phutHienTai": 20, "phutDeXuat": 22, "lyDo": "14/11 trễ 6 lần giờ cao điểm",
  "nguoiDeXuat": { "id": 15, "hoTen": "Hoàng Văn Bình" }, "thoiDiemDeXuat": "2026-11-14 23:10:00",
  "trangThai": "Chờ duyệt", "nguoiDuyet": null, "thoiDiemDuyet": null, "lyDoTuChoi": null }
```

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /thuc-don/mon` | `DA_DANG_NHAP` | Danh sách món |
| `GET /thuc-don/mon/{id}` | `DA_DANG_NHAP` | Chi tiết món |
| `POST /thuc-don/mon` | `CHU_QUAN`, `QUAN_LY_CA` | Thêm món |
| `PATCH /thuc-don/mon/{id}` | `CHU_QUAN`, `QUAN_LY_CA` | Sửa món |
| `POST /thuc-don/mon/{id}/anh` | `CHU_QUAN`, `QUAN_LY_CA` | Đổi ảnh món |
| `POST /thuc-don/mon/{id}/ngung-kinh-doanh` | `CHU_QUAN` | Ngừng kinh doanh |
| `POST /thuc-don/mon/{id}/kinh-doanh-lai` | `CHU_QUAN` | Kinh doanh lại món đã ngừng |
| `POST /thuc-don/mon/{id}/de-xuat-thoi-gian` | `BEP_TRUONG` | Đề xuất thời gian chuẩn |
| `POST /thuc-don/de-xuat-thoi-gian/{id}/rut-lai` | `BEP_TRUONG` (người đề xuất) | Rút lại đề xuất |
| `POST /thuc-don/de-xuat-thoi-gian/{id}/duyet` | `CHU_QUAN` | Duyệt đề xuất |
| `POST /thuc-don/de-xuat-thoi-gian/{id}/tu-choi` | `CHU_QUAN` | Từ chối đề xuất |
| `GET /tep/anh/{tenTep}` | Không cần đăng nhập | Ảnh món (file tĩnh) |

**`GET /thuc-don/mon`**

- Tham số: `nhomMonId?`, `trangThai?` (`Đang bán` | `Tạm ngưng` | `Ngừng kinh doanh`; mặc định mọi trạng thái trừ `Ngừng kinh doanh`), `noiCheBien?`, `coDeXuatCho?` (`true`: chỉ món có đề xuất `Chờ duyệt`, cho bộ lọc "Đề xuất thời gian chuẩn"), `tuKhoa?`, `trang?`, `soDong?`.
- Trả về: danh sách `MonTomTat`, `demTheo` theo nhóm món và `{ "Ngừng kinh doanh": 3, "Đề xuất đang chờ": 1 }`.
- Nguồn: `mon` nối `nhom_mon`, `v_gia_hien_hanh`, `de_xuat_thoi_gian_chuan` (`Chờ duyệt`).

**`GET /thuc-don/mon/{id}`**

- Trả về: `MonChiTiet`.
- `thoiGianRaMonHomNay` lấy từ `v_thoi_gian_ra_mon` của ngày kinh doanh hiện tại (`so_phut`, `tre_han`).
- `lanDoiThoiGianGanNhat` là đề xuất `Đã duyệt` gần nhất.
- `deXuat`: mọi đề xuất của món, mới nhất trước.

**`POST /thuc-don/mon`**

- Gửi lên: `{ "ma", "ten", "nhomMonId", "donViBan", "noiCheBien": "Bếp" | "Bếp nướng" | "Bar", "thoiGianChuanPhut", "coDinhMuc?": true, "moTa?" }`.
- Kiểm tra: `ma` chỉ gồm chữ không dấu, số và dấu gạch ngang (422).
- Xử lý: thêm `mon` ở `Đang bán`. `thoiGianChuanPhut` chỉ đặt được lúc thêm; sau đó chỉ đổi qua đề xuất (trigger `trg_mon_thoi_gian_chuan`).
- Ghi chú: món chưa có giá thì không gọi được. Màn nên nhắc "Lập phiếu ban hành giá cho món mới" (F1.3.3). Món có định mức mà chưa có định mức đã duyệt thì `so_phan_con_ban = 0` nên sẽ bị tự tạm ngưng ở lần đổi tồn đầu tiên.
- Lỗi riêng: 409 `TRUNG_LAP` (mã).

**`PATCH /thuc-don/mon/{id}`**

- Gửi lên: một hoặc nhiều trường `ten`, `nhomMonId`, `donViBan`, `noiCheBien`, `moTa`, `coDinhMuc`, `anKhoiBanChay`.
- Quyền thêm: `anKhoiBanChay` chỉ `CHU_QUAN` (QT-BC-06). Quản lý ca gửi trường này → 403.
- Không nhận `thoiGianChuanPhut`, `trangThai`, `giaHienHanh` (422 kèm hướng dẫn dùng đường dẫn tương ứng).

**`POST /thuc-don/mon/{id}/anh`**

- Gửi lên: `multipart/form-data`, trường `tep` (JPEG hoặc PNG, tối đa 2 MB).
- Xử lý: lưu vào `THU_MUC_ANH/mon-<id món>-<số ngẫu nhiên>.<đuôi>` (không dùng mã món vì mã do người dùng gõ), ghi `mon.hinh_anh = "/api/tep/anh/<tên>"`. Không xóa file cũ (giữ dấu vết).
- Trả về: `{ "hinhAnh": "/api/tep/anh/mon-21-8f3a1c.jpg" }`.

**`POST /thuc-don/mon/{id}/ngung-kinh-doanh`** (QT-TD-03)

- Gửi lên: `{ "lyDo" }`.
- Xử lý: `mon.trang_thai = 'Ngừng kinh doanh'`, `ly_do_tam_ngung = NULL`; thêm `nhat_ky_trang_thai_mon` (`nguyen_nhan = 'Chủ quán ngừng kinh doanh'`, `ly_do`).
- Lỗi riêng: 409 khi món đang có dòng order chưa xong (`dong_order` `Chờ làm`, `Đang làm`): "Món còn dòng đang chế biến".

**`POST /thuc-don/mon/{id}/kinh-doanh-lai`**

- Xử lý: `Ngừng kinh doanh` → `Đang bán`, rồi gọi `ton_kho.sau_khi_doi_ton` cho nguyên liệu của món để tự tạm ngưng ngay nếu hết tồn.

**`POST /thuc-don/mon/{id}/de-xuat-thoi-gian`** (thiết kế CSDL 7.19)

- Gửi lên: `{ "phutDeXuat": 22, "lyDo": "…" }`.
- Xử lý: thêm `de_xuat_thoi_gian_chuan` `Chờ duyệt`, `phut_hien_tai` = `mon.thoi_gian_chuan_phut`, `nguoi_de_xuat_id`, `thoi_diem_de_xuat`. Báo chủ quán (`Chờ duyệt`).
- Lỗi riêng: 409 khi món đã có đề xuất chờ (`ux_de_xuat_tgc_cho`), khi `phutDeXuat` bằng thời gian hiện tại, khi món ngừng kinh doanh (trigger `trg_de_xuat_tgc_them`).

**`POST /thuc-don/de-xuat-thoi-gian/{id}/rut-lai`**: `Chờ duyệt` → `Đã rút`. Chỉ người đề xuất.

**`POST /thuc-don/de-xuat-thoi-gian/{id}/duyet`**

- Xử lý: đề xuất → `Đã duyệt`, `nguoi_duyet_id`, `thoi_diem_duyet = bây giờ`. Trigger `trg_de_xuat_tgc_duyet` ghi `mon.thoi_gian_chuan_phut` và `mon.sua_luc = thoi_diem_duyet`. Dòng order đã gửi giữ `han_ra_mon` cũ (QT-BG-09). Báo người đề xuất.
- Lỗi riêng: 409 khi chủ quán tự duyệt đề xuất của chính mình (CHECK `nguoi_duyet_id <> nguoi_de_xuat_id`).

**`POST /thuc-don/de-xuat-thoi-gian/{id}/tu-choi`**: gửi `{ "lyDo?" }`; `Chờ duyệt` → `Từ chối`. Báo người đề xuất.

Ca thử bắt buộc: bếp trưởng đề xuất Gà rang muối 20 → 22 phút lúc 23:10 ngày 14/11, chủ quán duyệt; `mon.thoi_gian_chuan_phut = 22`; đề xuất thứ hai khi đề xuất đầu còn chờ bị 409.

### 8.3. F1.3.3 Phiếu ban hành giá bán

**Đối tượng `PhieuBanHanhGia`**

```json
{ "id": 7, "soPhieu": "BHG-20261116-01", "hieuLucTu": "2026-11-17 06:00:00", "trangThai": "Nháp",
  "lyDo": null, "ghiChu": null, "nguoiLap": { "id": 1, "hoTen": "Phạm Quốc Hưng" }, "taoLuc": "2026-11-16 10:00:00",
  "dong": [ { "id": 31, "monId": 34, "ma": "M034", "ten": "Mực nướng sa tế", "donViBan": "Đĩa",
              "giaHienHanh": 150000, "giaMoi": 165000, "chenhLechPhanTram": 10.0 } ],
  "thaoTacDuocPhep": ["sua", "xoa", "banHanh"] }
```

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /thuc-don/phieu-ban-hanh-gia` | `CHU_QUAN`, `QUAN_LY_CA` | Danh sách phiếu |
| `GET /thuc-don/phieu-ban-hanh-gia/{id}` | `CHU_QUAN`, `QUAN_LY_CA` | Chi tiết |
| `POST /thuc-don/phieu-ban-hanh-gia` | `CHU_QUAN` | Lập phiếu nháp |
| `PUT /thuc-don/phieu-ban-hanh-gia/{id}` | `CHU_QUAN` | Sửa phiếu nháp |
| `DELETE /thuc-don/phieu-ban-hanh-gia/{id}` | `CHU_QUAN` | Xóa nháp (cần S3) |
| `POST /thuc-don/phieu-ban-hanh-gia/{id}/ban-hanh` | `CHU_QUAN` | Ban hành |

**`GET /thuc-don/phieu-ban-hanh-gia`**: tham số `trangThai?`; trả danh sách (không kèm dòng) có `soMon`, mới nhất trước. Màn dùng cho mục "Phiếu đã ban hành".

**`POST /thuc-don/phieu-ban-hanh-gia`** (QT-TD-01)

- Gửi lên: `{ "hieuLucTu": "2026-11-17 06:00:00", "lyDo?", "ghiChu?", "dong": [ { "monId": 34, "gia": 165000 } ] }`.
- Kiểm tra: `hieuLucTu` > bây giờ; không trùng `hieu_luc_tu` của phiếu khác (`UNIQUE`); mỗi món một dòng; món không `Ngừng kinh doanh`; `gia` > 0 và là bội số 1.000 (tham số `DON_VI_LAM_TRON`).
- Xử lý: `cap_so('BHG', ngay_kd)`; thêm `phieu_ban_hanh_gia` `Nháp`, các `gia_ban`.
- Trả về: `201`, `PhieuBanHanhGia`. `giaHienHanh` của dòng đọc từ `v_gia_hien_hanh` lúc trả.

**`PUT /thuc-don/phieu-ban-hanh-gia/{id}`**: cùng nội dung như `POST`, chỉ khi `Nháp`. Dòng bỏ đi cần S3; không có S3 thì chỉ sửa giá, thêm dòng.

**`POST /thuc-don/phieu-ban-hanh-gia/{id}/ban-hanh`**

- Gửi lên: `{ "lyDo": "Giá mực nhập tăng 10%" }` (bắt buộc, CHECK `trang_thai = 'Nháp' OR ly_do IS NOT NULL`).
- Kiểm tra: còn ít nhất một dòng; `hieu_luc_tu` chưa qua (nếu đã qua thì 409, sửa ngày hiệu lực trước).
- Xử lý: `trang_thai = 'Đã ban hành'`, `ly_do`. Từ `hieu_luc_tu`, `v_gia_hien_hanh` tự trả giá mới; dòng order đã gọi giữ `gia_luc_goi` cũ (QT-TD-01).
- Lỗi riêng: trigger `trg_ban_hanh_gia_sua` (không phải chủ quán, phiếu đã ban hành).

Ca thử bắt buộc: phiếu hiệu lực 17/11 06:00; trước mốc `v_gia_hien_hanh` của M034 vẫn là 150.000, sau mốc (đặt `GIO_GIA_LAP` qua mốc) là 165.000.

### 8.4. F1.3.4 Định mức món

Một **bản định mức** của món = các dòng `dinh_muc` cùng `mon_id` và `hieu_luc_tu`. Số bản đánh theo thứ tự `hieu_luc_tu` của các bản `Đã duyệt`, bản đang lập là số tiếp theo.

**Đối tượng `BanDinhMuc`**

```json
{ "soBan": 3, "hieuLucTu": "2026-11-16 06:00:00", "hieuLucDen": null, "trangThai": "Chờ duyệt",
  "nguoiLap": { "id": 15, "hoTen": "Hoàng Văn Bình" }, "thoiDiemLap": "2026-11-15 09:30:00",
  "nguoiDuyet": null, "thoiDiemDuyet": null, "lyDoTuChoi": null,
  "dong": [ { "id": 88, "nguyenLieuId": 9, "ten": "Tôm sú đông lạnh", "loai": "Có hạn sử dụng",
              "dvtKho": "kg", "luongDung": 0.12, "luongBanTruoc": 0.10 } ] }
```

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /thuc-don/dinh-muc` | `CHU_QUAN`, `QUAN_LY_CA`, `BEP_TRUONG`, `MAY_KHO` | Tổng quan định mức theo món |
| `GET /thuc-don/mon/{id}/dinh-muc` | như trên | Bản hiệu lực, bản đang lập, lịch sử |
| `PUT /thuc-don/mon/{id}/dinh-muc/ban-moi` | `BEP_TRUONG`, `CHU_QUAN` | Lập hoặc sửa bản mới (nháp) |
| `POST /thuc-don/mon/{id}/dinh-muc/ban-moi/gui` | `BEP_TRUONG` | Gửi chủ quán duyệt |
| `POST /thuc-don/mon/{id}/dinh-muc/ban-moi/rut-lai` | `BEP_TRUONG` | Rút lại đề xuất |
| `POST /thuc-don/mon/{id}/dinh-muc/ban-moi/duyet` | `CHU_QUAN` | Duyệt |
| `POST /thuc-don/mon/{id}/dinh-muc/ban-moi/tu-choi` | `CHU_QUAN` | Từ chối |
| `DELETE /thuc-don/mon/{id}/dinh-muc/ban-moi` | `BEP_TRUONG`, `CHU_QUAN` | Xóa bản nháp (cần S3) |

**`GET /thuc-don/dinh-muc`**

- Tham số: `loc?` = `tat-ca` | `hieu-luc` | `cho-duyet` | `chua-co`; `tuKhoa?`.
- Trả về: danh sách `{ "monId", "ma", "ten", "donViBan", "soBanHieuLuc", "tomTat": "Mực ống tươi 0,3 kg …", "banMoi": { "soBan", "trangThai" } | null }`, `demTheo` (`Chờ chủ quán duyệt`, `Chưa có định mức`). Chỉ món `co_dinh_muc = 1`.

**`PUT /thuc-don/mon/{id}/dinh-muc/ban-moi`** (QT-TD-02)

- Gửi lên: `{ "hieuLucTu?": "2026-11-16 06:00:00", "dong": [ { "nguyenLieuId": 9, "luongDung": 0.12 } ] }`.
- Kiểm tra: món `co_dinh_muc = 1`; nguyên liệu không phải `Vật tư` (trigger `trg_dinh_muc_khong_vat_tu`); `luongDung` > 0, tối đa 3 số lẻ; mỗi nguyên liệu một dòng; bản mới đang `Nháp` hoặc chưa có (bản `Chờ duyệt` phải rút lại trước).
- Xử lý: `hieuLucTu` mặc định là đầu ngày kinh doanh kế tiếp (06:00). Thêm hoặc sửa các dòng `dinh_muc` `Nháp`, `nguoi_lap_id`. Dòng bỏ đi xóa (cần S3).
- Chủ quán tự lập: được gửi kèm `"duyetNgay": true` để thêm thẳng `Đã duyệt` (trigger `trg_dinh_muc_trang_thai_them` cho phép), xử lý như **duyệt** bên dưới.

**`…/ban-moi/gui`**: mọi dòng `Nháp` → `Chờ duyệt`. Báo chủ quán. **`…/ban-moi/rut-lai`**: `Chờ duyệt` → `Nháp`.

**`…/ban-moi/duyet`**

1. Hiệu lực thực tế = `max(hieu_luc_tu đề xuất, bây giờ)` (QT-TD-02: định mức chỉ có hiệu lực sau khi duyệt). Trigger `trg_dinh_muc_trang_thai` chặn sửa nội dung dòng đang `Chờ duyệt`, nên khi phải dời `hieu_luc_tu`, backend chuyển các dòng về `Nháp`, sửa `hieu_luc_tu`, rồi chuyển `Nháp` → `Chờ duyệt` → `Đã duyệt`, tất cả trong cùng giao dịch.
2. Các dòng → `Đã duyệt`, `nguoi_duyet_id`, `thoi_diem_duyet`.
3. Bản hiệu lực cũ: ghi `hieu_luc_den = hieu_luc_tu` của bản mới cho mọi dòng (kể cả nguyên liệu bản mới không còn dùng).
4. Gọi `ton_kho.sau_khi_doi_ton(nguyên liệu của cả hai bản, 'Định mức mới')`, vì số phần còn bán đổi theo định mức.
5. Báo bếp trưởng.

**`…/ban-moi/tu-choi`**: gửi `{ "lyDo" }` (bắt buộc, CHECK); các dòng → `Từ chối`.

Ca thử bắt buộc: Lẩu thái hải sản bản 3 (tôm sú 0,10 → 0,12 kg) duyệt; bản 2 có `hieu_luc_den`; `v_dinh_muc_hien_hanh` chỉ còn bản 3.

### 8.5. F1.3.5 Tình trạng bán của món

**Đối tượng `TinhTrangBan`**

```json
{ "monId": 34, "ma": "M034", "ten": "Mực nướng sa tế", "noiCheBien": "Bếp nướng",
  "soPhanConBan": 0, "trangThai": "Tạm ngưng", "lyDoTamNgung": "Hết tồn",
  "tuLuc": "2026-11-14 20:31:00", "tuDong": true, "duocMoBanLai": false }
```

- `soPhanConBan`: từ `v_thuc_don`; `null` nghĩa là món không giới hạn theo tồn (khăn lạnh, đá).
- `tuLuc`: thời điểm của dòng `nhat_ky_trang_thai_mon` gần nhất đưa món vào trạng thái hiện tại.
- `tuDong`: lý do `Hết tồn` hoặc `Lô hết hạn` (hệ thống tự làm, hệ thống tự mở).
- `duocMoBanLai`: lý do `Bếp báo hết` hoặc `Quản lý ca tạm ngưng` **và** `soPhanConBan` khác 0.

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /thuc-don/tinh-trang-ban` | `QUAN_LY_CA`, `BEP_TRUONG`, `CHU_QUAN`, `MAY_BEP`, `MAY_BAR` | Danh sách món đang kinh doanh |
| `POST /thuc-don/mon/{id}/tam-ngung` | `QUAN_LY_CA`, `BEP_TRUONG` | Tạm ngưng tay |
| `POST /thuc-don/mon/{id}/mo-ban-lai` | `QUAN_LY_CA`, `BEP_TRUONG` | Mở bán lại |
| `GET /thuc-don/thuc-don-dang-ban` | `QUAN_LY_CA`, `BEP_TRUONG`, `CHU_QUAN` | Dữ liệu in thực đơn đang bán |

**`GET /thuc-don/tinh-trang-ban`**: tham số `noiCheBien?`, `trangThai?`, `tuKhoa?`; trả danh sách `TinhTrangBan`, `demTheo` theo trạng thái.

**`POST /thuc-don/mon/{id}/tam-ngung`** (QT-TD-03)

- Gửi lên: `{ "lyDo": "Bếp quá tải giờ cao điểm" }` (bắt buộc).
- Xử lý: món `Đang bán` → `Tạm ngưng`. `ly_do_tam_ngung` = `Quản lý ca tạm ngưng` (người gọi là quản lý ca) hoặc `Bếp báo hết` (bếp trưởng). Thêm `nhat_ky_trang_thai_mon` cùng `nguyen_nhan`, `ly_do`, `nhan_vien_id`. Báo phục vụ trong ca.
- Ghi chú: dòng order đã gửi vẫn làm tiếp; món tạm ngưng chỉ chặn gọi mới (phần Người 1 kiểm tra `mon.trang_thai`).

**`POST /thuc-don/mon/{id}/mo-ban-lai`**

- Kiểm tra: lý do hiện tại là `Bếp báo hết` hoặc `Quản lý ca tạm ngưng`; số phần còn bán khác 0. Lý do `Hết tồn`, `Lô hết hạn` → 409 "Món tự mở bán lại khi có tồn".
- Xử lý: → `Đang bán`, `ly_do_tam_ngung = NULL`, nhật ký `nguyen_nhan = 'Mở bán lại'`.

**`GET /thuc-don/thuc-don-dang-ban`**: trả `{ "inLuc", "nhom": [ { "ten", "mon": [ { "ten", "donViBan", "gia" } ] } ] }`, chỉ món `Đang bán` có giá, theo `nhom_mon.thu_tu`. Màn in bằng trình duyệt.

## 9. Contract API – F1.4 Kho (`/kho`)

Thủ kho làm việc trên **máy kho** (quyền `MAY_KHO`, người thao tác là người trực). Bếp, bar thao tác trên máy của trạm (`MAY_BEP`, `MAY_BAR`).

### 9.1. F1.4.1 Nguyên liệu và vật tư

**Đối tượng `NguyenLieu`**

```json
{ "id": 1, "ma": "BIA-HN", "ten": "Bia Hà Nội chai 450 ml", "loai": "Có hạn sử dụng", "dvtKho": "chai",
  "quyDoi": [ { "dvtNhap": "két", "heSo": 24 } ], "tonToiThieu": 120, "nguongCanHanNgay": 30,
  "kiemKeHangNgay": true, "dangDung": true,
  "tonSoSach": 334, "luongDangGiu": 66, "giaVonBinhQuan": 12222.22 }
```

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /kho/nguyen-lieu` | `DA_DANG_NHAP` | Danh sách, có `demTheo` theo loại |
| `GET /kho/nguyen-lieu/{id}` | `DA_DANG_NHAP` | Chi tiết, kèm nhà cung cấp |
| `POST /kho/nguyen-lieu` | `MAY_KHO` | Thêm |
| `PATCH /kho/nguyen-lieu/{id}` | `MAY_KHO` | Sửa, ngừng dùng |

**`GET /kho/nguyen-lieu`**: tham số `loai?`, `dangDung?` (mặc định `true`), `tuKhoa?`. `demTheo`: `{ "Tươi trong ngày": 18, "Có hạn sử dụng": 31, "Vật tư": 15 }`. Màn F1.4.1 hiện "Quy đổi" dạng chuỗi `1 két = 24 chai`, ghép từ `quyDoi` ở giao diện.

**`GET /kho/nguyen-lieu/{id}`**: `NguyenLieu` cộng `nhaCungCap: [ { "id", "ten", "giaGanNhat" } ]` (từ `ncc_nguyen_lieu`).

**`POST /kho/nguyen-lieu`** (QT-KH-07)

- Gửi lên: `{ "ma", "ten", "loai", "dvtKho", "tonToiThieu?", "nguongCanHanNgay?", "kiemKeHangNgay?": false, "quyDoi?": [ { "dvtNhap", "heSo" } ] }`.
- Kiểm tra: `nguongCanHanNgay` chỉ với `Có hạn sử dụng` (CHECK); `tonToiThieu` không xét với `Tươi trong ngày` (gửi lên thì bỏ qua và báo trong `canhBao`).
- Xử lý: thêm `nguyen_lieu` với tồn, giữ, giá vốn bằng 0 (trigger `trg_nguyen_lieu_cache_them`), thêm `quy_doi_dvt`.
- Ghi chú: tồn ban đầu không nhập ở đây. Muốn có tồn thì lập phiếu nhập; tồn đầu kỳ khi khởi tạo hệ thống chỉ ghi qua `tao_csdl.py`/seed (`giao_dich_kho` loại `Tồn đầu kỳ`).

**`PATCH /kho/nguyen-lieu/{id}`**

- Gửi lên: một hoặc nhiều trường `ten`, `loai`, `dvtKho`, `tonToiThieu`, `nguongCanHanNgay`, `kiemKeHangNgay`, `dangDung`, `quyDoi` (thay toàn bộ danh sách quy đổi).
- Kiểm tra: đổi `loai` khi đã có giao dịch, lô, định mức → 409 (trigger `trg_nguyen_lieu_doi_loai`). Đổi `dvtKho` khi đã có giao dịch → 409 (backend chặn, vì mọi số lượng cũ theo ĐVT cũ). `dangDung = false` khi `tonSoSach > 0` hoặc còn trong định mức hiện hành → 409.
- Không nhận `tonSoSach`, `luongDangGiu`, `giaVonBinhQuan` (cột cache).

### 9.2. F1.4.2 Nhà cung cấp

**Đối tượng `NhaCungCap`**

```json
{ "id": 2, "ma": "NCC-BIA", "ten": "Đại lý bia Minh Phát", "sdt": "0912…", "diaChi": "…",
  "nguoiLienHe": "Anh Phát", "ghiChu": "Giao 08:00", "dangDung": true,
  "matHang": [ { "nguyenLieuId": 1, "ten": "Bia Hà Nội chai 450 ml", "giaGanNhat": 300000 } ] }
```

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /kho/nha-cung-cap` | `MAY_KHO`, `QUAN_LY_CA`, `CHU_QUAN` | Danh sách; `tuKhoa` tìm theo tên, số điện thoại, tên mặt hàng |
| `GET /kho/nha-cung-cap/{id}` | như trên | Chi tiết, kèm `phieuGanNhat` |
| `POST /kho/nha-cung-cap` | `MAY_KHO` | Thêm |
| `PATCH /kho/nha-cung-cap/{id}` | `MAY_KHO` | Sửa; `matHang` (danh sách `nguyenLieuId`) thay toàn bộ |
| `POST /kho/nha-cung-cap/{id}/ngung-giao-dich` | `MAY_KHO` | `dang_dung = 0` |
| `POST /kho/nha-cung-cap/{id}/giao-dich-lai` | `MAY_KHO` | `dang_dung = 1` |

- `phieuGanNhat`: 10 chứng từ mới nhất với nhà cung cấp, gộp phiếu nhập `Đã nhập kho` và phiếu trả nhà cung cấp `Đã xác nhận`: `[ { "id", "soPhieu", "ngay", "loai": "Phiếu nhập" | "Trả nhà cung cấp", "giaTri" } ]`.
- Xóa mặt hàng khỏi `matHang` xóa dòng `ncc_nguyen_lieu` (không có trigger chặn), mất `gia_gan_nhat` của mặt hàng đó.
- Ngừng giao dịch: phiếu nhập mới không chọn được nhà cung cấp này (409 khi lập phiếu).

### 9.3. F1.4.3 Phiếu đề nghị nhập hàng

Trạng thái trong CSDL và nhãn trên màn:

| CSDL (`phieu_de_nghi_nhap.trang_thai`) | Nhãn trên màn |
| --- | --- |
| `Mới` | Chờ thủ kho |
| `Đã đặt hàng` | Đã đặt hàng |
| `Đã nhận` | Đã nhập |
| `Hủy` | Đã hủy (gồm cả người lập rút lại) |

**Đối tượng `DeNghiNhap`**

```json
{ "id": 5, "soPhieu": "DN-20261115-02", "trangThai": "Mới", "ngayCanHang": "2026-11-21",
  "nguoiLap": { "id": 15, "hoTen": "Hoàng Văn Bình" }, "thoiDiemLap": "2026-11-15 09:10:00", "ghiChu": null,
  "dong": [ { "nguyenLieuId": 5, "ten": "Mực ống tươi", "loai": "Tươi trong ngày", "dvtKho": "kg",
              "tonKhaDung": 0, "soLuong": 3.5, "ghiChu": "…", "goiY": "Thứ Bảy 14/11 hết lúc 20:31, 9 lần gọi bị chặn" } ],
  "phieuNhap": [ { "id": 12, "soPhieu": "PN-20261121-01" } ],
  "thaoTacDuocPhep": ["sua", "rutLai"] }
```

`goiY` của dòng (chỉ đọc) ghép từ `nhat_ky_het_ton` và `nhat_ky_goi_bi_chan` của 7 ngày gần nhất (giờ hết tồn gần nhất, số lần bị chặn), và lượng hủy cuối ngày gần nhất (`phieu_xuat` `Hủy hàng tươi cuối ngày`). Giúp người lập chọn lượng.

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /kho/de-nghi-nhap` | `MAY_KHO`, `MAY_BEP`, `MAY_BAR`, `BEP_TRUONG`, `QUAN_LY_CA` | Danh sách, mới nhất trước; tham số `trangThai?`, `cuaToi?` |
| `GET /kho/de-nghi-nhap/{id}` | như trên | Chi tiết |
| `POST /kho/de-nghi-nhap` | `MAY_BEP`, `MAY_BAR`, `BEP_TRUONG`, `MAY_KHO` | Lập đề nghị, trạng thái `Mới` |
| `PUT /kho/de-nghi-nhap/{id}` | Người lập | Sửa khi `Mới` (bỏ dòng cần S3) |
| `POST /kho/de-nghi-nhap/{id}/rut-lai` | Người lập | `Mới` → `Hủy`, nhật ký lý do "Người lập rút lại" |
| `POST /kho/de-nghi-nhap/{id}/huy` | `MAY_KHO` | `Mới` hoặc `Đã đặt hàng` → `Hủy`, bắt buộc `lyDo` |
| `POST /kho/de-nghi-nhap/{id}/da-dat-hang` | `MAY_KHO` | `Mới` → `Đã đặt hàng` |

- `POST` gửi lên: `{ "ngayCanHang", "ghiChu?", "dong": [ { "nguyenLieuId", "soLuong", "ghiChu?" } ] }`. `soLuong` theo ĐVT kho. Báo thủ kho.
- "Lập phiếu nhập từ đề nghị" trên màn: gọi `POST /kho/phieu-nhap` với `phieuDeNghiNhapId` (9.4). Khi phiếu nhập đó `Đã nhập kho`, đề nghị chuyển `Đã nhận`.
- "Lập đề nghị nhập" trên F1.4.11: giao diện mở F1.4.3 với các dòng dưới mức tối thiểu điền sẵn, rồi gọi `POST` như trên.

### 9.4. F1.4.4 Phiếu nhập kho

**Đối tượng `PhieuNhap`**

```json
{ "id": 12, "soPhieu": "PN-20261114-02", "trangThai": "Nháp", "ngayKd": "2026-11-14",
  "thoiDiem": "2026-11-14 08:10:00", "nhaCungCap": { "id": 2, "ten": "Đại lý bia Minh Phát" },
  "phieuDeNghiNhap": null, "soPhieuGiao": null, "nguoiLap": { "id": 20, "hoTen": "Vũ Văn Hải" },
  "ghiChu": null, "tongTien": 1940000,
  "dong": [ DongNhap ],
  "kiemTra": [ { "truong": "dong[1].hanSuDung", "message": "Dòng Coca-Cola lon thiếu hạn sử dụng. Hàng có hạn sử dụng phải có mã lô và hạn dùng." } ],
  "giaVonSauNhap": [ { "nguyenLieuId": 1, "giaVonTruoc": 12083.33, "giaVonSau": 12222.22, "dvtKho": "chai", "theoDvtNhap": { "dvt": "két", "gia": 293333 } } ],
  "nhanHang": { "trangThai": "Chờ xác nhận", "lan": [ { "nguoi": { "id": 9, "hoTen": "Ngô Thị Lan" }, "thoiDiem": "2026-11-14 08:40:00", "ketQua": "Đủ", "ghiChu": null } ] },
  "thaoTacDuocPhep": ["sua", "xoa", "nhapKho"] }
```

**Đối tượng `DongNhap`**

```json
{ "id": 40, "nguyenLieuId": 1, "ten": "Bia Hà Nội chai 450 ml", "loai": "Có hạn sử dụng",
  "dvtNhap": "két", "heSoQuyDoi": 24, "soLuongGiao": 5, "soLuongTraLai": 0,
  "soLuongNhap": 5, "soLuongKho": 120, "dvtKho": "chai",
  "maLo": "BHN-261114", "hanSuDung": "2027-10-05", "ngaySanXuat": null,
  "donGia": 300000, "thanhTien": 1500000, "ghiChu": null,
  "nguoiNhan": null, "thoiDiemNhan": null, "ketQuaNhan": null, "ghiChuNhan": null }
```

Nguồn: `v_dong_nhap` (`so_luong_nhap`, `so_luong_kho`, `thanh_tien`, `ma_lo`, `han_su_dung`). `giaVonSauNhap` với phiếu `Nháp` là **ước tính** theo công thức QT-KH-01 (thiết kế CSDL 7.9); với phiếu đã nhập là giá vốn ghi trên dòng sổ cái.

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /kho/phieu-nhap` | `MAY_KHO`, `MAY_BEP`, `MAY_BAR`, `QUAN_LY_CA`, `CHU_QUAN` | Danh sách; tham số `ngayKd?`, `trangThai?`, `nhaCungCapId?`, `choNhanHang?` (`true`: phiếu `Đã nhập kho` trong ngày còn dòng chưa xác nhận) |
| `GET /kho/phieu-nhap/{id}` | như trên | Chi tiết |
| `POST /kho/phieu-nhap` | `MAY_KHO` | Lập phiếu `Nháp` |
| `PUT /kho/phieu-nhap/{id}` | `MAY_KHO` | Sửa phiếu `Nháp` |
| `DELETE /kho/phieu-nhap/{id}` | `MAY_KHO` | Xóa nháp (cần S3) |
| `POST /kho/phieu-nhap/{id}/nhap-kho` | `MAY_KHO` | "Lưu phiếu nhập": ghi sổ |
| `POST /kho/phieu-nhap/{id}/xac-nhan-nhan` | `MAY_BEP`, `MAY_BAR` | Bếp, bar xác nhận đã nhận hàng (cần S4 cho kết quả "thiếu") |

**`POST /kho/phieu-nhap`** (QT-KH-01, 02, 07)

- Gửi lên:

  ```json
  { "nhaCungCapId": 2, "phieuDeNghiNhapId": null, "soPhieuGiao": null, "ghiChu": null,
    "dong": [ { "nguyenLieuId": 1, "dvtNhap": "két", "soLuongGiao": 5, "soLuongTraLai": 0, "lyDoTraLai": null, "donGia": 300000,
                "maLo": "BHN-261114", "hanSuDung": "2027-10-05", "ngaySanXuat": null, "ghiChu": null } ] }
  ```

- Kiểm tra (gom vào `kiemTra`, không chặn khi lưu nháp): nhà cung cấp đang giao dịch; `dvtNhap` = `dvtKho` hoặc có trong `quy_doi_dvt` (lấy `he_so`); `soLuongTraLai <= soLuongGiao`; nếu lượng trả > 0 thì cần `lyDoTraLai` (QT-KH-02); hàng `Có hạn sử dụng` có lượng nhập quy ra kho > 0 cần `maLo` và `hanSuDung` (QT-KH-07), `hanSuDung` > ngày kinh doanh; hàng khác không có lô.
- Xử lý: `cap_so('PN', ngay_kd)`; thêm `phieu_nhap` `Nháp` (`thoi_diem`, `ngay_kd` = bây giờ); mỗi dòng thêm `dong_nhap` (`he_so_quy_doi` chép từ `quy_doi_dvt`). Dòng hàng có hạn và lượng nhập quy ra kho > 0, đã đủ mã lô và hạn thì thêm luôn `lo_hang` (`dong_nhap_id`, `so_luong_nhap` = `so_luong_kho`, `ton_lo = 0`), để phiếu nháp lưu được thông tin lô. Dòng trả hết không tạo lô. Lô của phiếu nháp có `ton_lo = 0` nên không xuất hiện ở tồn kho và phân lô.
- Khi nhập phiếu: chỉ dòng có `so_luong_kho > 0` tạo giao dịch Nhập, cập nhật giá vốn/NCC hoặc chờ bếp/bar xác nhận. Phiếu toàn dòng trả hết vẫn hoàn tất với tổng 0; đề nghị nhập giữ nguyên trạng thái. Nếu phiếu từ đề nghị có hàng bị trả, báo người lập đề nghị tên hàng, lượng trả và lý do.
- Trả về: `201`, `PhieuNhap` (có `kiemTra`).
- Lỗi riêng: 409 khi `maLo` đã có của nguyên liệu này (khóa chính `lo_hang`).

Mã lô được chuẩn hóa trước khi lưu: bỏ khoảng trắng hai đầu, viết hoa (CHECK trên `lo_hang`, KT-25). Mã đã có ở nguyên liệu đó: 409 `QT-KH-07` (trigger `trg_lo_hang_trung_ma` gợi ý thêm số thứ tự, ví dụ `BHN-261114-2`). Áp dụng cho mọi trường `maLo` gửi lên (phiếu nhập, phiếu xuất, kiểm kê).

**`PUT /kho/phieu-nhap/{id}`**: cùng nội dung `POST`, chỉ khi `Nháp`. Dòng có `id` sửa; dòng mới thêm; dòng cũ không gửi lên xóa cùng lô của nó (cần S3). Đổi mã lô của dòng: cập nhật `lo_hang.ma_lo` (lô chưa có giao dịch nên đổi khóa được).

**`POST /kho/phieu-nhap/{id}/nhap-kho`** (thiết kế CSDL 7.9)

1. Phiếu phải `Nháp` (409 nếu đã nhập). `kiemTra` phải rỗng; còn lỗi thì 409 `VI_PHAM_QUY_TAC` kèm `chiTiet`.
2. `phieu_nhap.trang_thai = 'Đã nhập kho'` (trigger chặn phiếu không có dòng).
3. Với mỗi dòng: `ghi_so_cai(loai='Nhập', so_luong = so_luong_kho, gia_von = don_gia ÷ he_so_quy_doi, ma_lo, dong_nhap_id)`. Trigger tính giá vốn bình quân, cộng `ton_so_sach`, `ton_lo`.
4. Cập nhật hoặc thêm `ncc_nguyen_lieu` (`gia_gan_nhat = don_gia`).
5. Có `phieu_de_nghi_nhap_id` thì đề nghị → `Đã nhận`.
6. `ton_kho.sau_khi_doi_ton(nguyên liệu của phiếu, 'Nhập hàng')`: mở bán lại món, ghi giờ có lại của hàng tươi.
7. Báo bếp, bar trong ca (`Chờ nhận hàng`).
8. Trả `PhieuNhap` cộng `monMoBan: [ { "id", "ten" } ]`.

**`POST /kho/phieu-nhap/{id}/xac-nhan-nhan`** (F1.4.4, README §5.3)

- Gửi lên: `{ "ketQua": "Đủ" | "Thiếu hoặc hỏng", "ghiChu?": "Thiếu 2 lon Coca", "dongIds?": [40, 41] }`. `dongIds` trống: mọi dòng chưa xác nhận.
- Kiểm tra: phiếu `Đã nhập kho`, `ngay_kd` là ngày kinh doanh hiện tại ("trong ngày"); `ketQua = 'Thiếu hoặc hỏng'` thì bắt buộc `ghiChu`.
- Xử lý: ghi `dong_nhap.nguoi_nhan_id`, `thoi_diem_nhan`, `ket_qua_nhan`, `ghi_chu_nhan` (S4). Không đổi tồn. `Thiếu hoặc hỏng` thì báo thủ kho (`Báo thiếu hàng`), thủ kho xử lý bằng phiếu điều chỉnh (9.16).
- Không có S4: chỉ ghi `nguoi_nhan_id`, `thoi_diem_nhan`; kết quả "thiếu" chỉ gửi thông báo, không lưu trên dòng.
- `nhanHang.trangThai` trên `PhieuNhap`: `Chờ xác nhận` (còn dòng chưa xác nhận), `Đã nhận đủ`, `Báo thiếu/hỏng` (có dòng `Thiếu hoặc hỏng`).

Ca thử bắt buộc: PN-20261114-02 (5 két bia giá 300.000, 2 thùng Coca 220.000) nhập lúc 08:10 với tồn bia 240 chai giá vốn 12.083,33 → giá vốn bia sau nhập **12.222,22 đ/chai** (293.333 đ/két), tồn 360 chai, `tongTien = 1.940.000`. Dòng Coca thiếu hạn sử dụng thì `nhap-kho` trả 409.

### 9.5. Phiếu xuất dùng chung (F1.4.5 đến F1.4.9)

Năm loại phiếu cùng nằm trong `phieu_xuat` và `dong_xuat`, phân biệt bằng `loai`. Một tài nguyên `/kho/phieu-xuat` phục vụ cả năm màn; luật riêng của từng loại ở 9.6 đến 9.10.

**Đối tượng `PhieuXuat`**

```json
{ "id": 30, "soPhieu": "HU-20261116-01", "loai": "Hủy hàng hỏng", "trangThai": "Chờ xác nhận",
  "ngayKd": "2026-11-16", "thoiDiemLap": "2026-11-16 10:55:00", "nguoiLap": { "id": 20, "hoTen": "Vũ Văn Hải" },
  "lyDo": null, "nhaCungCap": null, "phieuNhap": null, "viecDecor": null,
  "nguoiXacNhan": null, "thoiDiemXacNhan": null,
  "traLai": { "lyDo": null, "nguoi": null, "thoiDiem": null },
  "tongGiaTri": 73334,
  "dong": [ DongXuat ],
  "thaoTacDuocPhep": ["xacNhan", "traLai"] }
```

**Đối tượng `DongXuat`**

```json
{ "id": 77, "nguyenLieuId": 1, "ten": "Bia Hà Nội chai 450 ml", "dvtKho": "chai",
  "maLo": "BHN-260926", "hanSuDung": "2027-09-26", "tonLo": 52,
  "tonSoSach": 334, "dangGiu": 66,
  "soLuongDeXuat": null, "soLuong": 3, "soCanThucTe": null,
  "giaVon": 12222.22, "giaTri": 36667, "lyDo": "Rơi két khi chuyển ra quầy bar",
  "lyDoChenh": null, "nguon": null }
```

`giaVon` của dòng: khi lập là giá vốn bình quân **hiện tại** để màn hiện giá trị; khi xác nhận được cập nhật lại theo giá vốn lúc xác nhận (vì có thể đã nhập hàng ở giữa). `giaTri` từ `v_dong_xuat`.

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /kho/phieu-xuat` | Theo loại, xem 9.6–9.10 | Danh sách; tham số `loai?`, `trangThai?`, `ngayKd?`, `choToiXacNhan?` |
| `GET /kho/phieu-xuat/{id}` | Theo loại | Chi tiết |
| `GET /kho/phieu-xuat/goi-y` | Theo loại | Dòng gợi ý để lập phiếu: tham số `loai`, `ngayKd?`, `nguyenLieuId?`, `soLuong?` |
| `POST /kho/phieu-xuat` | Người lập theo loại | Lập phiếu `Nháp`, hoặc `Chờ xác nhận` nếu `"gui": true` |
| `PUT /kho/phieu-xuat/{id}` | Người lập | Sửa phiếu `Nháp` |
| `POST /kho/phieu-xuat/{id}/gui` | Người lập | `Nháp` → `Chờ xác nhận`; báo quản lý ca |
| `POST /kho/phieu-xuat/{id}/rut-lai` | Người lập | `Chờ xác nhận` → `Nháp` ("Rút lại sửa") |
| `POST /kho/phieu-xuat/{id}/tra-lai` | `QUAN_LY_CA`, `CHU_QUAN` | `Chờ xác nhận` → `Nháp`, bắt buộc `lyDo` ("Trả lại thủ kho sửa"); báo người lập |
| `POST /kho/phieu-xuat/{id}/xac-nhan` | Theo loại | `Chờ xác nhận` → `Đã xác nhận`, ghi sổ cái |
| `POST /kho/phieu-xuat/{id}/huy` | Người lập | `Nháp` hoặc `Chờ xác nhận` → `Đã hủy`, bắt buộc `lyDo`. Nút "Xóa nháp", "Hủy phiếu" dùng đường dẫn này |

**`POST /kho/phieu-xuat`** – phần chung

- Gửi lên: `{ "loai", "lyDo?", "nhaCungCapId?", "phieuNhapId?", "gui?": false, "dong": [ { "nguyenLieuId", "maLo?", "soLuong", "lyDo?", "soCanThucTe?" } ] }`.
- Xử lý: `cap_so(tiền tố theo loại, ngay_kd)`; thêm `phieu_xuat` (trigger chỉ cho lập ở `Nháp` hoặc `Chờ xác nhận`), các `dong_xuat` với `gia_von` = giá vốn bình quân hiện tại.
- **Hàng có hạn sử dụng không ghi `maLo`:** backend tự tách dòng theo lô hết hạn trước (`phan_lo_fefo`, 6.10), mỗi lô một `dong_xuat` (trigger `trg_dong_xuat_lo` bắt dòng hàng có hạn phải có lô).
- Kiểm tra số lượng (QT-KH-03): Σ lượng xuất của một nguyên liệu trên phiếu ≤ `ton_so_sach − luong_dang_giu`; Σ theo lô ≤ `ton_lo`. Vượt thì 409, `chiTiet` theo dòng.

**`POST /kho/phieu-xuat/{id}/xac-nhan`** – phần chung

1. Phiếu `Chờ xác nhận`. Kiểm tra lại số lượng như khi lập (tồn có thể đã đổi).
2. Cập nhật `dong_xuat.gia_von` = giá vốn bình quân hiện tại của nguyên liệu.
3. `phieu_xuat.trang_thai = 'Đã xác nhận'`, `nguoi_xac_nhan_id`, `thoi_diem_xac_nhan` (trigger `trg_phieu_xuat_xac_nhan` kiểm tra vai trò người xác nhận).
4. Mỗi dòng: `ghi_so_cai(loai, so_luong = −dong.so_luong, gia_von = dong.gia_von, ma_lo, dong_xuat_id)`. Loại sổ cái: `Xuất hủy` (ba loại hủy), `Trả NCC`, `Xuất decor`.
5. `ton_kho.sau_khi_doi_ton(nguyên liệu của phiếu, 'Xuất kho')`.
6. Trả `PhieuXuat` cộng `monTamNgung`.

### 9.6. F1.4.5 Phiếu trả nhà cung cấp

| Mục | Quy định |
| --- | --- |
| `loai` | `Trả nhà cung cấp`, tiền tố `TR` |
| Người lập, người xác nhận | `MAY_KHO`. Có S5: thủ kho bấm "Lưu phiếu trả" thì backend lập và xác nhận trong cùng giao dịch. Không có S5: phiếu chờ quản lý ca xác nhận như phiếu hủy |
| Bắt buộc | `nhaCungCapId`; `phieuNhapId` không bắt buộc (QT-KH-02). Có `phieuNhapId` thì backend kiểm hai bên khớp nhau rồi chỉ lưu phiếu nhập gốc (thiết kế CSDL 12.2); `nhaCungCap` trả về vẫn đủ |
| Dòng | Theo lô với hàng có hạn; màn hiện `tonLo`, `dangGiu`, trạng thái lô (`Cận hạn`) để thủ kho chọn |
| Gợi ý | `GET /kho/phieu-xuat/goi-y?loai=Trả nhà cung cấp&nguyenLieuId=&soLuong=` trả cách chia lô hết hạn trước (QT-KH-08) |
| Sổ cái | `Trả NCC`, giá vốn bình quân |

Ca thử bắt buộc: trả 19 lon Coca lô COC-261020 cận hạn với giá vốn 9.167 → giá trị 174.173.

### 9.7. F1.4.6 Phiếu xuất hủy hàng hỏng

| Mục | Quy định |
| --- | --- |
| `loai` | `Hủy hàng hỏng`, tiền tố `HU` |
| Người lập | `MAY_KHO` |
| Người xác nhận | `QUAN_LY_CA`, `CHU_QUAN` (trigger `trg_phieu_xuat_xac_nhan`) |
| Dòng | Bắt buộc `lyDo` từng dòng ("Rơi két khi chuyển ra quầy bar") |
| Ràng buộc | Không hủy làm tồn sổ sách nhỏ hơn lượng đang giữ (QT-KH-03) |
| Sổ cái | `Xuất hủy` |
| Sau xác nhận | Báo thủ kho nếu dưới mức tối thiểu (QT-KH-05, qua 6.9); khoản này vào báo cáo kiểm soát thất thoát (F1.7.4) |

### 9.8. F1.4.7 Phiếu hủy lô hết hạn

| Mục | Quy định |
| --- | --- |
| `loai` | `Hủy hết hạn`, tiền tố `HH` |
| Người lập | `MAY_KHO`; người xác nhận `QUAN_LY_CA`, `CHU_QUAN` |
| Gợi ý | `GET /kho/phieu-xuat/goi-y?loai=Hủy hết hạn`: mọi lô `Hết hạn` còn `ton_lo > 0` chưa nằm trong phiếu hủy chưa hủy. Nút "Chọn lô Hết hạn" |
| Dòng | Chỉ lô `Hết hạn`; `soLuong` = `ton_lo` (hủy hết lô). Lô khác trạng thái → 422 |
| Sổ cái | `Xuất hủy` theo lô, `ton_lo` về 0 (thiết kế CSDL 7.11) |

Ca thử bắt buộc: lô DP-260813 (đậu phộng, hạn 13/11) chuyển `Hết hạn` ở việc tự động 06:00 ngày 14/11; phiếu HH-20261114-01 hủy 2 túi, giá trị 70.000.

### 9.9. F1.4.8 Phiếu hủy hàng tươi cuối ngày

| Mục | Quy định |
| --- | --- |
| `loai` | `Hủy hàng tươi cuối ngày`, tiền tố `HC`, một phiếu cho mỗi ngày kinh doanh |
| Người lập | `BEP_TRUONG` có việc `DONG_QUAN:Hủy hàng tươi cuối ngày` (QT-KH-11) |
| Người xác nhận | Quản lý ca B: `QUAN_LY_CA` hoặc `DONG_QUAN:Duyệt và chốt báo cáo` |
| Gợi ý | `GET /kho/phieu-xuat/goi-y?loai=Hủy hàng tươi cuối ngày&ngayKd=`: mọi nguyên liệu `Tươi trong ngày` có `tonSoSach`, `dangGiu`, `huyTheoSoSach = tonSoSach − dangGiu`, `giaVon` |
| Dòng | Người lập gửi `soCanThucTe`; backend đặt `so_luong = huyTheoSoSach`. Dòng có `huyTheoSoSach = 0` không thêm (CHECK `so_luong > 0`) |

Xác nhận làm thêm so với phần chung:

1. Tính lại `huyTheoSoSach` tại lúc xác nhận; khác lúc lập (bàn còn lại vừa gọi thêm, trả món) thì cập nhật `so_luong` của dòng.
2. Ghi sổ cái `Xuất hủy` theo `so_luong` (theo sổ sách). Tồn sổ sách còn lại đúng bằng lượng đang giữ; phần đó được xuất bán khi các bàn còn lại thanh toán (phần Người 1), khi đó tồn về 0.
3. **Phần lệch giữa số cân và sổ sách** (`so_can_thuc_te − so_luong`) giữ trên chính dòng xuất (`dong_xuat.so_can_thuc_te`) và hiện ở F1.4.14, F1.7.4 dưới tên "lệch khi cân hủy hàng tươi". Lúc xác nhận, trước khi ghi sổ cái, backend lập một biên bản kiểm kê `Giữa ca` với một dòng cho mỗi nguyên liệu lệch, do người xác nhận phiếu duyệt luôn. Dòng này không sinh phiếu điều chỉnh, vì lượng hủy theo sổ sách đã đưa tồn về đúng lượng đang giữ, và `gia_tri_chenh_lech = 0`, vì giá trị đã tính ở phiếu hủy. Người cân là quản lý ca thì dòng ở lại `Chờ duyệt` cho chủ quán (QT-KH-04). Chốt ở mục 14, O-17.

Ca thử bắt buộc: thịt ba chỉ sổ sách 0,6 kg, đang giữ 0,2 kg, cân 0,4 kg → hủy 0,4 kg, không lệch, giá trị 56.000.

### 9.10. F1.4.9 Phiếu xuất vật tư decor

| Mục | Quy định |
| --- | --- |
| `loai` | `Xuất vật tư decor`, tiền tố `XD`, gắn `viec_decor_id` |
| Người lập | Hệ thống: `lap_phieu_xuat_decor(conn, viec_decor_id, nguoi)` do Người 1 gọi khi phục vụ bấm bắt đầu việc decor (F1.1.8, QT-KH-12). `nguoi_lap_id = NULL` |
| Người xác nhận | `QUAN_LY_CA`, `CHU_QUAN` |
| Dòng lập sẵn | Vật tư của gói (`vat_tu_goi`) và phụ kiện khách chọn (`yc_decor_phu_kien` nối `phu_kien_decor`), `so_luong_de_xuat` theo danh mục, `so_luong = so_luong_de_xuat`, `nguon` = `Gói decor` hoặc `Phụ kiện thêm` |
| Sửa trước khi xác nhận | Phiếu decor sinh ra ở `Chờ xác nhận` và người lập là hệ thống, nên không dùng `PUT`. Quản lý ca sửa bằng `PATCH /kho/phieu-xuat/{id}/dong` (quyền `QUAN_LY_CA`, `CHU_QUAN`, chỉ loại `Xuất vật tư decor`, phiếu `Chờ xác nhận`; trigger `trg_dong_xuat_khoa` cho sửa dòng khi phiếu còn `Nháp` hoặc `Chờ xác nhận`). Gửi lên `{ "dong": [ { "id?", "nguyenLieuId?", "soLuong", "lyDoChenh?" } ] }`: dòng có `id` sửa thực xuất; dòng không có `id` là "Xuất thêm ngoài danh mục" (`nguon = NULL`, `so_luong_de_xuat = NULL`). Dòng theo danh mục không dùng tới thì ghi `soLuong = 0`, xác nhận không ghi sổ cái cho dòng đó; dòng xuất thêm phải lớn hơn 0. Bắt buộc `lyDoChenh` khi thực xuất vượt danh mục hoặc xuất thêm (QT-KH-12, CHECK trên `dong_xuat`) |
| Sổ cái | `Xuất decor`, vật tư không có lô |

`lap_phieu_xuat_decor` không kiểm tra tồn (vật tư có thể đã thiếu); thiếu thì xác nhận sẽ bị 409 và quản lý ca sửa thực xuất. Cảnh báo thiếu vật tư trước ngày tiệc nằm ở F1.4.11.

### 9.11. F1.4.10 Biên bản kiểm kê

**Đối tượng `BienBanKiemKe`**

```json
{ "id": 3, "soBienBan": "KK-20261114-01", "ngayKd": "2026-11-14", "loai": "Cuối ngày",
  "thoiDiemBatDau": "2026-11-15 00:20:00", "nguoiLap": { "id": 2, "hoTen": "Đỗ Minh Tuấn" },
  "nguong": { "tyLe": 2, "giaTri": 200000 },
  "tomTat": { "tatCa": 7, "coChenhLech": 2, "choDuyet": 1, "choToiDuyet": 1, "choChuQuan": 0, "daDuyet": 1, "demLai": 0 },
  "dong": [ DongKiemKe ] }
```

**Đối tượng `DongKiemKe`**

```json
{ "id": 21, "nguyenLieuId": 9, "ten": "Tôm sú đông lạnh", "dvtKho": "kg", "maLo": "TOM-261114",
  "tonSoSach": 1.4, "luongDaRaMon": 0, "soThucTe": 0.8, "chenhLech": -0.6, "giaTriChenhLech": -228000,
  "vuotNguong": true, "lyDo": "Chưa rõ, nghi ghi thiếu định mức tôm trong lẩu thái",
  "nguoiDem": { "id": 2, "hoTen": "Đỗ Minh Tuấn" }, "thoiDiemDem": "2026-11-15 00:35:00",
  "trangThai": "Chờ duyệt", "canChuQuanDuyet": true, "nguoiDuyet": null, "thoiDiemDuyet": null,
  "lyDoTuChoi": null, "phieuDieuChinh": null, "duocDuyetBoiToi": false }
```

- `chenhLech` từ `v_dong_kiem_ke`. `trangThai = null` khi không lệch (màn hiện "Không lệch").
- `canChuQuanDuyet`: `vuot_nguong = 1`, hoặc người đếm là quản lý ca (QT-KH-04, trigger `trg_dong_kiem_ke_duyet`).
- `duocDuyetBoiToi`: người gọi duyệt được dòng này (đúng cấp, khác người đếm). Bộ lọc "Chờ tôi duyệt" dùng trường này.

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /kho/kiem-ke` | `MAY_KHO`, `MAY_BAR`, `QUAN_LY_CA`, `CHU_QUAN` | Danh sách biên bản; tham số `ngayKd?`, `loai?` |
| `GET /kho/kiem-ke/{id}` | như trên | Chi tiết; tham số `loc?` = `tat-ca` \| `co-chenh-lech` \| `cho-toi-duyet` \| `cho-chu-quan` \| `da-duyet` |
| `POST /kho/kiem-ke` | `MAY_KHO`, `MAY_BAR`, `QUAN_LY_CA`, `DONG_QUAN:Kiểm kê` | Lập biên bản |
| `GET /kho/kiem-ke/{id}/can-dem` | như trên | Mặt hàng và lô cần đếm của biên bản đang làm dở, kèm tồn sổ (`tonSoSach`) và lượng đã ra món chưa thanh toán (`luongDaRaMon`) lúc gọi, để màn tính lệch như máy chủ; biên bản `Giữa ca` trả mọi mặt hàng |
| `PUT /kho/kiem-ke/{id}/dong` | như trên | Nhập số đếm ("Lưu biên bản") |
| `POST /kho/kiem-ke/dong/{dongId}/duyet` | `QUAN_LY_CA`, `CHU_QUAN` | Duyệt dòng chênh lệch |
| `POST /kho/kiem-ke/dong/{dongId}/tu-choi` | `QUAN_LY_CA`, `CHU_QUAN` | Từ chối, trả về đếm lại |
| `POST /kho/kiem-ke/{id}/ra-soat` | `MAY_KHO`, `QUAN_LY_CA`, `CHU_QUAN` | Ghi người rà soát khi mọi dòng đã xử lý |

**`POST /kho/kiem-ke`**

- Gửi lên: `{ "loai": "Cuối ngày" | "Toàn bộ" | "Giữa ca", "ngayKd?" }`. Mặc định `ngayKd` hiện tại.
- Xử lý: `cap_so('KK', ngay_kd)`, thêm `bien_ban_kiem_ke`. Trả kèm `danhSachCanDem`: loại `Cuối ngày` gồm nguyên liệu `kiem_ke_hang_ngay = 1` (QT-KH-04); `Toàn bộ` gồm mọi nguyên liệu đang dùng; `Giữa ca` để trống, người lập tự chọn. Mỗi mục kèm các lô còn tồn, để màn cho đếm theo lô.

**`PUT /kho/kiem-ke/{id}/dong`** (thiết kế CSDL 7.10, phần nhập số đếm)

- Gửi lên: `{ "dong": [ { "nguyenLieuId": 1, "maLo": null, "soThucTe": 172, "lyDo": "Vỡ 2 chai khi bê két 21:10" } ] }`. `maLo` trống: đếm cả nguyên liệu (gộp mọi lô).
- Với mỗi dòng, trong một giao dịch:
  1. Chưa có dòng (biên bản, nguyên liệu, lô): thêm mới. Đã có ở `Đếm lại`: cập nhật số đếm, `thoi_diem_dem` mới, → `Chờ duyệt` (trigger `trg_dong_kiem_ke_dem_lai`). Đã có ở `Chờ duyệt` hoặc không lệch, cùng người đếm: cập nhật (đang không lệch mà ghi lại số lệch thì → `Chờ duyệt`). Đã `Đã duyệt`: 409.
  2. Chụp `ton_so_sach` = Σ `giao_dich_kho.so_luong` của nguyên liệu (của lô, nếu đếm theo lô) có `thoi_diem ≤ thoi_diem_dem`. Trigger `trg_dong_kiem_ke_anh_chup_them`, `trg_dong_kiem_ke_anh_chup_sua` bắt buộc đúng như vậy (QT-KH-04, KT-39), nên không đọc cache `ton_so_sach` / `ton_lo`: dữ liệu mẫu có chứng từ sau giờ giả lập. Đếm lại thì chụp lại theo giờ đếm mới. Danh sách cần đếm cũng hiện tồn theo sổ cái đến bây giờ.
  3. Chụp `luong_da_ra_mon` = Σ `v_giu_ton.luong_con_giu` của các dòng order `Đang làm`, `Đã xong`, `Đã phục vụ` (đã lấy hàng khỏi kho, thiết kế CSDL 7.10). Đếm theo lô thì bằng 0 (lượng giữ không theo lô).
  4. `chenh = so_thuc_te − (ton_so_sach − luong_da_ra_mon)`; `gia_tri_chenh_lech = round(chenh × gia_von_binh_quan)`; `vuot_nguong = 1` khi `|chenh| > NGUONG_KK_TY_LE % × ton_so_sach` hoặc `|gia_tri| > NGUONG_KK_GIA_TRI` (QT-KH-04).
  5. Lệch khác 0: bắt buộc `lyDo` (CHECK), `trang_thai = 'Chờ duyệt'`, báo người duyệt (quản lý ca, hoặc chủ quán nếu cần chủ quán). Không lệch: `trang_thai = NULL`.
  6. `nguoi_dem_id` = người thao tác.

**`POST /kho/kiem-ke/dong/{dongId}/duyet`** (thiết kế CSDL 7.10, phần duyệt)

1. Dòng `Chờ duyệt`; người duyệt khác người đếm, đúng cấp (409 với thông báo cụ thể; trigger cũng chặn).
2. `chenh` tính lại theo số đã chụp (không đổi). Kiểm tra `ton_so_sach hiện tại + chenh ≥ luong_dang_giu` (đếm theo lô: `ton_lo + chenh ≥ 0`). Không thỏa → 409 "Xử lý các dòng order đang giữ trước".
3. Thêm `phieu_dieu_chinh` loại `Kiểm kê` ở `Nháp`: `dong_kiem_ke_id`, `ly_do` = lý do dòng kiểm kê, `nguoi_lap_id` = `nguoi_duyet_id` = người duyệt, `ngay_kd` = ngày kinh doanh hiện tại, `cap_so('ĐC', ngay_kd)`.
4. Thêm `dong_dieu_chinh`: `so_luong_truoc` = tồn sổ sách **hiện tại** (hoặc `ton_lo` hiện tại), `so_luong_sau = so_luong_truoc + chenh`. Đếm cả nguyên liệu hàng có hạn: chọn lô để điều chỉnh, lệch âm trừ lô hết hạn trước, lệch dương cộng vào lô hạn xa nhất. Lệch rải nhiều lô thì **một phiếu, mỗi lô một dòng** (`dong_dieu_chinh.ma_lo`), vì `phieu_dieu_chinh.dong_kiem_ke_id` là `UNIQUE` nên không lập được nhiều phiếu cho một dòng kiểm kê (khác đề xuất ở thiết kế CSDL 7.10 bước 3).
5. Phiếu → `Đã ghi sổ`; `ghi_so_cai(loai='Điều chỉnh', so_luong = chenh, gia_von = gia_von_binh_quan, ma_lo, dong_dieu_chinh_id)`.
6. Dòng kiểm kê → `Đã duyệt`, `nguoi_duyet_id`, `thoi_diem_duyet`.
7. Ngày của biên bản đã chốt báo cáo (`bao_cao_ngay.trang_thai = 'Đã chốt'`) → thêm `ghi_chu_bao_cao` cho ngày đó (`ngay_kd_phat_sinh` = ngày hiện tại, `loai_chung_tu = 'Phiếu điều chỉnh'`, `so_chung_tu`).
8. `ton_kho.sau_khi_doi_ton([nguyen_lieu_id], 'Điều chỉnh')`.
9. Trả `DongKiemKe` có `phieuDieuChinh: { "id", "soPhieu" }`.

**`POST /kho/kiem-ke/dong/{dongId}/tu-choi`**: gửi `{ "lyDo" }` (bắt buộc); `Chờ duyệt` → `Đếm lại`, `nguoi_duyet_id`, `ly_do_tu_choi`. Báo người đếm.

**`POST /kho/kiem-ke/{id}/ra-soat`**: mọi dòng có lệch đã `Đã duyệt` (không còn `Chờ duyệt`, `Đếm lại`; còn thì 409) → ghi `nguoi_ra_soat_id`, `thoi_diem_ra_soat`. Đêm đóng quán mà còn dòng chờ chủ quán duyệt thì quản lý ca đánh dấu xong việc "Kiểm kê" bằng tay (`xong-viec`, 10.5), biên bản rà soát sau.

Ca thử bắt buộc: biên bản KK-20261114-01, bia sổ sách 174 đếm 172 → lệch −2, giá trị −24.444; quản lý ca duyệt → phiếu `ĐC-20261114-01`, tồn bia 172. Dòng tôm −0,6 kg vượt ngưỡng do quản lý ca đếm: quản lý ca duyệt bị 409, chủ quán duyệt được.

### 9.12. F1.4.11 Tồn kho hiện tại

| Phương thức, đường dẫn | Quyền |
| --- | --- |
| `GET /kho/ton-kho` | `MAY_KHO`, `QUAN_LY_CA`, `CHU_QUAN` |

- Tham số: `loai?`, `canhBao?` = `duoi-toi-thieu` \| `can-han` \| `thieu-cho-tiec`, `tuKhoa?`, `dinhDang?` (`xlsx`).
- Trả về:

  ```json
  { "duLieu": [ { "nguyenLieuId": 1, "ma": "BIA-HN", "ten": "Bia Hà Nội chai 450 ml", "loai": "Có hạn sử dụng",
                  "dvtKho": "chai", "tonSoSach": 334, "dangGiu": 66, "tonHetHan": 0, "tonKhaDung": 268,
                  "tonToiThieu": 120, "canhBao": [],
                  "lo": [ { "maLo": "BHN-260926", "hanSuDung": "2027-09-26", "tonLo": 214, "trangThai": "Bình thường" } ] } ],
    "tongSo": 64, "demTheo": { "Dưới tối thiểu": 1, "Cận hạn": 1, "Thiếu cho tiệc": 1 },
    "thieuChoTiec": [ { "ngayTiec": "2026-11-15", "phong": "P02", "goiDecor": "Sinh nhật", "nguyenLieuId": 40,
                        "ten": "Bóng bay xanh dương", "can": 30, "tonKhaDung": 24, "thieu": 6 } ] }
  ```

- Nguồn: `v_ton_kha_dung`, `lo_hang` (`ton_lo > 0`).
- `canhBao` của dòng: `Dưới tối thiểu` (hàng có hạn hoặc vật tư, `ton_so_sach < ton_toi_thieu`; hàng tươi không xét, QT-KH-05), `Cận hạn N lô`, `Có lô hết hạn`, `Thiếu cho tiệc`.
- `thieuChoTiec` (QT-KH-12): các yêu cầu decor `Đã xác nhận` có ngày tiệc từ hôm nay; nhu cầu = Σ `vat_tu_goi` của gói + `yc_decor_phu_kien` × lượng vật tư của phụ kiện, trừ lượng đã xuất cho tiệc đó; so với tồn khả dụng. Đọc bảng decor của Người 1, chỉ đọc.

### 9.13. F1.4.12 Thẻ kho

| Phương thức, đường dẫn | Quyền |
| --- | --- |
| `GET /kho/the-kho` | `MAY_KHO`, `CHU_QUAN` |

- Tham số: `nguyenLieuId` (bắt buộc), `tuNgay`, `denNgay` (ngày kinh doanh), `maLo?`, `dinhDang?`.
- Trả về:

  ```json
  { "nguyenLieu": { "id": 1, "ten": "Bia Hà Nội chai 450 ml", "dvtKho": "chai" },
    "tonDau": 240, "nhap": 120,
    "xuat": { "tong": 188, "ban": 186, "haoHut": 0, "huy": 0, "traNcc": 0, "decor": 0, "dieuChinh": 2 },
    "hoanNhap": 0, "tonCuoi": 172, "dsLo": ["BHN-260926", "BHN-261114"],
    "dong": [ { "id": 9001, "thoiDiem": "2026-11-14 08:10:00", "ngayKd": "2026-11-14", "loai": "Nhập",
                "chungTu": { "loai": "Phiếu nhập", "so": "PN-20261114-02", "id": 12 },
                "dienGiai": "Nhập Đại lý bia Minh Phát", "maLo": "BHN-261114",
                "soLuong": 120, "tonSau": 360, "giaVon": 12500, "giaTri": 1500000 } ] }
  ```

- `tonDau` = Σ `giao_dich_kho.so_luong` có `ngay_kd < tuNgay` (thiết kế CSDL mục 9). Lọc lô thì chỉ tính lô đó, `tonSau` cộng dồn trong lô.
- Có dòng `Tồn đầu kỳ` trong kỳ thì hiện như một dòng nhập với `chungTu = null`.
- `chungTu` suy từ cột nguồn: `dong_nhap_id` → phiếu nhập; `dong_xuat_id` → phiếu xuất; `dong_dieu_chinh_id` → phiếu điều chỉnh; `dong_hoa_don_id` → hóa đơn (`so_hoa_don`); `huy_mon_id` → hủy món; `dong_hoan_id` → phiếu hoàn tiền. Bảng của Người 1 chỉ đọc.
- `dienGiai`: theo loại, ví dụ "Xuất bán B05 (24 gọi, 3 trả lại)" lấy bàn và số lượng từ hóa đơn; "Điều chỉnh sau kiểm kê: vỡ 2 chai" lấy lý do phiếu điều chỉnh.
- Xuất bán của một hóa đơn có thể là nhiều dòng sổ cái (nhiều lô): gộp theo (hóa đơn, lô) khi hiện.

Ca thử bắt buộc: bia ngày 14/11: tồn đầu 240, nhập 120, xuất bán 186, điều chỉnh −2, tồn cuối 172 (mẫu 02, 05).

### 9.14. F1.4.13 Lô cận hạn và hết hạn

| Phương thức, đường dẫn | Quyền |
| --- | --- |
| `GET /kho/lo-hang/can-han` | `MAY_KHO`, `MAY_BAR`, `QUAN_LY_CA`, `CHU_QUAN` |

- Tham số: `trangThai?` (`Cận hạn` \| `Hết hạn`), `baoTruocNgay?` (từ 0; không gửi thì lấy mọi lô `Cận hạn`, `Hết hạn` và lô còn ≤ 30 ngày; có gửi thì lấy lô `Hết hạn` và lô còn ≤ số đó).
- Trả về: `{ "capNhatLuc": "2026-11-14 06:00:12", "duLieu": [ { "nguyenLieuId", "ten", "maLo", "hanSuDung", "soNgayConLai", "nguongCanHanNgay", "tonLo", "dvtKho", "trangThai", "viecCanLam", "phieuHuy": { "id", "soPhieu", "trangThai" } | null } ], "demTheo" }`.
- Nguồn: `v_lo_hang_con_han`. Lô `Bình thường` có trong danh sách khi `soNgayConLai ≤ baoTruocNgay` (màn ghi "Lô bình thường sắp vào ngưỡng"; mục 14, O-6).
- `capNhatLuc`: lần `Xong` gần nhất của việc `kho.danh_dau_lo`.
- `viecCanLam`: `Hết hạn` → "Lô đã khóa, không bán. Lập phiếu hủy." (hoặc "Đã có phiếu hủy HH-…"); `Cận hạn` → "Xuất trước, cân nhắc trả nhà cung cấp"; sắp vào ngưỡng → "Theo dõi".

### 9.15. F1.4.14 Hủy hàng tươi và giờ hết tồn

| Phương thức, đường dẫn | Quyền |
| --- | --- |
| `GET /kho/bao-cao-hang-tuoi` | `MAY_KHO`, `QUAN_LY_CA`, `CHU_QUAN` |

- Tham số: `nguyenLieuId` (bắt buộc, chỉ hàng `Tươi trong ngày`), `tuNgay`, `denNgay` (mặc định 7 ngày kinh doanh gần nhất; khoảng ngược trả 422), `dinhDang?`. Mỗi ngày có thêm `giaTriHuy`, `cacGioHetTon`, `cacGioCoLai` (cùng thứ tự, `null` là chưa có lại).
- Trả về:

  ```json
  { "nguyenLieu": { "id": 5, "ten": "Mực ống tươi", "dvtKho": "kg" },
    "tomTat": { "soNgayHetTruoc22h": 3, "soNgay": 7, "ngayHet": ["Thứ Sáu", "Thứ Bảy", "Chủ nhật"],
                "huyCuoiNgay": 0.5, "lechKhiCan": 0, "goiBiChanSauHetTon": { "soLan": 17, "soNgay": 3 } },
    "ngay": [ { "ngayKd": "2026-11-14", "thu": "Thứ Bảy", "nhap": 2.1, "xuatBan": 2.1, "huyCuoiNgay": 0,
                "gioHetTon": "20:31", "lanGoiBiChan": 9 } ] }
  ```

- Nguồn: `giao_dich_kho` theo `ngay_kd` và `loai` (`Nhập`, `Xuất bán`, `Xuất hủy` của phiếu `Hủy hàng tươi cuối ngày`); `nhat_ky_het_ton.thoi_diem_het` (lần hết đầu tiên trong ngày); `nhat_ky_goi_bi_chan` của các món dùng nguyên liệu này, sau giờ hết tồn (bảng của Người 1, chỉ đọc); `dong_xuat.so_can_thuc_te` cho `lechKhiCan`.
- Mốc "hết trước 22:00" là cố định *(đề xuất)*, dùng để thấy ngày nào nhập thiếu.

### 9.16. F1.4.15 Phiếu điều chỉnh kho

**Đối tượng `PhieuDieuChinh`**

```json
{ "id": 6, "soPhieu": "ĐC-20261116-01", "loai": "Sửa phiếu nhập", "trangThai": "Nháp",
  "chungTuGoc": { "loai": "Phiếu nhập", "id": 14, "so": "PN-20261114-03" },
  "bienBanKiemKe": null, "lyDo": "Nhà cung cấp tính sai giá tôm", "ngayKd": "2026-11-16",
  "thoiDiem": "2026-11-16 09:00:00", "nguoiLap": { "id": 20, "hoTen": "Vũ Văn Hải" }, "nguoiDuyet": null,
  "dong": [ { "id": 11, "dongNhapId": 45, "dongXuatId": null, "nguyenLieuId": 9, "ten": "Tôm sú đông lạnh",
              "maLo": "TOM-261114", "soLuongTruoc": 3.0, "soLuongSau": 3.0, "donGiaTruoc": 380000, "donGiaSau": 370000,
              "thayDoiTon": 0, "giaTriChenh": -30000, "lyDo": null } ],
  "thaoTacDuocPhep": ["sua", "xoa", "ghiSo"] }
```

- `thayDoiTon` từ `v_dong_dieu_chinh`. `giaTriChenh` = `thayDoiTon × đơn giá` hoặc `số lượng nhập đúng × (đơn giá sau − trước) ÷ he_so` khi sửa giá. Đơn giá trên phiếu sửa phiếu nhập hiện **theo ĐVT nhập** cho dễ đọc; cột `don_gia_truoc`, `don_gia_sau` trong CSDL lưu **theo ĐVT kho** (chú thích schema), backend đổi qua lại bằng `he_so_quy_doi` của dòng nhập.
- Loại `Kiểm kê` chỉ đọc ở đây (lập tự động khi duyệt dòng kiểm kê, 9.11); `bienBanKiemKe` trỏ về biên bản.

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /kho/phieu-dieu-chinh` | `MAY_KHO`, `QUAN_LY_CA`, `CHU_QUAN` | Danh sách; tham số `loai?`, `trangThai?`, `ngayKd?` |
| `GET /kho/phieu-dieu-chinh/{id}` | như trên | Chi tiết |
| `GET /kho/phieu-dieu-chinh/chung-tu-goc` | `MAY_KHO` | Tìm chứng từ gốc: tham số `loai` (`phieu-nhap` \| `phieu-xuat`), `tuKhoa?`; trả chứng từ đã ghi sổ kèm các dòng với **số hiện hành** |
| `POST /kho/phieu-dieu-chinh` | `MAY_KHO` | Lập phiếu `Nháp` ("Lập phiếu điều chỉnh") |
| `PUT /kho/phieu-dieu-chinh/{id}` | `MAY_KHO` | Sửa phiếu `Nháp` |
| `DELETE /kho/phieu-dieu-chinh/{id}` | `MAY_KHO` | Xóa nháp (cần S3) |
| `POST /kho/phieu-dieu-chinh/{id}/ghi-so` | `MAY_KHO` | "Lưu phiếu điều chỉnh": ghi sổ |

**Số hiện hành của dòng gốc** = số trên dòng gốc cộng mọi điều chỉnh đã ghi sổ trước đó của dòng đó (`so_luong_sau`, `don_gia_sau` của dòng điều chỉnh mới nhất). `so_luong_truoc`, `don_gia_truoc` của dòng mới lấy giá trị này, để hai lần sửa liên tiếp không lệch nhau.

**`POST /kho/phieu-dieu-chinh`** (thiết kế CSDL 7.17)

- Gửi lên: `{ "loai": "Sửa phiếu nhập" | "Sửa phiếu xuất", "phieuNhapId?", "phieuXuatId?", "lyDo", "dong": [ { "dongNhapId?", "dongXuatId?", "soLuongSau?", "donGiaSau?", "lyDo?" } ] }`.
- Kiểm tra: chứng từ gốc đã ghi sổ (phiếu nhập `Đã nhập kho`; phiếu trả nhà cung cấp hoặc phiếu hủy `Đã xác nhận`. Phiếu xuất vật tư decor **không** sửa qua phiếu điều chỉnh: trigger `trg_phieu_dieu_chinh_them` chặn); dòng thuộc chứng từ gốc; mỗi dòng sửa **đúng một** thứ: số lượng hoặc đơn giá (CHECK); sửa đơn giá chỉ với dòng nhập; `soLuongSau ≥ 0`.
- Xử lý: `cap_so('ĐC', ngay_kd)`; thêm `phieu_dieu_chinh` `Nháp` và các `dong_dieu_chinh` (backend điền `so_luong_truoc`, `don_gia_truoc`; dòng sửa giá thì `so_luong_sau = so_luong_truoc`).
- Muốn sửa cả số lượng và giá của một dòng: gửi hai dòng.

**`POST /kho/phieu-dieu-chinh/{id}/ghi-so`**

1. Phiếu `Nháp`, có dòng. Tính lại số hiện hành; khác `so_luong_truoc`/`don_gia_truoc` đã lưu (có phiếu khác ghi sổ ở giữa) → 409 "Chứng từ gốc vừa được điều chỉnh, mở lại phiếu".
2. Điều chỉnh giảm tồn: kiểm tra `ton_so_sach + thayDoiTon ≥ luong_dang_giu` và lô đủ tồn (QT-KH-03).
3. Phiếu → `Đã ghi sổ` (trigger `trg_phieu_dieu_chinh_ghi_so`).
4. Mỗi dòng:
   - Đổi số lượng: `ghi_so_cai(loai='Điều chỉnh', so_luong = thayDoiTon, gia_von = đơn giá theo ĐVT kho của dòng nhập gốc (sửa phiếu nhập) hoặc gia_von của dòng xuất gốc (sửa phiếu xuất), ma_lo, dong_dieu_chinh_id)`.
   - Đổi đơn giá: `ghi_so_cai(loai='Điều chỉnh giá', so_luong = 0, gia_von = gia_von_binh_quan hiện tại, gia_tri_dieu_chinh = round(so_luong_kho_nhap × (don_gia_sau − don_gia_truoc)), dong_dieu_chinh_id)`. Trigger tính lại giá vốn bình quân.
5. Sửa phiếu nhập thì cập nhật `ncc_nguyen_lieu.gia_gan_nhat` nếu sửa giá.
6. `ton_kho.sau_khi_doi_ton(nguyên liệu của phiếu, 'Điều chỉnh')`.

Ca thử bắt buộc: PN-20261114-02 ghi 5 két bia nhưng thực nhận 4 két → một dòng trước 120 sau 96, sổ cái `Điều chỉnh` −24 chai giá 12.500 (thiết kế CSDL 7.17). Sửa giá tôm PN-20261114-03 từ 380.000 xuống 370.000 đ/kg × 3,0 kg → `Điều chỉnh giá` −30.000.

## 10. Contract API – F1.6 Nhân viên (`/nhan-vien`)

### 10.1. Danh mục chỉ đọc dùng cho các màn nhân viên

| Phương thức, đường dẫn | Quyền | Trả về |
| --- | --- | --- |
| `GET /nhan-vien/vi-tri` | `DA_DANG_NHAP` | `[ { "id", "ma", "ten" } ]` từ `vi_tri` |
| `GET /nhan-vien/ca-lam-viec` | `DA_DANG_NHAP` | `[ { "id", "ma", "ten", "gioBatDau", "gioKetThuc", "viTriId", "quaNuaDem", "coDsDongQuan" } ]` từ `v_ca_lam_viec` |
| `GET /nhan-vien/dinh-bien` | `QUAN_LY_CA`, `CHU_QUAN` | `[ { "caLamViecId", "viTriId", "loaiNgay", "soToiThieu" } ]` từ `dinh_bien` |

Thêm, sửa vị trí, ca, định biên là F1.0.4 (mục 16, O-16).

### 10.2. F1.6.1 Hồ sơ nhân viên

**Đối tượng `NhanVien`**

```json
{ "id": 11, "ma": "NV-011", "hoTen": "Trần Văn Nam", "ngaySinh": "2001-05-02", "sdt": "0987…",
  "soCccd": "0012•••••789", "diaChi": "…", "viTri": { "id": 4, "ma": "PHUC_VU", "ten": "Phục vụ" },
  "hinhThuc": "Chính thức", "ngayVaoLam": "2024-03-01", "ngayNghiViec": null, "trangThai": "Đang làm",
  "taiKhoan": { "tenDangNhap": "nam.tv", "trangThai": "Hoạt động" } }
```

`soCccd` luôn che giữa (giữ 4 số đầu, 3 số cuối), trừ khi gọi đường dẫn xem CCCD.

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /nhan-vien/ho-so` | `CHU_QUAN` | Danh sách; tham số `viTriId?`, `trangThai?` (mặc định `Đang làm`), `tuKhoa?` (tên, số điện thoại); `demTheo` theo vị trí và `Đã nghỉ` |
| `GET /nhan-vien/ho-so/{id}` | `CHU_QUAN` | Chi tiết |
| `GET /nhan-vien/ho-so/{id}/cccd` | `CHU_QUAN` | Trả `{ "soCccd": "001203004789" }` đầy đủ; ghi `nhat_ky_thao_tac` `Xem CCCD` (QT-NV-01, NFR-10) |
| `POST /nhan-vien/ho-so` | `CHU_QUAN` | Thêm nhân viên |
| `PATCH /nhan-vien/ho-so/{id}` | `CHU_QUAN` | Sửa hồ sơ, báo nghỉ việc |

**`POST /nhan-vien/ho-so`**

- Gửi lên: `{ "ma?", "hoTen", "ngaySinh?", "sdt?", "soCccd?", "diaChi?", "viTriId", "hinhThuc", "ngayVaoLam" }`. `ma` trống thì sinh `NV-<số tiếp theo 3 chữ số>`.
- Xử lý: thêm `nhan_vien` `Đang làm`. Tài khoản đăng nhập tạo ở F1.0.2 (không thuộc đường dẫn này); trả kèm `"taiKhoan": null` để màn nhắc.
- Lỗi riêng: 409 `TRUNG_LAP` (`ma`, `so_cccd`).

**`PATCH /nhan-vien/ho-so/{id}`**

- Gửi lên: một hoặc nhiều trường `hoTen`, `ngaySinh`, `sdt`, `soCccd`, `diaChi`, `viTriId`, `hinhThuc`, `ngayNghiViec`.
- `ngayNghiViec` ("Khóa tài khoản từ ngày này"):
  - Ngày ≤ hôm nay (ngày kinh doanh): `trang_thai = 'Đã nghỉ'` ngay và gọi `xac_thuc.khoa_tai_khoan_cua_nhan_vien`.
  - Ngày sau hôm nay: giữ `Đang làm`, việc tự động `nhan_vien.cap_nhat_nghi_viec` xử lý đúng ngày (trigger `trg_nhan_vien_trang_thai` chặn `Đang làm` với ngày nghỉ đã qua).
  - Kiểm tra: còn dòng lịch ca `Hiệu lực` sau ngày nghỉ → 409, kèm danh sách ca cần đổi người trước.
- Không xóa nhân viên (trigger `trg_xoa_nhan_vien`).

### 10.3. F1.6.2 Lịch ca tuần

**Đối tượng `LichCaTuan`**

```json
{ "id": 9, "tuanBatDau": "2026-11-23", "trangThai": "Nháp",
  "nguoiLap": { "id": 2, "hoTen": "Đỗ Minh Tuấn" }, "thoiDiemLap": "2026-11-19 10:00:00",
  "nguoiDuyet": null, "thoiDiemDuyet": null,
  "traLai": { "lyDo": null, "nguoi": null, "thoiDiem": null },
  "ngay": ["2026-11-23", "2026-11-24", "2026-11-25", "2026-11-26", "2026-11-27", "2026-11-28", "2026-11-29"],
  "nhanVien": [ { "id": 11, "hoTen": "Trần Văn Nam", "viTri": "PHUC_VU", "hinhThuc": "Chính thức",
                  "o": [ { "ngay": "2026-11-23", "phanCaId": 501, "ca": "B", "khuVuc": { "id": 1, "ten": "Tầng 1" },
                           "vaiThuNgan": null, "trangThai": "Hiệu lực", "dangKy": true } ],
                  "dangKyChuaXep": [ { "ngay": "2026-11-25", "ca": "A", "ghiChu": null } ] } ],
  "canhBao": [ { "loai": "Thiếu định biên", "ngay": "2026-11-24", "ca": "A", "viTri": "PHUC_VU", "can": 3, "co": 2 },
               { "loai": "Trùng ca", "ngay": "2026-11-27", "nhanVienId": 13 } ],
  "dinhBien": [ { "ngay": "2026-11-23", "ca": "A", "viTri": "PHUC_VU", "can": 3, "co": 3 } ],
  "thaoTacDuocPhep": ["sua", "trinhDuyet"] }
```

- `o[].dangKy`: nhân viên đã đăng ký ca này (`v_dang_ky_ca`); `dangKyChuaXep`: ca đã đăng ký mà chưa xếp (màn tô vàng, F1.6.10).
- `canhBao` (QT-NV-02): so số người `Hiệu lực` theo (ngày, ca, vị trí) với `dinh_bien` theo `loai_ngay` (thứ Sáu đến Chủ nhật là `Cuối tuần`). "Trùng ca" thường đã bị trigger chặn khi ghi, chỉ còn trong dữ liệu cũ. `Làm liên tục quá lâu`: các ca nối nhau của một người quá 12 giờ, `noiDung` ghi số giờ; chỉ nhắc, không chặn.

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /nhan-vien/lich-ca` | `QUAN_LY_CA`, `CHU_QUAN` | Tham số `tuan` (thứ Hai), `viTriId?`. Chưa có lịch tuần đó thì trả `{ "id": null, "trangThai": null, … }` với danh sách nhân viên và đăng ký |
| `POST /nhan-vien/lich-ca` | `QUAN_LY_CA` | Lập lịch tuần `Nháp`: `{ "tuanBatDau", "chepTuTuan?": "2026-11-16" }` (chép các dòng của tuần trước, bỏ người đã nghỉ) |
| `PUT /nhan-vien/lich-ca/{id}/phan-ca` | `QUAN_LY_CA` | Sửa ô lịch khi `Nháp` ("Lưu nháp") |
| `POST /nhan-vien/lich-ca/{id}/trinh-duyet` | `QUAN_LY_CA` | `Nháp` → `Chờ duyệt`; báo chủ quán |
| `POST /nhan-vien/lich-ca/{id}/rut-lai` | `QUAN_LY_CA` | `Chờ duyệt` → `Nháp` |
| `POST /nhan-vien/lich-ca/{id}/duyet` | `CHU_QUAN` | `Chờ duyệt` → `Đã duyệt` (công bố) |
| `POST /nhan-vien/lich-ca/{id}/tra-lai` | `CHU_QUAN` | `Chờ duyệt` → `Nháp`, bắt buộc `lyDo` ("Trả lại sửa") |

**`PUT /nhan-vien/lich-ca/{id}/phan-ca`**

- Gửi lên: `{ "thayDoi": [ { "nhanVienId", "ngay", "caLamViecId" | null, "viTriId?", "vaiThuNgan?", "khuVucId?" } ] }`. `caLamViecId = null`: bỏ ca của nhân viên ngày đó (xóa dòng, cần S3).
- Xử lý: với mỗi ô, thêm hoặc sửa `phan_ca` `Hiệu lực`. `viTriId` mặc định vị trí của nhân viên. Trigger `trg_phan_ca_them`, `trg_phan_ca_sua` kiểm tra lịch tuần đã có, thu ngân phải có vai, phục vụ phải có khu vực, không trùng giờ (QT-NV-02, 06).
- Vai thu ngân (QT-BG-01, QT-NV-06, KT-21): mỗi ca tối đa một người `Phụ trách bàn` hoặc `Cả hai` (chỉ mục `ux_phan_ca_phu_trach_ban`). Không gửi `vaiThuNgan` thì backend tự gán: ca định biên một thu ngân → `Cả hai`; ca hai thu ngân → người đầu `Phụ trách bàn`, người sau vai còn trống. Ô xin vai phụ trách bàn khi ca đã có người giữ vai đó: lỗi `QT-BG-01` ở ô đó; đổi vai người kia trước.
- Cả lần lưu là một giao dịch: có ô lỗi thì không lưu ô nào, trả 409 với `chiTiet` theo từng ô (`"truong": "thayDoi[3]"`). Màn sửa các ô lỗi rồi lưu lại.
- Trả `LichCaTuan` mới (kèm `canhBao` tính lại).

**`POST /nhan-vien/lich-ca/{id}/trinh-duyet`**: trả `canhBao` hiện có. Thiếu định biên các vị trí khác không chặn trình duyệt (xem `v_lich_ca_thieu_nguoi`), chủ quán thấy cảnh báo khi duyệt. Riêng thu ngân bị chặn: trigger `trg_lich_ca_tuan_vai` đòi mỗi ca A, B đã có người phải có đúng một thu ngân phụ trách bàn, một thu ngân thanh toán và đủ số thu ngân theo định biên, thiếu thì 409 `QT-NV-06`.

**`POST /nhan-vien/lich-ca/{id}/duyet`**: `trang_thai = 'Đã duyệt'`, `nguoi_duyet_id`, `thoi_diem_duyet`. Báo `Lịch ca đã công bố` cho mọi nhân viên có ca trong tuần. QT-NV-02: lịch nên duyệt trước 20:00 thứ Sáu tuần trước; duyệt muộn hơn vẫn được, trả `canhBao: ["Duyệt sau 20:00 thứ Sáu"]`.

**Sau khi duyệt:** lịch không sửa trực tiếp; thay đổi đi qua phiếu đổi ca, xếp người thay (10.6) và điều chuyển trong ca (10.4). Không có đường dẫn đưa lịch đã duyệt về `Nháp` (trigger chỉ cho `Chờ duyệt` → `Nháp`).

Ca thử bắt buộc: thêm ca B cho nhân viên đã có ca A cùng ngày chồng giờ → 409 `QT-NV-02`; xếp thu ngân không có vai → 409 `QT-NV-06`.

### 10.4. F1.6.3 Điều chuyển vai và khu vực trong ca

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /nhan-vien/dieu-chuyen/ca-hien-tai` | `QUAN_LY_CA` | Ca đang diễn ra theo đồng hồ: thu ngân và phục vụ với vai, khu vực hiện tại, giờ bắt đầu vai đó; các điều chuyển đã làm trong ca |
| `POST /nhan-vien/dieu-chuyen` | `QUAN_LY_CA` | Điều chuyển |

**`GET /nhan-vien/dieu-chuyen/ca-hien-tai`**: trả `{ "ca": { "ma": "B", "ngay": "2026-11-14", "gioBatDau": "16:00", "gioKetThuc": "00:00" }, "nhanVien": [ { "phanCaId", "hoTen", "viTri", "hinhThuc", "vaiHienTai", "khuVucHienTai", "tu": "16:00" } ], "daDieuChuyen": [ { "thoiDiem", "hoTen", "vaiCu", "vaiMoi", "khuVucCu", "khuVucMoi", "lyDo", "nguoi" } ] }`. Lấy từ `v_phan_ca_khung_gio` (các dòng có `bat_dau ≤ bây giờ < ket_thuc`) và `dieu_chuyen_trong_ca`.

**`POST /nhan-vien/dieu-chuyen`** (QT-NV-06)

- Gửi lên: `{ "phanCaId", "vaiMoi?": "Phụ trách bàn" | "Thanh toán" | "Cả hai", "khuVucMoiId?", "lyDo" }`.
- Kiểm tra: dòng ca đang diễn ra; `vaiMoi` chỉ với thu ngân, `khuVucMoiId` chỉ với phục vụ; khác giá trị hiện tại.
- Xử lý: thêm `dieu_chuyen_trong_ca` (`vai_cu`, `khu_vuc_cu_id` = giá trị hiện tại của `phan_ca`, `thoi_diem = bây giờ`, `nguoi_dieu_chuyen_id`); trigger `trg_dieu_chuyen_ap_dung` tự cập nhật `phan_ca.vai_thu_ngan` hoặc `phan_ca.khu_vuc_id` sang giá trị mới, backend không tự UPDATE (lịch đã duyệt thì `trg_phan_ca_doi_vai` chặn sửa thẳng). Đổi vai giữa hai thu ngân: ghi điều chuyển cho người thôi phụ trách bàn trước (vai, khu vực hiện tại luôn đọc từ `phan_ca`, phần Người 1 dùng để kiểm tra quyền xếp bàn và báo phục vụ theo khu, QT-BG-08).
- Báo nhân viên được điều chuyển.

### 10.5. F1.6.4 Danh sách đóng quán

**Đối tượng `DanhSachDongQuan`**

```json
{ "id": 4, "ngayKd": "2026-11-14", "trangThai": "Đang hiệu lực", "gioKhoaDuKien": "02:00",
  "thoiDiemKhoa": null, "nguoiLap": { "id": 2, "hoTen": "Đỗ Minh Tuấn" },
  "dong": [ { "nhanVien": { "id": 7, "hoTen": "Lê Thị Hoa" }, "viTri": "Thu ngân",
              "viec": [ { "ten": "Thanh toán bàn cuối", "gioXong": null }, { "ten": "Chốt ca", "gioXong": "2026-11-15 00:40:00" } ],
              "trangThai": "Đang làm" } ] }
```

- `trangThai`: `Chưa lập` (không có bản ghi), `Đang hiệu lực` (`thoi_diem_khoa` trống), `Đã khóa`.
- `dong[].trangThai`: `Xong` khi mọi việc của người đó có `gioXong`.

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /nhan-vien/dong-quan` | `QUAN_LY_CA`, `CHU_QUAN`, người có tên trong danh sách | Tham số `ngayKd?` (mặc định hiện tại) |
| `PUT /nhan-vien/dong-quan` | `QUAN_LY_CA` (ca có `co_ds_dong_quan`, tức ca B) | "Lưu danh sách": lập hoặc sửa |
| `POST /nhan-vien/dong-quan/{id}/xong-viec` | Chính nhân viên đó, `QUAN_LY_CA` | Đánh dấu xong một việc |

**`PUT /nhan-vien/dong-quan`** (QT-NV-04)

- Gửi lên: `{ "ngayKd", "dong": [ { "nhanVienId", "viec": ["Thanh toán bàn cuối", "Chốt ca"] } ] }`.
- Kiểm tra: danh sách chưa khóa; nhân viên có ca `Hiệu lực` trong ngày kinh doanh; việc hợp vị trí (phục vụ, phụ bếp, bếp trưởng, pha chế: phục vụ bàn cuối; thu ngân: thanh toán bàn cuối, chốt ca; pha chế, thủ kho: kiểm kê; bếp trưởng: hủy hàng tươi cuối ngày; quản lý ca: duyệt và chốt báo cáo, kiểm kê).
- Xử lý: chưa có thì thêm `danh_sach_dong_quan` (`nguoi_lap_id`, `thoi_diem_lap`); thêm các `dong_dong_quan` mới; dòng bỏ đi (chưa `gio_xong`) xóa (cần S3).
- Danh sách có hiệu lực ngay: `dong_quan.co_viec` (5.4) dùng nó để cho quyền tạm.

**Tự đánh dấu xong việc:** các thao tác tương ứng gọi `dong_quan.danh_dau_xong` trong cùng giao dịch: chốt ca thu ngân (Người 1), xác nhận phiếu hủy hàng tươi (9.9), duyệt hết dòng kiểm kê cuối ngày hoặc rà soát biên bản (9.11), chốt báo cáo ngày (11.7). Đường dẫn `xong-viec` để đánh dấu tay việc không có thao tác riêng ("Thanh toán bàn cuối").

**Khóa:** khi chốt báo cáo ngày (11.7) hoặc lúc 02:00 (việc `nhan_vien.khoa_dong_quan`), ghi `thoi_diem_khoa`. Từ đó quyền tạm hết.

### 10.6. F1.6.5 Phiếu đổi ca

**Đối tượng `PhieuDoiCa`**

```json
{ "id": 2, "soPhieu": "DOICA-20261114-01", "trangThai": "Chờ duyệt",
  "caXin": { "phanCaId": 610, "nhanVien": { "id": 13, "hoTen": "Hoàng Đức Long" }, "ngay": "2026-11-14", "ca": "B", "viTri": "Phục vụ", "khuVuc": "Sân" },
  "nguoiNhan": { "id": 12, "hoTen": "Phạm Thu Trang" },
  "caNhanLai": { "phanCaId": 605, "ngay": "2026-11-14", "ca": "A" },
  "lyDo": "Có việc gia đình buổi tối",
  "thoiDiemLap": "2026-11-12 15:10:00", "thoiDiemDongY": "2026-11-12 15:40:00",
  "nguoiDuyet": null, "thoiDiemDuyet": null, "lyDoTuChoi": null, "thoiDiemRut": null,
  "kiemTra": { "cungViTri": true, "trungCa": false, "dinhBienSauDoi": [ { "ca": "A", "co": 3, "can": 3 }, { "ca": "B", "co": 7, "can": 7 } ] },
  "thaoTacDuocPhep": ["duyet", "tuChoi"] }
```

- `caNhanLai = null`: người nhận nhận ca, không đổi lại (`nguoi_nhan_id` có giá trị). Có `caNhanLai`: đổi qua lại (`phan_ca_nhan_id`), người nhận là chủ dòng ca đó (CHECK loại trừ nhau).

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /nhan-vien/doi-ca` | `NHAN_VIEN` (phiếu của mình hoặc gửi tới mình), `QUAN_LY_CA`, `CHU_QUAN` (mọi phiếu) | Tham số `trangThai?`, `cuaToi?` |
| `GET /nhan-vien/doi-ca/{id}` | như trên; người khác: 404 | Chi tiết, có `kiemTra` |
| `GET /nhan-vien/doi-ca/lua-chon` | `NHAN_VIEN` | Tham số `phanCaXinId`. Trả `nguoiNhan`: nhân viên cùng vị trí, đang làm, không trùng giờ với ca xin; với mỗi người, `caCoTheNhanLai` (ca của họ đổi được cho người xin) |
| `POST /nhan-vien/doi-ca` | `NHAN_VIEN` (chủ ca xin) | Lập phiếu |
| `POST /nhan-vien/doi-ca/{id}/gui` | Người xin | `Nháp` → `Chờ người nhận` |
| `POST /nhan-vien/doi-ca/{id}/rut-lai` | Người xin | `Nháp`, `Chờ người nhận`, `Chờ duyệt` → `Đã rút` |
| `POST /nhan-vien/doi-ca/{id}/dong-y` | Người nhận | `Chờ người nhận` → `Chờ duyệt`; báo quản lý ca |
| `POST /nhan-vien/doi-ca/{id}/tu-choi-nhan` | Người nhận | `Chờ người nhận` → `Từ chối`, bắt buộc `lyDo` |
| `POST /nhan-vien/doi-ca/{id}/duyet` | `QUAN_LY_CA`, `CHU_QUAN` | `Chờ duyệt` → `Đã duyệt`, đổi lịch ca |
| `POST /nhan-vien/doi-ca/{id}/tu-choi` | `QUAN_LY_CA`, `CHU_QUAN` | `Chờ duyệt` → `Từ chối`, bắt buộc `lyDo` |
| `GET /nhan-vien/thay-ca?ngay=` | `QUAN_LY_CA`, `CHU_QUAN` | Các ca trong ngày còn xếp người thay được (chưa chấm công vào, chưa hết ca), kèm người cùng vị trí không trùng ca |
| `POST /nhan-vien/thay-ca` | `QUAN_LY_CA`, `CHU_QUAN` | `{ phanCaId, nguoiThayId, lyDo }`. Người nghỉ báo qua điện thoại: lập phiếu `DOICA` ở thẳng `Đã duyệt` kèm `xep_thay = 1`, chuyển ca, vai, khu vực như khi duyệt; phiếu đổi ca đang mở của ca đó tự rút; báo cả hai người. Không xếp thay ca của chính mình. Người vào thay sau giờ bắt đầu ca không bị tính đi muộn |

**`POST /nhan-vien/doi-ca`** (QT-NV-05)

- Gửi lên: `{ "phanCaXinId", "nguoiNhanId?", "phanCaNhanId?", "lyDo", "gui?": true }`. Đúng một trong `nguoiNhanId`, `phanCaNhanId`.
- Kiểm tra: ca xin của chính người gọi, `Hiệu lực`, thuộc lịch `Đã duyệt` ("Chỉ hiện ca trong lịch đã công bố"), chưa bắt đầu; người nhận cùng vị trí; không trùng giờ sau khi đổi; chưa có phiếu đang mở cho ca xin.
- Xử lý: `cap_so('DOICA', ngay_kd)`, thêm `phieu_doi_ca` (`Nháp` hoặc `Chờ người nhận`). Báo người nhận.

**`POST /nhan-vien/doi-ca/{id}/duyet`** (BFD §4: "Chuyển ca, vai trong ca và khu vực của người xin sang người nhận")

1. Kiểm tra lại cùng vị trí, trùng ca, ca chưa bắt đầu.
2. Dòng ca xin → `Đã đổi`; thêm `phan_ca` `Hiệu lực` cho người nhận cùng ngày, ca, vị trí, vai, khu vực.
3. Đổi qua lại: dòng ca nhận lại → `Đã đổi`; thêm `phan_ca` cho người xin tương tự.
4. Phiếu → `Đã duyệt`, `nguoi_duyet_id`, `thoi_diem_duyet`. Báo hai người.

### 10.7. F1.6.6 Chấm công

Chạy trên **máy chấm công** tại quầy (quyền `MAY_CHAM_CONG`). Mỗi nhân viên tự xác thực bằng tài khoản cá nhân của mình.

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `POST /nhan-vien/cham-cong` | `MAY_CHAM_CONG` | Chấm vào hoặc chấm ra |
| `GET /nhan-vien/cham-cong/vua-cham` | `MAY_CHAM_CONG` | 10 lần chấm gần nhất trong ngày kinh doanh ("Vừa chấm") |

**`POST /nhan-vien/cham-cong`** (QT-NV-03, thiết kế CSDL 7.16)

- Gửi lên: `{ "tenDangNhap": "nam.tv", "maPin": "123456", "kieu": "vao" | "ra" }`.
- Xác thực: `xac_thuc.xac_minh_pin(conn, tenDangNhap, maPin)` (Người 1) trả `nhan_vien_id`; sai → 401 "Sai tên đăng nhập hoặc mã PIN". Màn đang có ô "••••••"; dùng PIN hay mật khẩu xem mục 14, O-11.
- **Chấm vào:**
  1. Tìm dòng `phan_ca` `Hiệu lực` của nhân viên, chưa có giờ vào, có giờ bắt đầu gần bây giờ nhất trong khoảng [bắt đầu − 120 phút, kết thúc) (khung giờ từ `v_phan_ca_khung_gio`). Không có → 409 "Không có ca nào để chấm vào lúc này".
  2. Thêm hoặc cập nhật `cham_cong` của dòng ca: `gio_vao_he_thong = gio_vao = bây giờ` (giờ máy không sửa được, trigger `trg_cham_cong_may`).
  3. `di_muon_phut` = số phút từ giờ bắt đầu ca đến giờ vào, chỉ ghi khi lớn hơn `PHUT_DI_MUON` (10 phút, QT-NV-03); ngược lại 0.
- **Chấm ra:**
  1. Dòng ca có giờ vào, chưa có giờ ra, gần nhất. Không có → 409.
  2. `gio_ra_he_thong = gio_ra = bây giờ`.
  3. `ve_som_phut` = phút từ giờ ra đến giờ kết thúc ca (nếu ra sớm). `lam_them_phut` = phút sau giờ kết thúc ca.
  4. Người có tên trong danh sách đóng quán của ngày: tự xác nhận làm thêm đến giờ xong việc muộn nhất của họ (`lam_them_da_xac_nhan = 1`, phần sau giờ xong việc không tính, thiết kế CSDL 7.16 bước 5.3).
  5. `gio_cong_phut` theo công thức ở dưới.
- Trả về: `{ "nhanVien": { "id", "hoTen", "viettat": "TN" }, "kieu", "gio": "16:12", "ca": { "ma": "B", "gioBatDau": "16:00", "gioKetThuc": "00:00", "khuVuc": "Tầng 1" }, "diMuonPhut": 12, "veSomPhut": 0, "lamThemPhut": 0, "gioCongPhut": null, "thongDiep": "Đi muộn 12 phút. Giờ công tính từ 16:12." }`.

**Công thức giờ công** (QT-NV-03): `gio_cong_phut` = phút từ `max(gio_vao, bắt đầu ca)` đến `min(gio_ra, kết thúc ca)`, cộng phần làm thêm đã xác nhận. Ví dụ Trần Văn Nam vào 16:12, ra 00:14, ca 16:00–00:00, làm thêm chưa xác nhận → 7 giờ 48 phút. Lê Thị Hoa vào 15:50, ra 00:45, đóng quán xong việc 00:40 → 8 giờ 40 phút.

Ca thử bắt buộc: hai ví dụ trên; chấm vào 16:05 → `di_muon_phut = 0` (dưới 10 phút).

### 10.8. F1.6.7 Bổ sung chấm công và xác nhận làm thêm

**Đối tượng `DongChamCong`**

```json
{ "phanCaId": 612, "nhanVien": { "id": 14, "hoTen": "Nguyễn Thị Mai" }, "ca": "B", "ngay": "2026-11-14",
  "gioVao": null, "gioRa": "2026-11-15 00:02:00", "gioVaoHeThong": null, "gioRaHeThong": "2026-11-15 00:02:00",
  "laBoSung": false, "diMuonPhut": 0, "veSomPhut": 0, "lamThemPhut": 2, "lamThemDaXacNhan": false,
  "gioCongPhut": null, "ghiChu": null,
  "canXuLy": [ "Thiếu giờ vào" ] }
```

`canXuLy`: `Thiếu giờ vào`, `Thiếu giờ ra` (ca đã kết thúc), `Làm thêm chờ xác nhận` (`lam_them_phut > 0` và chưa xác nhận).

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /nhan-vien/cham-cong` | `QUAN_LY_CA`, `CHU_QUAN` | Tham số `ngayKd` (mặc định hiện tại), `caLamViecId?`, `canXuLy?` (`true`: chỉ dòng cần xử lý). Gồm mọi dòng `phan_ca` `Hiệu lực`, kể cả chưa có `cham_cong` |
| `POST /nhan-vien/cham-cong/{phanCaId}/bo-sung` | `QUAN_LY_CA` | "Lưu bổ sung" |
| `POST /nhan-vien/cham-cong/{phanCaId}/lam-them` | `QUAN_LY_CA` | "Lưu quyết định" làm thêm |

**`…/bo-sung`**: gửi `{ "gioVao?": "2026-11-14 16:00:00", "gioRa?", "lyDo" }`. Thêm `cham_cong` nếu chưa có; ghi `gio_vao`/`gio_ra` (không đụng cột giờ hệ thống), `la_bo_sung = 1`, `nguoi_bo_sung_id`, `ly_do_bo_sung`, `thoi_diem_bo_sung`; tính lại đi muộn, về sớm, làm thêm, giờ công. Giờ bổ sung phải nằm trong khung ca ± 4 giờ.

**`…/lam-them`**: gửi `{ "xacNhan": true, "soPhut?": 14, "ghiChu?" }`. `xacNhan = false` ("Không tính làm thêm"): `lam_them_da_xac_nhan = 0`. `xacNhan = true`: `lam_them_da_xac_nhan = 1`, số phút tính công = `soPhut` (mặc định toàn bộ `lam_them_phut`, không vượt). Tính lại `gio_cong_phut`; ghi `ghi_chu`.

Lưu ý: bảng `cham_cong` chỉ có cờ `lam_them_da_xac_nhan`, không có cột "số phút làm thêm được xác nhận". Xác nhận một phần (`soPhut` < `lam_them_phut`) phản ánh trong `gio_cong_phut` và ghi chú; báo cáo tổng giờ làm thêm (F1.6.9) lấy `gio_cong_phut − giờ trong ca` (mục 14, O-18).

### 10.9. F1.6.8 Lịch ca và công của tôi

Quyền `NHAN_VIEN` (tài khoản cá nhân). Mọi đường dẫn chỉ trả dữ liệu của chính người gọi.

| Phương thức, đường dẫn | Trả về |
| --- | --- |
| `GET /nhan-vien/cua-toi/tong-quan` | `{ "caTiepTheo": { "ngay", "ca", "gioBatDau", "khuVuc", "vai", "batDauSauPhut" }, "thang": { "gioCongPhut", "soCa", "tinhDen" }, "loiThang": { "diMuon": 1, "huyMon": 1, "veSom": 0, "quenCham": 0 }, "caTuanNay": { "soCa": 6, "ngayNghi": ["2026-11-11"] } }` |
| `GET /nhan-vien/cua-toi/lich-ca?tuan=` | Lịch tuần của mình, chỉ lịch `Đã duyệt`: `[ { "phanCaId", "ngay", "ca", "gioBatDau", "gioKetThuc", "khuVuc", "vai", "trangThai" } ]` (`phanCaId` để lập phiếu đổi ca), ngày không có ca hiện "Nghỉ" |
| `GET /nhan-vien/cua-toi/loi?thang=2026-11` | Từ `v_loi_nhan_vien`: `[ { "ngay", "loai", "chiTiet", "anhHuong", "nguoiGhiNhan" } ]` (QT-NV-08) |
| `GET /nhan-vien/cua-toi/cham-cong?thang=2026-11` | `[ { "ngay", "ca", "khuVuc", "gioVao", "gioRa", "gioCongPhut", "ghiChu" } ]` |

`anhHuong`: đi muộn, về sớm → "Trừ N phút công"; hủy món sau chế biến → "Ghi nhận, không trừ công". `nguoiGhiNhan`: "Hệ thống chấm công", hoặc người duyệt hủy món, người bổ sung chấm công.

### 10.10. F1.6.9 Bảng công tháng

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /nhan-vien/bang-cong` | `QUAN_LY_CA`, `CHU_QUAN` | Tham số `thang` (`YYYY-MM`), `viTriId?`, `dinhDang?` |
| `GET /nhan-vien/bang-cong/{nhanVienId}` | như trên | Chi tiết theo ngày, tham số `thang` |

- Tổng hợp theo nhân viên: `{ "nhanVien", "viTri", "soCa", "tongGioCongPhut", "diMuon": số lần, "veSom": số lần, "boSung": số lần, "lamThemPhut" }` (thiết kế CSDL mục 9, YC-NV-03). Tháng tính theo `phan_ca.ngay`. Tháng hiện tại thì kèm `tinhDen` (ngày kinh doanh hiện tại).
- Chi tiết: `[ { "ngay", "ca", "gioVao", "gioRa", "gioCongPhut", "diMuonPhut", "boSung", "ghiChu" } ]`.

Ca thử bắt buộc: Trần Văn Nam tháng 11 đến 14/11 có 12 ca, ngày 14/11 giờ công 7 giờ 48 phút, đi muộn 12 phút.

### 10.11. F1.6.10 Đăng ký ca mong muốn

**Đối tượng `PhieuDangKyCa`**

```json
{ "id": 8, "tuanBatDau": "2026-11-23", "trangThai": "Nháp", "thoiDiemGui": null,
  "hanGui": "2026-11-19 00:00:00", "dungHan": null, "ghiChu": "Muốn làm khu sân",
  "caCoTheDangKy": [ { "caLamViecId": 1, "ma": "A", "gioBatDau": "10:00", "gioKetThuc": "16:00" },
                     { "caLamViecId": 2, "ma": "B", "gioBatDau": "16:00", "gioKetThuc": "00:00" } ],
  "dong": [ { "ngay": "2026-11-23", "caLamViecId": 2, "ghiChu": null } ],
  "tomTat": { "soCa": 7, "soNgay": 6, "ngayNghi": ["2026-11-25"] } }
```

- `hanGui`: 00:00 thứ Năm của tuần trước tuần đăng ký, theo cách hiểu của `v_dang_ky_ca` (mục 14, O-7). `dungHan` lấy từ `v_dang_ky_ca.dung_han` sau khi gửi.
- `caCoTheDangKy`: ca áp dụng cho vị trí của nhân viên (`ca_lam_viec.vi_tri_id` trống hoặc bằng vị trí).

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /nhan-vien/dang-ky-ca/cua-toi` | `NHAN_VIEN` | Tham số `tuan` (mặc định tuần sau). Chưa có phiếu thì trả mẫu trống |
| `PUT /nhan-vien/dang-ky-ca/cua-toi` | `NHAN_VIEN` | "Lưu nháp": `{ "tuanBatDau", "ghiChu?", "dong": [ { "ngay", "caLamViecId", "ghiChu?" } ] }` |
| `POST /nhan-vien/dang-ky-ca/cua-toi/gui` | `NHAN_VIEN` | "Gửi đăng ký": `{ "tuanBatDau" }` |
| `GET /nhan-vien/dang-ky-ca` | `QUAN_LY_CA`, `CHU_QUAN` | Tham số `tuan`: đăng ký đã gửi của mọi nhân viên, từ `v_dang_ky_ca` (dùng khi lập lịch, 10.3) |

- `PUT`: tạo phiếu `Nháp` nếu chưa có (`UNIQUE (nhan_vien_id, tuan_bat_dau)`); thay toàn bộ dòng (bỏ dòng cần S3). Ngày phải trong tuần của phiếu (trigger `trg_dong_dang_ky_ca_them`). Phiếu đã gửi → 409.
- `gui`: `Nháp` → `Đã gửi`, `thoi_diem_gui = bây giờ`. Gửi muộn vẫn nhận, trả `dungHan: false` và cảnh báo. Đã gửi thì không sửa, không gửi lại (CSDL không có bước quay lại; mục 14, O-9).

## 11. Contract API – F1.7 Báo cáo (`/bao-cao`)

### 11.1. Quy ước chung của báo cáo

- **Kỳ báo cáo:** tham số `ky` = `ngay` | `tuan` | `thang` | `tuy-chon` và `ngay` (ngày neo, mặc định ngày kinh doanh hiện tại), hoặc `tuNgay`, `denNgay` khi `tuy-chon`. Tuần từ thứ Hai, tháng theo lịch. Mọi ngày là **ngày kinh doanh** (06:00 đến 05:59 hôm sau).
- **Kỳ so sánh** (`soSanh=true`): ngày → cùng thứ tuần trước (màn F1.7.1 "So với: Thứ Bảy 07/11"); tuần → tuần trước; tháng → tháng trước; tùy chọn → khoảng cùng độ dài liền trước.
- **Số chốt và số đang chạy:** ngày đã chốt (`bao_cao_ngay.trang_thai = 'Đã chốt'`) thì các chỉ tiêu tổng lấy từ `bao_cao_ngay`, `bao_cao_ngay_pttt` (số chụp lúc chốt, QT-BC-04). Ngày chưa chốt tính trực tiếp từ view. Mọi báo cáo trả `trangThaiChot: { "2026-11-14": "Đã chốt 00:55" }` để màn ghi rõ.
- Phát sinh sau khi chốt (hoàn tiền muộn, điều chỉnh kiểm kê muộn) **không** sửa ngày đã chốt; chúng nằm ở ngày phát sinh và có `ghi_chu_bao_cao` trỏ về (11.7).
- Dữ liệu hóa đơn, order, hủy món, hoàn tiền, chốt ca là bảng của Người 1, báo cáo **chỉ đọc**.
- Mọi báo cáo nhận `dinhDang=xlsx`.

### 11.2. F1.7.1 Báo cáo doanh thu

| Phương thức, đường dẫn | Quyền |
| --- | --- |
| `GET /bao-cao/doanh-thu` | `QUAN_LY_CA`, `CHU_QUAN` |

- Tham số: kỳ (11.1), `soSanh?` (mặc định `true`), `khuVucId?`.
- Trả về:

  ```json
  { "ky": { "tuNgay": "2026-11-14", "denNgay": "2026-11-14", "nhan": "Ngày 14/11/2026" },
    "kySoSanh": { "tuNgay": "2026-11-07", "denNgay": "2026-11-07", "nhan": "Thứ Bảy 07/11" },
    "trangThaiChot": { "2026-11-14": "Đã chốt 00:55" },
    "tongQuan": { "doanhThuThuan": 48650000, "doanhThuThuanKySoSanh": 45200000, "tangGiamPhanTram": 7.6,
                  "soHoaDon": 62, "soHoaDonTheoCa": { "A": 14, "B": 48 }, "luotKhach": 218, "binhQuanKhach": 223000,
                  "giamGia": 1240000, "giamTheoChuongTrinh": 820000, "giamNgoaiChuongTrinh": 420000 },
    "theoCa": [ { "ca": "A", "tamTinh": 7760000, "giamGia": -110000, "phuThuPhongRieng": 0, "phuThuNgayLe": 0,
                  "phiDecor": 0, "cocBiGiu": 0, "hoanTien": 0, "doanhThuThuan": 7650000 } ],
    "caNgay": { "tamTinh": 49060000, "giamGia": -1240000, "phuThuPhongRieng": 980000, "hoanTien": -150000, "doanhThuThuan": 48650000 },
    "theoPhuongThuc": [ { "ma": "CK", "ten": "Chuyển khoản", "soTien": 26950000, "daTruHoan": 150000 } ],
    "theoKhungGio": [ { "khung": "18–20", "ky": 14000000, "kySoSanh": 12100000 } ] }
  ```

- Nguồn (QT-BC-01, thiết kế CSDL mục 9): `v_doanh_thu_ngay` cho tổng; `hoa_don` `Đã thanh toán` cho phần theo ca (`hoa_don.phan_ca_id` → ca), khu vực (`v_hoa_don.ban_id` → khu), khung giờ (giờ thanh toán, khung 2 giờ từ 10:00); `khoan_thanh_toan` trừ hoàn tiền cùng phương thức cho phần theo phương thức; `phieu_hoan_tien` `Đã duyệt`; `phieu_thu_coc` `Đã chuyển doanh thu`.
- Lọc `khuVucId`: chỉ tính hóa đơn của bàn thuộc khu đó; hoàn tiền tính theo hóa đơn gốc; cọc decor tính theo phòng.

Ca thử bắt buộc: ngày 14/11 sau khi có đủ dữ liệu mẫu: doanh thu thuần **48.650.000** = 19.200.000 tiền mặt + 26.950.000 chuyển khoản + 2.500.000 thẻ (mẫu 05). Dữ liệu mẫu hiện chỉ ghi chi tiết hóa đơn B05, nên ngày chưa chốt tính từ view sẽ ra 1.018.000; ngày đã chốt đọc số chụp trong `bao_cao_ngay`.

### 11.3. F1.7.2 Món bán chạy

| Phương thức, đường dẫn | Quyền |
| --- | --- |
| `GET /bao-cao/mon-ban-chay` | `QUAN_LY_CA`, `CHU_QUAN` |

- Tham số: kỳ (11.1), `sapXep?` = `so-luong` (mặc định) | `doanh-thu`, `loaiNhom?` (`Món ăn` | `Đồ uống`), `nhomMonId?`.
- Trả về:

  ```json
  { "ky": { … },
    "duLieu": [ { "hang": 1, "monId": 12, "ten": "Nem chua rán", "nhom": "Mồi nhậu", "loaiNhom": "Món ăn",
                  "soLuong": 38, "donViBan": "đĩa", "doanhThu": 2470000, "ghiChuDoanhThu": null,
                  "banChay": { "trangThai": "Đang hiện", "lyDoHienThi": "Top 1 món ăn 30 ngày qua" } } ],
    "danhSachBanChay": { "ngayLap": "2026-11-14", "kyTu": "2026-10-16", "kyDen": "2026-11-14", "soNgayChot": 30, "soOrder": 1820 } }
  ```

- Nguồn: `v_mon_ban_chay` (QT-BC-02: số lượng và doanh thu đã trừ giảm giá phân bổ và hoàn tiền; món hủy, đồ uống trả lại tự nhiên không có).
- `ghiChuDoanhThu`: món có hoàn tiền trong kỳ → "trừ hoàn 150.000 (S07)".
- `banChay.trangThai` (QT-BC-06, YC-BC-07), so với `v_ban_chay_hien_hanh`: `Đang hiện`; `Đang hiện · hết món` (món trong danh sách đang `Tạm ngưng`); `Chủ quán đã ẩn` (`mon.an_khoi_ban_chay = 1`); `Không vào danh sách` kèm lý do ngắn ("Ngoài 6 món ăn đứng đầu 30 ngày", "Chưa đủ 7 ngày trên thực đơn", "Dưới 30 phần trong kỳ").

### 11.4. F1.7.3 Tồn kho tổng hợp và giá trị tồn

| Phương thức, đường dẫn | Quyền |
| --- | --- |
| `GET /bao-cao/ton-kho` | `CHU_QUAN`, `MAY_KHO` |

- Tham số: kỳ (11.1, mặc định ngày hiện tại), `loai?`, `canhBao?` (`duoi-toi-thieu` \| `can-han` \| `cho-duyet`), `tuKhoa?`.
- Trả về:

  ```json
  { "ky": { … },
    "tomTat": { "giaTriTonCuoi": 38412000, "soNguyenLieu": 64, "duoiToiThieu": 3, "loCanHan": { "soLo": 1, "moTa": "19 lon Coca-Cola" },
                "chenhLechChoDuyet": { "giaTri": -228000, "moTa": "Tôm sú −0,6 kg" } },
    "duLieu": [ { "nguyenLieuId": 1, "ten": "Bia Hà Nội chai", "loai": "Có hạn sử dụng", "dvtKho": "chai",
                  "tonDau": 240, "nhap": 120, "xuatBan": 186, "xuatHuy": 0, "dieuChinhDaDuyet": -2, "khac": 0,
                  "tonCuoi": 172, "giaTri": 2102184, "chenhLechChoDuyet": null, "canhBao": [], "ghiChu": null } ],
    "lo": [ { "ten", "maLo", "hanSuDung", "tonLo", "trangThai" } ] }
  ```

- Nguồn: `giao_dich_kho` theo `ngay_kd` và `loai` (thiết kế CSDL mục 9, QT-BC-03). `xuatHuy` gồm `Xuất hủy`, `Xuất hao hụt`; `khac` gồm `Trả NCC`, `Xuất decor`, `Hoàn nhập`. `dieuChinhDaDuyet` là `Điều chỉnh`.
- `giaTri` tồn cuối = Σ `v_the_kho.gia_tri` đến hết kỳ (giá trị theo sổ cái với giá vốn bình quân). Với kỳ kết thúc hôm nay, kết quả bằng `ton_so_sach × gia_von_binh_quan` (lệch làm tròn vài đồng). Mục 14, O-8.
- `chenhLechChoDuyet`: các dòng kiểm kê `Chờ duyệt` của kỳ, **hiện riêng, không cộng vào tồn** (QT-BC-03).
- `ghiChu`: ví dụ hàng tươi "Hủy cuối ngày 0,4 kg (HC-20261114-01)".
- `lo`: lô cận hạn và hết hạn hiện tại (như 9.14).

### 11.5. F1.7.4 Kiểm soát thất thoát

| Phương thức, đường dẫn | Quyền |
| --- | --- |
| `GET /bao-cao/that-thoat` | `CHU_QUAN` |
| `GET /bao-cao/that-thoat/chi-tiet` | `CHU_QUAN` |

- Tham số chung: kỳ (11.1), `nguoiDuyetId?`, `nguoiThucHienId?`.
- `GET /bao-cao/that-thoat` trả `{ "khoan": [ { "ma": "huy-mon", "ten": "Hủy món sau chế biến", "soLan": 6, "giaTri": 410000 } ], "theoNguoiDuyet": [ { "nguoi", "soLan", "giaTri" } ], "theoNguoiThucHien": [ … ] }`.
- `GET /bao-cao/that-thoat/chi-tiet?khoan=huy-mon` trả từng chứng từ: `[ { "thoiDiem", "chungTu": { "loai", "so", "id" }, "chiTiet": "B05 · Ngô chiên bơ (duyệt 20:22)", "nguoiThucHien", "nguoiDuyet", "giaTri" } ]`.

| `ma` khoản | Nguồn (YC-BC-04, thiết kế CSDL mục 9) | Người thực hiện / người duyệt |
| --- | --- | --- |
| `huy-mon` | `huy_mon` `Sau chế biến`, `Đã duyệt`; giá trị `gia_tri_hao_hut` | Người đề nghị / người duyệt |
| `giam-gia-ngoai-ct` | `de_nghi_giam_gia` `Đã duyệt` | Thu ngân / quản lý ca, chủ quán |
| `hoan-tien` | `phieu_hoan_tien` `Đã duyệt` | Người lập / người duyệt |
| `chenh-kiem-ke` | `dong_kiem_ke` `Đã duyệt` có lệch; giá trị `gia_tri_chenh_lech` | Người đếm / người duyệt |
| `huy-het-han` | `phieu_xuat` `Hủy hết hạn` `Đã xác nhận`; `tong_gia_tri` | Người lập / người xác nhận |
| `huy-hong` | `phieu_xuat` `Hủy hàng hỏng` `Đã xác nhận` | như trên |
| `huy-hang-tuoi` | `phieu_xuat` `Hủy hàng tươi cuối ngày` `Đã xác nhận`, kèm lệch khi cân (9.9) | như trên |
| `chenh-chot-ca` | `v_phieu_chot_ca.chenh_lech` khác 0 | Thu ngân / người nhận bàn giao |

### 11.6. F1.7.5 Thời gian ra món và món bị chặn

| Phương thức, đường dẫn | Quyền |
| --- | --- |
| `GET /bao-cao/ra-mon` | `QUAN_LY_CA`, `CHU_QUAN`, `BEP_TRUONG`, `MAY_KHO` (chỉ phần món bị chặn) |

- Tham số: kỳ (11.1), `noiCheBien?`, `khungGio?` (`16–18`…).
- Trả về:

  ```json
  { "theoTram": [ { "noiCheBien": "Bếp", "soMon": 214, "trungBinhGiay": 700, "treHan": 17, "tyLeTre": 7.9,
                    "treNhieuNhat": { "mon": "Gà rang muối", "khung": "19:30–20:30", "soLan": 6 } } ],
    "caQuan": { "soMon": 812, "treHan": 26, "tyLeTre": 3.2 },
    "treTheoKhungGio": [ { "noiCheBien": "Bếp", "khung": "19:30–20:30", "soDong": 9 } ],
    "theoMon": [ { "monId", "ten", "noiCheBien", "soMon", "trungBinhGiay", "treHan" } ],
    "monBiChan": [ { "monId": 34, "ten": "Mực nướng sa tế", "soLan": 9, "tuLuc": "20:31", "nguyenLieuThieu": ["Mực ống tươi"], "nguon": { "Phục vụ": 7, "QR": 2 } } ] }
  ```

- Nguồn (QT-BC-05): `v_thoi_gian_ra_mon` (`so_phut`, `tre_han`; không tính dòng hủy trước chế biến); `nhat_ky_goi_bi_chan` (gồm cả gọi trên app phục vụ và qua QR). `nguyenLieuThieu`: nguyên liệu trong định mức hiện hành có tồn khả dụng ≤ 0 lúc bị chặn đầu tiên (đối chiếu `nhat_ky_het_ton`).
- Khung giờ trễ: 16–18, 18–19, 19–19:30, 19:30–20:30, 20:30–22, 22–24 (theo màn). Khung là cố định *(đề xuất)*.
- Người gọi chỉ có `MAY_KHO`: trả mỗi `monBiChan`, các phần khác là `null`.

### 11.7. F1.7.6 Chốt báo cáo ngày

**Đối tượng `BaoCaoNgay`**

```json
{ "ngayKd": "2026-11-14", "trangThai": "Chưa chốt", "thoiDiemChot": null, "nguoiChot": null,
  "soLieu": { "doanhThuThuan": 48650000, "soHoaDon": 62, "luotKhach": 218, "tamTinh": 49060000, "giamGia": 1240000,
              "phuThu": 980000, "phiDecor": 0, "hoanTien": 150000, "cocBiGiu": 0,
              "giaTriHuyMon": 410000, "giaTriHuyKho": 126000, "giaTriChenhKiemKe": -24444, "chenhLechChotCa": -20000,
              "theoPhuongThuc": [ { "ma": "TM", "ten": "Tiền mặt", "soTien": 19200000 } ],
              "theoCa": { "A": 7650000, "B": 41000000 } },
  "tomTatPhu": { "monBanChay": "Nem chua rán 38 đĩa · Bia hơi 240 cốc", "tonKho": "Bia Hà Nội 172 chai · tôm sú chờ duyệt −0,6 kg",
                 "raMon": "Bếp 17 trễ · Mực bị chặn 9 lần từ 20:31", "thatThoat": "Hủy món 410.000 · hoàn 150.000" },
  "viecConMo": [ { "ma": "chot-ca", "moTa": "Ca A và ca B đã chốt tiền", "xong": true, "chanChot": true },
                 { "ma": "hoa-don-mo", "moTa": "Không còn hóa đơn mở", "xong": true, "chanChot": true },
                 { "ma": "order-mo", "moTa": "Bàn đều đã dọn, không còn order", "xong": true, "chanChot": true },
                 { "ma": "huy-hang-tuoi", "moTa": "Phiếu hủy hàng tươi cuối ngày đã lập (HC-20261114-01)", "xong": true, "chanChot": false },
                 { "ma": "kiem-ke", "moTa": "Còn 1 dòng kiểm kê chờ duyệt", "xong": false, "chanChot": false } ],
  "ghiChuQuanLy": null, "ghiChuPhatSinh": [ { "ngayKdPhatSinh", "loaiChungTu", "soChungTu", "noiDung", "thoiDiem" } ],
  "thaoTacDuocPhep": ["chot"] }
```

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /bao-cao/bao-cao-ngay/{ngayKd}` | `QUAN_LY_CA`, `CHU_QUAN`, `DONG_QUAN:Duyệt và chốt báo cáo` | Xem báo cáo ngày (mẫu 05) |
| `PUT /bao-cao/bao-cao-ngay/{ngayKd}/ghi-chu` | `QUAN_LY_CA`, `DONG_QUAN:Duyệt và chốt báo cáo` | Lưu ghi chú của quản lý ca khi chưa chốt (cần S6) |
| `POST /bao-cao/bao-cao-ngay/{ngayKd}/chot` | `QUAN_LY_CA`, `DONG_QUAN:Duyệt và chốt báo cáo` | "Chốt và khóa" |

- `viecConMo` (QT-BC-04, thiết kế CSDL 7.15): `chanChot = true` với điều kiện bắt buộc: mọi `phieu_chot_ca` của ngày `Đã nhận`; không còn hóa đơn chưa thanh toán; không còn `don_goi_mon` đang mở của ngày. Các mục khác chỉ hiện riêng: phiếu hủy hàng tươi đã lập và xác nhận, biên bản kiểm kê cuối ngày còn dòng chờ duyệt, phiếu xuất chờ xác nhận.
- Ngày đã chốt: `soLieu` lấy từ `bao_cao_ngay` và `bao_cao_ngay_pttt`. Chưa chốt: tính như khi chốt nhưng không ghi.

**`POST /bao-cao/bao-cao-ngay/{ngayKd}/chot`** (thiết kế CSDL 7.15)

1. Kiểm tra mọi mục `chanChot` đã `xong`; còn mục nào → 409 kèm `chiTiet` từng mục. Ngày đã chốt → 409.
2. Tính số liệu:
   - `so_hoa_don`, `luot_khach`, `tam_tinh`, `giam_gia`, `phu_thu`, `phi_decor`, `hoan_tien`, `coc_bi_giu` từ `v_doanh_thu_ngay`;
   - `gia_tri_huy_mon` = Σ `huy_mon.gia_tri_hao_hut` sau chế biến đã duyệt của ngày; `gia_tri_huy_kho` = Σ `phieu_xuat.tong_gia_tri` các loại hủy đã xác nhận của ngày; `gia_tri_chenh_kiem_ke` = Σ `dong_kiem_ke.gia_tri_chenh_lech` đã duyệt của biên bản ngày đó; `chenh_lech_chot_ca` = Σ `v_phieu_chot_ca.chenh_lech` của ngày.
3. Chưa có `bao_cao_ngay` thì thêm ở `Chưa chốt` (trigger `trg_bao_cao_ngay_them`); ghi các số liệu; thêm `bao_cao_ngay_pttt` theo phương thức; rồi `trang_thai = 'Đã chốt'`, `thoi_diem_chot`, `nguoi_chot_id`. Ghi `ghi_chu_quan_ly` nếu gửi kèm `{ "ghiChu" }` (S6).
4. Ghi `danh_sach_dong_quan.thoi_diem_khoa = thoi_diem_chot` (QT-NV-04); `dong_quan.danh_dau_xong(..., 'Duyệt và chốt báo cáo')`.
5. **Lập danh sách món bán chạy** (QT-BC-06, QT-KQ-09) nếu đã có ít nhất 7 ngày chốt:
   1. Kỳ: 30 ngày kinh doanh đã chốt gần nhất (ít hơn thì lấy mọi ngày đã chốt). Số liệu theo `v_mon_ban_chay` trong kỳ.
   2. Món được xét: `Đang bán` hoặc `Tạm ngưng` (giữ thứ hạng, app hiện hết món), `an_khoi_ban_chay = 0`, có trên thực đơn từ 7 ngày (`mon.tao_luc`), bán ≥ 30 phần trong kỳ.
   3. Xếp riêng món ăn và đồ uống theo số lượng, lấy 6 món ăn, 2 đồ uống.
   4. `ty_le_order` = số order đã thanh toán có món ÷ tổng order đã thanh toán của kỳ × 100; `hang_trong_nhom` = hạng của món trong `nhom_mon` của nó.
   5. `ly_do_hien_thi`: lý do đầu tiên đúng theo thứ tự QT-KQ-09: hạng 1–3 → "Top N món ăn 30 ngày qua"; đứng đầu nhóm → "Bán chạy nhất nhóm Lẩu"; tỷ lệ (chỉ khi kỳ ≥ 100 order) → "Cứ 10 bàn có N bàn gọi" (làm tròn xuống); số lượng → "Đã bán 820 đĩa trong 30 ngày"; khách quen → "Khách quen gọi lại nhiều nhất".
   6. Thêm `ds_ban_chay` (`ngay_kd` = ngày vừa chốt, `ky_tu`, `ky_den`, `so_ngay_chot`, `so_order`, `thoi_diem_lap`) và các `dong_ds_ban_chay`. Bảng chỉ thêm (trigger chặn sửa).
6. Trả `BaoCaoNgay` đã chốt cộng `danhSachBanChay: { "daLap": true | false, "lyDo": "Chưa đủ 7 ngày đã chốt" }`.

**Phát sinh sau chốt** (QT-BC-04): các thao tác ghi sổ có `ngay_kd` của chứng từ gốc thuộc ngày đã chốt (hoàn tiền hóa đơn ngày cũ, duyệt kiểm kê của biên bản ngày cũ) thêm `ghi_chu_bao_cao` cho ngày đã chốt. Hàm `bao_cao.ghi_phat_sinh(conn, ngay_kd_goc, loai_chung_tu, so_chung_tu, noi_dung)` do Người 2 cung cấp, Người 1 gọi khi duyệt hoàn tiền.

Ca thử bắt buộc: chốt 14/11 khi ca B chưa nhận bàn giao chốt ca → 409; sau khi đủ điều kiện → `Đã chốt`, danh sách đóng quán khóa, `ds_ban_chay` không lập vì mới có 1 ngày chốt (dữ liệu mẫu).

## 12. Contract API – Hệ thống (`/he-thong`) và thông báo

### 12.1. Đồng hồ

| Phương thức, đường dẫn | Quyền | Trả về |
| --- | --- | --- |
| `GET /he-thong/dong-ho` | Không cần đăng nhập | `{ "bayGio": "2026-11-14 18:44:10", "ngayKd": "2026-11-14", "gioGiaLap": true, "mocGiaLap": "2026-11-14 18:40:00", "mocThuc": "2026-12-13 20:05:00" }` |

Giao diện dùng đường dẫn này cho dòng "Giờ hệ thống · Thứ Bảy 14/11/2026" (F1.6.6) và mọi chỗ hiện giờ, thay cho giờ máy trình duyệt. Không có đường dẫn đổi mốc khi đang chạy: đổi `GIO_GIA_LAP`, tạo lại CSDL rồi bật lại máy chủ (D4, mục 6.2).

### 12.2. Việc tự động

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /he-thong/viec-tu-dong` | `CHU_QUAN` | `[ { "ma", "ten", "luc", "ky", "module", "lanGanNhat": { "ky", "trangThai", "batDau", "ketThuc", "soBanGhi", "loi" }, "kyDenHan": "2026-11-14", "daChayKyNay": true } ]` |
| `GET /he-thong/viec-tu-dong/{ma}/lan-chay` | `CHU_QUAN` | 50 lần chạy gần nhất từ `lan_chay_viec` |
| `POST /he-thong/viec-tu-dong/{ma}/chay` | `CHU_QUAN` | Chạy ngay |

**`POST /he-thong/viec-tu-dong/{ma}/chay`**

- Gửi lên: `{ "ky?": "2026-11-14", "chayLai?": false }`. `ky` mặc định là kỳ đến hạn gần nhất theo đồng hồ.
- Xử lý: như 6.8 với `kich_hoat = 'Bấm tay'`, `nhan_vien_id` = người gọi. Kỳ đã `Xong` mà không có `chayLai` → 409 "Việc đã chạy cho kỳ này".
- Trả về: lần chạy vừa tạo, gồm `ketQua` (ví dụ `{ "loHetHan": ["DP-260813"], "loCanHan": ["COC-261020"], "monTamNgung": [] }`).

### 12.3. Thông báo

Màn chuông 🔔 dùng chung cho cả hai người; Người 2 làm vì `chung/thong_bao.py` thuộc Người 2.

| Phương thức, đường dẫn | Quyền | Mô tả |
| --- | --- | --- |
| `GET /thong-bao` | `DA_DANG_NHAP` (người thao tác) | Tham số `chuaDoc?`; thông báo của `nguoi.nhan_vien_id`, `da_huy = 0`, mới nhất trước; `demChuaDoc` |
| `POST /thong-bao/{id}/da-doc` | Chủ thông báo | `da_doc = 1` |
| `POST /thong-bao/da-doc-het` | `DA_DANG_NHAP` | Mọi thông báo của mình `da_doc = 1` |

Thông báo cho khách (`tai_khoan_khach_id`) thuộc phần Người 1 (F1.8).

## 13. Đối chiếu 36 form với đường dẫn

| Form | Tên | Đường dẫn chính | Mục |
| --- | --- | --- | --- |
| F1.3.1 | Nhóm món | `/thuc-don/nhom-mon` | 8.1 |
| F1.3.2 | Món | `/thuc-don/mon`, `/thuc-don/de-xuat-thoi-gian` | 8.2 |
| F1.3.3 | Phiếu ban hành giá bán | `/thuc-don/phieu-ban-hanh-gia` | 8.3 |
| F1.3.4 | Định mức món | `/thuc-don/dinh-muc`, `/thuc-don/mon/{id}/dinh-muc` | 8.4 |
| F1.3.5 | Tình trạng bán của món | `/thuc-don/tinh-trang-ban`, `/thuc-don/mon/{id}/tam-ngung`, `/mo-ban-lai` | 8.5 |
| F1.4.1 | Nguyên liệu và vật tư | `/kho/nguyen-lieu` | 9.1 |
| F1.4.2 | Nhà cung cấp | `/kho/nha-cung-cap` | 9.2 |
| F1.4.3 | Phiếu đề nghị nhập hàng | `/kho/de-nghi-nhap` | 9.3 |
| F1.4.4 | Phiếu nhập kho | `/kho/phieu-nhap` | 9.4 |
| F1.4.5 | Phiếu trả nhà cung cấp | `/kho/phieu-xuat` (`loai = Trả nhà cung cấp`) | 9.5, 9.6 |
| F1.4.6 | Phiếu xuất hủy hàng hỏng | `/kho/phieu-xuat` (`Hủy hàng hỏng`) | 9.5, 9.7 |
| F1.4.7 | Phiếu hủy lô hết hạn | `/kho/phieu-xuat` (`Hủy hết hạn`) | 9.5, 9.8 |
| F1.4.8 | Phiếu hủy hàng tươi cuối ngày | `/kho/phieu-xuat` (`Hủy hàng tươi cuối ngày`) | 9.5, 9.9 |
| F1.4.9 | Phiếu xuất vật tư decor | `/kho/phieu-xuat` (`Xuất vật tư decor`), `PATCH …/dong` | 9.5, 9.10 |
| F1.4.10 | Biên bản kiểm kê | `/kho/kiem-ke` | 9.11 |
| F1.4.11 | Tồn kho hiện tại | `GET /kho/ton-kho` | 9.12 |
| F1.4.12 | Thẻ kho | `GET /kho/the-kho` | 9.13 |
| F1.4.13 | Lô cận hạn và hết hạn | `GET /kho/lo-hang/can-han` | 9.14 |
| F1.4.14 | Hủy hàng tươi và giờ hết tồn | `GET /kho/bao-cao-hang-tuoi` | 9.15 |
| F1.4.15 | Phiếu điều chỉnh kho | `/kho/phieu-dieu-chinh` | 9.16 |
| F1.6.1 | Hồ sơ nhân viên | `/nhan-vien/ho-so` | 10.2 |
| F1.6.2 | Lịch ca tuần | `/nhan-vien/lich-ca` | 10.3 |
| F1.6.3 | Điều chuyển vai và khu vực trong ca | `/nhan-vien/dieu-chuyen` | 10.4 |
| F1.6.4 | Danh sách đóng quán | `/nhan-vien/dong-quan` | 10.5 |
| F1.6.5 | Phiếu đổi ca | `/nhan-vien/doi-ca` | 10.6 |
| F1.6.6 | Chấm công | `/nhan-vien/cham-cong` (máy chấm công) | 10.7 |
| F1.6.7 | Bổ sung chấm công và xác nhận làm thêm | `/nhan-vien/cham-cong/{phanCaId}/bo-sung`, `/lam-them` | 10.8 |
| F1.6.8 | Lịch ca và công của tôi | `/nhan-vien/cua-toi/*` | 10.9 |
| F1.6.9 | Bảng công tháng | `/nhan-vien/bang-cong` | 10.10 |
| F1.6.10 | Đăng ký ca mong muốn | `/nhan-vien/dang-ky-ca` | 10.11 |
| F1.7.1 | Báo cáo doanh thu | `GET /bao-cao/doanh-thu` | 11.2 |
| F1.7.2 | Món bán chạy | `GET /bao-cao/mon-ban-chay` | 11.3 |
| F1.7.3 | Tồn kho tổng hợp và giá trị tồn | `GET /bao-cao/ton-kho` | 11.4 |
| F1.7.4 | Kiểm soát thất thoát | `GET /bao-cao/that-thoat` | 11.5 |
| F1.7.5 | Thời gian ra món và món bị chặn | `GET /bao-cao/ra-mon` | 11.6 |
| F1.7.6 | Chốt báo cáo ngày | `/bao-cao/bao-cao-ngay/{ngayKd}` | 11.7 |

Xử lý tự động của BFD §4 thuộc bốn nhánh này và chỗ thực hiện:

| Xử lý (BFD §4) | Chỗ thực hiện |
| --- | --- |
| Tự tạm ngưng và mở bán lại món theo số phần còn bán | `ton_kho.sau_khi_doi_ton` (6.9), gọi từ mọi thay đổi tồn của cả hai người |
| Ghi giờ hết tồn của hàng tươi; báo thủ kho dưới mức tối thiểu | `ton_kho.sau_khi_doi_ton` (6.9) |
| Ghi thời gian chuẩn mới cho món | Trigger `trg_de_xuat_tgc_duyet`, đường dẫn duyệt đề xuất (8.2) |
| Tính giá vốn bình quân, mở bán lại món khi nhập, điều chỉnh đơn giá | Trigger trên `giao_dich_kho`; `nhap-kho` (9.4), `ghi-so` (9.16) |
| Lập phiếu điều chỉnh tồn khi duyệt dòng kiểm kê | `kiem-ke/dong/{id}/duyet` (9.11) |
| Lập phiếu xuất vật tư decor chờ xác nhận | `phieu_xuat.lap_phieu_xuat_decor` (5.2, 9.10), Người 1 gọi từ F1.1.8 |
| Kiểm tra tồn vật tư cho ngày tiệc | `GET /kho/ton-kho`, phần `thieuChoTiec` (9.12) |
| Đánh dấu lô cận hạn, khóa lô hết hạn | Việc tự động `kho.danh_dau_lo` (6.8) |
| Chuyển ca của người xin sang người nhận | `doi-ca/{id}/duyet` (10.6) |
| Khóa quyền tạm của danh sách đóng quán | Chốt báo cáo ngày (11.7) và việc `nhan_vien.khoa_dong_quan` (6.8) |
| Lập danh sách món bán chạy hiển thị | Chốt báo cáo ngày (11.7, bước 5) |

## 14. Các điểm đã chốt khi triển khai

Các điểm dưới đây là chỗ tài liệu nguồn mâu thuẫn hoặc chưa nói rõ. Cột "Cách đã làm" là cách backend và giao diện đang chạy; muốn đổi thì sửa ở chỗ được dẫn trong cột đó.

| # | Vấn đề | Cách đã làm | Trạng thái |
| --- | --- | --- | --- |
| O-1 | CSDL chặn xóa mọi bản ghi, kể cả bản nháp, trong khi màn có "Xóa nháp" và bỏ dòng khỏi bản nháp | Đề xuất S3: cho xóa bản ghi nháp, có ghi nhật ký (7.3) | Đã làm |
| O-2 | Trigger bắt phiếu trả nhà cung cấp do quản lý ca xác nhận, BFD chỉ có thủ kho | Đề xuất S5: thủ kho tự xác nhận (7.5) | Đã làm |
| O-3 | "Báo thiếu hoặc hỏng" khi bếp, bar nhận hàng không có cột lưu | Đề xuất S4 (7.4) | Đã làm |
| O-4 | Tiền tố số chứng từ trên màn (`BG-`, `HU-`, `TR-`, `DN-`) khác dữ liệu mẫu và chú thích schema (`BHG-`, `HH-` cho hàng hỏng, `DNN-`, `TNCC-`) | Bảng 6.5: theo dữ liệu mẫu với chứng từ đã có trong seed (`BHG`, `HH` cho hết hạn, `HC`, `XD`, `KK`, `ĐC`, `DOICA`); theo màn với phần còn lại (`DN`, `PN`, `TR`, `HU`). Màn F1.3.3 sửa `BG-` thành `BHG-` | Đã làm |
| O-5 | Phiếu điều chỉnh sửa chứng từ kho ghi sai (F1.4.15) có cần ai duyệt không (thiết kế CSDL, vấn đề mở 13) | Thủ kho tự ghi sổ, không duyệt; mọi phiếu hiện ở F1.7.4 qua kiểm kê và nhật ký | Đã làm; xác nhận lại khi khảo sát quán thật |
| O-6 | F1.4.13 hiện "Lô bình thường sắp vào ngưỡng" nhưng BFD không định nghĩa | Lô `Bình thường` còn ≤ 30 ngày (`baoTruocNgay`) | Đã làm |
| O-7 | "Gửi đăng ký ca trước thứ Năm": màn ghi 24:00 thứ Năm, `v_dang_ky_ca` tính 00:00 thứ Năm | Theo view (00:00). Đổi thì sửa `v_dang_ky_ca` | Đã làm |
| O-8 | Giá trị tồn của ngày trong quá khứ (F1.7.3): sổ cái không lưu giá vốn bình quân sau từng giao dịch | Σ giá trị dòng sổ cái đến hết kỳ (11.4) | Đã làm |
| O-9 | Phiếu đăng ký ca đã gửi có sửa, gửi lại được không | Không (CSDL chỉ có `Nháp` → `Đã gửi`) | Đã làm |
| O-10 | "Xuất PDF", "In" | In bằng trình duyệt; backend không sinh PDF (4.4) | Đã làm |
| O-11 | Chấm công xác thực bằng mã PIN hay mật khẩu tài khoản cá nhân | Backend làm: mã PIN (cùng PIN nhận máy, QT-NV-07), qua `xac_thuc.xac_minh_pin` | Đã làm |
| O-12 | Bếp trưởng tạm ngưng món trên F1.3.5 ghi lý do gì | `Bếp báo hết` | Đã làm |
| O-13 | Ai sửa 36 màn React của Người 2 để gọi API thật (thay số liệu viết sẵn) | Đã nối cả 78 màn với API thật, bỏ số liệu viết sẵn | Đã làm |
| O-14 | `GET /ban` của lớp giả lập trả trạng thái rút gọn (`trong`, `phuc-vu`), khác quy ước 4.2 | Backend làm theo quy ước 4.2 (5.3) | Đã làm |
| O-15 | Tham số `MOC_NGAY_KD` sửa được ở F1.0.6, nhưng view cố định 6 giờ | Coi mốc là cố định 06:00; F1.0.6 không cho sửa tham số này | Đã làm |
| O-16 | F1.0.2 đến F1.0.6 (tài khoản, khu vực và bàn, ca làm việc và định biên, phương thức thanh toán, tham số) không có trong hai bảng phân công | Đã viết cùng phần Người 1 (mục 16) | Đã làm |
| O-19 | Hạn đặt cọc decor không có quy tắc cụ thể | min(lúc đặt + 24 giờ, giờ bắt đầu chuẩn bị) (17) | Đã làm |
| O-20 | Từ chối phiếu hoàn cọc thì tiền cọc xử lý thế nào | Cọc vẫn `Đang giữ`, vẫn phải hoàn cho khách; phiếu trả về thu ngân kèm lý do để sửa và gửi lại (19.4, QT-HD-11) | Đã làm |
| O-21 | Bàn thường chuyển `Đã đặt` từ mốc nào (thiết kế CSDL mục 11) | Giờ hẹn − 15 phút (17) | Đã làm |
| O-17 | Phần lệch khi cân hủy hàng tươi: thiết kế CSDL 7.11 ghi thành dòng kiểm kê, nhưng duyệt dòng đó sẽ trừ tồn lần hai | Lập dòng kiểm kê đã duyệt, giá trị 0, không sinh phiếu điều chỉnh nên không trừ tồn lần hai (9.9) | Đã làm |
| O-18 | Xác nhận làm thêm một phần: `cham_cong` không có cột số phút làm thêm được xác nhận | Phản ánh trong `gio_cong_phut`, ghi chú (10.8). Muốn rõ thì thêm cột `lam_them_xac_nhan_phut` | Đã làm |

## 15. Thứ tự triển khai đề xuất

| Bước | Nội dung | Điều kiện xong |
| --- | --- | --- |
| 0 | Gộp S1, S2 (và S3–S6 nếu nhóm đồng ý) vào nhánh `database`; dựng khung `backend/`, `app/chung/` (kết nối, đồng hồ, lỗi, nhật ký, thông báo, số chứng từ, việc tự động), `tests/conftest.py`, `GET /he-thong/dong-ho` | Chạy được máy chủ; `GET /he-thong/dong-ho` trả 14/11 với `GIO_GIA_LAP`; ca thử đổi lỗi trigger sang 409 |
| 1 | `xac_thuc.py`: bản tạm lúc đầu, nay là đăng nhập thật (16.1); token viết tắt chỉ còn trong `tests/conftest.py` | Các ca thử quyền chạy được |
| 2 | F1.3 Thực đơn | Ca thử 8.2, 8.3, 8.4 |
| 3 | F1.4 danh mục, phiếu nhập, `ton_kho.py`, phiếu xuất | Ca thử 9.4, 9.7, 9.8, 9.9 |
| 4 | F1.4 kiểm kê, điều chỉnh, tồn kho, thẻ kho, lô, hàng tươi; việc `kho.danh_dau_lo`, `kho.doi_chieu_cache` | Ca thử 9.11, 9.13, 9.16 |
| 5 | F1.6 Nhân viên; việc `nhan_vien.*` | Ca thử 10.3, 10.7, 10.10 |
| 6 | F1.7 Báo cáo, chốt báo cáo ngày | Ca thử 11.2, 11.7 |
| 6b | Đăng nhập, F1.0, F1.1, F1.2, F1.5, F1.8 (mục 16 đến 21) | 68 ca thử đạt |
| 7 | Nối giao diện: đổi số liệu viết sẵn trong 78 màn sang gọi API (O-13) | Demo kịch bản 14/11 trên giao diện thật |

Cả 8 bước đã xong.

Bước 2 đến 6 không phụ thuộc phần của Người 1, trừ dữ liệu báo cáo (đọc hóa đơn, order) và hai hàm `xac_minh_pin`, `khoa_tai_khoan_cua_nhan_vien`. Trong lúc chờ, dùng dữ liệu mẫu và hàm giả.

## 16. Đăng nhập và F1.0 Quản trị hệ thống (`/auth`, `/quan-tri`)

Module `app/quan_tri/` (đăng nhập do Người 1, D3; F1.0.2–F1.0.6 trước chưa phân công, O-16) và `app/chung/xac_thuc.py`, `app/chung/mat_khau.py`.

### 16.1. Cơ chế đăng nhập

| Nội dung | Cách làm |
| --- | --- |
| Băm mật khẩu, PIN | PBKDF2-SHA256 có muối, 120.000 vòng, thư viện chuẩn của Python (`mat_khau.py`). Lưu `pbkdf2_sha256$<vòng>$<muối>$<băm>` trong `mat_khau_bam`, `ma_pin_bam`. Chỗ giữ chỗ `CHUA_DAT_MAT_KHAU` của dữ liệu mẫu không khớp mật khẩu nào |
| Mật khẩu mẫu | `tao_csdl.py` đặt `MAT_KHAU_MAU` (mặc định `songque123`) và `PIN_MAU` (`123456`) cho mọi tài khoản mẫu, kể cả tài khoản khách mẫu |
| Token | `<nội dung base64url>.<HMAC-SHA256>`, khóa `BI_MAT_TOKEN`. Nội dung: loại (`nv` nhân viên, `kh` khách), tài khoản, thiết bị (tài khoản máy), 8 ký tự đại diện mật khẩu hiện tại, hạn (`GIO_HET_HAN_TOKEN`, giờ thật). Không lưu ở CSDL |
| Token hết hiệu lực khi | Hết hạn; đổi mật khẩu (dấu vân tay mật khẩu đổi); tài khoản bị khóa; thiết bị ngừng dùng |
| Người trực máy | Token máy gắn thiết bị; người trực đọc từ lượt trực đang mở của thiết bị (`v_nguoi_truc_hien_tai`). Đổi người trực không đổi token. Người trực phải còn ca (ca của ngày kinh doanh chưa hết, hoặc ca đang chạy kể cả bắt đầu trước 06:00) hoặc có tên trong danh sách đóng quán còn hiệu lực; hết điều kiện thì máy đòi chọn người trực mới. Nghiệp vụ cần đã chấm công vào |
| Độ mạnh mật khẩu | Ít nhất 8 ký tự, có cả chữ và số. PIN 4–6 chữ số |
| Kiểm thử | Fixture `may` ghi đè `nguoi_goi` bằng token viết tắt (`nv002`, `may-kho@TB07#nv013`) như trước; fixture `may_that` dùng token thật (`tests/test_quan_tri.py`) |

Mã quyền thêm vào bảng 4.6:

| Mã quyền | Người gọi thỏa khi |
| --- | --- |
| `THU_NGAN` | Có vai trò `THU_NGAN` (tài khoản cá nhân hoặc máy thu ngân), người thao tác đang trong ca ở vị trí thu ngân |
| `THU_NGAN_BAN` | `THU_NGAN` và `phan_ca.vai_thu_ngan` là `Phụ trách bàn` hoặc `Cả hai` (QT-BG-01) |
| `THU_NGAN_TT` | `THU_NGAN` và vai là `Thanh toán` hoặc `Cả hai` |
| `PHUC_VU` | Có vai trò `PHUC_VU`, đang trong ca ở vị trí phục vụ. Thao tác trên bàn còn kiểm khu vực trong ca (6.6) |
| `BEP_BAR` | Có vai trò `BEP_BAR`, người thao tác đang trong ca |
| `MAY_THU_NGAN`, `MAY_PHUC_VU` | Như `MAY_KHO` với máy thu ngân, máy phục vụ |

### 16.2. F1.0.1 Đăng nhập, mở máy, nhận máy

| Đường dẫn | Ai gọi | Gửi lên | Trả về |
| --- | --- | --- | --- |
| `POST /auth/dang-nhap` | Ai cũng gọi được | `{ tenDangNhap, matKhau }` (chỉ tài khoản cá nhân) | `{ token, taiKhoan, thietBi, nguoiThaoTac, viTri, vaiTro, laBepTruong, caHienTai }`. Sai: 401 |
| `POST /auth/may` | Thiết bị dùng chung | `{ may, maDinhDanh, matKhau, nguoiTruc?, maPin? }`. `may`: tên đăng nhập máy (`may-thu-ngan`) hoặc loại máy (`Thu ngân`). Thiết bị lạ: 401 (NFR-02) | Như trên, kèm `coTheTruc` |
| `GET /auth/toi` | Đã đăng nhập | | Thông tin người gọi, ca hiện tại (vai thu ngân, khu vực) |
| `GET /auth/may/co-the-truc` | Token máy | | 7.18 bước 2: người có lịch ca hôm nay ở vị trí được nhận máy, hoặc có tên trong danh sách đóng quán chưa khóa **với việc làm trên máy đó**: máy thu ngân nhận `Thanh toán bàn cuối`, `Chốt ca`; máy kho và máy quầy bar nhận `Kiểm kê`; máy phục vụ, máy bếp, máy quầy bar nhận `Phục vụ bàn cuối` đúng vị trí. `Hủy hàng tươi cuối ngày`, `Duyệt và chốt báo cáo` làm trên tài khoản cá nhân, không mở máy nào. `nhan-may` kiểm lại bằng chính danh sách này. Mỗi dòng kèm `tenDangNhap` để gọi `nhan-may` |
| `POST /auth/may/nhan-may` | Token máy | `{ tenDangNhap, maPin \| matKhau }` theo `cach_doi_nguoi_truc` | Đóng lượt cũ (`gio_giao`), mở lượt mới (`can_cu` Lịch ca hoặc Danh sách đóng quán). Người không có quyền nhận máy: 409 `QT-NV-07` |
| `POST /auth/may/giao-may` | Token máy | | Đóng lượt đang mở |
| `POST /auth/mo-khoa` | Đã đăng nhập | `{ maPin }` | Mở màn hình tự khóa bằng PIN của người thao tác |
| `POST /auth/doi-mat-khau` | Tài khoản cá nhân | `{ matKhauCu, matKhauMoi }` | `{ ok, token }` (token mới, token cũ hết hiệu lực) |
| `POST /auth/doi-pin` | Tài khoản cá nhân | `{ matKhau, maPinMoi }` | |
| `POST /auth/dang-xuat` | Đã đăng nhập | | `{ ok }`; màn xóa token |

Hàm cho Người 2 (5.1): `xac_minh_pin` so PIN thật; `khoa_tai_khoan_cua_nhan_vien` khóa tài khoản và đóng lượt trực đang mở.

### 16.3. F1.0.2–F1.0.6 (chủ quán)

| Form | Đường dẫn | Ghi chú |
| --- | --- | --- |
| F1.0.2 Tài khoản và phân quyền | `GET /quan-tri/tai-khoan?loai=`, `GET /quan-tri/tai-khoan/{id}`, `POST /quan-tri/tai-khoan`, `PUT /quan-tri/tai-khoan/{id}/vai-tro`, `POST .../{id}/khoa`, `.../mo-khoa`, `.../dat-lai`, `PATCH /quan-tri/tai-khoan-may/{id}`, `POST /quan-tri/thiet-bi`, `PATCH /quan-tri/thiet-bi/{id}` | Tạo tài khoản: `{ nhanVienId, tenDangNhap?, matKhauTam, maPinTam?, vaiTro: [mã], quyenBepTruong }`; tên mặc định là mã nhân viên viết thường. Quyền bếp trưởng chỉ kèm `BEP_BAR` (QT-NV-01). Không tự khóa, không tự bỏ vai chủ quán. Khóa tài khoản đóng lượt trực của người đó. Màn bếp, bar không tự khóa |
| F1.0.3 Khu vực và bàn | `GET/POST /quan-tri/khu-vuc`, `PATCH /quan-tri/khu-vuc/{id}`, `GET/POST /quan-tri/ban`, `PATCH /quan-tri/ban/{id}`, `POST /quan-tri/ban/{id}/doi-ma-qr`, `PUT /quan-tri/ban/{id}/lien-ke` | Mã bàn tự sinh `<tiền tố khu><số>`; mã QR `QR-` + 12 ký tự ngẫu nhiên, đổi được khi lộ. Bàn liền kề phải cùng khu. Ngừng dùng bàn chỉ khi Trống, không còn đặt bàn chờ |
| F1.0.4 Ca làm việc và định biên | `GET/POST /quan-tri/ca-lam-viec`, `PATCH /quan-tri/ca-lam-viec/{id}`, `PUT /quan-tri/dinh-bien` | Ca đã có lịch không đổi giờ (trigger). Định biên ghi theo (ca, vị trí, loại ngày) |
| F1.0.5 Phương thức thanh toán | `GET/POST /quan-tri/phuong-thuc-tt`, `PATCH /quan-tri/phuong-thuc-tt/{id}` | `mauNoiDungCk` dùng `{so_hoa_don}` để sinh QR chuyển khoản (19.3) |
| F1.0.6 Tham số | `GET /quan-tri/tham-so`, `PUT /quan-tri/tham-so/{ma}` `{ giaTri }` | Trigger kiểm kiểu, chủ quán, giờ sửa và tự ghi nhật ký (KT-30). Backend kiểm miền giá trị theo từng tham số. `PUT /quan-tri/tham-so` `{ dong: [{ ma, giaTri }] }` lưu nhiều ô, sai một ô thì không lưu ô nào. `GET /quan-tri/tham-so/nhat-ky`: 50 lần sửa gần nhất |

## 17. Contract API – F1.1 Bàn, đặt bàn, decor

Module `app/ban/`. Trạng thái bàn trả đúng nhãn CSDL (`Trống`, `Đã đặt`, `Đang phục vụ`, `Chờ thanh toán`, `Chờ dọn`), theo quy ước 4.2; lớp giả lập của giao diện đổi theo (O-14).

| Form | Đường dẫn | Quyền | Xử lý chính |
| --- | --- | --- | --- |
| F1.1.1 Sơ đồ bàn, xếp bàn | `GET /khu-vuc`, `GET /ban?khuVuc=&soKhach=&trangThai=`, `GET /ban/{ma}`, `POST /ban/{ma}/xep` `{ soKhach, nhanDatTruoc, datBanId?, ghep: [mã] }`, `POST /ban/yeu-cau-vip` `{ soKhach, ban? }` | Đã đăng nhập; xếp: `THU_NGAN_BAN` (bàn thường), `QUAN_LY_CA` (VIP); chuyển yêu cầu VIP: `THU_NGAN_BAN` | 7.1. Bàn `Đã đặt` chỉ xếp cho đúng khách (`nhanDatTruoc`). Bàn Trống có đặt trước trong `PHUT_CANH_BAO_DAT_TRUOC` phút: vẫn xếp, trả `datCanChuyen` và `canhBao`. Ghép bàn liền kề Trống (`order_ban_ghep`). Bàn đã ngừng dùng (F1.0.3) không nhận khách ở mọi đường: xếp, ghép, bàn đích của chuyển và tách, đặt trước: 409 `F1.0.3`. Báo phục vụ có `phan_ca.khu_vuc_id` của bàn. Yêu cầu VIP (QT-BG-01): chỉ gửi thông báo cho quản lý ca đang trong ca, không xếp phòng; trả `quanLyCa: [tên]`; không có quản lý ca nào trong ca thì 409 |
| F1.1.2 Đặt bàn, danh sách chờ | `GET /dat-ban?ngay=&tuNgay=&trangThai=&loaiBan=&loai=`, `GET /dat-ban/{id}`, `POST /dat-ban`, `PATCH /dat-ban/{id}`, `POST /dat-ban/{id}/xac-nhan` `{ banId, decor? }`, `.../tu-choi`, `.../huy` `{ lyDo, benHuy }`, `.../khong-den` | `THU_NGAN_BAN`; VIP: `QUAN_LY_CA` | `sdtKhach` hiện đủ với chủ quán và người có quyền xếp loại bàn đó (phải gọi báo khách), người khác nhận số đã che (NFR-10). Số `DB-`. Khung chặn trùng [giờ hẹn, giờ hẹn + `GIO_KHUNG_DAT_TRUNG`) (trigger). Danh sách chờ: không có bàn, `loai_ban_yeu_cau = Thường`. Yêu cầu online (F1.8.4) xác nhận ở đây; VIP có gói decor thì lập luôn yêu cầu decor |
| F1.1.3 Chuyển, gộp bàn | `POST /ban/{ma}/chuyen` `{ banDich }`, `POST /ban/{ma}/gop` `{ banDich, cach: "Dồn sang" \| "Kê chung" }` | Quyền xếp loại bàn đích; giữa thường và VIP: quản lý ca | 7.5. Kiểm tra bàn đích rồi mới hủy hóa đơn tạm. Chuyển: bỏ ghép, đổi `ban_id`. Gộp: dòng order sang order đích, order nguồn đóng `Gộp bàn`, đề nghị giảm giá đang chờ của nguồn hủy. `Kê chung`: hai bàn liền kề, bàn nguồn thành `order_ban_ghep` của order đích và vẫn `Đang phục vụ`; `Dồn sang`: bàn nguồn `Chờ dọn`. Báo phục vụ hai khu và thu ngân thanh toán. Order nguồn đã thanh toán một phần thì không gộp |
| F1.1.4 Tách bàn | `POST /ban/{ma}/tach` `{ banDich, soKhach, dong: [{ dongOrderId, soLuong }] }` | Quyền xếp loại bàn đó; giữa thường và VIP: quản lý ca | Order mới `tach_tu_order_id`. Dòng chuyển một phần: dòng mới cùng món, giá, giờ gọi, trạng thái; `dong_order_tach`; chia `giu_ton`. Order cũ phải còn món |
| F1.1.5 Đặt phòng VIP, yêu cầu decor | `POST /dat-phong`, `GET/PUT /yeu-cau-decor/{id}` | `QUAN_LY_CA` | Số `DP-`, `YCD-`. Giờ phải xong = giờ hẹn − `PHUT_DECOR_XONG_TRUOC`; bắt đầu chuẩn bị = giờ phải xong − thời gian chuẩn bị của gói; khung chặn từ giờ bắt đầu chuẩn bị. Phí = giá gói + phụ kiện; cọc = `TY_LE_COC_DECOR` % phí; hạn cọc = min(bây giờ + 24 giờ, giờ bắt đầu chuẩn bị) *(đề xuất)*. Phụ kiện ngoài bảng giá giá 0, `Chờ duyệt`. Đổi yêu cầu trước giờ chuẩn bị: ghi `lich_su_doi_decor`, tính lại phí, cập nhật hạng mục chưa xong `PUT` nhận `goiDecorId` để đổi gói, kể cả sau khi cọc (QT-BG-11); trả thêm `cocDangGiu`, `cocConThieu`. |
| F1.1.6 Duyệt phụ kiện ngoài bảng giá | `GET /decor/phu-kien-cho-duyet`, `POST .../{id}/duyet` `{ gia, nguyenLieuId?, soLuongVatTu? }`, `.../tu-choi` | `CHU_QUAN` | Tính lại phí, cọc (còn Chờ cọc). Thu cọc bị chặn khi còn dòng chờ duyệt. Yêu cầu decor đã hủy: 409 |
| F1.1.7 Lịch decor | `GET /decor/lich?ngay=`, `GET /decor/viec/{id}`, `PUT /decor/viec/{id}/phan-cong`, `POST .../hoan-tat`, `.../tra-lai` | `QUAN_LY_CA` | `baoDo` khi tới giờ phải xong chưa hoàn tất. Hoàn tất cần đã báo xong, mọi hạng mục xong, có ảnh |
| F1.1.8 Thực hiện decor | `GET /decor/phuc-vu` (người phục vụ để giao việc ở F1.1.7), `GET /decor/viec-cua-toi`, `POST /decor/viec/{id}/bat-dau`, `POST /decor/hang-muc/{id}` `{ daXong }`, `POST /decor/viec/{id}/anh` (multipart `tep`), `POST .../bao-xong` | `PHUC_VU` được giao | Bắt đầu: yêu cầu `Đang làm`, gọi `lap_phieu_xuat_decor` (5.2) |
| F1.1.9 Gói decor | `GET /decor/goi`, `POST /decor/goi`, `PATCH /decor/goi/{id}` (`vatTu`, `hangMuc` thay cả danh sách) | `CHU_QUAN` | Hạng mục dùng `{chu}`, `{mau}` |
| F1.1.10 Phụ kiện | `GET /decor/phu-kien`, `POST`, `PATCH /decor/phu-kien/{id}` | `CHU_QUAN` | |

Việc quét `ban.dat_ban` (chạy mỗi vòng của bộ chạy, mục 6.8): đặt bàn thường quá giờ hẹn + `PHUT_GIU_DAT_BAN` → `Không đến`, nhả bàn; tới mốc giữ (giờ bắt đầu chuẩn bị decor, hoặc giờ hẹn − 15 phút *(đề xuất)*) bàn Trống → `Đã đặt`; yêu cầu decor quá hạn cọc → hủy (bên hủy Hệ thống); phòng VIP quá giờ hẹn + `PHUT_GIU_PHONG_VIP_CO_COC` → báo quản lý ca; decor tới giờ phải xong chưa hoàn tất → báo đỏ.

Hủy đặt phòng có cọc (QT-BG-11): `benHuy` là `Nhân viên` (quán hủy) → luôn hoàn đủ cọc, bất kể còn bao lâu, kể cả khi decor đang làm; khách hủy trước giờ hẹn ít nhất `GIO_HUY_HOAN_COC` giờ → cọc giữ nguyên, báo thu ngân lập phiếu hoàn (19.4); khách hủy muộn, khách không đến → cọc `Đã chuyển doanh thu`.

Đổi giờ hẹn phòng có decor (`PATCH /dat-ban/{id}` với `gioHen`): được tới giờ bắt đầu chuẩn bị; tính lại giờ phải xong, giờ bắt đầu, khung chặn, giữ gói, phí, cọc, ghi `lich_su_doi_decor`, báo người được giao decor. Dời khi đã qua mốc `GIO_HUY_HOAN_COC` của giờ hẹn cũ thì ghi `qua_moc_hoan_coc = 1`, khách hủy sau đó không được hoàn.

## 18. Contract API – F1.2 Gọi món, bếp và bar

Module `app/goi_mon/`.

| Form | Đường dẫn | Quyền | Xử lý chính |
| --- | --- | --- | --- |
| F1.2.1 Bàn trong khu vực | `GET /phuc-vu/ban-cua-toi`, `POST /ban/{ma}/yeu-cau-thanh-toan`, `POST /ban/{ma}/don-xong`, `POST /ban/{ma}/khach-di` `{ lyDo }`, `POST /ban/{ma}/khach-bo-ve` `{ lyDo }` | `PHUC_VU` (quản lý ca xem mọi khu) | Bàn của khu trong ca, số dòng QR chờ xác nhận, món chờ bưng, khách gọi thanh toán, thông báo chưa đọc. Yêu cầu thanh toán: bàn → `Chờ thanh toán`, báo thu ngân thanh toán. Dọn xong: `Chờ dọn` → `Trống`, báo thu ngân phụ trách bàn nếu có nhóm chờ hợp số chỗ. `khach-di`: order không còn món phải tính tiền thì đóng `Khách đi, chưa gọi món`. `khach-bo-ve`: lập `phieu_khach_bo_ve` chờ quản lý ca duyệt, thu ngân cũng báo được (QT-HD-12) |
| F1.2.2 Order của bàn | `GET /goi-mon/thuc-don`, `GET /ban/{ma}/order`, `GET /order/{id}`, `POST /order/{id}/gui-mon` `{ dong: [{ monId, soLuong, ghiChu }] }`, `POST /order/dong/{id}/huy`, `.../de-nghi-huy`, `.../khach-tra-mon` `{ soLuong, lyDo, cachXuLy }`, `.../tra-lai`, `.../xac-nhan-qr`, `.../tu-choi-qr`, `.../da-phuc-vu` | `PHUC_VU` đúng khu | 7.2: giá hiện hành, định mức đã duyệt; nhu cầu theo nguyên liệu cộng dồn trong lần gửi; thiếu thì chặn dòng (`nhat_ky_goi_bi_chan`, trả `soPhanConLai`); đủ thì `dong_order` `Chờ làm`, hạn ra món = giờ gọi + thời gian chuẩn, `giu_ton`. Sau đó `ton_kho.sau_khi_doi_ton` (tạm ngưng món hết tồn). Gửi thêm khi đã có hóa đơn tạm: hủy hóa đơn tạm, bàn về `Đang phục vụ`. Hủy dòng `Chờ làm`: `huy_mon` Trước chế biến, trả giữ tồn. Dòng đã làm: đề nghị hủy chờ duyệt. Dòng `Đã phục vụ`: khách trả món, `cachXuLy` là `Làm lại` hoặc `Bỏ khỏi hóa đơn` (QT-BG-14). Mọi lần hủy đều báo trạm bếp hoặc bar. Trả lại: chỉ đồ uống bán theo chai, lon đã ra, trả giữ tồn, không ghi sổ cái (7.4) |
| F1.2.3 Duyệt hủy món | `GET /huy-mon/cho-duyet`, `POST /huy-mon/{id}/duyet`, `.../tu-choi`, `GET /khach-bo-ve/cho-duyet`, `POST /khach-bo-ve/{id}/duyet`, `.../tu-choi` | `QUAN_LY_CA`, không tự duyệt | 7.3: hủy một phần thì tách dòng trước; `huy_mon` Đã duyệt; dòng `Hủy sau chế biến`; `giu_ton.luong_da_xuat`; sổ cái `Xuất hao hụt` theo lô hết hạn trước; ghi `gia_tri_hao_hut`. Báo bếp dừng hẳn hoặc làm tiếp; khách trả món chọn `Làm lại` thì thêm dòng mới cùng món, cùng giá. Khách bỏ về: món chưa làm trả tồn giữ, món đã làm xuất hao hụt, order đóng, bàn `Chờ dọn` |
| F1.2.4 Màn bếp và bar | `GET /bep/phieu?tram=`, `POST /bep/dong/{id}/bat-dau`, `.../xong`, `POST /bep/mon/{id}/bao-het`, `.../mo-ban-lai` | `MAY_BEP`, `MAY_BAR`, `BEP_BAR` | Trạm theo máy: Bếp gồm `Bếp`, `Bếp nướng`; Bar gồm `Bar`. Không trả giá; kèm `mon` (món của trạm và trạng thái bán) cho khối Báo hết món. Màu: vàng khi đã qua `TY_LE_CANH_BAO_VANG` % thời gian chuẩn, đỏ khi quá hạn (QT-BG-09). Xong: báo phục vụ khu. Bếp chỉ mở bán lại món do bếp báo hết. Báo hết: gửi phục vụ từng khu danh sách bàn đang chờ món đó. Dòng có đề nghị hủy chờ duyệt hiện tạm dừng |
| F1.2.5 Theo dõi ra món | `GET /ra-mon/theo-doi` | `QUAN_LY_CA` | Dòng đỏ, vàng; dòng QR chờ quá `PHUT_CHO_XAC_NHAN_QR`; món tạm ngưng vì hết tồn kèm số lần bị chặn trong ngày |

Việc quét `goi_mon.bao_tre`: báo quản lý ca dòng quá hạn ra món và dòng QR chờ lâu, mỗi dòng một lần mỗi ngày.

## 19. Contract API – F1.5 Hóa đơn và thanh toán

Module `app/hoa_don/`.

### 19.1. Lập hóa đơn tạm (F1.5.1, F1.5.2)

`POST /order/{id}/hoa-don` `{ maThanhVien?, sdt?, voucherId?, tach?: [[{ dongOrderId, soLuong }]], hoaDonId?, khachCuaHoaDonId? }` (`THU_NGAN_TT` hoặc `DONG_QUAN:Thanh toán bàn cuối`) → danh sách hóa đơn `Tạm`. `hoaDonId`: chỉ gắn hoặc bỏ khách của một hóa đơn tách, không lập lại. `khachCuaHoaDonId`: lập lại và giữ khách của hóa đơn đó. Khi tách phải chia hết món; số tiền giảm tính trên cả order rồi phân bổ, phần lẻ dồn hóa đơn cuối. Voucher không được áp thì trả `lyDoKhongApVoucher`.

1. Còn dòng QR chờ xác nhận: 409. Hủy hóa đơn tạm cũ (voucher về ví).
2. Không gửi `tach`: một hóa đơn gồm mọi phần còn phải tính (trừ phần đã nằm trên hóa đơn đã thanh toán). Có `tach`: mỗi phần tử là một hóa đơn; tổng chia không vượt phần còn phải tính (QT-HD-10).
3. Chương trình: đang dùng, trong hiệu lực, đúng giờ, đúng thứ (`2`…`8`), `hoa_don_toi_thieu` xét trên tạm tính cả order; giảm trên các dòng thuộc phạm vi, trần `giam_toi_da`. Lấy chương trình giảm nhiều nhất.
4. Voucher (chỉ hóa đơn tách đầu tiên): khách gắn bằng QR, đúng chủ, còn hạn, đủ `hoa_don_toi_thieu`, phạm vi `Tất cả` / `Món ăn` / `Đồ uống` theo loại nhóm món. Voucher lợi hơn chương trình thì dùng voucher (`Đang dùng`), không thì dùng chương trình, voucher ở lại ví (QT-KQ-06). Có giảm ngoài chương trình đã duyệt thì không dùng voucher.
5. Giảm ngoài chương trình đã duyệt của order (chưa dùng ở hóa đơn đã thanh toán) chia cho các hóa đơn theo tạm tính.
6. Phụ thu tính trên số tiền sau giảm: phòng riêng (khu có `phu_thu_khu_vuc`), ngày lễ (`ngay_le`).
7. Phí decor và trừ cọc (cọc `Đang giữ`) vào hóa đơn tách đầu tiên của order có đặt phòng kèm decor.
8. Làm tròn `DON_VI_LAM_TRON`. Phân bổ giảm, phụ thu xuống `dong_hoa_don` theo giá trị dòng, phần lẻ dồn dòng cuối.

`GET /thu-ngan/ban-cho-thanh-toan`: order đang mở, hóa đơn tạm và đề nghị giảm giá gần nhất (`deNghiGiam`). `GET /hoa-don/{id}/uu-dai`: chương trình hợp lệ và voucher dùng được. `GET /khach-hang/tra-cuu?maThanhVien=|sdt=`: thu ngân xem hạng, điểm, voucher. `POST /khach-hang/tao-nhanh` `{ sdt }`: tài khoản `Chưa kích hoạt`. `POST /hoa-don/{id}/in`: tăng số lần in, trả nội dung in (tạm tính, thanh toán, bản in lại) và QR chuyển khoản. `POST /hoa-don/{id}/huy` `{ lyDo }`.

### 19.2. Thanh toán (F1.5.3)

`POST /hoa-don/{id}/thanh-toan` `{ phienBan, khoan: [{ phuongThucTtId | ma, soTien, tienKhachDua?, maGiaoDich? }] }` (`THU_NGAN_TT`, `DONG_QUAN:Thanh toán bàn cuối`). Mỗi khoản gửi đúng một trong hai `phuongThucTtId`, `ma`.

- Tổng khoản phải bằng tổng phải trả; tổng bằng 0 thì `khoan` để rỗng. Chuyển khoản, thẻ phải có `maGiaoDich`; trùng mã với hóa đơn khác thì trả `canhBao`. Ca đã chốt hoặc báo cáo ngày đã chốt thì không thu, chi được. Tiền mặt thiếu `tienKhachDua` thì lấy bằng số tiền.
- 7.7: ghi khoản, rồi `UPDATE ... WHERE trang_thai = 'Tạm' AND phien_ban = ?` (đổi ở máy khác: 409 `NFR-05`), ghi giờ, ca thu tiền, ngày kinh doanh, `diem_cong` = ⌊(tổng phải trả − phí decor + trừ cọc) ÷ `so_tien_moi_diem`⌋ khi có khách, theo chính sách điểm áp dụng cho ngày kinh doanh (00:20 vẫn thuộc ngày trước). Trigger xuất kho, tích điểm, dùng voucher, trừ cọc, đóng order, đưa bàn về `Chờ dọn`.
- Ca thu tiền: ca đang hiệu lực; người trong danh sách đóng quán thì ca cuối của họ trong ngày.
- Sau đó `ton_kho.sau_khi_doi_ton`. Thanh toán bàn cuối của ngày qua danh sách đóng quán thì đánh dấu việc xong.
- Trả hóa đơn kèm `orderDaDong`, tiền thừa từng khoản.

### 19.3. Giảm giá ngoài chương trình, tra cứu, hoàn tiền (F1.5.4–F1.5.6)

| Form | Đường dẫn | Xử lý chính |
| --- | --- | --- |
| F1.5.4 | `POST /order/{id}/de-nghi-giam-gia` `{ loaiGiam, mucGiam, nhomLyDo, lyDoChiTiet }`; `GET /giam-gia?trangThai=`; `POST /giam-gia/{id}/duyet`, `.../tu-choi` | Số tiền = % × tạm tính order (làm tròn) hoặc số tiền; trên `NGUONG_GIAM_GIA_QLC` % thì cấp chủ quán. Mỗi order một đề nghị chờ hoặc đã duyệt. Duyệt: hủy hóa đơn tạm để lập lại. Không tự duyệt |
| F1.5.5 | `GET /hoa-don?so=&ban=&ngayKd=&phanCaId=&trangThai=`, `GET /hoa-don/{id}`, `POST /hoa-don/{id}/in` | In lại ghi nhật ký |
| F1.5.6 | `POST /hoa-don/{id}/hoan-tien` `{ phuongThucTtId, lyDo, dong: [{ dongHoaDonId, soLuong, soTien?, daPhucVu? }] }`; `GET /hoan-tien`; `POST /hoan-tien/{id}/duyet`, `.../tu-choi`, `.../chi` `{ maGiaoDich? }` | Số tiền mặc định = phần khách đã trả của dòng (thành tiền − giảm phân bổ + phụ thu phân bổ) theo tỷ lệ số lượng. Món chưa phục vụ thì hoàn nhập kho. Cấp duyệt: quản lý ca trong ngày kinh doanh của hóa đơn, chủ quán nếu đã qua. `diem_tru` = min(⌊tiền hoàn ÷ `so_tien_moi_diem`⌋, điểm đã cộng, điểm hiện có), lúc duyệt giới hạn lại theo điểm hiện có (QT-KQ-03); `so_tien_moi_diem` lấy theo ngày kinh doanh của hóa đơn, tức mức đã dùng để cộng. Từ chối bắt buộc `lyDo`. Món đã ghi giờ phục vụ thì bỏ qua `daPhucVu: false`, không hoàn nhập kho. Báo cáo của ngày kinh doanh trên phiếu đã chốt thì không lập, không duyệt được, vẫn từ chối được; lập phiếu mới ở ngày sau (QT-BC-04). Duyệt: sổ cái `Hoàn nhập` vào đúng lô đã xuất, sổ điểm `Trừ do hoàn tiền`. Số tiền mặc định làm tròn `DON_VI_LAM_TRON`. **Duyệt trước, chi sau:** duyệt xong phiếu ở `choChi`; thu ngân thanh toán gọi `/chi`, phương thức bắt buộc mã thì phải có `maGiaoDich`; tiền trừ vào ca của người chi, ca đã chốt thì không chi được (trigger). Phiếu đã duyệt chưa chi chỉ cảnh báo khi chốt báo cáo ngày. Trả `maGiaoDich`, `lyDoTuChoi`. |

### 19.4. Cọc decor, chốt ca (F1.5.7–F1.5.9)

| Form | Đường dẫn | Xử lý chính |
| --- | --- | --- |
| F1.5.7 Thu cọc | `GET /coc/cho-thu`, `POST /yeu-cau-decor/{id}/thu-coc` `{ phuongThucTtId, maGiaoDich? }` | Chặn khi quá hạn cọc hoặc còn phụ kiện chờ duyệt. Phiếu `TC-` `Đang giữ`, yêu cầu → `Đã xác nhận`, tạo việc decor và hạng mục, kiểm tồn vật tư báo thủ kho Đổi gói sau khi cọc thì thu phần còn thiếu, không xét hạn cọc lần đầu. |
| F1.5.8 Hoàn cọc | `GET /hoan-coc`, `POST /phieu-thu-coc/{id}/hoan-coc`, `POST /hoan-coc/{id}/duyet`, `.../tu-choi` `{ lyDo }`, `.../chi` `{ maGiaoDich? }` | Quán hủy thì luôn hoàn; khách hủy thì trigger kiểm mốc 24 giờ. Hoàn đúng phương thức khách đã cọc, hạn 3 ngày từ lúc hủy; chuyển khoản phải có mã giao dịch khi chi. Duyệt: quản lý ca. Chi: thu ngân thanh toán, ghi ca; phiếu thu → `Đã hoàn`. Từ chối: bắt buộc `lyDo`, phiếu trả về kèm `lyDoTuChoi`, cọc vẫn `Đang giữ`; `POST /phieu-thu-coc/{id}/hoan-coc` lần nữa thì gửi lại chính phiếu đó |
| F1.5.9 Chốt ca | `GET /tien-dau-ca?ngayKd=`, `PUT /tien-dau-ca/{phanCaId}` `{ soTien }`, `POST /tien-dau-ca/{phanCaId}/xac-nhan` `{ soTien }`, `GET /chot-ca/xem-truoc`, `POST /chot-ca` `{ soThucTe: { mã: số }, lyDoChenhLech? }`, `GET /chot-ca?ngayKd=`, `GET /chot-ca/{id}`, `POST /chot-ca/{id}/nhan`, `.../tra-lai`, `PUT /chot-ca/{id}` | Tiền đầu ca: quản lý ca giao, thu ngân của ca xác nhận đúng số đó, sau đó khóa; chưa giao hoặc chưa xác nhận thì không chốt được (trừ thu ngân chỉ giữ vai Phụ trách bàn). Thu ngân chốt được đến `PHUT_CHOT_CA_SAU_GIO` phút sau giờ kết thúc ca. 7.14: theo phương thức của ca: thu hóa đơn, hoàn tiền đã chi, thu cọc, hoàn cọc đã chi; tiền mặt cộng tiền đầu ca. Phương thức có phát sinh mà không gửi số thực tế thì báo lỗi. Tiền mặt lệch phải có lý do; lệch trên `NGUONG_CHOT_CA` báo chủ quán. Quản lý ca, chủ quán hoặc người có việc `Duyệt và chốt báo cáo` trong danh sách đóng quán nhận (đánh dấu việc `Chốt ca` của danh sách đóng quán) hoặc trả lại; thu ngân sửa số rồi gửi lại (dòng chốt ca không xóa, chỉ sửa) |

### 19.5. Danh mục (F1.5.10, F1.5.11)

`GET/POST /chuong-trinh-giam-gia`, `PATCH /chuong-trinh-giam-gia/{id}` (`nhomMonIds`, `monIds` theo phạm vi; chương trình đã áp vào hóa đơn không đổi phạm vi). `GET/POST /phu-thu`, `PATCH /phu-thu/{id}` (`khuVucIds` chỉ khu phòng riêng), `PUT /ngay-le`, `DELETE /ngay-le/{ngay}`. Ghi: `CHU_QUAN`.

## 20. Contract API – F1.8 Khách hàng thân thiết

Module `app/khach_hang/`. App khách dùng tiền tố `/app-khach`, token loại `kh` (16.1); đặt bàn online và gọi món QR không bắt buộc đăng nhập.

| Form | Đường dẫn | Xử lý chính |
| --- | --- | --- |
| F1.8.1 Đăng ký, đăng nhập | `POST /app-khach/otp` `{ sdt, mucDich, datBanId? }` (`mucDich`: `Đăng ký`, `Quên mật khẩu`, `Hủy đặt bàn`, `Tra cứu đặt bàn`), `POST /app-khach/dang-ky`, `POST /app-khach/dang-nhap`, `POST /app-khach/quen-mat-khau`, `DELETE /app-khach/toi` `{ matKhau }` | OTP 6 số, sống 5 phút, tối đa 5 lần thử, 3 mã mỗi 10 phút; lưu bản băm. Chưa có cổng SMS: `HIEN_MA_OTP=1` trả `maThu` để demo. Số điện thoại của tài khoản thu ngân tạo nhanh: đăng ký là kích hoạt, giữ điểm. Đồng ý điều khoản bắt buộc (NFR-10). Xóa tài khoản: phải nhập đúng mật khẩu và không còn hóa đơn chờ thanh toán; xóa thông tin cá nhân, hủy điểm còn lại, voucher còn hạn hết hiệu lực |
| F1.8.2 Tài khoản của tôi | `GET /app-khach/toi`, `GET /app-khach/thong-bao` | Hạng, chi tiêu 12 tháng (QT-KQ-04: tổng phải trả − phí decor + trừ cọc − tiền hoàn đã duyệt), mức còn thiếu lên hạng, điểm, sổ điểm, hóa đơn, mã QR (mã thành viên kèm chữ ký của máy chủ, chỉ API `/app-khach` trả `maQr`). Thu ngân gõ tay mã thành viên thì như gắn bằng số điện thoại: chỉ tích điểm, không dùng voucher (QT-KQ-02) |
| F1.8.3 Ví voucher, đổi điểm | `GET /app-khach/voucher`, `POST /app-khach/doi-diem/{mauId}` | Đổi điểm: voucher nguồn `Đổi điểm`, sổ điểm `Đổi voucher`, trừ `diem_con_lai` theo hạn gần nhất trước |
| F1.8.4 Đặt bàn online | `GET /app-khach/khu-vuc`, `POST /app-khach/dat-ban`, `GET /app-khach/dat-ban`, `POST /app-khach/dat-ban/tra-cuu` `{ sdt, maOtp }`, `POST /app-khach/dat-ban/{id}/huy` | `tenKhach` tối đa 100 ký tự, `ghiChu` tối đa 300. Trước ít nhất `PHUT_DAT_ONLINE_TOI_THIEU` phút; `Chờ xác nhận`, kênh `Web`; báo thu ngân phụ trách bàn hoặc quản lý ca (VIP). Không đăng nhập thì tra cứu bằng số điện thoại kèm OTP `Tra cứu đặt bàn` (S9, NFR-10; mã dùng lại được tới khi hết hạn 5 phút để xem lại sau khi hủy, chỉ cho đúng số đó; trả đặt bàn từ 24 giờ trước trở đi, không trả tên và ghi chú) và hủy bằng OTP `Hủy đặt bàn` |
| F1.8.5 Gọi món QR, trang thực đơn | `GET /app-khach/thuc-don` (công khai: ảnh, mô tả, `thoiGianPhut`, `laTrungBinh`, còn hay hết, danh sách bán chạy; không trả số phần còn). `thoiGianPhut` là trung bình các lượt ra món 30 ngày gần nhất (`v_thoi_gian_ra_mon`); món có dưới 5 lượt thì lấy thời gian chuẩn và `laTrungBinh = false`. Trang chi tiết món `/thuc-don/{id}` và hộp chi tiết món trên F1.8.5 dùng chung dữ liệu này, `GET /app-khach/ban/{maQr}`, `POST .../goi-mon` `{ soOrder?, dong }`, `POST .../dong/{id}/huy`, `POST .../goi-thanh-toan`, `.../huy-goi-thanh-toan` | 7.13: bàn phải đang có order mở và không `Chờ thanh toán`; `soOrder` khác order hiện tại (trang của lượt khách trước) thì từ chối; dòng `Chờ xác nhận`, nguồn QR, giữ tồn, báo phục vụ khu. Khách tự hủy dòng còn chờ xác nhận. Gọi thanh toán là thông báo `Khách gọi thanh toán`; hủy yêu cầu đánh dấu `da_huy` |
| F1.8.6 Hồ sơ khách | `GET /khach-hang?tuKhoa=&hangId=&lauChuaQuayLaiNgay=&trangThai=`, `GET /khach-hang/{id}`, `POST /khach-hang/{id}/khoa`, `.../mo-khoa` | Xem: chủ quán, quản lý ca (số điện thoại che một phần, NFR-10). Khóa: chủ quán |
| F1.8.7 Chính sách điểm | `GET /hang-thanh-vien`, `GET/POST /chinh-sach-diem`, `PATCH /chinh-sach-diem/{id}`, `POST /chinh-sach-diem/{id}/ban-hanh` | Nháp kèm ngưỡng (ghi một lần, ngưỡng không xóa); ban hành từ hôm nay trở đi, bản đã ban hành không sửa |
| F1.8.8 Mẫu voucher | `GET/POST /mau-voucher`, `PATCH /mau-voucher/{id}` | `phamVi`: `Tất cả`, `Món ăn`, `Đồ uống` hoặc tên một nhóm món; tên lạ trả 422. |
| F1.8.9 Đợt phát | `GET/POST /dot-phat`, `PATCH /dot-phat/{id}`, `POST /dot-phat/{id}/phat` | Nháp hiện `khachDuKien` theo hạng từ, chi tiêu từ, không ghé từ (`dkKhongGheTu` là ngày). Phát: voucher mang hạn của đợt, thông báo trên app. Thân `{ khachIds? }`: có thì phát đúng danh sách chủ quán chọn đích danh (khách không `Hoạt động` bị bỏ qua và nêu ở `boQua`), không thì phát cho mọi khách thỏa điều kiện. Nháp chỉ lưu điều kiện lọc, không lưu danh sách chọn tay |
| F1.8.10 Báo cáo | `GET /khach-hang/bao-cao?tuNgay=&denNgay=&khongGheNgay=` | Thành viên theo hạng, điểm phát và tiêu, voucher phát và dùng, giá trị giảm, doanh thu thành viên, khách quen lâu chưa quay lại |

Việc tự động: `khach_hang.het_han` (06:00 hằng ngày: điểm quá hạn → dòng `Hết hạn`, voucher quá hạn → `Hết hạn`), `khach_hang.xet_hang` (06:00 ngày 1 hằng tháng: chi tiêu 12 tháng, `lich_su_hang`, đổi hạng theo `v_nguong_hang_hien_hanh`, voucher lên hạng, voucher sinh nhật).

## 21. Ca thử phần Người 1 và F1.0

| File | Nội dung chính |
| --- | --- |
| `tests/test_quan_tri.py` | Đăng nhập thật, đổi mật khẩu làm token cũ hết hiệu lực, mở máy với thiết bị lạ, nhận máy bằng PIN, tài khoản và vai trò, bàn và mã QR, ca đã có lịch không đổi giờ, tham số |
| `tests/test_ban.py` | Xếp bàn theo vai thu ngân, ghép, chuyển; đặt bàn trùng khung, giữ bàn và nhả bàn theo giờ; đặt phòng VIP, duyệt phụ kiện, hủy quá hạn cọc |
| `tests/test_goi_mon.py` | Giữ tồn, chặn món hết tồn (63 chai còn lại), bếp bar theo trạm, trả lại đồ uống, màu vàng đỏ, hủy sau chế biến một phần sinh `Xuất hao hụt` |
| `tests/test_hoa_don.py` | KM-11 5% món ăn (46.000 trên 1.100.000), tích 105 điểm, xuất kho theo định mức; voucher QR 50.000 lợi hơn; tách hai hóa đơn; giảm ngoài chương trình 110.000; hoàn 1 chai bia 16.200 và hoàn nhập kho; tách bàn; thu cọc, việc decor đến hoàn tất, hóa đơn phí decor trừ cọc và phụ thu phòng riêng; chốt ca trả lại rồi nhận |
| `tests/test_khach_hang.py` | Tạo nhanh rồi tự kích hoạt giữ điểm, đổi điểm; đặt bàn online, xác nhận, hủy bằng OTP; gọi món QR, khách hủy dòng, gọi thanh toán; chính sách, đợt phát, báo cáo, xét hạng, hết hạn voucher; phát voucher đích danh, tra cứu đặt bàn, che số điện thoại, đồng hồ chạy tiếp sau khi bật lại |
