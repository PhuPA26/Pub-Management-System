# Báo cáo kiểm toán cơ sở dữ liệu, chuẩn BCNF và đồng bộ BFD – UI – Database

Hệ thống thông tin quản lý quán nhậu Sông Quê. Ngày kiểm toán: 12/12/2026. Nhánh `docs/giao-dien-he-thong`, commit `ff0a709`.

> **Đã có bản thay thế phần CSDL:** [bao-cao-kiem-toan-csdl-sqlite.md](bao-cao-kiem-toan-csdl-sqlite.md). Báo cáo này chưa xét nhánh `database` (SQLite), nên KT-01 bị đánh giá sai. Kết luận mới của từng mã KT-01 … KT-32 nằm ở Phần 7.2 của bản thay thế.

Báo cáo đi theo 3 giai đoạn của yêu cầu kiểm toán. Mọi lỗi dùng mã `KT-nn`, nằm trong **một danh sách lỗi duy nhất** ở Phần 7. Mã `CN-`, `DL-`, `UI-`, `VB-` là mã của [báo cáo kiểm tra giao diện trước](bao-cao-kiem-tra-giao-dien.md); báo cáo này chỉ dẫn lại các mã đó, không đặt lỗi trùng.

**Kết luận ngắn**

- Dự án **chưa có hệ quản trị cơ sở dữ liệu, schema, SQL, migration hay backend**. Tầng dữ liệu đang có là dữ liệu giả lập trong bộ nhớ trình duyệt (`frontend/src/api/mock/db.js`) với 2 "bảng" (`khuVuc`, `ban`) và 6 endpoint.
- **Database không đạt BCNF.** Hai cấu trúc đang chạy (`ban` và hằng số tài khoản `ROLES`) không đạt cả 1NF. Ở mức thiết kế (README §8.5), có 4 quan hệ vi phạm BCNF chứng minh được và phần lớn quan hệ còn lại **chưa đủ căn cứ** vì chưa có danh sách thuộc tính.
- **Không có chức năng nào đồng bộ hoàn toàn BFD – UI – Database.** 2/78 lá đồng bộ một phần (F1.0.1, F1.1.1). 76/78 lá chỉ có giao diện.
- 32 lỗi: 2 Critical, 9 High, 14 Medium, 7 Low.

---

## Phạm vi, căn cứ và giới hạn

**Căn cứ**

- `docs/survey/bfd-phan-ra-chuc-nang.md`: 78 lá, bảng tài khoản (§3), xử lý tự động (§4), use case (§5.2).
- `docs/survey/README.md` §6 (trạng thái), §8.2–§8.5 (use case, quy tắc liên phân hệ, thực thể và quan hệ n–n), §10 (NFR).
- `docs/survey/01`–`05-*.md`: mục "Dữ liệu đầu vào", "Dữ liệu đầu ra" và bảng quy tắc `QT-*`. Đây là căn cứ duy nhất để xác định phụ thuộc hàm.
- `docs/survey/forms/mau-01`…`mau-06`.
- Toàn bộ `frontend/src`: `api/` (client, services, useApi, mock), `data/bfd.js`, `shell/session.js`, 78 màn `screens/F1-x-y.jsx`.

**Cách làm**

1. Đọc toàn bộ lớp dữ liệu (`api/`, `data/bfd.js`, `shell/session.js`) và màn dùng API (F1.0.1, F1.1.1).
2. Quét tự động 78 màn: số lần gọi API, số `useState`, số nút và số nút không có `onClick` (script ở Phụ lục A).
3. Chạy `npm run build`: đạt.
4. Chạy ứng dụng (`npm run dev`) và gọi trực tiếp máy chủ giả lập trong trình duyệt bằng 17 ca thử (Phụ lục B). Dữ liệu giả lập nằm trong bộ nhớ, tải lại trang là về ban đầu, nên thử nghiệm không làm hỏng dữ liệu nào.
5. Mở F1.1.1 bằng tài khoản quản lý ca để xác minh lỗi hiển thị do dữ liệu (KT-14). Console không có lỗi.

**Giới hạn**

- **Không có DBMS.** Các mục 1.1 (schema thực tế), 1.4 (`PRAGMA foreign_keys`, ON DELETE/UPDATE), 1.5 (kiểu dữ liệu SQL), 1.7 (commit/rollback), 1.8 (SQL, index, injection) không có đối tượng để kiểm. Mỗi mục được ghi rõ ở Phần 2 và Phần 8, không đánh "đạt".
- Phân tích BCNF làm trên hai lớp: (a) cấu trúc dữ liệu đang chạy trong mock; (b) lược đồ khái niệm trong tài liệu khảo sát. Lớp (b) chỉ kết luận được khi tài liệu nêu thuộc tính và quy tắc.
- **Không có hai ảnh giao diện tham chiếu.** Yêu cầu có nhắc tới hai ảnh nhưng không kèm ảnh nào, nên phần 3.3 không đối chiếu được với ảnh.
- Phần UI/UX (3.3) đã được kiểm kỹ ở báo cáo trước: 146 lỗi, quét tràn ngang 78 màn ở 768 px và 375 px. Lần này chỉ kiểm lại các điểm UI sinh ra từ dữ liệu.
- Không sửa mã, dữ liệu hay tài liệu nghiệp vụ. Chỉ thêm file báo cáo này.

---

## Master Checklist

Ký hiệu:

- ✔ đã kiểm, có bằng chứng.
- ✔R đã kiểm bằng cách chạy thực tế.
- ✗ đã kiểm, không đạt.
- N/A không có đối tượng để kiểm (ghi lý do).
- ? chưa đủ căn cứ.

| ID | Hạng mục | GĐ1 | GĐ2 | GĐ3 | Kết quả |
|---|---|---|---|---|---|
| MC-01 | Xác định DBMS, schema, migration, script khởi tạo | ✔ | ✔ | ✔ | Không có (KT-01) |
| MC-02 | Hồ sơ bảng `khuVuc` (mock) | ✔ | ✔ | ✔ | BCNF đạt; thiếu cột so với F1.0.3 (KT-26) |
| MC-03 | Hồ sơ bảng `ban` (mock) | ✔R | ✔R | ✔R | ✗ 1NF, ✗ BCNF (KT-03, 04, 08, 10, 14, 15) |
| MC-04 | Hồ sơ `DAT_CAN_CHUYEN` (mảng trong bộ nhớ) | ✔R | ✔R | ✔ | Chỉ ghi, không đọc (KT-04) |
| MC-05 | Hồ sơ `ROLES`, `PERSONAS` (`data/bfd.js`) | ✔ | ✔ | ✔ | ✗ 1NF, khóa theo vai trò (KT-12, 16) |
| MC-06 | Hồ sơ phiên `localStorage` (`sq-token`, `sq-role`, `sq-duty-*`, `sq-member`) | ✔ | ✔ | ✔ | Không phải dữ liệu nghiệp vụ |
| MC-07 | Primary key, candidate key của bảng đang chạy | ✔ | – | ✔ | Không có ràng buộc khóa nào được thực thi |
| MC-08 | Foreign key, quan hệ của bảng đang chạy (5 quan hệ ngầm) | ✔R | – | ✔ | Không mồ côi; không có ràng buộc thực thi |
| MC-09 | Kiểu dữ liệu, NOT NULL, CHECK, DEFAULT | ✔R | – | ✔ | ✗ (KT-09, 15) |
| MC-10 | Toàn vẹn khi INSERT/UPDATE/DELETE | ✔R | ✔R | ✔ | ✗ (KT-04, 09, 10) |
| MC-11 | Transaction nhiều bảng (NFR-04) | ✔ | ✔ | ✔ | Không có cài đặt (KT-02); `xepBan` nguyên tử trong bộ nhớ ✔R |
| MC-12 | SQL, index, injection, N+1 | N/A | – | N/A | Không có SQL |
| MC-13 | Lược đồ khái niệm README §8.5: 48 thực thể, 13 quan hệ n–n | ✔ | ✔ | ✔ | Thiếu thực thể cho 26 lá (KT-17) |
| MC-14 | BCNF: 6 cấu trúc mock | ✔ | ✔ | ✔ | 2 vi phạm, 2 đạt, 2 không phải dữ liệu nghiệp vụ |
| MC-15 | BCNF: 13 quan hệ n–n có thuộc tính (§8.5) | ✔ | ✔ | ✔ | 4 vi phạm, 1 vi phạm có điều kiện, 6 đạt, 2 chưa đủ căn cứ |
| MC-16 | BCNF: các thực thể còn lại (§8.5, NV §4–5) | ✔ | ✔ | ✔ | 3 vi phạm có điều kiện (Hóa đơn, Phiếu chốt ca, Tài khoản khách), 36 chưa đủ căn cứ |
| MC-17 | Lossless join, dependency preservation của phân rã đề xuất | ✔ | – | ✔ | Đạt với cả 6 phân rã |
| MC-18 | Truy vết 78 lá BFD → UI → xử lý → dữ liệu | – | ✔ | ✔ | 2 một phần, 76 không đồng bộ |
| MC-19 | Truy vết ngược bảng/cột → màn → lá | – | ✔ | ✔ | Có cột không có căn cứ hoặc sai chỗ (KT-03, 14) |
| MC-20 | Truy vết màn → cột (trường nhập, hiển thị, nút) | – | ✔ | ✔ | 182/277 nút không có xử lý (KT-27) |
| MC-21 | Đồng bộ trạng thái giữa các màn | – | ✔ | ✔R | ✗ (KT-28) |
| MC-22 | Luồng thực tế: xếp bàn, ghép, đặt trước, đăng nhập | – | ✔R | ✔R | ✗ một phần |
| MC-23 | UI/UX toàn bộ | – | – | ✔ | Theo báo cáo trước; thêm KT-14, 29 |
| MC-24 | Kiểm lại các kết luận "đạt" | – | – | ✔ | Đã sửa 1 kết luận (Phần 3.6) |

---

# GIAI ĐOẠN 1 – KIỂM TOÁN DATABASE VÀ CHUẨN HÓA BCNF

## 1.1. Khảo sát toàn bộ database

### Hệ quản trị cơ sở dữ liệu

**Không có.** Bằng chứng:

- Repo không có file `.sql`, migration, ORM hay backend. Grep `CREATE TABLE|sqlite|mysql|postgres|sql server|primary key` chỉ khớp trong `package-lock.json` và `CLAUDE.md`.
- `CLAUDE.md`: "The only code is `frontend/` … an API layer in `frontend/src/api/` that serves mock data until a backend exists."
- `api/client.js:13`: mặc định `USE_MOCK = true`, mọi yêu cầu chuyển sang `mockRequest`.
- `api/mock/db.js:1-2`: "Thay bằng bảng trong cơ sở dữ liệu khi có backend".

### Các nơi lưu dữ liệu đang có

| # | Cấu trúc | Vị trí | Bản chất | Bền vững |
|---|---|---|---|---|
| S1 | `khuVuc` | `api/mock/db.js:5` | Mảng 3 bản ghi | Không, mất khi tải lại |
| S2 | `ban` | `api/mock/db.js:16` | Mảng 30 bản ghi, có mảng lồng và đối tượng lồng | Không |
| S3 | `DAT_CAN_CHUYEN` | `api/mock/index.js:12` | Mảng rỗng, được thêm khi xếp vãng lai vào bàn có đặt trước | Không |
| S4 | `ROLES` | `data/bfd.js:188` | Hằng số 10 tài khoản: quyền, người trực, thông báo | Mã nguồn |
| S5 | `PERSONAS` | `data/bfd.js:10` | Hằng số 14 người dùng mẫu | Mã nguồn |
| S6 | Phiên | `localStorage`: `sq-token`, `sq-role`, `sq-duty-<role>`, `sq-member` (`shell/session.js`, `api/client.js:14`) | Khóa – giá trị | Trình duyệt |

`BFD`, `BRANCHES`, `GROUPS`, `PARENT`, `DEVICES` trong `data/bfd.js` là siêu dữ liệu menu, không phải dữ liệu nghiệp vụ, nên không xét BCNF.

Dữ liệu của 76 màn còn lại được **viết thẳng trong JSX**. Chúng không phải bảng, nhưng được dùng ở Giai đoạn 2 để phát hiện dữ liệu trùng lặp giữa các màn.

### Endpoint (thay cho truy vấn)

| Endpoint | Đọc/ghi | Bảng | Màn |
|---|---|---|---|
| `POST /auth/dang-nhap` | Đọc | S4 | F1.0.1 |
| `POST /auth/may` | Đọc | S4 | F1.0.1 |
| `POST /auth/doi-mat-khau` | Không đọc, không ghi | – | F1.0.1 |
| `GET /khu-vuc` | Đọc | S1, S2 | F1.1.1 |
| `GET /ban?khuVuc=` | Đọc | S2 | F1.1.1 |
| `POST /ban/:ma/xep` | Ghi | S2, S3 | F1.1.1 |

### Hồ sơ từng bảng

**S1 `khuVuc`**

| Thuộc tính | Kiểu (JS) | Rỗng | Ghi chú |
|---|---|---|---|
| `ma` | string | Không | `T1`, `SAN`, `VIP` |
| `ten` | string | Không | `Tầng 1`, `Sân`, `Phòng VIP` |
| `loai` | string | Không | `thuong` \| `vip`; không có kiểm tra miền |

- `soBan`, `soBanTrong` chỉ tính khi đọc (`mock/index.js:29`), không lưu. Đây là cách đúng.
- Mục đích: danh mục khu vực, quyết định ai được xếp bàn (QT-BG-01).
- Dùng ở: F1.1.1.

**S2 `ban`**

| Thuộc tính | Kiểu | Rỗng | Ghi chú |
|---|---|---|---|
| `ma` | string | Không | Mã bàn, tiền tố theo khu (`B`, `S`, `P`) |
| `khuVuc` | string | Không | Tham chiếu `khuVuc.ma` (không thực thi) |
| `soCho` | number | Không | |
| `trangThai` | string | Không | `trong` \| `dat` \| `phuc-vu` \| `cho-tt` \| `cho-don` |
| `lienKe` | string[] | Không (mặc định `[]`) | **Đa trị**. Tham chiếu `ban.ma`, lưu hai chiều |
| `phucVu` | string[] | Không | **Đa trị**. Tên người, không phải mã nhân viên |
| `gioVao` | string `HH:mm` | Có | |
| `soKhach` | number | Có | |
| `gioHen` | string `HH:mm` | Có | Giờ hẹn của đặt trước |
| `sapDen` | boolean | Có | **Suy diễn** từ `gioHen` và giờ hiện tại |
| `datTruoc` | `{ten, soKhach}` | Có | **Đối tượng lồng**: một đặt bàn nằm trong bàn |
| `ghep` | string[] | Có | Sinh khi xếp. Danh sách bàn ghép vào bàn chính |
| `ghepVoi` | string | Có | Sinh khi xếp. Bàn chính mà bàn này ghép vào |

- Mục đích: danh mục bàn (F1.0.3) **trộn** với trạng thái vận hành (F1.1.1), đặt trước (F1.1.2), phân công phục vụ (F1.6.2) và nhóm bàn ghép (order).
- Dùng ở: F1.1.1, qua API.

**S3 `DAT_CAN_CHUYEN`**

- Thuộc tính: `ten`, `soKhach`, `gioHen`, `tuBan`.
- Mục đích: lưu đặt trước bị chiếm bàn.
- Ghi tại `mock/index.js:51`. **Không route nào đọc** (KT-04).

**S4 `ROLES`**

- Khóa: `chuquan`, `quanly`, `beptruong`, `nhanvien`, `thungan`, `phucvu`, `bep`, `bar`, `kho`, `chamcong`.
- Thuộc tính: `kind`, `label`, `icon`, `who{name, shift}`, `home`, `user`, `leaves[]`, `notes[]`, `crew[]` (chuỗi `"Tên|Vai"`), `tablet`, `dark`.
- Mục đích: tài khoản, phân quyền màn, người trực máy.
- Dùng ở: `AppFrame`, F1.0.1, `/auth/*`.

**S5 `PERSONAS`**

- Thuộc tính: `name`, `role`, `shift`.
- Lặp lại một phần `ROLES.who` (KT-16).

### Quan hệ giữa các bảng đang chạy

