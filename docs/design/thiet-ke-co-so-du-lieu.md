# Thiết kế cơ sở dữ liệu *(bản đề xuất)*

> Bản thiết kế dữ liệu mức logic, suy ra từ hồ sơ khảo sát ở [docs/survey](../survey/README.md). Căn cứ chính gồm:
>
> - danh sách ứng viên thực thể và quan hệ n–n (README §8.5)
> - tập trạng thái (README §3)
> - dữ liệu đầu vào, đầu ra và quy tắc nghiệp vụ của NV01–NV05
> - các xử lý tự động trong [BFD §4](../survey/bfd-phan-ra-chuc-nang.md), theo bản BFD 78 form (có F1.4.15 Phiếu điều chỉnh kho và F1.6.10 Đăng ký ca mong muốn)
> - số liệu của mẫu 01–06
> - mô hình tài khoản trên nhánh `docs/giao-dien-he-thong`: tài khoản cá nhân và tài khoản máy có người trực (QT-NV-07, 08), thành viên đăng nhập bằng số điện thoại và mật khẩu, đặt bàn online không cần tài khoản (QT-KQ-01, 07), món bán chạy hiển thị (QT-BC-06, QT-KQ-09). Các quy tắc này đang là *(đề xuất)* và chưa vào `main`
>
> Tên bảng, tên cột và các lựa chọn ghi *(đề xuất)* là phương án của nhóm, cần chốt lại trước khi vẽ ERD chính thức. Script tạo bảng đã có ở [db/schema.sql](../../db/schema.sql) (mục 1.7); nhóm chốt khác phương án trong bản này thì sửa cả script. Mỗi mục ghi rõ quy tắc làm căn cứ để tiện đối chiếu.

## 1. Quy ước thiết kế

### 1.1. Hệ quản trị và kiểu dữ liệu

Kiểu dữ liệu ghi theo SQL Server. Dùng PostgreSQL thì đổi như sau:

- `nvarchar` → `varchar`
- `datetime2` → `timestamp`
- `bit` → `boolean`
- chỉ mục có điều kiện `WHERE` → partial index

| Loại dữ liệu | Kiểu | Ghi chú |
| --- | --- | --- |
| Khóa chính | `int identity` | Khóa thay thế, cột tên `id`. Mã nghiệp vụ (số phiếu, mã món) đặt ở cột riêng có ràng buộc duy nhất. |
| Mã nghiệp vụ, số phiếu | `varchar(30)` | Ví dụ `OD-20261114-031`. Riêng tiền tố `ĐC-` có chữ Đ nên cột số phiếu điều chỉnh dùng `nvarchar`. |
| Tên, ghi chú, lý do | `nvarchar(n)` | Tiếng Việt có dấu. |
| Tiền | `decimal(12,0)` | Đồng, không có phần lẻ (NFR-08). |
| Giá vốn | `decimal(14,2)` | Giá vốn bình quân có phần lẻ, ví dụ 12.222,22 đồng/chai (QT-KH-01). |
| Số lượng kho, định mức | `decimal(12,3)` | Ví dụ 0,3 kg mực mỗi đĩa. |
| Thời điểm | `datetime2(0)` | Chính xác đến giây. |
| Ngày, giờ | `date`, `time(0)` | |
| Cờ | `bit` | |
| Trạng thái | `nvarchar(30)` + `CHECK` | Giá trị viết đúng tên trạng thái trong tài liệu khảo sát để dễ đối chiếu (mục 5). |

### 1.2. Đặt tên

- Tên bảng và tên cột là tiếng Việt không dấu, viết thường, nối bằng dấu gạch dưới: `don_goi_mon`, `gia_luc_goi`.
- Không đặt bảng tên `order` vì trùng từ khóa SQL, dùng `don_goi_mon`.
- Khóa ngoại đặt tên `<bảng được tham chiếu>_id`. Khi một bảng tham chiếu cùng một bảng nhiều lần thì thêm vai trò vào tên, ví dụ `nguoi_lap_id` và `nguoi_duyet_id` cùng trỏ về `nhan_vien`.
- Mọi cột "người làm" đều trỏ về `nhan_vien.id`, không trỏ về tài khoản. Lý do: tài khoản có thể bị khóa, còn hồ sơ nhân viên thì giữ mãi.

### 1.3. Ngày kinh doanh

Ngày kinh doanh chạy từ 06:00 hôm nay đến 05:59 hôm sau. Các bảng chứng từ đều có cột `ngay_kd` riêng, ghi một lần khi lập và không suy lại từ thời điểm. Lý do:

- Báo cáo lọc theo `ngay_kd` mà không phải tính lại.
- Hóa đơn thanh toán lúc 00:30 ngày 15/11 vẫn thuộc ngày 14/11 (QT-BC-01).
- Mốc 06:00 là tham số (`tham_so.MOC_NGAY_KD`). Đổi mốc thì không làm sai dữ liệu cũ.

Hàm dùng chung: `ngay_kd(t) = CAST(DATEADD(hour, -6, t) AS date)`.

### 1.4. Không xóa cứng và truy vết (NFR-03)

- **Không xóa cứng** order, hóa đơn, phiếu kho, chấm công. Muốn bỏ thì đổi trạng thái (`Đã hủy`, `Đã đóng`) hoặc lập chứng từ điều chỉnh tham chiếu chứng từ gốc.
- Danh mục (món, nguyên liệu, nhân viên, bàn) không xóa. Dừng dùng thì đổi trạng thái (`Ngừng kinh doanh`, `Đã nghỉ`, `dang_dung = 0`).
- Chứng từ cần duyệt có đủ bộ cột truy vết: `nguoi_lap_id`, `thoi_diem_lap`, `ly_do`, `nguoi_duyet_id`, `thoi_diem_duyet`.
- Mọi bảng danh mục có thêm bốn cột `tao_boi`, `tao_luc`, `sua_boi`, `sua_luc`. Để gọn, các bảng ở mục 3 không liệt kê lại bốn cột này.
- Thay đổi trên danh mục (đổi giá, đổi định mức, đổi quyền) còn được ghi vào `nhat_ky_thao_tac`, gồm dữ liệu cũ và mới.
- **Ngoại lệ:** dữ liệu cá nhân của khách được xóa khi khách xóa tài khoản (NFR-10, QT-KQ-01), xem mục 3.8.

### 1.5. Số chứng từ

Định dạng chung là `<tiền tố>-<yyyyMMdd>-<số thứ tự trong ngày>`. Ngày trong số chứng từ là ngày kinh doanh.

| Tiền tố | Chứng từ | Nguồn |
| --- | --- | --- |
| `OD-` | Order | Mẫu 01 |
| `HD-` | Hóa đơn (4 chữ số thứ tự) | Mẫu 03 |
| `PN-` | Phiếu nhập kho | Mẫu 02 |
| `HH-` | Phiếu hủy lô hết hạn | Mẫu 02 |
| `HC-` | Phiếu hủy hàng tươi cuối ngày | Mẫu 02 |
| `ĐC-` | Phiếu điều chỉnh kho: điều chỉnh tồn sau kiểm kê, sửa chứng từ kho ghi sai (F1.4.15) | Mẫu 02 |
| `HT-` | Phiếu hoàn tiền | Mẫu 03 |
| `TC-` | Phiếu thu cọc decor | Mẫu 06 |
| `DP-` | Đặt phòng VIP | Mẫu 06 |
| `YCD-` | Yêu cầu decor | Mẫu 06 |
| `XD-` | Phiếu xuất vật tư decor | Mẫu 06 |
| `DOICA-` | Phiếu đổi ca | Mẫu 04 |
| `KM-` | Chương trình giảm giá (mã danh mục, không theo ngày) | Mẫu 03 |
| `DB-` | Đặt bàn thường | *(đề xuất)* |
| `XH-` | Phiếu xuất hủy hàng hỏng | *(đề xuất)* |
| `TNCC-` | Phiếu trả nhà cung cấp | *(đề xuất)* |
| `HCO-` | Phiếu hoàn cọc decor | *(đề xuất, tránh trùng `HC-` của phiếu hủy cuối ngày)* |
| `KK-` | Biên bản kiểm kê | *(đề xuất)* |
| `CC-` | Phiếu chốt ca | *(đề xuất)* |
| `DNN-` | Phiếu đề nghị nhập hàng | *(đề xuất)* |
| `BHG-` | Phiếu ban hành giá | *(đề xuất)* |
| `DPV-` | Đợt phát voucher | *(đề xuất)* |

### 1.6. Ký hiệu trong bảng cột

| Ký hiệu | Nghĩa |
| --- | --- |
| PK | Khóa chính |
| FK → `bang` | Khóa ngoại trỏ tới `bang.id` |
| UQ | Duy nhất |
| NN | Không được trống |
| CK | Ràng buộc kiểm tra (`CHECK`) |
| *(cache)* | Cột lưu sẵn giá trị tính được, cập nhật trong cùng giao dịch với dữ liệu gốc (mục 6.4) |
| *(dẫn xuất)* | Giá trị tính được từ các cột khác hoặc bảng khác. **Không lưu** trong bảng để bảng đạt BCNF; đọc qua view `v_<tên bảng>` (mục 12) |

### 1.7. Bản cài đặt SQLite

Nhóm cài đặt cơ sở dữ liệu bằng SQLite. Mã nằm ở [db/schema.sql](../../db/schema.sql) (103 bảng, view, trigger) và [db/seed.sql](../../db/seed.sql) (danh mục và kịch bản mẫu 01–06). Cần SQLite 3.37 trở lên.

**Đổi kiểu dữ liệu**

| Kiểu trong tài liệu này | Kiểu SQLite |
| --- | --- |
| `int`, `bigint`, `smallint`, `tinyint`, `bit`, tiền `decimal(12,0)` | `INTEGER` |
| Giá vốn `decimal(14,2)`, số lượng `decimal(12,3)`, tỷ lệ | `REAL`, làm tròn 2 hoặc 3 chữ số mỗi lần ghi |
| `varchar`, `nvarchar`, ngày, giờ, thời điểm | `TEXT`: thời điểm `'YYYY-MM-DD HH:MM:SS'`, ngày `'YYYY-MM-DD'`, giờ `'HH:MM'` |

**Khác với bản logic**

| Mục | Bản logic | Bản SQLite |
| --- | --- | --- |
| Khóa dòng khi giữ tồn, thanh toán | `UPDLOCK`, `rowversion` | `BEGIN IMMEDIATE` cho mọi giao dịch ghi; `phien_ban` là `INTEGER` do ứng dụng tăng |
| Thủ tục nghiệp vụ (mục 7) | Thủ tục lưu trữ | Ứng dụng tự viết, vì SQLite không có thủ tục lưu trữ |
| Cột cache (mục 6.4) | Ứng dụng cập nhật | Trigger tự cập nhật khi ghi `giao_dich_kho`, `giu_ton`, `dong_hoa_don`, `giao_dich_diem`, `dong_nhap`, `dong_xuat`, `huy_mon`, `tra_lai_do_uong`, `dong_dot_phat`, tính lại từ nguồn chứ không cộng dồn. Trigger trên `giao_dich_kho` cũng tự tính giá vốn bình quân, kể cả khi điều chỉnh số lượng hoặc đơn giá của phiếu nhập. Sửa thẳng cột cache khác nguồn bị chặn |
| Khóa chứng từ (1.4, 6.3) | Phân quyền, `INSTEAD OF` | Trigger: chứng từ lập ở trạng thái đầu, chỉ tới trạng thái cuối bằng `UPDATE`, sau đó không sửa; nhật ký chỉ thêm; chặn xóa chứng từ và danh mục |
| Định dạng ngày giờ | Kiểu `date`, `datetime2`, `time` | CHECK `date(x) IS x`, `datetime(x) IS x`, `HH:MM`, `YYYY-MM` trên mọi cột ngày giờ |
| Thuộc tính dẫn xuất: `so_luong_tinh`, `luong_con_giu`, `chenh_lech`, `tong_cong`, `tong_phai_tra`, `thanh_tien`… | Không lưu (mục 12) | Không lưu; view `v_<tên bảng>` tính ra (`v_dong_order`, `v_hoa_don`…) |
| `giao_dich_kho.ton_sau` | Cột lưu | Bỏ, tính trong view `v_the_kho` |
| Hàm `fn_duoc_thao_tac` (mục 6.6) | Hàm trong cơ sở dữ liệu | View `v_phan_ca_khung_gio` cho khung giờ thực của ca; ứng dụng ghép điều kiện |
| Ngày kinh doanh | `CAST(DATEADD(hour, -6, t) AS date)` | `date(t, '-6 hours')` |

**Ứng dụng phải nhớ**

- Mỗi kết nối phải chạy [db/ket-noi.sql](../../db/ket-noi.sql) ngay khi mở: bật `PRAGMA foreign_keys = ON` (SQLite tắt khóa ngoại theo mặc định và theo từng kết nối), `trusted_schema = OFF`, và dừng nếu khóa ngoại chưa bật. Trigger không tự kiểm được việc này.
- Chứng từ lập ở trạng thái đầu (`Tạm`, `Nháp`, `Chờ duyệt`, `Chờ nhận`, `Chưa chốt`, `Chờ xác nhận`, `Đang giữ`), ghi đủ dòng, rồi mới `UPDATE` sang trạng thái cuối. Trigger kiểm điều kiện ở bước chuyển, và chặn thêm, sửa dòng sau trạng thái cuối.
- Thứ tự ghi trong một giao dịch:
  - Thanh toán: ghi `khoan_thanh_toan` trước, rồi mới đổi hóa đơn sang `Đã thanh toán`. Trigger kiểm tra tổng tiền ở bước đổi trạng thái.
  - Xuất bán và xuất hao hụt: cập nhật `giu_ton.luong_da_xuat` trước, rồi mới ghi `giao_dich_kho`. Làm ngược lại thì ràng buộc tồn sổ sách ≥ lượng đang giữ sẽ chặn.
  - Hóa đơn: thêm dòng hóa đơn trước, rồi mới ghi số tiền giảm giá và phụ thu.

## 2. Tổng quan

### 2.1. Danh sách bảng theo nhóm

Tổng cộng 103 bảng. Cột "Làm chủ" là hệ thống con được tạo và sửa dữ liệu, theo README §6.

| Nhóm | Bảng | Số bảng | Thành viên | Làm chủ |
| --- | --- | ---: | --- | --- |
| 3.1 Danh mục và hệ thống | `tham_so`, `khu_vuc`, `ban`, `ban_lien_ke`, `ca_lam_viec`, `vi_tri`, `dinh_bien`, `phuong_thuc_tt`, `nhat_ky_thao_tac`, `thong_bao` | 10 | Chung | Quản lý |
| 3.2 Nhân viên | `nhan_vien`, `tai_khoan`, `vai_tro`, `phan_quyen`, `thiet_bi`, `vi_tri_nhan_may`, `luot_truc_may`, `phieu_dang_ky_ca`, `dong_dang_ky_ca`, `lich_ca_tuan`, `phan_ca`, `dieu_chuyen_trong_ca`, `phieu_doi_ca`, `danh_sach_dong_quan`, `dong_dong_quan`, `cham_cong` | 16 | TV2 | Quản lý |
| 3.3 Thực đơn | `nhom_mon`, `mon`, `phieu_ban_hanh_gia`, `gia_ban`, `dinh_muc`, `nhat_ky_trang_thai_mon`, `de_xuat_thoi_gian_chuan` | 7 | TV1 | Quản lý |
| 3.4 Kho | `nguyen_lieu`, `quy_doi_dvt`, `nha_cung_cap`, `ncc_nguyen_lieu`, `lo_hang`, `phieu_de_nghi_nhap`, `dong_de_nghi_nhap`, `phieu_nhap`, `dong_nhap`, `phieu_xuat`, `dong_xuat`, `bien_ban_kiem_ke`, `dong_kiem_ke`, `phieu_dieu_chinh`, `dong_dieu_chinh`, `giu_ton`, `giao_dich_kho`, `nhat_ky_het_ton` | 18 | TV1 | Kho |
| 3.5 Bàn, đặt bàn và decor | `dat_ban`, `goi_decor`, `vat_tu_goi`, `hang_muc_goi_decor`, `phu_kien_decor`, `yeu_cau_decor`, `yc_decor_phu_kien`, `lich_su_doi_decor`, `viec_decor`, `phan_cong_decor`, `hang_muc_decor`, `anh_xac_nhan_decor` | 12 | TV1 | Thu ngân (bàn thường), Quản lý (phòng VIP, decor) |
| 3.6 Gọi món | `don_goi_mon`, `order_ban_ghep`, `lich_su_ban_order`, `dong_order`, `dong_order_tach`, `huy_mon`, `tra_lai_do_uong`, `nhat_ky_goi_bi_chan` | 8 | TV1 | Phục vụ |
| 3.7 Hóa đơn và thanh toán | `chuong_trinh_giam_gia`, `ctgg_nhom_mon`, `ctgg_mon`, `phu_thu`, `phu_thu_khu_vuc`, `ngay_le`, `hoa_don`, `dong_hoa_don`, `khoan_thanh_toan`, `de_nghi_giam_gia`, `phieu_hoan_tien`, `dong_hoan`, `phieu_thu_coc`, `phieu_hoan_coc`, `phieu_chot_ca`, `dong_chot_ca` | 16 | TV2 | Thu ngân |
| 3.8 Khách hàng thân thiết | `tai_khoan_khach`, `chinh_sach_diem`, `hang_thanh_vien`, `nguong_hang`, `lich_su_hang`, `giao_dich_diem`, `mau_voucher`, `voucher`, `dot_phat_voucher`, `dong_dot_phat`, `ma_xac_nhan_sms` | 11 | TV2 | Khách hàng, Quản lý |
| 3.9 Báo cáo | `bao_cao_ngay`, `bao_cao_ngay_pttt`, `ghi_chu_bao_cao`, `ds_ban_chay`, `dong_ds_ban_chay` | 5 | TV2 | Quản lý |

**Thay đổi so với ứng viên thực thể ở README §8.5:**

- **Yêu cầu đặt bàn online** gộp vào bảng `dat_ban`, phân biệt bằng `kenh = 'Web'`. Đặt online và đặt qua điện thoại có cùng vòng đời và cùng người xác nhận (QT-KQ-07), tách hai bảng sẽ phải viết hai lần mọi kiểm tra trùng bàn.
- **Phiếu xuất và hủy** cùng **phiếu xuất vật tư decor** dùng chung bảng `phieu_xuat`, phân biệt bằng cột `loai`.
- **Ca** trong README tương ứng hai bảng:
  - `ca_lam_viec`: danh mục ca A, ca B, ca kho, ca bếp trưởng.
  - `phan_ca`: từng dòng lịch ca.
- **Bảng thêm mới:** `giu_ton`, `giao_dich_kho`, `lich_su_ban_order`, `huy_mon`, `tra_lai_do_uong`, `de_nghi_giam_gia`, `nhat_ky_thao_tac` cùng một số bảng nhỏ khác. Các bảng này cần để thực hiện quy tắc giữ tồn (QT-KH-06), thẻ kho (YC-KH-05) và truy vết (NFR-03).

### 2.2. Sơ đồ quan hệ tổng quát giữa các nhóm

Chỉ vẽ các bảng trung tâm của mỗi nhóm. Chi tiết từng nhóm ở mục 2.3.

```mermaid
erDiagram
    ban ||--o{ don_goi_mon : "phục vụ"
    dat_ban |o--o| don_goi_mon : "nhận bàn"
    dat_ban ||--o| yeu_cau_decor : "kèm"
    don_goi_mon ||--|{ dong_order : "gồm"
    mon ||--o{ dong_order : "được gọi"
    mon ||--o{ dinh_muc : "định mức"
    nguyen_lieu ||--o{ dinh_muc : "dùng cho"
    dong_order ||--o{ giu_ton : "giữ"
    nguyen_lieu ||--o{ giu_ton : "bị giữ"
    don_goi_mon ||--o{ hoa_don : "lập"
    hoa_don ||--|{ dong_hoa_don : "gồm"
    dong_order ||--o{ dong_hoa_don : "tính vào"
    hoa_don ||--o{ khoan_thanh_toan : "trả bằng"
    hoa_don ||--o{ giao_dich_kho : "xuất bán"
    nguyen_lieu ||--o{ giao_dich_kho : "thẻ kho"
    yeu_cau_decor ||--o{ phieu_thu_coc : "cọc"
    phieu_thu_coc }o--o| hoa_don : "trừ vào"
    tai_khoan_khach |o--o{ hoa_don : "tích điểm"
    tai_khoan_khach ||--o{ voucher : "sở hữu"
    voucher |o--o| hoa_don : "áp vào"
    nhan_vien ||--o{ phan_ca : "lịch ca"
    phan_ca ||--o| cham_cong : "chấm công"
    phan_ca ||--o{ phieu_chot_ca : "chốt ca"
```

### 2.3. Sơ đồ quan hệ từng nhóm

**Thực đơn và kho (TV1)**

```mermaid
erDiagram
    nhom_mon ||--o{ mon : ""
    mon ||--o{ de_xuat_thoi_gian_chuan : ""
    mon ||--o{ gia_ban : ""
    phieu_ban_hanh_gia ||--|{ gia_ban : ""
    mon ||--o{ dinh_muc : ""
    nguyen_lieu ||--o{ dinh_muc : ""
    nguyen_lieu ||--o{ quy_doi_dvt : ""
    nha_cung_cap ||--o{ ncc_nguyen_lieu : ""
    nguyen_lieu ||--o{ ncc_nguyen_lieu : ""
    nha_cung_cap ||--o{ phieu_nhap : ""
    phieu_nhap ||--|{ dong_nhap : ""
    nguyen_lieu ||--o{ dong_nhap : ""
    dong_nhap ||--o| lo_hang : "tạo lô"
    nguyen_lieu ||--o{ lo_hang : ""
    phieu_xuat ||--|{ dong_xuat : ""
    lo_hang |o--o{ dong_xuat : "(nguyen_lieu_id, ma_lo)"
    bien_ban_kiem_ke ||--|{ dong_kiem_ke : ""
    dong_kiem_ke ||--o| phieu_dieu_chinh : ""
    phieu_dieu_chinh ||--|{ dong_dieu_chinh : ""
    dong_dieu_chinh |o--o{ giao_dich_kho : ""
    phieu_nhap |o--o{ phieu_dieu_chinh : "sửa"
    phieu_xuat |o--o{ phieu_dieu_chinh : "sửa"
    nguyen_lieu ||--o{ giao_dich_kho : ""
    lo_hang |o--o{ giao_dich_kho : "(nguyen_lieu_id, ma_lo)"
    lo_hang |o--o{ dong_kiem_ke : "(nguyen_lieu_id, ma_lo)"
    phieu_de_nghi_nhap ||--|{ dong_de_nghi_nhap : ""
```

**Bàn, gọi món và decor (TV1)**

```mermaid
erDiagram
    khu_vuc ||--o{ ban : ""
    ban ||--o{ ban_lien_ke : ""
    ban |o--o{ dat_ban : ""
    tai_khoan_khach |o--o{ dat_ban : "đặt online"
    dat_ban ||--o| yeu_cau_decor : ""
    goi_decor ||--o{ yeu_cau_decor : ""
    goi_decor ||--o{ vat_tu_goi : ""
    goi_decor ||--o{ hang_muc_goi_decor : ""
    yeu_cau_decor ||--o{ yc_decor_phu_kien : ""
    phu_kien_decor |o--o{ yc_decor_phu_kien : ""
    yeu_cau_decor ||--o{ lich_su_doi_decor : ""
    yeu_cau_decor ||--o| viec_decor : ""
    viec_decor ||--o{ phan_cong_decor : ""
    viec_decor ||--|{ hang_muc_decor : ""
    viec_decor ||--o{ anh_xac_nhan_decor : ""
    viec_decor ||--o| phieu_xuat : "xuất vật tư"
    ban ||--o{ don_goi_mon : ""
    ban |o--o{ don_goi_mon : "ghép"
    don_goi_mon ||--o{ lich_su_ban_order : ""
    don_goi_mon ||--|{ dong_order : ""
    dong_order ||--o{ huy_mon : ""
    dong_order ||--o{ tra_lai_do_uong : ""
    dong_order ||--o{ giu_ton : ""
    dong_order ||--o{ dong_order_tach : "tách ra"
    don_goi_mon ||--o{ nhat_ky_goi_bi_chan : ""
```

**Hóa đơn, nhân viên, khách hàng và báo cáo (TV2)**

```mermaid
erDiagram
    don_goi_mon ||--o{ hoa_don : ""
    hoa_don ||--|{ dong_hoa_don : ""
    hoa_don ||--o{ khoan_thanh_toan : ""
    phuong_thuc_tt ||--o{ khoan_thanh_toan : ""
    chuong_trinh_giam_gia |o--o{ hoa_don : ""
    chuong_trinh_giam_gia ||--o{ ctgg_nhom_mon : ""
    chuong_trinh_giam_gia ||--o{ ctgg_mon : ""
    don_goi_mon ||--o{ de_nghi_giam_gia : ""
    hoa_don ||--o{ phieu_hoan_tien : ""
    phieu_hoan_tien ||--|{ dong_hoan : ""
    yeu_cau_decor ||--o{ phieu_thu_coc : ""
    phieu_thu_coc ||--o| phieu_hoan_coc : ""
    phan_ca ||--o| phieu_chot_ca : ""
    phieu_chot_ca ||--|{ dong_chot_ca : ""
    nhan_vien |o--o| tai_khoan : "tài khoản cá nhân"
    tai_khoan ||--o{ thiet_bi : "máy gắn thiết bị"
    thiet_bi ||--o{ luot_truc_may : "máy cụ thể"
    nhan_vien ||--o{ luot_truc_may : "người trực"
    bao_cao_ngay ||--o| ds_ban_chay : "lập sau chốt"
    ds_ban_chay ||--|{ dong_ds_ban_chay : ""
    mon ||--o{ dong_ds_ban_chay : ""
    tai_khoan ||--o{ phan_quyen : ""
    vai_tro ||--o{ phan_quyen : ""
    lich_ca_tuan ||--|{ phan_ca : "theo tuần của ngày"
    nhan_vien ||--o{ phieu_dang_ky_ca : ""
    phieu_dang_ky_ca ||--|{ dong_dang_ky_ca : ""
    phan_ca ||--o{ dieu_chuyen_trong_ca : ""
    danh_sach_dong_quan ||--|{ dong_dong_quan : ""
    tai_khoan_khach }o--|| hang_thanh_vien : ""
    chinh_sach_diem ||--|{ nguong_hang : ""
    hang_thanh_vien ||--o{ nguong_hang : ""
    tai_khoan_khach ||--o{ giao_dich_diem : ""
    mau_voucher ||--o{ voucher : ""
    dot_phat_voucher ||--|{ dong_dot_phat : ""
    bao_cao_ngay ||--|{ bao_cao_ngay_pttt : ""
```

## 3. Chi tiết các bảng

### 3.1. Danh mục và hệ thống (Chung, BFD F1.0)

#### `tham_so`: tham số hệ thống (F1.0.6, NFR-07)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `ma` | `varchar(40)` | PK | Mã tham số |
| `gia_tri` | `nvarchar(100)` | NN | Giá trị dạng chuỗi |
| `kieu` | `varchar(10)` | CK `so`, `gio`, `chuoi` | Để form kiểm tra khi nhập |
| `mo_ta` | `nvarchar(200)` | | |

Giá trị khởi tạo theo tài liệu khảo sát:

| Tham số | Mã | Giá trị | Quy tắc |
| --- | --- | --- | --- |
| Giờ mở cửa | `GIO_MO_CUA` | 10:00 | |
| Giờ đóng cửa | `GIO_DONG_CUA` | 24:00 | |
| Giờ đóng bếp | `GIO_DONG_BEP` | 23:30 | |
| Mốc ngày kinh doanh | `MOC_NGAY_KD` | 06:00 | |
| Giữ đặt bàn (phút) | `PHUT_GIU_DAT_BAN` | 15 | QT-BG-02 |
| Giữ phòng VIP có cọc (phút) | `PHUT_GIU_PHONG_VIP_CO_COC` | 60 | QT-BG-02 |
| Khung chặn đặt trùng (giờ) | `GIO_KHUNG_DAT_TRUNG` | 2 | QT-BG-02 |
| Cảnh báo bàn sắp có đặt (phút) | `PHUT_CANH_BAO_DAT_TRUOC` | 60 | QT-BG-02 |
| Ngưỡng giảm giá quản lý ca được duyệt (%) | `NGUONG_GIAM_GIA_QLC` | 20 | QT-HD-02 |
| Ngưỡng chênh lệch kiểm kê (%) | `NGUONG_KK_TY_LE` | 2 | QT-KH-04 |
| Ngưỡng chênh lệch kiểm kê (đồng) | `NGUONG_KK_GIA_TRI` | 200000 | QT-KH-04 |
| Ngưỡng chênh lệch chốt ca báo chủ quán (đồng) | `NGUONG_CHOT_CA` | 50000 | QT-HD-07 |
| Giờ khóa danh sách đóng quán | `GIO_KHOA_DONG_QUAN` | 02:00 | QT-NV-04 |
| Đi muộn sau (phút) | `PHUT_DI_MUON` | 10 | QT-NV-03 |
| Đổi màu vàng ở (% thời gian chuẩn) | `TY_LE_CANH_BAO_VANG` | 80 | QT-BG-09 |
| Dòng QR chờ xác nhận báo quản lý ca (phút) | `PHUT_CHO_XAC_NHAN_QR` | 5 | QT-KQ-08 |
| Đặt bàn online cách giờ hẹn tối thiểu (phút) | `PHUT_DAT_ONLINE_TOI_THIEU` | 60 | QT-KQ-07 |
| Tỷ lệ cọc decor (%) | `TY_LE_COC_DECOR` | 50 | QT-BG-11 |
| Mốc hủy được hoàn cọc (giờ trước giờ đến) | `GIO_HUY_HOAN_COC` | 24 | QT-BG-11 |
| Decor xong trước giờ đến (phút) | `PHUT_DECOR_XONG_TRUOC` | 30 | QT-BG-12 |
| Làm tròn tổng phải trả (đồng) | `DON_VI_LAM_TRON` | 1000 | QT-HD-08 |

Tham số lưu trong bảng, không đặt trong tệp cấu hình, để chủ quán sửa được ở F1.0.6; NFR-07 đã sửa theo cách này. Trigger `trg_tham_so_sua` chỉ cho chủ quán sửa và bắt ghi `sua_boi`, `sua_luc`; `trg_tham_so_nhat_ky` tự ghi giá trị cũ, mới vào `nhat_ky_thao_tac`.

#### `khu_vuc`: khu vực (F1.0.3)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma` | `varchar(10)` | UQ, NN | `T1` tầng 1, `SAN` sân trước, `T2` tầng 2 |
| `ten` | `nvarchar(50)` | NN | |
| `loai_xep` | `nvarchar(10)` | NN, CK `Thường`, `VIP` | Quyết định ai được xếp bàn (QT-BG-01): `Thường` do thu ngân phụ trách bàn, `VIP` do quản lý ca |
| `la_phong_rieng` | `bit` | NN | Bàn thuộc khu này chịu phụ thu phòng riêng (QT-HD-03) |
| `dang_dung` | `bit` | NN | |

#### `ban`: bàn (F1.0.3)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma` | `varchar(10)` | UQ, NN | B01–B16, S01–S10, P01–P04 |
| `khu_vuc_id` | `int` | FK → `khu_vuc`, NN | |
| `so_cho` | `tinyint` | NN, CK > 0 | Số chỗ tiêu chuẩn |
| `ma_qr` | `varchar(40)` | UQ, NN | Mã QR cố định của bàn (QT-KQ-08), sinh ngẫu nhiên để khách không đoán được mã bàn khác |
| `trang_thai` | `nvarchar(30)` | NN, CK tập trạng thái bàn | `Trống`, `Đã đặt`, `Đang phục vụ`, `Chờ thanh toán`, `Chờ dọn` |
| `dang_dung` | `bit` | NN | Bàn hỏng hoặc dẹp đi thì `0`, không xóa |

#### `ban_lien_ke`: bàn ghép được với nhau (NV01 §5)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `ban_id` | `int` | PK, FK → `ban` | |
| `ban_lien_ke_id` | `int` | PK, FK → `ban`, CK > `ban_id` | Lưu một chiều, bàn id nhỏ trước (B05–B06), để một cặp chỉ có một dòng. View `v_ban_lien_ke` trả cả hai chiều |

#### `ca_lam_viec`: ca làm việc (F1.0.4)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma` | `varchar(10)` | UQ, NN | `A`, `B`, `KHO`, `BEP_TRUONG` |
| `ten` | `nvarchar(50)` | NN | |
| `gio_bat_dau` | `time(0)` | NN | 10:00, 16:00, 07:00, 14:00 |
| `gio_ket_thuc` | `time(0)` | NN | 16:00, 00:00, 15:00, 23:30 |
| `qua_nua_dem` | `bit` | *(dẫn xuất)* | `1` khi giờ kết thúc ≤ giờ bắt đầu, như ca B kết thúc 00:00. Không lưu, đọc qua `v_ca_lam_viec` |
| `vi_tri_id` | `int` | FK → `vi_tri` | Trống: ca áp dụng mọi vị trí (ca A, ca B). Có giá trị: ca theo vị trí (ca kho cho thủ kho, ca bếp trưởng) |

#### `vi_tri`: vị trí công việc

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma` | `varchar(20)` | UQ, NN | |
| `ten` | `nvarchar(50)` | NN | Chủ quán, Quản lý ca, Thu ngân, Phục vụ, Bếp trưởng, Phụ bếp, Pha chế, Thủ kho, Bảo vệ ([Tổng quan §4](../survey/00-tong-quan-quan-nhau.md)) |

Vị trí là chức danh công việc. Vai trò ở `vai_tro` là quyền dùng hệ thống. Hai khái niệm khác nhau: ví dụ vị trí Phụ bếp và Pha chế đều được cấp vai trò Bếp và bar.

#### `dinh_bien`: định biên tối thiểu (F1.0.4, QT-NV-02)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `ca_lam_viec_id` | `int` | PK, FK → `ca_lam_viec` | |
| `vi_tri_id` | `int` | PK, FK → `vi_tri` | |
| `loai_ngay` | `nvarchar(15)` | PK, CK `Thường`, `Cuối tuần` | Cuối tuần là thứ Sáu đến Chủ nhật |
| `so_toi_thieu` | `tinyint` | NN | Ví dụ ca B, Phục vụ, Cuối tuần = 7 |

#### `phuong_thuc_tt`: phương thức thanh toán (F1.0.5)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma` | `varchar(10)` | UQ, NN | `TM`, `CK`, `THE`, `VI` |
| `ten` | `nvarchar(50)` | NN | Tiền mặt, Chuyển khoản, Thẻ, Ví điện tử |
| `la_tien_mat` | `bit` | NN | Dùng khi chốt ca (QT-HD-07) |
| `bat_buoc_ma_gd` | `bit` | NN | Chuyển khoản và thẻ phải ghi mã giao dịch (QT-HD-04) |
| `ngan_hang` | `nvarchar(100)` | | Tài khoản nhận chuyển khoản để sinh QR (F1.0.5). Hóa đơn (F1.5.3) và phiếu thu cọc (F1.5.7) sinh QR với tài khoản này, nội dung là số chứng từ |
| `so_tai_khoan` | `varchar(30)` | | |
| `chu_tai_khoan` | `nvarchar(100)` | | |
| `dang_dung` | `bit` | NN | |

CK: ba cột tài khoản nhận cùng có hoặc cùng trống; phương thức tiền mặt không có tài khoản nhận.

#### `nhat_ky_thao_tac`: nhật ký thao tác chung (NFR-03)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `bigint` | PK | |
| `thoi_diem` | `datetime2(0)` | NN | |
| `nhan_vien_id` | `int` | FK → `nhan_vien` | Người thực hiện; trên tài khoản máy là người trực (QT-NV-07). Trống khi là xử lý tự động của hệ thống |
| `tai_khoan_id` | `int` | FK → `tai_khoan` | Tài khoản đã đăng nhập: tài khoản cá nhân, hoặc tài khoản máy nào |
| `bang` | `varchar(40)` | NN | Tên bảng bị tác động |
| `ban_ghi_id` | `int` | NN | |
| `hanh_dong` | `nvarchar(20)` | NN | `Thêm`, `Sửa`, `Đổi trạng thái`, `Đăng nhập`... |
| `du_lieu_cu` | `nvarchar(max)` | | JSON các cột trước khi đổi |
| `du_lieu_moi` | `nvarchar(max)` | | JSON các cột sau khi đổi |
| `ly_do` | `nvarchar(200)` | | |

Nhật ký này bổ sung cho các bảng nghiệp vụ, không thay thế chúng. Hủy món, giảm giá, hoàn tiền và chênh lệch kiểm kê vẫn có bảng riêng để báo cáo thất thoát truy vấn được (QT-BC, F1.7.4).

#### `thong_bao`: thông báo trên app (YC-BG-06, YC-KQ-06)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `bigint` | PK | |
| `nhan_vien_id` | `int` | FK → `nhan_vien` | Người nhận là nhân viên |
| `tai_khoan_khach_id` | `int` | FK → `tai_khoan_khach` | Người nhận là khách |
| `loai` | `nvarchar(30)` | NN | `Bàn mới`, `Món đã xong`, `Món trễ hạn`, `Dòng QR chờ xác nhận`, `Kết quả đặt bàn`, `Decor chưa xong`... |
| `noi_dung` | `nvarchar(300)` | NN | |
| `bang_lien_quan`, `ban_ghi_lien_quan_id` | | | Để bấm vào thông báo thì mở đúng bàn, đúng dòng order |
| `thoi_diem` | `datetime2(0)` | NN | |
| `da_doc` | `bit` | NN | |

CK: đúng một trong hai cột `nhan_vien_id`, `tai_khoan_khach_id` có giá trị.

### 3.2. Nhân viên (TV2, BFD F1.0.2, F1.6)

#### `nhan_vien`: hồ sơ nhân viên (F1.6.1)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma` | `varchar(10)` | UQ, NN | |
| `ho_ten` | `nvarchar(100)` | NN | |
| `ngay_sinh` | `date` | | |
| `sdt` | `varchar(15)` | | |
| `so_cccd` | `varchar(12)` | UQ | Chỉ chủ quán xem (QT-NV-01). Kiểm soát bằng quyền, có thể mã hóa cột |
| `vi_tri_id` | `int` | FK → `vi_tri`, NN | Vị trí chính |
| `hinh_thuc` | `nvarchar(20)` | NN, CK `Chính thức`, `Bán thời gian` | |
| `ngay_vao_lam` | `date` | NN | |
| `ngay_nghi_viec` | `date` | CK ≥ `ngay_vao_lam` | |
| `trang_thai` | `nvarchar(20)` | NN, CK `Đang làm`, `Đã nghỉ` | |