| # | Quan hệ | Bậc | Thực thi | Mồ côi khi kiểm |
|---|---|---|---|---|
| R1 | `ban.khuVuc` → `khuVuc.ma` | N–1 | Không | 0/30 |
| R2 | `ban.lienKe[]` → `ban.ma` | N–N tự thân | Chỉ kiểm lúc ghép (`index.js:43`) | 0. Đối xứng đúng: B04↔B05, B05↔B06, S02↔S03, S05↔S09 |
| R3 | `ban.ghep[]` → `ban.ma` | 1–N | Kiểm tồn tại lúc ghép | 0 |
| R4 | `ban.ghepVoi` → `ban.ma` | N–1 | Không (sinh cùng R3) | 0 |
| R5 | `DAT_CAN_CHUYEN.tuBan` → `ban.ma` | N–1 | Không | 0 |

Không có view, trigger hay index. Không có cơ chế xóa nào (không có endpoint DELETE), nên không có nguy cơ xóa dây chuyền.

### Lược đồ khái niệm trong tài liệu

README §8.5 liệt kê 48 thực thể ứng viên và 13 quan hệ n–n có thuộc tính. Thuộc tính của thực thể chỉ có ở mục "Dữ liệu đầu vào / đầu ra" của NV01–NV05, và ghi là "Trường cần khảo sát". README §8.5 ghi rõ "Tên và thuộc tính sẽ chốt ở giai đoạn thiết kế". Vì vậy đây là lược đồ **chưa chốt**; Giai đoạn 1 đánh giá nó như thiết kế lý thuyết.

## 1.2–1.3. Thiết kế bảng, thuộc tính và khóa

| Bảng | Superkey tiêu biểu | Candidate key | Primary key | Alternate key | Khóa có ràng buộc thực thi |
|---|---|---|---|---|---|
| `khuVuc` | {ma}, {ma, ten} | {ma}; {ten} nếu tên khu là duy nhất (tài liệu không nói) | ma | ten (chưa đủ căn cứ) | Không |
| `ban` | {ma} và mọi tập chứa ma | {ma}; {maQR} theo F1.0.3 nhưng mock không có cột này | ma | maQR (thiếu cột) | Không: hai bản ghi cùng `ma` vẫn tồn tại được; `find` chỉ lấy bản đầu |
| `ROLES` | {key} | {key}, {user} | key | user | Không: `/auth/dang-nhap` dùng `find` theo `user` (`index.js:17`) |

Các vấn đề về thiết kế thuộc tính:

- **Thuộc tính đa trị:** `ban.lienKe`, `ban.phucVu`, `ban.ghep`, `ROLES.leaves`, `ROLES.notes`, `ROLES.crew`. Cả 6 vi phạm 1NF.
- **Chuỗi ghép:** `ROLES.crew` dạng `"Trần Văn Nam|Phục vụ Tầng 1"` ghép tên với vai và khu. `who.shift` dạng `"Ca B · 16:00–24:00"` ghép mã ca với giờ ca. Cả hai vi phạm 1NF (KT-16).
- **Thông tin sai chỗ:**
  - `ban.phucVu` thuộc lịch ca (KT-03).
  - `ban.datTruoc`, `ban.gioHen` thuộc Đặt bàn (KT-04).
  - `ban.gioVao`, `ban.soKhach`, `ban.ghep` thuộc Order (KT-28).
- **Thuộc tính suy diễn được lưu:** `ban.sapDen` (KT-14); `ban.ghepVoi` suy được từ `ghep` của bàn chính (KT-10).
- **Một cột hai nghĩa:** F1.0.3 có "Trạng thái" của danh mục (`Đang dùng` / ngừng dùng). `ban.trangThai` là trạng thái vận hành. Mock không có cột trạng thái danh mục (KT-26).
- **Khóa thông minh:** mã bàn mang tiền tố khu (F1.0.3 có ô "Tiền tố mã bàn"). QT-HD-03 tính phụ thu "khi bàn thuộc khu P". Mã lô (mẫu 02) là `<mã hàng>-<yymmdd>` (KT-25).

## 1.4. Foreign key và mối quan hệ

- Mock là đối tượng JavaScript nên không có cơ chế FK. Không có `PRAGMA foreign_keys` để kiểm (không dùng SQLite).
- Tham chiếu chỉ được kiểm tại `POST /ban/:ma/xep`: bàn tồn tại (404), bàn ghép tồn tại và nằm trong `lienKe` (409).
- Kiểm khi chạy: 0 bản ghi mồ côi (bảng R1–R5).
- **Thiếu quan hệ** so với nghiệp vụ:
  - Bàn – Nhân viên phục vụ theo ca: hiện lưu bằng tên (KT-03).
  - Bàn – Đặt bàn: 1–N theo QT-BG-02, nhưng đang lưu 1–1 (KT-04).
  - Order – Bàn khi ghép bàn: N–N, nhưng §8.5 không có (KT-17).

## 1.5. Kiểu dữ liệu và ràng buộc

| Cột | Vấn đề | Bằng chứng | Lỗi |
|---|---|---|---|
| `ban.soKhach` | Không kiểm miền: nhận −5, nhận thiếu (undefined), nhận 99 cho phòng 12 chỗ | Phụ lục B, ca 4, 5, 9 | KT-09 |
| `ban.gioVao`, `soKhach` theo trạng thái | 8 bàn `phuc-vu` không có `gioVao`/`soKhach` (B03, B08, B10, B11, B15, S06, S07, S10); B04 `cho-tt` không có `soKhach` | `db.js:19-44` | KT-15 |
| `ban.gioVao` | Máy chủ gán cứng `"18:40"` khi không gửi (`index.js:47`), không lấy giờ hệ thống | `index.js:47` | KT-09 |
| `ban.ghep` | Nhận mã trùng `["S09","S09"]` | Phụ lục B, ca 16 | KT-10 |
| Giờ | Lưu chuỗi `HH:mm` không có ngày. Không biểu diễn được đặt bàn ngày khác hay ngày kinh doanh qua nửa đêm (QT-BC-01) | `db.js` | KT-08 |
| `trangThai`, `loai` | Không có kiểm tra miền giá trị | `db.js:12` | KT-09 |

Tiền và số lượng chưa có trong mock. NFR-08 quy định định dạng hiển thị, chưa quy định kiểu lưu. Đề xuất cho backend: tiền là số nguyên đồng (`BIGINT`), số lượng kho là `DECIMAL(12,3)` vì có kg (0,3 kg), giờ là `TIMESTAMP` kèm ngày kinh doanh.

## 1.6. Toàn vẹn dữ liệu (thử khi chạy, Phụ lục B)

| Loại | Kết quả |
|---|---|
| Entity integrity | Không thực thi (không có ràng buộc khóa). Dữ liệu hiện tại không trùng mã. |
| Referential integrity | Không mồ côi. Chỉ kiểm khi ghép bàn. |
| Domain integrity | ✗ `soKhach` âm hoặc thiếu vẫn ghi (KT-09). |
| Ràng buộc nhiều bảng | ✗ Xếp bàn không kiểm vai người trực (QT-BG-01): P02 xếp được khi không có phiên (KT-11). Không kiểm "mỗi bàn tối đa một order mở" vì không có order (KT-28). |
| UPDATE | ✗ Xếp vãng lai vào B09 xóa `datTruoc` (Anh Quang, 6 khách, 19:15) khỏi bàn. Dữ liệu chỉ còn trong `DAT_CAN_CHUYEN`, và `GET /dat-ban` trả 404 (KT-04). |
| DELETE | Không có endpoint xóa. |
| Dữ liệu không nhất quán sẵn có | `sapDen`: B09 (19:15) = true nhưng P03 (19:00) không có (KT-14). Trạng thái: B09 có đặt nhưng `trong`, B13 có đặt nhưng `dat` (KT-08). |

## 1.7. Transaction

- **Không có giao dịch nhiều bảng nào được cài đặt.** NFR-04 yêu cầu 5 giao dịch: gọi nhiều món, chuyển/gộp bàn, thanh toán, nhập kho nhiều dòng, kiểm kê. QT-HD-06 và QT-BG-13 yêu cầu "trong cùng một giao dịch". Không giao dịch nào trong số này có mã xử lý: các nút tương ứng không có `onClick`, riêng F1.5.3 chỉ đổi `useState` (KT-02).
- Thao tác ghi duy nhất là `POST /ban/:ma/xep`. Nó **nguyên tử trong bộ nhớ**: mọi kiểm tra (`index.js:35-46`) chạy trước mọi thay đổi (`index.js:51-53`).
  - Kiểm khi chạy: ghép S02 với S03 đang phục vụ → 409; sau lỗi S02 vẫn `trong` (Phụ lục B, ca 7–8).
  - Đây là kết luận "đạt" duy nhất về transaction. Nó chỉ đúng cho mock một luồng; backend thật cần khóa hoặc ràng buộc (NFR-05).

## 1.8. Truy vấn và hiệu năng

- Không có SQL nên không kiểm được JOIN, GROUP BY, index, N+1 hay SQL injection (N/A).
- Endpoint mock dùng `filter` / `find` tuyến tính trên 30 bàn. `GET /khu-vuc` duyệt `ban` 2 lần cho mỗi khu. Chấp nhận được ở quy mô này.
- `metaLine` ở F1.1.1 gọi `tables.find` trong vòng lặp, độ phức tạp O(n²). Với 16 bàn mỗi khu thì không đáng kể.
- F1.1.1 gọi `khu-vuc` và `ban` thành hai yêu cầu riêng, nên hai ảnh dữ liệu có thể lệch nhau khi có người khác xếp bàn giữa hai lần gọi. Mock một người dùng không tái hiện được; ghi vào mục chưa xác minh.
- Token lưu ở `localStorage` (`client.js:17`), dễ bị đọc nếu có lỗ XSS. Ngoài phạm vi CSDL, chỉ ghi nhận.

## 1.9. Kiểm tra chuẩn hóa BCNF

Quy ước:

- FD là phụ thuộc hàm. `X+` là bao đóng của X theo tập F.
- Chỉ dùng FD có căn cứ (quy tắc `QT-*`, mục dữ liệu NV, BFD). Không suy FD từ dữ liệu mẫu.
- BCNF yêu cầu 1NF. Bảng có thuộc tính đa trị thì kết luận "không đạt BCNF" trước, rồi phân tích tiếp trên dạng đã làm phẳng.

### A. Cấu trúc đang chạy

#### A1. `khuVuc(ma, ten, loai)`

- **F:** `ma → ten, loai`. Căn cứ: F1.0.3 và QT-BG-01 (loại khu quyết định ai xếp).
- `ten → ma`: chưa đủ căn cứ (tài liệu không nói tên khu là duy nhất).
- **Bao đóng:** `{ma}+ = {ma, ten, loai}` = R, nên `ma` là superkey và candidate key.
- **Kiểm BCNF:** FD không tầm thường duy nhất có vế trái là superkey.
- **Kết luận: Đạt BCNF** trên tập FD có căn cứ. Nếu sau này `ten → ma` thì `ten` là alternate key, vẫn đạt.

#### A2. `ban` (S2)

**Bước 1: 1NF.** `lienKe`, `phucVu`, `ghep` là mảng; `datTruoc` là đối tượng lồng. Vậy **không đạt 1NF, nên không đạt BCNF.**

**Bước 2:** làm phẳng thành

> R(ma, khuVuc, soCho, trangThai, gioVao, soKhach, gioHen, sapDen, datTen, datSoKhach, ghepVoi, phucVu)

trong đó mỗi bộ ứng với một người phục vụ. `lienKe` và `ghep` tách thành quan hệ riêng ngay khi làm phẳng.

**Tập F (có căn cứ):**

| FD | Căn cứ |
|---|---|
| f1: `ma → khuVuc, soCho` | F1.0.3 |
| f2: `ma → trangThai, gioVao, soKhach, gioHen, datTen, datSoKhach, ghepVoi` | Thiết kế mock: mỗi bàn một giá trị |
| f3: `khuVuc → phucVu` (đa trị theo khu) | NV01 §5 dòng "Danh mục bàn: … phục vụ phụ trách khu vực theo ca". QT-NV-06: "Mỗi phục vụ phụ trách một khu vực". Dữ liệu `db.js:13-49` khớp: mọi bàn T1 cùng danh sách, mọi bàn SAN cùng danh sách |
| f4: `gioHen, (giờ hiện tại) → sapDen` | F1.1.1 dùng `sapDen` cho đặt trước trong 60 phút (QT-BG-02). Giờ hiện tại không phải thuộc tính của R, nên `sapDen` là thuộc tính phụ thuộc thời gian, không được lưu |

Với f3 hiểu đúng theo QT-NV-06 là FD `(khuVuc, ngày, ca) → tập phục vụ`. Vì R không có ngày và ca, FD đúng theo nghiệp vụ **không biểu diễn được** trong R.

**Bao đóng:**

- `{ma}+`: dùng f1 và f2 được mọi thuộc tính trừ `phucVu`; dùng f3 với `khuVuc ∈ {ma}+` được `phucVu`. Vậy `{ma}+` = R. Vì `phucVu` đa trị, candidate key của bảng đã làm phẳng là `{ma, phucVu}`.
- `{khuVuc}+ = {khuVuc, phucVu}` ≠ R, nên `khuVuc` không phải superkey.

**Vi phạm:**

- **f3: `khuVuc → phucVu`** có vế trái không phải superkey. Vi phạm BCNF.
- **f2 trên bảng đã làm phẳng:** `ma → trangThai…`, nhưng khóa là `{ma, phucVu}`. Đây là phụ thuộc bộ phận, vi phạm cả 2NF.

**Bất thường:**

- **Update:** F1.6.3 điều chuyển Đinh Thu Hà từ phòng VIP sang Sân lúc 20:15. Phải sửa 4 bản ghi VIP và 10 bản ghi SAN; sót một bản ghi là bàn đó báo sai người phục vụ. Điều chuyển còn đổi theo giờ, mà R không có thời gian.
- **Insertion:** không ghi được "khu Sân ca B do Mai phụ trách" nếu khu chưa có bàn.
- **Deletion:** ngừng dùng bàn cuối cùng của một khu thì mất luôn phân công phục vụ của khu đó.
- **Đặt trước (f2 với `gioHen`, `datTen`):**
  - Mỗi bàn chỉ chứa được một đặt trước. QT-BG-02 lại cho phép nhiều đặt trước trên cùng bàn, miễn cách nhau từ 2 giờ trở lên. Đây là insertion anomaly.
  - Xếp vãng lai thì đặt trước bị xóa. Đây là deletion anomaly đã tái hiện khi chạy (KT-04).

**Phân rã đề xuất:**

| Quan hệ mới | Thuộc tính | Khóa | FK |
|---|---|---|---|
| KHU_VUC | ma, ten, loai, tienTo, dangDung | ma | – |
| BAN | ma, maKhu, soCho, maQR, dangDung | ma; maQR (alternate) | maKhu → KHU_VUC |
| BAN_LIEN_KE | ban1, ban2 (ràng buộc ban1 < ban2, lưu một chiều) | (ban1, ban2) | ban1, ban2 → BAN |
| PHAN_CONG_KHU | maNV, ngay, maCa, maKhu, tuGio, denGio | (maNV, ngay, maCa, tuGio) | maNV → NHAN_VIEN; maKhu → KHU_VUC (chung với Lịch ca, xem B10) |
| DAT_BAN | maDat, maBan (rỗng khi chưa xếp), ten, sdt, soKhach, ngayGioHen, trangThai | maDat | maBan → BAN |
| ORDER | maOrder, gioVao, soKhach, trangThai | maOrder | – |
| ORDER_BAN | maOrder, maBan, laBanChinh | (maOrder, maBan) | → ORDER, → BAN |

- `trangThai` của bàn và `sapDen` **không lưu**. Hai giá trị này tính bằng view từ ORDER mở, DAT_BAN còn hiệu lực và giờ hiện tại. Lý do ở KT-08.
- `ghepVoi` thay bằng ORDER_BAN.
- **Ràng buộc thay cho FD bị mất:** "mỗi bàn tối đa một order mở" (QT-BG-01) là unique một phần trên ORDER_BAN, chỉ xét order có trạng thái mở. Cần trigger hoặc kiểm ở tầng nghiệp vụ.

**Chứng minh đạt BCNF:** mỗi quan hệ mới chỉ có FD dạng khóa → thuộc tính.

- KHU_VUC: `ma → *`.
- BAN: `ma → *`, `maQR → *`.
- BAN_LIEN_KE: toàn khóa.
- PHAN_CONG_KHU: `(maNV, ngay, maCa, tuGio) → maKhu, denGio`.
- DAT_BAN: `maDat → *`.
- ORDER: `maOrder → *`.
- ORDER_BAN: `(maOrder, maBan) → laBanChinh`.

Vế trái mọi FD đều là superkey, nên tất cả đạt BCNF.

**Lossless join:** mỗi bước tách theo Heath. R tách thành R1(khuVuc, phucVu) và R2(phần còn lại); thuộc tính chung `khuVuc` là khóa của KHU_VUC. BAN với DAT_BAN, ORDER_BAN nối qua `maBan` là khóa của BAN. Vậy nối lại không sinh bộ giả.

**Dependency preservation:**

- f1, f2 nằm trong BAN, DAT_BAN, ORDER.
- f3 không còn ở dạng `khuVuc → phucVu`. Nó được thay bằng FD đúng nghiệp vụ trong PHAN_CONG_KHU.
- FD liên bảng "phục vụ của bàn X lúc t" chỉ kiểm được bằng phép nối BAN ⋈ PHAN_CONG_KHU. Đây là phụ thuộc không bảo toàn cục bộ; đảm bảo bằng truy vấn hoặc view, không cần lưu.

#### A3. `DAT_CAN_CHUYEN(ten, soKhach, gioHen, tuBan)`

- Không có khóa: hai đặt trước cùng tên, cùng giờ, cùng bàn không phân biệt được. Không có superkey nào ngoài toàn bộ thuộc tính.
- Tập F có căn cứ rỗng, nên về hình thức đạt BCNF (khóa là toàn bộ thuộc tính).
- **Nhưng thiết kế sai:** đây là một phần của DAT_BAN bị tách ra vì bảng `ban` giữ đặt trước (KT-04). Gộp vào DAT_BAN với trạng thái `Cần chuyển bàn`.

#### A4. `ROLES`

- Không đạt 1NF: `leaves`, `notes`, `crew` là mảng; `crew`, `who.shift` là chuỗi ghép. Vậy **không đạt BCNF.**
- Làm phẳng thành:
  - TK(key, kind, label, user, home, tenNguoi, caText)
  - TK_MAN(key, leaf)
  - TK_CREW(key, tenNV, vaiText)
- **F có căn cứ:**
  - `key → *`.
  - `user → key` (đăng nhập theo `user`).
  - Trong TK_CREW: `tenNV, ngày, ca → vaiText` theo QT-NV-06; ngày và ca không có trong bảng.
  - `caText` chứa mã ca kèm giờ. Theo F1.0.4 thì `maCa → giờBĐ, giờKT`.
- **Vi phạm sau khi tách chuỗi:** TK(…, maCa, gioBD, gioKT) có `maCa → gioBD, gioKT`. `{maCa}+ = {maCa, gioBD, gioKT}`, không phải superkey, nên vi phạm BCNF. Hiện tượng thấy được: chuỗi "Ca B · 16:00–24:00" lặp 6 lần trong 3 file (KT-16).
- **Lỗi khóa nghiêm trọng hơn:** khóa là **vai trò**, không phải người.
  - BFD §3 ghi "Hai quản lý ca" và "Mỗi nhân viên một tài khoản". `ROLES.quanly` chỉ gắn Đỗ Minh Tuấn; Bùi Thanh Sơn (`PERSONAS.qlA`) không có tài khoản.
  - Token là `"mock-" + key` (`index.js:19`), nên mọi người cùng vai có chung danh tính (KT-12).
- **Phân rã:** NHAN_VIEN(maNV, …), TAI_KHOAN(maTK, loai, tenDangNhap UNIQUE, maNV rỗng nếu là máy, …), PHAN_QUYEN(maTK, maVaiTro), VAI_TRO_MAN(maVaiTro, maMan), CA(maCa, gioBD, gioKT). Người trực lấy từ PHIEN_TRUC (NV04 §4) và LICH_CA, không lưu `crew`.
- Lossless: các bảng nối qua khóa của bảng cha. Bảo toàn FD: có.

#### A5–A6. `PERSONAS`, phiên `localStorage`

- `PERSONAS` là người dùng mẫu hiển thị trên khung, trùng một phần `ROLES.who`. Không phải dữ liệu nghiệp vụ, nhưng là nguồn của KT-16.
- Phiên là cặp khóa – giá trị, không xét BCNF.

### B. Lược đồ khái niệm (README §8.5 và NV01–NV05 §4–5)

#### B1. Dòng hóa đơn (Hóa đơn – Dòng order): **vi phạm BCNF**

> R(maHD, maDongOrder, soLuong, donGia, giamPhanBo, phuThuPhanBo)

Thuộc tính lấy từ README §8.5, dòng "Hóa đơn – Dòng order".

**F:**

- f1: `maHD, maDongOrder → soLuong, donGia, giamPhanBo, phuThuPhanBo`. Theo QT-HD-10, một dòng order có thể chia cho nhiều hóa đơn, nên cần cả hai thuộc tính.
- f2: `maDongOrder → donGia`. QT-TD-01: "Dòng order lưu giá tại thời điểm gọi; hóa đơn dùng giá đó." Vậy đơn giá trên hóa đơn là giá lúc gọi của dòng order.

**Kiểm:**

- `{maHD, maDongOrder}+` = R, nên đây là candidate key.
- `{maDongOrder}+ = {maDongOrder, donGia}` ≠ R, nên không phải superkey.
- **f2 vi phạm BCNF.**

**Bất thường:**

- Update: dòng order giá 180.000 bị tách vào 2 hóa đơn; sửa một nơi thì hai hóa đơn tách lệch đơn giá.
- Insertion: chưa có hóa đơn thì không biết đơn giá của dòng order. Đơn giá vẫn có ở Dòng order, nên dữ liệu bị lưu hai nơi.

**Phân rã:**

- DONG_HD(maHD, maDongOrder, soLuong, giamPhanBo, phuThuPhanBo), khóa (maHD, maDongOrder).
- Đơn giá chỉ ở DONG_ORDER(maDongOrder, …, giaLucGoi).
- Lossless: `maDongOrder` là khóa của DONG_ORDER. Bảo toàn FD: f1 ở DONG_HD, f2 ở DONG_ORDER.

**Ràng buộc liên bảng mất khi tách:** "tổng số lượng các hóa đơn bằng số lượng tính tiền của order" (QT-HD-10). Đây không phải FD; phải kiểm bằng trigger hoặc tầng nghiệp vụ khi chốt tách hóa đơn.

#### B2. Dòng order (Order – Món): **khóa sai, vi phạm 1NF trong thiết kế**

> R(maOrder, maMon, slGoi, slTinh, giaLucGoi, gioGoi, ghiChu, trangThai, luongGiuTon)

Thuộc tính lấy từ README §8.5.

**Khóa ngầm định sai:**

- README §8.5 mô hình dòng order là quan hệ n–n Order – Món, nên khóa ngầm định là (maOrder, maMon).
- Một order gọi cùng món nhiều lần. Ví dụ: mẫu 01 có "B05 thêm 1 Gà rang muối"; mỗi lần gọi có giờ gọi, hạn ra món và trạng thái chế biến riêng (QT-BG-09).
- Vậy `(maOrder, maMon)` **không phải superkey**. Cần khóa đại diện `maDongOrder`.

**`luongGiuTon` sai 1NF:**

- QT-KH-06: giữ "số lượng × định mức của từng nguyên liệu". Một dòng giữ nhiều nguyên liệu, nên đây là thuộc tính đa trị.
- Sửa bằng quan hệ GIU_TON(maDongOrder, maNL, maLo, luong).

**FD suy diễn (snapshot):**

- `maMon, gioGoi → giaLucGoi` (QT-TD-01: giá có ngày hiệu lực).
- `maMon, gioGoi → hanRaMon` (QT-BG-09: hạn = giờ gọi + thời gian chuẩn).
- Với khóa `maDongOrder`, vế trái `{maMon, gioGoi}` không phải superkey, nên về hình thức đây là vi phạm BCNF.
- Có hai cách xử lý:
  - (a) thay `maMon, giaLucGoi` bằng FK `maGiaBan` trỏ tới GIA_BAN(maGiaBan, maMon, gia, hieuLucTu). Khi đó đạt BCNF.
  - (b) giữ snapshot có chủ đích, ghi rõ là phi chuẩn hóa có kiểm soát. Thời gian chuẩn được duyệt lại thì "dòng order đã gửi giữ hạn ra món cũ" (BFD §4), nên `hanRaMon` cần lưu tại thời điểm gửi.
- Kết luận: **vi phạm có điều kiện** (KT-24). Khuyến nghị (a) cho giá, (b) cho hạn ra món.

**Thuộc tính suy diễn:** `slTinh` = `slGoi` − trả lại − hủy, tức là thuộc tính suy diễn. Đề xuất lưu các lần trả/hủy trong bảng sự kiện, `slTinh` tính bằng view.

**Kết luận: không đạt** (KT-06).

#### B3. Dòng nhập theo lô và thực thể Lô hàng: **vi phạm BCNF, trùng dữ liệu**

> Dòng nhập R(maPN, maNL, maLo, soLuong, donGia, hanSuDung) (README §8.5)
>
> Lô hàng L(maLo?, maNL, maPN, soLuong, hanSuDung, ngaySX) (NV02 §4)

**F:**

- f1: `maLo → maNL, hanSuDung`. Lô là của một nguyên liệu và có một hạn (QT-KH-07, 08).
- f2: `maPN, maLo → soLuong, donGia`.

**Kiểm trên R:**

- Nếu một lô chỉ đến từ một phiếu nhập (NV02 §4 gắn Lô với phiếu nhập) thì `maLo → maPN`, và `{maLo}+` = R. Khi đó `maLo` là khóa, R đạt BCNF. Nhưng R và L lưu cùng `hanSuDung`, `maNL`, `soLuong`, nên dữ liệu bị lặp giữa hai quan hệ.
- Nếu một mã lô nhập nhiều lần (tài liệu không nói) thì khóa là `{maPN, maLo}`, và `{maLo}+ = {maLo, maNL, hanSuDung}` không phải superkey. **f1 vi phạm BCNF.**
- Hàng tươi không có lô (QT-KH-07), nên `maLo` rỗng và khóa (maPN, maLo) không dùng được. Hai loại hàng cần hai cấu trúc khóa khác nhau.

**Phân rã:**

- DONG_NHAP(maDN, maPN, maNL, soLuong, donGia), khóa maDN.
- LO(maLo, maDN UNIQUE, maLoNCC, hanSuDung, ngaySX), khóa maLo.
- `maNL` của lô lấy qua `maDN`.
- Lossless: nối qua `maDN`, là khóa của DONG_NHAP. Bảo toàn FD: có.

**Kết luận: vi phạm**, hoặc trùng dữ liệu tùy quy tắc mã lô (KT-07). Mã lô mẫu 02 `BHN-261114` là khóa thông minh (KT-25).

#### B4. Dòng kiểm kê: **vi phạm BCNF**

> R(maBB, maNL, maLo, tonSoSach, dangGiu, thucTe, chenhLech, lyDo, nguoiDem, nguoiDuyet)

- README §8.5 không có `maLo` và `dangGiu`.
- BFD F1.4.10 có cả hai: "dòng kiểm kê theo nguyên liệu và lô … lượng đang giữ đã ra món". Tài liệu không thống nhất (KT-19).

**F:**

- f1: `maBB, maNL, maLo → *`.
- f2: `tonSoSach, dangGiu, thucTe → chenhLech`. QT-KH-04: so số thực tế với tồn sổ sách trừ lượng đang giữ.
- f3: `maLo → maNL`.

**Kiểm:**

- `{tonSoSach, dangGiu, thucTe}+` chỉ thêm `chenhLech`, không phải superkey. **f2 vi phạm.**
- `{maLo}+ = {maLo, maNL}`. **f3 vi phạm.**

**Bất thường:** sửa số đếm mà quên tính lại `chenhLech` thì biên bản sai, mà chênh lệch là số đi vào phiếu điều chỉnh và báo cáo thất thoát.

**Phân rã:**

- DONG_KK(maBB, maMucTon, tonSoSach, dangGiu, thucTe, lyDo, nguoiDem, nguoiDuyet, trangThaiDuyet), khóa (maBB, maMucTon).
- `maMucTon` là lô, hoặc "lô mặc định" của nguyên liệu không theo lô.
- `chenhLech` tính bằng biểu thức.
- Lossless và bảo toàn FD: có. f3 nằm ở bảng LO.

**Ràng buộc mất:** "không duyệt dòng do chính mình nhập số đếm" (BFD F1.4.10) là CHECK `nguoiDuyet <> nguoiDem`. Đây không phải FD; cần CHECK.

#### B5. Voucher và Dòng đợt phát: **vi phạm có điều kiện, trùng dữ liệu**

> Voucher R(maV, maTK, maMau, nguonPhat, ngayPhat, hanDung, trangThai, maHDDaDung) (README §8.5, NV05 §6)
>
> Dòng đợt phát D(maDot, maTK, maV, daGuiTB)

**F:**

- `maV → *`.
- `maMau → nguonPhat`, nếu mẫu có một nguồn. F1.8.8 ghi "nguồn phát" là thuộc tính của mẫu; có thể đa trị, chưa đủ căn cứ.
- `maMau, ngayPhat → hanDung`, vì hạn = ngày phát + số ngày hiệu lực của mẫu (F1.8.8). Chỉ đúng nếu số ngày của mẫu không đổi sau khi phát.
- `maHDDaDung ≠ null ⇒ trangThai = Đã dùng`, một phần suy diễn.

**Kiểm:**

- `{maMau}+ = {maMau, nguonPhat}`, không phải superkey. Vi phạm nếu FD đúng.
- `{maMau, ngayPhat}+` thêm `hanDung`, không phải superkey. Vi phạm nếu FD đúng.

**Trong D:**

- `maV → maTK` (QT-KQ-05: voucher gắn đúng một tài khoản).
- Mỗi voucher phát trong tối đa một đợt, nên `maV` là candidate key của D. Vậy D đạt BCNF.
- Nhưng `maTK` lưu ở cả D và Voucher: trùng dữ liệu liên bảng.

**Phân rã:**

- Bỏ `nguonPhat` khỏi Voucher (lấy qua mẫu) hoặc giữ nếu mẫu đa nguồn. Trường hợp mẫu đa nguồn thì cần MAU_NGUON(maMau, nguon).
- `hanDung` lưu như snapshot có chủ đích. QT-KQ-05 ghi "có hạn dùng" theo từng voucher, nên khuyến nghị giữ và ghi rõ.
- D chỉ còn (maV, maDot, daGuiTB), hoặc `maDot` thành cột của Voucher.

**Kết luận: vi phạm có điều kiện** (KT-22).

#### B6. Lịch ca (Nhân viên – Ca): **chưa đủ căn cứ, thiết kế thiếu chiều thời gian**

> R(maNV, ngay, maCa, viTri, vaiTrongCa, khuVuc)

Thuộc tính lấy từ README §8.5 và NV04 §4.

- Khóa ngầm định: (maNV, ngay, maCa).
- `maNV → viTri`? Hồ sơ nhân viên có một "vị trí" (F1.6.1), nhưng README §9 nói "một người kiêm nhiều vai trò". Nếu vị trí trong lịch ca luôn bằng vị trí hồ sơ thì `{maNV}+` có `viTri`, không phải superkey, nên vi phạm BCNF. Nếu không bằng thì đạt. **Chưa đủ căn cứ** (KT-20).
- `khuVuc` đổi giữa ca (F1.6.3, QT-NV-06), nên `(maNV, ngay, maCa) → khuVuc` **không đúng** sau điều chuyển. Cần quan hệ lịch sử PHAN_CONG_KHU có `tuGio`, cùng bảng ở A2 (KT-21).
- Ràng buộc không biểu diễn được bằng khóa (cần CHECK hoặc trigger):
  - "Mỗi ca B có đúng một thu ngân phụ trách bàn" (QT-BG-01): unique một phần trên (ngay, maCa) với điều kiện vai = phụ trách bàn.
  - "Không trùng giờ hai ca" (QT-NV-02): ca kho 07–15 và ca A 10–16 chồng nhau, nên khóa (maNV, ngay, maCa) không chặn được.