#### `tai_khoan`: tài khoản cá nhân và tài khoản máy (F1.0.1, F1.0.2, QT-NV-01, 07)

Có hai loại tài khoản:

- **Cá nhân:** mỗi nhân viên một tài khoản gắn với hồ sơ. Chủ quán, quản lý ca và bếp trưởng làm nghiệp vụ bằng tài khoản này. Bếp trưởng dùng nó cho các việc quản lý bếp: đề xuất thời gian chuẩn, lập định mức, tình trạng bán của món, hủy hàng tươi cuối ngày, báo cáo ra món. Nhân viên các vai trò khác chỉ dùng nó để mở trang cá nhân, đăng ký ca, xin đổi ca và chấm công (QT-NV-08).
- **Máy:** tài khoản của máy đặt tại quán (thu ngân, phục vụ, bếp, quầy bar, kho, chấm công). Không gắn với một nhân viên. Mỗi máy chỉ mở chức năng của một vai trò và chỉ đăng nhập được trên thiết bị đã gắn. Nhân viên trong ca nhận máy bằng cách chọn mình làm người trực và nhập mã PIN (QT-NV-07).

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `loai` | `nvarchar(10)` | NN, CK `Cá nhân`, `Máy` | |
| `nhan_vien_id` | `int` | FK → `nhan_vien`, UQ khi có giá trị | Có khi và chỉ khi loại `Cá nhân`. Mỗi nhân viên một tài khoản cá nhân |
| `ten_dang_nhap` | `varchar(50)` | UQ, NN | Ví dụ `nv007`, `may-thu-ngan` |
| `mat_khau_bam` | `varchar(255)` | NN | Mật khẩu cá nhân, hoặc mật khẩu máy. Băm bằng bcrypt hoặc argon2 (NFR-02) |
| `ma_pin_bam` | `varchar(255)` | | Chỉ tài khoản cá nhân: mã PIN dùng khi nhận máy, mở khóa màn hình máy (QT-NV-07). Băm như mật khẩu |
| `loai_may` | `nvarchar(15)` | UQ, CK `Thu ngân`, `Phục vụ`, `Bếp`, `Quầy bar`, `Kho`, `Chấm công` | Có khi và chỉ khi loại `Máy`. Mỗi loại máy một tài khoản, nhiều thiết bị dùng chung, nên `loai_may` là khóa ứng viên |
| `vai_tro_id` | `int` | FK → `vai_tro` | Chức năng của máy: vai trò duy nhất máy được mở. Máy bếp và máy quầy bar cùng là `BEP_BAR`, khác trạm; máy chấm công không có vai trò |
| `phut_tu_khoa` | `smallint` | CK > 0 | Máy thu ngân, phục vụ, kho tự khóa màn hình sau 15 phút không thao tác. Trống với máy bếp, quầy bar (NFR-02) |
| `trang_thai` | `nvarchar(20)` | NN, CK `Hoạt động`, `Đã khóa` | Tài khoản cá nhân khóa từ ngày nghỉ việc, không xóa |
| `thoi_diem_khoa` | `datetime2(0)` | | |
| `lan_dang_nhap_cuoi` | `datetime2(0)` | | |

"Loại người dùng" của tài khoản cá nhân (nhân viên, quản lý ca, chủ quán) không lưu riêng. Nó suy ra từ vai trò trong `phan_quyen`.

Tài khoản khách nằm ở bảng riêng `tai_khoan_khach` (QT-KQ-01).

#### `vai_tro`: sáu vai trò (QT-NV-01)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma` | `varchar(20)` | UQ, NN | `CHU_QUAN`, `QUAN_LY_CA`, `THU_NGAN`, `PHUC_VU`, `BEP_BAR`, `KHO` |
| `ten` | `nvarchar(50)` | NN | |
| `he_thong_con` | `nvarchar(30)` | NN | Quản lý, Thu ngân, Phục vụ, Bếp và bar, Kho |
| `gioi_han_ca` | `bit` | NN | `0` với chủ quán, người không bị giới hạn ca (QT-NV-04) |

#### `phan_quyen`: tài khoản – vai trò (n–n có thuộc tính)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `tai_khoan_id` | `int` | PK, FK → `tai_khoan` | |
| `vai_tro_id` | `int` | PK, FK → `vai_tro` | |
| `quyen_bep_truong` | `bit` | NN, CK chỉ được `1` khi vai trò là `BEP_BAR` | Quyền bổ sung để đề xuất thời gian chuẩn và định mức |
| `ngay_cap` | `date` | NN | |
| `nguoi_cap_id` | `int` | FK → `nhan_vien`, NN | Chủ quán |

#### `phieu_dang_ky_ca`: phiếu đăng ký ca mong muốn (F1.6.10)

Mỗi nhân viên đăng ký các ca có thể làm cho tuần sau, gửi trước thứ Năm. Quản lý ca xem các đăng ký khi lập lịch tuần (F1.6.2).

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `nhan_vien_id` | `int` | FK → `nhan_vien`, NN | |
| `tuan_bat_dau` | `date` | NN, CK là thứ Hai | Tuần được đăng ký |
| `trang_thai` | `nvarchar(15)` | NN, CK `Nháp`, `Đã gửi` | *(tên đề xuất)* |
| `thoi_diem_gui` | `datetime2(0)` | | Bắt buộc khi `Đã gửi` |
| `dung_han` | `bit` | *(dẫn xuất)* | `thoi_diem_gui` trước 00:00 thứ Năm của tuần trước tuần đăng ký *(giả định cách hiểu "gửi trước thứ Năm")*. Gửi muộn vẫn lưu, quản lý ca thấy cờ này. Đọc qua `v_dang_ky_ca` |
| `ghi_chu` | `nvarchar(200)` | | |

UQ (`nhan_vien_id`, `tuan_bat_dau`).

#### `dong_dang_ky_ca`: phiếu đăng ký – ca (n–n có thuộc tính)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `phieu_dang_ky_ca_id` | `int` | PK, FK | |
| `ngay` | `date` | PK, CK thuộc tuần của phiếu | |
| `ca_lam_viec_id` | `int` | PK, FK → `ca_lam_viec` | |
| `ghi_chu` | `nvarchar(200)` | | Ví dụ "chỉ làm được đến 22:00" |

Đăng ký chỉ là nguyện vọng. Lịch ca chính thức vẫn là `phan_ca` do quản lý ca lập và chủ quán duyệt.

#### `thiet_bi`: thiết bị gắn với tài khoản máy (F1.0.2, NFR-02)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma` | `varchar(20)` | UQ, NN | |
| `ten` | `nvarchar(100)` | NN | Ví dụ "Máy tính bảng phục vụ tầng 1" |
| `ma_dinh_danh` | `varchar(100)` | UQ, NN | Mã định danh thiết bị mà ứng dụng gửi lên khi đăng nhập |
| `tai_khoan_id` | `int` | FK → `tai_khoan`, NN | Tài khoản máy được phép đăng nhập trên thiết bị này |
| `dang_dung` | `bit` | NN | |

Một tài khoản máy có thể gắn nhiều thiết bị (ví dụ vài máy tính bảng phục vụ). Tài khoản máy chỉ đăng nhập được khi `ma_dinh_danh` gửi lên thuộc một thiết bị đang dùng của nó.

#### `vi_tri_nhan_may`: máy – vị trí được nhận máy

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `tai_khoan_id` | `int` | PK, FK → `tai_khoan` | Tài khoản máy |
| `vi_tri_id` | `int` | PK, FK → `vi_tri` | Ví dụ máy bếp nhận Bếp trưởng và Phụ bếp; máy quầy bar nhận Pha chế |

#### `luot_truc_may`: thiết bị của máy – nhân viên (n–n có thuộc tính, QT-NV-07)

Mỗi dòng là một lượt một nhân viên trực một máy cụ thể (một thiết bị), từ lúc nhận đến lúc giao. Lượt gắn với thiết bị chứ không gắn với tài khoản máy, vì nhiều máy tính bảng phục vụ dùng chung một tài khoản máy mà mỗi máy có người trực riêng. Giao ca là đóng lượt cũ và mở lượt mới, máy không đăng xuất.

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `thiet_bi_id` | `int` | FK → `thiet_bi`, NN | Thiết bị đang dùng của một tài khoản máy nghiệp vụ (không phải máy chấm công) |
| `nhan_vien_id` | `int` | FK → `nhan_vien`, NN | Người trực |
| `can_cu` | `nvarchar(25)` | NN, CK `Lịch ca`, `Danh sách đóng quán` | Căn cứ nhận máy. Dòng lịch ca (cùng ngày kinh doanh, vị trí thuộc `vi_tri_nhan_may`) hoặc dòng danh sách đóng quán cụ thể suy ra từ người trực và `gio_nhan`; `v_nguoi_truc_hien_tai` trả `phan_ca_id` |
| `gio_nhan` | `datetime2(0)` | NN | |
| `gio_giao` | `datetime2(0)` | CK > `gio_nhan` | Trống khi đang trực |

Ràng buộc:

- Trigger kiểm tra căn cứ: có lịch ca hiệu lực trong ngày ở vị trí được nhận máy, hoặc có tên trong danh sách đóng quán chưa khóa. Không lưu `phan_ca_id` vì `phan_ca_id → nhan_vien_id` (mục 12).
- Mỗi thiết bị tối đa một lượt đang trực (UQ `thiet_bi_id` khi `gio_giao` trống).
- Mọi chứng từ lập trên máy ghi người trực vào các cột người thực hiện (`nguoi_lap_id`, `nguoi_goi_id`…). Quyền theo ca, vai trong ca và khu vực xét theo người trực (mục 6.6).

#### `lich_ca_tuan`: lịch ca tuần, phần đầu (F1.6.2)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `tuan_bat_dau` | `date` | UQ, NN, CK là thứ Hai | Ví dụ 09/11/2026 |
| `nguoi_lap_id` | `int` | FK → `nhan_vien`, NN | Quản lý ca |
| `thoi_diem_lap` | `datetime2(0)` | NN | |
| `trang_thai` | `nvarchar(20)` | NN, CK `Nháp`, `Chờ duyệt`, `Đã duyệt` | *(tên đề xuất)* |
| `nguoi_duyet_id` | `int` | FK → `nhan_vien` | Chủ quán |
| `thoi_diem_duyet` | `datetime2(0)` | | Công bố trước 20:00 thứ Sáu (QT-NV-02) |

#### `phan_ca`: dòng lịch ca, quan hệ nhân viên – ca (n–n có thuộc tính, QT-NV-06)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `nhan_vien_id` | `int` | FK → `nhan_vien`, NN | |
| `ngay` | `date` | NN | Ngày bắt đầu ca. Lịch ca tuần của dòng là lịch có `tuan_bat_dau` = thứ Hai của tuần chứa ngày (trigger kiểm tra lịch đã lập; `v_phan_ca` trả `lich_ca_tuan_id`) |
| `ca_lam_viec_id` | `int` | FK → `ca_lam_viec`, NN | |
| `vi_tri_id` | `int` | FK → `vi_tri`, NN | Vị trí đảm nhận trong ca, có thể khác vị trí chính |
| `vai_thu_ngan` | `nvarchar(20)` | CK `Phụ trách bàn`, `Thanh toán`, `Cả hai` | Chỉ có khi vị trí là Thu ngân |
| `khu_vuc_id` | `int` | FK → `khu_vuc` | Khu vực phụ trách, chỉ có khi vị trí là Phục vụ |
| `trang_thai` | `nvarchar(20)` | NN, CK `Hiệu lực`, `Đã đổi` | `Đã đổi` khi phiếu đổi ca được duyệt (giữ dòng cũ để truy vết) |

Ràng buộc:

- UQ (`nhan_vien_id`, `ngay`, `ca_lam_viec_id`) với các dòng `Hiệu lực`.
- Một nhân viên không có hai dòng `Hiệu lực` trùng giờ (QT-NV-02). Ví dụ ca kho 07:00–15:00 trùng giờ với ca A 10:00–16:00. Kiểm tra bằng trigger hoặc ở tầng nghiệp vụ, vì cần so khoảng giờ của `ca_lam_viec`.
- `vai_thu_ngan` và `khu_vuc_id` là phân công **hiện hành**. Quyền xếp bàn và gọi món đọc từ hai cột này (QT-BG-01, QT-BG-08). Mỗi lần đổi trong ca được ghi ở `dieu_chuyen_trong_ca`; trigger tự cập nhật hai cột này theo dòng điều chuyển.
- Mỗi ca mỗi ngày tối đa một dòng `Hiệu lực` có vai `Phụ trách bàn` hoặc `Cả hai` (6.1). Hai thu ngân đổi vai cho nhau thì ghi điều chuyển cho người thôi phụ trách bàn trước.

#### `dieu_chuyen_trong_ca`: đổi vai hoặc khu vực trong ca (F1.6.3)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `phan_ca_id` | `int` | FK → `phan_ca`, NN | |
| `vai_cu`, `vai_moi` | `nvarchar(20)` | | Khi đổi vai thu ngân |
| `khu_vuc_cu_id`, `khu_vuc_moi_id` | `int` | FK → `khu_vuc` | Khi điều chuyển phục vụ |
| `thoi_diem` | `datetime2(0)` | NN | Quyền mới có hiệu lực ngay từ thời điểm này |
| `ly_do` | `nvarchar(200)` | NN | Ví dụ "Trời mưa, sân ngừng phục vụ" |
| `nguoi_dieu_chuyen_id` | `int` | FK → `nhan_vien`, NN | Chỉ quản lý ca (QT-NV-06) |

#### `phieu_doi_ca`: đổi ca (F1.6.5, QT-NV-05)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `so_phieu` | `varchar(30)` | UQ, NN | `DOICA-20261114-01` |
| `phan_ca_xin_id` | `int` | FK → `phan_ca`, NN | Ca người xin bỏ (Long, ca B 14/11) |
| `phan_ca_nhan_id` | `int` | FK → `phan_ca` | Ca người nhận đổi lại cho người xin (Trang, ca A 14/11). Người nhận là chủ dòng ca này |
| `nguoi_nhan_id` | `int` | FK → `nhan_vien` | Chỉ khi người nhận đang rảnh, nhận ca không đổi lại. CK: có đúng một trong `phan_ca_nhan_id`, `nguoi_nhan_id` |
| `ly_do` | `nvarchar(200)` | NN | |
| `trang_thai` | `nvarchar(20)` | NN, CK `Chờ duyệt`, `Đã duyệt`, `Từ chối` | |
| `thoi_diem_lap` | `datetime2(0)` | NN | |
| `nguoi_duyet_id`, `thoi_diem_duyet` | | FK → `nhan_vien` | Quản lý ca |
| `xep_thay` | `bit` | NN, mặc định 0 | 1 khi quản lý ca hoặc chủ quán xếp người thay cho người báo nghỉ; phiếu lập ra ở thẳng `Đã duyệt`, người xếp là `nguoi_duyet_id` |

Khi duyệt, trong một giao dịch:

1. Đổi các dòng `phan_ca` cũ sang `Đã đổi`.
2. Thêm dòng mới cho người nhận. Người nhận kế thừa vai hoặc khu vực của người xin (QT-NV-06).

#### `danh_sach_dong_quan`: danh sách đóng quán, phần đầu (F1.6.4, QT-NV-04)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ngay_kd` | `date` | UQ, NN | |
| `nguoi_lap_id` | `int` | FK → `nhan_vien`, NN | Quản lý ca B, cũng là dòng bắt buộc có trong danh sách |
| `thoi_diem_lap` | `datetime2(0)` | NN | |
| `thoi_diem_khoa` | `datetime2(0)` | | Lúc chốt báo cáo ngày hoặc 02:00, mốc nào đến trước. Sau mốc này quyền tạm hết hiệu lực |

#### `dong_dong_quan`: ngày kinh doanh – nhân viên (n–n có thuộc tính)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `danh_sach_dong_quan_id` | `int` | PK, FK | |
| `nhan_vien_id` | `int` | PK, FK → `nhan_vien` | |
| `viec_duoc_giao` | `nvarchar(30)` | PK, CK `Phục vụ bàn cuối`, `Thanh toán bàn cuối`, `Chốt ca`, `Kiểm kê`, `Hủy hàng tươi cuối ngày`, `Duyệt và chốt báo cáo` | Một người có thể nhận nhiều việc, mỗi việc một dòng |
| `gio_xong` | `datetime2(0)` | | Giờ xong việc, dùng tính làm thêm đã xác nhận (QT-NV-03) |

Việc được giao quyết định chức năng được mở tạm. Ví dụ `Kiểm kê` mở form F1.4.10 cho pha chế, `Hủy hàng tươi cuối ngày` mở F1.4.8 cho bếp trưởng. `Phục vụ bàn cuối` giữ quyền thường ngày của phục vụ, bếp, bar tới khi người đó chấm công ra.

#### `cham_cong`: chấm công (F1.6.6, F1.6.7)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `phan_ca_id` | `int` | FK → `phan_ca`, UQ, NN | Mỗi dòng lịch ca một bản ghi chấm công |
| `gio_vao_he_thong`, `gio_ra_he_thong` | `datetime2(0)` | | Giờ máy ghi khi nhân viên tự chấm, không bao giờ sửa |
| `gio_vao`, `gio_ra` | `datetime2(0)` | | Giờ dùng để tính công. Bằng giờ hệ thống, hoặc giờ quản lý ca bổ sung |
| `la_bo_sung` | `bit` | NN | |
| `nguoi_bo_sung_id` | `int` | FK → `nhan_vien` | Bắt buộc khi `la_bo_sung = 1` |
| `ly_do_bo_sung` | `nvarchar(200)` | | Bắt buộc khi `la_bo_sung = 1` |
| `thoi_diem_bo_sung` | `datetime2(0)` | | |
| `di_muon_phut` | `smallint` | | Vào sau giờ bắt đầu ca quá 10 phút thì ghi số phút muộn (QT-NV-03) |
| `ve_som_phut` | `smallint` | | Ra trước giờ kết thúc ca, ghi số phút về sớm (bảng công F1.6.9) |
| `lam_them_phut` | `smallint` | | Thời gian sau giờ kết thúc ca |
| `lam_them_da_xac_nhan` | `bit` | NN | Quản lý ca xác nhận, hoặc tự xác nhận khi có tên trong danh sách đóng quán (QT-NV-04) |
| `gio_cong_phut` | `smallint` | *(cache)* | Từ max(giờ bắt đầu ca, `gio_vao`) đến min(giờ kết thúc ca, `gio_ra`), cộng phần làm thêm đã xác nhận |

Ví dụ ở mẫu 04, Trần Văn Nam vào 16:12, ra 00:14, không làm thêm được xác nhận. `gio_cong_phut` = 16:12 → 24:00 = 468 phút (7 giờ 48 phút), `di_muon_phut` = 12.

### 3.3. Thực đơn (TV1, BFD F1.3)

#### `nhom_mon`: nhóm món (F1.3.1)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma` | `varchar(10)` | UQ, NN | |
| `ten` | `nvarchar(50)` | NN | Khai vị, Lẩu, Món nướng, Bia, Nước ngọt, Khác... |
| `loai` | `nvarchar(15)` | NN, CK `Món ăn`, `Đồ uống`, `Khác` | Dùng cho chương trình "giảm 5% món ăn" (KM-11) và báo cáo |
| `thu_tu` | `smallint` | | Thứ tự hiện trên app gọi món |

#### `mon`: món (F1.3.2, F1.3.5)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma` | `varchar(10)` | UQ, NN | `M012`, `M021`, `D001`... |
| `ten` | `nvarchar(100)` | NN | |
| `nhom_mon_id` | `int` | FK → `nhom_mon`, NN | |
| `don_vi_ban` | `nvarchar(20)` | NN | Đĩa, nồi, chai, lon |
| `noi_che_bien` | `nvarchar(15)` | NN, CK `Bếp`, `Bếp nướng`, `Bar` | Quyết định phiếu chế biến hiện ở màn hình nào |
| `thoi_gian_chuan_phut` | `smallint` | NN, CK > 0 | Dùng tính hạn ra món (QT-BG-09). Chủ quán sửa trực tiếp, hoặc bếp trưởng đề xuất qua `de_xuat_thoi_gian_chuan` và có hiệu lực khi chủ quán duyệt |
| `co_dinh_muc` | `bit` | NN | `0` với khăn lạnh, đá viên: không giữ tồn, không trừ kho |
| `hinh_anh` | `varchar(255)` | | Đường dẫn ảnh |
| `an_khoi_ban_chay` | `bit` | NN, mặc định 0 | Chủ quán ẩn món khỏi danh sách món bán chạy hiển thị (QT-BC-06). Chủ quán không được thêm tay món không đủ điều kiện |
| `trang_thai` | `nvarchar(20)` | NN, CK `Đang bán`, `Tạm ngưng`, `Ngừng kinh doanh` | |
| `ly_do_tam_ngung` | `nvarchar(25)` | CK `Hết tồn`, `Bếp báo hết`, `Quản lý ca tạm ngưng`, `Lô hết hạn` | Có giá trị khi `Tạm ngưng`. Món tạm ngưng vì `Hết tồn` tự mở lại khi có tồn. Món `Bếp báo hết` hoặc `Quản lý ca tạm ngưng` chỉ mở lại khi bếp hoặc quản lý ca mở bán lại (QT-TD-03, F1.2.4, F1.3.5). Lý do chi tiết ghi ở `nhat_ky_trang_thai_mon` |

Số phần còn bán được không lưu trong bảng `mon`, vì nó thay đổi theo từng lần giữ tồn. Tính bằng view `v_so_phan_con_ban` (mục 9).

#### `phieu_ban_hanh_gia`: phiếu ban hành giá (F1.3.3)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `so_phieu` | `varchar(30)` | UQ, NN | `BHG-…` *(đề xuất)* |
| `hieu_luc_tu` | `datetime2(0)` | NN, UQ | Áp cho mọi dòng giá trong phiếu. Mỗi mốc hiệu lực một phiếu |
| `nguoi_lap_id` | `int` | FK → `nhan_vien`, NN | Chủ quán lập và ban hành, không qua bước duyệt riêng (README §6) |
| `trang_thai` | `nvarchar(20)` | NN, CK `Nháp`, `Đã ban hành` | Phiếu đã ban hành không sửa |
| `ghi_chu` | `nvarchar(200)` | | |

#### `gia_ban`: giá bán theo hiệu lực (QT-TD-01)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `phieu_ban_hanh_gia_id` | `int` | FK, NN | |
| `mon_id` | `int` | FK → `mon`, NN | |
| `gia` | `decimal(12,0)` | NN, CK ≥ 0 | |

UQ (`phieu_ban_hanh_gia_id`, `mon_id`). Ngày hiệu lực lấy từ phiếu, không chép xuống dòng (`phieu_ban_hanh_gia_id → hieu_luc_tu`, mục 12); `v_gia_ban` nối sẵn. **Giá hiện hành** của một món là dòng của phiếu `Đã ban hành` có `hieu_luc_tu` lớn nhất mà ≤ thời điểm gọi. Đổi giá là thêm dòng mới, không sửa dòng cũ. Dòng order chép giá vào `gia_luc_goi`, nên tăng giá lúc 17:00 không ảnh hưởng món đã gọi lúc 16:50.

#### `dinh_muc`: món – nguyên liệu (n–n có thuộc tính, F1.3.4, QT-TD-02)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `mon_id` | `int` | FK → `mon`, NN | |
| `nguyen_lieu_id` | `int` | FK → `nguyen_lieu`, NN, CK nguyên liệu không phải loại `Vật tư` | QT-KH-07 |
| `luong_dung` | `decimal(12,3)` | NN, CK > 0 | Theo đơn vị tính kho. Ví dụ mực nướng sa tế: 0,300 kg mực và 0,020 kg sa tế; bia chai: 1 chai |
| `hieu_luc_tu` | `datetime2(0)` | NN | |
| `hieu_luc_den` | `datetime2(0)` | | Trống là định mức đang dùng |
| `nguoi_lap_id` | `int` | FK → `nhan_vien`, NN | Bếp trưởng |
| `nguoi_duyet_id` | `int` | FK → `nhan_vien` | Chủ quán. Chưa duyệt thì chưa có hiệu lực |
| `thoi_diem_duyet` | `datetime2(0)` | | |

UQ (`mon_id`, `nguyen_lieu_id`, `hieu_luc_tu`).

Định mức có hiệu lực theo thời gian để báo cáo giá vốn quá khứ không bị sai khi đổi định mức. Lượng đang giữ của từng dòng order được chép vào `giu_ton` lúc gửi món, nên đổi định mức giữa ca không làm lệch lượng giữ của các bàn chưa thanh toán.

#### `nhat_ky_trang_thai_mon`: nhật ký tạm ngưng và mở bán

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `mon_id` | `int` | FK → `mon`, NN | |
| `trang_thai_cu`, `trang_thai_moi` | `nvarchar(20)` | NN | |
| `nguyen_nhan` | `nvarchar(30)` | NN | `Hết tồn`, `Bếp báo hết`, `Quản lý ca tạm ngưng`, `Mở bán lại`, `Nhập hàng`, `Trả tồn giữ`, `Lô hết hạn`, `Chủ quán ngừng kinh doanh` |
| `ly_do` | `nvarchar(200)` | | Bắt buộc khi quản lý ca tạm ngưng tay |
| `thoi_diem` | `datetime2(0)` | NN | Ví dụ M034 mực nướng sa tế tạm ngưng lúc 20:31 ngày 14/11 |
| `nhan_vien_id` | `int` | FK → `nhan_vien` | Trống khi hệ thống tự chuyển |

#### `de_xuat_thoi_gian_chuan`: đề xuất thời gian chế biến chuẩn (F1.3.2, README §5.3)

Bếp trưởng đề xuất đổi thời gian chuẩn của món bằng tài khoản cá nhân, chủ quán duyệt trên form món. Thời gian chuẩn quyết định hạn ra món và số dòng trễ trong báo cáo QT-BC-05, nên người bị đo không tự đổi được.

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `mon_id` | `int` | FK → `mon`, NN | Món còn kinh doanh |
| `phut_hien_tai` | `smallint` | NN | Chép `mon.thoi_gian_chuan_phut` lúc đề xuất. Gà rang muối: 20 |
| `phut_de_xuat` | `smallint` | NN, CK > 0, CK ≠ `phut_hien_tai` | 22 |
| `ly_do` | `nvarchar(300)` | NN | Căn cứ, thường lấy từ báo cáo thời gian ra món (F1.7.5): "giờ cao điểm 14/11 trễ 6 lần" |
| `nguoi_de_xuat_id` | `int` | FK → `nhan_vien`, NN | Phải có vai trò `BEP_BAR` và `quyen_bep_truong = 1` |
| `thoi_diem_de_xuat` | `datetime2(0)` | NN | |
| `trang_thai` | `nvarchar(15)` | NN, CK `Chờ duyệt`, `Đã duyệt`, `Từ chối`, `Đã rút` | Bếp trưởng rút lại khi còn `Chờ duyệt` |
| `nguoi_duyet_id` | `int` | FK → `nhan_vien`, CK ≠ `nguoi_de_xuat_id` | Chỉ chủ quán. Có khi và chỉ khi `Đã duyệt` hoặc `Từ chối` |
| `thoi_diem_duyet` | `datetime2(0)` | | |
| `ly_do_tu_choi` | `nvarchar(200)` | | Không bắt buộc, để bếp trưởng biết vì sao |

Ràng buộc:

- Mỗi món tối đa một đề xuất `Chờ duyệt` (chỉ mục duy nhất có điều kiện).
- Đề xuất đã xử lý không sửa, không xóa.
- Duyệt thì trigger ghi `phut_de_xuat` vào `mon.thoi_gian_chuan_phut` trong cùng giao dịch (7.19).

### 3.4. Kho (TV1, BFD F1.4)

#### `nguyen_lieu`: nguyên liệu và vật tư (F1.4.1, QT-KH-07)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma` | `varchar(10)` | UQ, NN | |
| `ten` | `nvarchar(100)` | NN | |
| `loai` | `nvarchar(20)` | NN, CK `Tươi trong ngày`, `Có hạn sử dụng`, `Vật tư` | Quyết định có quản lý theo lô hay không |
| `dvt_kho` | `nvarchar(10)` | NN | kg, chai, lon, túi, cái |
| `ton_toi_thieu` | `decimal(12,3)` | | Không xét với hàng tươi (QT-KH-05) |
| `kiem_ke_hang_ngay` | `bit` | NN | Đồ uống và nguyên liệu giá trị cao (QT-KH-04) |
| `nguong_can_han_ngay` | `smallint` | CK chỉ có khi loại `Có hạn sử dụng` | Bia, nước ngọt, rượu 30; đồ khô 15; đông lạnh 7 (QT-KH-09) |
| `gia_von_binh_quan` | `decimal(14,2)` | NN | Cập nhật sau mỗi lần nhập (QT-KH-01) |
| `ton_so_sach` | `decimal(12,3)` | NN, CK ≥ 0 *(cache)* | Bằng tổng `giao_dich_kho.so_luong` của nguyên liệu |
| `luong_dang_giu` | `decimal(12,3)` | NN, CK ≥ 0 *(cache)* | Bằng tổng lượng còn giữ (`luong_giu − luong_da_tra − luong_da_xuat`) của `giu_ton` |
| `gdk_da_ap_id` | `bigint` | *(cache)* | Giao dịch kho gần nhất đã áp vào tồn và giá vốn. Giá vốn bình quân chỉ được đổi cùng lúc cột này chuyển sang giao dịch mới nhất, nên không sửa thẳng được |
| `dang_dung` | `bit` | NN | |

CK bảng: `ton_so_sach >= luong_dang_giu` (QT-KH-03, QT-KH-04). Phiếu hủy hoặc điều chỉnh làm vi phạm ràng buộc này sẽ bị chặn.

**Tồn khả dụng** = `ton_so_sach − luong_dang_giu − tồn các lô Hết hạn` (QT-KH-06, QT-KH-10). Không lưu cột này, tính bằng view `v_ton_kha_dung` (mục 9).

#### `quy_doi_dvt`: quy đổi đơn vị nhập (YC-KH-01)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `nguyen_lieu_id` | `int` | PK, FK | |
| `dvt_nhap` | `nvarchar(10)` | PK | Két, thùng |
| `he_so` | `decimal(12,3)` | NN, CK > 0 | 1 két = 24 chai |

#### `nha_cung_cap`: nhà cung cấp (F1.4.2)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma` | `varchar(10)` | UQ, NN | |
| `ten` | `nvarchar(100)` | NN | Ví dụ Đại lý bia Minh Phát |
| `sdt` | `varchar(15)` | | |
| `dia_chi` | `nvarchar(200)` | | |
| `dang_dung` | `bit` | NN | |

#### `ncc_nguyen_lieu`: mặt hàng nhà cung cấp giao

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `nha_cung_cap_id` | `int` | PK, FK | |
| `nguyen_lieu_id` | `int` | PK, FK | |
| `gia_gan_nhat` | `decimal(12,0)` | | Đơn giá lần nhập gần nhất, để thủ kho so giá |

#### `lo_hang`: lô hàng có hạn sử dụng (QT-KH-07…10)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `nguyen_lieu_id` | `int` | PK, FK, CK nguyên liệu loại `Có hạn sử dụng` | |
| `ma_lo` | `varchar(30)` | PK | `BHN-261114` |
| `dong_nhap_id` | `int` | FK → `dong_nhap`, UQ | Dòng nhập tạo ra lô, cùng nguyên liệu. Mỗi dòng nhập tạo một lô. Trống với lô tồn đầu kỳ khi khởi tạo hệ thống |
| `han_su_dung` | `date` | NN | |
| `ngay_san_xuat` | `date` | | |
| `so_luong_nhap` | `decimal(12,3)` | NN | |
| `ton_lo` | `decimal(12,3)` | NN, CK ≥ 0 *(cache)* | Bằng tổng `giao_dich_kho.so_luong` của lô |
| `trang_thai` | `nvarchar(20)` | NN, CK `Bình thường`, `Cận hạn`, `Hết hạn` | Xử lý đầu ngày kinh doanh tự cập nhật (mục 8) |

Khóa chính là khóa tự nhiên (`nguyen_lieu_id`, `ma_lo`). Các bảng khác tham chiếu lô bằng cặp này (khóa ngoại kép), nên không có phụ thuộc lô → nguyên liệu nằm ngoài khóa (mục 12). Chỉ mục (`nguyen_lieu_id`, `han_su_dung`) để xuất theo nguyên tắc hết hạn trước, xuất trước (QT-KH-08).

Mã lô là nhãn do thủ kho nhập, theo mẫu `<mã hàng>-<yymmdd>`. Nhập cùng nguyên liệu lần nữa trong ngày thì thêm số thứ tự, ví dụ `BHN-261114-2`. Không xử lý nào tách ngày hay mặt hàng ra từ mã; hạn sử dụng, ngày nhập đọc ở cột. Mã bàn cũng vậy: `khu_vuc.tien_to_ma_ban` chỉ để gợi ý mã khi thêm bàn, phụ thu và quyền xếp bàn xét theo `khu_vuc`.

Hàng tươi và vật tư không có lô. Tồn của chúng chỉ nằm ở `nguyen_lieu.ton_so_sach`.

#### `phieu_de_nghi_nhap` và `dong_de_nghi_nhap`: đề nghị nhập hàng (F1.4.3)

| Cột (`phieu_de_nghi_nhap`) | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `so_phieu` | `varchar(30)` | UQ, NN | `DNN-…` *(đề xuất)* |
| `nguoi_lap_id` | `int` | FK → `nhan_vien`, NN | Bếp, bar hoặc thủ kho |
| `thoi_diem_lap` | `datetime2(0)` | NN | |
| `ngay_can_hang` | `date` | NN | |
| `trang_thai` | `nvarchar(20)` | NN, CK `Mới`, `Đã đặt hàng`, `Đã nhận`, `Hủy` | |

| Cột (`dong_de_nghi_nhap`) | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `phieu_de_nghi_nhap_id` | `int` | PK, FK | |
| `nguyen_lieu_id` | `int` | PK, FK | |
| `so_luong` | `decimal(12,3)` | NN | |
| `ghi_chu` | `nvarchar(200)` | | |

#### `phieu_nhap`: phiếu nhập kho, phần đầu (F1.4.4)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `so_phieu` | `varchar(30)` | UQ, NN | `PN-20261114-02` |
| `ngay_kd` | `date` | NN | |
| `thoi_diem` | `datetime2(0)` | NN | 08:10 |
| `nha_cung_cap_id` | `int` | FK, NN | |
| `so_phieu_giao` | `varchar(30)` | | Số phiếu giao hàng của nhà cung cấp |
| `nguoi_lap_id` | `int` | FK → `nhan_vien`, NN | Thủ kho, trong ca kho (QT-NV-04) |
| `tong_tien` | `decimal(12,0)` | NN *(cache)* | |
| `ghi_chu` | `nvarchar(200)` | | |

Phiếu đã lưu không sửa, không xóa. Sai thì lập `phieu_dieu_chinh` loại `Sửa phiếu nhập` trên F1.4.15 (QT-KH-01).

#### `dong_nhap`: phiếu nhập – nguyên liệu (n–n có thuộc tính)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `phieu_nhap_id` | `int` | FK, NN | |
| `nguyen_lieu_id` | `int` | FK, NN | |
| `dvt_nhap` | `nvarchar(10)` | NN | Két hoặc trùng `dvt_kho` |
| `so_luong_giao` | `decimal(12,3)` | NN | 2,5 kg mực |
| `so_luong_tra_lai` | `decimal(12,3)` | NN, mặc định 0 | 0,4 kg không đạt, trả ngay, không vào kho (QT-KH-02) |
| `ly_do_tra_lai` | `nvarchar(200)` | | Lý do trả nhà cung cấp; bắt buộc lúc nhập kho nếu lượng trả > 0 (QT-KH-02) |
| `so_luong_nhap` | `decimal(12,3)` | *(dẫn xuất)* | Giao − trả lại, theo đơn vị nhập. Đọc qua `v_dong_nhap` |
| `he_so_quy_doi` | `decimal(12,3)` | NN | Chép từ `quy_doi_dvt` lúc nhập |
| `so_luong_kho` | `decimal(12,3)` | *(dẫn xuất)* | `so_luong_nhap × he_so_quy_doi`: 5 két → 120 chai |
| `don_gia` | `decimal(12,0)` | NN | Theo đơn vị nhập: 300.000/két |
| `thanh_tien` | `decimal(12,0)` | *(dẫn xuất)* | `so_luong_nhap × don_gia` |
| `ghi_chu` | `nvarchar(200)` | | |
| `nguoi_nhan_id` | `int` | FK → `nhan_vien` | Bếp hoặc bar xác nhận đã nhận hàng của trạm mình trong ngày (F1.4.4, README §5.3), trên máy bếp hoặc máy quầy bar. Trống với vật tư, hàng thủ kho tự nhận |
| `thoi_diem_nhan` | `datetime2(0)` | | Có cùng lúc với `nguoi_nhan_id` |

Mã lô, hạn sử dụng, ngày sản xuất của hàng có hạn nằm ở `lo_hang` (dòng lô có `dong_nhap_id` trỏ về dòng này), không lặp lại ở dòng nhập; `v_dong_nhap` nối sẵn. Hàng có hạn sử dụng mà không tạo lô thì giao dịch `Nhập` bị chặn (QT-KH-07). `so_luong_tra_lai <= so_luong_giao`; nếu lượng quy ra kho bằng 0 thì không yêu cầu lô, không phát sinh giao dịch kho và không cho sửa bằng phiếu điều chỉnh. `ly_do_tra_lai` được khóa sau khi phiếu đã nhập kho.

Xác nhận theo dòng chứ không theo phiếu, vì một phiếu có thể vừa có hàng của bếp vừa có hàng của bar. Xác nhận nhận hàng không đổi tồn: tồn đã ghi lúc thủ kho lưu phiếu (7.9).

Điều kiện "bắt buộc với hàng có hạn sử dụng" phụ thuộc `nguyen_lieu.loai` nên không viết được bằng CHECK trên một bảng. Kiểm tra bằng trigger hoặc ở tầng nghiệp vụ.