- `vaiTrongCa` chỉ có nghĩa với thu ngân, `khuVuc` chỉ có nghĩa với phục vụ. Hai cột phải được NULL theo điều kiện, cần CHECK.

#### B7. Các quan hệ n–n còn lại của §8.5

| Quan hệ | Thuộc tính | Candidate key | FD đáng chú ý | Kết luận |
|---|---|---|---|---|
| Định mức (Món – NL) | lượng | (maMon, maNL) | Thiếu phiên bản: F1.3.4 có "bản 3 chờ duyệt"; QT: định mức mới có hiệu lực sau khi duyệt | **Đạt BCNF** với khóa hiện tại, nhưng khóa không chứa được nhiều phiên bản. Cần (maMon, phienBan, maNL) và DINH_MUC_PB(maMon, phienBan, trangThai, hieuLucTu) (KT-18) |
| Danh mục vật tư gói (Gói – NL) | sl mỗi lần | (maGoi, maNL) | – | **Đạt** |
| Phụ kiện đã chọn (YC decor – Phụ kiện) | sl, giá lúc đặt | (maYC, maPK) | Phụ kiện ngoài bảng giá (F1.1.6) không có `maPK` | **Đạt** với phụ kiện có trong bảng giá. **Thiếu cấu trúc** cho phụ kiện ngoài bảng giá (KT-31) |
| Khoản thanh toán (HĐ – PTTT) | số tiền, mã GD, tiền khách đưa | (maHD, maPTTT)? | Hai người cùng chuyển khoản cho một hóa đơn thì trùng khóa; `maGD → *` nếu khác rỗng; tiền thừa = tiền khách đưa − số tiền (F1.5.3) | **Chưa đủ căn cứ** về khóa. Đề xuất khóa đại diện, mã GD là UNIQUE có thể rỗng, không lưu tiền thừa (KT-23, 32) |
| Dòng đóng quán (Ngày KD – NV) | việc, giờ xong | (ngay, maNV, viec) | Một người nhiều việc (mẫu 02: Đỗ Minh Tuấn chốt ca và duyệt kiểm kê) | **Đạt** nếu khóa gồm `viec`; §8.5 chưa nêu khóa (KT-32) |
| Phân quyền (NV – Vai trò) | quyền bổ sung (bếp trưởng) | (maNV, maVaiTro) | NV04 §4 lại ghi Tài khoản có **một** "vai trò" | **Đạt**, nhưng mâu thuẫn với NV04 §4 (KT-20) |
| Dòng đợt phát | xem B5 | – | – | Đạt, trùng dữ liệu |
| Dòng order, Dòng hóa đơn, Dòng nhập, Dòng kiểm kê, Lịch ca, Voucher | xem B1–B6 | – | – | – |

#### B8. Thực thể đầu phiếu có thuộc tính suy diễn

| Thực thể | FD gây vi phạm | Căn cứ | Kết luận |
|---|---|---|---|
| Hóa đơn (NV03 §5) | `gioThanhToan → ngayKinhDoanh` | QT-BC-01 (06:00 hôm nay – 05:59 hôm sau) | Vi phạm nếu lưu cả hai. Chấp nhận được như cột sinh (generated column) |
| Hóa đơn | `maOrder → maBan` | QT-HD-01 | Vi phạm nếu lưu `maBan` như dữ liệu thường. Nếu là "bàn lúc in" thì là snapshot, cần ghi rõ |
| Hóa đơn | tạm tính, tổng phải trả suy từ dòng | QT-HD-02, 03, 08 | Phi chuẩn hóa có kiểm soát; vì hóa đơn đã thanh toán không được sửa (QT-HD-05) nên rủi ro thấp |
| Phiếu chốt ca (NV03 §5) | `tienMatHeThong` suy từ hóa đơn, cọc, hoàn trong ca; `chenhLech` = đếm − hệ thống | QT-HD-07 | Như trên |
| Tài khoản khách (NV05 §6) | hạng, chi tiêu 12 tháng, điểm hiện có, lần ghé suy từ hóa đơn và sổ điểm | QT-KQ-03, 04 | Hạng là snapshot tháng (xét ngày 1) nên lưu được. Điểm hiện có nên tính từ GIAO_DICH_DIEM hoặc có số dư kèm ràng buộc |

Mã: KT-23.

#### B9. Thực thể chưa đủ căn cứ

Tài liệu không liệt kê đủ thuộc tính, nên **chưa đủ căn cứ** kết luận BCNF cho các thực thể sau:

- **Bàn và đặt bàn:** Gói decor, Phụ kiện decor, Yêu cầu decor, Việc decor.
- **Thực đơn:** Nhóm món, Món, Giá bán.
- **Kho:** Nguyên liệu, Nhà cung cấp, Phiếu nhập (đầu phiếu), Phiếu xuất và hủy, Phiếu xuất vật tư decor, Biên bản kiểm kê (đầu), Phiếu điều chỉnh.
- **Hóa đơn và thanh toán:** Phương thức thanh toán, Chương trình giảm giá, Phụ thu, Phiếu hoàn tiền, Phiếu thu cọc, Phiếu hoàn cọc.
- **Nhân viên:** Nhân viên, Tài khoản, Vai trò, Ca, Đăng ký ca, Phiếu đổi ca, Chấm công, Danh sách đóng quán (đầu).
- **Báo cáo:** Báo cáo ngày.
- **Khách hàng thân thiết:** Chính sách điểm, Hạng thành viên, Mẫu voucher, Giao dịch điểm, Đợt phát voucher, Yêu cầu đặt bàn online, Nhật ký gọi bị chặn.

Với mỗi thực thể, FD có căn cứ duy nhất hiện có là "mã → các thuộc tính mô tả", nên chúng **có thể** đạt BCNF. Báo cáo không kết luận đạt.

Hai ngoại lệ có căn cứ để xác định candidate key:

- **Tài khoản khách:** candidate key {sdt} (QT-KQ-01: "Mỗi số điện thoại có một tài khoản khách").
- **Bàn:** candidate key {maQR} (F1.0.3).

Cả hai cần UNIQUE khi cài đặt.

### C. Bảng kết luận BCNF

| Bảng | Thuộc tính | Candidate key | FD chính | Vi phạm | Kết luận |
|---|---|---|---|---|---|
| `khuVuc` (mock) | ma, ten, loai | {ma} | ma → ten, loai | Không | **Đạt** |
| `ban` (mock) | 13 cột, 3 mảng, 1 đối tượng lồng | {ma} (sau làm phẳng là {ma, phucVu}) | khuVuc → phucVu; ma → trạng thái, đặt trước | Không đạt 1NF; khuVuc → phucVu; phụ thuộc bộ phận | **Không đạt** |
| `DAT_CAN_CHUYEN` (mock) | ten, soKhach, gioHen, tuBan | toàn bộ | – | Không có khóa nghiệp vụ | Đạt về hình thức, **sai thiết kế** |
| `ROLES` (hằng số) | 11 thuộc tính, 3 mảng | {key}, {user} | maCa → giờ ca (trong chuỗi) | Không đạt 1NF; khóa theo vai trò | **Không đạt** |
| Dòng hóa đơn | 6 | {maHD, maDongOrder} | maDongOrder → donGia | Có | **Không đạt** |
| Dòng order | 9 | (maOrder, maMon) không phải khóa | luongGiuTon đa trị; (maMon, gioGoi) → giá | Có | **Không đạt** |
| Dòng nhập / Lô | 6 / 6 | phụ thuộc quy tắc mã lô | maLo → maNL, HSD | Có, hoặc trùng | **Không đạt** |
| Dòng kiểm kê | 10 | {maBB, maNL, maLo} | (tồn, giữ, thực tế) → chênh lệch; maLo → maNL | Có | **Không đạt** |
| Voucher | 8 | {maV} | maMau → nguồn; (maMau, ngày phát) → hạn | Có điều kiện | **Không đạt có điều kiện** |
| Lịch ca | 6 | {maNV, ngay, maCa} | maNV → viTri?; khuVuc đổi trong ca | Chưa đủ căn cứ | **Chưa đủ căn cứ** |
| Định mức | 3 | {maMon, maNL} | – | Không | **Đạt** (thiếu phiên bản) |
| Danh mục vật tư gói | 3 | {maGoi, maNL} | – | Không | **Đạt** |
| Phụ kiện đã chọn | 4 | {maYC, maPK} | – | Không | **Đạt** (thiếu dòng ngoài bảng giá) |
| Khoản thanh toán | 5 | chưa rõ | tiền thừa suy diễn | ? | **Chưa đủ căn cứ** |
| Dòng đóng quán | 4 | {ngay, maNV, viec} | – | Không | **Đạt** nếu khóa đúng |
| Phân quyền | 3 | {maNV, maVaiTro} | – | Không | **Đạt** |
| Dòng đợt phát | 4 | {maDot, maTK}, {maV} | maV → maTK | Không | **Đạt**, trùng dữ liệu liên bảng |
| Hóa đơn (đầu) | ≥ 10 | {maHD} | giờ TT → ngày KD; maOrder → maBan | Có nếu lưu cả hai | **Không đạt có điều kiện** |
| Phiếu chốt ca, Tài khoản khách (đầu) | – | {ma}, {sdt} | thuộc tính suy diễn | Có nếu lưu | **Không đạt có điều kiện** |
| 36 thực thể còn lại (B9) | Chưa có danh sách | – | – | – | **Chưa đủ căn cứ** |

**Kết luận toàn bộ database: còn bảng vi phạm BCNF**, và phần lớn lược đồ **chưa đủ căn cứ** để xác minh.

## 1.10. Kết quả đối chiếu thiết kế với database thực tế

| Thiết kế (tài liệu) | Thực tế (mock) | Sai lệch |
|---|---|---|
| Khu vực: tên, tiền tố mã bàn, loại, đang dùng (F1.0.3) | `ma, ten, loai` | Thiếu tiền tố, trạng thái dùng (KT-26). Tên lệch: "Tầng 1 trong nhà" (F1.0.3) và "Tầng 1" (db); "Tầng 2" (BFD F1.0.3, QT-NV-06) và "Phòng VIP" (db) (KT-13) |
| Bàn: mã, số chỗ, liền kề, mã QR (F1.0.3) | Không có mã QR, trạng thái dùng; thêm trạng thái vận hành, đặt trước, phục vụ | Trộn 5 thực thể vào một bảng (KT-03, 04, 08) |
| Đặt bàn (§8.5) | Đối tượng `datTruoc` trong bàn + mảng `DAT_CAN_CHUYEN` | KT-04 |
| Order, Order–Bàn | `gioVao, soKhach, ghep, ghepVoi` trên bàn | Không có order (KT-28) |
| Tài khoản cá nhân theo người, Phân quyền n–n | `ROLES` theo vai trò | KT-12 |
| Lịch ca (vai, khu theo ca) | `ban.phucVu` (tên), `ROLES.crew` (chuỗi) | KT-03, 16 |
| 50 thực thể còn lại | Không có | KT-01 |

**Điều kiện chuyển sang Giai đoạn 2:** đạt. Mọi cấu trúc đang chạy (S1–S6) và mọi quan hệ trong §8.5 đã có trạng thái kiểm tra riêng: đạt, không đạt hoặc chưa đủ căn cứ.

---

# GIAI ĐOẠN 2 – ĐỒNG BỘ BFD – UI – DATABASE

## 2.1. Ma trận truy vết 78 lá

Cột UI đếm nút bằng script (Phụ lục A). Nút submit trong `<form onSubmit>` được tính là "không có onClick" dù có xử lý. Cột "Thực thể dự kiến" đối chiếu với README §8.5; dấu ✗ là thực thể lá cần nhưng §8.5 chưa có.

| ID | Chức năng BFD | UI | Business Logic | Database thực tế | Thực thể dự kiến (README §8.5) | Mức độ đồng bộ | Bằng chứng |
|---|---|---|---|---|---|---|---|
| F1.0.1 | Đăng nhập, đổi mật khẩu và người trực máy | Có · 6 nút, 3 nút không có onClick | API giả lập (`api/mock/index.js`) | Hằng số `ROLES` (`data/bfd.js`) | Tài khoản · ✗ Phiên trực máy (có ở NV04 §4, thiếu ở §8.5) | Một phần | `screens/F1-0-1.jsx` |
| F1.0.2 | Tài khoản và phân quyền | Có · 11 nút, 11 nút không có onClick | State cục bộ (2 useState), không ghi | Không có | Tài khoản, Vai trò, Phân quyền · ✗ Thiết bị gắn máy | Không đồng bộ | `screens/F1-0-2.jsx` |
| F1.0.3 | Khu vực và bàn | Có · 7 nút, 7 nút không có onClick | Không có (JSX tĩnh) | Không có | Khu vực, Bàn · ✗ Bàn liền kề (n–n tự thân) | Không đồng bộ | `screens/F1-0-3.jsx` |
| F1.0.4 | Ca làm việc và định biên | Có · 3 nút, 3 nút không có onClick | Không có (JSX tĩnh) | Không có | Ca · ✗ Định biên theo vị trí, ✗ Vị trí | Không đồng bộ | `screens/F1-0-4.jsx` |
| F1.0.5 | Phương thức thanh toán | Có · 8 nút, 1 nút không có onClick | State cục bộ (2 useState), không ghi | Không có | Phương thức thanh toán | Không đồng bộ | `screens/F1-0-5.jsx` |
| F1.0.6 | Tham số hệ thống | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | ✗ không có thực thể (NFR-07 ghi tệp cấu hình) | Không đồng bộ | `screens/F1-0-6.jsx` |
| F1.1.1 | Sơ đồ bàn và xếp bàn | Có · 11 nút, 1 nút không có onClick | API giả lập (`api/mock/index.js`) | Mock `khuVuc`, `ban` (bộ nhớ) | Bàn, Order, Đặt bàn · ✗ Order–Bàn (ghép bàn) | Một phần | `screens/F1-1-1.jsx` |
| F1.1.2 | Phiếu đặt bàn và danh sách chờ | Có · 4 nút, 4 nút không có onClick | Không có (JSX tĩnh) | Không có | Đặt bàn, Yêu cầu đặt bàn online · ✗ Danh sách chờ | Không đồng bộ | `screens/F1-1-2.jsx` |
| F1.1.3 | Chuyển và gộp bàn | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | Order, Dòng order, Bàn | Không đồng bộ | `screens/F1-1-3.jsx` |
| F1.1.4 | Tách bàn | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | Order, Dòng order | Không đồng bộ | `screens/F1-1-4.jsx` |
| F1.1.5 | Phiếu đặt phòng VIP và yêu cầu decor | Có · 11 nút, 4 nút không có onClick | State cục bộ (8 useState), không ghi | Không có | Đặt bàn, Yêu cầu decor, Phụ kiện đã chọn · ✗ Lịch sử thay đổi | Không đồng bộ | `screens/F1-1-5.jsx` |
| F1.1.6 | Duyệt phụ kiện decor ngoài bảng giá | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | Phụ kiện đã chọn (dòng ngoài bảng giá không có khóa ngoại, KT-31) | Không đồng bộ | `screens/F1-1-6.jsx` |
| F1.1.7 | Lịch decor và giao việc decor | Có · 3 nút, 3 nút không có onClick | Không có (JSX tĩnh) | Không có | Việc decor · ✗ Hạng mục việc decor, ✗ Ảnh | Không đồng bộ | `screens/F1-1-7.jsx` |
| F1.1.8 | Thực hiện việc decor | Có · 2 nút, 0 nút không có onClick | State cục bộ (3 useState), không ghi | Không có | Việc decor · ✗ Hạng mục việc decor, ✗ Ảnh | Không đồng bộ | `screens/F1-1-8.jsx` |
| F1.1.9 | Gói decor và danh mục vật tư | Có · 6 nút, 6 nút không có onClick | Không có (JSX tĩnh) | Không có | Gói decor, Danh mục vật tư của gói | Không đồng bộ | `screens/F1-1-9.jsx` |
| F1.1.10 | Bảng giá phụ kiện decor | Có · 3 nút, 2 nút không có onClick | State cục bộ (2 useState), không ghi | Không có | Phụ kiện decor | Không đồng bộ | `screens/F1-1-10.jsx` |
| F1.2.1 | Bàn trong khu vực | Có · 7 nút, 5 nút không có onClick | State cục bộ (3 useState), không ghi | Không có | Bàn, Order · ✗ Thông báo | Không đồng bộ | `screens/F1-2-1.jsx` |
| F1.2.2 | Order của bàn | Có · 6 nút, 4 nút không có onClick | State cục bộ (2 useState), không ghi | Không có | Order, Dòng order · ✗ Giữ tồn theo nguyên liệu/lô (KT-06) | Không đồng bộ | `screens/F1-2-2.jsx` |
| F1.2.3 | Duyệt hủy món sau chế biến | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | Dòng order (đề nghị hủy chưa thành quan hệ riêng) | Không đồng bộ | `screens/F1-2-3.jsx` |
| F1.2.4 | Màn hình chế biến bếp và bar | Có · 4 nút, 2 nút không có onClick | State cục bộ (3 useState), không ghi | Không có | Dòng order, Món · ✗ Báo hết món | Không đồng bộ | `screens/F1-2-4.jsx` |
| F1.2.5 | Theo dõi ra món trong ca | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | Dòng order, Nhật ký gọi món bị chặn | Không đồng bộ | `screens/F1-2-5.jsx` |
| F1.3.1 | Nhóm món | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | Nhóm món | Không đồng bộ | `screens/F1-3-1.jsx` |
| F1.3.2 | Món | Có · 8 nút, 4 nút không có onClick | State cục bộ (7 useState), không ghi | Không có | Món · ✗ Đề xuất thời gian chuẩn | Không đồng bộ | `screens/F1-3-2.jsx` |
| F1.3.3 | Phiếu ban hành giá bán | Có · 4 nút, 4 nút không có onClick | Không có (JSX tĩnh) | Không có | Giá bán theo hiệu lực · ✗ Phiếu ban hành giá (đầu phiếu) | Không đồng bộ | `screens/F1-3-3.jsx` |
| F1.3.4 | Định mức món | Có · 7 nút, 1 nút không có onClick | State cục bộ (5 useState), không ghi | Không có | Định mức (thiếu phiên bản và trạng thái duyệt, KT-18) | Không đồng bộ | `screens/F1-3-4.jsx` |
| F1.3.5 | Tình trạng bán của món | Có · 7 nút, 1 nút không có onClick | State cục bộ (5 useState), không ghi | Không có | Món · ✗ Lịch sử tạm ngưng | Không đồng bộ | `screens/F1-3-5.jsx` |
| F1.4.1 | Nguyên liệu và vật tư | Có · 3 nút, 3 nút không có onClick | Không có (JSX tĩnh) | Không có | Nguyên liệu | Không đồng bộ | `screens/F1-4-1.jsx` |
| F1.4.2 | Nhà cung cấp | Có · 3 nút, 3 nút không có onClick | Không có (JSX tĩnh) | Không có | Nhà cung cấp · ✗ Nhà cung cấp–Nguyên liệu | Không đồng bộ | `screens/F1-4-2.jsx` |
| F1.4.3 | Phiếu đề nghị nhập hàng | Có · 3 nút, 3 nút không có onClick | Không có (JSX tĩnh) | Không có | ✗ Phiếu đề nghị nhập hàng | Không đồng bộ | `screens/F1-4-3.jsx` |
| F1.4.4 | Phiếu nhập kho | Có · 6 nút, 4 nút không có onClick | State cục bộ (4 useState), không ghi | Không có | Phiếu nhập, Dòng nhập, Lô hàng (trùng thuộc tính lô, KT-07) | Không đồng bộ | `screens/F1-4-4.jsx` |
| F1.4.5 | Phiếu trả nhà cung cấp | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | ✗ Phiếu trả nhà cung cấp (không nêu rõ) | Không đồng bộ | `screens/F1-4-5.jsx` |
| F1.4.6 | Phiếu xuất hủy hàng hỏng | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | Phiếu xuất và hủy | Không đồng bộ | `screens/F1-4-6.jsx` |
| F1.4.7 | Phiếu hủy lô hết hạn | Có · 6 nút, 2 nút không có onClick | State cục bộ (2 useState), không ghi | Không có | Phiếu xuất và hủy, Lô hàng | Không đồng bộ | `screens/F1-4-7.jsx` |
| F1.4.8 | Phiếu hủy hàng tươi cuối ngày | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | Phiếu xuất và hủy | Không đồng bộ | `screens/F1-4-8.jsx` |
| F1.4.9 | Phiếu xuất vật tư decor | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | Phiếu xuất vật tư decor | Không đồng bộ | `screens/F1-4-9.jsx` |
| F1.4.10 | Biên bản kiểm kê | Có · 6 nút, 2 nút không có onClick | State cục bộ (4 useState), không ghi | Không có | Biên bản kiểm kê, Dòng kiểm kê (KT-19) | Không đồng bộ | `screens/F1-4-10.jsx` |
| F1.4.11 | Tồn kho hiện tại | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | Truy vấn: Nguyên liệu, Lô, giữ tồn | Không đồng bộ | `screens/F1-4-11.jsx` |
| F1.4.12 | Thẻ kho | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | Truy vấn: các phiếu kho | Không đồng bộ | `screens/F1-4-12.jsx` |
| F1.4.13 | Lô cận hạn và hết hạn | Có · 0 nút, 0 nút không có onClick | Không có (JSX tĩnh) | Không có | Lô hàng | Không đồng bộ | `screens/F1-4-13.jsx` |
| F1.4.14 | Hủy hàng tươi và giờ hết tồn | Có · 1 nút, 1 nút không có onClick | Không có (JSX tĩnh) | Không có | Truy vấn: phiếu hủy hàng tươi · ✗ giờ hết tồn | Không đồng bộ | `screens/F1-4-14.jsx` |
| F1.4.15 | Phiếu điều chỉnh kho | Có · 3 nút, 3 nút không có onClick | Không có (JSX tĩnh) | Không có | Phiếu điều chỉnh | Không đồng bộ | `screens/F1-4-15.jsx` |
| F1.5.1 | Hóa đơn bàn | Có · 7 nút, 4 nút không có onClick | State cục bộ (5 useState), không ghi | Không có | Hóa đơn, Dòng hóa đơn (KT-05), Chương trình giảm giá, Phụ thu, Voucher | Không đồng bộ | `screens/F1-5-1.jsx` |
| F1.5.2 | Tách hóa đơn | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | Dòng hóa đơn (KT-05) | Không đồng bộ | `screens/F1-5-2.jsx` |
| F1.5.3 | Thanh toán hóa đơn | Có · 2 nút, 1 nút không có onClick | State cục bộ (2 useState), không ghi | Không có | Khoản thanh toán | Không đồng bộ | `screens/F1-5-3.jsx` |
| F1.5.4 | Duyệt giảm giá ngoài chương trình | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | ✗ Đề nghị giảm giá ngoài chương trình | Không đồng bộ | `screens/F1-5-4.jsx` |
| F1.5.5 | Tra cứu và in lại hóa đơn | Có · 1 nút, 1 nút không có onClick | Không có (JSX tĩnh) | Không có | Hóa đơn | Không đồng bộ | `screens/F1-5-5.jsx` |
| F1.5.6 | Phiếu hoàn tiền | Có · 3 nút, 1 nút không có onClick | State cục bộ (2 useState), không ghi | Không có | Phiếu hoàn tiền · ✗ Dòng hoàn | Không đồng bộ | `screens/F1-5-6.jsx` |
| F1.5.7 | Phiếu thu cọc decor | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | Phiếu thu cọc | Không đồng bộ | `screens/F1-5-7.jsx` |
| F1.5.8 | Phiếu hoàn cọc decor | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | Phiếu hoàn cọc | Không đồng bộ | `screens/F1-5-8.jsx` |
| F1.5.9 | Phiếu chốt ca thu ngân | Có · 4 nút, 2 nút không có onClick | State cục bộ (2 useState), không ghi | Không có | Phiếu chốt ca · ✗ Dòng theo phương thức | Không đồng bộ | `screens/F1-5-9.jsx` |
| F1.5.10 | Chương trình giảm giá | Có · 3 nút, 3 nút không có onClick | Không có (JSX tĩnh) | Không có | Chương trình giảm giá | Không đồng bộ | `screens/F1-5-10.jsx` |
| F1.5.11 | Phụ thu và ngày lễ | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | Phụ thu · ✗ Ngày lễ | Không đồng bộ | `screens/F1-5-11.jsx` |
| F1.6.1 | Hồ sơ nhân viên | Có · 4 nút, 4 nút không có onClick | Không có (JSX tĩnh) | Không có | Nhân viên | Không đồng bộ | `screens/F1-6-1.jsx` |
| F1.6.2 | Lịch ca tuần | Có · 7 nút, 0 nút không có onClick | State cục bộ (6 useState), không ghi | Không có | Lịch ca (KT-20, KT-21) | Không đồng bộ | `screens/F1-6-2.jsx` |
| F1.6.3 | Điều chuyển vai và khu vực trong ca | Có · 7 nút, 7 nút không có onClick | Không có (JSX tĩnh) | Không có | ✗ Điều chuyển trong ca (có ở NV04 §4, thiếu ở §8.5) | Không đồng bộ | `screens/F1-6-3.jsx` |
| F1.6.4 | Danh sách đóng quán | Có · 1 nút, 1 nút không có onClick | Không có (JSX tĩnh) | Không có | Danh sách đóng quán | Không đồng bộ | `screens/F1-6-4.jsx` |
| F1.6.5 | Phiếu đổi ca | Có · 4 nút, 2 nút không có onClick | State cục bộ (6 useState), không ghi | Không có | Phiếu đổi ca | Không đồng bộ | `screens/F1-6-5.jsx` |
| F1.6.6 | Chấm công | Có · 3 nút, 1 nút không có onClick | State cục bộ (7 useState), không ghi | Không có | Chấm công | Không đồng bộ | `screens/F1-6-6.jsx` |
| F1.6.7 | Bổ sung chấm công và xác nhận làm thêm | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | Chấm công | Không đồng bộ | `screens/F1-6-7.jsx` |
| F1.6.8 | Lịch ca và công của tôi | Có · 0 nút, 0 nút không có onClick | State cục bộ (2 useState), không ghi | Không có | Truy vấn: Lịch ca, Chấm công | Không đồng bộ | `screens/F1-6-8.jsx` |
| F1.6.9 | Bảng công tháng | Có · 1 nút, 1 nút không có onClick | Không có (JSX tĩnh) | Không có | Truy vấn: Chấm công | Không đồng bộ | `screens/F1-6-9.jsx` |
| F1.6.10 | Đăng ký ca mong muốn | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | Đăng ký ca | Không đồng bộ | `screens/F1-6-10.jsx` |
| F1.7.1 | Báo cáo doanh thu | Có · 1 nút, 1 nút không có onClick | Không có (JSX tĩnh) | Không có | Truy vấn: Hóa đơn, Phiếu hoàn tiền, Phiếu thu cọc | Không đồng bộ | `screens/F1-7-1.jsx` |
| F1.7.2 | Món bán chạy | Có · 1 nút, 1 nút không có onClick | Không có (JSX tĩnh) | Không có | Truy vấn: Dòng hóa đơn, Món | Không đồng bộ | `screens/F1-7-2.jsx` |
| F1.7.3 | Tồn kho tổng hợp và giá trị tồn | Có · 1 nút, 1 nút không có onClick | Không có (JSX tĩnh) | Không có | Truy vấn: phiếu kho, kiểm kê | Không đồng bộ | `screens/F1-7-3.jsx` |
| F1.7.4 | Kiểm soát thất thoát | Có · 1 nút, 1 nút không có onClick | State cục bộ (2 useState), không ghi | Không có | Truy vấn: nhiều phiếu (thiếu Đề nghị giảm giá) | Không đồng bộ | `screens/F1-7-4.jsx` |
| F1.7.5 | Thời gian ra món và món bị chặn | Có · 1 nút, 1 nút không có onClick | Không có (JSX tĩnh) | Không có | Truy vấn: Dòng order, Nhật ký gọi bị chặn | Không đồng bộ | `screens/F1-7-5.jsx` |
| F1.7.6 | Chốt báo cáo ngày | Có · 3 nút, 3 nút không có onClick | Không có (JSX tĩnh) | Không có | Báo cáo ngày đã chốt | Không đồng bộ | `screens/F1-7-6.jsx` |
| F1.8.1 | Đăng ký và đăng nhập tài khoản khách | Có · 6 nút, 4 nút không có onClick | State cục bộ (16 useState), không ghi | Không có | Tài khoản khách · ✗ Mã xác nhận SMS | Không đồng bộ | `screens/F1-8-1.jsx` |
| F1.8.2 | Tài khoản của tôi | Có · 7 nút, 0 nút không có onClick | State cục bộ (10 useState), không ghi | Không có | Tài khoản khách, Giao dịch điểm, Hóa đơn | Không đồng bộ | `screens/F1-8-2.jsx` |
| F1.8.3 | Ví voucher và đổi điểm | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | Voucher, Mẫu voucher (KT-22) | Không đồng bộ | `screens/F1-8-3.jsx` |
| F1.8.4 | Đặt bàn online | Có · 7 nút, 3 nút không có onClick | State cục bộ (14 useState), không ghi | Không có | Yêu cầu đặt bàn online | Không đồng bộ | `screens/F1-8-4.jsx` |
| F1.8.5 | Gọi món qua QR tại bàn | Có · 1 nút, 0 nút không có onClick | State cục bộ (3 useState), không ghi | Không có | Order, Dòng order | Không đồng bộ | `screens/F1-8-5.jsx` |
| F1.8.6 | Hồ sơ khách hàng | Có · 1 nút, 1 nút không có onClick | Không có (JSX tĩnh) | Không có | Tài khoản khách | Không đồng bộ | `screens/F1-8-6.jsx` |
| F1.8.7 | Chính sách điểm và hạng thành viên | Có · 3 nút, 3 nút không có onClick | Không có (JSX tĩnh) | Không có | Chính sách điểm, Hạng thành viên | Không đồng bộ | `screens/F1-8-7.jsx` |
| F1.8.8 | Mẫu voucher | Có · 3 nút, 3 nút không có onClick | Không có (JSX tĩnh) | Không có | Mẫu voucher | Không đồng bộ | `screens/F1-8-8.jsx` |
| F1.8.9 | Đợt phát voucher khách quen | Có · 2 nút, 2 nút không có onClick | Không có (JSX tĩnh) | Không có | Đợt phát voucher, Dòng đợt phát (KT-22) | Không đồng bộ | `screens/F1-8-9.jsx` |
| F1.8.10 | Báo cáo khách hàng thân thiết | Có · 1 nút, 1 nút không có onClick | Không có (JSX tĩnh) | Không có | Truy vấn: Tài khoản khách, Voucher, Giao dịch điểm | Không đồng bộ | `screens/F1-8-10.jsx` |

Tổng: 78 lá. Gọi API giả lập: 2. Chỉ có state cục bộ: 27. JSX tĩnh: 49. Lá cần thực thể mà README §8.5 chưa có (dấu ✗): 26.

**Trạng thái từng thành phần**

| Thành phần | Có | Một phần | Không | Ghi chú |
|---|---:|---:|---:|---|
| UI | 78 | – | 0 | Đủ 1:1 theo báo cáo trước |
| Business Logic | 0 | 2 (API giả lập) + 27 (chỉ state cục bộ) | 49 | State cục bộ không ghi đi đâu, tải lại là mất |
| Database thực tế | 0 | 2 (mock bộ nhớ, hằng số) | 76 | |
| Thực thể dự kiến trong §8.5 | 52 | – | 26 lá thiếu ít nhất một thực thể | KT-17 |
| **Mức đồng bộ** | **0 hoàn toàn** | **2 một phần** | **76 không đồng bộ** | |

## 2.2. Kiểm tra theo ba chiều