#### `phieu_xuat`: phiếu xuất, hủy, trả nhà cung cấp và xuất vật tư decor (F1.4.5–F1.4.9)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `so_phieu` | `varchar(30)` | UQ, NN | `HH-`, `HC-`, `XD-`, `XH-`, `TNCC-` |
| `loai` | `nvarchar(30)` | NN, CK `Hủy hàng hỏng`, `Hủy hết hạn`, `Hủy hàng tươi cuối ngày`, `Trả nhà cung cấp`, `Xuất vật tư decor` | |
| `ngay_kd` | `date` | NN | |
| `thoi_diem_lap` | `datetime2(0)` | NN | |
| `nguoi_lap_id` | `int` | FK → `nhan_vien` | Thủ kho, hoặc bếp trưởng với phiếu hủy cuối ngày. Trống khi hệ thống tự lập phiếu decor |
| `nha_cung_cap_id` | `int` | FK | Chỉ có với loại `Trả nhà cung cấp` không ghi phiếu nhập gốc. CK: phiếu trả có đúng một trong hai cột `nha_cung_cap_id`, `phieu_nhap_id` |
| `phieu_nhap_id` | `int` | FK → `phieu_nhap` | Phiếu nhập gốc của hàng trả, không bắt buộc. Có thì nhà cung cấp là `phieu_nhap.nha_cung_cap_id`, không ghi lại ở phiếu trả (12.2) |
| `viec_decor_id` | `int` | FK → `viec_decor` | Chỉ có với loại `Xuất vật tư decor` |
| `ly_do` | `nvarchar(200)` | | |
| `trang_thai` | `nvarchar(20)` | NN, CK `Chờ xác nhận`, `Đã xác nhận`, `Đã hủy` | Chỉ ghi `giao_dich_kho` khi `Đã xác nhận`. Lô hết hạn bị khóa từ trước, nên trong lúc chờ xác nhận lô cũng không bán được |
| `nguoi_xac_nhan_id` | `int` | FK → `nhan_vien` | Quản lý ca |
| `thoi_diem_xac_nhan` | `datetime2(0)` | | |
| `tong_gia_tri` | `decimal(12,0)` | *(cache)* | Theo giá vốn bình quân |

**Không lập phiếu** cho xuất bán và xuất hao hụt do hủy món sau chế biến. Hai loại xuất này ghi thẳng vào `giao_dich_kho`, tham chiếu dòng hóa đơn hoặc dòng order (QT-KH-03).

Giá trị phiếu decor tính vào chi phí decor, không vào báo cáo thất thoát (QT-KH-12). Báo cáo phân biệt bằng cột `loai`.

#### `dong_xuat`: dòng phiếu xuất

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `phieu_xuat_id` | `int` | FK, NN | |
| `nguyen_lieu_id` | `int` | FK, NN | |
| `ma_lo` | `varchar(30)` | FK (`nguyen_lieu_id`, `ma_lo`) → `lo_hang` | Bắt buộc với hàng có hạn sử dụng; trống với hàng tươi và vật tư |
| `so_luong_de_xuat` | `decimal(12,3)` | | Phiếu decor: số lượng theo danh mục vật tư của gói và phụ kiện |
| `so_luong` | `decimal(12,3)` | NN, CK > 0, hoặc ≥ 0 với vật tư decor theo danh mục (`nguon` có giá trị) | Số thực xuất |
| `ly_do_chenh` | `nvarchar(200)` | | Bắt buộc khi xuất thêm ngoài danh mục decor (QT-KH-12) |
| `gia_von` | `decimal(14,2)` | NN | Giá vốn bình quân lúc xuất |
| `gia_tri` | `decimal(12,0)` | *(dẫn xuất)* | `so_luong × gia_von`. Đọc qua `v_dong_xuat` |

#### `bien_ban_kiem_ke`: biên bản kiểm kê, phần đầu (F1.4.10)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `so_bien_ban` | `varchar(30)` | UQ, NN | `KK-…` *(đề xuất)* |
| `ngay_kd` | `date` | NN | |
| `loai` | `nvarchar(20)` | NN, CK `Cuối ngày`, `Toàn bộ`, `Giữa ca` | Toàn bộ vào chủ nhật (QT-KH-04) |
| `thoi_diem_bat_dau` | `datetime2(0)` | NN | 00:50 ngày 15/11 |
| `nguoi_lap_id` | `int` | FK → `nhan_vien`, NN | |
| `nguoi_ra_soat_id` | `int` | FK → `nhan_vien` | Thủ kho rà biên bản sáng hôm sau |
| `thoi_diem_ra_soat` | `datetime2(0)` | | |

#### `dong_kiem_ke`: biên bản kiểm kê – nguyên liệu (n–n có thuộc tính, QT-KH-04)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `bien_ban_kiem_ke_id` | `int` | FK, NN | |
| `nguyen_lieu_id` | `int` | FK, NN | |
| `ma_lo` | `varchar(30)` | FK (`nguyen_lieu_id`, `ma_lo`) → `lo_hang` | Khi đếm theo lô. Đếm cả nguyên liệu thì trống, lô được điều chỉnh ghi ở dòng điều chỉnh |
| `ton_so_sach` | `decimal(12,3)` | NN | Chụp lúc đếm. Chỉ hiện ra sau khi người đếm đã nhập số thực tế (YC-KH-04) |
| `luong_da_ra_mon` | `decimal(12,3)` | NN, mặc định 0 | Lượng giữ của các dòng order đã ra món nhưng chưa thanh toán. Hàng đã rời kho nhưng vẫn còn trong sổ sách |
| `so_thuc_te` | `decimal(12,3)` | NN | |
| `chenh_lech` | `decimal(12,3)` | *(dẫn xuất)* | `so_thuc_te − (ton_so_sach − luong_da_ra_mon)`. Đọc qua `v_dong_kiem_ke` |
| `gia_tri_chenh_lech` | `decimal(12,0)` | NN | `chenh_lech × gia_von_binh_quan` lúc đếm. Lưu vì giá vốn bình quân thay đổi sau đó |
| `vuot_nguong` | `bit` | NN | `|chenh_lech| > 2% tồn sổ sách` hoặc `|gia_tri| > 200.000` |
| `ly_do` | `nvarchar(200)` | | Bắt buộc khi `chenh_lech ≠ 0` |
| `nguoi_dem_id` | `int` | FK → `nhan_vien`, NN | |
| `thoi_diem_dem` | `datetime2(0)` | NN | |
| `trang_thai` | `nvarchar(20)` | CK `Chờ duyệt`, `Đã duyệt` | Trống khi không lệch |
| `nguoi_duyet_id` | `int` | FK → `nhan_vien`, CK ≠ `nguoi_dem_id` | Quản lý ca nếu trong ngưỡng; chủ quán nếu vượt ngưỡng, hoặc khi quản lý ca tự đếm dòng đó |
| `thoi_diem_duyet` | `datetime2(0)` | | |

Dòng `Chờ duyệt` chưa làm thay đổi tồn sổ sách. Báo cáo tồn hiện các dòng này riêng (QT-BC-03).

#### `phieu_dieu_chinh`: phiếu điều chỉnh kho, phần đầu (F1.4.15)

Một phiếu điều chỉnh có hai nguồn:

- **Kiểm kê:** hệ thống lập khi một dòng chênh lệch kiểm kê được duyệt (F1.4.10). Mỗi dòng được duyệt sinh một phiếu một dòng, vì các dòng của biên bản được duyệt vào những lúc khác nhau.
- **Sửa chứng từ:** thủ kho lập khi phiếu nhập, phiếu trả nhà cung cấp hoặc phiếu hủy đã ghi sai số lượng hoặc đơn giá. Chứng từ gốc giữ nguyên, không sửa, không xóa (QT-KH-01).

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `so_phieu` | `nvarchar(30)` | UQ, NN | `ĐC-20261114-01` |
| `loai` | `nvarchar(20)` | NN, CK `Kiểm kê`, `Sửa phiếu nhập`, `Sửa phiếu xuất` | |
| `dong_kiem_ke_id` | `int` | FK, UQ | Có khi và chỉ khi loại `Kiểm kê` |
| `phieu_nhap_id` | `int` | FK → `phieu_nhap` | Có khi và chỉ khi loại `Sửa phiếu nhập` |
| `phieu_xuat_id` | `int` | FK → `phieu_xuat` | Có khi và chỉ khi loại `Sửa phiếu xuất`. Phiếu gốc là phiếu trả nhà cung cấp hoặc phiếu hủy, không phải phiếu xuất vật tư decor |
| `ly_do` | `nvarchar(200)` | NN | |
| `nguoi_lap_id` | `int` | FK → `nhan_vien`, NN | Thủ kho; với loại `Kiểm kê` là người duyệt dòng kiểm kê |
| `nguoi_duyet_id` | `int` | FK → `nhan_vien` | Bắt buộc với loại `Kiểm kê`. Phiếu sửa chứng từ chưa có quy định duyệt (mục 11) |
| `thoi_diem` | `datetime2(0)` | NN | |
| `ngay_kd` | `date` | NN | Ngày phát sinh, tức ngày lập hoặc ngày duyệt. Chủ quán duyệt sáng 15/11 thì phiếu thuộc ngày 15/11, không sửa báo cáo đã chốt ngày 14/11 (QT-BC-04) |

#### `dong_dieu_chinh`: phiếu điều chỉnh – dòng chứng từ gốc (n–n có thuộc tính)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `phieu_dieu_chinh_id` | `int` | FK, NN | |
| `dong_nhap_id` | `int` | FK | Dòng gốc bị sửa, khi phiếu loại `Sửa phiếu nhập` |
| `dong_xuat_id` | `int` | FK | Dòng gốc bị sửa, khi phiếu loại `Sửa phiếu xuất` |
| `ma_lo` | `varchar(30)` | | Chỉ phiếu `Kiểm kê` khi dòng kiểm kê đếm cả nguyên liệu hàng có hạn: lô được điều chỉnh, ví dụ BHN-260926 |
| `so_luong_truoc` | `decimal(12,3)` | NN | Số trên chứng từ gốc (theo ĐVT kho); với kiểm kê là tồn sổ sách hiện tại |
| `so_luong_sau` | `decimal(12,3)` | NN | Số đúng |
| `thay_doi_ton` | `decimal(12,3)` | *(dẫn xuất)* | Ảnh hưởng tới tồn sổ sách, có dấu. Kiểm kê và sửa phiếu nhập: `sau − trước`. Sửa phiếu xuất: `trước − sau` (ghi xuất thừa thì hàng quay lại kho) |
| `don_gia_truoc`, `don_gia_sau` | `decimal(14,2)` | | Chỉ khi sửa đơn giá của dòng nhập, theo ĐVT kho. Có cả hai hoặc không có cả hai |
| `ly_do` | `nvarchar(200)` | | Lý do riêng của dòng, nếu khác lý do của phiếu |

Nguyên liệu và lô của dòng **không lưu**, lấy từ chứng từ gốc: dòng nhập (lô qua `lo_hang.dong_nhap_id`), dòng xuất, hoặc dòng kiểm kê của phiếu (`phieu_dieu_chinh.dong_kiem_ke_id`). Lưu lại thì `dong_nhap_id → nguyen_lieu_id` vi phạm BCNF (mục 12). `v_dong_dieu_chinh` trả `nguyen_lieu_id`, `ma_lo_hieu_luc`, `thay_doi_ton`.

CK: mỗi dòng sửa **đúng một** thứ, số lượng hoặc đơn giá (`so_luong_sau ≠ so_luong_truoc` hoặc có `don_gia_sau`, không cả hai). Sửa cả hai thì lập hai dòng, để mỗi dòng sinh đúng một giao dịch kho.

Mỗi dòng sinh giao dịch kho:

- `thay_doi_ton ≠ 0`: một giao dịch loại `Điều chỉnh` với `so_luong = thay_doi_ton`. Nếu dòng sửa phiếu nhập, giá vốn bình quân được tính lại như một lần nhập (hoặc bớt nhập) theo đơn giá của dòng nhập gốc.
- Đổi đơn giá: một giao dịch loại `Điều chỉnh giá` với `so_luong = 0` và `gia_tri_dieu_chinh = số lượng nhập đúng × (giá sau − giá trước)`. Phần chênh được dồn vào giá vốn bình quân của hàng đang tồn *(đề xuất, xem mục 11)*.

#### `giu_ton`: lượng nguyên liệu đang giữ cho dòng order (QT-KH-06)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `dong_order_id` | `int` | PK, FK → `dong_order` | |
| `nguyen_lieu_id` | `int` | PK, FK | |
| `luong_moi_don_vi` | `decimal(12,3)` | NN | Định mức chép lúc gửi món. Khi thanh toán từng phần (tách hóa đơn), lượng xuất bán = số lượng trên dòng hóa đơn × cột này |
| `luong_giu` | `decimal(12,3)` | NN | Số lượng gọi × `luong_moi_don_vi` |
| `luong_da_tra` | `decimal(12,3)` | NN, mặc định 0 | Do hủy trước chế biến, trả đồ uống, từ chối dòng QR |
| `luong_da_xuat` | `decimal(12,3)` | NN, mặc định 0 | Đã chuyển thành xuất bán hoặc xuất hao hụt |
| `luong_con_giu` | `decimal(12,3)` | *(dẫn xuất)*, CK ≥ 0 | `luong_giu − luong_da_tra − luong_da_xuat`. Đọc qua `v_giu_ton` |

Giờ giữ là `dong_order.thoi_diem_goi`: món gửi lúc nào thì giữ tồn lúc đó, nên không ghi lại ở đây (12.2).

Hai cột tích lũy (`luong_da_tra`, `luong_da_xuat`) cho phép xử lý từng phần:

- Trả 3 trong 24 chai bia.
- Tách hóa đơn: mỗi hóa đơn thanh toán thì xuất phần của mình.
- Tách bàn chuyển 6 chai sang order mới: chuyển 6 chai từ dòng giữ cũ sang dòng giữ của dòng order mới.

Món `co_dinh_muc = 0` không có dòng giữ.

#### `giao_dich_kho`: sổ cái kho, nguồn của thẻ kho (F1.4.12, YC-KH-05)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `bigint` | PK | |
| `thoi_diem` | `datetime2(0)` | NN | |
| `ngay_kd` | `date` | NN | |
| `nguyen_lieu_id` | `int` | FK, NN | |
| `ma_lo` | `varchar(30)` | FK (`nguyen_lieu_id`, `ma_lo`) → `lo_hang` | Có với hàng có hạn sử dụng |
| `loai` | `nvarchar(20)` | NN, CK `Tồn đầu kỳ`, `Nhập`, `Xuất bán`, `Xuất hao hụt`, `Xuất hủy`, `Trả NCC`, `Xuất decor`, `Điều chỉnh`, `Điều chỉnh giá`, `Hoàn nhập` | `Tồn đầu kỳ` chỉ dùng một lần khi khởi tạo hệ thống, không có chứng từ nguồn |
| `so_luong` | `decimal(12,3)` | NN, CK ≠ 0 trừ loại `Điều chỉnh giá` | Có dấu: nhập dương, xuất âm. Loại `Điều chỉnh giá` có số lượng 0 |
| `gia_von` | `decimal(14,2)` | NN | |
| `gia_tri` | `decimal(14,0)` | *(dẫn xuất)* | `so_luong × gia_von`. Đọc qua `v_the_kho` |
| `gia_tri_dieu_chinh` | `decimal(14,0)` | NN, mặc định 0 | Chỉ loại `Điều chỉnh giá`: phần giá trị tồn tăng hoặc giảm do sửa đơn giá nhập |
| `ton_sau` | `decimal(12,3)` | NN | Tồn sổ sách của nguyên liệu ngay sau giao dịch, để in thẻ kho không phải cộng dồn. Bản SQLite không lưu cột này mà tính trong view `v_the_kho` bằng hàm cửa sổ (mục 1.7) |
| `dong_nhap_id` | `int` | FK, UQ | Nguồn khi loại `Nhập` |
| `dong_xuat_id` | `int` | FK, UQ | Nguồn khi `Xuất hủy`, `Trả NCC`, `Xuất decor` |
| `dong_dieu_chinh_id` | `int` | FK, UQ | Nguồn khi `Điều chỉnh`, `Điều chỉnh giá` |
| `dong_hoa_don_id` | `int` | FK | Nguồn khi `Xuất bán` |
| `huy_mon_id` | `int` | FK | Nguồn khi `Xuất hao hụt` |
| `dong_hoan_id` | `int` | FK | Nguồn khi `Hoàn nhập` |
| `nhan_vien_id` | `int` | FK | Người xác nhận chứng từ gốc |

CK: đúng một trong sáu cột nguồn có giá trị, và cột đó khớp với `loai`. Riêng loại `Tồn đầu kỳ` không có cột nguồn nào.

Mỗi dòng nhập, dòng xuất, dòng điều chỉnh sinh **đúng một** giao dịch (UQ), nên ba cột này là khóa ứng viên của sổ cái: phụ thuộc dòng nguồn → nguyên liệu, lô không vi phạm BCNF. Trigger kiểm tra giao dịch khớp nguyên liệu, lô và số lượng của dòng nguồn. Dòng hóa đơn, hủy món, dòng hoàn trừ nhiều nguyên liệu, nhiều lô, nên không xác định nguyên liệu.

Đây là bảng **chỉ thêm, không sửa**. `nguyen_lieu.ton_so_sach` và `lo_hang.ton_lo` luôn bằng tổng `so_luong` tương ứng, nên cache có thể đối chiếu và tính lại bất cứ lúc nào.

#### `nhat_ky_het_ton`: giờ hết tồn khả dụng (F1.4.14, QT-KH-05)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `nguyen_lieu_id` | `int` | FK, NN | |
| `ngay_kd` | `date` | NN | |
| `thoi_diem_het` | `datetime2(0)` | NN | Lúc tồn khả dụng về 0. Mực ống tươi hết lúc 20:31 ngày 14/11 |
| `thoi_diem_co_lai` | `datetime2(0)` | | Khi có nhập hoặc tồn giữ được trả lại |

Thủ kho dùng giờ hết tồn của hàng tươi để chỉnh lượng nhập, thay cho cảnh báo dưới mức tối thiểu.

### 3.5. Bàn, đặt bàn và decor (TV1, BFD F1.1)

#### `dat_ban`: đặt bàn, đặt phòng VIP, yêu cầu đặt online và danh sách chờ (F1.1.2, F1.1.5, F1.8.4)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `so_phieu` | `varchar(30)` | UQ, NN | `DP-20261110-07` (phòng VIP), `DB-…` (bàn thường) |
| `loai` | `nvarchar(15)` | NN, CK `Đặt trước`, `Danh sách chờ` | Danh sách chờ là khách tại quầy khi hết bàn phù hợp |
| `kenh` | `nvarchar(15)` | NN, CK `Tại quầy`, `Điện thoại`, `Zalo`, `Web` | `Web` là yêu cầu đặt bàn online trên web của quán (QT-KQ-07) |
| `loai_ban_yeu_cau` | `nvarchar(10)` | CK `Thường`, `VIP`; có khi và chỉ khi chưa có `ban_id` và chưa có `khu_vuc_mong_muon_id` | Loại bàn khách yêu cầu khi chưa chọn khu, chưa xếp bàn |
| `loai_ban` | `nvarchar(10)` | *(dẫn xuất)* | Loại của khu chứa bàn đã xếp, nếu chưa xếp thì của khu mong muốn, nếu không có thì `loai_ban_yeu_cau`. Quyết định ai xác nhận và xếp (QT-BG-01). Không lưu vì `ban_id → loai_xep`, `khu_vuc_mong_muon_id → loai_xep` (mục 12). Đọc qua `v_dat_ban` |
| `tai_khoan_khach_id` | `int` | FK → `tai_khoan_khach` | Có khi thành viên đã đăng nhập lúc đặt. Đặt online **không cần tài khoản** (QT-KQ-07) |
| `ten_khach` | `nvarchar(100)` | | Bắt buộc với kênh `Web` |
| `sdt_khach` | `varchar(15)` | | Bắt buộc với kênh `Web`: báo kết quả xác nhận và tra cứu, hủy bằng số này. Nhân viên chỉ thấy số đã che một phần (NFR-10) |
| `so_khach` | `smallint` | NN, CK > 0 | |
| `khu_vuc_mong_muon_id` | `int` | FK → `khu_vuc` | |
| `goi_decor_mong_muon_id` | `int` | FK → `goi_decor`, CK chỉ có khi `loai = 'Đặt trước'`; trigger buộc `loai_ban = 'VIP'` | Gói decor khách chọn khi gửi yêu cầu phòng VIP trên web (F1.8.4). Khi xác nhận trên F1.1.5, quản lý ca lập `yeu_cau_decor` với gói này (7.12) |
| `gio_hen` | `datetime2(0)` | NN | |
| `ban_id` | `int` | FK → `ban` | Trống khi `Chờ xác nhận` hoặc đang trong danh sách chờ |
| `chan_tu`, `chan_den` | `datetime2(0)` | *(cache)* | Khung chặn trùng [`chan_tu`, `chan_den`). Bàn thường: [giờ hẹn, giờ hẹn + 2 giờ). Phòng VIP có decor: [giờ bắt đầu chuẩn bị decor, giờ hẹn + 2 giờ) (QT-BG-02) |
| `trang_thai` | `nvarchar(20)` | NN, CK `Chờ xác nhận`, `Bị từ chối`, `Chờ đến`, `Đã nhận bàn`, `Đã hủy`, `Không đến` | |
| `thoi_diem_gui` | `datetime2(0)` | NN | Lúc khách gửi hoặc nhân viên tiếp nhận |
| `nguoi_tiep_nhan_id` | `int` | FK → `nhan_vien` | Trống với kênh `Web` |
| `nguoi_xac_nhan_id` | `int` | FK → `nhan_vien` | Người chọn bàn: thu ngân phụ trách bàn hoặc quản lý ca |
| `thoi_diem_xac_nhan` | `datetime2(0)` | | |
| `ly_do_tu_choi` | `nvarchar(200)` | | Bắt buộc khi `Bị từ chối` |
| `thoi_diem_huy` | `datetime2(0)` | | Mốc tính hoàn cọc (QT-BG-11). Với kênh `Web` là giờ khách hủy (sau khi nhập mã xác nhận SMS, hoặc thành viên hủy trong tài khoản) |
| `ben_huy` | `nvarchar(15)` | CK `Khách`, `Hệ thống`, `Nhân viên` | `Hệ thống` khi quá hạn cọc |
| `ly_do_huy` | `nvarchar(200)` | | |
| `ghi_chu` | `nvarchar(300)` | | |

Ràng buộc:

- Hai đặt bàn của cùng một bàn, ở trạng thái `Chờ đến`, không được có khung [`chan_tu`, `chan_den`) giao nhau. Kiểm tra bằng trigger hoặc ở tầng nghiệp vụ. Vì mỗi khung dài 2 giờ tính từ giờ hẹn, hai khung giao nhau đúng khi hai giờ hẹn cách nhau dưới 2 giờ.
  - Ví dụ ở QT-BG-02: đặt P02 cho 16:00, khung [16:00, 18:00), giao với khung [17:30, 21:00) của tiệc có decor bắt đầu 17:30, nên bị chặn.
- Bàn xếp (`ban_id`) phải cùng loại với khu mong muốn (nếu có). Xếp bàn, đổi bàn, đổi khu không được đổi `loai_ban` của đặt bàn, vì loại quyết định ai xác nhận và xếp; khách muốn đổi loại thì hủy và đặt lại. Trigger `trg_dat_ban_loai_them`, `trg_dat_ban_loai_sua` (QT-BG-01).
- Có `goi_decor_mong_muon_id` thì gói phải đang dùng và `thoi_diem_gui` phải trước giờ hẹn ít nhất `dat_truoc_toi_thieu_gio` của gói (QT-BG-10). Trigger chặn lúc khách gửi.

#### `goi_decor`: gói decor (F1.1.9)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma` | `varchar(10)` | UQ, NN | |
| `ten` | `nvarchar(50)` | NN | Cơ bản, Sinh nhật, Sự kiện |
| `noi_dung` | `nvarchar(500)` | | Danh sách hạng mục mẫu |
| `gia` | `decimal(12,0)` | NN | 300.000, 800.000, 1.500.000 |
| `dat_truoc_toi_thieu_gio` | `smallint` | NN | 4, 24, 48 (QT-BG-10) |
| `thoi_gian_chuan_bi_phut` | `smallint` | NN | Sinh nhật 60 (mẫu 06); Cơ bản 60 (suy từ ví dụ QT-BG-11); Sự kiện chưa có số liệu (mục 11) |
| `dang_dung` | `bit` | NN | |

#### `vat_tu_goi`: gói decor – nguyên liệu loại vật tư (n–n có thuộc tính, QT-KH-12)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `goi_decor_id` | `int` | PK, FK | |
| `nguyen_lieu_id` | `int` | PK, FK, CK loại `Vật tư` | |
| `so_luong_moi_lan` | `decimal(12,3)` | NN | Gói Sinh nhật: 30 bóng xanh dương, 20 bóng trắng, 6 nến bàn, 1 cuộn băng dính |

Đồ dùng lại (khung cổng bóng, bộ chữ, khăn trải bàn) không phải vật tư kho, nên không có trong bảng này.

#### `hang_muc_goi_decor`: hạng mục mẫu của gói decor

Danh sách việc cần làm khi trang trí theo gói. Hệ thống dùng danh sách này để tự tạo việc decor kèm hạng mục cho ngày tiệc (BFD §4, QT-BG-12).

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `goi_decor_id` | `int` | PK, FK | |
| `thu_tu` | `smallint` | PK | |
| `noi_dung` | `nvarchar(200)` | NN | Ví dụ "Cổng bóng ở cửa phòng". Có thể chứa chỗ trống `{chu}`, `{mau}` để điền chữ thể hiện, màu chủ đạo của yêu cầu |

#### `phu_kien_decor`: bảng giá phụ kiện (F1.1.10)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma` | `varchar(10)` | UQ, NN | |
| `ten` | `nvarchar(100)` | NN | Bóng số cỡ lớn |
| `gia` | `decimal(12,0)` | NN | 100.000 |
| `nguyen_lieu_id` | `int` | FK, CK loại `Vật tư` | Vật tư tiêu hao kèm theo phụ kiện, nếu có |
| `so_luong_vat_tu` | `decimal(12,3)` | | |
| `dang_dung` | `bit` | NN | |

#### `yeu_cau_decor`: yêu cầu decor (F1.1.5, QT-BG-10, 11)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `so_phieu` | `varchar(30)` | UQ, NN | `YCD-20261110-07` |
| `dat_ban_id` | `int` | FK → `dat_ban`, UQ, NN | Đặt bàn phải có `loai_ban = 'VIP'` (đọc qua `v_dat_ban`) và `loai = 'Đặt trước'` |
| `goi_decor_id` | `int` | FK, NN | |
| `dip` | `nvarchar(100)` | | Sinh nhật 30 tuổi |
| `chu_the_hien` | `nvarchar(100)` | | HAPPY BIRTHDAY MINH ANH |
| `mau_chu_dao` | `nvarchar(50)` | | |
| `ghi_chu` | `nvarchar(300)` | | |
| `gio_phai_xong` | `datetime2(0)` | NN | Giờ hẹn − 30 phút |
| `gio_bat_dau_chuan_bi` | `datetime2(0)` | NN | Giờ phải xong − thời gian chuẩn bị của gói: 17:30 |
| `phi_decor` | `decimal(12,0)` | NN *(cache)* | Giá gói + tổng phụ kiện: 800.000 + 100.000 = 900.000 |
| `tien_coc` | `decimal(12,0)` | NN | 50% phí decor = 450.000 |
| `han_coc` | `datetime2(0)` | NN | min(thời điểm tạo + 24 giờ, giờ bắt đầu chuẩn bị) |
| `trang_thai` | `nvarchar(20)` | NN, CK `Chờ cọc`, `Đã xác nhận`, `Đang làm`, `Hoàn tất`, `Đã hủy` | |
| `nguoi_tao_id` | `int` | FK → `nhan_vien`, NN | Quản lý ca |
| `thoi_diem_tao` | `datetime2(0)` | NN | Phải trước giờ đến ít nhất `dat_truoc_toi_thieu_gio` của gói. Với yêu cầu khách gửi từ web kèm gói, mốc này là `dat_ban.thoi_diem_gui` *(đề xuất, mục 11 vấn đề 19)* |

#### `yc_decor_phu_kien`: yêu cầu decor – phụ kiện (n–n có thuộc tính)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `yeu_cau_decor_id` | `int` | FK, NN | |
| `phu_kien_decor_id` | `int` | FK | Trống khi là phụ kiện ngoài bảng giá |
| `ten_ngoai_bang_gia` | `nvarchar(100)` | | Bắt buộc khi `phu_kien_decor_id` trống |
| `so_luong` | `smallint` | NN | |
| `gia_luc_dat` | `decimal(12,0)` | NN | Chép giá bảng giá, hoặc giá chủ quán duyệt |
| `trang_thai_duyet` | `nvarchar(20)` | NN, CK `Không cần duyệt`, `Chờ duyệt`, `Đã duyệt`, `Từ chối` | Phụ kiện ngoài bảng giá cần chủ quán duyệt trước khi xác nhận yêu cầu (F1.1.6) |
| `nguoi_duyet_id`, `thoi_diem_duyet` | | FK → `nhan_vien` | |

#### `lich_su_doi_decor`: lịch sử thay đổi yêu cầu decor (YC-BG-10)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `yeu_cau_decor_id` | `int` | FK, NN | |
| `thoi_diem` | `datetime2(0)` | NN, CK < `gio_bat_dau_chuan_bi` | Chỉ đổi được trước giờ bắt đầu chuẩn bị (QT-BG-12) |
| `noi_dung_doi` | `nvarchar(300)` | NN | Ví dụ màu chủ đạo hồng → xanh dương và trắng |
| `phi_truoc`, `phi_sau` | `decimal(12,0)` | NN | |
| `nguoi_sua_id` | `int` | FK → `nhan_vien`, NN | |

#### `viec_decor`: việc decor (F1.1.7, F1.1.8)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `yeu_cau_decor_id` | `int` | FK, UQ, NN | |
| `thoi_diem_bat_dau` | `datetime2(0)` | | Bấm bắt đầu: yêu cầu decor chuyển `Đang làm`, hệ thống lập phiếu `XD-` chờ xác nhận. Việc decor được hệ thống tạo sẵn khi yêu cầu chuyển `Đã xác nhận` (mục 8), lúc đó cột này còn trống |
| `thoi_diem_hoan_tat` | `datetime2(0)` | CK ≤ `gio_phai_xong` để được tính đúng hạn | 18:22 |
| `nguoi_xac_nhan_id` | `int` | FK → `nhan_vien` | Quản lý ca kiểm tra theo hạng mục và ảnh |

#### `phan_cong_decor`: việc decor – nhân viên

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `viec_decor_id` | `int` | PK, FK | |
| `nhan_vien_id` | `int` | PK, FK | Ví dụ hai phục vụ ca B |

#### `hang_muc_decor`: danh sách hạng mục để đánh dấu

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `viec_decor_id` | `int` | FK, NN | |
| `thu_tu` | `smallint` | NN | |
| `noi_dung` | `nvarchar(200)` | NN | Cổng bóng ở cửa phòng |
| `da_xong` | `bit` | NN | |
| `gio_xong` | `datetime2(0)` | | |
| `nguoi_danh_dau_id` | `int` | FK → `nhan_vien` | |

#### `anh_xac_nhan_decor`: ảnh chụp phòng sau khi decor

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `viec_decor_id` | `int` | FK, NN | |
| `duong_dan` | `varchar(255)` | NN | Ảnh lưu ở thư mục tệp, bảng chỉ lưu đường dẫn |
| `thoi_diem_tai` | `datetime2(0)` | NN | |
| `nguoi_tai_id` | `int` | FK → `nhan_vien`, NN | |

### 3.6. Gọi món (TV1, BFD F1.2)

#### `don_goi_mon`: order (F1.2.2)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `so_order` | `varchar(30)` | UQ, NN | `OD-20261114-031` |
| `ngay_kd` | `date` | NN | |
| `ban_id` | `int` | FK → `ban`, NN | Bàn hiện tại. Đổi khi chuyển bàn, lịch sử ở `lich_su_ban_order` |
| `dat_ban_id` | `int` | FK → `dat_ban`, UQ | Đặt bàn được nhận vào order này, nếu có |
| `so_khach` | `smallint` | NN | |
| `thoi_diem_mo` | `datetime2(0)` | NN | Lúc xếp bàn: 18:40 |
| `nguoi_mo_id` | `int` | FK → `nhan_vien`, NN | Thu ngân phụ trách bàn, hoặc quản lý ca với phòng VIP |
| `trang_thai` | `nvarchar(15)` | NN, CK `Đang mở`, `Đã đóng` | |
| `ly_do_dong` | `nvarchar(30)` | CK `Thanh toán`, `Gộp bàn`, `Khách đi, chưa gọi món`, `Khách bỏ về không trả tiền` | Hai lý do sau: order đóng mà không thu tiền (QT-HD-12) |
| `thoi_diem_dong` | `datetime2(0)` | | |
| `gop_vao_order_id` | `int` | FK → `don_goi_mon` | Order đích khi bị gộp (QT-BG-05) |
| `tach_tu_order_id` | `int` | FK → `don_goi_mon` | Order nguồn khi được mở do tách bàn (QT-BG-13) |
| `phien_ban` | `rowversion` | | Chống cập nhật đồng thời (NFR-05) |

Ràng buộc quan trọng nhất của nhóm này: **mỗi bàn tối đa một order đang mở** (QT-BG-01), viết bằng chỉ mục duy nhất có điều kiện (mục 6.1) cho bàn chính và trigger cho bàn ghép. Bàn ghép cũng tính là bàn của order: một bàn không được vừa là bàn chính của order này vừa là bàn ghép của order khác. View `v_ban_dang_mo` liệt kê mọi bàn đang thuộc order mở, cả bàn chính và bàn ghép.

**Ghép bàn khác gộp bàn.** Ghép bàn là xếp một nhóm khách vào nhiều bàn liền kề, chỉ có một order. Gộp bàn là hai bàn đã có order riêng nhập lại thành một (QT-BG-05).

#### `order_ban_ghep`: order – bàn ghép thêm (n–n có thuộc tính, F1.1.1, KT-65)

Màn F1.1.1 cho ghép nhiều bàn liền kề, nên bàn ghép là bảng riêng thay cho cột `ban_ghep_id` cũ.

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `don_goi_mon_id` | `int` | PK, FK → `don_goi_mon` | Order đang mở |
| `ban_id` | `int` | PK, FK → `ban` | Bàn ghép thêm, khác bàn chính |
| `thoi_diem_ghep` | `datetime2(0)` | NN | |
| `thoi_diem_bo` | `datetime2(0)` | | Bỏ ghép thì ghi giờ, không xóa dòng; ghi một lần |
| `nguoi_thuc_hien_id` | `int` | FK → `nhan_vien`, NN | |

Bàn ghép phải liền kề bàn chính hoặc một bàn đang ghép của cùng order (`v_ban_lien_ke`), và không thuộc order mở nào khác. Ghép bàn thì bàn → `Đang phục vụ`; bỏ ghép thì bàn → `Chờ dọn`.

#### `lich_su_ban_order`: lịch sử bàn của order (QT-BG-05, 13)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `don_goi_mon_id` | `int` | FK, NN | |
| `loai` | `nvarchar(15)` | NN, CK `Mở bàn`, `Ghép bàn`, `Chuyển bàn`, `Gộp bàn`, `Tách bàn` | |
| `ban_tu_id` | `int` | FK → `ban` | |
| `ban_den_id` | `int` | FK → `ban`, NN | |
| `order_lien_quan_id` | `int` | FK → `don_goi_mon` | Order bị gộp, hoặc order mới khi tách |
| `thoi_diem` | `datetime2(0)` | NN | |
| `nguoi_thuc_hien_id` | `int` | FK → `nhan_vien`, NN | |

#### `dong_order`: order – món (n–n có thuộc tính, QT-BG-03, 04, 06, 09)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `don_goi_mon_id` | `int` | FK, NN | |
| `mon_id` | `int` | FK, NN | |
| `so_luong_goi` | `smallint` | NN, CK > 0 | 24 |
| `so_luong_tra_lai` | `smallint` | NN, mặc định 0 | Đồ uống chưa mở trả lại: 3 |
| `so_luong_huy` | `smallint` | NN, mặc định 0 | Hủy trước chế biến hoặc sau chế biến được duyệt |
| `so_luong_tinh` | `smallint` | *(dẫn xuất)*, CK ≥ 0 | `goi − tra_lai − huy`: 21. Đọc qua `v_dong_order` |
| `gia_luc_goi` | `decimal(12,0)` | NN | Chép từ giá hiện hành (QT-TD-01) |
| `ghi_chu` | `nvarchar(200)` | | Ít cay |
| `nguon` | `nvarchar(10)` | NN, CK `Phục vụ`, `QR` | |
| `nguoi_goi_id` | `int` | FK → `nhan_vien` | Bắt buộc khi nguồn `Phục vụ` |
| `tai_khoan_khach_id` | `int` | FK → `tai_khoan_khach` | Khách gọi qua QR, nếu đã đăng nhập |
| `thoi_diem_goi` | `datetime2(0)` | NN | Giờ gọi gốc, giữ nguyên khi chuyển hoặc tách bàn |
| `nguoi_xac_nhan_id` | `int` | FK → `nhan_vien` | Phục vụ khu vực xác nhận dòng QR |
| `thoi_diem_xac_nhan` | `datetime2(0)` | | |
| `han_ra_mon` | `datetime2(0)` | | Giờ gọi (hoặc giờ xác nhận với dòng QR) + thời gian chuẩn |
| `thoi_diem_bat_dau` | `datetime2(0)` | | Mốc `Đang làm` |
| `thoi_diem_xong` | `datetime2(0)` | | Mốc `Đã xong`, dùng tính thời gian ra món (QT-BC-05) |
| `thoi_diem_phuc_vu` | `datetime2(0)` | | Mốc `Đã phục vụ`. Bắt buộc khi trạng thái `Đã phục vụ` |
| `nguoi_phuc_vu_id` | `int` | FK → `nhan_vien` | Phục vụ xác nhận `Đã phục vụ` khi bưng món ra (F1.2.2) |
| `trang_thai` | `nvarchar(20)` | NN, CK `Chờ xác nhận`, `Chờ làm`, `Đang làm`, `Đã xong`, `Đã phục vụ`, `Đã hủy`, `Hủy sau chế biến` | |

Dòng tách từ dòng khác ghi ở bảng `dong_order_tach` (dưới đây), không ở cột của `dong_order`.

Quy ước:

- **Mỗi dòng có đúng một trạng thái chế biến.** Muốn hủy sau chế biến chỉ một phần số lượng của dòng thì tách dòng trước, giống cách tách bàn.
- **Màu vàng, đỏ** trên màn hình bếp tính lúc hiển thị từ `han_ra_mon` và giờ hiện tại, không lưu.
- **Màn hình bếp không thấy giá:** API của hệ thống con Bếp và bar không trả cột `gia_luc_goi` (YC-BG-09).

#### `dong_order_tach`: dòng order tách từ dòng khác (QT-BG-05, QT-BG-13)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `dong_order_id` | `int` | PK, FK → `dong_order` | Dòng mới sinh ra khi tách một phần số lượng sang order khác |
| `tach_tu_dong_id` | `int` | FK → `dong_order`, NN, CK ≠ `dong_order_id` | Dòng gốc |

Tách khỏi `dong_order` vì dòng gốc quyết định món, giá lúc gọi, giờ gọi của dòng mới: để cột `tach_tu_dong_id` trong `dong_order` thì `tach_tu_dong_id → mon_id, gia_luc_goi` vi phạm BCNF (mục 12). Trigger kiểm tra dòng mới cùng món, giá lúc gọi, giờ gọi với dòng gốc.

#### `huy_mon`: nhật ký hủy món (F1.2.3, QT-BG-04)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `dong_order_id` | `int` | FK, NN | |
| `so_luong` | `smallint` | NN, CK > 0 | |
| `giai_doan` | `nvarchar(25)` | NN, CK `Trước chế biến`, `Sau chế biến`, `Khách hủy dòng QR`, `Phục vụ từ chối dòng QR` | |
| `ly_do` | `nvarchar(200)` | NN | |
| `nguoi_de_nghi_id` | `int` | FK → `nhan_vien` | Trống khi khách tự hủy dòng QR |
| `thoi_diem_de_nghi` | `datetime2(0)` | NN | |
| `trang_thai` | `nvarchar(20)` | NN, CK `Đã hủy`, `Chờ duyệt`, `Đã duyệt`, `Từ chối` | Trước chế biến thì `Đã hủy` ngay; sau chế biến thì `Chờ duyệt` |
| `nguoi_duyet_id` | `int` | FK → `nhan_vien` | Quản lý ca |
| `thoi_diem_duyet` | `datetime2(0)` | | |
| `gia_tri_hao_hut` | `decimal(12,0)` | | Giá vốn nguyên liệu xuất hao hụt, cho báo cáo thất thoát |

#### `tra_lai_do_uong`: trả lại đồ uống chưa mở (QT-BG-06)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `dong_order_id` | `int` | FK, NN | |
| `so_luong` | `smallint` | NN, CK > 0 | |
| `thoi_diem` | `datetime2(0)` | NN | 21:44 |
| `nguoi_ghi_id` | `int` | FK → `nhan_vien`, NN | |

Không cần duyệt, không ghi hao hụt. Lượng giữ tương ứng được trả lại.

#### `nhat_ky_goi_bi_chan`: gọi món bị chặn do hết tồn (QT-BG-03, F1.7.5)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ngay_kd` | `date` | NN | |
| `thoi_diem` | `datetime2(0)` | NN | 20:38 |
| `don_goi_mon_id` | `int` | FK, NN | |
| `mon_id` | `int` | FK, NN | M034 |
| `so_luong_goi` | `smallint` | NN | 1 |
| `so_phan_con_lai` | `smallint` | NN | 0 |
| `nguon` | `nvarchar(10)` | NN, CK `Phục vụ`, `QR` | |
| `nhan_vien_id` | `int` | FK | |

### 3.7. Hóa đơn và thanh toán (TV2, BFD F1.5)

#### `chuong_trinh_giam_gia`: chương trình giảm giá (F1.5.10, QT-HD-02)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma` | `varchar(10)` | UQ, NN | `KM-11` |
| `ten` | `nvarchar(150)` | NN | Giảm 5% món ăn cho hóa đơn từ 1.000.000 đồng |
| `loai_giam` | `nvarchar(10)` | NN, CK `%`, `Số tiền` | |
| `muc_giam` | `decimal(12,2)` | NN, CK > 0 | 5 (%), hoặc số tiền |
| `giam_toi_da` | `decimal(12,0)` | | Trần số tiền giảm khi giảm theo % |
| `hoa_don_toi_thieu` | `decimal(12,0)` | NN, mặc định 0 | Xét trên tạm tính của **cả order**, kể cả khi tách hóa đơn (QT-HD-10) |
| `pham_vi` | `nvarchar(20)` | NN, CK `Toàn hóa đơn`, `Theo nhóm món`, `Theo món` | Theo nhóm món lấy từ `ctgg_nhom_mon`, theo món lấy từ `ctgg_mon` |
| `gio_tu`, `gio_den` | `time(0)` | | Khung giờ áp dụng, trống là cả ngày |
| `thu_ap_dung` | `varchar(7)` | | Chuỗi các thứ áp dụng, ví dụ `234567` (thứ Hai = 2, Chủ nhật = 8 ghi là `8`) *(đề xuất)*; trống là mọi ngày |
| `hieu_luc_tu`, `hieu_luc_den` | `datetime2(0)` | NN, (đến có thể trống) | |
| `dang_dung` | `bit` | NN | |
| `nguoi_ban_hanh_id` | `int` | FK → `nhan_vien`, NN | Chủ quán |

#### `ctgg_nhom_mon`: chương trình – nhóm món được giảm

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `chuong_trinh_giam_gia_id` | `int` | PK, FK | |
| `nhom_mon_id` | `int` | PK, FK | KM-11 gồm mọi nhóm có `loai = 'Món ăn'` |

#### `ctgg_mon`: chương trình – món được giảm (F1.5.10)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `chuong_trinh_giam_gia_id` | `int` | PK, FK | |
| `mon_id` | `int` | PK, FK → `mon` | Ví dụ KM-12 chỉ giảm lẩu thái hải sản và gà rang muối *(giả định)* |

Trigger giữ phạm vi nhất quán: `ctgg_nhom_mon` chỉ nhận chương trình `Theo nhóm món`, `ctgg_mon` chỉ nhận chương trình `Theo món`; muốn đổi phạm vi thì bỏ các dòng phạm vi cũ trước. Khi lập hóa đơn, `dong_hoa_don.thuoc_dien_giam` = 1 nếu món thuộc nhóm (hoặc là món) trong phạm vi.

#### `phu_thu`: phụ thu (F1.5.11, QT-HD-03)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma` | `varchar(10)` | UQ, NN | |
| `ten` | `nvarchar(100)` | NN | |
| `loai` | `nvarchar(15)` | NN, CK `Phòng riêng`, `Ngày lễ` | |
| `cach_tinh` | `nvarchar(10)` | NN, CK `%`, `Số tiền` | |
| `gia_tri` | `decimal(12,2)` | NN | 10 (%) với phòng riêng *(giả định)* |
| `hieu_luc_tu`, `hieu_luc_den` | `date` | | |
| `dang_dung` | `bit` | NN | |

#### `ngay_le`: danh sách ngày lễ có phụ thu

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `ngay` | `date` | PK | 02/09/2026 |
| `ten` | `nvarchar(100)` | NN | |
| `phu_thu_id` | `int` | FK → `phu_thu`, NN | Phụ thu áp cho ngày đó |

#### `hoa_don`: hóa đơn (F1.5.1, F1.5.2, F1.5.3)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `so_hoa_don` | `varchar(30)` | UQ, NN | `HD-20261114-0047` |
| `don_goi_mon_id` | `int` | FK, NN | Hóa đơn chỉ lập từ order đang mở (QT-HD-01) |
| `thu_tu_tach` | `smallint` | NN, mặc định 1 | 1, 2, … khi tách hóa đơn (QT-HD-10) |
| `ngay_kd` | `date` | NN | Ghi lại khi thanh toán. Hóa đơn tạm in lúc 23:50 nhưng trả lúc 00:30 thì vẫn thuộc ngày kinh doanh của thời điểm thanh toán |
| `ban_id` | `int` | *(dẫn xuất)* | Bàn của order (`don_goi_mon_id → ban_id`). Đọc qua `v_hoa_don` |
| `so_khach` | `smallint` | NN | |
| `trang_thai` | `nvarchar(20)` | NN, CK `Tạm`, `Đã hủy`, `Đã thanh toán` | |
| `so_lan_in` | `smallint` | NN | |
| `tam_tinh` | `decimal(12,0)` | NN *(cache)* | Tổng `so_luong × dong_order.gia_luc_goi` của các dòng hóa đơn |
| `loai_uu_dai` | `nvarchar(15)` | *(dẫn xuất)* | `Chương trình` khi có `chuong_trinh_giam_gia_id`, `Voucher` khi có voucher gắn vào, còn lại `Không`. Mỗi hóa đơn tối đa một ưu đãi (QT-KQ-06). Không lưu vì `chuong_trinh_giam_gia_id → loai_uu_dai` (mục 12). Đọc qua `v_hoa_don` |
| `chuong_trinh_giam_gia_id` | `int` | FK | Chương trình giảm giá áp cho hóa đơn. Không có khi đã gắn voucher |
| `voucher_id` | `int` | *(dẫn xuất)* | Voucher gắn vào hóa đơn ghi một chiều ở `voucher.hoa_don_id` (UQ). Không lưu ở đây vì `voucher_id → tai_khoan_khach_id` (mục 12). Đọc qua `v_hoa_don`. Có `tien_giam_uu_dai` mà không có chương trình thì phải có voucher gắn vào khi thanh toán |
| `tien_giam_uu_dai` | `decimal(12,0)` | NN, mặc định 0 | Đã làm tròn 1.000 đồng (QT-HD-08). Khi tách hóa đơn là phần được phân bổ cho hóa đơn này |
| `tien_giam_ngoai_ct` | `decimal(12,0)` | NN, mặc định 0 | Từ `de_nghi_giam_gia` đã duyệt, phân bổ như trên. Bằng 0 khi áp voucher *(giả định, QT-KQ-06)* |
| `phu_thu_phong_rieng` | `decimal(12,0)` | NN, mặc định 0 | 10% × (tạm tính − giảm giá) khi bàn thuộc khu phòng riêng |
| `phu_thu_ngay_le` | `decimal(12,0)` | NN, mặc định 0 | |
| `yeu_cau_decor_id` | `int` | FK, UQ (khi có) | Phí decor chỉ vào một hóa đơn, mặc định hóa đơn tách đầu tiên |
| `phi_decor` | `decimal(12,0)` | NN, mặc định 0 | Không giảm giá, không tính phụ thu (QT-HD-09) |
| `tong_cong` | `decimal(12,0)` | *(dẫn xuất)* | tạm tính − giảm + phụ thu + phí decor. Đọc qua `v_hoa_don` |
| `tru_coc` | `decimal(12,0)` | NN, mặc định 0 | Tổng phiếu thu cọc `Đang giữ` của yêu cầu decor |
| `tong_phai_tra` | `decimal(12,0)` | *(dẫn xuất)*, CK ≥ 0 | `tong_cong − tru_coc`. Tổng các khoản thanh toán phải bằng số này |
| `tai_khoan_khach_id` | `int` | FK → `tai_khoan_khach` | Tối đa một tài khoản. Không gắn thêm sau khi đã thanh toán (QT-KQ-02) |
| `cach_gan_tai_khoan` | `nvarchar(10)` | CK `QR`, `SĐT` | Gắn bằng SĐT chỉ để tích điểm, không dùng được voucher |
| `diem_cong` | `int` | NN, mặc định 0 | `floor((tong_phai_tra − phi_decor + tru_coc) / 10.000)` (QT-KQ-03) |
| `phuc_vu_id` | `int` | FK → `nhan_vien` | Phục vụ khu vực của bàn, để in trên hóa đơn |
| `nguoi_lap_id` | `int` | FK → `nhan_vien`, NN | Thu ngân thanh toán |
| `thoi_diem_lap` | `datetime2(0)` | NN | |
| `thoi_diem_thanh_toan` | `datetime2(0)` | | 21:50 |
| `phan_ca_id` | `int` | FK → `phan_ca` | Ca của thu ngân nhận tiền. Phiếu chốt ca cộng theo cột này |
| `ly_do_huy` | `nvarchar(200)` | | Order thay đổi, chuyển, gộp, tách bàn… |
| `thoi_diem_huy` | `datetime2(0)` | | |
| `phien_ban` | `rowversion` | | Chống thanh toán trùng (NFR-05) |

**Thứ tự tính tiền** (QT-HD-02, 03, 08, 09):

1. Tạm tính.
2. Giảm giá: một ưu đãi (chương trình hoặc voucher, chọn mức lợi hơn cho khách), cộng giảm ngoài chương trình nếu được duyệt.
3. Phụ thu tính trên số tiền đã trừ giảm giá.
4. Cộng phí decor.
5. Trừ cọc.

Hóa đơn phòng P02 ở mẫu 06: 4.200.000 − 130.000 + 407.000 + 900.000 = 5.377.000; trừ cọc 450.000 còn **4.927.000**.

Hóa đơn `Đã thanh toán` không sửa được bất kỳ cột nào. Mọi sai sót xử lý bằng `phieu_hoan_tien` (QT-HD-05).

#### `dong_hoa_don`: hóa đơn – dòng order (n–n có thuộc tính, QT-HD-01, 10)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `hoa_don_id` | `int` | FK, NN | |
| `dong_order_id` | `int` | FK, NN | |
| `so_luong` | `smallint` | NN, CK > 0 | Số lượng của dòng order tính vào hóa đơn này |
| `don_gia` | `decimal(12,0)` | *(dẫn xuất)* | Bằng `dong_order.gia_luc_goi` (`dong_order_id → don_gia`). Đọc qua `v_dong_hoa_don` |
| `thanh_tien` | `decimal(12,0)` | *(dẫn xuất)* | `so_luong × don_gia` |
| `thuoc_dien_giam` | `bit` | NN | Món thuộc phạm vi ưu đãi đang áp |
| `giam_gia_phan_bo` | `decimal(12,0)` | NN, mặc định 0 | Phần giảm giá của hóa đơn chia cho dòng, theo tỷ lệ giá trị. Dùng cho doanh thu món (QT-BC-02) |
| `phu_thu_phan_bo` | `decimal(12,0)` | NN, mặc định 0 | |

UQ (`hoa_don_id`, `dong_order_id`). Ràng buộc liên bảng (mục 6.3): với mỗi dòng order, tổng `so_luong` trên các hóa đơn chưa hủy ≤ `so_luong_tinh`. Khi order đóng thì tổng đó phải **bằng** `so_luong_tinh`, nghĩa là mỗi đơn vị món vào đúng một hóa đơn.

#### `khoan_thanh_toan`: hóa đơn – phương thức thanh toán (n–n có thuộc tính, QT-HD-04)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `hoa_don_id` | `int` | FK, NN | |
| `phuong_thuc_tt_id` | `int` | FK, NN | |
| `so_tien` | `decimal(12,0)` | NN, CK > 0 | |
| `tien_khach_dua` | `decimal(12,0)` | | Bắt buộc với tiền mặt, CK ≥ `so_tien` |
| `tien_thua` | `decimal(12,0)` | *(dẫn xuất)* | `tien_khach_dua − so_tien`. Đọc qua `v_khoan_thanh_toan` |
| `ma_giao_dich` | `varchar(50)` | | Bắt buộc khi `phuong_thuc_tt.bat_buoc_ma_gd = 1`, ví dụ `FT26318-0047` |

Giờ thu là `hoa_don.thoi_diem_thanh_toan`; thu ngân là chủ của `hoa_don.phan_ca_id`. Mọi khoản của một hóa đơn được thu trong cùng một lần thanh toán nên không ghi lại ở đây (12.2).

#### `de_nghi_giam_gia`: giảm giá ngoài chương trình (F1.5.4)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `don_goi_mon_id` | `int` | FK, NN | Gắn với order, không gắn với hóa đơn tạm. Hóa đơn tạm bị hủy và lập lại thì đề nghị vẫn còn; khi tách hóa đơn, số giảm được phân bổ (QT-HD-10) |
| `loai_giam` | `nvarchar(10)` | NN, CK `%`, `Số tiền` | |
| `muc_giam` | `decimal(12,2)` | NN | |
| `so_tien_giam` | `decimal(12,0)` | NN | |
| `ty_le_tren_tam_tinh` | `decimal(5,2)` | NN | Quyết định cấp duyệt |
| `nhom_ly_do` | `nvarchar(30)` | NN, CK danh sách lý do *(đề xuất)*: `Món lỗi`, `Phục vụ chậm`, `Sự cố`, `Khác` | Không có lựa chọn "khách quen" (QT-KQ-04). Không ghi ở dạng chữ tự do để dữ liệu báo cáo sạch |
| `ly_do_chi_tiet` | `nvarchar(200)` | NN | |
| `nguoi_de_nghi_id` | `int` | FK → `nhan_vien`, NN | Thu ngân |
| `thoi_diem_de_nghi` | `datetime2(0)` | NN | |
| `cap_duyet` | `nvarchar(15)` | NN, CK `Quản lý ca`, `Chủ quán` | Trên 20% tạm tính thì chủ quán duyệt |
| `trang_thai` | `nvarchar(20)` | NN, CK `Chờ duyệt`, `Đã duyệt`, `Từ chối`, `Đã hủy` | |
| `nguoi_duyet_id` | `int` | FK → `nhan_vien`, CK ≠ `nguoi_de_nghi_id` | Chặn tự đề nghị rồi tự duyệt khi quản lý ca kiêm thu ngân (câu hỏi xác minh ở README §7) |
| `thoi_diem_duyet` | `datetime2(0)` | | |

#### `phieu_hoan_tien`: phiếu hoàn tiền (F1.5.6, QT-HD-05)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `so_phieu` | `varchar(30)` | UQ, NN | `HT-20261114-01` |
| `hoa_don_id` | `int` | FK, NN, hóa đơn phải `Đã thanh toán` | `HD-20261114-0039` |
| `ngay_kd` | `date` | NN | Ngày của phiếu. Hoàn tiền tính vào ngày này (QT-BC-01) |
| `so_tien_hoan` | `decimal(12,0)` | NN, CK > 0 | Tổng `dong_hoan.so_tien` |
| `phuong_thuc_tt_id` | `int` | FK, NN | |
| `ly_do` | `nvarchar(300)` | NN | |
| `nguoi_de_nghi_id` | `int` | FK → `nhan_vien`, NN | |
| `thoi_diem_lap` | `datetime2(0)` | NN | |
| `cap_duyet` | `nvarchar(15)` | NN, CK `Quản lý ca`, `Chủ quán` | Chủ quán duyệt khi đã quá ngày kinh doanh của hóa đơn |
| `trang_thai` | `nvarchar(20)` | NN, CK `Chờ duyệt`, `Đã duyệt`, `Từ chối` | |
| `nguoi_duyet_id` | `int` | FK → `nhan_vien`, CK ≠ `nguoi_de_nghi_id` | |
| `thoi_diem_duyet` | `datetime2(0)` | | |
| `phan_ca_id` | `int` | FK → `phan_ca` | Ca của người chi tiền, không được là ca đã chốt (QT-HD-07) |
| `thoi_diem_chi` | `datetime2(0)` | | Lúc thu ngân chi tiền, sau khi phiếu được duyệt (QT-HD-05). `Đã duyệt` mà trống là chưa chi. Người chi là chủ của `phan_ca_id` |
| `diem_tru` | `int` | NN, mặc định 0 | Điểm trừ theo số tiền hoàn, nếu hóa đơn có gắn tài khoản khách |

#### `dong_hoan`: dòng hoàn tiền

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `phieu_hoan_tien_id` | `int` | FK, NN | |
| `dong_hoa_don_id` | `int` | FK, NN | Dòng món bị hoàn |
| `so_luong` | `smallint` | NN | |
| `so_tien` | `decimal(12,0)` | NN | Tổng hoàn của một dòng không vượt thành tiền sau giảm của dòng đó |
| `da_phuc_vu` | `bit` | NN | |
| `hoan_nhap_kho` | `bit` | NN, CK = 1 chỉ khi `da_phuc_vu = 0` | Hoàn món chưa phục vụ thì nhập lại kho theo định mức (QT-HD-06) |

#### `phieu_thu_coc`: phiếu thu cọc decor (F1.5.7, QT-HD-09)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `so_phieu` | `varchar(30)` | UQ, NN | `TC-20261110-01` |
| `yeu_cau_decor_id` | `int` | FK, NN | Qua đó ra được đặt phòng `DP-20261110-07` |
| `so_tien` | `decimal(12,0)` | NN, CK > 0 | 450.000 |
| `phuong_thuc_tt_id` | `int` | FK, NN | |
| `ma_giao_dich` | `varchar(50)` | | Nội dung chuyển khoản "DP20261110-07" |
| `thoi_diem` | `datetime2(0)` | NN, CK ≤ `yeu_cau_decor.han_coc` | 15:05 ngày 10/11 |
| `ngay_kd` | `date` | NN | |
| `phan_ca_id` | `int` | FK → `phan_ca`, NN | Cọc tiền mặt cộng vào két của ca này. Thu ngân nhận cọc là chủ của ca |
| `trang_thai` | `nvarchar(25)` | NN, CK `Đang giữ`, `Đã trừ vào hóa đơn`, `Đã hoàn`, `Đã chuyển doanh thu` | |
| `ngay_kd_ghi_doanh_thu` | `date` | | Ngày hủy muộn hoặc ngày xác nhận khách không đến, khi `Đã chuyển doanh thu` (QT-BC-01) |

Một yêu cầu decor có thể có nhiều phiếu thu nếu khách cọc làm nhiều lần. Đủ cọc là khi tổng các phiếu `Đang giữ` ≥ `yeu_cau_decor.tien_coc`. Lúc đó yêu cầu chuyển `Đã xác nhận`, bàn chuyển `Đã đặt`.

Hóa đơn đã trừ cọc là hóa đơn chưa hủy có cùng `yeu_cau_decor_id` (mỗi yêu cầu chỉ có một, chỉ mục `ux_hoa_don_decor`), nên phiếu không ghi `hoa_don_id` (12.2).

#### `phieu_hoan_coc`: phiếu hoàn cọc decor (F1.5.8, QT-HD-11)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `so_phieu` | `varchar(30)` | UQ, NN | `HCO-…` *(đề xuất)* |
| `phieu_thu_coc_id` | `int` | FK, UQ, NN | |
| `thoi_diem_khach_huy` | `datetime2(0)` | NN | Chép từ `dat_ban.thoi_diem_huy` |
| `so_tien` | `decimal(12,0)` | NN | Bằng số tiền phiếu thu |
| `phuong_thuc_tt_id` | `int` | FK, NN | Đúng phương thức đã cọc *(giả định)* |
| `ma_giao_dich` | `varchar(50)` | | |
| `han_hoan` | `datetime2(0)` | NN | Thời điểm hủy + 3 ngày *(giả định)* |
| `nguoi_lap_id` | `int` | FK → `nhan_vien`, NN | Thu ngân thanh toán |
| `trang_thai` | `nvarchar(20)` | NN, CK `Chờ duyệt`, `Đã duyệt`, `Từ chối`, `Đã chi` | |
| `nguoi_duyet_id`, `thoi_diem_duyet` | | FK → `nhan_vien` | Quản lý ca, không giới hạn trong ngày kinh doanh của phiếu thu |
| `thoi_diem_chi` | `datetime2(0)` | | |
| `phan_ca_id` | `int` | FK → `phan_ca` | Ca đang mở lúc chi, nếu chi tiền mặt |

Chỉ được lập khi `gio_hen − thoi_diem_khach_huy ≥ GIO_HUY_HOAN_COC` (24 giờ, tính cả đúng mốc), kiểm bằng trigger `trg_hoan_coc_them`. Hủy muộn không lập phiếu hoàn, phiếu thu chuyển thẳng `Đã chuyển doanh thu`. Bản trước lưu cột `du_dieu_kien_hoan` với CK `= 1`; cột luôn bằng 1 là cột hằng nên đã bỏ (mục 12).

#### `phieu_chot_ca`: phiếu chốt ca thu ngân (F1.5.9, QT-HD-07)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `so_phieu` | `varchar(30)` | UQ, NN | `CC-…` *(đề xuất)* |
| `phan_ca_id` | `int` | FK, UQ, NN | Dòng lịch ca của thu ngân giữ vai thanh toán |
| `ngay_kd` | `date` | NN | |
| `tien_dau_ca` | `decimal(12,0)` | NN | 2.000.000, chép từ bảng `tien_dau_ca` thu ngân đã xác nhận đầu ca |
| `so_hoa_don` | `smallint` | NN | 48 |
| `tien_mat_he_thong` | `decimal(12,0)` | *(dẫn xuất)* | `so_he_thong` của dòng tiền mặt: tiền đầu ca + thu tiền mặt + cọc thu tiền mặt − hoàn tiền mặt − hoàn cọc tiền mặt. Đọc qua `v_phieu_chot_ca` |
| `tien_mat_thuc_te` | `decimal(12,0)` | *(dẫn xuất)* | `so_thuc_te` của dòng tiền mặt (thu ngân đếm). Đọc qua `v_phieu_chot_ca` |
| `chenh_lech` | `decimal(12,0)` | *(dẫn xuất)* | Thực tế − hệ thống. Đọc qua `v_phieu_chot_ca` |
| `ly_do_chenh_lech` | `nvarchar(300)` | | Bắt buộc khi chênh lệch tiền mặt ≠ 0 (trigger `trg_chot_ca_ly_do_*`) |
| `da_bao_chu_quan` | `bit` | NN | Tự bật khi chênh lệch tuyệt đối > 50.000 |
| `thoi_diem_chot` | `datetime2(0)` | NN | 00:40 ngày 15/11 |
| `nguoi_nhan_id` | `int` | FK → `nhan_vien` | Quản lý ca nhận bàn giao |
| `thoi_diem_nhan` | `datetime2(0)` | | |
| `trang_thai` | `nvarchar(20)` | NN, CK `Chờ nhận`, `Đã nhận` | *(tên đề xuất)* |

#### `dong_chot_ca`: tổng theo phương thức

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `phieu_chot_ca_id` | `int` | PK, FK | |
| `phuong_thuc_tt_id` | `int` | PK, FK | |
| `thu_hoa_don` | `decimal(12,0)` | NN | |
| `hoan_tien` | `decimal(12,0)` | NN | |
| `thu_coc` | `decimal(12,0)` | NN | |
| `hoan_coc` | `decimal(12,0)` | NN | |
| `so_he_thong` | `decimal(12,0)` | *(dẫn xuất)* | `thu_hoa_don − hoan_tien + thu_coc − hoan_coc`, tiền mặt cộng `phieu_chot_ca.tien_dau_ca`. Đọc qua `v_dong_chot_ca` |
| `so_thuc_te` | `decimal(12,0)` | NN, CK ≥ 0 | Tiền mặt: thu ngân đếm. Chuyển khoản, thẻ: số đối chiếu sao kê |
| `chenh_lech` | `decimal(12,0)` | *(dẫn xuất)* | Đọc qua `v_dong_chot_ca` |

#### `tien_dau_ca`: tiền đầu ca (F1.5.9, QT-HD-07)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `phan_ca_id` | `int` | FK, UQ, NN | Dòng lịch ca của thu ngân nhận két |
| `so_tien` | `decimal(12,0)` | NN, CK ≥ 0 | |
| `nguoi_giao_id`, `thoi_diem_giao` | | FK → `nhan_vien`, NN | Quản lý ca |
| `thoi_diem_xac_nhan` | `datetime2(0)` | | Thu ngân đếm két và xác nhận; từ đó không sửa được |

#### `phieu_khach_bo_ve`: khách bỏ về không trả tiền (F1.2.1, F1.2.3, QT-HD-12)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `don_goi_mon_id` | `int` | FK, NN | Mỗi order tối đa một phiếu `Chờ duyệt` hoặc `Đã duyệt` |
| `nguoi_bao_id`, `thoi_diem_bao` | | FK → `nhan_vien`, NN | Phục vụ hoặc thu ngân |
| `ly_do` | `nvarchar(300)` | NN | |
| `trang_thai` | `nvarchar(15)` | NN, CK `Chờ duyệt`, `Đã duyệt`, `Từ chối`, `Đã hủy` | `Đã hủy` khi order đóng theo cách khác, ví dụ khách quay lại trả tiền |
| `nguoi_duyet_id`, `thoi_diem_duyet` | | FK → `nhan_vien`, CK ≠ `nguoi_bao_id` | Quản lý ca |
| `ly_do_tu_choi` | `nvarchar(300)` | | |
| `so_tien` | `decimal(12,0)` | CK ≥ 0 | Tiền món đã làm mà không thu được, chụp lúc duyệt; vào báo cáo thất thoát |

Hai bảng này thêm sau khi rà lỗi vô lý so với thực tế (thiết kế backend 7.8), tạo bằng `backend/sql/s10.sql`, không nằm trong `db/schema.sql`.

### 3.8. Khách hàng thân thiết (TV2, BFD F1.8)

#### `tai_khoan_khach`: tài khoản khách (F1.8.1, F1.8.2, F1.8.6, QT-KQ-01)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma_thanh_vien` | `varchar(20)` | UQ, NN | Mã sinh ngẫu nhiên, nằm trong mã QR thành viên |
| `sdt` | `varchar(15)` | UQ khi có giá trị | Mỗi số điện thoại một tài khoản. Bị xóa khi khách xóa tài khoản |
| `ho_ten` | `nvarchar(100)` | | |
| `ngay_sinh` | `date` | | Dùng phát voucher sinh nhật |
| `mat_khau_bam` | `varchar(255)` | | Đặt khi khách tự đăng ký (QT-KQ-01). Bắt buộc khi `Hoạt động`; trống khi `Chưa kích hoạt` (thu ngân tạo nhanh) và khi `Đã xóa`. Quy tắc ít nhất 8 ký tự, có chữ và số kiểm tra ở ứng dụng trước khi băm |
| `dong_y_dieu_khoan_luc` | `datetime2(0)` | | Chỉ lưu họ tên, ngày sinh sau khi khách đồng ý (NFR-10) |
| `kenh_tao` | `nvarchar(25)` | NN, CK `Tự đăng ký`, `Thu ngân tạo nhanh` | |
| `nguoi_tao_id` | `int` | FK → `nhan_vien` | Có khi thu ngân tạo nhanh |
| `ngay_dang_ky` | `datetime2(0)` | NN | |
| `trang_thai` | `nvarchar(20)` | NN, CK `Chưa kích hoạt`, `Hoạt động`, `Đã khóa`, `Đã xóa` *(đề xuất thêm)* | Tài khoản chưa kích hoạt tích được điểm nhưng chưa dùng được điểm và voucher. Khách tự đăng ký đúng số đó (xác nhận SMS, đặt mật khẩu) thì chuyển `Hoạt động` và giữ điểm đã tích |
| `hang_thanh_vien_id` | `int` | FK, NN | Mặc định hạng Thành viên |
| `diem_hien_co` | `int` | NN, CK ≥ 0 *(cache)* | Tổng `giao_dich_diem.so_diem` |
| `chi_tieu_12_thang` | `decimal(14,0)` | *(cache)* | Tính ở lần xét hạng gần nhất |
| `lan_ghe_gan_nhat` | `date` | *(cache)* | Ngày kinh doanh của hóa đơn gần nhất |
| `thoi_diem_khoa`, `ly_do_khoa`, `nguoi_khoa_id` | | | Chủ quán khóa khi vi phạm |
| `thoi_diem_xoa` | `datetime2(0)` | | |

Bảng tách hẳn khỏi `tai_khoan` của nhân viên và không có cột vai trò (QT-KQ-01).

**Khi khách xóa tài khoản** (đề xuất), trong một giao dịch:

1. Khách nhập lại mật khẩu (QT-KQ-01). Xóa `sdt`, `mat_khau_bam`, `ho_ten`, `ngay_sinh` và chuyển trạng thái sang `Đã xóa`.
2. Ghi một dòng `giao_dich_diem` loại `Hủy do xóa tài khoản` để đưa điểm về 0.
3. Chuyển voucher còn hiệu lực sang `Hết hạn`.
4. Đặt `hoa_don.tai_khoan_khach_id = NULL` trên hóa đơn cũ. Hóa đơn giữ nguyên số tiền nhưng không còn liên kết với khách.

Giữ lại dòng tài khoản đã ẩn danh, không xóa hẳn, để các khóa ngoại từ sổ điểm và voucher không bị gãy.

#### `ma_xac_nhan_sms`: mã xác nhận gửi qua SMS (QT-KQ-01, 07)

Mã dùng khi khách đăng ký thành viên, đặt lại mật khẩu, và khi khách không có tài khoản hủy đặt bàn online.

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `sdt` | `varchar(15)` | NN | Số nhận mã |
| `muc_dich` | `nvarchar(20)` | NN, CK `Đăng ký`, `Quên mật khẩu`, `Hủy đặt bàn` | |
| `dat_ban_id` | `int` | FK → `dat_ban` | Có khi và chỉ khi mục đích `Hủy đặt bàn` |
| `ma_bam` | `varchar(255)` | NN | Không lưu mã gốc |
| `thoi_diem_gui` | `datetime2(0)` | NN | |
| `het_han` | `datetime2(0)` | NN, CK > `thoi_diem_gui` | Ví dụ 5 phút sau khi gửi *(giả định)* |
| `so_lan_thu` | `tinyint` | NN, mặc định 0 | Nhập sai quá 5 lần thì mã hết hiệu lực *(giả định)* |
| `da_dung_luc` | `datetime2(0)` | | Mã chỉ dùng một lần |


#### `chinh_sach_diem`: chính sách điểm (F1.8.7)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `so_tien_moi_diem` | `decimal(12,0)` | NN | 10.000 *(giả định)* |
| `han_diem_thang` | `smallint` | NN | 12 |
| `so_thang_xet_hang` | `smallint` | NN | 12 tháng chi tiêu gần nhất |
| `ngay_xet_hang` | `tinyint` | NN | Ngày 1 hằng tháng |
| `hieu_luc_tu` | `date` | NN, UQ | Chính sách áp dụng là dòng có `hieu_luc_tu` gần nhất |
| `nguoi_ban_hanh_id` | `int` | FK → `nhan_vien`, NN | |

#### `hang_thanh_vien`: hạng thành viên (QT-KQ-04)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma` | `varchar(10)` | UQ, NN | |
| `ten` | `nvarchar(30)` | NN | Thành viên, Bạc, Vàng |
| `la_khach_quen` | `bit` | NN | `1` với Bạc và Vàng |
| `thu_tu` | `tinyint` | NN, UQ | 1 là hạng thấp nhất |

Bảng này chỉ là danh mục hạng. Ngưỡng chi tiêu và voucher lên hạng thay đổi theo chính sách nên nằm ở `nguong_hang`.

#### `nguong_hang`: chính sách điểm – hạng (n–n có thuộc tính, F1.8.7, QT-KQ-04)

F1.8.7 là form master-detail: chính sách (đầu) – các hạng với ngưỡng chi tiêu và voucher tặng khi lên hạng (dòng). Mỗi chính sách ban hành một bộ ngưỡng riêng.

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `chinh_sach_diem_id` | `int` | PK, FK → `chinh_sach_diem` | |
| `hang_thanh_vien_id` | `int` | PK, FK → `hang_thanh_vien` | |
| `chi_tieu_toi_thieu` | `decimal(14,0)` | NN, CK ≥ 0 | Chi tiêu 12 tháng để đạt hạng: 0, 5.000.000, 20.000.000 *(giả định)* |
| `mau_voucher_len_hang_id` | `int` | FK → `mau_voucher` | Voucher tự phát khi lên hạng này. Mẫu phải có nguồn `Lên hạng` |

Ràng buộc:

- UQ (`chinh_sach_diem_id`, `chi_tieu_toi_thieu`).
- Trong một chính sách, hạng thấp nhất có ngưỡng 0, hạng có `thu_tu` cao hơn có ngưỡng cao hơn (trigger).
- Chính sách đã đến ngày hiệu lực thì không sửa ngưỡng. Muốn đổi thì ban hành chính sách mới; kỳ xét hạng cũ vẫn đọc được ngưỡng đã dùng qua `v_lich_su_hang.chinh_sach_diem_id`.

Ngưỡng đang áp dụng đọc qua view `v_nguong_hang_hien_hanh` (F1.8.2 tính mức còn thiếu để lên hạng, xử lý xét hạng ngày 1).

#### `lich_su_hang`: kết quả xét hạng hằng tháng

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `tai_khoan_khach_id` | `int` | FK, NN | |
| `ky_xet` | `date` | NN | 01/12/2026 |
| `chinh_sach_diem_id` | `int` | *(dẫn xuất)* | Chính sách có `hieu_luc_tu` gần nhất ≤ `ky_xet` (`ky_xet → chính sách`). Đọc qua `v_lich_su_hang` để biết đã xét theo ngưỡng nào |
| `chi_tieu_12_thang` | `decimal(14,0)` | NN | Tổng phải trả không tính phí decor, đã trừ hoàn tiền |
| `hang_cu_id`, `hang_moi_id` | `int` | FK, NN | |

UQ (`tai_khoan_khach_id`, `ky_xet`).

#### `giao_dich_diem`: sổ điểm (F1.8.2, QT-KQ-03, 05)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `bigint` | PK | |
| `tai_khoan_khach_id` | `int` | FK, NN | |
| `thoi_diem` | `datetime2(0)` | NN | |
| `loai` | `nvarchar(30)` | NN, CK `Tích`, `Đổi voucher`, `Trừ do hoàn tiền`, `Hết hạn`, `Hủy do xóa tài khoản` | |
| `so_diem` | `int` | NN, CK ≠ 0 | Có dấu: tích dương, các loại khác âm |
| `han_diem` | `date` | | Chỉ có ở dòng `Tích`: ngày tích + 12 tháng |
| `diem_con_lai` | `int` | | Chỉ có ở dòng `Tích`: phần chưa bị tiêu. Điểm tiêu theo thứ tự hết hạn trước dùng trước, để biết chính xác bao nhiêu điểm hết hạn mỗi ngày |
| `hoa_don_id` | `int` | FK, UQ | Nguồn của dòng `Tích` |
| `phieu_hoan_tien_id` | `int` | FK, UQ | Nguồn của dòng `Trừ do hoàn tiền` |
| `voucher_id` | `int` | FK, UQ | Nguồn của dòng `Đổi voucher` |

Mỗi chứng từ nguồn sinh đúng một dòng sổ điểm (UQ), nên chứng từ → khách không vi phạm BCNF.

Trừ điểm do hoàn tiền mà điểm không đủ thì chỉ trừ đến 0 (QT-KQ-03), nên `diem_hien_co` không âm.