### Chiều 1: BFD → UI → Database

| Trường hợp | Số lá | Ví dụ |
|---|---:|---|
| Có trong BFD nhưng thiếu UI | 0 | – |
| Có UI nhưng chưa có xử lý | 76 | F1.1.3 "Gộp B07 vào B08" (`F1-1-3.jsx:141`), F1.5.2 "Tách thành 2 hóa đơn" (`F1-5-2.jsx:242`), F1.7.6 "Chốt và khóa" (`F1-7-6.jsx:31`), F1.3.3 "Ban hành phiếu" (`F1-3-3.jsx:114`), F1.4.4 "Lưu phiếu nhập" (`F1-4-4.jsx:168`) |
| Có UI và xử lý nhưng thiếu database | 27 | Lá có state cục bộ: F1.5.3 thanh toán chỉ `setDaTT(true)` (`F1-5-3.jsx:144`); F1.2.2 gửi món chỉ `setLac("cho-lam")` (`F1-2-2.jsx:286`) |
| Có database nhưng lưu sai | 1 | F1.1.1: đặt trước bị xóa (KT-04), phục vụ lưu ở bàn (KT-03), không mở order (KT-28) |
| Đủ thành phần nhưng sai nghiệp vụ | 2 | F1.1.1 (KT-04, 09, 10, 11); F1.0.1 (KT-11, 12) |
| Lá cần thực thể mà §8.5 chưa có | 26 | F1.4.3 Phiếu đề nghị nhập, F1.5.4 Đề nghị giảm giá, F1.6.3 Điều chuyển trong ca, F1.3.2 Đề xuất thời gian chuẩn… (KT-17) |

### Chiều 2: Database → UI → BFD

| Bảng.cột | Ghi ở | Hiển thị ở | Lá BFD có căn cứ | Nhận xét |
|---|---|---|---|---|
| `khuVuc.*` | Không (F1.0.3 tĩnh) | F1.1.1 chip khu | F1.0.3, F1.1.1 | F1.0.3, nơi lẽ ra ghi bảng này, không đọc/ghi nó (KT-28) |
| `ban.ma, soCho, lienKe` | Không | F1.1.1 | F1.0.3 | F1.0.3 hiển thị bản sao viết tay (`F1-0-3.jsx:101-140`) |
| `ban.trangThai, gioVao, soKhach` | `POST /ban/:ma/xep` | F1.1.1 | F1.1.1 (và F1.2.1, F1.1.3, F1.1.4, F1.5.1 lẽ ra cũng đọc) | Các màn khác không đọc (KT-28) |
| `ban.phucVu` | Không | F1.1.1 khối "Phục vụ" | F1.6.2, F1.6.3 (lịch ca) | Không có căn cứ ở danh mục bàn; sai chỗ (KT-03) |
| `ban.gioHen, datTruoc` | Bị xóa khi xếp | F1.1.1 | F1.1.2 | F1.1.2 không đọc (KT-04) |
| `ban.sapDen` | Không (hằng) | F1.1.1 biểu tượng, banner | QT-BG-02 | Suy diễn, lưu cứng, sai với P03 (KT-14) |
| `ban.ghep, ghepVoi` | Khi xếp | F1.1.1 "Ghép với …" | F1.1.1, QT-HD-10 | Lưu hai chiều, nhận trùng (KT-10) |
| `DAT_CAN_CHUYEN` | Khi xếp vãng lai | **Không màn nào** | F1.1.2 | Dữ liệu bị bỏ quên (KT-04) |
| `ROLES.leaves` | – | Menu ☰, `NoAccess` | BFD §3 | Khớp BFD §3 (kiểm lại cả 10 tài khoản) |
| `ROLES.crew` | – | F1.0.1 chọn người trực, `AppFrame` | QT-NV-07 | Chuỗi ghép; khu "Tầng 2" không có trong `khuVuc` (KT-13, 16) |
| `ROLES.notes` | – | Chuông thông báo | BFD §4 (các xử lý "báo …") | Không có thực thể Thông báo (KT-17) |

### Chiều 3: UI → Database → BFD

Chỉ F1.1.1 và F1.0.1 có trường nối với dữ liệu.

**F1.1.1**

| Thành phần UI | Nguồn / đích | Đúng? |
|---|---|---|
| Chip khu, đếm bàn trống | `GET /khu-vuc` (`soBanTrong` tính khi đọc) | ✔ |
| Thẻ bàn, màu trạng thái | `GET /ban` | ✔ nguồn; ✗ dữ liệu `sapDen`, `trangThai` (KT-08, 14) |
| Stepper số khách | Gửi `soKhach` | UI chặn < 1 (`Math.max(1, …)`), API không chặn (KT-09) |
| Ô "Khách đặt trước" | `ban.datTruoc` | Chỉ hiện một đặt trước mỗi bàn (KT-04) |
| Checkbox ghép bàn | Gửi `ghep[]` | ✔ UI không cho trùng; API nhận trùng (KT-10) |
| Khối "Phục vụ" | `ban.phucVu` | ✗ sai nguồn, lẽ ra là lịch ca (KT-03) |
| Nút "Danh sách chờ (1)" | Số viết cứng (`F1-1-1.jsx:103`) | ✗ không lấy từ dữ liệu (KT-29) |
| Nút "Chuyển yêu cầu VIP" | Không có `onClick` (`F1-1-1.jsx:169`) | ✗ BFD F1.1.1 yêu cầu (KT-29) |
| Nút "Xếp khách, mở order" | `POST /ban/:ma/xep` | ✗ đổi trạng thái bàn nhưng không tạo order (KT-28) |

**F1.0.1**

| Thành phần UI | Nguồn / đích | Đúng? |
|---|---|---|
| Tên đăng nhập, mật khẩu | `POST /auth/dang-nhap` | ✗ mật khẩu không được kiểm (KT-11) |
| Máy, người trực, PIN | `POST /auth/may` | ✗ người trực không kiểm theo lịch ca, PIN bỏ qua (KT-11) |
| Đổi mật khẩu | `POST /auth/doi-mat-khau` | ✗ luôn trả `ok` (KT-11) |

Chức năng trên UI không có căn cứ BFD: không phát hiện thêm. Bốn trang ngoài BFD đã được giải thích ở báo cáo trước: Trang chủ và Thực đơn thuộc BFD §3.9; KiemTraBfd và NotFound là trang nội bộ.

## 2.3–2.4. Truy vết chuỗi dữ liệu và thao tác

**Luồng "Xếp bàn"** (F1.1.1, thao tác Thêm/Cập nhật):

| Bước | Kết quả | Bằng chứng |
|---|---|---|
| 1. Người dùng thao tác | ✔ | `F1-1-1.jsx:285` |
| 2. UI gửi dữ liệu | ✔ `{soKhach, nhanDatTruoc, ghep}` | `services.js:26` |
| 3. Xử lý nhận dữ liệu | ✔ | `mock/index.js:31` |
| 4. Kiểm tra hợp lệ | ✗ Thiếu `soKhach`, vai người trực, sức chứa, mã ghép trùng | Phụ lục B, ca 4, 5, 9, 16 |
| 5. Gọi lưu trữ | ✔ bộ nhớ | `index.js:52-53` |
| 6. Ghi đúng bảng | ✗ Không có Order, Order–Bàn; đặt trước bị xóa | KT-04, 28 |
| 7. Ràng buộc | ✗ Nhiều ràng buộc không kiểm | KT-09, 10, 11 |
| 8. Trả kết quả | ✔ có `datCanChuyen` | Phụ lục B, ca 2 |
| 9. UI hiển thị | ✔ thông báo, tải lại sơ đồ | `F1-1-1.jsx:82-85` |
| 10. Trạng thái cuối đúng BFD | ✗ F1.2.1 (phục vụ) không nhận bàn mới; không có order để gọi món | KT-28 |

**Đọc:** F1.1.1 đọc đúng bảng. Các màn dùng chung dữ liệu bàn (F1.0.3, F1.1.2–F1.1.4, F1.2.1, F1.5.1) không đọc.

**Xóa:** không có thao tác xóa trong toàn hệ thống (cũng đúng với NFR-03 "không xóa cứng"). Nhưng **xóa ngầm** xảy ra khi UPDATE ghi đè `datTruoc` (KT-04).

**Nghiệp vụ nhiều bảng:** không có cài đặt (KT-02). Bảng tác động và thứ tự theo tài liệu:

| Nghiệp vụ | Bảng bị ảnh hưởng theo thứ tự | Cài đặt |
|---|---|---|
| Thanh toán (QT-HD-06) | Khoản thanh toán → Hóa đơn (`Đã thanh toán`) → Order (đóng) → Giữ tồn → Phiếu xuất bán / Lô (FEFO) → Bàn (`Chờ dọn`) → Phiếu cọc (`Đã trừ`) → Giao dịch điểm → Voucher (`Đã dùng`) | Không |
| Chuyển/gộp bàn (QT-BG-05) | Dòng order (đổi order) → Order (đóng order bị gộp) → Order–Bàn → Hóa đơn tạm (hủy) → Voucher (`Còn hiệu lực`) → Bàn nguồn (`Chờ dọn`) | Không |
| Tách bàn (QT-BG-13) | Order mới → Dòng order (tách số lượng, giữ giờ gọi, giá, trạng thái) → Giữ tồn (tách theo dòng) → Hóa đơn tạm (hủy) | Không |
| Gửi món (QT-BG-03) | Tồn khả dụng (đọc) → Dòng order → Giữ tồn → Món (`Tạm ngưng` nếu hết) → Nhật ký gọi bị chặn | Không |
| Nhập kho (QT-KH-01) | Phiếu nhập → Dòng nhập → Lô → Giá vốn bình quân (Nguyên liệu) → Món (mở bán lại) | Không |
| Kiểm kê (QT-KH-04) | Dòng kiểm kê (duyệt) → Phiếu điều chỉnh → Lô / tồn | Không |

## 2.5. Đồng bộ với kết quả BCNF

- **Các bảng sau phân rã chưa được triển khai.** Phân rã của `ban` (A2) đòi KHU_VUC, BAN, BAN_LIEN_KE, PHAN_CONG_KHU, DAT_BAN, ORDER, ORDER_BAN; mock chỉ có hai bảng.
- **Cùng một thông tin lưu ở nhiều nơi.** Nghiêm trọng nhất là phân công phục vụ:

| Nơi lưu | Giá trị |
|---|---|
| `db.js` `ban.phucVu` | 30 bản ghi; VIP là "Đinh Thu Hà" |
| `ROLES.phucvu.crew` (`bfd.js:210`) | "Đinh Thu Hà\|Phục vụ Tầng 2" |
| F1.6.2 `CA_KHU` (`F1-6-2.jsx:17`) | "B · Tầng 2" |
| F1.6.3 (`F1-6-3.jsx:87, 119`) | Hà ở "Tầng 2", điều chuyển sang Sân từ 20:15 |
| F1.6.5 (`F1-6-5.jsx:13`) | "Đinh Thu Hà · Phục vụ Tầng 2" |

  Năm nơi, hai tên khu khác nhau ("Tầng 2" và "Phòng VIP"), không nơi nào là nguồn gốc. Điều chuyển ở F1.6.3 không thể cập nhật bốn nơi còn lại (KT-03, 13, 16).
- **Tên nhân viên làm khóa.** "Trần Văn Nam" xuất hiện 25 lần trong 15 file; "Đỗ Minh Tuấn" 33 lần trong 16 file. Không có mã nhân viên, nên đổi tên hoặc trùng tên là sai dữ liệu (KT-16).
- **Ràng buộc phụ thuộc hàm bị mất:** "mỗi bàn tối đa một order mở" (QT-BG-01) không có nơi kiểm vì không có order.

## 2.6. Trạng thái và dữ liệu giữa các màn

Thử khi chạy: xếp vãng lai vào B09 bằng API (Phụ lục B, ca 2).

| Màn | Thấy B09 đang phục vụ? | Thấy đặt trước Anh Quang cần chuyển? |
|---|---|---|
| F1.1.1 | ✔ | Chỉ thấy trong thông báo ngay sau khi xếp |
| F1.1.2 Danh sách chờ | ✗ (JSX tĩnh) | ✗ (`GET /dat-ban` trả 404) |
| F1.2.1 Bàn trong khu vực | ✗ (JSX tĩnh, `F1-2-1.jsx` không import API) | – |
| F1.1.3, F1.1.4, F1.5.1 | ✗ | – |
| Nút "Danh sách chờ (1)" ở F1.1.1 | Vẫn ghi "(1)" | ✗ |

Kết luận: **màn F1.1.1 báo thành công, dữ liệu đã đổi, nhưng các màn khác hiển thị dữ liệu cũ** (KT-28).

## 2.7. Các dạng không đồng bộ khác

- **Có trong database nhưng UI hiển thị sai:** P03 hẹn 19:00 (còn 20 phút lúc 18:40) không có biểu tượng sắp đến, không có banner. B09 (19:15) có cả hai. Đã xem trên F1.1.1 bằng tài khoản quản lý ca (KT-14).
- **Trạng thái UI không khớp quy tắc:**
  - B13 có đặt 20:30 thì ở trạng thái `Đã đặt`, còn B09 có đặt 19:15 lại ở trạng thái `Trống`.
  - README §6 ghi "`Trống` → `Đã đặt` khi nhận đặt trước". Mẫu 06 ghi "phòng P02 chuyển `Đã đặt` cho tối 15/11", tức trạng thái gắn với ngày.
  - Trạng thái bàn lưu như một giá trị duy nhất không biểu diễn được các trường hợp trên (KT-08).
- **Chỉ chạy với dữ liệu mẫu:**
  - Giờ máy chủ gán cứng "18:40" (`index.js:47`).
  - Giờ màn lấy từ `meta.time` (`F1-1-1.jsx:9`), không phải giờ hệ thống.
  - Với dữ liệu thật, cảnh báo 60 phút và giờ vào sẽ sai.

## 2.8. Lỗi phát hiện ở Giai đoạn 2

KT-03, 04, 08, 09, 10, 11, 12, 13, 14, 16, 17, 27, 28, 29. Chi tiết ở Phần 7.

## 2.9. Điều kiện hoàn thành

| Điều kiện | Kết quả |
|---|---|
| Toàn bộ lá đã truy vết | ✔ 78/78 |
| Toàn bộ màn đã đối chiếu | ✔ 78/78; màn tĩnh được đánh giá ở mức "có nút, có xử lý, có nguồn dữ liệu" |
| Mọi bảng có mục đích | ✔ S1–S6 |
| Trường quan trọng truy vết | ✔ mọi cột của `ban`, `khuVuc`, `ROLES` |
| Luồng đọc/thêm/sửa/xóa | ✔ (chỉ có ở F1.1.1) |
| Nghiệp vụ nhiều bảng | ✔ đã ghi nhận là không có cài đặt |
| BCNF ảnh hưởng triển khai | ✔ |

---

# GIAI ĐOẠN 3 – KIỂM TRA CHÉO VÀ XÁC NHẬN CUỐI

## 3.1. Kiểm tra chéo database

Đọc lại `db.js` và `mock/index.js` theo một hướng mới: tìm mọi chỗ ghi (`Object.assign`, `push`), thay vì đi theo từng bảng.

| Chỗ ghi | Vị trí | Đã có trong GĐ1? |
|---|---|---|
| `DAT_CAN_CHUYEN.push` | `index.js:51` | Có |
| `Object.assign(t, …)` xóa `gioHen`, `datTruoc`, đặt `sapDen: false` | `index.js:52` | Có. Kiểm lại: `gioHen: undefined` cũng xóa giờ hẹn của bàn `Trống` có đặt muộn (ví dụ B14 nếu có đặt 22:00). Cùng nguyên nhân KT-04 |
| `Object.assign(g, …)` cho bàn ghép | `index.js:53` | Có. **Mới:** bàn ghép không nhận `soKhach` và không xóa `datTruoc`/`gioHen` của chính nó. Nếu bàn ghép có đặt trước (S09 hiện không có) thì đặt trước đó còn trên bàn đang phục vụ. Gộp vào KT-04, cùng nguyên nhân gốc |

Kiểm lại BCNF:

- **A1 (`khuVuc`):** giữ kết luận đạt. Không có FD nào khác có căn cứ.
- **A2 (`ban`):** tính lại `{khuVuc}+` sau khi thêm `ghepVoi`: vẫn là `{khuVuc, phucVu}`. Kết luận giữ nguyên.
- **B1:** kiểm lại căn cứ f2 bằng QT-HD-01 ("Hóa đơn lập từ order … không thêm hoặc bớt món"). Khẳng định đơn giá hóa đơn không độc lập với dòng order. Giữ kết luận.
- **B7, Định mức:** GĐ1 kết luận "đạt". Kiểm lại thấy khóa (maMon, maNL) không chứa được định mức "bản 3 chờ duyệt" cùng bản đang hiệu lực. BCNF vẫn đạt, nhưng **lược đồ không biểu diễn được nghiệp vụ**. Đã tách thành KT-18 (Medium). GĐ1 chỉ kiểm điều kiện superkey trên tập thuộc tính của §8.5 mà không đối chiếu với nội dung màn F1.3.4.
- **Lossless và dependency preservation** của 6 phân rã (A2, A4, B1, B3, B4, B5): kiểm lại theo Heath; mỗi phân rã có thuộc tính chung là khóa của một vế. Đạt.

## 3.2. Kiểm tra chéo BFD – UI – Database

Đi theo hướng ngược: từ **BFD §4 (xử lý tự động)** sang dữ liệu. GĐ2 chưa đi hướng này.

- 36 dòng xử lý tự động. Không dòng nào có cài đặt.
- Các xử lý này **cần 6 loại dữ liệu mà §8.5 không có thực thể**:
  - Thông báo (8 dòng "Báo …").
  - Giữ tồn theo nguyên liệu.
  - Giờ hết tồn khả dụng.
  - Lịch sử tạm ngưng/mở bán món.
  - Phiên trực máy.
  - Lỗi nhân viên (có thể là view).
- Các thực thể này được bổ sung vào KT-17. Lý do GĐ2 bỏ sót: ma trận GĐ2 đi theo lá, mà xử lý tự động không phải lá.

Đi theo hướng **UI → BFD §3 (bảng tài khoản)**: so 10 tài khoản trong `ROLES` với BFD §3. Khớp hoàn toàn. Kết luận "khớp" ở báo cáo trước được giữ.

## 3.3. Giao diện và nội dung hiển thị

Báo cáo trước đã rà 78 màn, popup, modal, tab, responsive 768/375 px và chính tả (146 lỗi, đã sửa 141). Lần này chỉ kiểm thêm theo hướng dữ liệu:

- **KT-13 (văn bản, thuật ngữ):** tên khu thứ ba không thống nhất.
  - "Tầng 2" xuất hiện 15 lần trong 8 file: F1.6.2, F1.6.3, F1.6.5, F1.7.1 ("Tầng 2 VIP (P01–P04)"), `ROLES.crew`.
  - "Phòng VIP" ở F1.1.1, F1.0.3, F1.8.4.
  - F1.0.3 dùng "Tầng 1 trong nhà", db dùng "Tầng 1".
  - Lỗi VB-07 của báo cáo trước chỉ sửa ở F1.0.3, F1.8.4 và trang chủ; các màn nhân viên (F1.6.x) và tài liệu (BFD F1.0.3, QT-NV-06, NV04 §4, tổng quan) vẫn dùng "Tầng 2". Nguyên nhân gốc: tên khu là chuỗi tự do, không tham chiếu danh mục.
- **KT-14 (trạng thái, cảnh báo):** thiếu cảnh báo sắp đến của P03.
- **KT-29 (trạng thái):** "Danh sách chờ (1)" viết cứng.
- **Ảnh tham chiếu:** không có, nên không đối chiếu được form đặt bàn, thẻ món, khu vực bếp, trạng thái đơn, thời gian và cảnh báo với ảnh. Ghi ở Phần 8.

## 3.4. Luồng thực tế (Phụ lục B)

| Luồng | Kết quả |
|---|---|
| Thành công: xếp B09 vãng lai | ✔ ghi được; ✗ mất đặt trước |
| Thất bại: ghép bàn đang phục vụ | ✔ 409, không ghi một phần |
| Dữ liệu không hợp lệ: số khách −5 | ✗ nhận |
| Thiếu dữ liệu: không gửi số khách | ✗ nhận |
| Dữ liệu trùng: ghép S09 hai lần | ✗ nhận, `ghep = ["S09","S09"]`; 12 khách vào 8 chỗ |
| Điều kiện nghiệp vụ: phòng VIP không có phiên quản lý ca | ✗ xếp được P02 99 khách |
| Trạng thái đặc biệt: bàn `Đã đặt` với `nhanDatTruoc: true` | ✔ nhận; API tin cờ của client, không đối chiếu khách |
| Đăng nhập sai mật khẩu | ✗ đăng nhập được (đã biết, CN-49) |
| Người trực không có ca | ✗ nhận (đã biết, CN-42) |
| Xóa | Không có luồng xóa |
| Nhiều bảng (thanh toán, chuyển bàn) | Không chạy được: không có cài đặt |

## 3.5. Lỗi liên đới, mang tính hệ thống

| Nguyên nhân gốc | Lỗi phát sinh |
|---|---|
| **G1.** Chưa có backend và CSDL | KT-01, KT-02, KT-27, KT-28 |
| **G2.** Bảng `ban` gom 5 thực thể (bàn, đặt bàn, order, phân công, nhóm ghép) | KT-03, KT-04, KT-08, KT-10, KT-14, KT-15 |
| **G3.** Dữ liệu tham chiếu bằng chuỗi tự do thay cho khóa (tên khu, tên người, chuỗi ca) | KT-13, KT-16, KT-03 (phần tên người) |
| **G4.** Lược đồ §8.5 chưa có thuộc tính và khóa | KT-05, 06, 07, 17, 18, 19, 20, 21, 22, 23, 24, 31, 32 |
| **G5.** Tài liệu tự mâu thuẫn | KT-08 (README §6 với mẫu 01), KT-19 (§8.5 với BFD F1.4.10), KT-20 (NV04 §4 với §8.5), KT-30 (NFR-07 với F1.0.6), KT-13 (BFD/QT-NV-06 với db) |

Phạm vi ảnh hưởng của G2 đã được dò hết: mọi chỗ đọc `ban.*` (`F1-1-1.jsx`, `mock/index.js`) và mọi màn hiển thị trạng thái bàn (F1.0.3, F1.1.1–F1.1.4, F1.2.1, F1.5.1).

## 3.6. Kiểm tra lại các kết luận đã đạt

| Kết luận trước | Kiểm lại | Kết quả |
|---|---|---|
| GĐ1: Định mức đạt BCNF | Đối chiếu F1.3.4 | Giữ "đạt BCNF", thêm KT-18. Nguyên nhân bỏ sót ghi ở 3.1 |
| GĐ1: `xepBan` nguyên tử | Đọc lại thứ tự lệnh, thử lỗi giữa chừng | Giữ |
| GĐ1: `khuVuc` đạt BCNF | Tìm FD khác | Giữ |
| Báo cáo trước: CN-05 "ghép bàn đã sửa, API kiểm liền kề và trạng thái" | Thử mã trùng | **Sửa lại:** API chưa kiểm trùng mã ghép (KT-10). Lần sửa trước chỉ thử ghép hai bàn khác nhau |
| Báo cáo trước: CN-17 "xếp vãng lai xong thì nhắc chuyển đặt trước" | Kiểm dữ liệu sau khi xếp | **Bổ sung:** chỉ có lời nhắc; dữ liệu đặt trước không đọc lại được (KT-04) |
| Báo cáo trước: `ROLES` khớp BFD §3 | So lại 10 tài khoản | Giữ |

## 3.7. Độ bao phủ

| Hạng mục | Tổng số | Đã kiểm tra | Đạt | Không đạt | Chưa xác minh |
|---|---:|---:|---:|---:|---:|
| Nhánh lá BFD | 78 | 78 | 0 | 78 (2 một phần) | 0 |
| Màn hình UI | 78 | 78 | 0 về dữ liệu (78 có giao diện) | 78 | 0 |
| Chức năng có xử lý dữ liệu (endpoint) | 6 | 6 | 2 (`GET /khu-vuc`, `GET /ban`) | 4 | 0 |
| Bảng database đang chạy | 6 | 6 | 2 | 2 | 2 (không phải dữ liệu nghiệp vụ) |
| Quan hệ database đang chạy | 5 | 5 | 5 không mồ côi | 5 không có ràng buộc thực thi | 0 |
| Thực thể dự kiến (§8.5) | 48 | 48 | 0 | 26 lá thiếu thực thể | 36 chưa đủ thuộc tính |
| Hạng mục BCNF (20 quan hệ phân tích + 36 thực thể chưa đủ thuộc tính) | 56 | 56 | 8 | 10 (gồm 4 có điều kiện) | 38 |
| Luồng nghiệp vụ (use case UC-01…18) | 18 | 18 | 0 | 18 (UC-01, UC-02 một phần) | 0 |
| Xử lý tự động BFD §4 | 36 | 36 | 0 | 36 | 0 |

Đã kiểm tra 100% không có nghĩa là đạt 100%: không hạng mục nào đạt trọn.

---

# PHẦN 7 – DANH SÁCH LỖI TỔNG HỢP

Cột "Loại":

- **TT** là lỗi thực tế trong mã hoặc dữ liệu.
- **TK** là vấn đề thiết kế trong tài liệu.
- **TTin** là thiếu thông tin.

Cột "GĐ" là giai đoạn phát hiện. Cột "Quan hệ" ghi mã lỗi của báo cáo trước nếu trùng phạm vi.