#### `mau_voucher`: mẫu voucher (F1.8.8)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma` | `varchar(10)` | UQ, NN | |
| `ten` | `nvarchar(100)` | NN | |
| `loai_giam` | `nvarchar(10)` | NN, CK `%`, `Số tiền` | |
| `muc_giam` | `decimal(12,2)` | NN | 50.000 |
| `giam_toi_da` | `decimal(12,0)` | | |
| `hoa_don_toi_thieu` | `decimal(12,0)` | NN | 300.000 |
| `pham_vi` | `nvarchar(15)` | NN, CK `Tất cả`, `Món ăn`, `Đồ uống`, `Nhóm món` | Theo `nhom_mon.loai`. Voucher không bao giờ giảm phí decor |
| `nhom_mon_id` | `int` | FK → `nhom_mon`; có giá trị đúng khi `pham_vi = 'Nhóm món'` | Nhóm món được giảm |
| `so_ngay_hieu_luc` | `smallint` | NN | Hạn dùng = ngày phát + số ngày |
| `nguon` | `nvarchar(15)` | NN, CK `Đổi điểm`, `Sinh nhật`, `Lên hạng`, `Đợt phát` | |
| `so_diem_doi` | `int` | CK > 0 khi nguồn `Đổi điểm` | 100 |
| `dang_dung` | `bit` | NN | |
| `nguoi_ban_hanh_id` | `int` | FK → `nhan_vien`, NN | |

#### `voucher`: tài khoản khách – mẫu voucher (n–n có thuộc tính, F1.8.3, QT-KQ-05, 06)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ma_voucher` | `varchar(20)` | UQ, NN | |
| `tai_khoan_khach_id` | `int` | FK, NN | Không chuyển nhượng |
| `mau_voucher_id` | `int` | FK, NN | |
| `loai_giam`, `muc_giam`, `giam_toi_da`, `hoa_don_toi_thieu`, `pham_vi`, `nhom_mon_id` | | NN, trừ `nhom_mon_id` | Chép từ mẫu lúc phát. Chủ quán sửa mẫu sau đó không làm đổi voucher đã phát |
| `nguon` | `nvarchar(15)` | NN | |
| `ngay_phat` | `date` | NN | |
| `han_dung` | `date` | NN | |
| `trang_thai` | `nvarchar(20)` | NN, CK `Còn hiệu lực`, `Đang dùng`, `Đã dùng`, `Hết hạn` | |
| `hoa_don_id` | `int` | FK, UQ | Hóa đơn tạm đang giữ voucher, hoặc hóa đơn đã dùng. Đây là liên kết duy nhất voucher – hóa đơn (hóa đơn không lưu `voucher_id`) |
| `tien_giam_thuc_te` | `decimal(12,0)` | | Khi `Đã dùng` |

Ràng buộc: `trang_thai IN ('Đang dùng','Đã dùng')` khi và chỉ khi `hoa_don_id IS NOT NULL`. Gắn voucher vào hóa đơn (trigger): hóa đơn `Tạm` loại `Voucher`, gắn tài khoản bằng QR, đúng chủ, voucher còn hiệu lực và còn hạn. Hủy hóa đơn tạm thì trả `hoa_don_id` về trống.

Voucher phát theo đợt ghi đợt ở `dong_dot_phat.voucher_id`, không lưu `dot_phat_voucher_id` ở đây (đợt → mẫu voucher, mục 12).

#### `dot_phat_voucher`: đợt phát voucher cho khách quen (F1.8.9)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `so_dot` | `varchar(30)` | UQ, NN | `DPV-…` *(đề xuất)* |
| `mau_voucher_id` | `int` | FK, NN, mẫu có nguồn `Đợt phát` | |
| `dk_hang_tu_id` | `int` | FK → `hang_thanh_vien` | Từ hạng nào trở lên |
| `dk_chi_tieu_tu` | `decimal(14,0)` | | |
| `dk_khong_ghe_tu` | `date` | | Lọc khách quen lâu chưa quay lại |
| `nguoi_lap_id` | `int` | FK → `nhan_vien`, NN | Chủ quán |
| `thoi_diem_phat` | `datetime2(0)` | NN | |
| `so_khach_nhan` | `int` | NN *(cache)* | |

#### `dong_dot_phat`: đợt phát – tài khoản khách (n–n có thuộc tính)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `dot_phat_voucher_id` | `int` | PK, FK | |
| `tai_khoan_khach_id` | `int` | PK, FK | |
| `voucher_id` | `int` | FK, UQ, NN | Voucher được phát cho khách trong đợt |
| `da_gui_thong_bao` | `bit` | NN | |

### 3.9. Báo cáo (TV2, BFD F1.7)

Báo cáo đọc trực tiếp từ dữ liệu nghiệp vụ qua các view ở mục 9. Chỉ **báo cáo ngày đã chốt** và **danh sách món bán chạy hiển thị** được lưu lại: báo cáo ngày để số liệu đã chốt không đổi nữa (QT-BC-04), danh sách bán chạy để app khách và app phục vụ đọc nhanh mà không tính lại 30 ngày mỗi lần mở thực đơn (QT-BC-06).

#### `bao_cao_ngay`: báo cáo ngày (F1.7.6)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `ngay_kd` | `date` | PK | |
| `trang_thai` | `nvarchar(15)` | NN, CK `Chưa chốt`, `Đã chốt` | |
| `so_hoa_don` | `int` | | 62 |
| `luot_khach` | `int` | | 218 |
| `tam_tinh` | `decimal(14,0)` | | 49.060.000 |
| `giam_gia` | `decimal(14,0)` | | 1.240.000 |
| `phu_thu` | `decimal(14,0)` | | 980.000 |
| `phi_decor` | `decimal(14,0)` | | |
| `hoan_tien` | `decimal(14,0)` | | 150.000 |
| `coc_bi_giu` | `decimal(14,0)` | | |
| `doanh_thu_thuan` | `decimal(14,0)` | *(dẫn xuất)* | 48.650.000 = tạm tính − giảm giá + phụ thu + phí decor − hoàn tiền + cọc bị giữ. Đọc qua `v_bao_cao_ngay` |
| `gia_tri_huy_mon`, `gia_tri_huy_kho`, `gia_tri_chenh_kiem_ke`, `chenh_lech_chot_ca` | `decimal(14,0)` | | Các chỉ tiêu kiểm soát thất thoát chụp lúc chốt |
| `thoi_diem_chot` | `datetime2(0)` | | 00:55 ngày 15/11 |
| `nguoi_chot_id` | `int` | FK → `nhan_vien` | Quản lý ca B, sau khi ca B đã chốt tiền. Không có bước chủ quán duyệt; chủ quán chỉ xem (README §6) |

Báo cáo ngày đã chốt không sửa. Phát sinh sau khi chốt thì ghi vào ngày phát sinh và thêm ghi chú tham chiếu ở `ghi_chu_bao_cao`. Ví dụ: chủ quán duyệt chênh lệch tôm sú của ngày 14/11 vào sáng 15/11.

#### `bao_cao_ngay_pttt`: doanh thu theo phương thức

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `ngay_kd` | `date` | PK, FK → `bao_cao_ngay` | |
| `phuong_thuc_tt_id` | `int` | PK, FK | |
| `so_tien` | `decimal(14,0)` | NN | Tiền mặt 19.200.000 (đã trừ hoàn), chuyển khoản 26.950.000, thẻ 2.500.000 |

#### `ds_ban_chay`: danh sách món bán chạy hiển thị, phần đầu (QT-BC-06, YC-BC-07)

Hệ thống lập một danh sách mỗi ngày, ngay sau khi chốt báo cáo ngày (7.15).

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `ngay_kd` | `date` | PK, FK → `bao_cao_ngay` | Ngày vừa chốt |
| `ky_tu`, `ky_den` | `date` | NN | Kỳ tính: 30 ngày kinh doanh đã chốt gần nhất *(giả định)* |
| `so_ngay_chot` | `smallint` | NN, CK ≥ 7 | Chưa đủ 7 ngày đã chốt thì không lập danh sách |
| `so_order` | `int` | NN | Số order đã thanh toán trong kỳ. Dưới 100 thì không dùng lý do tỷ lệ (QT-KQ-09) |
| `thoi_diem_lap` | `datetime2(0)` | NN | |

#### `dong_ds_ban_chay`: danh sách bán chạy – món (n–n có thuộc tính, QT-BC-06, QT-KQ-09)

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `ngay_kd` | `date` | PK, FK → `ds_ban_chay` | |
| `mon_id` | `int` | PK, FK → `mon` | Lúc lập phải `Đang bán`, không bị ẩn, có trên thực đơn từ 7 ngày, bán từ 30 phần trong kỳ *(giả định)* |
| `loai_nhom` | `nvarchar(10)` | NN, CK `Món ăn`, `Đồ uống` | Xếp riêng hai loại: 6 món ăn, 2 đồ uống *(giả định)* |
| `thu_hang` | `tinyint` | NN | Thứ hạng trong danh sách hiển thị của `loai_nhom`, theo số lượng bán, không theo doanh thu |
| `so_luong` | `int` | NN | Số lượng bán trong kỳ, đếm theo QT-BC-02 |
| `ty_le_order` | `decimal(5,2)` | | Tỷ lệ order có món (%) |
| `hang_trong_nhom` | `tinyint` | NN | Thứ hạng của món trong nhóm thực đơn (`nhom_mon`) của nó, xét trên mọi món của nhóm lúc lập danh sách, dùng cho dòng lý do. Khác `thu_hang`: không suy được từ các dòng của bảng này |
| `ly_do_hien_thi` | `nvarchar(100)` | NN | Một dòng lý do có số liệu, ví dụ "Bán chạy nhất nhóm Lẩu" (QT-KQ-09) |

UQ (`ngay_kd`, `loai_nhom`, `thu_hang`). App đọc danh sách mới nhất qua view `v_ban_chay_hien_hanh`. Món `Tạm ngưng` vẫn giữ thứ hạng nhưng hiện là hết món.

#### `ghi_chu_bao_cao`: ghi chú tham chiếu sau chốt

| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `id` | `int` | PK | |
| `ngay_kd` | `date` | FK → `bao_cao_ngay`, NN | Ngày bị ảnh hưởng (14/11) |
| `ngay_kd_phat_sinh` | `date` | NN | Ngày ghi nhận (15/11) |
| `loai_chung_tu` | `nvarchar(30)` | NN | Phiếu điều chỉnh, phiếu hoàn tiền… |
| `so_chung_tu` | `nvarchar(30)` | NN | |
| `noi_dung` | `nvarchar(300)` | NN | |
| `thoi_diem` | `datetime2(0)` | NN | |
| `nguoi_ghi_id` | `int` | FK → `nhan_vien` | Trống khi hệ thống tự ghi |

## 4. Quan hệ n–n có thuộc tính

Checklist mục 3.2 yêu cầu ≥3 quan hệ n–n có thuộc tính cho cả nhóm. Bản thiết kế giữ đủ 13 quan hệ của README §8.5 và thêm 10 quan hệ.

| # | Quan hệ | Bảng liên kết | Thuộc tính của liên kết | Quy tắc | Thành viên |
| ---: | --- | --- | --- | --- | --- |
| 1 | Món – Nguyên liệu | `dinh_muc` | Lượng dùng, hiệu lực từ, hiệu lực đến, người lập, trạng thái, người duyệt, lý do từ chối | QT-TD-02 | TV1 |
| 2 | Order – Món | `dong_order` | Số lượng gọi, trả lại, hủy, tính tiền; giá lúc gọi; giờ gọi; hạn ra món; các mốc chế biến; trạng thái; nguồn | QT-BG-03, 04, 06, 09 | TV1 |
| 3 | Phiếu nhập – Nguyên liệu | `dong_nhap` | Số lượng giao, trả lại, nhập; quy đổi; đơn giá; mã lô; hạn sử dụng | QT-KH-01, 02, 07 | TV1 |
| 4 | Biên bản kiểm kê – Nguyên liệu | `dong_kiem_ke` | Tồn sổ sách, lượng đã ra món, số thực tế, chênh lệch, lý do, người đếm, người duyệt | QT-KH-04 | TV1 |
| 5 | Gói decor – Nguyên liệu (vật tư) | `vat_tu_goi` | Số lượng mỗi lần dùng | QT-KH-12 | TV1 |
| 6 | Yêu cầu decor – Phụ kiện decor | `yc_decor_phu_kien` | Số lượng, giá lúc đặt, trạng thái duyệt | QT-BG-10 | TV1 |
| 7 | Hóa đơn – Phương thức thanh toán | `khoan_thanh_toan` | Số tiền, tiền khách đưa, tiền thừa, mã giao dịch | QT-HD-04 | TV2 |
| 8 | Hóa đơn – Dòng order | `dong_hoa_don` | Số lượng, đơn giá, giảm giá và phụ thu phân bổ | QT-HD-01, 10 | TV2 |
| 9 | Danh sách đóng quán – Nhân viên | `dong_dong_quan` | Việc được giao, giờ xong | QT-NV-04 | TV2 |
| 10 | Nhân viên – Ca | `phan_ca` | Ngày, vị trí, vai trong ca, khu vực phụ trách | QT-NV-02, 06 | TV2 |
| 11 | Tài khoản – Vai trò | `phan_quyen` | Quyền bếp trưởng, ngày cấp, người cấp | QT-NV-01 | TV2 |
| 12 | Tài khoản khách – Mẫu voucher | `voucher` | Mã, nguồn, ngày phát, hạn, trạng thái, hóa đơn đã dùng | QT-KQ-05, 06 | TV2 |
| 13 | Đợt phát voucher – Tài khoản khách | `dong_dot_phat` | Voucher được phát, đã gửi thông báo | QT-KQ-05 | TV2 |
| 14 | Dòng order – Nguyên liệu | `giu_ton` | Lượng mỗi đơn vị, lượng giữ, đã trả, đã xuất, còn giữ | QT-KH-06 | TV1 |
| 15 | Phiếu xuất – Nguyên liệu | `dong_xuat` | Lô, số lượng đề xuất, số thực xuất, lý do chênh, giá vốn | QT-KH-10, 11, 12 | TV1 |
| 16 | Nhà cung cấp – Nguyên liệu | `ncc_nguyen_lieu` | Giá lần nhập gần nhất | YC-KH-01 | TV1 |
| 17 | Phiếu chốt ca – Phương thức thanh toán | `dong_chot_ca` | Thu hóa đơn, hoàn tiền, thu cọc, hoàn cọc, số hệ thống, số thực tế | QT-HD-07 | TV2 |
| 18 | Ca – Vị trí | `dinh_bien` | Loại ngày, số tối thiểu | QT-NV-02 | Chung |
| 19 | Phiếu điều chỉnh – Dòng chứng từ gốc | `dong_dieu_chinh` | Dòng gốc, lô (kiểm kê), số trước, số sau, đơn giá trước và sau | QT-KH-01, 04 | TV1 |
| 20 | Phiếu đăng ký ca – Ca | `dong_dang_ky_ca` | Ngày, ghi chú | YC-NV-02 | TV2 |
| 21 | Thiết bị của máy – Nhân viên | `luot_truc_may` | Giờ nhận, giờ giao, căn cứ nhận máy | QT-NV-07 | TV2 |
| 22 | Danh sách bán chạy – Món | `dong_ds_ban_chay` | Loại nhóm, thứ hạng, số lượng, tỷ lệ order, hạng trong nhóm, dòng lý do | QT-BC-06, QT-KQ-09 | TV2 |
| 23 | Chính sách điểm – Hạng thành viên | `nguong_hang` | Ngưỡng chi tiêu, voucher lên hạng | QT-KQ-04, 05 | TV2 |

TV1 có 10 quan hệ (số 1–6, 14–16, 19), TV2 có 12 (số 7–13, 17, 20–23). Như vậy vượt xa mức ≥3 của checklist.

Bảng `ctgg_nhom_mon`, `ctgg_mon`, `ban_lien_ke`, `phan_cong_decor`, `vi_tri_nhan_may` cũng là quan hệ n–n nhưng không có thuộc tính, nên không tính.

## 5. Tập trạng thái trong cơ sở dữ liệu

Cột trạng thái lưu đúng tên trong tài liệu và có `CHECK` giới hạn giá trị. Điều kiện chuyển trạng thái giữ như README §3. Cột "Ai hoặc cái gì đổi" cho biết giao dịch ở mục 7 hoặc xử lý ở mục 8 làm việc chuyển đó.

**Đối tượng đã có trong README §3**

| Đối tượng | Bảng.cột | Giá trị | Ai hoặc cái gì đổi |
| --- | --- | --- | --- |
| Bàn | `ban.trang_thai` | `Trống`, `Đã đặt`, `Đang phục vụ`, `Chờ thanh toán`, `Chờ dọn` | Trigger theo order: mở order, ghép bàn → `Đang phục vụ`; chuyển bàn (bàn cũ), bỏ ghép, đóng order → `Chờ dọn`. Phục vụ báo dọn xong; thu ngân `Chờ thanh toán`; mục 8 (mốc giữ bàn). `trg_ban_trang_thai`: bàn có order mở thì chỉ `Đang phục vụ` hoặc `Chờ thanh toán`, không có thì không ở hai trạng thái đó |
| Đặt bàn | `dat_ban.trang_thai` | `Chờ xác nhận`, `Bị từ chối`, `Chờ đến`, `Đã nhận bàn`, `Đã hủy`, `Không đến` | 7.1, 7.12; mục 8 (nhả bàn quá hạn) |
| Order | `don_goi_mon.trang_thai` | `Đang mở`, `Đã đóng` | 7.1, 7.5; 7.7 do trigger đóng khi mọi dòng đã tính tiền đủ |
| Dòng order | `dong_order.trang_thai` | `Chờ xác nhận`, `Chờ làm`, `Đang làm`, `Đã xong`, `Đã phục vụ`, `Đã hủy`, `Hủy sau chế biến` | 7.2, 7.3, 7.13; màn hình bếp |
| Món | `mon.trang_thai` | `Đang bán`, `Tạm ngưng`, `Ngừng kinh doanh` | 7.2, 7.3, 7.9; bếp báo hết hoặc mở bán lại; quản lý ca tạm ngưng tay có lý do |
| Yêu cầu decor | `yeu_cau_decor.trang_thai` | `Chờ cọc`, `Đã xác nhận`, `Đang làm`, `Hoàn tất`, `Đã hủy` | 7.12; mục 8 (quá hạn cọc) |
| Phiếu cọc | `phieu_thu_coc.trang_thai` | `Đang giữ`, `Đã trừ vào hóa đơn`, `Đã hoàn`, `Đã chuyển doanh thu` | 7.7 (trigger), 7.12 |
| Hóa đơn | `hoa_don.trang_thai` | `Tạm`, `Đã hủy`, `Đã thanh toán` | 7.6, 7.7, cùng mọi giao dịch làm order thay đổi |
| Lô hàng | `lo_hang.trang_thai` | `Bình thường`, `Cận hạn`, `Hết hạn` | Mục 8 (đầu ngày) |
| Chênh lệch kiểm kê | `dong_kiem_ke.trang_thai` | `Chờ duyệt`, `Đã duyệt`, `Đếm lại` | 7.10; người duyệt trả về đếm lại có lý do, đếm lại xong về `Chờ duyệt` |
| Tài khoản khách | `tai_khoan_khach.trang_thai` | `Chưa kích hoạt`, `Hoạt động`, `Đã khóa`, thêm `Đã xóa` *(đề xuất)* | Khách tự đăng ký đúng số đó (xác nhận SMS, đặt mật khẩu), chủ quán khóa, khách xóa |
| Voucher | `voucher.trang_thai` | `Còn hiệu lực`, `Đang dùng`, `Đã dùng`, `Hết hạn` | 7.6, 7.7 (trigger); mục 8 (hết hạn) |
| Báo cáo ngày | `bao_cao_ngay.trang_thai` | `Chưa chốt`, `Đã chốt` | 7.15 |

**Trạng thái thêm cho chứng từ có duyệt** *(tên đề xuất)*

| Đối tượng | Bảng.cột | Giá trị |
| --- | --- | --- |
| Lịch ca tuần | `lich_ca_tuan.trang_thai` | `Nháp`, `Chờ duyệt`, `Đã duyệt`; `Chờ duyệt` → `Nháp` là chủ quán trả lại (có lý do) hoặc người lập rút lại |
| Dòng lịch ca | `phan_ca.trang_thai` | `Hiệu lực`, `Đã đổi` |
| Phiếu đăng ký ca | `phieu_dang_ky_ca.trang_thai` | `Nháp`, `Đã gửi` |
| Phiếu đổi ca | `phieu_doi_ca.trang_thai` | `Nháp`, `Chờ người nhận`, `Chờ duyệt`, `Đã duyệt`, `Từ chối`, `Đã rút` |
| Tài khoản cá nhân và tài khoản máy | `tai_khoan.trang_thai` | `Hoạt động`, `Đã khóa` |
| Nhân viên | `nhan_vien.trang_thai` | `Đang làm`, `Đã nghỉ` |
| Phiếu ban hành giá | `phieu_ban_hanh_gia.trang_thai` | `Nháp`, `Đã ban hành` |
| Định mức | `dinh_muc.trang_thai` | `Nháp`, `Chờ duyệt`, `Đã duyệt`, `Từ chối`; rút lại là `Chờ duyệt` → `Nháp` |
| Đề xuất thời gian chuẩn | `de_xuat_thoi_gian_chuan.trang_thai` | `Chờ duyệt`, `Đã duyệt`, `Từ chối`, `Đã rút` |
| Phiếu đề nghị nhập | `phieu_de_nghi_nhap.trang_thai` | `Mới`, `Đã đặt hàng`, `Đã nhận`, `Hủy` |
| Phiếu nhập | `phieu_nhap.trang_thai` | `Nháp`, `Đã nhập kho` |
| Phiếu xuất | `phieu_xuat.trang_thai` | `Nháp`, `Chờ xác nhận`, `Đã xác nhận`, `Đã hủy`; `Chờ xác nhận` → `Nháp` là quản lý ca trả lại (có lý do) hoặc người lập rút lại |
| Phiếu điều chỉnh | `phieu_dieu_chinh.trang_thai` | `Nháp`, `Đã ghi sổ` |
| Hủy món | `huy_mon.trang_thai` | `Đã hủy`, `Chờ duyệt`, `Đã duyệt`, `Từ chối` |
| Phụ kiện decor đã chọn | `yc_decor_phu_kien.trang_thai_duyet` | `Không cần duyệt`, `Chờ duyệt`, `Đã duyệt`, `Từ chối` |
| Đề nghị giảm giá | `de_nghi_giam_gia.trang_thai` | `Chờ duyệt`, `Đã duyệt`, `Từ chối`, `Đã hủy` |
| Phiếu hoàn tiền | `phieu_hoan_tien.trang_thai` | `Chờ duyệt`, `Đã duyệt`, `Từ chối` |
| Phiếu hoàn cọc | `phieu_hoan_coc.trang_thai` | `Chờ duyệt`, `Đã duyệt`, `Từ chối`, `Đã chi` |
| Phiếu chốt ca | `phieu_chot_ca.trang_thai` | `Chờ nhận`, `Trả lại`, `Đã nhận` |
| Chính sách điểm | `chinh_sach_diem.trang_thai` | `Nháp`, `Đã ban hành` |
| Đợt phát voucher | `dot_phat_voucher.trang_thai` | `Nháp`, `Đã phát` |

## 6. Ràng buộc toàn vẹn

### 6.1. Chỉ mục duy nhất có điều kiện

```sql
-- Mỗi bàn tối đa một order đang mở (QT-BG-01, NFR-05)
CREATE UNIQUE INDEX ux_order_mo_moi_ban
    ON don_goi_mon (ban_id) WHERE trang_thai = N'Đang mở';

-- Mỗi ca mỗi ngày tối đa một người có quyền xếp bàn (QT-BG-01, QT-NV-06)
CREATE UNIQUE INDEX ux_phan_ca_phu_trach_ban
    ON phan_ca (ngay, ca_lam_viec_id)
 WHERE trang_thai = N'Hiệu lực' AND vai_thu_ngan IN (N'Phụ trách bàn', N'Cả hai');

-- Bàn ghép (order_ban_ghep) không thuộc order mở khác: trigger trg_order_ban_ghep_them, trg_order_ban_*

-- Mỗi phần tách của một order chỉ có một hóa đơn còn hiệu lực
-- (Tạm hoặc Đã thanh toán), chặn thanh toán trùng (YC-HD-05)
CREATE UNIQUE INDEX ux_hoa_don_phan_tach
    ON hoa_don (don_goi_mon_id, thu_tu_tach) WHERE trang_thai <> N'Đã hủy';

-- Phí decor chỉ vào một hóa đơn (QT-HD-10)
CREATE UNIQUE INDEX ux_hoa_don_decor
    ON hoa_don (yeu_cau_decor_id) WHERE yeu_cau_decor_id IS NOT NULL AND trang_thai <> N'Đã hủy';

-- Mỗi số điện thoại một tài khoản khách (QT-KQ-01)
CREATE UNIQUE INDEX ux_khach_sdt
    ON tai_khoan_khach (sdt) WHERE sdt IS NOT NULL;

-- Một nhân viên không được xếp hai lần cùng một ca trong ngày
CREATE UNIQUE INDEX ux_phan_ca
    ON phan_ca (nhan_vien_id, ngay, ca_lam_viec_id) WHERE trang_thai = N'Hiệu lực';
```

### 6.2. Ràng buộc trong một bảng (CHECK)

```sql
ALTER TABLE dong_order ADD CONSTRAINT ck_dong_order_so_luong CHECK (
    so_luong_goi - so_luong_tra_lai - so_luong_huy >= 0);

ALTER TABLE nguyen_lieu ADD CONSTRAINT ck_ton_du_giu CHECK (
    luong_dang_giu >= 0 AND ton_so_sach >= luong_dang_giu);       -- QT-KH-03

ALTER TABLE giu_ton ADD CONSTRAINT ck_giu_ton_con_giu CHECK (
    luong_giu - luong_da_tra - luong_da_xuat >= 0);

ALTER TABLE hoa_don ADD CONSTRAINT ck_hoa_don_mot_uu_dai CHECK (     -- QT-KQ-06; phần có voucher ở 6.3
    chuong_trinh_giam_gia_id IS NOT NULL OR tien_giam_uu_dai = 0 OR tien_giam_ngoai_ct = 0);

ALTER TABLE dat_ban ADD CONSTRAINT ck_dat_ban_loai_yeu_cau CHECK (   -- QT-BG-01, mục 12
    (loai_ban_yeu_cau IS NULL) = (ban_id IS NOT NULL OR khu_vuc_mong_muon_id IS NOT NULL));

ALTER TABLE hoa_don ADD CONSTRAINT ck_hoa_don_tong CHECK (           -- tổng phải trả không âm
    tam_tinh - tien_giam_uu_dai - tien_giam_ngoai_ct
      + phu_thu_phong_rieng + phu_thu_ngay_le + phi_decor - tru_coc >= 0);

ALTER TABLE dong_kiem_ke ADD CONSTRAINT ck_kk_nguoi_duyet CHECK (
    nguoi_duyet_id IS NULL OR nguoi_duyet_id <> nguoi_dem_id);     -- QT-KH-04

ALTER TABLE de_nghi_giam_gia ADD CONSTRAINT ck_gg_nguoi_duyet CHECK (
    nguoi_duyet_id IS NULL OR nguoi_duyet_id <> nguoi_de_nghi_id);

ALTER TABLE giao_dich_kho ADD CONSTRAINT ck_gdk_mot_nguon CHECK (
      IIF(dong_nhap_id        IS NULL, 0, 1) + IIF(dong_xuat_id    IS NULL, 0, 1)
    + IIF(dong_dieu_chinh_id  IS NULL, 0, 1) + IIF(dong_hoa_don_id IS NULL, 0, 1)
    + IIF(huy_mon_id          IS NULL, 0, 1) + IIF(dong_hoan_id    IS NULL, 0, 1) = 1);

ALTER TABLE khoan_thanh_toan ADD CONSTRAINT ck_tien_khach_dua CHECK (
    tien_khach_dua IS NULL OR tien_khach_dua >= so_tien);

ALTER TABLE dong_dieu_chinh ADD CONSTRAINT ck_ddc_mot_thu CHECK (     -- sửa số lượng hoặc đơn giá, không cả hai
    IIF(so_luong_sau <> so_luong_truoc, 1, 0) + IIF(don_gia_sau IS NULL, 0, 1) = 1);

ALTER TABLE phieu_doi_ca ADD CONSTRAINT ck_doi_ca_nguoi_nhan CHECK (
    IIF(phan_ca_nhan_id IS NULL, 0, 1) + IIF(nguoi_nhan_id IS NULL, 0, 1) = 1);
```

### 6.3. Ràng buộc liên bảng

Các ràng buộc dưới đây phải đọc dữ liệu ở bảng khác, nên CHECK không diễn đạt được. Cài bằng trigger, hoặc kiểm tra trong thủ tục nghiệp vụ trước khi ghi, trong cùng giao dịch.

| Ràng buộc | Cách kiểm tra | Căn cứ |
| --- | --- | --- |
| Hàng `Có hạn sử dụng` phải có lô khi nhập; lô cùng nguyên liệu với dòng nhập tạo ra nó | Trigger trên `lo_hang` và `giao_dich_kho` (giao dịch hàng có hạn phải ghi lô) | QT-KH-07 |
| Giao dịch kho khớp nguyên liệu, lô, số lượng của dòng nhập, dòng xuất, dòng điều chỉnh nguồn | Trigger trên `giao_dich_kho` | YC-KH-05, QT-KH-01 |
| Dòng hóa đơn: giảm giá phân bổ ≤ số lượng × giá lúc gọi | Trigger trên `dong_hoa_don` | QT-HD-02 |
| Dòng lịch ca thuộc một lịch ca tuần đã lập (tuần chứa ngày) | Trigger trên `phan_ca` | F1.6.2 |
| Dòng tách cùng món, giá lúc gọi, giờ gọi với dòng gốc | Trigger trên `dong_order_tach` | QT-BG-05 |
| Voucher của đợt phát đúng mẫu của đợt, đúng khách | Trigger trên `dong_dot_phat` | F1.8.9 |
| Định mức và danh mục vật tư chỉ dùng đúng loại nguyên liệu | `dinh_muc` không nhận `Vật tư`; `vat_tu_goi` và `phu_kien_decor` chỉ nhận `Vật tư` | QT-KH-07, 12 |
| Chỉ gọi món `Đang bán`, và tồn khả dụng đủ cho mọi nguyên liệu | Thủ tục gửi món (7.2) | QT-BG-03 |
| Không xuất bán từ lô `Hết hạn` | Thủ tục chọn lô hết hạn trước, xuất trước bỏ qua lô `Hết hạn` khi gửi món, xuất decor. Lúc thanh toán món đã giữ tồn từ trước thì lấy lô còn hạn trước, thiếu mới lấy lô `Hết hạn` mà lúc gọi món còn hạn | QT-KH-10 |
| Với mỗi dòng order: tổng số lượng trên các hóa đơn chưa hủy ≤ số lượng tính tiền (`goi − tra_lai − huy`); khi order đóng thì phải bằng | Trigger trên `dong_hoa_don`, kiểm lại ở 7.7 | QT-HD-10 |
| Tổng `khoan_thanh_toan` của hóa đơn = tổng phải trả; có `tien_giam_uu_dai` mà không có chương trình thì phải có voucher gắn vào | Trigger khi chuyển `Đã thanh toán` (7.7) | QT-HD-04, QT-KQ-06 |
| Voucher chỉ gắn vào hóa đơn chưa áp chương trình, không giảm ngoài chương trình; hóa đơn đã gắn voucher không thêm chương trình, giảm ngoài chương trình, và tài khoản khách của hóa đơn phải là chủ voucher | Trigger trên `voucher` (`hoa_don_id`) và `hoa_don` (`chuong_trinh_giam_gia_id`, `tien_giam_ngoai_ct`, `tai_khoan_khach_id`) | QT-KQ-02, 06 |
| Bàn xếp cùng loại với khu mong muốn; không đổi loại bàn của đặt bàn; gói decor chỉ cho phòng VIP | Trigger trên `dat_ban` | QT-BG-01, 10 |
| Tiền mặt chốt ca lệch số hệ thống thì phiếu chốt có lý do | Trigger trên `dong_chot_ca`, `phieu_chot_ca` | QT-HD-07 |
| Phiếu hoàn cọc chỉ lập khi khách hủy trước giờ hẹn ít nhất `GIO_HUY_HOAN_COC` | Trigger trên `phieu_hoan_coc` | QT-BG-11 |
| Hóa đơn `Đã thanh toán` không sửa được; khoản thanh toán chỉ sửa khi hóa đơn còn `Tạm` | Trigger chặn `UPDATE` hóa đơn khi trạng thái cũ khác `Tạm`, và chặn sửa `khoan_thanh_toan` của hóa đơn không còn `Tạm`. Ba cột vẫn ghi được sau thanh toán: `so_lan_in` (in lại), `phien_ban`, và `tai_khoan_khach_id` nhưng chỉ để bỏ liên kết (về `NULL`) khi khách xóa tài khoản | QT-HD-04, 05 |
| Chứng từ lập ở trạng thái đầu, khóa sau trạng thái cuối: hóa đơn, phiếu hoàn tiền và dòng hoàn, phiếu thu cọc, phiếu hoàn cọc, phiếu chốt ca và dòng chốt ca, đề nghị giảm giá, phiếu xuất và dòng xuất, hủy món, dòng kiểm kê, phiếu đổi ca, báo cáo ngày và doanh thu theo phương thức, phiếu giá và giá bán, voucher | Trigger `BEFORE INSERT` buộc trạng thái đầu; trigger `BEFORE UPDATE` khóa khi trạng thái cũ là cuối; dòng của chứng từ chỉ thêm, sửa khi chứng từ chưa chốt | QT-HD-05, 07, 09, 11; QT-BC-04; QT-TD-01; QT-KH-01, 04 |
| Dòng nhập, dòng xuất, dòng điều chỉnh đã ghi sổ cái không sửa số lượng, giá, nguyên liệu | Trigger kiểm có `giao_dich_kho` tham chiếu dòng | QT-KH-01, F1.4.15 |
| Định mức đã duyệt chỉ được ghi `hieu_luc_den` một lần; giờ máy chấm công không sửa | Trigger trên `dinh_muc`, `cham_cong` | QT-TD-02, QT-NV-03 |
| Bảng sổ cái, nhật ký, lịch sử chỉ được thêm | Trigger chặn `UPDATE`, `DELETE` trên `giao_dich_kho`, `giao_dich_diem`, `nhat_ky_thao_tac`, `lich_su_hang`, `nhat_ky_trang_thai_mon`, `lich_su_ban_order`, `lich_su_doi_decor`, `tra_lai_do_uong`, `nhat_ky_goi_bi_chan`, danh sách bán chạy. `nhat_ky_het_ton` chỉ được ghi giờ có lại một lần | NFR-03 |
| Không xóa cứng chứng từ và danh mục | Trigger `BEFORE DELETE` trên 87 bảng; 9 bảng chỉ xóa khi còn nháp, chưa chốt hoặc chưa dùng (phiếu đăng ký ca, lịch ca tuần, dòng đề nghị nhập, phân công decor, phụ kiện của yêu cầu chưa cọc, phạm vi chương trình chưa áp, doanh thu theo phương thức của báo cáo chưa chốt) | NFR-03 |
| Ràng buộc kiểm ở `INSERT` cũng kiểm ở `UPDATE` các cột liên quan; bảng cha không đổi thuộc tính mà bảng con đã dựa vào (loại nguyên liệu, mã vai trò, mã vị trí, giờ ca đã có lịch, loại xếp của khu, nguồn của mẫu voucher, nội dung voucher đã phát) | Trigger `BEFORE UPDATE OF` | QT-KH-07, QT-NV-01, 02, QT-BG-01, QT-KQ-05 |
| Dòng order chỉ đi tới theo `Chờ xác nhận → Chờ làm → Đang làm → Đã xong → Đã phục vụ`; `Đã hủy` chỉ trước chế biến, `Hủy sau chế biến` từ `Đang làm`; voucher theo vòng đời (mục 5); nhân viên `Đang làm` không có ngày nghỉ việc đã qua | Trigger chuyển trạng thái | QT-BG-04, 09; QT-KQ-05, 06; QT-NV-01 |
| Tiền cọc decor = `TY_LE_COC_DECOR` % phí; phiếu thu cọc bằng phần cọc còn thiếu (đổi gói sau khi cọc thì có phiếu thu bù); phiếu hoàn cọc bằng tiền đã thu, chỉ khi cọc `Đang giữ`; hóa đơn phòng ghi đúng phí decor và trừ đúng cọc của yêu cầu | Trigger trên `yeu_cau_decor`, `phieu_thu_coc`, `phieu_hoan_coc`, `hoa_don` | QT-HD-09, 11 |
| Tổng hoàn của hóa đơn ≤ tổng cộng; dòng hoàn thuộc đúng hóa đơn, không vượt số lượng và số đã trả; duyệt phiếu có dòng thì số tiền bằng tổng dòng; điểm trừ ≤ điểm đã cộng | Trigger trên `phieu_hoan_tien`, `dong_hoan` | QT-HD-05, QT-KQ-03 |
| Sổ điểm đúng chứng từ nguồn: tích theo hóa đơn đã thanh toán của chính khách, đúng `diem_cong`; trừ theo phiếu hoàn đã duyệt; đổi voucher đúng số điểm của mẫu | Trigger trên `giao_dich_diem` | QT-KQ-03, 05 |
| Đề nghị giảm giá: giảm theo số tiền thì số tiền = mức giảm; tỷ lệ trên tạm tính khớp tạm tính hiện tại của order (sai số 0,05), để ngưỡng 20% chọn đúng cấp duyệt | Trigger trên `de_nghi_giam_gia` | QT-HD-02 |
| Xuất bán, xuất hao hụt, hoàn nhập chỉ cho nguyên liệu có trong `giu_ton` của dòng order, tổng mọi lô ≤ số lượng × `luong_moi_don_vi` | Trigger trên `giao_dich_kho` | QT-KH-03, QT-HD-06, QT-BG-04 |
| Nhật ký thao tác, thông báo ghi tên bảng có thật; thông báo có đủ cặp (bảng, id) hoặc không có | Trigger kiểm `sqlite_schema`, CHECK | NFR-03, YC-BG-06 |
| Hai đặt bàn `Chờ đến` của cùng bàn không có khung chặn giao nhau | Trigger trên `dat_ban` | QT-BG-02 |
| Bàn ghép liền kề bàn chính hoặc một bàn đang ghép của order, và không thuộc order đang mở khác (dù là bàn chính hay bàn ghép) | Trigger trên `order_ban_ghep`, `don_goi_mon` | F1.1.1, QT-BG-01 |
| Dòng điều chỉnh khớp chứng từ gốc: dòng nhập, dòng xuất thuộc đúng phiếu gốc; dòng kiểm kê đếm cả nguyên liệu hàng có hạn thì ghi lô đúng nguyên liệu | Trigger trên `dong_dieu_chinh` | QT-KH-01, 07 |
| Ngày đăng ký ca nằm trong tuần của phiếu đăng ký | Trigger trên `dong_dang_ky_ca` | F1.6.10 |
| Quản lý ca tạm ngưng món phải ghi lý do | CHECK trên `nhat_ky_trang_thai_mon` | F1.3.5 |
| Tài khoản cá nhân có nhân viên, không có loại máy; tài khoản máy ngược lại; vai trò chỉ cấp cho tài khoản cá nhân | CHECK trên `tai_khoan`, trigger trên `phan_quyen` | QT-NV-01, 07 |
| Người trực có lịch ca trong ngày ở vị trí máy nhận, hoặc có tên trong danh sách đóng quán; mỗi thiết bị một lượt đang trực | Trigger và chỉ mục duy nhất trên `luot_truc_may` | QT-NV-07 |
| Thành viên `Hoạt động` phải có mật khẩu; tài khoản tạo nhanh và tài khoản đã xóa không có | CHECK trên `tai_khoan_khach` | QT-KQ-01 |
| Đặt bàn qua web phải có họ tên và số điện thoại, không bắt buộc tài khoản | CHECK trên `dat_ban` | QT-KQ-07 |
| Món bị ẩn hoặc không `Đang bán` không vào danh sách bán chạy | Trigger trên `dong_ds_ban_chay` | QT-BC-06 |
| Yêu cầu decor chỉ cho đặt trước phòng VIP, và lập đủ sớm theo thời gian đặt trước tối thiểu của gói | Thủ tục 7.12; trigger trên `yeu_cau_decor`, `dat_ban` (cả thêm và sửa) | QT-BG-10 |
| Một nhân viên không có hai ca trùng giờ | Trigger trên `phan_ca` so khoảng giờ của `ca_lam_viec` | QT-NV-02 |
| Mỗi ca mỗi ngày tối đa một người có quyền xếp bàn (`Phụ trách bàn` hoặc `Cả hai`) | Chỉ mục duy nhất `ux_phan_ca_phu_trach_ban` (6.1) | QT-BG-01 |
| Ca B có đúng một người `Phụ trách bàn` và một người `Thanh toán`; ca A một người `Cả hai` | Trigger `trg_lich_ca_tuan_vai` khi gửi duyệt và khi duyệt lịch tuần, xét các ca A, B đã có người trong lịch; số thu ngân lấy theo `dinh_bien`. Ca chưa xếp ai và chỗ thiếu người khác chỉ cảnh báo ở `v_lich_ca_thieu_nguoi` | QT-BG-01, QT-NV-02, 06 |
| Lịch tuần lập ở `Nháp`, chủ quán duyệt; lịch đã duyệt thì vai và khu vực chỉ đổi qua `dieu_chuyen_trong_ca`, do quản lý ca ghi, đúng giá trị cũ | Trigger `trg_lich_ca_tuan_them`, `trg_lich_ca_tuan_vai`, `trg_dieu_chuyen_them`, `trg_phan_ca_doi_vai` | QT-NV-06 |
| Mã lô không trùng trong cùng nguyên liệu, viết hoa, không khoảng trắng thừa | Khóa chính, trigger `trg_lo_hang_trung_ma` (báo cách đặt mã), CHECK | QT-KH-07 |
| Tham số chỉ chủ quán sửa, có nhật ký | Trigger `trg_tham_so_sua`, `trg_tham_so_nhat_ky` | NFR-03, 07 |
| `dong_kiem_ke.ton_so_sach` bằng tổng `giao_dich_kho` của nguyên liệu (của lô, nếu đếm theo lô) có `thoi_diem` ≤ `thoi_diem_dem` | Trigger `trg_dong_kiem_ke_anh_chup_them`, `trg_dong_kiem_ke_anh_chup_sua` | QT-KH-04 |
| Dòng kiểm kê do quản lý ca tự đếm phải do chủ quán duyệt | Thủ tục duyệt (7.10) | QT-KH-04 |
| Hoàn tiền mặt không được ghi vào ca đã chốt | Thủ tục 7.8 kiểm tra `phieu_chot_ca` của `phan_ca_id` | QT-HD-07 |
| Không tự cộng, trừ điểm | Chỉ thủ tục 7.7, 7.8 và xử lý ở mục 8 được ghi `giao_dich_diem` | QT-KQ-03 |