| ID | Mức | Loại | Thành phần | Vị trí | Mô tả | Bằng chứng | GĐ | Quan hệ |
|---|---|---|---|---|---|---|---|---|
| KT-01 | Critical | TTin | Database | Toàn repo | Không có DBMS, schema, migration, backend. Yêu cầu "database phải đạt BCNF" không kiểm được trên triển khai thật. Dữ liệu chỉ ở bộ nhớ trình duyệt | `client.js:13`, `db.js:1-2`, `CLAUDE.md` | 1 | Nguyên nhân gốc G1 |
| KT-02 | Critical | TTin | Business logic, Database | NFR-04; QT-HD-06, BG-05, BG-13, BG-03, KH-01, KH-04 | Không có giao dịch nhiều bảng nào: thanh toán, chuyển/gộp/tách bàn, gửi món giữ tồn, nhập kho, kiểm kê. Không kiểm được commit/rollback | `F1-5-3.jsx:144` chỉ `setDaTT(true)`; `F1-1-3.jsx:141`, `F1-1-4.jsx:157`, `F1-4-4.jsx:168` không có `onClick` | 1 | Phát sinh từ KT-01 |
| KT-03 | High | TT + TK | Database `ban.phucVu` | `db.js:12-49`; NV01 §5 dòng "Danh mục bàn" | Phục vụ lưu theo bàn, đa trị, bằng tên. FD `khuVuc → phucVu` vi phạm BCNF; đúng nghiệp vụ là (khu, ngày, ca, giờ) → phục vụ theo lịch ca (QT-NV-06). Điều chuyển F1.6.3 phải sửa 14 bản ghi | Phân tích A2; F1.1.1 khối "Phục vụ" | 1 | G2, G3 |
| KT-04 | High | TT | Database `ban.datTruoc`, `DAT_CAN_CHUYEN` | `index.js:12, 50-53` | Đặt bàn nhúng trong bàn: mỗi bàn một đặt trước, trái QT-BG-02. Xếp vãng lai xóa đặt trước khỏi bàn; bản lưu `DAT_CAN_CHUYEN` không route nào đọc. Bàn ghép không xóa `datTruoc` của chính nó | Phụ lục B, ca 1–3: B09 mất "Anh Quang · 6 khách · 19:15"; `GET /dat-ban` trả 404 | 1, bổ sung ở 3 | CN-17 (bổ sung) |
| KT-05 | High | TK | Lược đồ: Dòng hóa đơn | README §8.5 dòng "Hóa đơn – Dòng order" | Lưu `đơn giá` trong khi `maDongOrder → đơn giá` (QT-TD-01). Vi phạm BCNF, rủi ro lệch giá giữa các hóa đơn tách | Phân tích B1 | 1 | G4 |
| KT-06 | High | TK | Lược đồ: Dòng order | README §8.5 dòng "Order – Món" | Mô hình n–n Order–Món cho khóa (order, món), không đủ khi gọi cùng món nhiều lần. "Lượng đang giữ tồn" đa trị theo nguyên liệu (QT-KH-06), vi phạm 1NF. `slTinh` suy diễn | Phân tích B2 | 1 | G4 |
| KT-07 | Medium | TK | Lược đồ: Dòng nhập, Lô hàng | README §8.5; NV02 §4 | Mã lô và hạn sử dụng lưu ở cả Dòng nhập và Lô. `maLo → maNL, HSD` vi phạm BCNF nếu một mã lô nhập nhiều lần. Hàng tươi không có lô nên khóa (phiếu, lô) không dùng được | Phân tích B3 | 1 | G4 |
| KT-08 | High | TT + TK | Database `ban.trangThai`; README §6; mẫu 01, 06 | `db.js:26, 30`; README dòng "Bàn" ở §6 | Trạng thái bàn lưu như giá trị duy nhất, không theo thời gian. B09 có đặt nhưng `Trống`, B13 có đặt thì `Đã đặt`. README nói nhận đặt là sang `Đã đặt`; mẫu 06 "Đã đặt cho tối 15/11". Không có quy tắc khi nào bàn có đặt trước chuyển `Đã đặt`. Giờ lưu không có ngày | Phụ lục B, ca 1; trang F1.1.1 | 2 | G2, G5 |
| KT-09 | Medium | TT | API `POST /ban/:ma/xep` | `index.js:31-55` | Không kiểm miền `soKhach` (âm, thiếu, vượt sức chứa kể cả sau ghép); giờ vào gán cứng "18:40" | Phụ lục B, ca 4, 5, 9 | 1 | Hợp đồng API cho backend |
| KT-10 | Medium | TT | API ghép bàn; `ban.ghep/ghepVoi` | `index.js:41-53` | Nhận mã ghép trùng. Quan hệ ghép lưu hai chiều (thông tin suy diễn) | Phụ lục B, ca 16: `ghep:["S09","S09"]`, 12 khách vào 8 chỗ | 1, sửa kết luận ở 3 | CN-05 (sửa kết luận) |
| KT-11 | High | TT | API `/auth/*`, `/ban/:ma/xep` | `index.js:16-25, 31` | Mật khẩu không kiểm; người trực không kiểm theo lịch ca; đổi mật khẩu luôn `ok`; xếp bàn không kiểm vai và phiên (P02 xếp được khi không có token) | Phụ lục B, ca 9, 12–14 | 1 | Đã ghi nhận phần backend của CN-03, CN-42, CN-44, CN-49. Không tính là lỗi mới; xác minh lại bằng thực thi |
| KT-12 | High | TT | `ROLES`, token | `bfd.js:188-228`; `index.js:19` | Tài khoản khóa theo vai trò, không theo người. Hai quản lý ca dùng chung `quanly` (Bùi Thanh Sơn không có tài khoản). Token `mock-<vai>` không mang danh tính người, nên không ghi được "người thực hiện" (NFR-03, QT-NV-07) | `PERSONAS.qlA` → `P2R.qlA = "quanly"` (`bfd.js:244`) | 1 | G3 |
| KT-13 | Medium | TT + TK | Dữ liệu khu vực | `bfd.js:210`; `F1-6-2.jsx:17`; `F1-6-3.jsx:87, 119, 128`; `F1-6-5.jsx:13`; `F1-7-1.jsx:209`; `F1-0-3.jsx:31`; BFD F1.0.3; QT-NV-06; NV04 §4 | Khu thứ ba là "Tầng 2" (15 lần, 8 file) hoặc "Phòng VIP" (db); khu một là "Tầng 1 trong nhà" hoặc "Tầng 1". Không có khóa ngoại tới `khuVuc` | Grep | 3 | VB-07 sửa chưa hết; G3 |
| KT-14 | Medium | TT | `ban.sapDen` | `db.js:26, 48` | Thuộc tính suy diễn lưu cứng và sai: P03 hẹn 19:00 (20 phút) không có `sapDen`, nên F1.1.1 không hiện biểu tượng, không có banner cho tiệc VIP sắp đến. Banner chỉ lấy bàn đầu tiên (`find`) | Trang F1.1.1 khu VIP: "P03 · Hẹn 19:00", banner rỗng | 2 | G2 |
| KT-15 | Low | TT | `ban` theo trạng thái | `db.js:19-44` | 8 bàn `Đang phục vụ` thiếu giờ vào và số khách; B04 `Chờ thanh toán` thiếu số khách. Không có ràng buộc theo trạng thái | `db.js` | 1 | G2 |
| KT-16 | Medium | TT | `ROLES.crew`, `who.shift`, `PERSONAS`, tên người trong JSX | `bfd.js:10-25, 188-228` | Chuỗi ghép "Tên\|Vai", "Ca B · 16:00–24:00" (vi phạm 1NF; `maCa → giờ` vi phạm BCNF). Tên người làm khóa: "Trần Văn Nam" 25 lần trong 15 file, "Đỗ Minh Tuấn" 33 lần trong 16 file | Grep | 1, 2 | G3 |
| KT-17 | High | TK | Lược đồ §8.5 | README §8.5 | 26/78 lá và nhiều xử lý tự động ở BFD §4 cần thực thể chưa có, gồm: Phiếu đề nghị nhập, Phiếu trả NCC, Đề nghị giảm giá, Đề xuất thời gian chuẩn, Điều chuyển trong ca, Phiên trực máy, Thiết bị, Định biên/Vị trí, Danh sách chờ, Order–Bàn, Bàn liền kề, Hạng mục và ảnh decor, Lịch sử đặt phòng, Thông báo, Mã SMS, NCC–Nguyên liệu, Ngày lễ, Dòng hoàn, Lịch sử tạm ngưng, Giữ tồn | Ma trận 2.1 cột "Thực thể dự kiến" (dấu ✗); 3.2 | 2, bổ sung ở 3 | G4 |
| KT-18 | Medium | TK | Lược đồ: Định mức | README §8.5; BFD F1.3.4 | Khóa (món, nguyên liệu) không chứa được nhiều phiên bản định mức (đang hiệu lực, chờ duyệt) | `F1-3-4.jsx` "bản 3 chờ duyệt"; `bfd.js:199` | 3 | G4; bỏ sót ở GĐ1 |
| KT-19 | Medium | TK | Lược đồ: Dòng kiểm kê | README §8.5 với BFD F1.4.10 | Lưu `chênh lệch` (suy diễn), vi phạm BCNF. §8.5 thiếu lô và lượng đang giữ mà BFD có. Thiếu CHECK người duyệt khác người đếm | Phân tích B4 | 1 | G4, G5 |
| KT-20 | Medium | TK | Lược đồ: Tài khoản, Nhân viên, Lịch ca | NV04 §4 với README §8.5, §9 | Tài khoản có một "vai trò" (NV04 §4), mâu thuẫn quan hệ n–n Phân quyền (§8.5, QT-NV-01). "Vị trí" ở cả hồ sơ và lịch ca; chưa rõ có phụ thuộc hàm không | Phân tích B6, B7 | 1 | G5 |
| KT-21 | Medium | TK | Lược đồ: Lịch ca | QT-NV-02, 06; F1.6.3 | Khu và vai đổi trong ca, nên không phụ thuộc vào (NV, ngày, ca). Ràng buộc "đúng một phụ trách bàn mỗi ca", "không trùng giờ hai ca" cần CHECK hoặc trigger, không biểu diễn được bằng khóa | Phân tích B6 | 1 | G4 |
| KT-22 | Low | TK | Lược đồ: Voucher, Dòng đợt phát | README §8.5; F1.8.8 | `nguồn phát`, `hạn dùng` có thể suy từ mẫu; `maTK` lặp giữa Voucher và Dòng đợt phát | Phân tích B5 | 1 | G4 |
| KT-23 | Low | TK | Lược đồ: đầu phiếu Hóa đơn, Chốt ca, Tài khoản khách; Khoản thanh toán | NV03 §5, NV05 §6, BFD F1.5.3 | Thuộc tính suy diễn (ngày kinh doanh, bàn, tổng tiền, tiền thừa, điểm hiện có) chưa được quyết định là cột sinh, snapshot hay view | Phân tích B8 | 1 | G4 |
| KT-24 | Low | TK | Lược đồ: Dòng order | QT-TD-01, QT-BG-09 | `(món, giờ gọi) → giá lúc gọi, hạn ra món`. Snapshot chưa được ghi là phi chuẩn hóa có chủ đích; đề xuất FK `maGiaBan` | Phân tích B2 | 1 | G4 |
| KT-25 | Low | TK | Khóa thông minh | F1.0.3 "Tiền tố mã bàn"; QT-HD-03 "khu P"; mẫu 02 mã lô `BHN-261114` | Mã mang nghĩa: đổi khu phải đổi mã bàn; phụ thu dựa trên tiền tố thay vì `khuVuc.loai`; hai lô cùng hàng cùng ngày trùng mã | `F1-0-3.jsx:66-68`; mẫu 02 | 1 | – |
| KT-26 | Medium | TT | Mock `khuVuc`, `ban` với F1.0.3 | `db.js:5-50` với `F1-0-3.jsx` | Mock thiếu tiền tố, trạng thái dùng của khu, mã QR, trạng thái dùng của bàn. Trộn trạng thái danh mục với trạng thái vận hành | So sánh cột | 1 | – |
| KT-27 | Medium | TT | UI 76 màn | `screens/*.jsx` | 182/277 nút không có `onClick` (một số là submit trong form). Gồm mọi nút ghi, duyệt, chốt, xuất file | Phụ lục A | 2 | CN-47 (phần còn lại). Không tính là lỗi mới, chỉ định lượng lại |
| KT-28 | High | TT | Đồng bộ giữa màn; Order | F1.1.1 với F1.0.3, F1.1.2–F1.1.4, F1.2.1, F1.5.1 | Chỉ F1.1.1 đọc/ghi mock; các màn cùng dữ liệu bàn viết cứng nên không thấy thay đổi. "Xếp khách, mở order" không tạo order, nên F1.2.2 không có order để gọi món | 2.6; `F1-2-1.jsx` không import API | 2 | G1 |
| KT-29 | Medium | TT | F1.1.1 | `F1-1-1.jsx:103, 169` | "Danh sách chờ (1)" viết cứng, không đổi sau khi phát sinh đặt cần chuyển. "Chuyển yêu cầu VIP" không có xử lý dù BFD F1.1.1 yêu cầu | Đọc mã; Phụ lục B, ca 2 | 2 | – |
| KT-30 | Low | TK | NFR-07 với F1.0.6 | README §10; BFD F1.0.6 | NFR-07 ghi "tham số chung đặt trong một tệp cấu hình", nhưng F1.0.6 là form danh mục sửa tham số, có "Nhật ký thay đổi". Chưa rõ nơi lưu nên không có thực thể | `F1-0-6.jsx` | 3 | G5 |
| KT-31 | Medium | TK | Lược đồ: Phụ kiện đã chọn | README §8.5; BFD F1.1.6 | Phụ kiện ngoài bảng giá không có trong Phụ kiện decor nên không có khóa ngoại. Cần cột tên tự do, giá đề nghị, trạng thái duyệt, mã phụ kiện được rỗng | Phân tích B7 | 1 | G4 |
| KT-32 | Low | TK | Lược đồ: khóa các bảng liên kết | README §8.5 | Chưa nêu khóa của Khoản thanh toán (nhiều khoản cùng phương thức), Dòng đóng quán (cần gồm việc) | Phân tích B7 | 1 | G4 |

**Số lỗi theo mức:** Critical 2 · High 9 · Medium 14 · Low 7 · **Tổng 32**.

**Lỗi tính lại từ báo cáo trước:** KT-11 và KT-27. Chúng được ghi để Master Checklist đầy đủ, không phải lỗi mới.

---

# PHẦN 8 – NHỮNG VẤN ĐỀ CHƯA XÁC MINH

| Nội dung | Nguyên nhân | Cần gì | Ảnh hưởng đến kết luận |
|---|---|---|---|
| Schema thực tế, kiểu SQL, FK enforcement, ON DELETE/UPDATE, index, view, trigger | Không có DBMS | Backend và script tạo CSDL | Không kết luận được "database đạt" ở mức triển khai |
| Transaction, rollback, đồng thời (NFR-04, 05) | Không có cài đặt | Backend | 6 giao dịch ở 2.4 chưa kiểm được |
| SQL injection, parameterized query, N+1 | Không có SQL | Backend | – |
| BCNF của 36 thực thể | Tài liệu chưa liệt kê thuộc tính | Từ điển dữ liệu hoặc ERD chốt | Kết luận toàn cục chỉ là "còn vi phạm, phần lớn chưa đủ căn cứ" |
| `ten → ma` của khu vực; quy tắc duy nhất của mã lô; vị trí NV có đổi theo ca không; mẫu voucher một hay nhiều nguồn; số ngày hiệu lực của mẫu có được sửa không | Tài liệu không nói | Hỏi nhóm hoặc chủ quán, ghi vào QT | Quyết định B3, B5, B6 là vi phạm hay đạt |
| Lệch ảnh dữ liệu giữa `GET /khu-vuc` và `GET /ban` khi nhiều người dùng | Mock một người dùng | Backend nhiều phiên | Có thể đếm bàn trống sai |
| Đối chiếu với hai ảnh giao diện | Không có ảnh | Hai ảnh tham chiếu | Phần 3.3 chỉ dựa trên báo cáo trước và kiểm theo dữ liệu |
| Độ tương phản màu (WCAG) | Báo cáo trước chưa đo; lần này không thuộc trọng tâm | Công cụ đo | Phần UI/UX còn để mở |

---

# PHẦN 9 – KẾT LUẬN TỔNG THỂ

| Tiêu chí | Đánh giá | Căn cứ |
|---|---|---|
| 1. Mức hoàn thiện Database | **Chưa có.** Chỉ có mock 2 bảng trong bộ nhớ cho 1/78 lá; lược đồ khái niệm có 48 thực thể chưa chốt thuộc tính và thiếu thực thể cho 26 lá | KT-01, KT-17 |
| 2. Mức đạt BCNF | **Không đạt.** 2/6 cấu trúc đang chạy không đạt 1NF; 4 quan hệ thiết kế vi phạm chứng minh được, 4 vi phạm có điều kiện; 2 quan hệ và 36 thực thể chưa đủ căn cứ. Đã có phương án phân rã lossless, bảo toàn phụ thuộc cho 6 quan hệ | Phần 1.9 |
| 3. Đồng bộ BFD – UI – Database | **Thấp.** UI đủ 78/78, xử lý dữ liệu 2/78, lưu trữ 1/78 (bộ nhớ). 0 lá đồng bộ hoàn toàn | Ma trận 2.1 |
| 4. Business logic | Quy tắc ở UI F1.1.1 tốt (QT-BG-01, 02, ghép liền kề). API không lặp lại kiểm tra (KT-09, 10, 11); giao dịch nghiệp vụ chưa có (KT-02) | Phụ lục B |
| 5. UI/UX | Khá: báo cáo trước đã sửa 141/146 lỗi. Còn thuật ngữ khu vực (KT-13) và cảnh báo phụ thuộc dữ liệu (KT-14, 29) | Phần 3.3 |
| 6. Toàn hệ thống | **Bản mẫu giao diện hoàn chỉnh, chưa có hệ thống thông tin.** Phù hợp giai đoạn khảo sát (CLAUDE.md), nhưng chưa đáp ứng yêu cầu "database đạt BCNF" | – |

**Thứ tự ưu tiên khắc phục**

1. **Critical:**
   - KT-01: chọn DBMS, viết từ điển dữ liệu cho 48 thực thể cùng các thực thể bổ sung (KT-17), dựng schema theo các phân rã ở 1.9.
   - KT-02: cài đặt 6 giao dịch ở 2.4 trong transaction.
2. **High:**
   - KT-03, 04, 08: tách `ban` theo A2.
   - KT-05, 06: sửa Dòng hóa đơn, Dòng order theo B1, B2.
   - KT-17: bổ sung thực thể.
   - KT-12: tài khoản theo người.
   - KT-11: kiểm quyền ở API.
   - KT-28: nối các màn dùng chung dữ liệu bàn vào API.
3. **Medium:**
   - KT-13, 16: danh mục khu và nhân viên dùng mã, không dùng tên.
   - KT-07, 18, 19, 20, 21, 31: chốt khóa và phiên bản trong lược đồ.
   - KT-09, 10, 14, 26, 29: sửa mock và F1.1.1.
   - KT-27: tiếp tục CN-47.
4. **Low:** KT-15, 22, 23, 24, 25, 30, 32. Ghi quyết định snapshot hay view cho từng thuộc tính suy diễn; bỏ khóa thông minh.

---

## Phụ lục A. Quét tự động 78 màn

- Script: đọc `frontend/src/data/bfd.js` và từng `screens/F1-x-y.jsx`.
- Đếm: `from "../api"`, `useState`, `<button`, và `<button` không có `onClick`.
- Kết quả:
  - 2 màn gọi API giả lập.
  - 27 màn chỉ có state cục bộ.
  - 49 màn JSX tĩnh.
  - 277 nút, trong đó 182 nút không có `onClick`. Số này gồm cả nút submit trong `<form onSubmit>` ở F1.0.1, F1.8.1, F1.8.4, nên số nút thật sự không có xử lý nhỏ hơn một chút.

## Phụ lục B. Ca thử API giả lập (chạy trong trình duyệt, 12/12/2026)

Gọi `mockRequest` trực tiếp, bỏ qua giao diện, để kiểm lớp xử lý như backend tương lai.

| # | Yêu cầu | Kết quả |
|---|---|---|
| 1 | `GET /ban?khuVuc=T1` → B09 | `trangThai: trong, gioHen: 19:15, sapDen: true, datTruoc: {Anh Quang, 6}` |
| 2 | `POST /ban/B09/xep {soKhach: 4}` | 200, `datCanChuyen: {Anh Quang, 6, 19:15}` |
| 3 | `GET /ban` → B09 sau xếp; `GET /dat-ban` | B09 không còn `datTruoc`, `gioHen`; `GET /dat-ban` → 404 "Giả lập chưa có" |
| 4 | `POST /ban/B12/xep {soKhach: -5}` | 200, `soKhach: -5` |
| 5 | `POST /ban/B14/xep {}` | 200, không có `soKhach` |
| 6 | `GET /ban?khuVuc=VIP` → P03 | `dat, gioHen: 19:00`, **không có** `sapDen` |
| 7 | `POST /ban/S02/xep {ghep: ["S03"]}` (S03 đang phục vụ) | 409 |
| 8 | `GET` S02 sau lỗi | Vẫn `trong`: không ghi một phần |
| 9 | `POST /ban/P02/xep {soKhach: 99}` không token | 200, 99 khách vào phòng 12 chỗ |
| 10 | `POST /ban/B13/xep {soKhach: 1, nhanDatTruoc: true}` | 200, đặt trước bị xóa, không lưu ai đã nhận |
| 11 | `GET /khu-vuc` | Đếm bàn trống tính đúng theo dữ liệu sau thử |
| 12 | `POST /auth/dang-nhap {hung.pq, "x"}` | 200, `token: mock-chuquan` |
| 13 | `POST /auth/may {thungan, "Người không có ca", ""}` | 200 |
| 14 | `POST /auth/doi-mat-khau {}` | 200 `{ok: true}` |
| 15 | `POST /ban/B05/xep {ghep: ["B06","B06"]}` | 409 vì B06 đang phục vụ (chưa thử được trùng mã) |
| 16 | `POST /ban/S05/xep {soKhach: 12, ghep: ["S09","S09"]}` | 200, `ghep: ["S09","S09"]`, S05 + S09 = 8 chỗ |
| 17 | Mở F1.1.1 bằng tài khoản quản lý ca, chọn khu Phòng VIP | "P03 · Đã đặt · Hẹn 19:00", không banner; console không lỗi |

Sau khi thử, trang được tải lại để mock về dữ liệu ban đầu.