### 6.4. Cột cache và điều kiện luôn đúng

Mỗi cột *(cache)* được cập nhật **trong cùng giao dịch** với dữ liệu gốc. Một xử lý ban đêm đối chiếu lại và ghi nhật ký nếu lệch (mục 8).

Bản SQLite giữ điều kiện này bằng trigger: trigger cập nhật tính lại cache từ nguồn (không cộng dồn), và trigger `BEFORE UPDATE OF <cột cache>` chặn mọi giá trị khác tổng nguồn. Chứng từ mới chưa có dòng thì cache bằng 0.

| Cột cache | Luôn bằng |
| --- | --- |
| `nguyen_lieu.ton_so_sach` | `SUM(giao_dich_kho.so_luong)` của nguyên liệu |
| `nguyen_lieu.luong_dang_giu` | `SUM(luong_giu − luong_da_tra − luong_da_xuat)` của `giu_ton` theo nguyên liệu |
| `nguyen_lieu.gia_von_binh_quan`, `gdk_da_ap_id` | Chỉ đổi khi `gdk_da_ap_id` chuyển sang giao dịch kho mới nhất của nguyên liệu |
| `lo_hang.ton_lo` | `SUM(giao_dich_kho.so_luong)` của lô |
| `tai_khoan_khach.diem_hien_co` | `SUM(giao_dich_diem.so_diem)` của tài khoản |
| `hoa_don.tam_tinh` | `SUM(dong_hoa_don.so_luong × dong_order.gia_luc_goi)` |
| `phieu_nhap.tong_tien`, `phieu_xuat.tong_gia_tri` | Tổng dòng |
| `dong_order.so_luong_huy` | `SUM(huy_mon.so_luong)` của dòng, trạng thái `Đã hủy` hoặc `Đã duyệt` |
| `dong_order.so_luong_tra_lai` | `SUM(tra_lai_do_uong.so_luong)` của dòng |
| `giu_ton.luong_giu` | `dong_order.so_luong_goi × luong_moi_don_vi`; `luong_moi_don_vi` là định mức đã duyệt có hiệu lực lúc giữ |
| `dot_phat_voucher.so_khach_nhan` | Số dòng `dong_dot_phat` của đợt |

Lý do lưu cache tồn kho thay vì tính mỗi lần: kiểm tra tồn khi gửi món phải xong trong ≤ 1 giây (NFR-06), và CHECK `luong_dang_giu ≤ ton_so_sach` trên `nguyen_lieu` chặn được việc giữ vượt tồn (6.5).

### 6.5. Đồng thời (NFR-05)

- **Xếp bàn.** Theo quyết định đã chốt, tránh xếp trùng bằng phân công: mỗi loại bàn chỉ một người được xếp trong ca (QT-BG-01). Chỉ mục `ux_order_mo_moi_ban` là lớp chặn cuối nếu vẫn xảy ra hai thao tác cùng lúc.
- **Giao dịch ghi.** Mọi giao dịch ghi mở bằng `BEGIN IMMEDIATE`. SQLite chỉ cho một giao dịch ghi tại một thời điểm, nên giao dịch thứ hai phải đợi giao dịch đầu kết thúc rồi mới đọc dữ liệu. Không cần khóa từng dòng và không có khóa chéo. `db/ket-noi.sql` đặt `PRAGMA busy_timeout = 5000` để đợi tối đa 5 giây thay vì báo lỗi `SQLITE_BUSY` ngay; giao dịch phải ngắn, không chờ người dùng thao tác ở giữa.
- **Giữ tồn.** Trong giao dịch gửi món, ứng dụng đọc `v_ton_kha_dung` sau `BEGIN IMMEDIATE`, rồi ghi `dong_order` và `giu_ton`. Hai bàn tranh đĩa mực cuối thì một bàn được, bàn kia đọc thấy còn 0 phần, bị chặn và ghi `nhat_ky_goi_bi_chan`. Lớp chặn cuối là CHECK `luong_dang_giu ≤ ton_so_sach` trên `nguyen_lieu`.
- **Thanh toán.** Đổi trạng thái bằng câu lệnh có điều kiện, sau khi đã ghi các khoản thanh toán (7.7):

  ```sql
  UPDATE hoa_don
     SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = :bay_gio, phan_ca_id = :ca   -- và các cột khác
   WHERE id = :id AND trang_thai = 'Tạm' AND phien_ban = :phien_ban;
  -- SELECT changes(): bằng 0 là hóa đơn đã thanh toán hoặc vừa bị sửa ở máy khác → ROLLBACK
  ```

  Ứng dụng tự tăng `phien_ban` mỗi lần sửa hóa đơn hoặc order.
- **Kiểm kê đồng thời với bán hàng** (thử nghiệm của QT-HD-06). Kiểm kê không khóa kho. Dòng kiểm kê chụp `ton_so_sach` lúc đếm, trigger kiểm ảnh chụp bằng tổng sổ cái đến giờ đếm (6.3). Khi duyệt, phiếu điều chỉnh cộng **chênh lệch**, không ghi đè số tuyệt đối. Vì vậy các lần thanh toán xảy ra giữa lúc đếm và lúc duyệt vẫn được tính đúng.
- **Báo cáo.** CSDL chạy ở chế độ WAL (`PRAGMA journal_mode = WAL` trong `schema.sql`): báo cáo đọc một ảnh chụp nhất quán, không chặn giao dịch bán hàng và không bị chặn.

### 6.6. Phân quyền theo ca trên dữ liệu (QT-NV-04, QT-NV-06, NFR-01)

Mọi thủ tục nghiệp vụ gọi hàm `fn_duoc_thao_tac(@nhan_vien_id, @thoi_diem, @viec)`. Trên tài khoản máy, `@nhan_vien_id` là **người trực** của lượt đang mở trên thiết bị đó (`luot_truc_may`), và việc phải thuộc vai trò của máy (QT-NV-07, NFR-01). Trên tài khoản cá nhân, `@nhan_vien_id` là chủ tài khoản. Hàm trả về đúng nếu thỏa một trong ba điều kiện:

1. Nhân viên có vai trò `CHU_QUAN`, là vai trò không giới hạn ca.
2. Thỏa cả hai ý sau:
   - Có dòng `phan_ca` ở trạng thái `Hiệu lực` mà `@thoi_diem` nằm trong [giờ bắt đầu, giờ kết thúc) của `ca_lam_viec`. Chấm vào sớm hay chưa chấm ra cũng không kéo dài ca.
   - Có `cham_cong.gio_vao` của dòng đó.
3. Thỏa cả ba ý sau:
   - Có dòng `dong_dong_quan` của ngày kinh doanh, với `viec_duoc_giao` tương ứng `@viec`.
   - `danh_sach_dong_quan.thoi_diem_khoa` còn trống.
   - `@thoi_diem` trước 02:00.

Sau khi hàm cho phép, thủ tục kiểm tra thêm theo việc:

- Xếp bàn thường: `phan_ca.vai_thu_ngan` là `Phụ trách bàn` hoặc `Cả hai`.
- Xếp phòng VIP: vai trò `QUAN_LY_CA`.
- Gọi món: `phan_ca.khu_vuc_id` trùng khu vực của bàn chính hoặc bàn ghép.

Kiểm tra ca chỉ áp cho form nghiệp vụ của vai trò (xếp bàn, gọi món, thu tiền, nhập kho, kiểm kê…). Theo BFD mục 3, những thao tác sau **không** kiểm tra ca: đăng nhập (F1.0.1), chấm công (F1.6.6), đăng ký ca (F1.6.10), xin đổi ca (F1.6.5), xem lịch ca và công của mình (F1.6.8).

## 7. Các giao dịch phức hợp

Mỗi giao dịch dưới đây chạy trọn trong một transaction: thành công hết hoặc hoàn tác hết (NFR-04).

### 7.1. Xếp bàn (UC-02, F1.1.1)

1. Kiểm tra quyền (6.6).
2. Khóa dòng `ban`. Bàn phải `Trống`, hoặc `Đã đặt` cho đúng `dat_ban` của khách đang đến.
3. Nếu bàn có `dat_ban` `Chờ đến` trong 60 phút tới thì trả về cảnh báo. Thu ngân xác nhận thì làm tiếp.
4. Thêm `don_goi_mon` (`Đang mở`, `ngay_kd`, `nguoi_mo_id`). Thêm `lich_su_ban_order` loại `Mở bàn`.
   - Nhóm khách đông hơn số chỗ: thêm một dòng `order_ban_ghep` cho mỗi bàn liền kề `Trống` ghép thêm, thêm `lich_su_ban_order` loại `Ghép bàn`.
5. Trigger đổi bàn chính và các bàn ghép sang `Đang phục vụ`. Nếu khách đã đặt trước: `dat_ban` → `Đã nhận bàn`, ghi `don_goi_mon.dat_ban_id`.
6. Thêm `thong_bao` "Bàn B05, 4 khách" cho các phục vụ có `phan_ca.khu_vuc_id` là khu vực của bàn.

### 7.2. Gửi món (UC-13, F1.2.2)

1. Kiểm tra quyền và khu vực (6.6). Order phải `Đang mở`.
2. Với mỗi món: lấy giá hiện hành (`v_gia_hien_hanh`) và định mức hiện hành.
3. Cộng nhu cầu theo nguyên liệu: Σ số lượng × định mức trên **mọi dòng** của lần gửi. Hai món cùng dùng một nguyên liệu phải được tính chung.
4. Khóa các dòng `nguyen_lieu` liên quan (6.5), đọc tồn khả dụng.
5. Xét từng dòng theo thứ tự trên màn hình:
   - **Đủ tồn:**
     - Thêm `dong_order` ở trạng thái `Chờ làm`, với `gia_luc_goi`, `thoi_diem_goi` và `han_ra_mon` = giờ gọi + thời gian chuẩn.
     - Thêm `giu_ton` cho từng nguyên liệu và cộng `nguyen_lieu.luong_dang_giu`.
   - **Thiếu tồn:** không tạo dòng order. Thêm `nhat_ky_goi_bi_chan` và trả về số phần còn lại.
   - **Món không định mức** (khăn lạnh, đá): chỉ thêm `dong_order`.
6. Sau khi giữ, nguyên liệu nào có tồn khả dụng về 0 thì thêm `nhat_ky_het_ton`. Món nào có số phần còn bán bằng 0 thì đổi sang `Tạm ngưng` với lý do `Hết tồn` và ghi `nhat_ky_trang_thai_mon`.
7. Nếu bàn đang `Chờ thanh toán` và có hóa đơn `Tạm`: hủy hóa đơn tạm, trả voucher về `Còn hiệu lực` (QT-BG-07).
8. COMMIT, rồi đẩy phiếu chế biến lên màn hình theo `mon.noi_che_bien` trong ≤ 3 giây.

### 7.3. Hủy món (UC-04, F1.2.2, F1.2.3)

**Trước chế biến** (dòng `Chờ làm`), phục vụ tự hủy:

1. Thêm `huy_mon` (`Trước chế biến`, `Đã hủy`, lý do).
2. Trigger cộng `dong_order.so_luong_huy` theo `huy_mon` (số lượng tính tiền giảm theo); ứng dụng không ghi thẳng cột này. Hủy hết số lượng thì dòng chuyển `Đã hủy`.
3. Cộng `giu_ton.luong_da_tra` và trừ `nguyen_lieu.luong_dang_giu` theo phần bị hủy.
4. Món đang `Tạm ngưng` vì `Hết tồn` mà nay có lại số phần còn bán thì mở bán lại.

**Sau chế biến** (dòng `Đang làm` hoặc `Đã xong`):

1. Phục vụ đề nghị: thêm `huy_mon` (`Sau chế biến`, `Chờ duyệt`), báo quản lý ca và bếp hoặc bar. Khách trả món đã bưng ra thì ghi thêm `cach_xu_ly` (QT-BG-14).
2. Quản lý ca duyệt:
   1. Nếu chỉ hủy một phần số lượng thì tách dòng trước.
   2. Đổi `huy_mon` sang `Đã duyệt` (trigger cộng `so_luong_huy`), rồi dòng chuyển `Hủy sau chế biến`.
   3. Cập nhật kho: cộng `giu_ton.luong_da_xuat`, trừ `nguyen_lieu.luong_dang_giu` và `ton_so_sach`.
   4. Thêm `giao_dich_kho` loại `Xuất hao hụt` tham chiếu `huy_mon_id`, chọn lô theo hết hạn trước với hàng có hạn sử dụng.
   5. Ghi `huy_mon.gia_tri_hao_hut`.
3. Nếu có hóa đơn tạm thì hủy, vì order đã thay đổi.

### 7.4. Trả lại đồ uống chưa mở (F1.2.2, QT-BG-06)

1. Thêm `tra_lai_do_uong`.
2. Trigger cộng `dong_order.so_luong_tra_lai`; ứng dụng không ghi thẳng cột này.
3. Cộng `giu_ton.luong_da_tra` và trừ `nguyen_lieu.luong_dang_giu`.
4. Không ghi `giao_dich_kho`, vì hàng chưa rời sổ sách.

### 7.5. Chuyển, gộp, tách bàn (UC-03, F1.1.3, F1.1.4)

Mọi trường hợp đều bắt đầu như nhau:

- Kiểm tra quyền xếp **loại bàn đích**. Chuyển giữa bàn thường và phòng VIP cần quản lý ca.
- Khóa các dòng `ban` liên quan theo thứ tự `id`.
- Hủy hóa đơn tạm của các order liên quan.

Order có bàn ghép thì chuyển hoặc tách theo mọi bàn: chuyển bàn đưa order sang một bàn đích, ghi `thoi_diem_bo` cho các dòng `order_ban_ghep` (hoặc ghép bàn mới liền kề bàn đích); trigger đưa các bàn cũ về `Chờ dọn`.

| Thao tác | Thay đổi dữ liệu |
| --- | --- |
| **Chuyển bàn** (QT-BG-05) | Bàn đích phải `Trống`. Đổi `don_goi_mon.ban_id` sang bàn đích; dòng order giữ nguyên giờ gọi. Bàn nguồn → `Chờ dọn`, bàn đích → `Đang phục vụ`. Thêm `lich_su_ban_order` loại `Chuyển bàn`. Màn hình bếp đọc số bàn qua order nên tự hiện số bàn mới |
| **Gộp bàn** (QT-BG-05) | Order nguồn → `Đã đóng`, `ly_do_dong = 'Gộp bàn'`, `gop_vao_order_id` = order đích. Mọi dòng order nguồn đổi `don_goi_mon_id` sang order đích, giữ giờ gọi, giá, trạng thái và lượng giữ. Khách dồn sang: bàn nguồn → `Chờ dọn`. Kê chung hai bàn liền kề: thêm `order_ban_ghep`, bàn nguồn vẫn `Đang phục vụ`. Đề nghị giảm giá đang chờ của order nguồn chuyển `Đã hủy`, thu ngân đề nghị lại trên order đã gộp *(đề xuất)* |
| **Tách bàn** (QT-BG-13) | Bàn đích phải `Trống`. Thêm order mới với `tach_tu_order_id`. Dòng chuyển nguyên vẹn thì đổi `don_goi_mon_id`. Dòng chuyển một phần thì: giảm `so_luong_goi` của dòng cũ, thêm dòng mới (cùng giờ gọi, giá, trạng thái, hạn ra món) và một dòng `dong_order_tach` trỏ về dòng cũ, chuyển phần `giu_ton` tương ứng. Dòng đã hủy và phần đã trả lại ở lại order cũ. Order nguồn phải còn ít nhất một dòng chưa hủy; nếu chuyển hết thì đó là chuyển bàn |

Ví dụ tách bàn của QT-BG-13: B05 có dòng bia 24 chai (giờ gọi 18:44). 2 khách sang B06 mang theo 6 chai.

- Dòng cũ còn `so_luong_goi = 18`, `giu_ton` còn giữ 18 chai.
- Order mới của B06 có dòng bia 6 chai, `dong_order_tach` trỏ về dòng cũ, giờ gọi 18:44, giữ 6 chai.

### 7.6. Lập hóa đơn tạm (F1.5.1, F1.5.2)

1. Kiểm tra quyền: thu ngân vai `Thanh toán` hoặc `Cả hai`.
2. Hủy hóa đơn `Tạm` cũ của phần tách đó, nếu có. Voucher của hóa đơn bị hủy trở về `Còn hiệu lực`.
3. Thêm `hoa_don` `Tạm` và các `dong_hoa_don`. Mặc định mọi dòng có `so_luong_tinh > 0` vào hóa đơn số 1. Khi tách, thu ngân chia dòng hoặc chia số lượng sang hóa đơn 2, 3…
4. Chọn ưu đãi:
   1. Tìm chương trình đủ điều kiện, xét `hoa_don_toi_thieu` trên tạm tính **cả order**.
   2. Nếu khách quét QR thành viên và chọn voucher thì so số tiền giảm của voucher với chương trình (khi tách hóa đơn thì so với phần chương trình phân bổ cho hóa đơn đó).
   3. Áp mức lợi hơn cho khách. Voucher được áp chuyển `Đang dùng` và ghi `voucher.hoa_don_id`. Voucher không được áp vẫn ở trong ví.
5. Cộng giảm giá ngoài chương trình đã duyệt. Phân bổ giảm giá theo tỷ lệ giá trị món thuộc diện giảm, làm tròn 1.000 đồng, phần lẻ dồn vào hóa đơn cuối.
6. Tính phụ thu trên số tiền sau giảm.
7. Nếu order có đặt bàn kèm yêu cầu decor: thêm phí decor và trừ cọc vào hóa đơn tách đầu tiên.
8. In hóa đơn với `tong_cong`, `tong_phai_tra` đọc từ `v_hoa_don`. Tăng `so_lan_in`.

### 7.7. Thanh toán (UC-08, UC-15, F1.5.3, QT-HD-06)

Giao dịch quan trọng nhất, nối TV1 và TV2. **Ứng dụng chỉ làm hai bước, phần còn lại CSDL tự làm bằng trigger** (KT-02, KT-40), nên mọi hậu điều kiện nằm trong cùng một câu lệnh UPDATE và rollback cùng nhau:

1. Thêm các `khoan_thanh_toan` của hóa đơn `Tạm`.
2. Đổi hóa đơn `Tạm` → `Đã thanh toán` có điều kiện (6.5), cùng câu lệnh ghi `thoi_diem_thanh_toan`, `phan_ca_id`, và nếu có khách: `tai_khoan_khach_id`, `cach_gan_tai_khoan`, `diem_cong`.
   - `trg_hoa_don_thanh_toan` (BEFORE) kiểm: tổng khoản = `tong_phai_tra`; tiền giảm ưu đãi có chương trình hoặc voucher; phí decor, trừ cọc đúng yêu cầu decor; `diem_cong` = ⌊(tổng phải trả − phí decor + trừ cọc) ÷ `so_tien_moi_diem` của chính sách đã ban hành đang hiệu lực⌋, bằng 0 khi không gắn khách; có giờ thanh toán.
   - `trg_hoa_don_sau_thanh_toan` (AFTER) làm tiếp, theo thứ tự:
     1. **Xuất bán theo định mức** (QT-KH-03, 08): cộng `giu_ton.luong_da_xuat` thêm `dong_hoa_don.so_luong × luong_moi_don_vi` **trước**, để `ton_so_sach` không nhỏ hơn `luong_dang_giu` khi trừ tồn. Rồi thêm `giao_dich_kho` `Xuất bán` (số âm, `thoi_diem` = giờ thanh toán, người = người lập hóa đơn, giá vốn bình quân hiện tại). Hàng có hạn sử dụng chia theo lô không `Hết hạn`, hạn sử dụng tăng dần: lượng của mỗi lô là phần chồng nhau giữa khoảng lũy kế nhu cầu và khoảng lũy kế tồn lô. Hàng tươi một giao dịch không lô. Tồn lô thiếu ở các lô còn hạn (lô hết hạn sau khi giữ) thì báo `QT-KH-08` và cả lần thanh toán bị hủy.
     2. **Tích điểm:** `giao_dich_diem` `Tích`, `so_diem = diem_cong`, `han_diem` = giờ thanh toán + `han_diem_thang` của chính sách, `diem_con_lai = diem_cong`; cập nhật `lan_ghe_gan_nhat`. `diem_hien_co` do trigger sổ điểm tính lại. Tài khoản `Chưa kích hoạt` vẫn được tích.
     3. **Voucher** `Đang dùng` của hóa đơn → `Đã dùng`, `tien_giam_thuc_te` = tiền giảm ưu đãi.
     4. **Cọc decor** `Đang giữ` của yêu cầu decor → `Đã trừ vào hóa đơn`.
     5. **Đóng order** khi không còn hóa đơn `Tạm` và không còn dòng nào trong `v_dong_order_chua_tinh_tien` (số đã tính trên hóa đơn đã thanh toán < gọi − trả lại − hủy): `don_goi_mon` → `Đã đóng`, lý do `Thanh toán`. Trigger `trg_order_dong_ban` đưa bàn chính và bàn đang ghép về `Chờ dọn`.
3. COMMIT. Đóng order tay khi chưa tính tiền đủ bị `trg_order_dong_kiem` chặn.

Thứ tự này thay cho thứ tự cũ (đổi trạng thái trước, ghi khoản sau), vì kiểm tổng khoản nằm ở trigger chuyển trạng thái (KT-60).

### 7.8. Hoàn tiền (UC-09, F1.5.6)

Khi phiếu hoàn tiền được duyệt:

1. Kiểm tra người duyệt khác người đề nghị, và đúng cấp: quản lý ca nếu trong ngày kinh doanh của hóa đơn, chủ quán nếu đã quá.
2. Phiếu → `Đã duyệt`, `thoi_diem_chi` còn trống. Hóa đơn gốc giữ nguyên. Chưa đụng tới két của ca nào.
3. Dòng hoàn có `hoan_nhap_kho = 1` (món chưa phục vụ): thêm `giao_dich_kho` loại `Hoàn nhập` (số dương). Cộng lại đúng lô đã xuất trong giao dịch `Xuất bán` gốc, và cộng `ton_so_sach`.
4. Nếu hóa đơn gắn tài khoản khách:
   - `diem_tru` = min(floor(số tiền hoàn ÷ 10.000), `diem_hien_co`).
   - Thêm `giao_dich_diem` loại `Trừ do hoàn tiền`.
   - Voucher đã dùng không được trả lại (QT-KQ-06).

Sau khi duyệt, thu ngân thanh toán chi tiền: ghi `thoi_diem_chi` và `phan_ca_id` là ca của người chi. Phương thức bắt buộc mã thì phải có `ma_giao_dich`. Ca của người chi đã chốt thì không chi được.

### 7.9. Nhập kho (UC-06, F1.4.4)

1. Kiểm tra quyền: thủ kho trong ca kho.
2. Thêm `phieu_nhap` và các `dong_nhap`.
3. Với mỗi dòng:
   1. Hàng có hạn sử dụng: thêm `lo_hang` với mã lô, hạn sử dụng và `dong_nhap_id`. Thiếu lô thì bước ghi sổ cái bị chặn, ROLLBACK.
   2. Tính giá vốn bình quân mới (QT-KH-01):
      `gvbq_mới = (ton_so_sach × gvbq_cũ + so_luong_kho × don_gia ÷ he_so_quy_doi) ÷ (ton_so_sach + so_luong_kho)`.
      Nếu `ton_so_sach = 0` thì `gvbq_mới` = đơn giá theo đơn vị tính kho.
   3. Thêm `giao_dich_kho` loại `Nhập`. Cộng `ton_so_sach` và `lo_hang.ton_lo`.
   4. Cập nhật `ncc_nguyen_lieu.gia_gan_nhat`.
4. Món đang `Tạm ngưng` vì `Hết tồn` mà có lại số phần còn bán thì mở bán. Ghi `nhat_ky_het_ton.thoi_diem_co_lai`.
5. Trong ngày, bếp hoặc bar mở phiếu trên máy của trạm và xác nhận đã nhận các dòng hàng của mình: ghi `dong_nhap.nguoi_nhan_id`, `thoi_diem_nhan` (người trực máy). Bước này không đổi tồn.

Ví dụ bia Hà Nội ở mẫu 02: tồn trước nhập 240 chai (10 két), giá vốn 290.000 ÷ 24 = 12.083,33 đồng/chai; nhập 120 chai giá 300.000 ÷ 24 = 12.500 đồng/chai.

`gvbq_mới = (240 × 12.083,33 + 120 × 12.500) ÷ 360 = 12.222,22` đồng/chai, tức 293.333 đồng/két, khớp mẫu 02.

### 7.10. Kiểm kê và duyệt chênh lệch (UC-07, F1.4.10)

**Nhập số đếm:**

1. Thêm `bien_ban_kiem_ke`.
2. Với mỗi dòng:
   1. Chụp `ton_so_sach` tại giờ đếm: của cả nguyên liệu, hoặc của lô nếu dòng ghi `ma_lo`. Trigger chặn số khác tổng sổ cái đến giờ đếm; đếm lại thì chụp lại theo giờ đếm mới.
   2. Chụp `luong_da_ra_mon` = Σ `giu_ton.luong_con_giu` của các dòng order đã lấy hàng khỏi kho. *(Đề xuất:* tính các dòng ở trạng thái `Đang làm`, `Đã xong`, `Đã phục vụ`.*)*
   3. Người đếm nhập `so_thuc_te`.
   4. Hệ thống tính `chenh_lech`, `gia_tri_chenh_lech`, `vuot_nguong`. Dòng có lệch chuyển `Chờ duyệt`.

**Duyệt từng dòng:**

1. Kiểm tra người duyệt:
   - Khác người đếm.
   - Đúng cấp: chủ quán nếu dòng vượt ngưỡng, hoặc nếu quản lý ca tự đếm dòng đó.
2. Kiểm tra `ton_so_sach + chenh_lech ≥ luong_dang_giu`. Nếu không thỏa thì chặn: quản lý ca phải xử lý các dòng order đang giữ trước.
3. Thêm `phieu_dieu_chinh` loại `Kiểm kê` (`dong_kiem_ke_id`, người lập và người duyệt là người duyệt dòng, `ngay_kd` = ngày duyệt) và một `dong_dieu_chinh`:
   - `so_luong_truoc` = tồn sổ sách **hiện tại**
   - `so_luong_sau` = `so_luong_truoc + chenh_lech`
   - `ma_lo`: chỉ khi dòng kiểm kê đếm cả nguyên liệu hàng có hạn, lô được trừ hoặc cộng (lô hết hạn trước). Lệch rải nhiều lô thì lập một phiếu cho mỗi lô *(đề xuất)*.
4. Thêm `giao_dich_kho` loại `Điều chỉnh` tham chiếu dòng điều chỉnh, `so_luong` = `chenh_lech`, ghi vào lô của dòng kiểm kê hoặc lô của dòng điều chỉnh.
5. Dòng kiểm kê → `Đã duyệt`.
6. Nếu ngày của biên bản đã chốt báo cáo thì thêm `ghi_chu_bao_cao`.

### 7.11. Hủy hàng tươi cuối ngày và hủy lô hết hạn (F1.4.7, F1.4.8)

**Hàng tươi cuối ngày** (QT-KH-11):

1. Với mỗi nguyên liệu `Tươi trong ngày`, hệ thống đề xuất lượng hủy theo sổ sách = `ton_so_sach − luong_dang_giu`.
2. Bếp trưởng (có tên trong danh sách đóng quán) nhập số cân thực tế và lập phiếu `HC-` `Chờ xác nhận`, với số lượng dòng xuất = lượng hủy theo sổ sách.
3. Số cân khác sổ sách thì phần lệch ghi thành dòng kiểm kê của biên bản cuối ngày.
4. Quản lý ca B xác nhận phiếu: thêm `giao_dich_kho` loại `Xuất hủy`.
5. Phần đang giữ được xuất bán khi các bàn còn lại thanh toán. Khi đó tồn hàng tươi về 0.

Ví dụ QT-KH-11: thịt ba chỉ sổ sách 0,6 kg, đang giữ 0,2 kg, cân được 0,4 kg. Hủy 0,4 kg, không lệch. Bàn thanh toán lúc 00:10 thì xuất bán 0,2 kg, tồn về 0.

**Lô hết hạn** (QT-KH-10):

1. Thủ kho lập phiếu `HH-` cho lô đã `Hết hạn`.
2. Quản lý ca xác nhận: thêm `giao_dich_kho` loại `Xuất hủy` của lô, `ton_lo` về 0.

### 7.12. Đặt phòng VIP kèm decor, thu cọc, hủy (UC-14, F1.1.5–F1.1.8, F1.5.7, F1.5.8)

1. **Đặt phòng:**
   1. Quản lý ca thêm `dat_ban` (`Chờ đến`) với phòng VIP, nên `loai_ban` đọc qua `v_dat_ban` là `VIP`. `chan_tu` = giờ bắt đầu chuẩn bị decor, `chan_den` = giờ hẹn + 2 giờ. Kiểm tra trùng khung.
   2. Thêm `yeu_cau_decor` `Chờ cọc`. Tính `phi_decor`, `tien_coc`, `han_coc`, kiểm tra thời gian đặt trước tối thiểu của gói.
   3. Thêm các `yc_decor_phu_kien`. Phụ kiện ngoài bảng giá ở `Chờ duyệt`.
   - **Yêu cầu từ web** (F1.8.4, QT-KQ-07): khách gửi `dat_ban` `Chờ xác nhận`, kênh `Web`, chưa có phòng, kèm `goi_decor_mong_muon_id` nếu chọn gói. Trigger kiểm tra gói đang dùng và thời gian đặt trước tối thiểu tính từ lúc gửi. Quản lý ca mở yêu cầu trên F1.1.5, chọn phòng (bước 1.1, `dat_ban` → `Chờ đến`) rồi lập `yeu_cau_decor` với gói khách đã chọn và hoàn thiện chữ, màu, phụ kiện (bước 1.2, 1.3). Mốc kiểm tra thời gian đặt trước của `yeu_cau_decor` lúc này là giờ khách gửi *(đề xuất, mục 11 vấn đề 19)*. Từ chối thì `dat_ban` → `Bị từ chối`.
2. **Thu cọc** (thu ngân thanh toán):
   1. Thêm `phieu_thu_coc` `Đang giữ`.
   2. Đủ cọc và không còn phụ kiện chờ duyệt thì yêu cầu → `Đã xác nhận`.
   3. Hệ thống kiểm tra tồn vật tư cho ngày tiệc, thiếu thì `thong_bao` cho thủ kho.
   4. Hệ thống tạo `viec_decor` (chưa có giờ bắt đầu thực tế) và các `hang_muc_decor`: chép từ `hang_muc_goi_decor` của gói, điền chữ và màu của yêu cầu, thêm mỗi phụ kiện đã chọn một hạng mục. Giờ bắt đầu dự kiến là `yeu_cau_decor.gio_bat_dau_chuan_bi`.
3. **Đổi yêu cầu** trước giờ bắt đầu chuẩn bị: thêm `lich_su_doi_decor`, tính lại phí, cập nhật các `hang_muc_decor` bị ảnh hưởng (ví dụ đổi màu bóng).
4. **Bắt đầu decor:**
   1. Yêu cầu → `Đang làm`. Ghi `viec_decor.thoi_diem_bat_dau`.
   2. Thêm `phieu_xuat` `XD-` `Chờ xác nhận`, với `dong_xuat.so_luong_de_xuat` lấy từ `vat_tu_goi` và `phu_kien_decor`.
   3. Quản lý ca xác nhận số thực xuất: thêm `giao_dich_kho` loại `Xuất decor`.
5. **Hoàn tất:** mọi `hang_muc_decor` đã xong, có ít nhất một ảnh, quản lý ca xác nhận. Yêu cầu → `Hoàn tất`.
6. **Hủy** (khách hủy, hoặc hệ thống hủy khi quá hạn cọc):
   1. `dat_ban` và `yeu_cau_decor` → `Đã hủy`, ghi `thoi_diem_huy`.
   2. Xử lý cọc:
      - Hủy từ 24 giờ trở lên trước giờ đến: lập `phieu_hoan_coc`. Khi duyệt và chi xong, phiếu thu → `Đã hoàn`.
      - Hủy muộn, hoặc khách không đến: phiếu thu → `Đã chuyển doanh thu`, `ngay_kd_ghi_doanh_thu` = ngày kinh doanh của lúc hủy hoặc lúc xác nhận không đến.

### 7.13. Gọi món qua QR (UC-17, F1.8.5)

1. Từ `ban.ma_qr` tìm bàn. Bàn phải `Đang phục vụ` và có order `Đang mở`. Phiên gọi món gắn với `don_goi_mon_id` và hết hiệu lực khi order đóng.
2. Kiểm tra và giữ tồn như 7.2 bước 2–6. Dòng mới ở `Chờ xác nhận`, `nguon = 'QR'`, chưa có `han_ra_mon`.
3. Thêm `thong_bao` cho phục vụ khu vực.
4. Xử lý dòng:
   - **Phục vụ xác nhận:** dòng → `Chờ làm`, `han_ra_mon` = giờ xác nhận + thời gian chuẩn, rồi lên màn hình bếp.
   - **Phục vụ từ chối, hoặc khách tự hủy** khi dòng còn `Chờ xác nhận`: dòng → `Đã hủy`, thêm `huy_mon` (`Phục vụ từ chối dòng QR` hoặc `Khách hủy dòng QR`), trả tồn giữ.

### 7.14. Chốt ca thu ngân (UC-10, F1.5.9)

Điều kiện: quản lý ca đã giao và thu ngân đã xác nhận `tien_dau_ca` của ca này (QT-HD-07).

1. Tổng hợp theo phương thức thanh toán cho `phan_ca_id` của thu ngân:
   - `khoan_thanh_toan` của các hóa đơn có `hoa_don.phan_ca_id` là ca này
   - `phieu_hoan_tien` đã chi
   - `phieu_thu_coc`
   - `phieu_hoan_coc` đã chi
2. Ghi kết quả vào `dong_chot_ca`.
3. Thu ngân nhập số đếm vào `so_thuc_te` của từng dòng. `tien_mat_he_thong` và chênh lệch đọc qua `v_phieu_chot_ca`. Chênh lệch khác 0 thì bắt buộc lý do; trên 50.000 thì bật `da_bao_chu_quan` và gửi `thong_bao` cho chủ quán.
4. Quản lý ca nhận bàn giao: phiếu → `Đã nhận`. Từ đây không ghi thêm hoàn tiền mặt vào ca này.

### 7.15. Chốt báo cáo ngày (UC-12, F1.7.6)

1. Điều kiện chốt:
   - Mọi phiếu chốt ca của ngày đã `Đã nhận`.
   - Không còn order `Đang mở` thuộc ngày kinh doanh.
2. Tính số liệu từ các view ở mục 9. Ghi `bao_cao_ngay` → `Đã chốt` và ghi `bao_cao_ngay_pttt`.
3. Ghi `danh_sach_dong_quan.thoi_diem_khoa` = thời điểm chốt. Quyền tạm của danh sách đóng quán hết hiệu lực ngay.
4. Nếu đã có từ 7 ngày chốt: lập `ds_ban_chay` và `dong_ds_ban_chay` cho ngày vừa chốt theo QT-BC-06, chọn dòng lý do theo QT-KQ-09 (BFD §4).

### 7.16. Lập lịch ca và chấm công (UC-11, F1.6.2, F1.6.6)

1. Trước thứ Năm, nhân viên gửi `phieu_dang_ky_ca` cho tuần sau (F1.6.10).
2. Quản lý ca thêm `lich_ca_tuan` và các `phan_ca`, xem các ca nhân viên đã đăng ký khi xếp (view `v_dang_ky_ca`). Hệ thống so với `dinh_bien` và cảnh báo nơi thiếu người (view `v_lich_ca_thieu_nguoi`).
3. Trình chủ quán duyệt. Ca A, B đã xếp người mà chưa đúng một người phụ trách bàn, một người thanh toán thì không gửi được. Lịch được duyệt trước 20:00 thứ Sáu.
4. **Chấm công vào:**
   1. Tìm `phan_ca` `Hiệu lực` của nhân viên có giờ bắt đầu gần nhất với giờ chấm.
   2. Thêm `cham_cong`, ghi `gio_vao_he_thong` và `gio_vao`.
   3. Tính `di_muon_phut`.
5. **Chấm công ra:**
   1. Ghi `gio_ra_he_thong` và `gio_ra`.
   2. Tính `ve_som_phut`, `lam_them_phut` và `gio_cong_phut`.
   3. Người có tên trong danh sách đóng quán được tự xác nhận làm thêm đến giờ xong việc.
6. **Quản lý ca bổ sung giờ:** đặt `la_bo_sung = 1`, bắt buộc người sửa và lý do. Không sửa hai cột giờ hệ thống.

### 7.17. Sửa chứng từ kho ghi sai (F1.4.15, QT-KH-01)

1. Thủ kho chọn chứng từ gốc (phiếu nhập, phiếu trả nhà cung cấp hoặc phiếu hủy đã xác nhận), lập `phieu_dieu_chinh` loại `Sửa phiếu nhập` hoặc `Sửa phiếu xuất`, ghi lý do.
2. Với mỗi dòng sai, thêm `dong_dieu_chinh` trỏ dòng gốc (`dong_nhap_id` hoặc `dong_xuat_id`), ghi số trước và số sau, và đơn giá trước và sau nếu sửa giá.
3. Ghi sổ cái:
   - Đổi số lượng: thêm `giao_dich_kho` loại `Điều chỉnh`, `so_luong` = thay đổi tồn (`v_dong_dieu_chinh`), cùng nguyên liệu và lô với dòng gốc. Dòng sửa phiếu nhập dùng đơn giá của dòng nhập gốc, và giá vốn bình quân được tính lại như một lần nhập hoặc bớt nhập.
   - Đổi đơn giá: thêm `giao_dich_kho` loại `Điều chỉnh giá`, `so_luong = 0`, `gia_tri_dieu_chinh = số lượng nhập đúng × (giá sau − giá trước)`. Giá vốn bình quân = (tồn × giá vốn + chênh) ÷ tồn.
4. Cũng như phiếu hủy, điều chỉnh giảm không được làm tồn sổ sách nhỏ hơn lượng đang giữ (QT-KH-03).
5. Món đang `Tạm ngưng` vì `Hết tồn` mà có lại số phần còn bán thì mở bán lại (BFD §4).

Ví dụ: PN-20261114-02 ghi 5 két bia nhưng thực nhận 4 két. Phiếu điều chỉnh có một dòng: dòng nhập bia, lô BHN-261114, trước 120 chai, sau 96 chai, thay đổi tồn −24, sinh giao dịch `Điều chỉnh` −24 chai với đơn giá 12.500.

### 7.18. Nhận máy, giao máy (F1.0.1, QT-NV-07)

1. Máy gửi `ma_dinh_danh` khi đăng nhập bằng tài khoản máy. Thiết bị phải thuộc `thiet_bi` đang dùng của tài khoản đó, nếu không thì từ chối.
2. Màn hình liệt kê người được chọn làm người trực:
   - nhân viên có `phan_ca` `Hiệu lực` trong ngày, vị trí thuộc `vi_tri_nhan_may` của máy;
   - hoặc nhân viên có tên trong `danh_sach_dong_quan` của ngày, với việc tương ứng, khi danh sách chưa khóa.
3. Nhân viên chọn tên mình, nhập mã PIN. Ứng dụng so với `tai_khoan.ma_pin_bam` của tài khoản cá nhân người đó.
4. Đóng lượt đang mở của thiết bị (ghi `gio_giao`), mở `luot_truc_may` mới cho thiết bị đó. Máy không đăng xuất.
5. Từ đó mọi chứng từ lập trên máy ghi người trực. `nhat_ky_thao_tac` ghi thêm `tai_khoan_id` của máy.
6. Màn hình tự khóa sau `phut_tu_khoa`; mở lại bằng PIN của chính người trực.

Ví dụ QT-NV-07: Lê Thị Hoa (thu ngân thanh toán) đang trực máy thu ngân bấm xếp khách vào B03. Thủ tục xếp bàn kiểm tra vai trong ca của người trực (`Thanh toán`), nên từ chối. Đổi người trực sang Đặng Thu Hằng (`Phụ trách bàn`) thì xếp được.

### 7.19. Đề xuất và duyệt thời gian chuẩn (F1.3.2, README §5.3)

1. Bếp trưởng đăng nhập tài khoản cá nhân, mở món, nhập số phút đề xuất và lý do. Thêm `de_xuat_thoi_gian_chuan` `Chờ duyệt`, `phut_hien_tai` chép từ `mon`. Trigger kiểm tra quyền bếp trưởng, món còn kinh doanh, món chưa có đề xuất đang chờ.
2. Chủ quán thấy đề xuất ngay trên form món:
   - **Duyệt:** đề xuất → `Đã duyệt`. Trigger ghi số phút mới vào `mon.thoi_gian_chuan_phut`. Dòng order gửi sau đó dùng thời gian mới; dòng đã gửi giữ `han_ra_mon` cũ.
   - **Từ chối:** đề xuất → `Từ chối`, có thể ghi lý do. Món giữ thời gian cũ.
3. Khi còn `Chờ duyệt`, bếp trưởng rút lại được: đề xuất → `Đã rút`.

Ví dụ: bếp trưởng đề xuất Gà rang muối từ 20 lên 22 phút lúc 23:10 ngày 14/11, chủ quán duyệt sáng 15/11.

## 8. Xử lý theo giờ

| Xử lý | Chạy lúc | Thay đổi dữ liệu | Quy tắc |
| --- | --- | --- | --- |
| Nhả đặt bàn thường quá giờ hẹn + 15 phút | Mỗi phút | `dat_ban` `Chờ đến` → `Không đến`; bàn đang `Đã đặt` cho đặt bàn đó → `Trống` | QT-BG-02 |
| Báo phòng VIP có cọc quá giờ hẹn + 60 phút | Mỗi phút | Chỉ thêm `thong_bao` cho quản lý ca. Quản lý ca liên hệ khách rồi tự xác nhận `Không đến` | QT-BG-02 |
| Chuyển bàn sang `Đã đặt` khi tới mốc giữ | Mỗi phút | `ban` `Trống` → `Đã đặt`. Phòng VIP có decor: từ giờ bắt đầu chuẩn bị. Bàn thường: mốc *(đề xuất)* là giờ hẹn − 15 phút, xem mục 11 | QT-BG-02 |
| Hủy đặt phòng quá hạn cọc | Mỗi phút | `yeu_cau_decor` `Chờ cọc` có `han_coc` < hiện tại → `Đã hủy`; `dat_ban` → `Đã hủy` với `ben_huy = 'Hệ thống'` | QT-BG-11 |
| Tạo việc decor cho ngày tiệc | Khi yêu cầu decor chuyển `Đã xác nhận` | Thêm `viec_decor` và các `hang_muc_decor` từ `hang_muc_goi_decor` và phụ kiện đã chọn (7.12) | QT-BG-12, YC-BG-11 |
| Báo decor chưa xong | Mỗi phút | Tới `gio_phai_xong` mà yêu cầu chưa `Hoàn tất`: `thong_bao` đỏ cho quản lý ca | QT-BG-12 |
| Báo món trễ hạn | Mỗi phút | Dòng `Chờ làm` hoặc `Đang làm` đã quá `han_ra_mon`: `thong_bao` cho quản lý ca, mỗi dòng một lần | QT-BG-09 |
| Báo thu ngân phụ trách bàn khi có bàn trống cho danh sách chờ | Khi bàn chuyển `Trống` | Nếu còn `dat_ban` loại `Danh sách chờ` ở `Chờ đến` hợp số chỗ: `thong_bao` cho thu ngân phụ trách bàn của ca | QT-BG-02, YC-BG-02 |
| Báo thủ kho hàng dưới mức tối thiểu | Sau mỗi giao dịch kho | Hàng có hạn sử dụng hoặc vật tư có `ton_so_sach` < `ton_toi_thieu`: `thong_bao` cho thủ kho, mỗi nguyên liệu một lần mỗi ngày | QT-KH-05 |
| Báo dòng QR chờ lâu | Mỗi phút | Dòng `Chờ xác nhận` quá 5 phút: `thong_bao` cho quản lý ca | QT-KQ-08 |
| Đánh dấu lô cận hạn, khóa lô hết hạn | Đầu ngày kinh doanh | `han_su_dung` < hôm nay → `Hết hạn` (ngày ghi trên hạn vẫn dùng được). Số ngày còn lại ≤ ngưỡng cảnh báo → `Cận hạn`. Món dùng nguyên liệu không còn tồn khả dụng → `Tạm ngưng`, lý do `Lô hết hạn` | QT-KH-09, 10 |
| Khóa quyền danh sách đóng quán | 02:00 | Nếu `thoi_diem_khoa` còn trống thì ghi 02:00 | QT-NV-04 |
| Hết hạn điểm | Hằng ngày | Dòng `Tích` có `han_diem` < hôm nay và `diem_con_lai` > 0: thêm dòng `Hết hạn` với số âm, đưa `diem_con_lai` về 0 | QT-KQ-03 |
| Hết hạn voucher | Hằng ngày | `Còn hiệu lực` có `han_dung` < hôm nay → `Hết hạn` | QT-KQ-05 |
| Xét hạng, phát voucher lên hạng và sinh nhật | Ngày 1 hằng tháng | Tính chi tiêu 12 tháng, thêm `lich_su_hang`, đổi `hang_thanh_vien_id`. Ngưỡng lấy từ `v_nguong_hang_hien_hanh`. Lên hạng thì phát voucher theo `nguong_hang.mau_voucher_len_hang_id`. Tài khoản `Hoạt động` có tháng sinh là tháng này thì nhận voucher sinh nhật | QT-KQ-04, 05 |
| Đối chiếu cache | Hằng đêm | So các cột cache với tổng sổ cái (6.4). Lệch thì ghi `nhat_ky_thao_tac` và báo chủ quán | NFR-03 |

Chi tiêu 12 tháng của một khách = Σ (`tong_phai_tra − phi_decor + tru_coc`) trên các hóa đơn đã thanh toán trong 12 tháng − Σ tiền hoàn của các phiếu hoàn tiền đã duyệt của những hóa đơn đó (QT-KQ-04).

Ví dụ lô ở mẫu 02, chạy cho ngày 14/11:

- DP-260813 hạn 13/11 → `Hết hạn`.
- COC-261020 hạn 05/12 còn 21 ngày ≤ 30 → `Cận hạn`.
- NGO-261030 hạn 30/11 còn 16 ngày > 7 → `Bình thường`.

## 9. View và truy vấn báo cáo

```sql
-- Giá hiện hành (QT-TD-01): giá của phiếu đã ban hành có hiệu lực gần nhất
CREATE VIEW v_gia_hien_hanh AS
SELECT g.mon_id, g.gia, p.hieu_luc_tu
FROM gia_ban g
JOIN phieu_ban_hanh_gia p ON p.id = g.phieu_ban_hanh_gia_id AND p.trang_thai = N'Đã ban hành'
WHERE p.hieu_luc_tu = (SELECT MAX(p2.hieu_luc_tu) FROM gia_ban g2
                       JOIN phieu_ban_hanh_gia p2 ON p2.id = g2.phieu_ban_hanh_gia_id AND p2.trang_thai = N'Đã ban hành'
                       WHERE g2.mon_id = g.mon_id AND p2.hieu_luc_tu <= SYSDATETIME());

-- Định mức đang có hiệu lực
CREATE VIEW v_dinh_muc_hien_hanh AS
SELECT mon_id, nguyen_lieu_id, luong_dung
FROM dinh_muc
WHERE trang_thai = N'Đã duyệt'
  AND hieu_luc_tu <= SYSDATETIME()
  AND (hieu_luc_den IS NULL OR hieu_luc_den > SYSDATETIME());

-- Tồn khả dụng (QT-KH-06, QT-KH-10)
CREATE VIEW v_ton_kha_dung AS
SELECT nl.id AS nguyen_lieu_id, nl.ton_so_sach, nl.luong_dang_giu,
       ISNULL(hh.ton_het_han, 0) AS ton_het_han,
       nl.ton_so_sach - nl.luong_dang_giu - ISNULL(hh.ton_het_han, 0) AS ton_kha_dung
FROM nguyen_lieu nl
LEFT JOIN (SELECT nguyen_lieu_id, SUM(ton_lo) AS ton_het_han
           FROM lo_hang WHERE trang_thai = N'Hết hạn'
           GROUP BY nguyen_lieu_id) hh ON hh.nguyen_lieu_id = nl.id;

-- Số phần còn bán được của món có định mức (QT-KH-06)
CREATE VIEW v_so_phan_con_ban AS
SELECT dm.mon_id,
       MIN(CASE WHEN tk.ton_kha_dung <= 0 THEN 0
                ELSE FLOOR(tk.ton_kha_dung / dm.luong_dung) END) AS so_phan_con_ban
FROM v_dinh_muc_hien_hanh dm
JOIN v_ton_kha_dung tk ON tk.nguyen_lieu_id = dm.nguyen_lieu_id
GROUP BY dm.mon_id;
```

Ví dụ ở mẫu 01, bia Hà Nội lúc 18:44:

- `ton_so_sach` = 240 tồn đầu + 120 nhập − 26 đã bán = 334
- `luong_dang_giu` = 66
- tồn khả dụng = 268, định mức 1 chai/chai
- số phần còn bán = **268**, đúng số app hiện khi gửi dòng bia của B05

Ví dụ QT-KH-06: mực sổ sách 2,1 kg, đang giữ 1,8 kg, định mức 0,3 kg/đĩa. Số phần còn bán = floor(0,3 ÷ 0,3) = **1**.

```sql
-- Danh sách bán chạy mới nhất cho app khách, app phục vụ (QT-BC-06, QT-KQ-09)
CREATE VIEW v_ban_chay_hien_hanh AS
SELECT d.*, m.ten, m.trang_thai
FROM dong_ds_ban_chay d
JOIN mon m ON m.id = d.mon_id
WHERE d.ngay_kd = (SELECT max(ngay_kd) FROM ds_ban_chay);

-- Lỗi đang ghi nhận trên trang cá nhân (QT-NV-08)
CREATE VIEW v_loi_nhan_vien AS
SELECT p.nhan_vien_id, p.ngay AS ngay_kd, 'Đi muộn' AS loai_loi, c.di_muon_phut || ' phút' AS chi_tiet
  FROM cham_cong c JOIN phan_ca p ON p.id = c.phan_ca_id WHERE c.di_muon_phut > 0
UNION ALL
SELECT p.nhan_vien_id, p.ngay, 'Về sớm', c.ve_som_phut || ' phút'
  FROM cham_cong c JOIN phan_ca p ON p.id = c.phan_ca_id WHERE c.ve_som_phut > 0
UNION ALL
SELECT p.nhan_vien_id, p.ngay, 'Quên chấm công, đã bổ sung', c.ly_do_bo_sung
  FROM cham_cong c JOIN phan_ca p ON p.id = c.phan_ca_id WHERE c.la_bo_sung = 1
UNION ALL
SELECT h.nguoi_de_nghi_id, date(h.thoi_diem_de_nghi, '-6 hours'), 'Hủy món sau chế biến', m.ten || ' × ' || h.so_luong
  FROM huy_mon h JOIN dong_order d ON d.id = h.dong_order_id JOIN mon m ON m.id = d.mon_id
 WHERE h.giai_doan = 'Sau chế biến' AND h.trang_thai = 'Đã duyệt';
```

**View thuộc tính dẫn xuất (mục 12)**

Các giá trị tính được không lưu trong bảng. Mỗi view dưới đây trả mọi cột của bảng gốc cộng các cột dẫn xuất; ứng dụng đọc view thay cho bảng khi cần các cột này.

| View | Cột dẫn xuất | Công thức |
| --- | --- | --- |
| `v_ca_lam_viec` | `qua_nua_dem` | `gio_ket_thuc <= gio_bat_dau` |
| `v_phan_ca` | `lich_ca_tuan_id` | Lịch có `tuan_bat_dau` = thứ Hai của tuần chứa `ngay` |
| `v_dang_ky_ca` | `dung_han` | `thoi_diem_gui` < 00:00 thứ Năm tuần trước |
| `v_nguoi_truc_hien_tai` | `phan_ca_id` | Ca hiệu lực của người trực trong ngày kinh doanh, ở vị trí được nhận máy |
| `v_gia_ban` | `hieu_luc_tu` | Của phiếu ban hành giá |
| `v_dong_nhap` | `so_luong_nhap`, `so_luong_kho`, `thanh_tien`, `ma_lo`, `han_su_dung` | Giao − trả lại; × hệ số; × đơn giá; lô có `dong_nhap_id` trỏ về dòng |
| `v_dong_xuat` | `gia_tri` | `so_luong × gia_von` |
| `v_dong_kiem_ke` | `chenh_lech` | `so_thuc_te − (ton_so_sach − luong_da_ra_mon)` |
| `v_dong_dieu_chinh` | `nguyen_lieu_id`, `ma_lo_hieu_luc`, `thay_doi_ton` | Từ dòng nhập, dòng xuất hoặc dòng kiểm kê gốc; `sau − trước` (xuất: `trước − sau`) |
| `v_giu_ton` | `luong_con_giu` | `luong_giu − luong_da_tra − luong_da_xuat` |
| `v_the_kho` | `gia_tri`, `ton_sau` | `so_luong × gia_von + gia_tri_dieu_chinh`; cộng dồn theo nguyên liệu |
| `v_dong_order` | `so_luong_tinh`, `tach_tu_dong_id` | `goi − tra_lai − huy`; từ `dong_order_tach` |
| `v_hoa_don` | `ban_id`, `voucher_id`, `loai_uu_dai`, `tong_cong`, `tong_phai_tra` | Bàn của order; voucher có `hoa_don_id` trỏ về; `Chương trình` / `Voucher` / `Không`; công thức ở 3.7 |
| `v_dat_ban` | `loai_ban` | Loại khu của bàn đã xếp, của khu mong muốn, hoặc `loai_ban_yeu_cau` |
| `v_dong_hoa_don` | `don_gia`, `thanh_tien` | `dong_order.gia_luc_goi`; `so_luong × don_gia` |
| `v_khoan_thanh_toan` | `tien_thua` | `tien_khach_dua − so_tien` |
| `v_dong_chot_ca` | `so_he_thong`, `chenh_lech` | Thu − hoàn + thu cọc − hoàn cọc, tiền mặt cộng tiền đầu ca; thực tế − hệ thống |
| `v_phieu_chot_ca` | `tien_mat_he_thong`, `tien_mat_thuc_te`, `chenh_lech` | Từ dòng tiền mặt của `v_dong_chot_ca` |
| `v_bao_cao_ngay` | `doanh_thu_thuan` | Công thức QT-BC-01 |
| `v_lich_su_hang` | `chinh_sach_diem_id` | Chính sách có `hieu_luc_tu` gần nhất ≤ `ky_xet` |

**Các báo cáo chính**

| Báo cáo | Cách tính trên dữ liệu | Quy tắc |
| --- | --- | --- |
| Doanh thu thuần ngày `d` (F1.7.1) | Cộng ba phần:<br>(1) Σ (`tam_tinh − tien_giam_uu_dai − tien_giam_ngoai_ct + phu_thu_phong_rieng + phu_thu_ngay_le + phi_decor`) của hóa đơn `Đã thanh toán` có `ngay_kd = d`<br>(2) trừ Σ `so_tien_hoan` của phiếu hoàn tiền `Đã duyệt` có `ngay_kd = d`<br>(3) cộng Σ `so_tien` của phiếu thu cọc `Đã chuyển doanh thu` có `ngay_kd_ghi_doanh_thu = d`<br>Phí decor tính đủ vào doanh thu ngày tiệc. Tiền cọc đã nhận trước đó không phải doanh thu | QT-BC-01 |
| Doanh thu theo phương thức | Σ `khoan_thanh_toan.so_tien` theo phương thức, trừ hoàn tiền cùng phương thức. Các cột ca, khu vực lấy qua `hoa_don.phan_ca_id` và bàn của order (`v_hoa_don.ban_id`) | QT-BC-01 |
| Món bán chạy (F1.7.2) | Từ `dong_hoa_don` của hóa đơn đã thanh toán, nhóm theo `mon_id`:<br>số lượng = Σ `so_luong`<br>doanh thu = Σ (`so_luong × dong_order.gia_luc_goi − giam_gia_phan_bo`) − Σ `dong_hoan.so_tien`<br>Món hủy và đồ uống trả lại tự nhiên không có trong `dong_hoa_don` | QT-BC-02 |
| Thẻ kho (F1.4.12) | Tồn đầu kỳ = Σ `giao_dich_kho.so_luong` có `ngay_kd` < từ ngày. Nhập, xuất bán, xuất hủy, điều chỉnh trong kỳ = Σ theo `loai`. Từng dòng in kèm `ton_sau` | QT-BC-03, YC-KH-05 |
| Tồn kho tổng hợp (F1.7.3) | Tồn cuối và giá trị theo `gia_von_binh_quan`. Thêm cột các `dong_kiem_ke` `Chờ duyệt`, hiện riêng | QT-BC-03 |
| Kiểm soát thất thoát (F1.7.4) | Hợp các nguồn sau, có người thực hiện và người duyệt:<br>`huy_mon` sau chế biến (`gia_tri_hao_hut`)<br>`phieu_xuat` loại hủy (trừ loại decor)<br>`dong_kiem_ke` có lệch<br>`de_nghi_giam_gia` đã duyệt<br>`phieu_hoan_tien`<br>`v_phieu_chot_ca.chenh_lech` | YC-BC-04 |
| Thời gian ra món (F1.7.5) | Với dòng order trừ các dòng `Đã hủy`:<br>thời gian ra = `thoi_diem_xong − COALESCE(thoi_diem_xac_nhan, thoi_diem_goi)`<br>trễ = `thoi_diem_xong > han_ra_mon`<br>Kèm số lần bị chặn từ `nhat_ky_goi_bi_chan` | QT-BC-05 |
| Bảng công tháng (F1.6.9) | Σ `gio_cong_phut`, số ca, số lần `di_muon_phut > 0`, số lần `la_bo_sung` theo nhân viên | YC-NV-03 |
| Khách hàng thân thiết (F1.8.10) | Thành viên theo hạng; điểm phát và tiêu từ `giao_dich_diem`; voucher phát và dùng, Σ `tien_giam_thuc_te`; doanh thu hóa đơn có tài khoản | YC-KQ-08 |

## 10. Dữ liệu mẫu theo kịch bản 14/11/2026

Phần này đặt số liệu của mẫu 01–06 vào các bảng, để kiểm tra thiết kế chứa đủ dữ liệu và các con số khớp nhau. Tên người là tên trong biểu mẫu mô phỏng.

### 10.1. Order B05 (mẫu 01)

`don_goi_mon`:

| so_order | ngay_kd | ban | so_khach | thoi_diem_mo | nguoi_mo | trang_thai | ly_do_dong | thoi_diem_dong |
| --- | --- | --- | ---: | --- | --- | --- | --- | --- |
| OD-20261114-031 | 2026-11-14 | B05 | 4 | 18:40 | Đặng Thu Hằng | Đã đóng | Thanh toán | 21:50 |

`dong_order`:

| # | Món | goi | tra_lai | huy | tinh | gia_luc_goi | thoi_diem_goi | han_ra_mon | bat_dau | xong | trang_thai |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- | --- | --- |
| 1 | D001 Bia Hà Nội | 24 | 3 | 0 | 21 | 18.000 | 18:44 | 18:47 | 18:44 | 18:46 | Đã phục vụ |
| 2 | D031 Khăn lạnh | 4 | 0 | 0 | 4 | 3.000 | 18:44 | 18:47 | 18:44 | 18:46 | Đã phục vụ |
| 3 | D030 Đá viên | 2 | 0 | 0 | 2 | 10.000 | 18:44 | 18:47 | 18:44 | 18:46 | Đã phục vụ |
| 4 | M041 Lẩu thái hải sản | 1 | 0 | 0 | 1 | 280.000 | 18:45 | 18:57 | 18:47 | 18:56 | Đã phục vụ |
| 5 | M021 Gà rang muối | 1 | 0 | 0 | 1 | 180.000 | 18:45 | 19:05 | 18:48 | 19:06 | Đã phục vụ (trễ 1 phút) |
| 6 | M012 Nem chua rán | 2 | 0 | 0 | 2 | 65.000 | 18:45 | 18:55 | 18:46 | 18:55 | Đã phục vụ |
| 7 | M015 Ngô chiên bơ | 1 | 0 | 0 | 1 | 50.000 | 19:55 | 20:03 | 19:57 | 20:03 | Đã phục vụ |
| 8 | M015 Ngô chiên bơ | 1 | 0 | 1 | 0 | 50.000 | 20:10 | 20:18 | 20:12 | 20:17 | Hủy sau chế biến |

`giu_ton` (trích):

| Dòng | Nguyên liệu | luong_moi_don_vi | luong_giu | da_tra | da_xuat | con_giu |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | Bia Hà Nội chai | 1 | 24 | 3 | 21 | 0 |
| 4 | Tôm sú đông lạnh | 0,1 | 0,1 | 0 | 0,1 | 0 |
| 7 | Ngô ngọt hạt đông lạnh | 0,1 | 0,1 | 0 | 0,1 | 0 |
| 8 | Ngô ngọt hạt đông lạnh | 0,1 | 0,1 | 0 | 0,1 (hao hụt) | 0 |

Nhật ký liên quan:

- `huy_mon`: dòng 8, số lượng 1, `Sau chế biến`, lý do "Khách gọi trùng, món đã làm xong". Trần Văn Nam đề nghị, Đỗ Minh Tuấn duyệt lúc 20:22, `Đã duyệt`.
- `tra_lai_do_uong`: dòng 1, 3 chai, 21:44, Trần Văn Nam.
- `nhat_ky_goi_bi_chan`: 20:38, OD-20261114-031, M034, gọi 1, còn 0, nguồn `Phục vụ`.
- `nhat_ky_trang_thai_mon`: M034 `Đang bán` → `Tạm ngưng`, nguyên nhân `Hết tồn`, lúc 20:31.
- `nhat_ky_het_ton`: mực ống tươi, hết lúc 20:31.

### 10.2. Hóa đơn B05 (mẫu 03)

`hoa_don`:

| Cột | Giá trị |
| --- | --- |
| `so_hoa_don` | HD-20261114-0047 |
| `don_goi_mon` / `thu_tu_tach` | OD-20261114-031 / 1 |
| `trang_thai` | Đã thanh toán |
| `tam_tinh` | 1.050.000 |
| `chuong_trinh_giam_gia` (`v_hoa_don.loai_uu_dai`) | KM-11 (Chương trình) |
| `tien_giam_uu_dai` | 32.000 (5% × 640.000 tiền món ăn) |
| `tien_giam_ngoai_ct`, `phu_thu_*`, `phi_decor`, `tru_coc` | 0 |
| `tong_cong` = `tong_phai_tra` | 1.018.000 |
| `tai_khoan_khach` / `diem_cong` | trống / 0. Nếu có gắn tài khoản thì được 101 điểm |
| `nguoi_lap_id` / `phuc_vu_id` | Lê Thị Hoa / Trần Văn Nam |
| `thoi_diem_thanh_toan` | 21:50 ngày 14/11 |

`dong_hoa_don`. Giảm giá KM-11 chia theo tỷ lệ cho 4 dòng món ăn: 14.000 + 9.000 + 6.500 + 2.500 = 32.000.

| Dòng order | so_luong | don_gia | thanh_tien | thuoc_dien_giam | giam_gia_phan_bo |
| ---: | ---: | ---: | ---: | --- | ---: |
| 4 Lẩu thái | 1 | 280.000 | 280.000 | Có | 14.000 |
| 5 Gà rang muối | 1 | 180.000 | 180.000 | Có | 9.000 |
| 6 Nem chua rán | 2 | 65.000 | 130.000 | Có | 6.500 |
| 7 Ngô chiên bơ | 1 | 50.000 | 50.000 | Có | 2.500 |
| 1 Bia Hà Nội | 21 | 18.000 | 378.000 | Không | 0 |
| 2 Khăn lạnh | 4 | 3.000 | 12.000 | Không | 0 |
| 3 Đá viên | 2 | 10.000 | 20.000 | Không | 0 |
| **Cộng** | | | **1.050.000** | | **32.000** |

Dòng 8 không có trong `dong_hoa_don` vì `so_luong_tinh = 0`.

Nếu khách xin tách hóa đơn như ví dụ QT-HD-10:

- Hóa đơn 1 (lẩu thái, gà): 460.000 − 23.000 = 437.000.
- Hóa đơn 2 (nem, ngô, đồ uống): 590.000 − 9.000 = 581.000.
- Hai hóa đơn cộng lại 1.018.000, bằng hóa đơn không tách.

`khoan_thanh_toan`:

| Phương thức | so_tien | tien_khach_dua | tien_thua | ma_giao_dich |
| --- | ---: | ---: | ---: | --- |
| Tiền mặt | 500.000 | 500.000 | 0 | |
| Chuyển khoản | 518.000 | | | FT26318-0047 |
| **Cộng** | **1.018.000** | | | |

`giao_dich_kho` sinh ra (trích):

| Thời điểm | Nguyên liệu | Lô | Loại | so_luong | Nguồn |
| --- | --- | --- | --- | ---: | --- |
| 20:22 | Ngô ngọt hạt | NGO-261030 | Xuất hao hụt | −0,1 | `huy_mon` dòng 8 |
| 21:50 | Bia Hà Nội chai | BHN-260926 (hạn 20/03/2027, cũ hơn lô mới nhập) | Xuất bán | −21 | `dong_hoa_don` dòng bia |
| 21:50 | Ngô ngọt hạt | NGO-261030 | Xuất bán | −0,1 | `dong_hoa_don` dòng 7 |
| 21:50 | Tôm sú đông lạnh | lô hạn gần nhất còn tồn | Xuất bán | −0,1 | `dong_hoa_don` dòng 4 |

### 10.3. Kiểm kê cuối ngày (mẫu 02)

`dong_kiem_ke` (trích):

| Nguyên liệu | ton_so_sach | luong_da_ra_mon | so_thuc_te | chenh_lech | gia_tri | vuot_nguong | nguoi_dem | nguoi_duyet | trang_thai |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- | --- |
| Bia Hà Nội chai | 174 | 0 | 172 | −2 | −24.444 | Không (1,1%) | Ngô Thị Lan | Đỗ Minh Tuấn | Đã duyệt |
| Tôm sú đông lạnh | 1,4 | 0 | 0,8 | −0,6 | −228.000 | Có (43%) | Đỗ Minh Tuấn | Chủ quán | Chờ duyệt |

Dòng tôm sú do chính quản lý ca B đếm và vượt ngưỡng, nên cả hai lý do đều dẫn về chủ quán duyệt.

`phieu_dieu_chinh` ĐC-20261114-01, loại `Kiểm kê`, lý do "Vỡ 2 chai khi bê két lúc 21:10", Đỗ Minh Tuấn duyệt. Một `dong_dieu_chinh`: bia Hà Nội, lô BHN-260926, `so_luong_truoc` 174, `so_luong_sau` 172, `thay_doi_ton` −2.

### 10.4. Chốt ca B và báo cáo ngày (mẫu 03, 05)

`phieu_chot_ca`: Lê Thị Hoa, ca B, tiền đầu ca 2.000.000, 48 hóa đơn. Tiền mặt hệ thống 19.700.000, thực tế 19.680.000, chênh lệch −20.000, chốt lúc 00:40 ngày 15/11, Đỗ Minh Tuấn nhận. `da_bao_chu_quan` = 0 vì 20.000 < 50.000.

`dong_chot_ca` (`so_he_thong`, `chenh_lech` đọc qua `v_dong_chot_ca`):

| Phương thức | thu_hoa_don | hoan_tien | thu_coc | hoan_coc | so_he_thong | so_thuc_te | chenh_lech |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Tiền mặt | 17.850.000 | 150.000 | 0 | 0 | 19.700.000 (gồm 2.000.000 đầu ca) | 19.680.000 | −20.000 |
| Chuyển khoản | 21.400.000 | 0 | 0 | 0 | 21.400.000 | 21.400.000 | 0 |
| Thẻ | 1.900.000 | 0 | 0 | 0 | 1.900.000 | 1.900.000 | 0 |

`bao_cao_ngay` 2026-11-14, `Đã chốt` lúc 00:55 bởi Đỗ Minh Tuấn:

- 62 hóa đơn, 218 lượt khách
- tạm tính 49.060.000, giảm giá 1.240.000, phụ thu 980.000
- hoàn tiền 150.000, phí decor và cọc bị giữ 0
- doanh thu thuần **48.650.000**

`bao_cao_ngay_pttt`: tiền mặt 19.200.000, chuyển khoản 26.950.000, thẻ 2.500.000; cộng 48.650.000.

Seed ghi đủ 62 hóa đơn của ngày, nên các số trên tính lại được từ chứng từ (`v_doanh_thu_ngay`, `khoan_thanh_toan`, `giao_dich_kho`). Biểu mẫu chỉ cho chi tiết bàn B05 và phiếu hoàn bàn S07; bàn, giờ, khách và món của 61 hóa đơn còn lại là *(giả định)*, chia sao cho khớp số tổng. Ca thử `run_kich_ban_tests.py` ở phụ lục kiểm toán đối chiếu từng số với mẫu 01, 02, 03, 05.

Hai cách tính đều cho cùng một con số doanh thu thuần:

- Theo phương thức: tiền mặt 1.500.000 (ca A) + 17.850.000 (ca B) − 150.000 = 19.200.000; chuyển khoản 5.550.000 + 21.400.000 = 26.950.000; thẻ 600.000 + 1.900.000 = 2.500.000.
- Theo chỉ tiêu: 49.060.000 − 1.240.000 + 980.000 − 150.000 = 48.650.000.

### 10.5. Phòng VIP P02 (mẫu 06)

| Bảng | Dữ liệu |
| --- | --- |
| `dat_ban` | DP-20261110-07, `Đặt trước`, kênh `Điện thoại`, loại bàn `VIP`, 12 khách, giờ hẹn 19:00 ngày 15/11, bàn P02. Vũ Thị Ngân tiếp nhận, Bùi Thanh Sơn xác nhận. `chan_tu` 17:30 ngày 15/11, `chan_den` 21:00 ngày 15/11 |
| `yeu_cau_decor` | YCD-20261110-07, gói Sinh nhật. `gio_phai_xong` 18:30, `gio_bat_dau_chuan_bi` 17:30. Phí 900.000, cọc 450.000. `han_coc` = min(14:20 ngày 11/11, 17:30 ngày 15/11) = 14:20 ngày 11/11. Trạng thái cuối `Hoàn tất` |
| `yc_decor_phu_kien` | Bóng số "30" cỡ lớn, 1 cái, 100.000, `Không cần duyệt` |
| `lich_su_doi_decor` | 12/11 10:15, đổi màu hồng → xanh dương và trắng, phí 900.000 → 900.000, Bùi Thanh Sơn |
| `phieu_thu_coc` | TC-20261110-01, 450.000, chuyển khoản, 15:05 ngày 10/11, Vũ Thị Ngân. `Đang giữ`, sau đó `Đã trừ vào hóa đơn` HD-20261115-0052 |
| `viec_decor`, `hang_muc_decor` | Hệ thống tạo lúc đủ cọc (15:05 ngày 10/11): 4 hạng mục từ mẫu gói Sinh nhật và 1 hạng mục bóng số từ phụ kiện; ngày 12/11 sửa hạng mục bóng theo màu mới. Bắt đầu 17:30, 5 hạng mục, hoàn tất 18:22, 2 ảnh, Đỗ Minh Tuấn xác nhận. Giao cho Nguyễn Thị Mai và Phạm Thu Trang |
| `phieu_xuat` | XD-20261115-01, `Xuất vật tư decor`: 30 bóng xanh dương, 20 bóng trắng, 1 bóng số "30", 6 nến bàn, 1 cuộn băng dính |
| `hoa_don` | HD-20261115-0052: tạm tính 4.200.000, KM-11 giảm 130.000, phụ thu phòng riêng 407.000, phí decor 900.000, `tong_cong` 5.377.000, `tru_coc` 450.000, `tong_phai_tra` 4.927.000. Nếu có gắn tài khoản: floor((4.927.000 − 900.000 + 450.000) ÷ 10.000) = 447 điểm |

### 10.6. Tài khoản và người trực máy (QT-NV-07)

- 13 tài khoản cá nhân, mỗi nhân viên có tên trong biểu mẫu một tài khoản.
- 6 tài khoản máy, mỗi máy gắn thiết bị của mình: máy thu ngân, máy phục vụ (ba máy tính bảng: tầng 1, sân, tầng 2, mỗi máy một lượt trực riêng), máy bếp, máy quầy bar, máy kho, máy chấm công.
- Lượt trực ngày 14/11 trên hai máy POS cùng tài khoản máy thu ngân *(giả định cách giao máy, biểu mẫu không ghi)*: máy 1 là Vũ Thị Ngân 10:00–16:00, rồi Đặng Thu Hằng từ 16:00, trong lượt này xếp B05 lúc 18:40; máy 2 là Lê Thị Hoa từ 16:00, trong lượt này lập các hóa đơn ca B và chốt ca lúc 00:40. Ca B thu tiền suốt buổi tối trong khi người phụ trách bàn vẫn xếp bàn, nên mỗi người một máy.
- Một đặt bàn online của khách không có tài khoản, theo ví dụ QT-KQ-07: sân 6 người ngày 21/11, xếp bàn S04.
- Một yêu cầu phòng VIP từ web kèm gói Sinh nhật, 10 khách ngày 22/11, đang `Chờ xác nhận` *(giả định)*.
- Một đề xuất thời gian chuẩn của bếp trưởng: Gà rang muối 20 → 22 phút, `Chờ duyệt` *(số lần trễ là giả định)*.
- Phương thức chuyển khoản có tài khoản nhận để sinh QR *(giả định)*. Các dòng nhập sáng 14/11 có bếp trưởng (14:05) và pha chế (16:10) xác nhận đã nhận hàng khi vào ca *(giả định)*.
- Chưa có danh sách bán chạy, vì seed mới có 1 ngày đã chốt, chưa đủ 7 ngày (QT-BC-06). `order_ban_ghep` và `dong_order_tach` cũng trống, vì kịch bản không có lượt ghép bàn, tách bàn.
- Để mọi chức năng khác có dữ liệu thử, seed thêm *(toàn bộ là giả định)*: một phiếu đăng ký ca, một lần điều chuyển trong ca, một phiếu đề nghị nhập theo ghi chú mẫu 05, một ghi chú báo cáo, một đặt phòng P03 hủy sớm được hoàn cọc, một đợt phát voucher, một kỳ xét hạng và một mã SMS của khách mẫu.
- Sáng 15/11 nhập thêm 4 kg ngô *(giả định)*, vì cuối ngày 14/11 còn 0,8 kg mà tiệc P02 cần 1,0 kg.

## 11. Vấn đề đã chốt theo phương án của bản thiết kế

Schema, dữ liệu mẫu và backend đều làm theo cột "Phương án trong bản này". Muốn đổi phương án nào thì sửa `db/schema.sql` và ca thử tương ứng. Các điểm nảy sinh khi viết backend ghi ở [thiết kế backend](thiet-ke-backend.md) mục 14.

| # | Vấn đề | Phương án trong bản này | Ảnh hưởng |
| ---: | --- | --- | --- |
| ~~1~~ | NFR-07 ghi tham số đặt trong một tệp cấu hình, nhưng BFD có form F1.0.6 để sửa tham số | **Đã xong:** lưu trong bảng `tham_so`, sửa câu chữ NFR-07, thêm trigger quyền sửa và nhật ký (3.1) | README §10 |
| 2 | Bàn chuyển `Đã đặt` từ lúc nào. Tài liệu vừa cho xếp khách vãng lai (kèm cảnh báo) vào bàn có đặt trong 60 phút tới, vừa nói phòng P02 `Đã đặt` "cho tối 15/11" | `ban.trang_thai` là trạng thái **hiện tại**, còn lịch đặt nằm ở `dat_ban`. Bàn chuyển `Đã đặt` từ giờ bắt đầu chuẩn bị decor (phòng VIP) hoặc giờ hẹn − 15 phút (bàn thường) | QT-BG-02, mẫu 06 |
| 3 | Giờ chạy xử lý cận hạn và hết hạn. BFD ghi "đầu ngày kinh doanh" (06:00), mẫu 02 ghi danh sách lập lúc 07:15 và lô "tự khóa từ 07:15" | Chạy lúc 06:00 và hiện danh sách khi thủ kho vào ca. Nếu giữ 06:00 thì cần sửa mẫu 02 thành "từ 06:00" | Mẫu 02 |
| 4 | Thời gian chuẩn bị của gói decor. Sinh nhật 60 phút (mẫu 06). Gói Cơ bản suy ra 60 phút từ ví dụ QT-BG-11 (xong 18:30, chuẩn bị từ 17:30). Gói Sự kiện chưa có số liệu | Cột `thoi_gian_chuan_bi_phut` bắt buộc nhập. Cần chủ quán xác nhận và cho số của gói Sự kiện | QT-BG-10, 11 |
| 5 | Phụ thu phòng riêng và phụ thu ngày lễ cùng áp (P02 ngày 02/09) thì cộng trên cùng một nền hay tính lũy kế | Cả hai tính trên số tiền sau giảm, rồi cộng lại *(giả định)* | QT-HD-03 |
| 6 | Xóa tài khoản khách | Ẩn danh dòng tài khoản, thêm trạng thái `Đã xóa`, bỏ liên kết hóa đơn (3.8) | QT-KQ-01, NFR-10 |
| 7 | "Lượng đã ra món" khi kiểm kê tính từ trạng thái dòng nào | `Đang làm`, `Đã xong`, `Đã phục vụ` | QT-KH-04 |
| 8 | Gộp bàn khi order nguồn đã có đề nghị giảm giá đang chờ | Hủy đề nghị, thu ngân đề nghị lại trên order gộp | QT-BG-05, QT-HD-02 |
| 9 | Một số tiền tố số chứng từ chưa có trong tài liệu (`DB-`, `XH-`, `TNCC-`, `HCO-`, `KK-`, `CC-`, `DNN-`, `BHG-`, `DPV-`) | Đề xuất ở mục 1.5. `HCO-` tránh trùng `HC-` | Biểu mẫu |
| 10 | Lưu cache tồn kho hay chỉ tính từ sổ cái | Lưu cache trong cùng giao dịch, kèm đối chiếu hằng đêm (6.4) | NFR-06 |
| 11 | Định mức có cần theo hiệu lực thời gian không | Có, để giá vốn quá khứ không đổi khi sửa định mức | QT-TD-02 |
| 12 | Quản lý ca kiêm thu ngân tự đề nghị giảm giá | CHECK chặn tự duyệt, đề nghị phải chuyển chủ quán | README §7 câu hỏi xác minh |
| 13 | Phiếu điều chỉnh sửa chứng từ kho (F1.4.15) có cần duyệt không. BFD chỉ ghi người dùng là thủ kho | Không bắt duyệt; cột `nguoi_duyet_id` để trống được với loại sửa chứng từ | F1.4.15, QT-KH-01 |
| 14 | Sửa đơn giá nhập khi một phần lô đã bán: giá vốn của phần đã bán có tính lại không | Không tính lại; phần chênh dồn vào giá vốn của hàng đang tồn | QT-KH-01, báo cáo giá vốn |
| 15 | "Gửi đăng ký ca trước thứ Năm": hạn là 00:00 hay hết ngày thứ Năm, và gửi muộn có bị chặn không | Hạn 00:00 thứ Năm của tuần trước; gửi muộn vẫn nhận nhưng gắn cờ `v_dang_ky_ca.dung_han = 0` | F1.6.10 |
| 16 | Mô hình tài khoản máy và người trực (QT-NV-07), đặt bàn không cần tài khoản, mật khẩu thành viên (QT-KQ-01, 07), món bán chạy (QT-BC-06, QT-KQ-09) mới có trên nhánh `docs/giao-dien-he-thong`, chưa vào `main` | Thiết kế đã theo mô hình mới. Nếu nhóm không chốt các quy tắc này thì phải bỏ các bảng `thiet_bi`, `vi_tri_nhan_may`, `luot_truc_may`, `ma_xac_nhan_sms`, `ds_ban_chay`, `dong_ds_ban_chay` | README §5, NV04, NV05 |
| 17 | Ca B có hai thu ngân (phụ trách bàn, thanh toán) dùng chung một máy thu ngân rồi đổi người trực, hay mỗi người một máy. Ví dụ QT-NV-07 cho thấy dùng chung | Cho phép cả hai: lượt trực gắn với thiết bị, nên một máy dùng chung thì đổi người trực; hai máy thì là hai thiết bị cùng tài khoản máy thu ngân, mỗi thiết bị một người trực | QT-NV-07, QT-BG-01 |
| 18 | Mã xác nhận SMS lưu trong cơ sở dữ liệu hay giao hẳn cho dịch vụ SMS | Lưu bảng `ma_xac_nhan_sms` (mã đã băm, hạn, số lần thử), vì hủy đặt bàn cần gắn mã với đúng đặt bàn | QT-KQ-01, 07 |
| 19 | Yêu cầu phòng VIP gửi từ web kèm gói decor: thời gian đặt trước tối thiểu của gói tính từ lúc khách gửi hay lúc quản lý ca xác nhận | Tính từ lúc khách gửi, để khách không bị từ chối vì nhân viên xác nhận chậm. Quản lý ca vẫn từ chối được nếu không kịp chuẩn bị | QT-BG-10, QT-KQ-07, F1.8.4 |
| 20 | Cột phân loại kiểu con (`giao_dich_kho.loai`, `phieu_xuat.loai`, `phieu_dieu_chinh.loai`) có cột nguồn không UQ kéo theo đúng một loại. Xét chặt phụ thuộc trên cột có NULL thì là vi phạm BCNF hình thức | Giữ cột loại, CHECK theo kiểu con (mục 12.3), giống cách báo cáo kiểm toán xếp loại | Nếu nhóm muốn BCNF chặt: tách mỗi kiểu con thành bảng riêng; thẻ kho và báo cáo thất thoát phải hợp nhiều bảng (NFR-06) |
| ~~21~~ | `dong_kiem_ke.ton_so_sach` chưa có trigger buộc bằng tổng sổ cái tại thời điểm đếm | **Đã xong:** seed ghi đủ chứng từ ngày 14/11 (sổ cái lúc đếm là 174 chai bia như mẫu 02), hai trigger kiểm ảnh chụp đã bật (6.3) | KT-39, KT-59 của báo cáo kiểm toán |
| ~~22~~ | Bốn bảng ghi lặp giờ, người hoặc khóa ngoại của chứng từ gốc: `khoan_thanh_toan`, `phieu_thu_coc`, `giu_ton`, `giao_dich_kho` | **Đã xong với ba bảng đầu** (30/12/2026): bỏ năm cột, lấy qua chứng từ gốc (12.2). `giao_dich_kho` giữ `thoi_diem`, `nhan_vien_id`: đây là ngoại lệ có chủ ý của sổ cái (12.3) | Mục 12, `db/schema.sql`, `db/seed.sql`, `backend/app/chung/bo_sung_csdl.py` |
| ~~23~~ | `phieu_xuat` của phiếu trả nhà cung cấp ghi cả `phieu_nhap_id` và `nha_cung_cap_id`, trong khi `phieu_nhap_id → nha_cung_cap_id` | **Đã xong** (30/12/2026): phiếu trả chỉ ghi một trong hai (12.2) | Mục 12, F1.4.5, `phieu_xuat` |

**Đối chiếu checklist mục 3.2:**

- Có 23 quan hệ n–n có thuộc tính: TV1 có 10, TV2 có 12 (mục 4).
- Mọi thực thể ở README §8.5 đều có bảng tương ứng, có ghi chú khi gộp (mục 2.1).
- Các thực thể nhiều trạng thái có cột trạng thái với tập giá trị cố định (mục 5), dùng được để vẽ sơ đồ trạng thái.

**Tình trạng (17/12/2026):**

1. Các vấn đề ở bảng trên đã chốt theo phương án của bản này (vấn đề 1 và 21 xong từ trước). Vấn đề 16: phần của nhánh `docs/giao-dien-he-thong` đã vào `main`.
2. ERD: sơ đồ tổng quát ở mục 2.2, chi tiết từng nhóm ở mục 2.3.
3. Khảo sát (README §8.5) đã trỏ sang tài liệu này.
4. Backend đã viết xong cho cả 78 form, mở kết nối bằng `db/ket-noi.sql`; xem [backend/README.md](../../backend/README.md) và [thiết kế backend](thiet-ke-backend.md).

Script tạo bảng, view, trigger và dữ liệu mẫu đã xong ở `db/schema.sql`, `db/seed.sql` (mục 1.7); ca thử ở `docs/kiem-tra/phu-luc-kiem-toan-csdl/`.

## 12. Chuẩn hóa BCNF

### 12.1. Tiêu chí

Một bảng đạt BCNF khi với mọi phụ thuộc hàm không tầm thường X → Y trong bảng, X là siêu khóa. Mỗi bảng được rà theo ba dạng phụ thuộc hay gặp:

1. **Cột tính từ cột khác trong cùng dòng**, ví dụ `thanh_tien = so_luong × don_gia`: {`so_luong`, `don_gia`} → `thanh_tien` mà {`so_luong`, `don_gia`} không là khóa.
2. **Khóa ngoại kéo theo thuộc tính của dòng được tham chiếu**, ví dụ `dong_xuat` vừa có `lo_hang_id` vừa có `nguyen_lieu_id`: `lo_hang_id → nguyen_lieu_id`.
3. **Cột suy ra từ một cột không phải khóa**, ví dụ `phan_ca.ngay` → lịch ca tuần.

Khóa ngoại chỉ trỏ tới cột UNIQUE thì không phải vi phạm: cột UNIQUE là khóa ứng viên. Ràng buộc liên bảng (giá trị ở bảng này phải khớp bảng khác) không thuộc phạm vi BCNF; chúng được giữ bằng trigger (mục 6.3).

### 12.2. Các vi phạm đã sửa

| Bảng | Phụ thuộc vi phạm | Cách sửa |
| --- | --- | --- |
| 12 bảng có cột tính: `dong_nhap`, `dong_xuat`, `dong_kiem_ke`, `giu_ton`, `giao_dich_kho`, `dong_order`, `hoa_don`, `dong_hoa_don`, `khoan_thanh_toan`, `phieu_chot_ca`, `dong_chot_ca`, `bao_cao_ngay`, cùng `phieu_dang_ky_ca`, `ca_lam_viec`, `dong_dieu_chinh` | Cột tính → từ cột khác trong dòng (`so_luong_tinh`, `luong_con_giu`, `chenh_lech`, `tong_cong`, `tong_phai_tra`, `thanh_tien`, `tien_thua`, `doanh_thu_thuan`, `dung_han`, `qua_nua_dem`, `thay_doi_ton`…) | Bỏ cột, tính trong view `v_<tên bảng>` (mục 9). CHECK viết lại bằng biểu thức trên cột gốc |
| `dong_hoa_don` | `dong_order_id → don_gia` (đơn giá bằng giá lúc gọi, QT-TD-01) | Bỏ `don_gia`; `v_dong_hoa_don` lấy `dong_order.gia_luc_goi` |
| `hoa_don` | `don_goi_mon_id → ban_id`; `voucher_id → tai_khoan_khach_id` | Bỏ `ban_id` (lấy từ order) và `voucher_id` (liên kết một chiều ở `voucher.hoa_don_id`, UQ) |
| `gia_ban` | `phieu_ban_hanh_gia_id → hieu_luc_tu` | Bỏ `hieu_luc_tu` ở dòng giá; UQ (`phieu_ban_hanh_gia_id`, `mon_id`); `phieu_ban_hanh_gia.hieu_luc_tu` UQ |
| `phan_ca` | `ngay → lich_ca_tuan_id` | Bỏ `lich_ca_tuan_id`; trigger kiểm tra lịch tuần đã lập; `v_phan_ca` nối lại |
| `luot_truc_may` | `phan_ca_id → nhan_vien_id` | Thay `phan_ca_id`, `danh_sach_dong_quan_id` bằng `can_cu`; trigger kiểm tra căn cứ |
| `phieu_doi_ca` | `phan_ca_nhan_id → nguoi_nhan_id` | Hai cột loại trừ nhau: đổi qua lại ghi ca của người nhận, nhận không đổi lại ghi người nhận |
| `tai_khoan` | `loai_may → vai_tro_id, phut_tu_khoa` | `loai_may` UQ (mỗi loại máy một tài khoản), thành khóa ứng viên |
| `lo_hang`, `dong_xuat`, `dong_kiem_ke`, `giao_dich_kho` | `lo_hang_id → nguyen_lieu_id` | Lô dùng khóa tự nhiên (`nguyen_lieu_id`, `ma_lo`); các bảng tham chiếu lô bằng khóa ngoại kép thay cho `lo_hang_id` |
| `lo_hang` | `dong_nhap_id → nguyen_lieu_id, so_luong_nhap` | `dong_nhap_id` UQ (mỗi dòng nhập một lô), thành khóa ứng viên |
| `dong_nhap` | Lặp mã lô, hạn sử dụng của `lo_hang` | Bỏ `ma_lo`, `han_su_dung`, `ngay_san_xuat` ở dòng nhập |
| `dong_dieu_chinh` | `dong_nhap_id → nguyen_lieu_id`, `dong_xuat_id → nguyen_lieu_id, lô` | Bỏ `nguyen_lieu_id`, `lo_hang_id`; lấy từ chứng từ gốc. Chỉ giữ `ma_lo` cho dòng điều chỉnh kiểm kê khi dòng kiểm kê đếm cả nguyên liệu |
| `giao_dich_kho` | `dong_nhap_id`, `dong_xuat_id`, `dong_dieu_chinh_id` → `nguyen_lieu_id`, lô | Ba cột UQ: mỗi dòng nguồn sinh đúng một giao dịch (dòng điều chỉnh sửa số lượng hoặc đơn giá, không cả hai), nên là khóa ứng viên |
| `giao_dich_diem` | `hoa_don_id`, `phieu_hoan_tien_id`, `voucher_id` → `tai_khoan_khach_id` | Ba cột UQ: mỗi chứng từ một dòng sổ điểm |
| `dong_order` | `tach_tu_dong_id → mon_id, gia_luc_goi, thoi_diem_goi` | Tách thành bảng `dong_order_tach` (`dong_order_id` PK, `tach_tu_dong_id`) |
| `voucher` | `dot_phat_voucher_id → mau_voucher_id` | Bỏ `dot_phat_voucher_id`; đợt ghi ở `dong_dot_phat.voucher_id` (UQ) |
| `lich_su_hang` | `ky_xet → chinh_sach_diem_id` | Bỏ `chinh_sach_diem_id`; `v_lich_su_hang` tìm chính sách theo `ky_xet` |
| `dat_ban` | `ban_id → loai_ban`, `khu_vuc_mong_muon_id → loai_ban` (loại bàn là `loai_xep` của khu) | Đổi `loai_ban` thành `loai_ban_yeu_cau`, chỉ ghi khi chưa có bàn và chưa có khu (CK). `v_dat_ban.loai_ban` = loại khu của bàn, của khu mong muốn, hoặc loại yêu cầu. Trigger giữ "bàn xếp cùng loại với khu", "không đổi loại khi xếp, đổi bàn", "gói decor chỉ cho VIP" |
| `hoa_don` | `chuong_trinh_giam_gia_id → loai_uu_dai` (có chương trình thì luôn là `Chương trình`) | Bỏ `loai_uu_dai`; `v_hoa_don.loai_uu_dai` suy từ chương trình và voucher gắn vào. Trigger thay CHECK cũ: voucher không gắn cùng chương trình, giảm ngoài chương trình; tài khoản khách của hóa đơn phải là chủ voucher (giữ phụ thuộc `voucher → khách` đã tách khỏi `hoa_don`) |
| `dong_chot_ca` | {`thu_hoa_don`, `hoan_tien`, `thu_coc`, `hoan_coc`} → `so_he_thong` (dòng không phải tiền mặt) | Bỏ `so_he_thong`; `v_dong_chot_ca` tính, tiền mặt cộng `phieu_chot_ca.tien_dau_ca` |
| `phieu_chot_ca` | Lặp `so_he_thong`, `so_thuc_te` của dòng tiền mặt (`tien_mat_he_thong`, `tien_mat_thuc_te`) | Bỏ hai cột; `v_phieu_chot_ca` đọc từ dòng tiền mặt. CHECK "lệch thì có lý do" thành trigger trên `dong_chot_ca`, `phieu_chot_ca` |
| `phieu_hoan_coc` | ∅ → `du_dieu_kien_hoan` (CK `= 1`, cột hằng) | Bỏ cột; trigger `trg_hoan_coc_them` kiểm mốc `GIO_HUY_HOAN_COC` lúc lập phiếu |
| `phieu_hoan_tien` (S10) | `phan_ca_id → nguoi_chi_id` (người chi luôn là chủ của ca chi tiền); {`trang_thai`, `thoi_diem_chi`} → `cho_chi` | Bỏ hai cột; chưa chi là `Đã duyệt` mà `thoi_diem_chi` trống. Phiếu duyệt trước S10 được điền giờ chi bằng giờ duyệt, vì khi đó duyệt là chi luôn |
| `phieu_doi_ca` (S10) | `quan_ly_xep_id → nguoi_duyet_id` (người xếp người thay cũng là người duyệt) | Thay bằng cờ `xep_thay` |
| `khoan_thanh_toan` (30/12/2026) | `hoa_don_id → thoi_diem, thu_ngan_id` (hóa đơn có thể có nhiều khoản, đều thu trong một lần thanh toán) | Bỏ hai cột; giờ thu là `hoa_don.thoi_diem_thanh_toan`, thu ngân là chủ của `hoa_don.phan_ca_id` |
| `phieu_thu_coc` (30/12/2026) | `phan_ca_id → thu_ngan_id`; `hoa_don_id → yeu_cau_decor_id` (đổi gói sau khi cọc thì có phiếu thu bù, một hóa đơn trừ nhiều phiếu) | Bỏ `thu_ngan_id`, lấy chủ của ca. Bỏ `hoa_don_id`, tìm hóa đơn chưa hủy theo `yeu_cau_decor_id` |
| `giu_ton` (30/12/2026) | `dong_order_id → thoi_diem_giu` (một phần của khóa) | Bỏ cột; giờ giữ là `dong_order.thoi_diem_goi` |
| `phieu_xuat` (30/12/2026) | `phieu_nhap_id → nha_cung_cap_id` ở phiếu trả có phiếu nhập gốc (một phiếu nhập trả được nhiều lần) | Phiếu trả ghi phiếu nhập gốc hoặc nhà cung cấp, CK không cho ghi cả hai. Có phiếu nhập gốc thì đọc nhà cung cấp qua phiếu nhập; API trả về như cũ |

Khi nâng cấp CSDL đang có, `bo_sung_csdl.nang_cap` đối chiếu từng dòng của bốn bảng này với chứng từ gốc trước khi bỏ dữ liệu ghi lặp; có dòng lệch thì dừng và giữ nguyên CSDL.

Số liệu kịch bản không đổi sau khi sửa: hóa đơn B05 vẫn 1.050.000 − 32.000 = 1.018.000, hóa đơn P02 4.927.000, doanh thu thuần 14/11 48.650.000, chênh lệch chốt ca B −20.000; tồn kho, thẻ kho, giá vốn, món bán chạy trùng khớp với bản trước.

### 12.3. Các cột giữ lại và lý do không vi phạm

| Nhóm | Ví dụ | Vì sao vẫn đạt BCNF |
| --- | --- | --- |
| Cột cache | `nguyen_lieu.ton_so_sach`, `lo_hang.ton_lo`, `hoa_don.tam_tinh`, `tai_khoan_khach.diem_hien_co`, `phieu_nhap.tong_tien` | Phụ thuộc vào khóa của chính bảng (tính từ dòng ở bảng khác). Đây là dư thừa giữa các bảng, giữ vì yêu cầu tốc độ (NFR-06, mục 6.4) và do trigger cập nhật trong cùng giao dịch |
| Giá trị chụp lúc ghi | `dong_order.gia_luc_goi`, `voucher.loai_giam…`, `dong_nhap.he_so_quy_doi`, `dong_kiem_ke.ton_so_sach`, `gia_tri_chenh_lech`, `de_xuat_thoi_gian_chuan.phut_hien_tai`, `yc_decor_phu_kien.gia_luc_dat`, `dong_ds_ban_chay.loai_nhom` | Nguồn có thể đổi sau đó (giá, mẫu voucher, quy đổi, định mức), nên giá trị lưu là sự kiện tại thời điểm ghi, không phải hàm của khóa ngoại |
| Ngày kinh doanh | `ngay_kd` của chứng từ | Ghi theo mốc `MOC_NGAY_KD` lúc phát sinh; mốc là tham số đổi được, nên `thoi_diem → ngay_kd` không phải phụ thuộc cố định |
| Giá trị theo tham số | `de_nghi_giam_gia.cap_duyet`, `dong_kiem_ke.vuot_nguong`, `yeu_cau_decor.tien_coc`, `gio_phai_xong`, `cham_cong.di_muon_phut` | Tính theo ngưỡng trong `tham_so` hoặc giờ ca lúc ghi; ngưỡng đổi thì bản ghi cũ giữ kết quả đã duyệt |
| Cột phân loại (kiểu con) | `giao_dich_kho.loai`, `phieu_xuat.loai`, `phieu_dieu_chinh.loai`, `giao_dich_diem.loai`, `tai_khoan.loai` | Loại không suy được từ các cột còn lại của dòng: cùng một mẫu cột nguồn ứng với nhiều loại (dòng xuất → `Xuất hủy`, `Trả NCC`, `Xuất decor`; dòng điều chỉnh → `Điều chỉnh`, `Điều chỉnh giá`; phiếu xuất không có nhà cung cấp, việc decor → ba loại hủy). CHECK chỉ buộc cột nguồn của kiểu con có hoặc trống theo loại. `tai_khoan.loai` suy được từ `nhan_vien_id`, `loai_may`, nhưng hai cột này đều UQ nên là khóa ứng viên. Khác với `hoa_don.loai_uu_dai` cũ: cột đó suy được hoàn toàn từ chương trình và voucher, vế trái không là khóa, nên đã bỏ. Xem thêm ghi chú dưới bảng |
| Thứ hạng chụp lúc lập | `dong_ds_ban_chay.thu_hang`, `hang_trong_nhom` | `thu_hang` là hạng trong danh sách hiển thị của loại nhóm (UQ cùng `ngay_kd`, `loai_nhom`, nên là khóa ứng viên). `hang_trong_nhom` là hạng trong nhóm thực đơn, tính trên mọi món của nhóm kể cả món không vào danh sách, nên không suy được từ các dòng của bảng |
| Giờ, người ghi sổ của sổ cái (ngoại lệ) | `giao_dich_kho.thoi_diem`, `nhan_vien_id` | Dòng xuất bán, xuất hao hụt, hoàn nhập đang ghi trùng giờ, người của chứng từ gốc, nên xét chặt thì `dong_hoa_don_id`, `huy_mon_id`, `dong_hoan_id → thoi_diem, nhan_vien_id` **là vi phạm BCNF**. Nhóm giữ vì sổ cái gộp nhiều loại chứng từ và chỉ thêm, không sửa, không xóa (NFR-03) nên không có bất thường cập nhật; thẻ kho, tồn theo ngày sắp theo giờ ghi sổ mà không phải nối tới từng loại chứng từ (NFR-06) |
| Khóa ứng viên phụ | `yeu_cau_decor.dat_ban_id`, `cham_cong.phan_ca_id`, `phieu_chot_ca.phan_ca_id`, `dong_dot_phat.voucher_id`, `voucher.hoa_don_id` | UQ, nên phụ thuộc từ các cột này hợp lệ |

Ghi chú về cột phân loại: nếu xét chặt mọi phụ thuộc trên cột có NULL (vế trái khác NULL), thì một số cột nguồn không UQ kéo theo đúng một loại, ví dụ `giao_dich_kho.dong_hoa_don_id → loai = 'Xuất bán'`, `huy_mon_id → 'Xuất hao hụt'`, `dong_hoan_id → 'Hoàn nhập'`, `phieu_xuat.nha_cung_cap_id → 'Trả nhà cung cấp'`. Đây là dạng phân loại kiểu con có CHECK bảo vệ, không gây bất thường cập nhật; báo cáo kiểm toán CSDL xếp các bảng này là đạt. Muốn loại hẳn thì tách mỗi kiểu con thành bảng riêng, đổi lại thẻ kho phải hợp nhiều bảng (NFR-06), nên chưa làm (mục 11).

Kết luận: sau các thay đổi ở 12.2, 101 bảng của bản thiết kế đều đạt BCNF. Hai bảng thêm ở mục 13 (`order_ban_ghep`, `phu_thu_khu_vuc`) có khóa là cả cặp cột khóa ngoại, các cột thêm phụ thuộc trực tiếp vào khóa của bảng chứa nó, không tạo thêm phụ thuộc vi phạm. Đợt S8–S10 (thiết kế backend 7.7) thêm hai bảng `phieu_khach_bo_ve`, `tien_dau_ca` và các cột mới, cũng không tạo thêm phụ thuộc vi phạm: `phieu_khach_bo_ve.so_tien`, `hoa_don.coc_du_tra_khach` là giá trị chụp lúc ghi; `nhom_mon_id` của voucher, `huy_mon.cach_xu_ly` thuộc nhóm phân loại kiểu con (12.3); `dong_nhap.ly_do_tra_lai`, `dat_ban.qua_moc_hoan_coc`, `phieu_doi_ca.xep_thay` phụ thuộc trực tiếp vào khóa.

Lần rà 30/12/2026 bằng công cụ dò `docs/kiem-tra/phu-luc-kiem-toan-csdl/do_bcnf.py` và đối chiếu các cặp khóa ngoại thấy năm bảng có từ trước còn phụ thuộc chưa xử lý. Bốn bảng đã sửa (cuối 12.2); `giao_dich_kho` giữ lại làm ngoại lệ (12.3). Các bảng còn lại đạt theo tiêu chí 12.1 và cách xếp loại ở 12.3. Bản SQLite không còn cột sinh tự động; mọi giá trị dẫn xuất đọc qua view.

## 13. Bổ sung đồng bộ với giao diện (KT-62, 65, 67…71) và hậu điều kiện thanh toán (KT-02, 40)

Mục này ghi các thay đổi của bản cài đặt SQLite sau đợt kiểm toán đồng bộ BFD – UI – CSDL. Các bảng ở mục 3 đọc kèm mục này. Lý do chung: mỗi thao tác, nhãn trạng thái, trường nhập trên màn của 78 lá phải có chỗ lưu trong CSDL.

### 13.1. Trạng thái nháp và bước quay lui của chứng từ (KT-67…70)

| Bảng | Thay đổi | Lá |
| --- | --- | --- |
| `dinh_muc` | `trang_thai` (`Nháp` → `Chờ duyệt` → `Đã duyệt` hoặc `Từ chối`; rút lại về `Nháp`), `ly_do_tu_choi`. Chỉ chủ quán duyệt, từ chối. Chỉ bản `Đã duyệt` có hiệu lực (`v_dinh_muc_hien_hanh`, giữ tồn). Bản đang chờ duyệt không sửa nội dung | F1.3.4 |
| `phieu_nhap` | `trang_thai` (`Nháp`, `Đã nhập kho`). Sổ cái chỉ nhận dòng của phiếu đã nhập kho; phiếu đã nhập kho không thêm, sửa dòng | F1.4.4 |
| `phieu_xuat` | Thêm `Nháp`; `ly_do_tra_lai`, `nguoi_tra_lai_id`, `thoi_diem_tra_lai` (lần gần nhất). `Chờ xác nhận` → `Nháp` là quản lý ca trả lại (ghi lý do mới) hoặc người lập rút lại (không ghi) | F1.4.5…F1.4.9 |
| `phieu_dieu_chinh` | `trang_thai` (`Nháp`, `Đã ghi sổ`); sổ cái chỉ nhận dòng của phiếu đã ghi sổ | F1.4.15 |
| `dong_kiem_ke` | Thêm `Đếm lại`, `ly_do_tu_choi`. `Chờ duyệt` → `Đếm lại` (người duyệt, có lý do) → `Chờ duyệt` (giờ đếm mới) → `Đã duyệt` | F1.4.10 |
| `phieu_chot_ca` | Thêm `Trả lại` và bộ cột trả lại. `Chờ nhận` → `Trả lại` (quản lý ca) → `Chờ nhận` → `Đã nhận` | F1.5.9 |
| `phieu_doi_ca` | `Nháp` → `Chờ người nhận` → `Chờ duyệt` (người nhận đồng ý, `thoi_diem_dong_y`) → `Đã duyệt` hoặc `Từ chối` (`ly_do_tu_choi`); người xin rút lại trước khi duyệt → `Đã rút` (`thoi_diem_rut`) | F1.6.5 |
| `lich_ca_tuan` | Bộ cột trả lại; `Chờ duyệt` → `Nháp` có lý do mới chỉ do chủ quán | F1.6.2 |
| `viec_decor` | `thoi_diem_bao_xong` (nhân viên báo xong) và bộ cột trả lại. Quản lý ca trả lại khi đã báo xong, chưa hoàn tất; xác nhận hoàn tất sau giờ báo xong | F1.1.7, F1.1.8 |
| `chinh_sach_diem` | `trang_thai` (`Nháp`, `Đã ban hành`), `nguoi_lap_id`, `thoi_diem_ban_hanh`; `hieu_luc_tu`, `nguoi_ban_hanh_id` NULL khi nháp. Ban hành cần ngưỡng hạng; bản đã ban hành không sửa; view chỉ đọc bản đã ban hành | F1.8.7 |
| `dot_phat_voucher` | `trang_thai` (`Nháp`, `Đã phát`), `thoi_diem_phat` NULL khi nháp; `han_dung`, `loi_nhan`. Chỉ phát voucher khi đợt đã phát, voucher mang hạn của đợt | F1.8.9 |
| `thong_bao` | `da_huy`, `thoi_diem_huy`: người gửi rút yêu cầu (khách hủy gọi thanh toán); hủy một lần | F1.8.5 |

Bộ cột trả lại gồm `ly_do_tra_lai`, `nguoi_tra_lai_id`, `thoi_diem_tra_lai`: cùng có hoặc cùng trống, lưu lần trả lại gần nhất; lần trước đọc ở `nhat_ky_thao_tac`.

### 13.2. Ghép nhiều bàn (KT-65)

Bỏ `don_goi_mon.ban_ghep_id`, thêm bảng `order_ban_ghep` (mục 3.6) và view `v_ban_dang_mo`. Ghép, bỏ ghép, chuyển bàn, đóng order tự đổi trạng thái bàn (mục 5).

### 13.3. Trường trên màn (KT-62)

| Bảng | Cột hoặc bảng thêm | Lá |
| --- | --- | --- |
| `tai_khoan` | `cach_doi_nguoi_truc` (`PIN cá nhân`, `Mật khẩu cá nhân`), bắt buộc với máy nghiệp vụ | F1.0.2 |
| `khu_vuc` | `tien_to_ma_ban` (UQ) | F1.0.3 |
| `ca_lam_viec` | `co_ds_dong_quan` | F1.0.4 |
| `phuong_thuc_tt` | `mau_noi_dung_ck` (chỉ khi có tài khoản nhận), `hien_tren_man_tt` | F1.0.5 |
| `phu_kien_decor` | `don_vi` | F1.1.10 |
| `yc_decor_phu_kien` | `nguyen_lieu_id`, `so_luong_vat_tu` (vật tư kho của phụ kiện ngoài bảng giá, để F1.4.9 tính lượng xuất), `ly_do_tu_choi` | F1.1.6 |
| `huy_mon`, `de_nghi_giam_gia` | `ly_do_tu_choi`, bắt buộc khi `Từ chối` | F1.2.3, F1.5.4 |
| `nhom_mon` | `hien_tren_app`, `dang_dung` | F1.3.1 |
| `mon` | `mo_ta` (mô tả cho khách) | F1.3.2 |
| `phieu_ban_hanh_gia` | `ly_do`, bắt buộc khi ban hành | F1.3.3 |
| `nha_cung_cap` | `nguoi_lien_he`, `ghi_chu` | F1.4.2 |
| `phieu_de_nghi_nhap` | `ghi_chu` | F1.4.3 |
| `phieu_nhap` | `phieu_de_nghi_nhap_id` | F1.4.4 |
| `phieu_xuat` | `phieu_nhap_id` (chỉ phiếu trả nhà cung cấp) | F1.4.5 |
| `dong_xuat` | `ly_do` (theo dòng), `so_can_thuc_te` (hủy hàng tươi), `nguon` (`Gói decor`, `Phụ kiện thêm`) | F1.4.6, F1.4.8, F1.4.9 |
| `phu_thu_khu_vuc` | Bảng mới, khóa (`phu_thu_id`, `khu_vuc_id`): khu áp dụng phụ thu phòng riêng; chỉ khu phòng riêng | F1.5.11 |
| `nhan_vien` | `dia_chi` | F1.6.1 |
| `cham_cong` | `ghi_chu` | F1.6.7 |
| `nguong_hang` | `hien_tren_hd_dat_ban` | F1.8.7 |

Màn F1.0.1 thêm ô PIN cá nhân khi nhận máy (7.18 bước 3), màn F1.0.6 thêm 8 tham số còn thiếu ở `tham_so` và sửa giờ đóng bếp 23:30.

### 13.4. Hậu điều kiện thanh toán do trigger làm (KT-02, KT-40)

Xem 7.7. Trigger mới: `trg_hoa_don_sau_thanh_toan`, `trg_order_dong_kiem`, `trg_order_mo_ban`, `trg_order_chuyen_ban`, `trg_order_dong_ban`, `trg_order_ban_ghep_ban`, `trg_order_ban_ghep_bo`, `trg_ban_trang_thai`; view `v_dong_order_chua_tinh_tien`. Seed không còn ghi tay xuất bán, giữ tồn đã xuất, cọc, đóng order và trạng thái bàn của B05, P02: trigger tự ghi. Sau khi seed có đủ 62 hóa đơn ngày 14/11, lô xuất theo FEFO là: B05 lấy bia 21 chai lô BHN-260926, tôm 0,1 kg lô TOM-261114, ngô 0,1 kg lô NGO-261030; P02 lấy bia 52 chai lô BHN-260926 và 33 chai lô BHN-261114, tôm 0,4 kg lô TOM-261114, ngô 0,8 kg lô NGO-261030 và 0,2 kg lô NGO-261115.

Kiểm thử: `docs/kiem-tra/phu-luc-kiem-toan-csdl/run_dong_bo_tests.py` (57 ca).
