-- =====================================================================
-- Cơ sở dữ liệu hệ thống quản lý Quán nhậu Sông Quê (SQLite)
-- Thiết kế logic: docs/design/thiet-ke-co-so-du-lieu.md
--
-- Yêu cầu: SQLite 3.37 trở lên (dùng bảng STRICT và cột sinh tự động).
--
-- Cách tạo cơ sở dữ liệu mới:
--   sqlite3 quan_nhau.db < db/schema.sql
--   sqlite3 quan_nhau.db < db/seed.sql        (dữ liệu mẫu, tùy chọn)
-- Hoặc mở quan_nhau.db bằng DB Browser for SQLite, tab Execute SQL,
-- chạy lần lượt hai tệp.
--
-- BẮT BUỘC với mọi kết nối của ứng dụng (SQLite tắt khóa ngoại mặc định):
--   PRAGMA foreign_keys = ON;
-- Chạy db/ket-noi.sql ngay sau khi mở kết nối: bật khóa ngoại và dừng
-- nếu không bật được (KT-57). Trigger không kiểm được việc này: đọc
-- pragma_foreign_keys trong trigger bị chặn khi trusted_schema = OFF.
--
-- Quy ước kiểu dữ liệu (SQLite chỉ có INTEGER, REAL, TEXT, BLOB):
--   Khóa chính        id INTEGER PRIMARY KEY (tự tăng)
--   Tiền              INTEGER, đơn vị đồng
--   Giá vốn           REAL, làm tròn 2 chữ số khi ghi
--   Số lượng kho      REAL, làm tròn 3 chữ số khi ghi (0,3 kg = 0.3)
--   Thời điểm         TEXT 'YYYY-MM-DD HH:MM:SS' theo giờ địa phương
--   Ngày              TEXT 'YYYY-MM-DD'
--   Giờ               TEXT 'HH:MM'
--   Cờ đúng/sai       INTEGER 0 hoặc 1
--   Trạng thái        TEXT, giá trị viết đúng như tài liệu khảo sát
--
-- Ngày kinh doanh của thời điểm t (06:00 hôm nay đến 05:59 hôm sau):
--   date(t, '-6 hours')
--
-- Giao dịch ghi: dùng BEGIN IMMEDIATE ... COMMIT. SQLite chỉ cho một
-- giao dịch ghi tại một thời điểm, nên BEGIN IMMEDIATE thay cho việc
-- khóa dòng (UPDLOCK) trong bản thiết kế.
--
-- Phân công trong tệp:
--   Trigger trong tệp này tự làm ba việc:
--     - cập nhật các cột cache (tồn sổ sách, lượng đang giữ, tồn lô,
--       giá vốn bình quân, điểm hiện có, tạm tính, tổng phiếu)
--     - chặn sửa hoặc xóa chứng từ
--     - kiểm tra các ràng buộc liên bảng
--   Ứng dụng tự làm các giao dịch nghiệp vụ (mục 7 của thiết kế):
--   gửi món, thanh toán, nhập kho...
-- =====================================================================

PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;

-- =====================================================================
-- 3.1. DANH MỤC VÀ HỆ THỐNG (Chung, BFD F1.0)
-- =====================================================================

CREATE TABLE tham_so (
    ma          TEXT PRIMARY KEY,
    gia_tri     TEXT NOT NULL,
    kieu        TEXT NOT NULL CHECK (kieu IN ('so', 'gio', 'chuoi')),
    mo_ta       TEXT,
    sua_boi     INTEGER REFERENCES nhan_vien(id),
    sua_luc     TEXT,
    -- Giá trị đúng kiểu: số không âm (có thể có phần lẻ), giờ 'HH:MM' từ 00:00 đến 24:00
    CHECK (kieu <> 'so' OR (gia_tri GLOB '*[0-9]*' AND gia_tri NOT GLOB '*[^0-9.]*'
                            AND gia_tri NOT GLOB '*.*.*' AND gia_tri NOT GLOB '.*' AND gia_tri NOT GLOB '*.')),
    CHECK (kieu <> 'gio' OR (gia_tri GLOB '[0-2][0-9]:[0-5][0-9]' AND gia_tri <= '24:00')),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(sua_luc) IS sua_luc)
) STRICT;

CREATE TABLE khu_vuc (
    id              INTEGER PRIMARY KEY,
    ma              TEXT NOT NULL UNIQUE,
    ten             TEXT NOT NULL,
    loai_xep        TEXT NOT NULL CHECK (loai_xep IN ('Thường', 'VIP')),   -- QT-BG-01
    la_phong_rieng  INTEGER NOT NULL DEFAULT 0 CHECK (la_phong_rieng IN (0, 1)),  -- QT-HD-03
    tien_to_ma_ban  TEXT NOT NULL UNIQUE,                      -- B, S, P (F1.0.3, KT-62)
    dang_dung       INTEGER NOT NULL DEFAULT 1 CHECK (dang_dung IN (0, 1)),
    tao_boi INTEGER REFERENCES nhan_vien(id), tao_luc TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    sua_boi INTEGER REFERENCES nhan_vien(id), sua_luc TEXT,
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(tao_luc) IS tao_luc),
    CHECK (datetime(sua_luc) IS sua_luc)
) STRICT;

CREATE TABLE ban (
    id          INTEGER PRIMARY KEY,
    ma          TEXT NOT NULL UNIQUE,                         -- B01..B16, S01..S10, P01..P04
    khu_vuc_id  INTEGER NOT NULL REFERENCES khu_vuc(id),
    so_cho      INTEGER NOT NULL CHECK (so_cho > 0),
    ma_qr       TEXT NOT NULL UNIQUE,                         -- QT-KQ-08
    trang_thai  TEXT NOT NULL DEFAULT 'Trống'
                CHECK (trang_thai IN ('Trống', 'Đã đặt', 'Đang phục vụ', 'Chờ thanh toán', 'Chờ dọn')),
    dang_dung   INTEGER NOT NULL DEFAULT 1 CHECK (dang_dung IN (0, 1)),
    tao_boi INTEGER REFERENCES nhan_vien(id), tao_luc TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    sua_boi INTEGER REFERENCES nhan_vien(id), sua_luc TEXT,
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(tao_luc) IS tao_luc),
    CHECK (datetime(sua_luc) IS sua_luc)
) STRICT;

-- Quan hệ đối xứng lưu một chiều: cặp (a, b) với a < b. Hai bàn có liền kề không thì xét
-- cả hai thứ tự, hoặc đọc v_ban_lien_ke (đủ hai chiều).
CREATE TABLE ban_lien_ke (
    ban_id          INTEGER NOT NULL REFERENCES ban(id),
    ban_lien_ke_id  INTEGER NOT NULL REFERENCES ban(id),
    PRIMARY KEY (ban_id, ban_lien_ke_id),
    CHECK (ban_id < ban_lien_ke_id)
) STRICT;

CREATE TABLE vi_tri (
    id      INTEGER PRIMARY KEY,
    ma      TEXT NOT NULL UNIQUE,      -- CHU_QUAN, QUAN_LY_CA, THU_NGAN, PHUC_VU, BEP_TRUONG, PHU_BEP, PHA_CHE, THU_KHO, BAO_VE
    ten     TEXT NOT NULL,
    tao_boi INTEGER REFERENCES nhan_vien(id), tao_luc TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    sua_boi INTEGER REFERENCES nhan_vien(id), sua_luc TEXT,
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(tao_luc) IS tao_luc),
    CHECK (datetime(sua_luc) IS sua_luc)
) STRICT;

CREATE TABLE ca_lam_viec (
    id              INTEGER PRIMARY KEY,
    ma              TEXT NOT NULL UNIQUE,                      -- A, B, KHO, BEP_TRUONG
    ten             TEXT NOT NULL,
    gio_bat_dau     TEXT NOT NULL,                             -- 'HH:MM'
    gio_ket_thuc    TEXT NOT NULL,                             -- ca B: '00:00'; giờ kết thúc ≤ giờ bắt đầu là ca qua nửa đêm
    vi_tri_id       INTEGER REFERENCES vi_tri(id),             -- NULL: ca áp dụng mọi vị trí
    co_ds_dong_quan INTEGER NOT NULL DEFAULT 0 CHECK (co_ds_dong_quan IN (0, 1)),   -- QT-NV-04, F1.0.4, KT-62
    tao_boi INTEGER REFERENCES nhan_vien(id), tao_luc TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    sua_boi INTEGER REFERENCES nhan_vien(id), sua_luc TEXT,
    -- Giờ 'HH:MM' từ 00:00 đến 23:59; ca B kết thúc nửa đêm ghi '00:00'
    CHECK (gio_bat_dau GLOB '[0-2][0-9]:[0-5][0-9]' AND gio_bat_dau < '24:00'),
    CHECK (gio_ket_thuc GLOB '[0-2][0-9]:[0-5][0-9]' AND gio_ket_thuc < '24:00'),
    CHECK (gio_ket_thuc <> gio_bat_dau),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(tao_luc) IS tao_luc),
    CHECK (datetime(sua_luc) IS sua_luc)
) STRICT;

CREATE TABLE dinh_bien (                                       -- QT-NV-02
    ca_lam_viec_id  INTEGER NOT NULL REFERENCES ca_lam_viec(id),
    vi_tri_id       INTEGER NOT NULL REFERENCES vi_tri(id),
    loai_ngay       TEXT NOT NULL CHECK (loai_ngay IN ('Thường', 'Cuối tuần')),  -- Cuối tuần: thứ Sáu đến Chủ nhật
    so_toi_thieu    INTEGER NOT NULL CHECK (so_toi_thieu >= 0),
    PRIMARY KEY (ca_lam_viec_id, vi_tri_id, loai_ngay)
) STRICT;

CREATE TABLE phuong_thuc_tt (
    id              INTEGER PRIMARY KEY,
    ma              TEXT NOT NULL UNIQUE,                      -- TM, CK, THE, VI
    ten             TEXT NOT NULL,
    la_tien_mat     INTEGER NOT NULL DEFAULT 0 CHECK (la_tien_mat IN (0, 1)),
    bat_buoc_ma_gd  INTEGER NOT NULL DEFAULT 0 CHECK (bat_buoc_ma_gd IN (0, 1)),  -- QT-HD-04
    -- Tài khoản nhận chuyển khoản để sinh QR theo số hóa đơn (F1.0.5, F1.5.3, F1.5.7)
    ngan_hang       TEXT,
    so_tai_khoan    TEXT,
    chu_tai_khoan   TEXT,
    mau_noi_dung_ck TEXT,                                      -- vd. '{so_hoa_don}' (F1.0.5, KT-62)
    hien_tren_man_tt INTEGER NOT NULL DEFAULT 1 CHECK (hien_tren_man_tt IN (0, 1)),
    dang_dung       INTEGER NOT NULL DEFAULT 1 CHECK (dang_dung IN (0, 1)),
    tao_boi INTEGER REFERENCES nhan_vien(id), tao_luc TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    sua_boi INTEGER REFERENCES nhan_vien(id), sua_luc TEXT,
    CHECK ((ngan_hang IS NULL) = (so_tai_khoan IS NULL) AND (ngan_hang IS NULL) = (chu_tai_khoan IS NULL)),
    CHECK (so_tai_khoan IS NULL OR la_tien_mat = 0),
    CHECK (mau_noi_dung_ck IS NULL OR so_tai_khoan IS NOT NULL),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(tao_luc) IS tao_luc),
    CHECK (datetime(sua_luc) IS sua_luc)
) STRICT;

CREATE TABLE nhat_ky_thao_tac (                                -- NFR-03, chỉ thêm
    id              INTEGER PRIMARY KEY,
    thoi_diem       TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    nhan_vien_id    INTEGER REFERENCES nhan_vien(id),          -- người thực hiện (trên máy: người trực); NULL: hệ thống
    tai_khoan_id    INTEGER REFERENCES tai_khoan(id),          -- tài khoản đã đăng nhập: cá nhân hoặc máy nào
    bang            TEXT NOT NULL,
    ban_ghi_id      INTEGER NOT NULL,
    hanh_dong       TEXT NOT NULL,                             -- Thêm, Sửa, Đổi trạng thái, Đăng nhập...
    du_lieu_cu      TEXT,                                      -- JSON
    du_lieu_moi     TEXT,                                      -- JSON
    ly_do           TEXT,
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem) IS thoi_diem)
) STRICT;

CREATE TABLE thong_bao (                                       -- YC-BG-06, YC-KQ-06
    id                      INTEGER PRIMARY KEY,
    nhan_vien_id            INTEGER REFERENCES nhan_vien(id),
    tai_khoan_khach_id      INTEGER REFERENCES tai_khoan_khach(id),
    loai                    TEXT NOT NULL,
    noi_dung                TEXT NOT NULL,
    bang_lien_quan          TEXT,
    ban_ghi_lien_quan_id    INTEGER,
    thoi_diem               TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    da_doc                  INTEGER NOT NULL DEFAULT 0 CHECK (da_doc IN (0, 1)),
    -- Người gửi rút yêu cầu (vd. khách bấm "Hủy yêu cầu" gọi thanh toán, F1.8.5, KT-71): thông báo
    -- vẫn giữ để tra cứu, màn hình nhận ẩn đi. Hủy một lần, không bỏ hủy.
    da_huy                  INTEGER NOT NULL DEFAULT 0 CHECK (da_huy IN (0, 1)),
    thoi_diem_huy           TEXT,
    CHECK ((da_huy = 1) = (thoi_diem_huy IS NOT NULL)),
    CHECK (thoi_diem_huy IS NULL OR thoi_diem_huy >= thoi_diem),
    CHECK (datetime(thoi_diem_huy) IS thoi_diem_huy),
    CHECK ((nhan_vien_id IS NULL) <> (tai_khoan_khach_id IS NULL)),
    -- Tham chiếu đa hình: có tên bảng thì có id bản ghi và ngược lại; tên bảng kiểm ở trg_thong_bao_bang_*
    CHECK ((bang_lien_quan IS NULL) = (ban_ghi_lien_quan_id IS NULL)),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem) IS thoi_diem)
) STRICT;

-- =====================================================================
-- 3.2. NHÂN VIÊN (TV2, BFD F1.0.2, F1.6)
-- =====================================================================

CREATE TABLE nhan_vien (
    id              INTEGER PRIMARY KEY,
    ma              TEXT NOT NULL UNIQUE,
    ho_ten          TEXT NOT NULL,
    ngay_sinh       TEXT,
    sdt             TEXT,
    so_cccd         TEXT UNIQUE,                               -- chỉ chủ quán xem (QT-NV-01)
    dia_chi         TEXT,                                      -- F1.6.1, KT-62
    vi_tri_id       INTEGER NOT NULL REFERENCES vi_tri(id),
    hinh_thuc       TEXT NOT NULL CHECK (hinh_thuc IN ('Chính thức', 'Bán thời gian')),
    ngay_vao_lam    TEXT NOT NULL,
    ngay_nghi_viec  TEXT,
    trang_thai      TEXT NOT NULL DEFAULT 'Đang làm' CHECK (trang_thai IN ('Đang làm', 'Đã nghỉ')),
    tao_boi INTEGER REFERENCES nhan_vien(id), tao_luc TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    sua_boi INTEGER REFERENCES nhan_vien(id), sua_luc TEXT,
    CHECK (ngay_nghi_viec IS NULL OR ngay_nghi_viec >= ngay_vao_lam),
    -- Đã nghỉ thì có ngày nghỉ việc. Đang làm mà có ngày nghỉ việc (báo trước) thì ngày đó chưa qua:
    -- trg_nhan_vien_trang_thai
    CHECK (trang_thai <> 'Đã nghỉ' OR ngay_nghi_viec IS NOT NULL),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay_sinh) IS ngay_sinh),
    CHECK (date(ngay_vao_lam) IS ngay_vao_lam),
    CHECK (date(ngay_nghi_viec) IS ngay_nghi_viec),
    CHECK (datetime(tao_luc) IS tao_luc),
    CHECK (datetime(sua_luc) IS sua_luc)
) STRICT;

CREATE TABLE tai_khoan (                                      -- QT-NV-01, 07: cá nhân hoặc máy của quán
    id                  INTEGER PRIMARY KEY,
    loai                TEXT NOT NULL CHECK (loai IN ('Cá nhân', 'Máy')),
    nhan_vien_id        INTEGER UNIQUE REFERENCES nhan_vien(id),   -- chỉ tài khoản cá nhân
    ten_dang_nhap       TEXT NOT NULL UNIQUE,
    mat_khau_bam        TEXT NOT NULL,                         -- bcrypt hoặc argon2 (NFR-02)
    ma_pin_bam          TEXT,                                  -- chỉ tài khoản cá nhân: PIN nhận máy, mở khóa màn hình
    -- Mỗi loại máy đúng một tài khoản máy, nhiều thiết bị dùng chung (thiet_bi). UNIQUE làm loai_may
    -- thành khóa ứng viên, nên loai_may → vai_tro_id, phut_tu_khoa không vi phạm BCNF.
    loai_may            TEXT UNIQUE CHECK (loai_may IN ('Thu ngân', 'Phục vụ', 'Bếp', 'Quầy bar', 'Kho', 'Chấm công')),
    vai_tro_id          INTEGER REFERENCES vai_tro(id),        -- chức năng của máy
    phut_tu_khoa        INTEGER CHECK (phut_tu_khoa > 0),      -- NULL: không tự khóa (máy bếp, quầy bar)
    -- Cách xác thực khi đổi người trực trên máy (F1.0.2, KT-62); thiết kế 7.18 dùng PIN cá nhân
    cach_doi_nguoi_truc TEXT CHECK (cach_doi_nguoi_truc IN ('PIN cá nhân', 'Mật khẩu cá nhân')),
    trang_thai          TEXT NOT NULL DEFAULT 'Hoạt động' CHECK (trang_thai IN ('Hoạt động', 'Đã khóa')),
    thoi_diem_khoa      TEXT,
    lan_dang_nhap_cuoi  TEXT,
    CHECK ((loai = 'Cá nhân') = (nhan_vien_id IS NOT NULL)),
    CHECK ((loai = 'Máy') = (loai_may IS NOT NULL)),
    CHECK (loai = 'Cá nhân' OR ma_pin_bam IS NULL),
    CHECK (loai = 'Máy' OR (vai_tro_id IS NULL AND phut_tu_khoa IS NULL)),
    CHECK ((loai = 'Máy' AND loai_may <> 'Chấm công') = (cach_doi_nguoi_truc IS NOT NULL)),
    -- Máy nghiệp vụ có đúng một vai trò; máy chấm công không có vai trò
    CHECK (loai = 'Cá nhân' OR ((loai_may = 'Chấm công') = (vai_tro_id IS NULL))),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem_khoa) IS thoi_diem_khoa),
    CHECK (datetime(lan_dang_nhap_cuoi) IS lan_dang_nhap_cuoi)
) STRICT;

CREATE TABLE vai_tro (
    id              INTEGER PRIMARY KEY,
    ma              TEXT NOT NULL UNIQUE
                    CHECK (ma IN ('CHU_QUAN', 'QUAN_LY_CA', 'THU_NGAN', 'PHUC_VU', 'BEP_BAR', 'KHO')),
    ten             TEXT NOT NULL,
    he_thong_con    TEXT NOT NULL,
    gioi_han_ca     INTEGER NOT NULL DEFAULT 1 CHECK (gioi_han_ca IN (0, 1))  -- 0: chủ quán
) STRICT;

CREATE TABLE phan_quyen (                                      -- n–n tài khoản – vai trò
    tai_khoan_id        INTEGER NOT NULL REFERENCES tai_khoan(id),
    vai_tro_id          INTEGER NOT NULL REFERENCES vai_tro(id),
    quyen_bep_truong    INTEGER NOT NULL DEFAULT 0 CHECK (quyen_bep_truong IN (0, 1)),
    ngay_cap            TEXT NOT NULL,
    nguoi_cap_id        INTEGER NOT NULL REFERENCES nhan_vien(id),
    PRIMARY KEY (tai_khoan_id, vai_tro_id),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay_cap) IS ngay_cap)
) STRICT;

CREATE TABLE thiet_bi (                                      -- thiết bị gắn với tài khoản máy (NFR-02)
    id              INTEGER PRIMARY KEY,
    ma              TEXT NOT NULL UNIQUE,
    ten             TEXT NOT NULL,
    ma_dinh_danh    TEXT NOT NULL UNIQUE,                      -- ứng dụng gửi lên khi đăng nhập
    tai_khoan_id    INTEGER NOT NULL REFERENCES tai_khoan(id),
    dang_dung       INTEGER NOT NULL DEFAULT 1 CHECK (dang_dung IN (0, 1)),
    tao_boi INTEGER REFERENCES nhan_vien(id), tao_luc TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    sua_boi INTEGER REFERENCES nhan_vien(id), sua_luc TEXT,
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(tao_luc) IS tao_luc),
    CHECK (datetime(sua_luc) IS sua_luc)
) STRICT;

CREATE TABLE vi_tri_nhan_may (                                 -- máy – vị trí được nhận máy
    tai_khoan_id    INTEGER NOT NULL REFERENCES tai_khoan(id),
    vi_tri_id       INTEGER NOT NULL REFERENCES vi_tri(id),
    PRIMARY KEY (tai_khoan_id, vi_tri_id)
) STRICT;

CREATE TABLE luot_truc_may (                                   -- n–n thiết bị của máy – nhân viên (QT-NV-07)
    id                      INTEGER PRIMARY KEY,
    thiet_bi_id             INTEGER NOT NULL REFERENCES thiet_bi(id),   -- máy cụ thể; tài khoản máy lấy qua thiết bị
    nhan_vien_id            INTEGER NOT NULL REFERENCES nhan_vien(id),
    -- Căn cứ nhận máy. Dòng lịch ca, dòng danh sách đóng quán cụ thể suy ra từ nhân viên và
    -- ngày kinh doanh của gio_nhan (không lưu phan_ca_id vì phan_ca_id → nhan_vien_id).
    can_cu                  TEXT NOT NULL CHECK (can_cu IN ('Lịch ca', 'Danh sách đóng quán')),
    gio_nhan                TEXT NOT NULL,
    gio_giao                TEXT,                              -- NULL: đang trực
    CHECK (gio_giao IS NULL OR gio_giao > gio_nhan),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(gio_nhan) IS gio_nhan),
    CHECK (datetime(gio_giao) IS gio_giao)
) STRICT;

-- Mỗi thiết bị tối đa một lượt đang trực (nhiều máy tính bảng phục vụ dùng chung một tài khoản máy)
CREATE UNIQUE INDEX ux_luot_truc_dang_mo ON luot_truc_may (thiet_bi_id) WHERE gio_giao IS NULL;
CREATE INDEX ix_luot_truc_nhan_vien ON luot_truc_may (nhan_vien_id, gio_nhan);

CREATE TABLE phieu_dang_ky_ca (                              -- F1.6.10 đăng ký ca mong muốn
    id                  INTEGER PRIMARY KEY,
    nhan_vien_id        INTEGER NOT NULL REFERENCES nhan_vien(id),
    tuan_bat_dau        TEXT NOT NULL CHECK (strftime('%w', tuan_bat_dau) = '1'),     -- thứ Hai
    trang_thai          TEXT NOT NULL DEFAULT 'Nháp' CHECK (trang_thai IN ('Nháp', 'Đã gửi')),
    thoi_diem_gui       TEXT,                                  -- đúng hạn: xem v_dang_ky_ca.dung_han
    ghi_chu             TEXT,
    UNIQUE (nhan_vien_id, tuan_bat_dau),
    CHECK (trang_thai = 'Nháp' OR thoi_diem_gui IS NOT NULL),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(tuan_bat_dau) IS tuan_bat_dau),
    CHECK (datetime(thoi_diem_gui) IS thoi_diem_gui)
) STRICT;

CREATE TABLE dong_dang_ky_ca (                                 -- n–n phiếu đăng ký – ca
    phieu_dang_ky_ca_id INTEGER NOT NULL REFERENCES phieu_dang_ky_ca(id),
    ngay                TEXT NOT NULL,
    ca_lam_viec_id      INTEGER NOT NULL REFERENCES ca_lam_viec(id),
    ghi_chu             TEXT,
    PRIMARY KEY (phieu_dang_ky_ca_id, ngay, ca_lam_viec_id),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay) IS ngay)
) STRICT;

CREATE TABLE lich_ca_tuan (
    id                  INTEGER PRIMARY KEY,
    tuan_bat_dau        TEXT NOT NULL UNIQUE CHECK (strftime('%w', tuan_bat_dau) = '1'),  -- thứ Hai
    nguoi_lap_id        INTEGER NOT NULL REFERENCES nhan_vien(id),
    thoi_diem_lap       TEXT NOT NULL,
    -- Nháp → Chờ duyệt → Đã duyệt; Chờ duyệt → Nháp khi chủ quán trả lại sửa (ghi lý do) hoặc
    -- người lập rút lại (F1.6.2, KT-69)
    trang_thai          TEXT NOT NULL DEFAULT 'Nháp' CHECK (trang_thai IN ('Nháp', 'Chờ duyệt', 'Đã duyệt')),
    nguoi_duyet_id      INTEGER REFERENCES nhan_vien(id),
    thoi_diem_duyet     TEXT,
    ly_do_tra_lai       TEXT,                                  -- lần trả lại gần nhất
    nguoi_tra_lai_id    INTEGER REFERENCES nhan_vien(id),
    thoi_diem_tra_lai   TEXT,
    CHECK ((ly_do_tra_lai IS NULL) = (nguoi_tra_lai_id IS NULL) AND (ly_do_tra_lai IS NULL) = (thoi_diem_tra_lai IS NULL)),
    CHECK (datetime(thoi_diem_tra_lai) IS thoi_diem_tra_lai),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(tuan_bat_dau) IS tuan_bat_dau),
    CHECK (datetime(thoi_diem_lap) IS thoi_diem_lap),
    CHECK (datetime(thoi_diem_duyet) IS thoi_diem_duyet)
) STRICT;

CREATE TABLE phan_ca (                                         -- n–n nhân viên – ca (QT-NV-06)
    id                  INTEGER PRIMARY KEY,
    nhan_vien_id        INTEGER NOT NULL REFERENCES nhan_vien(id),
    -- Ngày bắt đầu ca. Lịch ca tuần của dòng là lịch có tuan_bat_dau = thứ Hai của tuần chứa ngày
    -- (không lưu lich_ca_tuan_id vì ngay → lich_ca_tuan_id); trigger kiểm tra lịch tuần đã có.
    ngay                TEXT NOT NULL,
    ca_lam_viec_id      INTEGER NOT NULL REFERENCES ca_lam_viec(id),
    vi_tri_id           INTEGER NOT NULL REFERENCES vi_tri(id),
    vai_thu_ngan        TEXT CHECK (vai_thu_ngan IN ('Phụ trách bàn', 'Thanh toán', 'Cả hai')),
    khu_vuc_id          INTEGER REFERENCES khu_vuc(id),
    trang_thai          TEXT NOT NULL DEFAULT 'Hiệu lực' CHECK (trang_thai IN ('Hiệu lực', 'Đã đổi')),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay) IS ngay)
) STRICT;

CREATE UNIQUE INDEX ux_phan_ca
    ON phan_ca (nhan_vien_id, ngay, ca_lam_viec_id) WHERE trang_thai = 'Hiệu lực';
-- Mỗi ca mỗi ngày tối đa một người có quyền xếp bàn (QT-BG-01, QT-NV-06, KT-21). Đổi vai giữa hai thu ngân:
-- ghi điều chuyển cho người thôi phụ trách bàn trước, người nhận vai sau.
CREATE UNIQUE INDEX ux_phan_ca_phu_trach_ban
    ON phan_ca (ngay, ca_lam_viec_id) WHERE trang_thai = 'Hiệu lực' AND vai_thu_ngan IN ('Phụ trách bàn', 'Cả hai');
CREATE INDEX ix_phan_ca_ngay ON phan_ca (ngay, ca_lam_viec_id);

CREATE TABLE dieu_chuyen_trong_ca (                            -- F1.6.3
    id                      INTEGER PRIMARY KEY,
    phan_ca_id              INTEGER NOT NULL REFERENCES phan_ca(id),
    vai_cu                  TEXT,
    vai_moi                 TEXT,
    khu_vuc_cu_id           INTEGER REFERENCES khu_vuc(id),
    khu_vuc_moi_id          INTEGER REFERENCES khu_vuc(id),
    thoi_diem               TEXT NOT NULL,
    ly_do                   TEXT NOT NULL,
    nguoi_dieu_chuyen_id    INTEGER NOT NULL REFERENCES nhan_vien(id),
    CHECK (vai_moi IS NOT NULL OR khu_vuc_moi_id IS NOT NULL),
    -- Vai trong ca chỉ là vai thu ngân, cùng miền với phan_ca.vai_thu_ngan (QT-NV-06)
    CHECK (vai_cu  IS NULL OR vai_cu  IN ('Phụ trách bàn', 'Thanh toán', 'Cả hai')),
    CHECK (vai_moi IS NULL OR vai_moi IN ('Phụ trách bàn', 'Thanh toán', 'Cả hai')),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem) IS thoi_diem)
) STRICT;

CREATE TABLE phieu_doi_ca (                                    -- QT-NV-05
    id                  INTEGER PRIMARY KEY,
    so_phieu            TEXT NOT NULL UNIQUE,                  -- DOICA-20261114-01
    phan_ca_xin_id      INTEGER NOT NULL REFERENCES phan_ca(id),
    -- Đổi qua lại: ghi ca của người nhận, người nhận là chủ dòng ca đó.
    -- Nhận ca không đổi lại: ghi người nhận. Hai cột loại trừ nhau vì phan_ca_nhan_id → người nhận.
    phan_ca_nhan_id     INTEGER REFERENCES phan_ca(id),
    nguoi_nhan_id       INTEGER REFERENCES nhan_vien(id),
    ly_do               TEXT NOT NULL,
    -- Xem trg_doi_ca_trang_thai (F1.6.5, KT-69, 70)
    trang_thai          TEXT NOT NULL DEFAULT 'Chờ người nhận'
                        CHECK (trang_thai IN ('Nháp', 'Chờ người nhận', 'Chờ duyệt', 'Đã duyệt', 'Từ chối', 'Đã rút')),
    thoi_diem_lap       TEXT NOT NULL,
    thoi_diem_dong_y    TEXT,                                  -- người nhận đồng ý trên app
    nguoi_duyet_id      INTEGER REFERENCES nhan_vien(id),      -- quản lý ca duyệt hoặc từ chối
    thoi_diem_duyet     TEXT,
    ly_do_tu_choi       TEXT,                                  -- người nhận hoặc quản lý ca từ chối
    thoi_diem_rut       TEXT,
    CHECK ((phan_ca_nhan_id IS NULL) <> (nguoi_nhan_id IS NULL)),
    CHECK (trang_thai NOT IN ('Chờ duyệt', 'Đã duyệt') OR thoi_diem_dong_y IS NOT NULL),
    CHECK (trang_thai <> 'Đã duyệt' OR (nguoi_duyet_id IS NOT NULL AND thoi_diem_duyet IS NOT NULL)),
    CHECK ((trang_thai = 'Từ chối') = (ly_do_tu_choi IS NOT NULL)),
    CHECK ((trang_thai = 'Đã rút') = (thoi_diem_rut IS NOT NULL)),
    CHECK (datetime(thoi_diem_dong_y) IS thoi_diem_dong_y),
    CHECK (datetime(thoi_diem_rut) IS thoi_diem_rut),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem_lap) IS thoi_diem_lap),
    CHECK (datetime(thoi_diem_duyet) IS thoi_diem_duyet)
) STRICT;

CREATE TABLE danh_sach_dong_quan (                             -- QT-NV-04
    id              INTEGER PRIMARY KEY,
    ngay_kd         TEXT NOT NULL UNIQUE,
    nguoi_lap_id    INTEGER NOT NULL REFERENCES nhan_vien(id),
    thoi_diem_lap   TEXT NOT NULL,
    thoi_diem_khoa  TEXT, -- chốt báo cáo ngày hoặc 02:00
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay_kd) IS ngay_kd),
    CHECK (datetime(thoi_diem_lap) IS thoi_diem_lap),
    CHECK (datetime(thoi_diem_khoa) IS thoi_diem_khoa)
) STRICT;

CREATE TABLE dong_dong_quan (                                  -- n–n ngày kinh doanh – nhân viên
    danh_sach_dong_quan_id  INTEGER NOT NULL REFERENCES danh_sach_dong_quan(id),
    nhan_vien_id            INTEGER NOT NULL REFERENCES nhan_vien(id),
    viec_duoc_giao          TEXT NOT NULL CHECK (viec_duoc_giao IN (
                                'Thanh toán bàn cuối', 'Chốt ca', 'Kiểm kê',
                                'Hủy hàng tươi cuối ngày', 'Duyệt và chốt báo cáo')),
    gio_xong                TEXT,
    PRIMARY KEY (danh_sach_dong_quan_id, nhan_vien_id, viec_duoc_giao),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(gio_xong) IS gio_xong)
) STRICT;

CREATE TABLE cham_cong (                                       -- QT-NV-03
    id                      INTEGER PRIMARY KEY,
    phan_ca_id              INTEGER NOT NULL UNIQUE REFERENCES phan_ca(id),
    gio_vao_he_thong        TEXT,                              -- máy ghi, không sửa
    gio_ra_he_thong         TEXT,
    gio_vao                 TEXT,                              -- giờ dùng tính công
    gio_ra                  TEXT,
    la_bo_sung              INTEGER NOT NULL DEFAULT 0 CHECK (la_bo_sung IN (0, 1)),
    nguoi_bo_sung_id        INTEGER REFERENCES nhan_vien(id),
    ly_do_bo_sung           TEXT,
    thoi_diem_bo_sung       TEXT,
    di_muon_phut            INTEGER NOT NULL DEFAULT 0 CHECK (di_muon_phut >= 0),
    ve_som_phut             INTEGER NOT NULL DEFAULT 0 CHECK (ve_som_phut >= 0),
    lam_them_phut           INTEGER NOT NULL DEFAULT 0 CHECK (lam_them_phut >= 0),
    lam_them_da_xac_nhan    INTEGER NOT NULL DEFAULT 0 CHECK (lam_them_da_xac_nhan IN (0, 1)),
    gio_cong_phut           INTEGER CHECK (gio_cong_phut >= 0),
    ghi_chu                 TEXT,                              -- F1.6.7, KT-62
    CHECK (la_bo_sung = 0 OR (nguoi_bo_sung_id IS NOT NULL AND ly_do_bo_sung IS NOT NULL)),
    CHECK (gio_ra IS NULL OR gio_vao IS NULL OR gio_ra > gio_vao),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(gio_vao_he_thong) IS gio_vao_he_thong),
    CHECK (datetime(gio_ra_he_thong) IS gio_ra_he_thong),
    CHECK (datetime(gio_vao) IS gio_vao),
    CHECK (datetime(gio_ra) IS gio_ra),
    CHECK (datetime(thoi_diem_bo_sung) IS thoi_diem_bo_sung)
) STRICT;

-- =====================================================================
-- 3.3. THỰC ĐƠN (TV1, BFD F1.3)
-- =====================================================================

CREATE TABLE nhom_mon (
    id      INTEGER PRIMARY KEY,
    ma      TEXT NOT NULL UNIQUE,
    ten     TEXT NOT NULL,
    loai    TEXT NOT NULL CHECK (loai IN ('Món ăn', 'Đồ uống', 'Khác')),
    thu_tu  INTEGER,
    hien_tren_app INTEGER NOT NULL DEFAULT 1 CHECK (hien_tren_app IN (0, 1)),   -- F1.3.1, F1.8.5 (KT-62)
    dang_dung     INTEGER NOT NULL DEFAULT 1 CHECK (dang_dung IN (0, 1)),
    tao_boi INTEGER REFERENCES nhan_vien(id), tao_luc TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    sua_boi INTEGER REFERENCES nhan_vien(id), sua_luc TEXT,
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(tao_luc) IS tao_luc),
    CHECK (datetime(sua_luc) IS sua_luc)
) STRICT;

CREATE TABLE mon (
    id                      INTEGER PRIMARY KEY,
    ma                      TEXT NOT NULL UNIQUE,              -- M012, D001...
    ten                     TEXT NOT NULL,
    nhom_mon_id             INTEGER NOT NULL REFERENCES nhom_mon(id),
    don_vi_ban              TEXT NOT NULL,
    noi_che_bien            TEXT NOT NULL CHECK (noi_che_bien IN ('Bếp', 'Bếp nướng', 'Bar')),
    thoi_gian_chuan_phut    INTEGER NOT NULL CHECK (thoi_gian_chuan_phut > 0),   -- QT-BG-09
    co_dinh_muc             INTEGER NOT NULL DEFAULT 1 CHECK (co_dinh_muc IN (0, 1)),
    hinh_anh                TEXT,
    mo_ta                   TEXT,                              -- mô tả cho khách trên app (F1.3.2, KT-62)
    an_khoi_ban_chay        INTEGER NOT NULL DEFAULT 0 CHECK (an_khoi_ban_chay IN (0, 1)),   -- QT-BC-06, chỉ chủ quán
    trang_thai              TEXT NOT NULL DEFAULT 'Đang bán'
                            CHECK (trang_thai IN ('Đang bán', 'Tạm ngưng', 'Ngừng kinh doanh')),
    ly_do_tam_ngung         TEXT CHECK (ly_do_tam_ngung IN ('Hết tồn', 'Bếp báo hết', 'Quản lý ca tạm ngưng', 'Lô hết hạn')),
    tao_boi INTEGER REFERENCES nhan_vien(id), tao_luc TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    sua_boi INTEGER REFERENCES nhan_vien(id), sua_luc TEXT,
    CHECK ((trang_thai = 'Tạm ngưng') = (ly_do_tam_ngung IS NOT NULL)),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(tao_luc) IS tao_luc),
    CHECK (datetime(sua_luc) IS sua_luc)
) STRICT;

CREATE TABLE phieu_ban_hanh_gia (
    id              INTEGER PRIMARY KEY,
    so_phieu        TEXT NOT NULL UNIQUE,                      -- BHG-... (đề xuất)
    hieu_luc_tu     TEXT NOT NULL UNIQUE,                      -- mỗi mốc hiệu lực một phiếu
    nguoi_lap_id    INTEGER NOT NULL REFERENCES nhan_vien(id), -- chủ quán lập và ban hành (README §6)
    trang_thai      TEXT NOT NULL DEFAULT 'Nháp' CHECK (trang_thai IN ('Nháp', 'Đã ban hành')),
    ly_do           TEXT,                                      -- bắt buộc khi ban hành (F1.3.3, KT-62)
    ghi_chu         TEXT,
    CHECK (trang_thai = 'Nháp' OR ly_do IS NOT NULL),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(hieu_luc_tu) IS hieu_luc_tu)
) STRICT;

-- n–n phiếu ban hành giá – món. Ngày hiệu lực lấy từ phiếu (phieu_ban_hanh_gia_id → hieu_luc_tu).
CREATE TABLE gia_ban (                                         -- QT-TD-01
    id                      INTEGER PRIMARY KEY,
    phieu_ban_hanh_gia_id   INTEGER NOT NULL REFERENCES phieu_ban_hanh_gia(id),
    mon_id                  INTEGER NOT NULL REFERENCES mon(id),
    gia                     INTEGER NOT NULL CHECK (gia >= 0),
    UNIQUE (phieu_ban_hanh_gia_id, mon_id)
) STRICT;

CREATE TABLE dinh_muc (                                        -- n–n món – nguyên liệu (QT-TD-02)
    id                  INTEGER PRIMARY KEY,
    mon_id              INTEGER NOT NULL REFERENCES mon(id),
    nguyen_lieu_id      INTEGER NOT NULL REFERENCES nguyen_lieu(id),
    luong_dung          REAL NOT NULL CHECK (luong_dung > 0),  -- theo ĐVT kho
    hieu_luc_tu         TEXT NOT NULL,
    hieu_luc_den        TEXT,                                  -- NULL: đang dùng
    nguoi_lap_id        INTEGER NOT NULL REFERENCES nhan_vien(id),
    -- Nháp → Chờ duyệt → Đã duyệt hoặc Từ chối; bếp trưởng rút lại đề xuất thì Chờ duyệt → Nháp
    -- (F1.3.4, KT-67). Chỉ bản Đã duyệt có hiệu lực.
    trang_thai          TEXT NOT NULL DEFAULT 'Nháp'
                        CHECK (trang_thai IN ('Nháp', 'Chờ duyệt', 'Đã duyệt', 'Từ chối')),
    nguoi_duyet_id      INTEGER REFERENCES nhan_vien(id),      -- người duyệt hoặc từ chối
    thoi_diem_duyet     TEXT,
    ly_do_tu_choi       TEXT,
    UNIQUE (mon_id, nguyen_lieu_id, hieu_luc_tu),
    CHECK (hieu_luc_den IS NULL OR hieu_luc_den > hieu_luc_tu),
    CHECK ((trang_thai IN ('Đã duyệt', 'Từ chối')) = (nguoi_duyet_id IS NOT NULL AND thoi_diem_duyet IS NOT NULL)),
    CHECK ((trang_thai = 'Từ chối') = (ly_do_tu_choi IS NOT NULL)),
    CHECK (trang_thai = 'Đã duyệt' OR hieu_luc_den IS NULL),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(hieu_luc_tu) IS hieu_luc_tu),
    CHECK (datetime(hieu_luc_den) IS hieu_luc_den),
    CHECK (datetime(thoi_diem_duyet) IS thoi_diem_duyet)
) STRICT;

CREATE TABLE nhat_ky_trang_thai_mon (
    id              INTEGER PRIMARY KEY,
    mon_id          INTEGER NOT NULL REFERENCES mon(id),
    trang_thai_cu   TEXT NOT NULL,
    trang_thai_moi  TEXT NOT NULL,
    nguyen_nhan     TEXT NOT NULL CHECK (nguyen_nhan IN ('Hết tồn', 'Bếp báo hết', 'Quản lý ca tạm ngưng',
                        'Mở bán lại', 'Nhập hàng', 'Trả tồn giữ', 'Lô hết hạn', 'Chủ quán ngừng kinh doanh')),
    ly_do           TEXT,
    thoi_diem       TEXT NOT NULL,
    nhan_vien_id    INTEGER REFERENCES nhan_vien(id),
    -- Quản lý ca tạm ngưng tay phải ghi lý do và người làm (F1.3.5)
    CHECK (nguyen_nhan <> 'Quản lý ca tạm ngưng' OR (ly_do IS NOT NULL AND nhan_vien_id IS NOT NULL)),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem) IS thoi_diem)
) STRICT;

-- Bếp trưởng đề xuất thời gian chế biến chuẩn, chủ quán duyệt (F1.3.2, README §5.3, QT-BG-09).
-- Duyệt thì trigger ghi số phút mới vào mon.thoi_gian_chuan_phut trong cùng giao dịch.
CREATE TABLE de_xuat_thoi_gian_chuan (
    id                  INTEGER PRIMARY KEY,
    mon_id              INTEGER NOT NULL REFERENCES mon(id),
    phut_hien_tai       INTEGER NOT NULL CHECK (phut_hien_tai > 0),   -- chép từ mon lúc đề xuất
    phut_de_xuat        INTEGER NOT NULL CHECK (phut_de_xuat > 0),
    ly_do               TEXT NOT NULL,                             -- căn cứ, ví dụ số dòng trễ hạn (F1.7.5)
    nguoi_de_xuat_id    INTEGER NOT NULL REFERENCES nhan_vien(id), -- bếp trưởng, người trực máy bếp
    thoi_diem_de_xuat   TEXT NOT NULL,
    trang_thai          TEXT NOT NULL DEFAULT 'Chờ duyệt'
                        CHECK (trang_thai IN ('Chờ duyệt', 'Đã duyệt', 'Từ chối', 'Đã rút')),
    nguoi_duyet_id      INTEGER REFERENCES nhan_vien(id),          -- chủ quán
    thoi_diem_duyet     TEXT,
    ly_do_tu_choi       TEXT,
    CHECK (phut_de_xuat <> phut_hien_tai),
    CHECK ((trang_thai IN ('Đã duyệt', 'Từ chối')) = (nguoi_duyet_id IS NOT NULL AND thoi_diem_duyet IS NOT NULL)),
    CHECK (nguoi_duyet_id IS NULL OR nguoi_duyet_id <> nguoi_de_xuat_id),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem_de_xuat) IS thoi_diem_de_xuat),
    CHECK (datetime(thoi_diem_duyet) IS thoi_diem_duyet)
) STRICT;
-- Mỗi món tối đa một đề xuất đang chờ duyệt
CREATE UNIQUE INDEX ux_de_xuat_tgc_cho ON de_xuat_thoi_gian_chuan (mon_id) WHERE trang_thai = 'Chờ duyệt';

-- =====================================================================
-- 3.4. KHO (TV1, BFD F1.4)
-- =====================================================================

CREATE TABLE nguyen_lieu (                                     -- QT-KH-07
    id                  INTEGER PRIMARY KEY,
    ma                  TEXT NOT NULL UNIQUE,
    ten                 TEXT NOT NULL,
    loai                TEXT NOT NULL CHECK (loai IN ('Tươi trong ngày', 'Có hạn sử dụng', 'Vật tư')),
    dvt_kho             TEXT NOT NULL,
    ton_toi_thieu       REAL CHECK (ton_toi_thieu >= 0),
    kiem_ke_hang_ngay   INTEGER NOT NULL DEFAULT 0 CHECK (kiem_ke_hang_ngay IN (0, 1)),
    nguong_can_han_ngay INTEGER CHECK (nguong_can_han_ngay > 0),   -- QT-KH-09
    gia_von_binh_quan   REAL NOT NULL DEFAULT 0 CHECK (gia_von_binh_quan >= 0),  -- cache, QT-KH-01
    ton_so_sach         REAL NOT NULL DEFAULT 0 CHECK (ton_so_sach >= 0),        -- cache
    luong_dang_giu      REAL NOT NULL DEFAULT 0 CHECK (luong_dang_giu >= 0),     -- cache
    -- Id giao dịch kho cuối cùng đã áp vào ton_so_sach, gia_von_binh_quan (cache). Giá vốn bình quân
    -- chỉ đổi khi áp một giao dịch kho mới, nên không sửa thẳng được (trg_nguyen_lieu_cache)
    gdk_da_ap_id        INTEGER,
    dang_dung           INTEGER NOT NULL DEFAULT 1 CHECK (dang_dung IN (0, 1)),
    tao_boi INTEGER REFERENCES nhan_vien(id), tao_luc TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    sua_boi INTEGER REFERENCES nhan_vien(id), sua_luc TEXT,
    -- Không để tồn sổ sách nhỏ hơn lượng đang giữ (QT-KH-03). Cho sai số 0,0005
    -- vì số thực; các trigger cache luôn làm tròn 3 chữ số.
    CHECK (luong_dang_giu <= ton_so_sach + 0.0005),
    CHECK (nguong_can_han_ngay IS NULL OR loai = 'Có hạn sử dụng'),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(tao_luc) IS tao_luc),
    CHECK (datetime(sua_luc) IS sua_luc)
) STRICT;

CREATE TABLE quy_doi_dvt (
    nguyen_lieu_id  INTEGER NOT NULL REFERENCES nguyen_lieu(id),
    dvt_nhap        TEXT NOT NULL,                             -- két, thùng
    he_so           REAL NOT NULL CHECK (he_so > 0),           -- 1 két = 24 chai
    PRIMARY KEY (nguyen_lieu_id, dvt_nhap)
) STRICT;

CREATE TABLE nha_cung_cap (
    id          INTEGER PRIMARY KEY,
    ma          TEXT NOT NULL UNIQUE,
    ten         TEXT NOT NULL,
    sdt         TEXT,
    dia_chi     TEXT,
    nguoi_lien_he TEXT,                                        -- F1.4.2, KT-62
    ghi_chu     TEXT,
    dang_dung   INTEGER NOT NULL DEFAULT 1 CHECK (dang_dung IN (0, 1)),
    tao_boi INTEGER REFERENCES nhan_vien(id), tao_luc TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    sua_boi INTEGER REFERENCES nhan_vien(id), sua_luc TEXT,
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(tao_luc) IS tao_luc),
    CHECK (datetime(sua_luc) IS sua_luc)
) STRICT;

CREATE TABLE ncc_nguyen_lieu (
    nha_cung_cap_id INTEGER NOT NULL REFERENCES nha_cung_cap(id),
    nguyen_lieu_id  INTEGER NOT NULL REFERENCES nguyen_lieu(id),
    gia_gan_nhat    INTEGER CHECK (gia_gan_nhat >= 0),
    PRIMARY KEY (nha_cung_cap_id, nguyen_lieu_id)
) STRICT;

-- Lô xác định bằng khóa tự nhiên (nguyen_lieu_id, ma_lo). Các bảng khác tham chiếu lô bằng
-- cặp này, nên không có phụ thuộc lô → nguyên liệu nằm ngoài khóa (BCNF).
CREATE TABLE lo_hang (                                         -- QT-KH-07..10
    nguyen_lieu_id  INTEGER NOT NULL REFERENCES nguyen_lieu(id),
    ma_lo           TEXT NOT NULL,
    dong_nhap_id    INTEGER UNIQUE REFERENCES dong_nhap(id),   -- mỗi dòng nhập tạo một lô; NULL: lô tồn đầu kỳ
    han_su_dung     TEXT NOT NULL,
    ngay_san_xuat   TEXT,
    so_luong_nhap   REAL NOT NULL CHECK (so_luong_nhap > 0),
    ton_lo          REAL NOT NULL DEFAULT 0 CHECK (ton_lo >= 0),   -- cache
    trang_thai      TEXT NOT NULL DEFAULT 'Bình thường'
                    CHECK (trang_thai IN ('Bình thường', 'Cận hạn', 'Hết hạn')),
    PRIMARY KEY (nguyen_lieu_id, ma_lo),
    -- Mã lô là nhãn để tra, không suy ngày hay mặt hàng từ mã (KT-25): hạn dùng, ngày nhập đọc ở cột.
    -- Viết hoa, không khoảng trắng thừa, để một lô không thành hai mã
    CHECK (ma_lo <> '' AND ma_lo = upper(trim(ma_lo))),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(han_su_dung) IS han_su_dung),
    CHECK (date(ngay_san_xuat) IS ngay_san_xuat)
) STRICT;

CREATE INDEX ix_lo_fefo ON lo_hang (nguyen_lieu_id, han_su_dung);   -- QT-KH-08

CREATE TABLE phieu_de_nghi_nhap (                              -- F1.4.3
    id              INTEGER PRIMARY KEY,
    so_phieu        TEXT NOT NULL UNIQUE,                      -- DNN-... (đề xuất)
    nguoi_lap_id    INTEGER NOT NULL REFERENCES nhan_vien(id),
    thoi_diem_lap   TEXT NOT NULL,
    ngay_can_hang   TEXT NOT NULL,
    trang_thai      TEXT NOT NULL DEFAULT 'Mới' CHECK (trang_thai IN ('Mới', 'Đã đặt hàng', 'Đã nhận', 'Hủy')),
    ghi_chu         TEXT,                                      -- ghi chú chung (F1.4.3, KT-62)
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem_lap) IS thoi_diem_lap),
    CHECK (date(ngay_can_hang) IS ngay_can_hang)
) STRICT;

CREATE TABLE dong_de_nghi_nhap (
    phieu_de_nghi_nhap_id   INTEGER NOT NULL REFERENCES phieu_de_nghi_nhap(id),
    nguyen_lieu_id          INTEGER NOT NULL REFERENCES nguyen_lieu(id),
    so_luong                REAL NOT NULL CHECK (so_luong > 0),
    ghi_chu                 TEXT,
    PRIMARY KEY (phieu_de_nghi_nhap_id, nguyen_lieu_id)
) STRICT;

CREATE TABLE phieu_nhap (                                      -- F1.4.4
    id                  INTEGER PRIMARY KEY,
    so_phieu            TEXT NOT NULL UNIQUE,                  -- PN-20261114-02
    ngay_kd             TEXT NOT NULL,
    thoi_diem           TEXT NOT NULL,
    nha_cung_cap_id     INTEGER NOT NULL REFERENCES nha_cung_cap(id),
    phieu_de_nghi_nhap_id INTEGER REFERENCES phieu_de_nghi_nhap(id),   -- đề nghị nhập được đáp ứng (KT-62)
    so_phieu_giao       TEXT,
    nguoi_lap_id        INTEGER NOT NULL REFERENCES nhan_vien(id),
    tong_tien           INTEGER NOT NULL DEFAULT 0 CHECK (tong_tien >= 0),   -- cache
    ghi_chu             TEXT,
    -- Nháp → Đã nhập kho (F1.4.4, KT-68). Chuyển Đã nhập kho thì trigger trg_phieu_nhap_ghi_so ghi sổ cái
    -- mọi dòng; bản nháp không đổi tồn.
    trang_thai          TEXT NOT NULL DEFAULT 'Nháp' CHECK (trang_thai IN ('Nháp', 'Đã nhập kho')),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay_kd) IS ngay_kd),
    CHECK (datetime(thoi_diem) IS thoi_diem)
) STRICT;

CREATE TABLE dong_nhap (                                       -- n–n phiếu nhập – nguyên liệu
    id                  INTEGER PRIMARY KEY,
    phieu_nhap_id       INTEGER NOT NULL REFERENCES phieu_nhap(id),
    nguyen_lieu_id      INTEGER NOT NULL REFERENCES nguyen_lieu(id),
    dvt_nhap            TEXT NOT NULL,
    so_luong_giao       REAL NOT NULL CHECK (so_luong_giao > 0),
    so_luong_tra_lai    REAL NOT NULL DEFAULT 0 CHECK (so_luong_tra_lai >= 0),   -- QT-KH-02
    he_so_quy_doi       REAL NOT NULL DEFAULT 1 CHECK (he_so_quy_doi > 0),   -- chép từ quy_doi_dvt lúc nhập
    don_gia             INTEGER NOT NULL CHECK (don_gia >= 0),            -- theo ĐVT nhập
    -- Số lượng nhập, số lượng theo ĐVT kho, thành tiền: xem v_dong_nhap.
    -- Mã lô, hạn sử dụng của hàng có hạn nằm ở lo_hang (lo_hang.dong_nhap_id).
    ghi_chu             TEXT,
    -- Bếp hoặc bar xác nhận đã nhận hàng của trạm mình trong ngày (F1.4.4, README §5.3).
    -- Chỉ là xác nhận, không đổi tồn: tồn đã ghi lúc thủ kho lưu phiếu.
    nguoi_nhan_id       INTEGER REFERENCES nhan_vien(id),
    thoi_diem_nhan      TEXT,
    CHECK (so_luong_tra_lai < so_luong_giao),
    CHECK ((nguoi_nhan_id IS NULL) = (thoi_diem_nhan IS NULL)),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem_nhan) IS thoi_diem_nhan)
) STRICT;

CREATE TABLE phieu_xuat (                                      -- F1.4.5..F1.4.9
    id                  INTEGER PRIMARY KEY,
    so_phieu            TEXT NOT NULL UNIQUE,                  -- HH-, HC-, XD-, XH-, TNCC-
    loai                TEXT NOT NULL CHECK (loai IN ('Hủy hàng hỏng', 'Hủy hết hạn',
                            'Hủy hàng tươi cuối ngày', 'Trả nhà cung cấp', 'Xuất vật tư decor')),
    ngay_kd             TEXT NOT NULL,
    thoi_diem_lap       TEXT NOT NULL,
    nguoi_lap_id        INTEGER REFERENCES nhan_vien(id),      -- NULL: hệ thống lập phiếu decor
    nha_cung_cap_id     INTEGER REFERENCES nha_cung_cap(id),
    viec_decor_id       INTEGER REFERENCES viec_decor(id),
    phieu_nhap_id       INTEGER REFERENCES phieu_nhap(id),     -- phiếu nhập gốc của hàng trả NCC (KT-62)
    ly_do               TEXT,
    -- Nháp → Chờ xác nhận → Đã xác nhận hoặc Đã hủy. Chờ xác nhận → Nháp khi người lập rút lại sửa,
    -- hoặc khi quản lý ca trả lại thủ kho sửa (ghi lý do, người, giờ trả lại) (F1.4.6, F1.4.7, KT-68, 69).
    trang_thai          TEXT NOT NULL DEFAULT 'Chờ xác nhận'
                        CHECK (trang_thai IN ('Nháp', 'Chờ xác nhận', 'Đã xác nhận', 'Đã hủy')),
    nguoi_xac_nhan_id   INTEGER REFERENCES nhan_vien(id),
    thoi_diem_xac_nhan  TEXT,
    ly_do_tra_lai       TEXT,                                  -- lần trả lại gần nhất
    nguoi_tra_lai_id    INTEGER REFERENCES nhan_vien(id),
    thoi_diem_tra_lai   TEXT,
    tong_gia_tri        INTEGER NOT NULL DEFAULT 0 CHECK (tong_gia_tri >= 0),   -- cache
    CHECK ((loai = 'Trả nhà cung cấp') = (nha_cung_cap_id IS NOT NULL)),
    CHECK ((loai = 'Xuất vật tư decor') = (viec_decor_id IS NOT NULL)),
    CHECK (loai = 'Trả nhà cung cấp' OR phieu_nhap_id IS NULL),
    CHECK (trang_thai <> 'Đã xác nhận' OR nguoi_xac_nhan_id IS NOT NULL),
    CHECK ((ly_do_tra_lai IS NULL) = (nguoi_tra_lai_id IS NULL) AND (ly_do_tra_lai IS NULL) = (thoi_diem_tra_lai IS NULL)),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay_kd) IS ngay_kd),
    CHECK (datetime(thoi_diem_lap) IS thoi_diem_lap),
    CHECK (datetime(thoi_diem_xac_nhan) IS thoi_diem_xac_nhan),
    CHECK (datetime(thoi_diem_tra_lai) IS thoi_diem_tra_lai)
) STRICT;

CREATE TABLE dong_xuat (                                       -- n–n phiếu xuất – nguyên liệu
    id                  INTEGER PRIMARY KEY,
    phieu_xuat_id       INTEGER NOT NULL REFERENCES phieu_xuat(id),
    nguyen_lieu_id      INTEGER NOT NULL REFERENCES nguyen_lieu(id),
    ma_lo               TEXT,                                  -- chỉ hàng có hạn sử dụng
    so_luong_de_xuat    REAL CHECK (so_luong_de_xuat >= 0),    -- theo danh mục vật tư decor
    so_luong            REAL NOT NULL CHECK (so_luong > 0),
    ly_do_chenh         TEXT,                                  -- QT-KH-12
    gia_von             REAL NOT NULL CHECK (gia_von >= 0),    -- giá trị dòng: xem v_dong_xuat
    -- KT-62: lý do của từng dòng hủy hỏng hoặc trả NCC (F1.4.5, F1.4.6); số cân thực tế của dòng hủy hàng
    -- tươi (F1.4.8; lệch sổ sách thì phần lệch ghi ở kiểm kê); nguồn của dòng vật tư decor (F1.4.9).
    ly_do               TEXT,
    so_can_thuc_te      REAL CHECK (so_can_thuc_te >= 0),
    nguon               TEXT CHECK (nguon IN ('Gói decor', 'Phụ kiện thêm')),
    FOREIGN KEY (nguyen_lieu_id, ma_lo) REFERENCES lo_hang(nguyen_lieu_id, ma_lo),
    CHECK (so_luong_de_xuat IS NULL OR so_luong <= so_luong_de_xuat OR ly_do_chenh IS NOT NULL)
) STRICT;

CREATE TABLE bien_ban_kiem_ke (                                -- F1.4.10
    id                  INTEGER PRIMARY KEY,
    so_bien_ban         TEXT NOT NULL UNIQUE,                  -- KK-... (đề xuất)
    ngay_kd             TEXT NOT NULL,
    loai                TEXT NOT NULL CHECK (loai IN ('Cuối ngày', 'Toàn bộ', 'Giữa ca')),
    thoi_diem_bat_dau   TEXT NOT NULL,
    nguoi_lap_id        INTEGER NOT NULL REFERENCES nhan_vien(id),
    nguoi_ra_soat_id    INTEGER REFERENCES nhan_vien(id),
    thoi_diem_ra_soat   TEXT,
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay_kd) IS ngay_kd),
    CHECK (datetime(thoi_diem_bat_dau) IS thoi_diem_bat_dau),
    CHECK (datetime(thoi_diem_ra_soat) IS thoi_diem_ra_soat)
) STRICT;

CREATE TABLE dong_kiem_ke (                                    -- n–n biên bản – nguyên liệu (QT-KH-04)
    id                  INTEGER PRIMARY KEY,
    bien_ban_kiem_ke_id INTEGER NOT NULL REFERENCES bien_ban_kiem_ke(id),
    nguyen_lieu_id      INTEGER NOT NULL REFERENCES nguyen_lieu(id),
    ma_lo               TEXT,                                  -- đếm theo lô thì ghi lô
    ton_so_sach         REAL NOT NULL CHECK (ton_so_sach >= 0),   -- chụp lúc đếm
    luong_da_ra_mon     REAL NOT NULL DEFAULT 0 CHECK (luong_da_ra_mon >= 0),
    so_thuc_te          REAL NOT NULL CHECK (so_thuc_te >= 0),   -- chênh lệch: xem v_dong_kiem_ke
    gia_tri_chenh_lech  INTEGER NOT NULL DEFAULT 0,            -- theo giá vốn bình quân lúc đếm
    vuot_nguong         INTEGER NOT NULL DEFAULT 0 CHECK (vuot_nguong IN (0, 1)),
    ly_do               TEXT,
    nguoi_dem_id        INTEGER NOT NULL REFERENCES nhan_vien(id),
    thoi_diem_dem       TEXT NOT NULL,
    -- NULL khi không lệch. Chờ duyệt → Đã duyệt, hoặc → Đếm lại khi người duyệt từ chối (ghi lý do,
    -- người, giờ) rồi người đếm đếm lại → Chờ duyệt (F1.4.10, KT-69).
    trang_thai          TEXT CHECK (trang_thai IN ('Chờ duyệt', 'Đã duyệt', 'Đếm lại')),
    nguoi_duyet_id      INTEGER REFERENCES nhan_vien(id),      -- người duyệt hoặc người trả về đếm lại
    thoi_diem_duyet     TEXT,
    ly_do_tu_choi       TEXT,
    FOREIGN KEY (nguyen_lieu_id, ma_lo) REFERENCES lo_hang(nguyen_lieu_id, ma_lo),
    CHECK (nguoi_duyet_id IS NULL OR nguoi_duyet_id <> nguoi_dem_id),
    CHECK (trang_thai IS NOT 'Đếm lại' OR (ly_do_tu_choi IS NOT NULL AND nguoi_duyet_id IS NOT NULL)),
    CHECK (round(so_thuc_te - (ton_so_sach - luong_da_ra_mon), 3) = 0 OR (ly_do IS NOT NULL AND trang_thai IS NOT NULL)),
    CHECK (trang_thai IS NOT 'Đã duyệt' OR nguoi_duyet_id IS NOT NULL),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem_dem) IS thoi_diem_dem),
    CHECK (datetime(thoi_diem_duyet) IS thoi_diem_duyet)
) STRICT;

CREATE TABLE phieu_dieu_chinh (                              -- F1.4.15, phần đầu
    id                  INTEGER PRIMARY KEY,
    so_phieu            TEXT NOT NULL UNIQUE,                  -- ĐC-20261114-01
    loai                TEXT NOT NULL CHECK (loai IN ('Kiểm kê', 'Sửa phiếu nhập', 'Sửa phiếu xuất')),
    dong_kiem_ke_id     INTEGER UNIQUE REFERENCES dong_kiem_ke(id),
    phieu_nhap_id       INTEGER REFERENCES phieu_nhap(id),
    phieu_xuat_id       INTEGER REFERENCES phieu_xuat(id),     -- phiếu trả NCC hoặc phiếu hủy
    ly_do               TEXT NOT NULL,
    nguoi_lap_id        INTEGER NOT NULL REFERENCES nhan_vien(id),
    nguoi_duyet_id      INTEGER REFERENCES nhan_vien(id),      -- bắt buộc với loại Kiểm kê
    thoi_diem           TEXT NOT NULL,
    ngay_kd             TEXT NOT NULL,                         -- ngày phát sinh (QT-BC-04)
    -- Nháp → Đã ghi sổ (F1.4.15, KT-68). Sổ cái chỉ nhận giao dịch của dòng thuộc phiếu Đã ghi sổ.
    trang_thai          TEXT NOT NULL DEFAULT 'Nháp' CHECK (trang_thai IN ('Nháp', 'Đã ghi sổ')),
    CHECK ((loai = 'Kiểm kê') = (dong_kiem_ke_id IS NOT NULL)),
    CHECK ((loai = 'Sửa phiếu nhập') = (phieu_nhap_id IS NOT NULL)),
    CHECK ((loai = 'Sửa phiếu xuất') = (phieu_xuat_id IS NOT NULL)),
    CHECK (loai <> 'Kiểm kê' OR nguoi_duyet_id IS NOT NULL),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem) IS thoi_diem),
    CHECK (date(ngay_kd) IS ngay_kd)
) STRICT;

-- Nguyên liệu và lô của dòng suy ra từ chứng từ gốc: dòng nhập (lô qua lo_hang.dong_nhap_id),
-- dòng xuất, hoặc dòng kiểm kê của phiếu. Không lưu lại để tránh dong_nhap_id → nguyen_lieu_id.
-- Thay đổi tồn = sau − trước (nhập, kiểm kê) hoặc trước − sau (xuất): xem v_dong_dieu_chinh.
CREATE TABLE dong_dieu_chinh (                                 -- n–n phiếu điều chỉnh – dòng chứng từ gốc
    id                  INTEGER PRIMARY KEY,
    phieu_dieu_chinh_id INTEGER NOT NULL REFERENCES phieu_dieu_chinh(id),
    dong_nhap_id        INTEGER REFERENCES dong_nhap(id),      -- dòng gốc khi sửa phiếu nhập
    dong_xuat_id        INTEGER REFERENCES dong_xuat(id),      -- dòng gốc khi sửa phiếu xuất
    -- Chỉ phiếu Kiểm kê, khi dòng kiểm kê đếm cả nguyên liệu (không ghi lô): lô được điều chỉnh
    ma_lo               TEXT,
    so_luong_truoc      REAL NOT NULL,                         -- số trên chứng từ gốc; kiểm kê: tồn sổ sách
    so_luong_sau        REAL NOT NULL CHECK (so_luong_sau >= 0),
    don_gia_truoc       REAL,                                  -- theo ĐVT kho, chỉ khi sửa đơn giá nhập
    don_gia_sau         REAL CHECK (don_gia_sau >= 0),
    ly_do               TEXT,
    -- Mỗi dòng sửa đúng một thứ: số lượng hoặc đơn giá, để mỗi dòng sinh đúng một giao dịch kho
    CHECK ((round(so_luong_sau - so_luong_truoc, 3) <> 0) <> (don_gia_sau IS NOT NULL)),
    CHECK ((don_gia_truoc IS NULL) = (don_gia_sau IS NULL)),
    CHECK (dong_nhap_id IS NULL OR dong_xuat_id IS NULL),
    CHECK (ma_lo IS NULL OR (dong_nhap_id IS NULL AND dong_xuat_id IS NULL))
) STRICT;

CREATE TABLE giu_ton (                                         -- n–n dòng order – nguyên liệu (QT-KH-06)
    dong_order_id       INTEGER NOT NULL REFERENCES dong_order(id),
    nguyen_lieu_id      INTEGER NOT NULL REFERENCES nguyen_lieu(id),
    luong_moi_don_vi    REAL NOT NULL CHECK (luong_moi_don_vi > 0),   -- định mức chép lúc gửi món
    luong_giu           REAL NOT NULL CHECK (luong_giu > 0),
    luong_da_tra        REAL NOT NULL DEFAULT 0 CHECK (luong_da_tra >= 0),
    luong_da_xuat       REAL NOT NULL DEFAULT 0 CHECK (luong_da_xuat >= 0),   -- lượng còn giữ: xem v_giu_ton
    thoi_diem_giu       TEXT NOT NULL,
    PRIMARY KEY (dong_order_id, nguyen_lieu_id),
    CHECK (round(luong_giu - luong_da_tra - luong_da_xuat, 3) >= 0),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem_giu) IS thoi_diem_giu)
) STRICT;

CREATE INDEX ix_giu_ton_nguyen_lieu ON giu_ton (nguyen_lieu_id);

CREATE TABLE giao_dich_kho (                                   -- sổ cái kho, chỉ thêm (YC-KH-05)
    id                  INTEGER PRIMARY KEY,
    thoi_diem           TEXT NOT NULL,
    ngay_kd             TEXT NOT NULL,
    nguyen_lieu_id      INTEGER NOT NULL REFERENCES nguyen_lieu(id),
    ma_lo               TEXT,                                  -- chỉ hàng có hạn sử dụng
    loai                TEXT NOT NULL CHECK (loai IN ('Tồn đầu kỳ', 'Nhập', 'Xuất bán', 'Xuất hao hụt',
                            'Xuất hủy', 'Trả NCC', 'Xuất decor', 'Điều chỉnh', 'Điều chỉnh giá', 'Hoàn nhập')),
    so_luong            REAL NOT NULL,                         -- nhập dương, xuất âm; Điều chỉnh giá: 0
    gia_von             REAL NOT NULL CHECK (gia_von >= 0),    -- đơn giá vốn theo ĐVT kho; giá trị: xem v_the_kho
    gia_tri_dieu_chinh  INTEGER NOT NULL DEFAULT 0,            -- chỉ loại Điều chỉnh giá (F1.4.15)
    -- Dòng nhập, dòng xuất, dòng điều chỉnh mỗi dòng sinh đúng một giao dịch (UNIQUE), nên là
    -- khóa ứng viên: phụ thuộc dòng nguồn → nguyên liệu, lô không vi phạm BCNF.
    dong_nhap_id        INTEGER UNIQUE REFERENCES dong_nhap(id),
    dong_xuat_id        INTEGER UNIQUE REFERENCES dong_xuat(id),
    dong_dieu_chinh_id  INTEGER UNIQUE REFERENCES dong_dieu_chinh(id),
    dong_hoa_don_id     INTEGER REFERENCES dong_hoa_don(id),   -- một dòng hóa đơn trừ nhiều nguyên liệu, nhiều lô
    huy_mon_id          INTEGER REFERENCES huy_mon(id),
    dong_hoan_id        INTEGER REFERENCES dong_hoan(id),
    nhan_vien_id        INTEGER REFERENCES nhan_vien(id),
    FOREIGN KEY (nguyen_lieu_id, ma_lo) REFERENCES lo_hang(nguyen_lieu_id, ma_lo),
    -- Dấu của số lượng đúng với loại giao dịch
    CHECK ((loai IN ('Tồn đầu kỳ', 'Nhập', 'Hoàn nhập') AND so_luong > 0)
        OR (loai IN ('Xuất bán', 'Xuất hao hụt', 'Xuất hủy', 'Trả NCC', 'Xuất decor') AND so_luong < 0)
        OR (loai = 'Điều chỉnh' AND so_luong <> 0)
        OR (loai = 'Điều chỉnh giá' AND so_luong = 0 AND gia_tri_dieu_chinh <> 0)),
    CHECK (loai = 'Điều chỉnh giá' OR gia_tri_dieu_chinh = 0),
    -- Đúng một chứng từ nguồn, và khớp với loại (Tồn đầu kỳ không có nguồn)
    CHECK ((dong_nhap_id IS NOT NULL) + (dong_xuat_id IS NOT NULL) + (dong_dieu_chinh_id IS NOT NULL)
         + (dong_hoa_don_id IS NOT NULL) + (huy_mon_id IS NOT NULL) + (dong_hoan_id IS NOT NULL)
         = (loai <> 'Tồn đầu kỳ')),
    CHECK (loai <> 'Nhập'         OR dong_nhap_id IS NOT NULL),
    CHECK (loai NOT IN ('Xuất hủy', 'Trả NCC', 'Xuất decor') OR dong_xuat_id IS NOT NULL),
    CHECK (loai NOT IN ('Điều chỉnh', 'Điều chỉnh giá') OR dong_dieu_chinh_id IS NOT NULL),
    CHECK (loai <> 'Xuất bán'     OR dong_hoa_don_id IS NOT NULL),
    CHECK (loai <> 'Xuất hao hụt' OR huy_mon_id IS NOT NULL),
    CHECK (loai <> 'Hoàn nhập'    OR dong_hoan_id IS NOT NULL),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem) IS thoi_diem),
    CHECK (date(ngay_kd) IS ngay_kd)
) STRICT;

CREATE INDEX ix_gdk_the_kho ON giao_dich_kho (nguyen_lieu_id, ngay_kd, id);
CREATE INDEX ix_gdk_lo ON giao_dich_kho (nguyen_lieu_id, ma_lo);

CREATE TABLE nhat_ky_het_ton (                                 -- F1.4.14, QT-KH-05
    id                  INTEGER PRIMARY KEY,
    nguyen_lieu_id      INTEGER NOT NULL REFERENCES nguyen_lieu(id),
    ngay_kd             TEXT NOT NULL,
    thoi_diem_het       TEXT NOT NULL,
    thoi_diem_co_lai    TEXT,
    CHECK (thoi_diem_co_lai IS NULL OR thoi_diem_co_lai >= thoi_diem_het),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay_kd) IS ngay_kd),
    CHECK (datetime(thoi_diem_het) IS thoi_diem_het),
    CHECK (datetime(thoi_diem_co_lai) IS thoi_diem_co_lai)
) STRICT;

-- =====================================================================
-- 3.5. BÀN, ĐẶT BÀN VÀ DECOR (TV1, BFD F1.1)
-- =====================================================================

CREATE TABLE dat_ban (                                         -- F1.1.2, F1.1.5, F1.8.4
    id                      INTEGER PRIMARY KEY,
    so_phieu                TEXT NOT NULL UNIQUE,              -- DP-20261110-07 (VIP), DB-... (thường)
    loai                    TEXT NOT NULL DEFAULT 'Đặt trước' CHECK (loai IN ('Đặt trước', 'Danh sách chờ')),
    kenh                    TEXT NOT NULL CHECK (kenh IN ('Tại quầy', 'Điện thoại', 'Zalo', 'Web')),
    -- Loại bàn khách yêu cầu, chỉ ghi khi chưa có bàn và chưa có khu mong muốn. Có bàn hoặc khu thì
    -- loại bàn suy từ khu (ban_id → loai_xep, khu_vuc_mong_muon_id → loai_xep) nên không lưu lại.
    -- Loại bàn hiệu lực, quyết định ai xác nhận và xếp (QT-BG-01): xem v_dat_ban.loai_ban
    loai_ban_yeu_cau        TEXT CHECK (loai_ban_yeu_cau IN ('Thường', 'VIP')),
    tai_khoan_khach_id      INTEGER REFERENCES tai_khoan_khach(id),   -- thành viên đã đăng nhập, nếu có
    ten_khach               TEXT,
    sdt_khach               TEXT,
    so_khach                INTEGER NOT NULL CHECK (so_khach > 0),
    khu_vuc_mong_muon_id    INTEGER REFERENCES khu_vuc(id),
    goi_decor_mong_muon_id  INTEGER REFERENCES goi_decor(id),  -- gói khách chọn khi đặt phòng VIP trên web (F1.8.4)
    gio_hen                 TEXT NOT NULL,
    ban_id                  INTEGER REFERENCES ban(id),
    chan_tu                 TEXT,                              -- khung chặn trùng [chan_tu, chan_den)
    chan_den                TEXT,
    trang_thai              TEXT NOT NULL CHECK (trang_thai IN ('Chờ xác nhận', 'Bị từ chối', 'Chờ đến',
                                'Đã nhận bàn', 'Đã hủy', 'Không đến')),
    thoi_diem_gui           TEXT NOT NULL,
    nguoi_tiep_nhan_id      INTEGER REFERENCES nhan_vien(id),
    nguoi_xac_nhan_id       INTEGER REFERENCES nhan_vien(id),
    thoi_diem_xac_nhan      TEXT,
    ly_do_tu_choi           TEXT,
    thoi_diem_huy           TEXT,
    ben_huy                 TEXT CHECK (ben_huy IN ('Khách', 'Hệ thống', 'Nhân viên')),
    ly_do_huy               TEXT,
    ghi_chu                 TEXT,
    -- Đặt qua web không cần tài khoản nhưng phải có họ tên và số điện thoại (QT-KQ-07)
    CHECK (kenh <> 'Web' OR (ten_khach IS NOT NULL AND sdt_khach IS NOT NULL)),
    CHECK (trang_thai <> 'Bị từ chối' OR ly_do_tu_choi IS NOT NULL),
    CHECK (trang_thai <> 'Đã hủy' OR (thoi_diem_huy IS NOT NULL AND ben_huy IS NOT NULL)),
    CHECK (trang_thai NOT IN ('Chờ đến', 'Đã nhận bàn') OR loai = 'Danh sách chờ' OR ban_id IS NOT NULL),
    CHECK (chan_tu IS NULL OR chan_den > chan_tu),
    CHECK ((loai_ban_yeu_cau IS NULL) = (ban_id IS NOT NULL OR khu_vuc_mong_muon_id IS NOT NULL)),
    -- Gói decor chỉ đi kèm đặt trước phòng VIP (QT-BG-10); loại VIP kiểm bằng trg_dat_ban_loai_them, _sua
    CHECK (goi_decor_mong_muon_id IS NULL OR loai = 'Đặt trước'),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(gio_hen) IS gio_hen),
    CHECK (datetime(chan_tu) IS chan_tu),
    CHECK (datetime(chan_den) IS chan_den),
    CHECK (datetime(thoi_diem_gui) IS thoi_diem_gui),
    CHECK (datetime(thoi_diem_xac_nhan) IS thoi_diem_xac_nhan),
    CHECK (datetime(thoi_diem_huy) IS thoi_diem_huy)
) STRICT;

CREATE INDEX ix_dat_ban_ban ON dat_ban (ban_id, chan_tu);

CREATE TABLE goi_decor (                                       -- F1.1.9
    id                          INTEGER PRIMARY KEY,
    ma                          TEXT NOT NULL UNIQUE,
    ten                         TEXT NOT NULL,
    noi_dung                    TEXT,
    gia                         INTEGER NOT NULL CHECK (gia >= 0),
    dat_truoc_toi_thieu_gio     INTEGER NOT NULL CHECK (dat_truoc_toi_thieu_gio >= 0),   -- QT-BG-10
    thoi_gian_chuan_bi_phut     INTEGER NOT NULL CHECK (thoi_gian_chuan_bi_phut > 0),
    dang_dung                   INTEGER NOT NULL DEFAULT 1 CHECK (dang_dung IN (0, 1)),
    tao_boi INTEGER REFERENCES nhan_vien(id), tao_luc TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    sua_boi INTEGER REFERENCES nhan_vien(id), sua_luc TEXT,
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(tao_luc) IS tao_luc),
    CHECK (datetime(sua_luc) IS sua_luc)
) STRICT;

CREATE TABLE vat_tu_goi (                                      -- n–n gói decor – vật tư (QT-KH-12)
    goi_decor_id        INTEGER NOT NULL REFERENCES goi_decor(id),
    nguyen_lieu_id      INTEGER NOT NULL REFERENCES nguyen_lieu(id),
    so_luong_moi_lan    REAL NOT NULL CHECK (so_luong_moi_lan > 0),
    PRIMARY KEY (goi_decor_id, nguyen_lieu_id)
) STRICT;

CREATE TABLE hang_muc_goi_decor (                            -- hạng mục mẫu để tự tạo việc decor (QT-BG-12)
    goi_decor_id    INTEGER NOT NULL REFERENCES goi_decor(id),
    thu_tu          INTEGER NOT NULL,
    noi_dung        TEXT NOT NULL,                             -- được dùng {chu}, {mau} để điền theo yêu cầu
    PRIMARY KEY (goi_decor_id, thu_tu)
) STRICT;

CREATE TABLE phu_kien_decor (                                  -- F1.1.10
    id                  INTEGER PRIMARY KEY,
    ma                  TEXT NOT NULL UNIQUE,
    ten                 TEXT NOT NULL,
    gia                 INTEGER NOT NULL CHECK (gia >= 0),
    don_vi              TEXT NOT NULL DEFAULT 'cái',           -- F1.1.10, KT-62
    nguyen_lieu_id      INTEGER REFERENCES nguyen_lieu(id),    -- vật tư tiêu hao kèm theo
    so_luong_vat_tu     REAL CHECK (so_luong_vat_tu > 0),
    dang_dung           INTEGER NOT NULL DEFAULT 1 CHECK (dang_dung IN (0, 1)),
    tao_boi INTEGER REFERENCES nhan_vien(id), tao_luc TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    sua_boi INTEGER REFERENCES nhan_vien(id), sua_luc TEXT,
    CHECK ((nguyen_lieu_id IS NULL) = (so_luong_vat_tu IS NULL)),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(tao_luc) IS tao_luc),
    CHECK (datetime(sua_luc) IS sua_luc)
) STRICT;

CREATE TABLE yeu_cau_decor (                                   -- QT-BG-10, 11
    id                      INTEGER PRIMARY KEY,
    so_phieu                TEXT NOT NULL UNIQUE,              -- YCD-20261110-07
    dat_ban_id              INTEGER NOT NULL UNIQUE REFERENCES dat_ban(id),
    goi_decor_id            INTEGER NOT NULL REFERENCES goi_decor(id),
    dip                     TEXT,
    chu_the_hien            TEXT,
    mau_chu_dao             TEXT,
    ghi_chu                 TEXT,
    gio_phai_xong           TEXT NOT NULL,                     -- giờ hẹn − 30 phút
    gio_bat_dau_chuan_bi    TEXT NOT NULL,
    phi_decor               INTEGER NOT NULL CHECK (phi_decor >= 0),
    tien_coc                INTEGER NOT NULL CHECK (tien_coc >= 0),   -- 50% phí decor
    han_coc                 TEXT NOT NULL,
    trang_thai              TEXT NOT NULL DEFAULT 'Chờ cọc'
                            CHECK (trang_thai IN ('Chờ cọc', 'Đã xác nhận', 'Đang làm', 'Hoàn tất', 'Đã hủy')),
    nguoi_tao_id            INTEGER NOT NULL REFERENCES nhan_vien(id),
    thoi_diem_tao           TEXT NOT NULL,
    CHECK (gio_bat_dau_chuan_bi < gio_phai_xong),
    CHECK (han_coc <= gio_bat_dau_chuan_bi),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(gio_phai_xong) IS gio_phai_xong),
    CHECK (datetime(gio_bat_dau_chuan_bi) IS gio_bat_dau_chuan_bi),
    CHECK (datetime(han_coc) IS han_coc),
    CHECK (datetime(thoi_diem_tao) IS thoi_diem_tao)
) STRICT;

CREATE TABLE yc_decor_phu_kien (                               -- n–n yêu cầu decor – phụ kiện
    id                      INTEGER PRIMARY KEY,
    yeu_cau_decor_id        INTEGER NOT NULL REFERENCES yeu_cau_decor(id),
    phu_kien_decor_id       INTEGER REFERENCES phu_kien_decor(id),
    ten_ngoai_bang_gia      TEXT,
    -- Phụ kiện ngoài bảng giá: chủ quán chọn vật tư kho tương ứng khi duyệt (F1.1.6, KT-62); NULL là
    -- không xuất kho. Phụ kiện trong bảng giá lấy vật tư từ phu_kien_decor.
    nguyen_lieu_id          INTEGER REFERENCES nguyen_lieu(id),
    so_luong_vat_tu         REAL CHECK (so_luong_vat_tu > 0),  -- cho mỗi đơn vị phụ kiện
    ly_do_tu_choi           TEXT,                              -- F1.1.6
    so_luong                INTEGER NOT NULL CHECK (so_luong > 0),
    gia_luc_dat             INTEGER NOT NULL CHECK (gia_luc_dat >= 0),
    trang_thai_duyet        TEXT NOT NULL DEFAULT 'Không cần duyệt'
                            CHECK (trang_thai_duyet IN ('Không cần duyệt', 'Chờ duyệt', 'Đã duyệt', 'Từ chối')),
    nguoi_duyet_id          INTEGER REFERENCES nhan_vien(id),
    thoi_diem_duyet         TEXT,
    CHECK ((phu_kien_decor_id IS NULL) <> (ten_ngoai_bang_gia IS NULL)),
    -- Phụ kiện ngoài bảng giá luôn phải qua chủ quán duyệt (F1.1.6)
    CHECK (phu_kien_decor_id IS NOT NULL OR trang_thai_duyet <> 'Không cần duyệt'),
    CHECK ((nguyen_lieu_id IS NULL) = (so_luong_vat_tu IS NULL)),
    CHECK (nguyen_lieu_id IS NULL OR phu_kien_decor_id IS NULL),
    CHECK ((trang_thai_duyet = 'Từ chối') = (ly_do_tu_choi IS NOT NULL)),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem_duyet) IS thoi_diem_duyet)
) STRICT;

CREATE TABLE lich_su_doi_decor (                               -- YC-BG-10
    id                  INTEGER PRIMARY KEY,
    yeu_cau_decor_id    INTEGER NOT NULL REFERENCES yeu_cau_decor(id),
    thoi_diem           TEXT NOT NULL,
    noi_dung_doi        TEXT NOT NULL,
    phi_truoc           INTEGER NOT NULL CHECK (phi_truoc >= 0),
    phi_sau             INTEGER NOT NULL CHECK (phi_sau >= 0),
    nguoi_sua_id        INTEGER NOT NULL REFERENCES nhan_vien(id),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem) IS thoi_diem)
) STRICT;

CREATE TABLE viec_decor (                                      -- F1.1.7, F1.1.8
    id                  INTEGER PRIMARY KEY,
    yeu_cau_decor_id    INTEGER NOT NULL UNIQUE REFERENCES yeu_cau_decor(id),
    thoi_diem_bat_dau   TEXT,
    -- Nhân viên decor báo xong (F1.1.8); quản lý ca xác nhận hoàn tất hoặc trả lại làm tiếp (ghi lý do,
    -- người, giờ; giờ báo xong được xóa để báo lại) (F1.1.7, KT-69)
    thoi_diem_bao_xong  TEXT,
    ly_do_tra_lai       TEXT,                                  -- lần trả lại gần nhất
    nguoi_tra_lai_id    INTEGER REFERENCES nhan_vien(id),
    thoi_diem_tra_lai   TEXT,
    thoi_diem_hoan_tat  TEXT,
    nguoi_xac_nhan_id   INTEGER REFERENCES nhan_vien(id),
    CHECK (thoi_diem_hoan_tat IS NULL OR (thoi_diem_bat_dau IS NOT NULL
           AND thoi_diem_hoan_tat >= thoi_diem_bat_dau AND nguoi_xac_nhan_id IS NOT NULL)),
    CHECK (thoi_diem_hoan_tat IS NULL OR (thoi_diem_bao_xong IS NOT NULL AND thoi_diem_hoan_tat >= thoi_diem_bao_xong)),
    CHECK (thoi_diem_bao_xong IS NULL OR thoi_diem_bat_dau IS NOT NULL),
    CHECK ((ly_do_tra_lai IS NULL) = (nguoi_tra_lai_id IS NULL) AND (ly_do_tra_lai IS NULL) = (thoi_diem_tra_lai IS NULL)),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem_bat_dau) IS thoi_diem_bat_dau),
    CHECK (datetime(thoi_diem_bao_xong) IS thoi_diem_bao_xong),
    CHECK (datetime(thoi_diem_tra_lai) IS thoi_diem_tra_lai),
    CHECK (datetime(thoi_diem_hoan_tat) IS thoi_diem_hoan_tat)
) STRICT;

-- Trả lại việc decor (F1.1.7, KT-69): chỉ khi đã báo xong, chưa hoàn tất; do quản lý ca; xóa giờ báo xong.
CREATE TRIGGER trg_viec_decor_tra_lai BEFORE UPDATE OF thoi_diem_tra_lai ON viec_decor
WHEN NEW.thoi_diem_tra_lai IS NOT OLD.thoi_diem_tra_lai
BEGIN
    SELECT RAISE(ABORT, 'QT-BG-12: chỉ trả lại việc decor đã báo xong, chưa hoàn tất; xóa giờ báo xong để báo lại')
     WHERE OLD.thoi_diem_bao_xong IS NULL OR OLD.thoi_diem_hoan_tat IS NOT NULL OR NEW.thoi_diem_bao_xong IS NOT NULL;
    SELECT RAISE(ABORT, 'QT-BG-12: trả lại việc decor do quản lý ca hoặc chủ quán')
     WHERE NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_tra_lai_id
                        AND vai_tro IN ('QUAN_LY_CA', 'CHU_QUAN'));
END;

CREATE TABLE phan_cong_decor (
    viec_decor_id   INTEGER NOT NULL REFERENCES viec_decor(id),
    nhan_vien_id    INTEGER NOT NULL REFERENCES nhan_vien(id),
    PRIMARY KEY (viec_decor_id, nhan_vien_id)
) STRICT;

CREATE TABLE hang_muc_decor (
    id                  INTEGER PRIMARY KEY,
    viec_decor_id       INTEGER NOT NULL REFERENCES viec_decor(id),
    thu_tu              INTEGER NOT NULL,
    noi_dung            TEXT NOT NULL,
    da_xong             INTEGER NOT NULL DEFAULT 0 CHECK (da_xong IN (0, 1)),
    gio_xong            TEXT,
    nguoi_danh_dau_id   INTEGER REFERENCES nhan_vien(id),
    UNIQUE (viec_decor_id, thu_tu),                            -- thứ tự hạng mục trong một việc decor
    CHECK (da_xong = 0 OR gio_xong IS NOT NULL),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(gio_xong) IS gio_xong)
) STRICT;

CREATE TABLE anh_xac_nhan_decor (
    id              INTEGER PRIMARY KEY,
    viec_decor_id   INTEGER NOT NULL REFERENCES viec_decor(id),
    duong_dan       TEXT NOT NULL,
    thoi_diem_tai   TEXT NOT NULL,
    nguoi_tai_id    INTEGER NOT NULL REFERENCES nhan_vien(id),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem_tai) IS thoi_diem_tai)
) STRICT;

-- =====================================================================
-- 3.6. GỌI MÓN (TV1, BFD F1.2)
-- =====================================================================

CREATE TABLE don_goi_mon (                                     -- order (F1.2.2)
    id                  INTEGER PRIMARY KEY,
    so_order            TEXT NOT NULL UNIQUE,                  -- OD-20261114-031
    ngay_kd             TEXT NOT NULL,
    ban_id              INTEGER NOT NULL REFERENCES ban(id),   -- bàn chính; bàn ghép thêm ở order_ban_ghep
    dat_ban_id          INTEGER UNIQUE REFERENCES dat_ban(id),
    so_khach            INTEGER NOT NULL CHECK (so_khach > 0),
    thoi_diem_mo        TEXT NOT NULL,
    nguoi_mo_id         INTEGER NOT NULL REFERENCES nhan_vien(id),
    trang_thai          TEXT NOT NULL DEFAULT 'Đang mở' CHECK (trang_thai IN ('Đang mở', 'Đã đóng')),
    ly_do_dong          TEXT CHECK (ly_do_dong IN ('Thanh toán', 'Gộp bàn')),
    thoi_diem_dong      TEXT,
    gop_vao_order_id    INTEGER REFERENCES don_goi_mon(id),
    tach_tu_order_id    INTEGER REFERENCES don_goi_mon(id),
    phien_ban           INTEGER NOT NULL DEFAULT 0 CHECK (phien_ban >= 0),   -- ứng dụng tăng mỗi lần sửa (NFR-05)
    CHECK ((trang_thai = 'Đã đóng') = (ly_do_dong IS NOT NULL AND thoi_diem_dong IS NOT NULL)),
    CHECK ((ly_do_dong = 'Gộp bàn') = (gop_vao_order_id IS NOT NULL)),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay_kd) IS ngay_kd),
    CHECK (datetime(thoi_diem_mo) IS thoi_diem_mo),
    CHECK (datetime(thoi_diem_dong) IS thoi_diem_dong)
) STRICT;

-- Mỗi bàn tối đa một order đang mở (QT-BG-01)
CREATE UNIQUE INDEX ux_order_mo_moi_ban ON don_goi_mon (ban_id) WHERE trang_thai = 'Đang mở';
CREATE INDEX ix_order_ngay ON don_goi_mon (ngay_kd);

-- Bàn ghép thêm vào order (F1.1.1, KT-65): n–n order – bàn. Một order ghép được nhiều bàn liền kề;
-- mỗi bàn ghép phải liền kề bàn chính hoặc một bàn đã ghép của order. Bỏ ghép thì ghi giờ bỏ, không xóa.
CREATE TABLE order_ban_ghep (
    don_goi_mon_id      INTEGER NOT NULL REFERENCES don_goi_mon(id),
    ban_id              INTEGER NOT NULL REFERENCES ban(id),
    thoi_diem_ghep      TEXT NOT NULL,
    thoi_diem_bo        TEXT,                                  -- NULL: đang ghép
    nguoi_thuc_hien_id  INTEGER NOT NULL REFERENCES nhan_vien(id),
    PRIMARY KEY (don_goi_mon_id, ban_id),
    CHECK (thoi_diem_bo IS NULL OR thoi_diem_bo >= thoi_diem_ghep),
    CHECK (datetime(thoi_diem_ghep) IS thoi_diem_ghep),
    CHECK (datetime(thoi_diem_bo) IS thoi_diem_bo)
) STRICT;
CREATE INDEX ix_order_ban_ghep_ban ON order_ban_ghep (ban_id);

CREATE TABLE lich_su_ban_order (                               -- QT-BG-05, 13
    id                  INTEGER PRIMARY KEY,
    don_goi_mon_id      INTEGER NOT NULL REFERENCES don_goi_mon(id),
    loai                TEXT NOT NULL CHECK (loai IN ('Mở bàn', 'Ghép bàn', 'Chuyển bàn', 'Gộp bàn', 'Tách bàn')),
    ban_tu_id           INTEGER REFERENCES ban(id),
    ban_den_id          INTEGER NOT NULL REFERENCES ban(id),
    order_lien_quan_id  INTEGER REFERENCES don_goi_mon(id),
    thoi_diem           TEXT NOT NULL,
    nguoi_thuc_hien_id  INTEGER NOT NULL REFERENCES nhan_vien(id),
    CHECK (loai IN ('Mở bàn', 'Ghép bàn') OR ban_tu_id IS NOT NULL),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem) IS thoi_diem)
) STRICT;

CREATE TABLE dong_order (                                      -- n–n order – món
    id                  INTEGER PRIMARY KEY,
    don_goi_mon_id      INTEGER NOT NULL REFERENCES don_goi_mon(id),
    mon_id              INTEGER NOT NULL REFERENCES mon(id),
    so_luong_goi        INTEGER NOT NULL CHECK (so_luong_goi > 0),
    so_luong_tra_lai    INTEGER NOT NULL DEFAULT 0 CHECK (so_luong_tra_lai >= 0),
    so_luong_huy        INTEGER NOT NULL DEFAULT 0 CHECK (so_luong_huy >= 0),   -- số lượng tính tiền: xem v_dong_order
    gia_luc_goi         INTEGER NOT NULL CHECK (gia_luc_goi >= 0),   -- QT-TD-01
    ghi_chu             TEXT,
    nguon               TEXT NOT NULL DEFAULT 'Phục vụ' CHECK (nguon IN ('Phục vụ', 'QR')),
    nguoi_goi_id        INTEGER REFERENCES nhan_vien(id),
    tai_khoan_khach_id  INTEGER REFERENCES tai_khoan_khach(id),
    thoi_diem_goi       TEXT NOT NULL,                         -- giữ nguyên khi chuyển, tách bàn
    nguoi_xac_nhan_id   INTEGER REFERENCES nhan_vien(id),
    thoi_diem_xac_nhan  TEXT,
    han_ra_mon          TEXT,
    thoi_diem_bat_dau   TEXT,
    thoi_diem_xong      TEXT,
    thoi_diem_phuc_vu   TEXT,
    nguoi_phuc_vu_id    INTEGER REFERENCES nhan_vien(id),      -- phục vụ xác nhận Đã phục vụ (F1.2.2)
    trang_thai          TEXT NOT NULL CHECK (trang_thai IN ('Chờ xác nhận', 'Chờ làm', 'Đang làm',
                            'Đã xong', 'Đã phục vụ', 'Đã hủy', 'Hủy sau chế biến')),
    CHECK (so_luong_goi - so_luong_tra_lai - so_luong_huy >= 0),
    CHECK (nguon <> 'Phục vụ' OR nguoi_goi_id IS NOT NULL),
    CHECK (trang_thai = 'Chờ xác nhận' OR trang_thai = 'Đã hủy' OR han_ra_mon IS NOT NULL),
    CHECK (trang_thai NOT IN ('Đã hủy', 'Hủy sau chế biến') OR so_luong_goi - so_luong_tra_lai - so_luong_huy = 0),
    CHECK (trang_thai <> 'Đã phục vụ' OR thoi_diem_phuc_vu IS NOT NULL),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem_goi) IS thoi_diem_goi),
    CHECK (datetime(thoi_diem_xac_nhan) IS thoi_diem_xac_nhan),
    CHECK (datetime(han_ra_mon) IS han_ra_mon),
    CHECK (datetime(thoi_diem_bat_dau) IS thoi_diem_bat_dau),
    CHECK (datetime(thoi_diem_xong) IS thoi_diem_xong),
    CHECK (datetime(thoi_diem_phuc_vu) IS thoi_diem_phuc_vu)
) STRICT;

CREATE INDEX ix_dong_order_order ON dong_order (don_goi_mon_id);
CREATE INDEX ix_dong_order_bep ON dong_order (trang_thai, thoi_diem_goi);

-- Dòng order sinh ra khi tách một dòng sang bàn khác (QT-BG-05, F1.1.4). Tách riêng khỏi
-- dong_order vì dòng gốc quyết định món, giá lúc gọi, giờ gọi của dòng mới.
CREATE TABLE dong_order_tach (
    dong_order_id       INTEGER PRIMARY KEY REFERENCES dong_order(id),
    tach_tu_dong_id     INTEGER NOT NULL REFERENCES dong_order(id),
    CHECK (dong_order_id <> tach_tu_dong_id)
) STRICT;

CREATE TABLE huy_mon (                                         -- nhật ký hủy món (QT-BG-04)
    id                  INTEGER PRIMARY KEY,
    dong_order_id       INTEGER NOT NULL REFERENCES dong_order(id),
    so_luong            INTEGER NOT NULL CHECK (so_luong > 0),
    giai_doan           TEXT NOT NULL CHECK (giai_doan IN ('Trước chế biến', 'Sau chế biến',
                            'Khách hủy dòng QR', 'Phục vụ từ chối dòng QR')),
    ly_do               TEXT NOT NULL,
    nguoi_de_nghi_id    INTEGER REFERENCES nhan_vien(id),      -- NULL: khách tự hủy dòng QR
    thoi_diem_de_nghi   TEXT NOT NULL,
    trang_thai          TEXT NOT NULL CHECK (trang_thai IN ('Đã hủy', 'Chờ duyệt', 'Đã duyệt', 'Từ chối')),
    nguoi_duyet_id      INTEGER REFERENCES nhan_vien(id),
    thoi_diem_duyet     TEXT,
    gia_tri_hao_hut     INTEGER CHECK (gia_tri_hao_hut >= 0),  -- giá vốn, cho báo cáo thất thoát
    ly_do_tu_choi       TEXT,                                  -- F1.2.3, KT-62
    CHECK ((trang_thai = 'Từ chối') = (ly_do_tu_choi IS NOT NULL)),
    CHECK (giai_doan = 'Khách hủy dòng QR' OR nguoi_de_nghi_id IS NOT NULL),
    CHECK ((giai_doan = 'Sau chế biến') = (trang_thai IN ('Chờ duyệt', 'Đã duyệt', 'Từ chối'))),
    CHECK (trang_thai NOT IN ('Đã duyệt', 'Từ chối')
           OR (nguoi_duyet_id IS NOT NULL AND nguoi_duyet_id IS NOT nguoi_de_nghi_id)),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem_de_nghi) IS thoi_diem_de_nghi),
    CHECK (datetime(thoi_diem_duyet) IS thoi_diem_duyet)
) STRICT;

CREATE TABLE tra_lai_do_uong (                                 -- QT-BG-06
    id              INTEGER PRIMARY KEY,
    dong_order_id   INTEGER NOT NULL REFERENCES dong_order(id),
    so_luong        INTEGER NOT NULL CHECK (so_luong > 0),
    thoi_diem       TEXT NOT NULL,
    nguoi_ghi_id    INTEGER NOT NULL REFERENCES nhan_vien(id),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem) IS thoi_diem)
) STRICT;

CREATE TABLE nhat_ky_goi_bi_chan (                             -- QT-BG-03, F1.7.5
    id                  INTEGER PRIMARY KEY,
    ngay_kd             TEXT NOT NULL,
    thoi_diem           TEXT NOT NULL,
    don_goi_mon_id      INTEGER NOT NULL REFERENCES don_goi_mon(id),
    mon_id              INTEGER NOT NULL REFERENCES mon(id),
    so_luong_goi        INTEGER NOT NULL CHECK (so_luong_goi > 0),
    so_phan_con_lai     INTEGER NOT NULL CHECK (so_phan_con_lai >= 0),
    nguon               TEXT NOT NULL CHECK (nguon IN ('Phục vụ', 'QR')),
    nhan_vien_id        INTEGER REFERENCES nhan_vien(id),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay_kd) IS ngay_kd),
    CHECK (datetime(thoi_diem) IS thoi_diem)
) STRICT;

-- =====================================================================
-- 3.7. HÓA ĐƠN VÀ THANH TOÁN (TV2, BFD F1.5)
-- =====================================================================

CREATE TABLE chuong_trinh_giam_gia (                           -- F1.5.10, QT-HD-02
    id                  INTEGER PRIMARY KEY,
    ma                  TEXT NOT NULL UNIQUE,                  -- KM-11
    ten                 TEXT NOT NULL,
    loai_giam           TEXT NOT NULL CHECK (loai_giam IN ('%', 'Số tiền')),
    muc_giam            REAL NOT NULL CHECK (muc_giam > 0),
    giam_toi_da         INTEGER CHECK (giam_toi_da > 0),
    hoa_don_toi_thieu   INTEGER NOT NULL DEFAULT 0 CHECK (hoa_don_toi_thieu >= 0),   -- xét trên cả order
    pham_vi             TEXT NOT NULL CHECK (pham_vi IN ('Toàn hóa đơn', 'Theo nhóm món', 'Theo món')),
    gio_tu              TEXT,
    gio_den             TEXT,
    thu_ap_dung         TEXT,                                  -- '2345678' (thứ Hai = 2, Chủ nhật = 8); NULL: mọi ngày
    hieu_luc_tu         TEXT NOT NULL,
    hieu_luc_den        TEXT,
    dang_dung           INTEGER NOT NULL DEFAULT 1 CHECK (dang_dung IN (0, 1)),
    nguoi_ban_hanh_id   INTEGER NOT NULL REFERENCES nhan_vien(id),
    tao_boi INTEGER REFERENCES nhan_vien(id), tao_luc TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    sua_boi INTEGER REFERENCES nhan_vien(id), sua_luc TEXT,
    CHECK (loai_giam <> '%' OR muc_giam <= 100),
    CHECK ((gio_tu IS NULL) = (gio_den IS NULL)),
    CHECK (hieu_luc_den IS NULL OR hieu_luc_den > hieu_luc_tu),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (gio_tu GLOB '[0-2][0-9]:[0-5][0-9]' AND gio_tu < '24:00'),
    CHECK (gio_den GLOB '[0-2][0-9]:[0-5][0-9]' AND gio_den < '24:00'),
    CHECK (datetime(hieu_luc_tu) IS hieu_luc_tu),
    CHECK (datetime(hieu_luc_den) IS hieu_luc_den),
    CHECK (datetime(tao_luc) IS tao_luc),
    CHECK (datetime(sua_luc) IS sua_luc)
) STRICT;

CREATE TABLE ctgg_nhom_mon (
    chuong_trinh_giam_gia_id    INTEGER NOT NULL REFERENCES chuong_trinh_giam_gia(id),
    nhom_mon_id                 INTEGER NOT NULL REFERENCES nhom_mon(id),
    PRIMARY KEY (chuong_trinh_giam_gia_id, nhom_mon_id)
) STRICT;

-- Phạm vi theo từng món (F1.5.10), ví dụ chỉ giảm lẩu thái và gà rang muối
CREATE TABLE ctgg_mon (
    chuong_trinh_giam_gia_id    INTEGER NOT NULL REFERENCES chuong_trinh_giam_gia(id),
    mon_id                      INTEGER NOT NULL REFERENCES mon(id),
    PRIMARY KEY (chuong_trinh_giam_gia_id, mon_id)
) STRICT;

CREATE TABLE phu_thu (                                         -- F1.5.11, QT-HD-03
    id              INTEGER PRIMARY KEY,
    ma              TEXT NOT NULL UNIQUE,
    ten             TEXT NOT NULL,
    loai            TEXT NOT NULL CHECK (loai IN ('Phòng riêng', 'Ngày lễ')),
    cach_tinh       TEXT NOT NULL CHECK (cach_tinh IN ('%', 'Số tiền')),
    gia_tri         REAL NOT NULL CHECK (gia_tri > 0),
    hieu_luc_tu     TEXT,
    hieu_luc_den    TEXT,
    dang_dung       INTEGER NOT NULL DEFAULT 1 CHECK (dang_dung IN (0, 1)),
    tao_boi INTEGER REFERENCES nhan_vien(id), tao_luc TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    sua_boi INTEGER REFERENCES nhan_vien(id), sua_luc TEXT,
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(hieu_luc_tu) IS hieu_luc_tu),
    CHECK (date(hieu_luc_den) IS hieu_luc_den),
    CHECK (datetime(tao_luc) IS tao_luc),
    CHECK (datetime(sua_luc) IS sua_luc)
) STRICT;

-- Khu áp dụng của phụ thu phòng riêng (F1.5.11, KT-62): n–n phụ thu – khu vực
CREATE TABLE phu_thu_khu_vuc (
    phu_thu_id      INTEGER NOT NULL REFERENCES phu_thu(id),
    khu_vuc_id      INTEGER NOT NULL REFERENCES khu_vuc(id),
    PRIMARY KEY (phu_thu_id, khu_vuc_id)
) STRICT;
CREATE INDEX ix_phu_thu_khu_vuc_khu ON phu_thu_khu_vuc (khu_vuc_id);
CREATE TRIGGER trg_phu_thu_khu_vuc BEFORE INSERT ON phu_thu_khu_vuc
WHEN (SELECT loai FROM phu_thu WHERE id = NEW.phu_thu_id) <> 'Phòng riêng'
  OR (SELECT la_phong_rieng FROM khu_vuc WHERE id = NEW.khu_vuc_id) <> 1
BEGIN SELECT RAISE(ABORT, 'QT-HD-03: chỉ gắn phụ thu phòng riêng cho khu phòng riêng'); END;
CREATE TRIGGER trg_phu_thu_khu_vuc_sua BEFORE UPDATE ON phu_thu_khu_vuc
WHEN (SELECT loai FROM phu_thu WHERE id = NEW.phu_thu_id) <> 'Phòng riêng'
  OR (SELECT la_phong_rieng FROM khu_vuc WHERE id = NEW.khu_vuc_id) <> 1
BEGIN SELECT RAISE(ABORT, 'QT-HD-03: chỉ gắn phụ thu phòng riêng cho khu phòng riêng'); END;

CREATE TABLE ngay_le (
    ngay        TEXT PRIMARY KEY,
    ten         TEXT NOT NULL,
    phu_thu_id  INTEGER NOT NULL REFERENCES phu_thu(id),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay) IS ngay)
) STRICT;

CREATE TABLE hoa_don (                                         -- F1.5.1..F1.5.3
    id                          INTEGER PRIMARY KEY,
    so_hoa_don                  TEXT NOT NULL UNIQUE,          -- HD-20261114-0047
    don_goi_mon_id              INTEGER NOT NULL REFERENCES don_goi_mon(id),
    thu_tu_tach                 INTEGER NOT NULL DEFAULT 1 CHECK (thu_tu_tach >= 1),
    ngay_kd                     TEXT NOT NULL,                 -- ghi lại khi thanh toán
    -- Bàn lấy từ order (don_goi_mon_id → ban_id): xem v_hoa_don
    so_khach                    INTEGER NOT NULL CHECK (so_khach > 0),
    trang_thai                  TEXT NOT NULL DEFAULT 'Tạm' CHECK (trang_thai IN ('Tạm', 'Đã hủy', 'Đã thanh toán')),
    so_lan_in                   INTEGER NOT NULL DEFAULT 0 CHECK (so_lan_in >= 0),
    tam_tinh                    INTEGER NOT NULL DEFAULT 0 CHECK (tam_tinh >= 0),   -- cache: Σ dong_hoa_don.thanh_tien
    -- Loại ưu đãi không lưu: có chương trình thì là Chương trình, có voucher gắn vào thì là Voucher,
    -- còn lại là Không (chuong_trinh_giam_gia_id → loại ưu đãi): xem v_hoa_don.loai_uu_dai
    chuong_trinh_giam_gia_id    INTEGER REFERENCES chuong_trinh_giam_gia(id),
    -- Voucher áp lên hóa đơn ghi một chiều ở voucher.hoa_don_id (không lưu voucher_id ở đây,
    -- vì voucher_id → tai_khoan_khach_id)
    tien_giam_uu_dai            INTEGER NOT NULL DEFAULT 0 CHECK (tien_giam_uu_dai >= 0),
    tien_giam_ngoai_ct          INTEGER NOT NULL DEFAULT 0 CHECK (tien_giam_ngoai_ct >= 0),
    phu_thu_phong_rieng         INTEGER NOT NULL DEFAULT 0 CHECK (phu_thu_phong_rieng >= 0),
    phu_thu_ngay_le             INTEGER NOT NULL DEFAULT 0 CHECK (phu_thu_ngay_le >= 0),
    yeu_cau_decor_id            INTEGER REFERENCES yeu_cau_decor(id),
    phi_decor                   INTEGER NOT NULL DEFAULT 0 CHECK (phi_decor >= 0),
    tru_coc                     INTEGER NOT NULL DEFAULT 0 CHECK (tru_coc >= 0),   -- tổng cộng, tổng phải trả: xem v_hoa_don
    tai_khoan_khach_id          INTEGER REFERENCES tai_khoan_khach(id),
    cach_gan_tai_khoan          TEXT CHECK (cach_gan_tai_khoan IN ('QR', 'SĐT')),
    diem_cong                   INTEGER NOT NULL DEFAULT 0 CHECK (diem_cong >= 0),
    phuc_vu_id                  INTEGER REFERENCES nhan_vien(id),
    nguoi_lap_id                INTEGER NOT NULL REFERENCES nhan_vien(id),
    thoi_diem_lap               TEXT NOT NULL,
    thoi_diem_thanh_toan        TEXT,
    phan_ca_id                  INTEGER REFERENCES phan_ca(id),   -- ca thu tiền, dùng khi chốt ca
    ly_do_huy                   TEXT,
    thoi_diem_huy               TEXT,
    phien_ban                   INTEGER NOT NULL DEFAULT 0 CHECK (phien_ban >= 0),   -- ứng dụng tăng mỗi lần sửa (NFR-05)
    -- Một hóa đơn tối đa một ưu đãi; voucher không áp cùng chương trình hay giảm ngoài chương trình
    -- (QT-KQ-06): trigger trg_voucher_gan_hoa_don, trg_hoa_don_uu_dai. Tiền giảm ưu đãi không có
    -- chương trình thì phải có voucher gắn vào lúc thanh toán (trg_hoa_don_thanh_toan).
    CHECK (chuong_trinh_giam_gia_id IS NOT NULL OR tien_giam_uu_dai = 0 OR tien_giam_ngoai_ct = 0),
    CHECK (tam_tinh - tien_giam_uu_dai - tien_giam_ngoai_ct + phu_thu_phong_rieng + phu_thu_ngay_le + phi_decor - tru_coc >= 0),
    CHECK ((yeu_cau_decor_id IS NULL) <= (phi_decor = 0 AND tru_coc = 0)),
    CHECK ((tai_khoan_khach_id IS NULL) = (cach_gan_tai_khoan IS NULL) OR trang_thai = 'Đã thanh toán'),
    CHECK (trang_thai <> 'Đã thanh toán' OR (thoi_diem_thanh_toan IS NOT NULL AND phan_ca_id IS NOT NULL)),
    CHECK (trang_thai <> 'Đã hủy' OR (ly_do_huy IS NOT NULL AND thoi_diem_huy IS NOT NULL)),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay_kd) IS ngay_kd),
    CHECK (datetime(thoi_diem_lap) IS thoi_diem_lap),
    CHECK (datetime(thoi_diem_thanh_toan) IS thoi_diem_thanh_toan),
    CHECK (datetime(thoi_diem_huy) IS thoi_diem_huy)
) STRICT;

-- Mỗi phần tách của order chỉ có một hóa đơn còn hiệu lực, chặn thanh toán trùng (YC-HD-05)
CREATE UNIQUE INDEX ux_hoa_don_phan_tach ON hoa_don (don_goi_mon_id, thu_tu_tach) WHERE trang_thai <> 'Đã hủy';
-- Phí decor chỉ vào một hóa đơn (QT-HD-10)
CREATE UNIQUE INDEX ux_hoa_don_decor ON hoa_don (yeu_cau_decor_id) WHERE yeu_cau_decor_id IS NOT NULL AND trang_thai <> 'Đã hủy';
CREATE INDEX ix_hoa_don_ngay ON hoa_don (ngay_kd, trang_thai);
CREATE INDEX ix_hoa_don_khach ON hoa_don (tai_khoan_khach_id);

-- Đơn giá là giá lúc gọi của dòng order (QT-TD-01), nên không lưu lại ở đây
-- (dong_order_id → đơn giá). Đơn giá, thành tiền: xem v_dong_hoa_don.
CREATE TABLE dong_hoa_don (                                    -- n–n hóa đơn – dòng order (QT-HD-10)
    id                  INTEGER PRIMARY KEY,
    hoa_don_id          INTEGER NOT NULL REFERENCES hoa_don(id),
    dong_order_id       INTEGER NOT NULL REFERENCES dong_order(id),
    so_luong            INTEGER NOT NULL CHECK (so_luong > 0),
    thuoc_dien_giam     INTEGER NOT NULL DEFAULT 0 CHECK (thuoc_dien_giam IN (0, 1)),
    giam_gia_phan_bo    INTEGER NOT NULL DEFAULT 0 CHECK (giam_gia_phan_bo >= 0),
    phu_thu_phan_bo     INTEGER NOT NULL DEFAULT 0 CHECK (phu_thu_phan_bo >= 0),
    UNIQUE (hoa_don_id, dong_order_id)
) STRICT;

CREATE INDEX ix_dong_hoa_don_dong_order ON dong_hoa_don (dong_order_id);

CREATE TABLE khoan_thanh_toan (                                -- n–n hóa đơn – phương thức (QT-HD-04)
    id                  INTEGER PRIMARY KEY,
    hoa_don_id          INTEGER NOT NULL REFERENCES hoa_don(id),
    phuong_thuc_tt_id   INTEGER NOT NULL REFERENCES phuong_thuc_tt(id),
    so_tien             INTEGER NOT NULL CHECK (so_tien > 0),
    tien_khach_dua      INTEGER,                               -- tiền thừa: xem v_khoan_thanh_toan
    ma_giao_dich        TEXT,
    thoi_diem           TEXT NOT NULL,
    thu_ngan_id         INTEGER NOT NULL REFERENCES nhan_vien(id),
    CHECK (tien_khach_dua IS NULL OR tien_khach_dua >= so_tien),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem) IS thoi_diem)
) STRICT;

CREATE TABLE de_nghi_giam_gia (                                -- F1.5.4
    id                      INTEGER PRIMARY KEY,
    don_goi_mon_id          INTEGER NOT NULL REFERENCES don_goi_mon(id),
    loai_giam               TEXT NOT NULL CHECK (loai_giam IN ('%', 'Số tiền')),
    muc_giam                REAL NOT NULL CHECK (muc_giam > 0),
    so_tien_giam            INTEGER NOT NULL CHECK (so_tien_giam > 0),
    ty_le_tren_tam_tinh     REAL NOT NULL CHECK (ty_le_tren_tam_tinh > 0 AND ty_le_tren_tam_tinh <= 100),
    -- Không có lựa chọn "khách quen" (QT-KQ-04); danh sách lý do là đề xuất
    nhom_ly_do              TEXT NOT NULL CHECK (nhom_ly_do IN ('Món lỗi', 'Phục vụ chậm', 'Sự cố', 'Khác')),
    ly_do_chi_tiet          TEXT NOT NULL,
    nguoi_de_nghi_id        INTEGER NOT NULL REFERENCES nhan_vien(id),
    thoi_diem_de_nghi       TEXT NOT NULL,
    cap_duyet               TEXT NOT NULL CHECK (cap_duyet IN ('Quản lý ca', 'Chủ quán')),
    trang_thai              TEXT NOT NULL DEFAULT 'Chờ duyệt'
                            CHECK (trang_thai IN ('Chờ duyệt', 'Đã duyệt', 'Từ chối', 'Đã hủy')),
    nguoi_duyet_id          INTEGER REFERENCES nhan_vien(id),
    thoi_diem_duyet         TEXT,
    ly_do_tu_choi           TEXT,                              -- F1.5.4, KT-62
    CHECK (nguoi_duyet_id IS NULL OR nguoi_duyet_id <> nguoi_de_nghi_id),
    CHECK (trang_thai NOT IN ('Đã duyệt', 'Từ chối') OR nguoi_duyet_id IS NOT NULL),
    -- Trên 20% tạm tính phải chủ quán duyệt (QT-HD-02, ngưỡng giả định)
    CHECK (ty_le_tren_tam_tinh <= 20 OR cap_duyet = 'Chủ quán'),
    CHECK ((trang_thai = 'Từ chối') = (ly_do_tu_choi IS NOT NULL)),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem_de_nghi) IS thoi_diem_de_nghi),
    CHECK (datetime(thoi_diem_duyet) IS thoi_diem_duyet)
) STRICT;

CREATE TABLE phieu_hoan_tien (                                 -- F1.5.6, QT-HD-05
    id                  INTEGER PRIMARY KEY,
    so_phieu            TEXT NOT NULL UNIQUE,                  -- HT-20261114-01
    hoa_don_id          INTEGER NOT NULL REFERENCES hoa_don(id),
    ngay_kd             TEXT NOT NULL,
    so_tien_hoan        INTEGER NOT NULL CHECK (so_tien_hoan > 0),
    phuong_thuc_tt_id   INTEGER NOT NULL REFERENCES phuong_thuc_tt(id),
    ly_do               TEXT NOT NULL,
    nguoi_de_nghi_id    INTEGER NOT NULL REFERENCES nhan_vien(id),
    thoi_diem_lap       TEXT NOT NULL,
    cap_duyet           TEXT NOT NULL CHECK (cap_duyet IN ('Quản lý ca', 'Chủ quán')),
    trang_thai          TEXT NOT NULL DEFAULT 'Chờ duyệt' CHECK (trang_thai IN ('Chờ duyệt', 'Đã duyệt', 'Từ chối')),
    nguoi_duyet_id      INTEGER REFERENCES nhan_vien(id),
    thoi_diem_duyet     TEXT,
    phan_ca_id          INTEGER REFERENCES phan_ca(id),        -- ca chi tiền
    diem_tru            INTEGER NOT NULL DEFAULT 0 CHECK (diem_tru >= 0),
    CHECK (nguoi_duyet_id IS NULL OR nguoi_duyet_id <> nguoi_de_nghi_id),
    CHECK (trang_thai NOT IN ('Đã duyệt', 'Từ chối') OR nguoi_duyet_id IS NOT NULL),
    CHECK (trang_thai <> 'Đã duyệt' OR phan_ca_id IS NOT NULL),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay_kd) IS ngay_kd),
    CHECK (datetime(thoi_diem_lap) IS thoi_diem_lap),
    CHECK (datetime(thoi_diem_duyet) IS thoi_diem_duyet)
) STRICT;

CREATE TABLE dong_hoan (
    id                  INTEGER PRIMARY KEY,
    phieu_hoan_tien_id  INTEGER NOT NULL REFERENCES phieu_hoan_tien(id),
    dong_hoa_don_id     INTEGER NOT NULL REFERENCES dong_hoa_don(id),
    so_luong            INTEGER NOT NULL CHECK (so_luong > 0),
    so_tien             INTEGER NOT NULL CHECK (so_tien > 0),
    da_phuc_vu          INTEGER NOT NULL CHECK (da_phuc_vu IN (0, 1)),
    hoan_nhap_kho       INTEGER NOT NULL DEFAULT 0 CHECK (hoan_nhap_kho IN (0, 1)),
    CHECK (hoan_nhap_kho = 0 OR da_phuc_vu = 0)            -- QT-HD-06
) STRICT;

CREATE TABLE phieu_thu_coc (                                   -- F1.5.7, QT-HD-09
    id                      INTEGER PRIMARY KEY,
    so_phieu                TEXT NOT NULL UNIQUE,              -- TC-20261110-01
    yeu_cau_decor_id        INTEGER NOT NULL REFERENCES yeu_cau_decor(id),
    so_tien                 INTEGER NOT NULL CHECK (so_tien > 0),
    phuong_thuc_tt_id       INTEGER NOT NULL REFERENCES phuong_thuc_tt(id),
    ma_giao_dich            TEXT,
    thoi_diem               TEXT NOT NULL,
    ngay_kd                 TEXT NOT NULL,
    thu_ngan_id             INTEGER NOT NULL REFERENCES nhan_vien(id),
    phan_ca_id              INTEGER NOT NULL REFERENCES phan_ca(id),
    trang_thai              TEXT NOT NULL DEFAULT 'Đang giữ'
                            CHECK (trang_thai IN ('Đang giữ', 'Đã trừ vào hóa đơn', 'Đã hoàn', 'Đã chuyển doanh thu')),
    hoa_don_id              INTEGER REFERENCES hoa_don(id),
    ngay_kd_ghi_doanh_thu   TEXT,
    CHECK ((trang_thai = 'Đã trừ vào hóa đơn') = (hoa_don_id IS NOT NULL)),
    CHECK ((trang_thai = 'Đã chuyển doanh thu') = (ngay_kd_ghi_doanh_thu IS NOT NULL)),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem) IS thoi_diem),
    CHECK (date(ngay_kd) IS ngay_kd),
    CHECK (date(ngay_kd_ghi_doanh_thu) IS ngay_kd_ghi_doanh_thu)
) STRICT;

CREATE TABLE phieu_hoan_coc (                                  -- F1.5.8, QT-HD-11
    id                      INTEGER PRIMARY KEY,
    so_phieu                TEXT NOT NULL UNIQUE,              -- HCO-... (đề xuất)
    phieu_thu_coc_id        INTEGER NOT NULL UNIQUE REFERENCES phieu_thu_coc(id),
    -- Chỉ lập khi khách hủy đủ sớm (GIO_HUY_HOAN_COC); hủy muộn thì không lập phiếu: trg_hoan_coc_them
    thoi_diem_khach_huy     TEXT NOT NULL,
    so_tien                 INTEGER NOT NULL CHECK (so_tien > 0),
    phuong_thuc_tt_id       INTEGER NOT NULL REFERENCES phuong_thuc_tt(id),
    ma_giao_dich            TEXT,
    han_hoan                TEXT NOT NULL,
    nguoi_lap_id            INTEGER NOT NULL REFERENCES nhan_vien(id),
    trang_thai              TEXT NOT NULL DEFAULT 'Chờ duyệt'
                            CHECK (trang_thai IN ('Chờ duyệt', 'Đã duyệt', 'Từ chối', 'Đã chi')),
    nguoi_duyet_id          INTEGER REFERENCES nhan_vien(id),
    thoi_diem_duyet         TEXT,
    thoi_diem_chi           TEXT,
    phan_ca_id              INTEGER REFERENCES phan_ca(id),
    CHECK (trang_thai NOT IN ('Đã duyệt', 'Từ chối', 'Đã chi') OR nguoi_duyet_id IS NOT NULL),
    CHECK (trang_thai <> 'Đã chi' OR (thoi_diem_chi IS NOT NULL AND phan_ca_id IS NOT NULL)),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem_khach_huy) IS thoi_diem_khach_huy),
    CHECK (date(han_hoan) IS han_hoan),
    CHECK (datetime(thoi_diem_duyet) IS thoi_diem_duyet),
    CHECK (datetime(thoi_diem_chi) IS thoi_diem_chi)
) STRICT;

CREATE TABLE phieu_chot_ca (                                   -- F1.5.9, QT-HD-07
    id                  INTEGER PRIMARY KEY,
    so_phieu            TEXT NOT NULL UNIQUE,                  -- CC-... (đề xuất)
    phan_ca_id          INTEGER NOT NULL UNIQUE REFERENCES phan_ca(id),
    ngay_kd             TEXT NOT NULL,
    tien_dau_ca         INTEGER NOT NULL CHECK (tien_dau_ca >= 0),
    so_hoa_don          INTEGER NOT NULL CHECK (so_hoa_don >= 0),
    -- Tiền mặt hệ thống, thực tế, chênh lệch là dòng tiền mặt của dong_chot_ca, không lưu lặp ở đây:
    -- xem v_phieu_chot_ca. Lệch mà không có lý do thì trigger trg_chot_ca_ly_do_* chặn.
    ly_do_chenh_lech    TEXT,
    da_bao_chu_quan     INTEGER NOT NULL DEFAULT 0 CHECK (da_bao_chu_quan IN (0, 1)),
    thoi_diem_chot      TEXT NOT NULL,
    nguoi_nhan_id       INTEGER REFERENCES nhan_vien(id),
    thoi_diem_nhan      TEXT,
    -- Chờ nhận → Đã nhận; hoặc Chờ nhận → Trả lại khi quản lý ca trả thu ngân đếm lại (ghi lý do, người,
    -- giờ), thu ngân sửa rồi gửi lại → Chờ nhận (F1.5.9, KT-69)
    trang_thai          TEXT NOT NULL DEFAULT 'Chờ nhận' CHECK (trang_thai IN ('Chờ nhận', 'Trả lại', 'Đã nhận')),
    ly_do_tra_lai       TEXT,                                  -- lần trả lại gần nhất
    nguoi_tra_lai_id    INTEGER REFERENCES nhan_vien(id),
    thoi_diem_tra_lai   TEXT,
    CHECK (trang_thai <> 'Đã nhận' OR nguoi_nhan_id IS NOT NULL),
    CHECK (trang_thai <> 'Trả lại' OR ly_do_tra_lai IS NOT NULL),
    CHECK ((ly_do_tra_lai IS NULL) = (nguoi_tra_lai_id IS NULL) AND (ly_do_tra_lai IS NULL) = (thoi_diem_tra_lai IS NULL)),
    CHECK (datetime(thoi_diem_tra_lai) IS thoi_diem_tra_lai),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay_kd) IS ngay_kd),
    CHECK (datetime(thoi_diem_chot) IS thoi_diem_chot),
    CHECK (datetime(thoi_diem_nhan) IS thoi_diem_nhan)
) STRICT;

CREATE TABLE dong_chot_ca (                                    -- n–n phiếu chốt ca – phương thức
    phieu_chot_ca_id    INTEGER NOT NULL REFERENCES phieu_chot_ca(id),
    phuong_thuc_tt_id   INTEGER NOT NULL REFERENCES phuong_thuc_tt(id),
    thu_hoa_don         INTEGER NOT NULL DEFAULT 0 CHECK (thu_hoa_don >= 0),
    hoan_tien           INTEGER NOT NULL DEFAULT 0 CHECK (hoan_tien >= 0),
    thu_coc             INTEGER NOT NULL DEFAULT 0 CHECK (thu_coc >= 0),
    hoan_coc            INTEGER NOT NULL DEFAULT 0 CHECK (hoan_coc >= 0),
    -- Số hệ thống = thu − hoàn + thu cọc − hoàn cọc, tiền mặt cộng tiền đầu ca của phiếu; không lưu
    -- vì là hàm của các cột trên: xem v_dong_chot_ca (so_he_thong, chenh_lech)
    so_thuc_te          INTEGER NOT NULL CHECK (so_thuc_te >= 0),
    PRIMARY KEY (phieu_chot_ca_id, phuong_thuc_tt_id)
) STRICT;

-- =====================================================================
-- 3.8. KHÁCH HÀNG THÂN THIẾT (TV2, BFD F1.8)
-- =====================================================================

CREATE TABLE tai_khoan_khach (                                 -- QT-KQ-01
    id                      INTEGER PRIMARY KEY,
    ma_thanh_vien           TEXT NOT NULL UNIQUE,              -- nằm trong mã QR thành viên
    sdt                     TEXT,                              -- xóa khi khách xóa tài khoản
    ho_ten                  TEXT,
    ngay_sinh               TEXT,
    mat_khau_bam            TEXT,                              -- đặt khi tự đăng ký (QT-KQ-01)
    dong_y_dieu_khoan_luc   TEXT,                              -- NFR-10
    kenh_tao                TEXT NOT NULL CHECK (kenh_tao IN ('Tự đăng ký', 'Thu ngân tạo nhanh')),
    nguoi_tao_id            INTEGER REFERENCES nhan_vien(id),
    ngay_dang_ky            TEXT NOT NULL,
    trang_thai              TEXT NOT NULL CHECK (trang_thai IN ('Chưa kích hoạt', 'Hoạt động', 'Đã khóa', 'Đã xóa')),
    hang_thanh_vien_id      INTEGER NOT NULL REFERENCES hang_thanh_vien(id),
    diem_hien_co            INTEGER NOT NULL DEFAULT 0 CHECK (diem_hien_co >= 0),   -- cache
    chi_tieu_12_thang       INTEGER NOT NULL DEFAULT 0 CHECK (chi_tieu_12_thang >= 0),   -- cache, lần xét hạng gần nhất
    lan_ghe_gan_nhat        TEXT,                              -- cache
    thoi_diem_khoa          TEXT,
    ly_do_khoa              TEXT,
    nguoi_khoa_id           INTEGER REFERENCES nhan_vien(id),
    thoi_diem_xoa           TEXT,
    CHECK (kenh_tao <> 'Thu ngân tạo nhanh' OR nguoi_tao_id IS NOT NULL),
    CHECK ((trang_thai = 'Đã xóa') = (sdt IS NULL)),
    -- Hoạt động thì có mật khẩu; tạo nhanh tại quầy và đã xóa thì không (QT-KQ-01)
    CHECK (trang_thai <> 'Hoạt động' OR mat_khau_bam IS NOT NULL),
    CHECK (trang_thai NOT IN ('Chưa kích hoạt', 'Đã xóa') OR mat_khau_bam IS NULL),
    CHECK (trang_thai <> 'Đã xóa' OR (ho_ten IS NULL AND ngay_sinh IS NULL AND thoi_diem_xoa IS NOT NULL)),
    -- Chỉ lưu họ tên, ngày sinh khi khách đã đồng ý điều khoản (NFR-10)
    CHECK ((ho_ten IS NULL AND ngay_sinh IS NULL) OR dong_y_dieu_khoan_luc IS NOT NULL),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay_sinh) IS ngay_sinh),
    CHECK (datetime(dong_y_dieu_khoan_luc) IS dong_y_dieu_khoan_luc),
    CHECK (datetime(ngay_dang_ky) IS ngay_dang_ky),
    CHECK (datetime(thoi_diem_khoa) IS thoi_diem_khoa),
    CHECK (datetime(thoi_diem_xoa) IS thoi_diem_xoa)
) STRICT;

CREATE UNIQUE INDEX ux_khach_sdt ON tai_khoan_khach (sdt) WHERE sdt IS NOT NULL;

CREATE TABLE chinh_sach_diem (                                 -- F1.8.7
    id                  INTEGER PRIMARY KEY,
    so_tien_moi_diem    INTEGER NOT NULL CHECK (so_tien_moi_diem > 0),   -- 10.000 (giả định)
    han_diem_thang      INTEGER NOT NULL CHECK (han_diem_thang > 0),
    so_thang_xet_hang   INTEGER NOT NULL CHECK (so_thang_xet_hang > 0),
    ngay_xet_hang       INTEGER NOT NULL CHECK (ngay_xet_hang BETWEEN 1 AND 28),
    -- Nháp → Đã ban hành (F1.8.7, KT-68). Bản nháp chưa có hiệu lực, chưa có người ban hành;
    -- ngày hiệu lực có thể ghi trước. Chỉ bản Đã ban hành được đọc ở các view.
    trang_thai          TEXT NOT NULL DEFAULT 'Nháp' CHECK (trang_thai IN ('Nháp', 'Đã ban hành')),
    hieu_luc_tu         TEXT UNIQUE,
    nguoi_lap_id        INTEGER REFERENCES nhan_vien(id),
    nguoi_ban_hanh_id   INTEGER REFERENCES nhan_vien(id),
    thoi_diem_ban_hanh  TEXT,
    CHECK (trang_thai = 'Nháp' OR (hieu_luc_tu IS NOT NULL AND nguoi_ban_hanh_id IS NOT NULL)),
    CHECK (trang_thai = 'Đã ban hành' OR (nguoi_ban_hanh_id IS NULL AND thoi_diem_ban_hanh IS NULL)),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(hieu_luc_tu) IS hieu_luc_tu),
    CHECK (datetime(thoi_diem_ban_hanh) IS thoi_diem_ban_hanh)
) STRICT;

CREATE TABLE hang_thanh_vien (                                 -- QT-KQ-04: danh mục hạng, ngưỡng nằm ở nguong_hang
    id                          INTEGER PRIMARY KEY,
    ma                          TEXT NOT NULL UNIQUE,
    ten                         TEXT NOT NULL,
    la_khach_quen               INTEGER NOT NULL DEFAULT 0 CHECK (la_khach_quen IN (0, 1)),
    thu_tu                      INTEGER NOT NULL UNIQUE,       -- 1 là hạng thấp nhất
    tao_boi INTEGER REFERENCES nhan_vien(id), tao_luc TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    sua_boi INTEGER REFERENCES nhan_vien(id), sua_luc TEXT,
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(tao_luc) IS tao_luc),
    CHECK (datetime(sua_luc) IS sua_luc)
) STRICT;

-- Chính sách điểm – hạng (n–n có thuộc tính, F1.8.7 dạng master-detail): mỗi chính sách
-- ban hành một bộ ngưỡng chi tiêu và voucher lên hạng. Đổi ngưỡng là ban hành chính sách mới,
-- kỳ xét hạng cũ vẫn đọc được ngưỡng đã dùng.
CREATE TABLE nguong_hang (
    chinh_sach_diem_id          INTEGER NOT NULL REFERENCES chinh_sach_diem(id),
    hang_thanh_vien_id          INTEGER NOT NULL REFERENCES hang_thanh_vien(id),
    chi_tieu_toi_thieu          INTEGER NOT NULL CHECK (chi_tieu_toi_thieu >= 0),   -- chi tiêu 12 tháng
    mau_voucher_len_hang_id     INTEGER REFERENCES mau_voucher(id),               -- tự phát khi lên hạng này
    hien_tren_hd_dat_ban        INTEGER NOT NULL DEFAULT 1 CHECK (hien_tren_hd_dat_ban IN (0, 1)),  -- F1.8.7, KT-62
    PRIMARY KEY (chinh_sach_diem_id, hang_thanh_vien_id),
    UNIQUE (chinh_sach_diem_id, chi_tieu_toi_thieu)
) STRICT;

CREATE TABLE lich_su_hang (
    id                  INTEGER PRIMARY KEY,
    tai_khoan_khach_id  INTEGER NOT NULL REFERENCES tai_khoan_khach(id),
    -- Chính sách đã dùng là chính sách có hieu_luc_tu gần nhất ≤ ky_xet (ky_xet → chính sách),
    -- nên không lưu chinh_sach_diem_id: xem v_lich_su_hang
    ky_xet              TEXT NOT NULL,                         -- tháng xét 'YYYY-MM'
    chi_tieu_12_thang   INTEGER NOT NULL CHECK (chi_tieu_12_thang >= 0),
    hang_cu_id          INTEGER NOT NULL REFERENCES hang_thanh_vien(id),
    hang_moi_id         INTEGER NOT NULL REFERENCES hang_thanh_vien(id),
    UNIQUE (tai_khoan_khach_id, ky_xet),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ky_xet || '-01') IS ky_xet || '-01')
) STRICT;

CREATE TABLE giao_dich_diem (                                  -- sổ điểm (QT-KQ-03, 05)
    id                  INTEGER PRIMARY KEY,
    tai_khoan_khach_id  INTEGER NOT NULL REFERENCES tai_khoan_khach(id),
    thoi_diem           TEXT NOT NULL,
    loai                TEXT NOT NULL CHECK (loai IN ('Tích', 'Đổi voucher', 'Trừ do hoàn tiền',
                            'Hết hạn', 'Hủy do xóa tài khoản')),
    so_diem             INTEGER NOT NULL CHECK (so_diem <> 0),
    han_diem            TEXT,                                  -- chỉ dòng Tích
    diem_con_lai        INTEGER,                               -- chỉ dòng Tích; tiêu theo hạn gần nhất trước
    -- Mỗi chứng từ nguồn sinh đúng một dòng sổ điểm (UNIQUE), nên chứng từ → khách không vi phạm BCNF
    hoa_don_id          INTEGER UNIQUE REFERENCES hoa_don(id),
    phieu_hoan_tien_id  INTEGER UNIQUE REFERENCES phieu_hoan_tien(id),
    voucher_id          INTEGER UNIQUE REFERENCES voucher(id),
    CHECK ((loai = 'Tích') = (so_diem > 0)),
    CHECK ((loai = 'Tích') = (han_diem IS NOT NULL AND diem_con_lai IS NOT NULL)),
    CHECK (diem_con_lai IS NULL OR diem_con_lai BETWEEN 0 AND so_diem),
    CHECK ((loai = 'Tích') = (hoa_don_id IS NOT NULL)),
    CHECK ((loai = 'Trừ do hoàn tiền') = (phieu_hoan_tien_id IS NOT NULL)),
    CHECK ((loai = 'Đổi voucher') = (voucher_id IS NOT NULL)),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem) IS thoi_diem),
    CHECK (date(han_diem) IS han_diem)
) STRICT;

CREATE INDEX ix_gdd_khach ON giao_dich_diem (tai_khoan_khach_id, han_diem);

CREATE TABLE mau_voucher (                                     -- F1.8.8
    id                  INTEGER PRIMARY KEY,
    ma                  TEXT NOT NULL UNIQUE,
    ten                 TEXT NOT NULL,
    loai_giam           TEXT NOT NULL CHECK (loai_giam IN ('%', 'Số tiền')),
    muc_giam            REAL NOT NULL CHECK (muc_giam > 0),
    giam_toi_da         INTEGER CHECK (giam_toi_da > 0),
    hoa_don_toi_thieu   INTEGER NOT NULL DEFAULT 0 CHECK (hoa_don_toi_thieu >= 0),
    pham_vi             TEXT NOT NULL CHECK (pham_vi IN ('Tất cả', 'Món ăn', 'Đồ uống')),
    so_ngay_hieu_luc    INTEGER NOT NULL CHECK (so_ngay_hieu_luc > 0),
    nguon               TEXT NOT NULL CHECK (nguon IN ('Đổi điểm', 'Sinh nhật', 'Lên hạng', 'Đợt phát')),
    so_diem_doi         INTEGER CHECK (so_diem_doi > 0),
    dang_dung           INTEGER NOT NULL DEFAULT 1 CHECK (dang_dung IN (0, 1)),
    nguoi_ban_hanh_id   INTEGER NOT NULL REFERENCES nhan_vien(id),
    tao_boi INTEGER REFERENCES nhan_vien(id), tao_luc TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    sua_boi INTEGER REFERENCES nhan_vien(id), sua_luc TEXT,
    CHECK ((nguon = 'Đổi điểm') = (so_diem_doi IS NOT NULL)),
    CHECK (loai_giam <> '%' OR muc_giam <= 100),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(tao_luc) IS tao_luc),
    CHECK (datetime(sua_luc) IS sua_luc)
) STRICT;

CREATE TABLE voucher (                                         -- n–n tài khoản khách – mẫu voucher
    id                      INTEGER PRIMARY KEY,
    ma_voucher              TEXT NOT NULL UNIQUE,
    tai_khoan_khach_id      INTEGER NOT NULL REFERENCES tai_khoan_khach(id),
    mau_voucher_id          INTEGER NOT NULL REFERENCES mau_voucher(id),
    loai_giam               TEXT NOT NULL CHECK (loai_giam IN ('%', 'Số tiền')),   -- chép từ mẫu lúc phát
    muc_giam                REAL NOT NULL CHECK (muc_giam > 0),
    giam_toi_da             INTEGER CHECK (giam_toi_da > 0),
    hoa_don_toi_thieu       INTEGER NOT NULL CHECK (hoa_don_toi_thieu >= 0),
    pham_vi                 TEXT NOT NULL CHECK (pham_vi IN ('Tất cả', 'Món ăn', 'Đồ uống')),
    nguon                   TEXT NOT NULL CHECK (nguon IN ('Đổi điểm', 'Sinh nhật', 'Lên hạng', 'Đợt phát')),
    -- Voucher phát theo đợt: đợt ghi ở dong_dot_phat.voucher_id (không lưu đợt ở đây vì đợt → mẫu voucher)
    ngay_phat               TEXT NOT NULL,
    han_dung                TEXT NOT NULL,
    trang_thai              TEXT NOT NULL DEFAULT 'Còn hiệu lực'
                            CHECK (trang_thai IN ('Còn hiệu lực', 'Đang dùng', 'Đã dùng', 'Hết hạn')),
    hoa_don_id              INTEGER UNIQUE REFERENCES hoa_don(id),   -- liên kết duy nhất voucher – hóa đơn
    tien_giam_thuc_te       INTEGER CHECK (tien_giam_thuc_te >= 0),
    CHECK (han_dung >= ngay_phat),
    CHECK ((trang_thai IN ('Đang dùng', 'Đã dùng')) = (hoa_don_id IS NOT NULL)),
    CHECK ((trang_thai = 'Đã dùng') = (tien_giam_thuc_te IS NOT NULL)),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay_phat) IS ngay_phat),
    CHECK (date(han_dung) IS han_dung)
) STRICT;

CREATE INDEX ix_voucher_khach ON voucher (tai_khoan_khach_id, trang_thai);

CREATE TABLE dot_phat_voucher (                                -- F1.8.9
    id                  INTEGER PRIMARY KEY,
    so_dot              TEXT NOT NULL UNIQUE,                  -- DPV-... (đề xuất)
    mau_voucher_id      INTEGER NOT NULL REFERENCES mau_voucher(id),
    dk_hang_tu_id       INTEGER REFERENCES hang_thanh_vien(id),
    dk_chi_tieu_tu      INTEGER CHECK (dk_chi_tieu_tu >= 0),
    dk_khong_ghe_tu     TEXT,
    nguoi_lap_id        INTEGER NOT NULL REFERENCES nhan_vien(id),
    han_dung            TEXT NOT NULL,                         -- hạn dùng chung của voucher trong đợt (KT-62)
    loi_nhan            TEXT,                                  -- lời nhắn hiện trên app (KT-62)
    -- Nháp → Đã phát (F1.8.9, KT-68): bản nháp chưa có giờ phát, chưa phát voucher nào
    trang_thai          TEXT NOT NULL DEFAULT 'Nháp' CHECK (trang_thai IN ('Nháp', 'Đã phát')),
    thoi_diem_phat      TEXT,
    so_khach_nhan       INTEGER NOT NULL DEFAULT 0 CHECK (so_khach_nhan >= 0), -- cache
    CHECK ((trang_thai = 'Đã phát') = (thoi_diem_phat IS NOT NULL)),
    CHECK (thoi_diem_phat IS NULL OR han_dung >= date(thoi_diem_phat)),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(dk_khong_ghe_tu) IS dk_khong_ghe_tu),
    CHECK (date(han_dung) IS han_dung),
    CHECK (datetime(thoi_diem_phat) IS thoi_diem_phat)
) STRICT;

CREATE TABLE dong_dot_phat (                                   -- n–n đợt phát – tài khoản khách
    dot_phat_voucher_id INTEGER NOT NULL REFERENCES dot_phat_voucher(id),
    tai_khoan_khach_id  INTEGER NOT NULL REFERENCES tai_khoan_khach(id),
    voucher_id          INTEGER NOT NULL UNIQUE REFERENCES voucher(id),
    da_gui_thong_bao    INTEGER NOT NULL DEFAULT 0 CHECK (da_gui_thong_bao IN (0, 1)),
    PRIMARY KEY (dot_phat_voucher_id, tai_khoan_khach_id)
) STRICT;

CREATE TABLE ma_xac_nhan_sms (                                 -- đăng ký, quên mật khẩu, hủy đặt bàn không tài khoản
    id              INTEGER PRIMARY KEY,
    sdt             TEXT NOT NULL,
    muc_dich        TEXT NOT NULL CHECK (muc_dich IN ('Đăng ký', 'Quên mật khẩu', 'Hủy đặt bàn')),
    dat_ban_id      INTEGER REFERENCES dat_ban(id),
    ma_bam          TEXT NOT NULL,                             -- không lưu mã gốc
    thoi_diem_gui   TEXT NOT NULL,
    het_han         TEXT NOT NULL,                             -- ví dụ 5 phút (giả định)
    so_lan_thu      INTEGER NOT NULL DEFAULT 0 CHECK (so_lan_thu BETWEEN 0 AND 5),   -- quá 5 lần thì hết hiệu lực (giả định)
    da_dung_luc     TEXT,                                      -- dùng một lần
    CHECK ((muc_dich = 'Hủy đặt bàn') = (dat_ban_id IS NOT NULL)),
    CHECK (het_han > thoi_diem_gui),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (datetime(thoi_diem_gui) IS thoi_diem_gui),
    CHECK (datetime(het_han) IS het_han),
    CHECK (datetime(da_dung_luc) IS da_dung_luc)
) STRICT;

CREATE INDEX ix_ma_sms ON ma_xac_nhan_sms (sdt, muc_dich, thoi_diem_gui);

-- =====================================================================
-- 3.9. BÁO CÁO (TV2, BFD F1.7)
-- =====================================================================

CREATE TABLE bao_cao_ngay (                                    -- F1.7.6, QT-BC-04
    ngay_kd                 TEXT PRIMARY KEY,
    trang_thai              TEXT NOT NULL DEFAULT 'Chưa chốt' CHECK (trang_thai IN ('Chưa chốt', 'Đã chốt')),
    so_hoa_don              INTEGER CHECK (so_hoa_don >= 0),
    luot_khach              INTEGER CHECK (luot_khach >= 0),
    tam_tinh                INTEGER CHECK (tam_tinh >= 0),
    giam_gia                INTEGER CHECK (giam_gia >= 0),
    phu_thu                 INTEGER CHECK (phu_thu >= 0),
    phi_decor               INTEGER CHECK (phi_decor >= 0),
    hoan_tien               INTEGER CHECK (hoan_tien >= 0),
    coc_bi_giu              INTEGER CHECK (coc_bi_giu >= 0),   -- doanh thu thuần (QT-BC-01): xem v_bao_cao_ngay
    gia_tri_huy_mon         INTEGER CHECK (gia_tri_huy_mon >= 0),
    gia_tri_huy_kho         INTEGER CHECK (gia_tri_huy_kho >= 0),
    gia_tri_chenh_kiem_ke   INTEGER,
    chenh_lech_chot_ca      INTEGER,
    thoi_diem_chot          TEXT,
    nguoi_chot_id           INTEGER REFERENCES nhan_vien(id),     -- không có bước chủ quán duyệt (README §6)
    CHECK (trang_thai <> 'Đã chốt' OR (thoi_diem_chot IS NOT NULL AND nguoi_chot_id IS NOT NULL
           AND tam_tinh IS NOT NULL AND giam_gia IS NOT NULL AND phu_thu IS NOT NULL
           AND phi_decor IS NOT NULL AND hoan_tien IS NOT NULL AND coc_bi_giu IS NOT NULL)),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay_kd) IS ngay_kd),
    CHECK (datetime(thoi_diem_chot) IS thoi_diem_chot)
) STRICT;

CREATE TABLE bao_cao_ngay_pttt (
    ngay_kd             TEXT NOT NULL REFERENCES bao_cao_ngay(ngay_kd),
    phuong_thuc_tt_id   INTEGER NOT NULL REFERENCES phuong_thuc_tt(id),
    so_tien             INTEGER NOT NULL,
    PRIMARY KEY (ngay_kd, phuong_thuc_tt_id),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay_kd) IS ngay_kd)
) STRICT;

CREATE TABLE ghi_chu_bao_cao (
    id                  INTEGER PRIMARY KEY,
    ngay_kd             TEXT NOT NULL REFERENCES bao_cao_ngay(ngay_kd),
    ngay_kd_phat_sinh   TEXT NOT NULL,
    loai_chung_tu       TEXT NOT NULL,
    so_chung_tu         TEXT NOT NULL,
    noi_dung            TEXT NOT NULL,
    thoi_diem           TEXT NOT NULL,
    nguoi_ghi_id        INTEGER REFERENCES nhan_vien(id),
    CHECK (ngay_kd_phat_sinh > ngay_kd),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay_kd) IS ngay_kd),
    CHECK (date(ngay_kd_phat_sinh) IS ngay_kd_phat_sinh),
    CHECK (datetime(thoi_diem) IS thoi_diem)
) STRICT;

CREATE TABLE ds_ban_chay (                                     -- QT-BC-06: lập sau mỗi lần chốt báo cáo ngày
    ngay_kd         TEXT PRIMARY KEY REFERENCES bao_cao_ngay(ngay_kd),
    ky_tu           TEXT NOT NULL,
    ky_den          TEXT NOT NULL,
    so_ngay_chot    INTEGER NOT NULL CHECK (so_ngay_chot >= 7),   -- chưa đủ 7 ngày đã chốt thì không lập
    so_order        INTEGER NOT NULL CHECK (so_order >= 0),       -- dưới 100 thì không dùng lý do tỷ lệ (QT-KQ-09)
    thoi_diem_lap   TEXT NOT NULL,
    CHECK (ky_tu <= ky_den AND ky_den <= ngay_kd),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay_kd) IS ngay_kd),
    CHECK (date(ky_tu) IS ky_tu),
    CHECK (date(ky_den) IS ky_den),
    CHECK (datetime(thoi_diem_lap) IS thoi_diem_lap)
) STRICT;

CREATE TABLE dong_ds_ban_chay (                                -- n–n danh sách bán chạy – món
    ngay_kd         TEXT NOT NULL REFERENCES ds_ban_chay(ngay_kd),
    mon_id          INTEGER NOT NULL REFERENCES mon(id),
    loai_nhom       TEXT NOT NULL CHECK (loai_nhom IN ('Món ăn', 'Đồ uống')),
    thu_hang        INTEGER NOT NULL CHECK (thu_hang > 0),     -- theo số lượng bán
    so_luong        INTEGER NOT NULL CHECK (so_luong > 0),
    ty_le_order     REAL CHECK (ty_le_order BETWEEN 0 AND 100),
    -- Hạng của món trong nhóm thực đơn (nhom_mon) của nó, xét trên mọi món của nhóm lúc lập danh sách,
    -- dùng cho dòng lý do. Không suy được từ các dòng của bảng này (thu_hang chỉ xếp món được hiển thị
    -- trong loai_nhom), nên chỉ phụ thuộc khóa (ngay_kd, mon_id)
    hang_trong_nhom INTEGER NOT NULL CHECK (hang_trong_nhom > 0),
    ly_do_hien_thi  TEXT NOT NULL,                             -- một dòng lý do có số liệu (QT-KQ-09)
    PRIMARY KEY (ngay_kd, mon_id),
    UNIQUE (ngay_kd, loai_nhom, thu_hang),
    -- Định dạng ngày giờ: date YYYY-MM-DD, datetime YYYY-MM-DD HH:MM:SS (KT-55)
    CHECK (date(ngay_kd) IS ngay_kd)
) STRICT;

-- =====================================================================
-- 9. VIEW
-- =====================================================================

-- Ngưỡng hạng của chính sách điểm đang có hiệu lực (F1.8.2 mức còn thiếu để lên hạng, xét hạng ngày 1)
CREATE VIEW v_nguong_hang_hien_hanh AS
SELECT h.id AS hang_thanh_vien_id, h.ma, h.ten, h.thu_tu, h.la_khach_quen,
       n.chi_tieu_toi_thieu, n.mau_voucher_len_hang_id, n.hien_tren_hd_dat_ban, n.chinh_sach_diem_id
FROM nguong_hang n
JOIN hang_thanh_vien h ON h.id = n.hang_thanh_vien_id
WHERE n.chinh_sach_diem_id = (SELECT id FROM chinh_sach_diem
                               WHERE trang_thai = 'Đã ban hành' AND hieu_luc_tu <= date('now', 'localtime')
                               ORDER BY hieu_luc_tu DESC LIMIT 1);

-- Vai trò của từng nhân viên, dùng cho kiểm tra quyền trong trigger và ứng dụng
CREATE VIEW v_nhan_vien_vai_tro AS
SELECT tk.nhan_vien_id, vt.ma AS vai_tro, pq.quyen_bep_truong
FROM tai_khoan tk
JOIN phan_quyen pq ON pq.tai_khoan_id = tk.id
JOIN vai_tro vt    ON vt.id = pq.vai_tro_id
WHERE tk.loai = 'Cá nhân' AND tk.trang_thai = 'Hoạt động';

-- Người đang trực từng máy (QT-NV-07). Thủ tục nghiệp vụ trên tài khoản máy lấy người trực từ đây.
-- Dòng lịch ca của lượt trực là ca hiệu lực của người trực trong ngày kinh doanh, ở vị trí được nhận máy.
CREATE VIEW v_nguoi_truc_hien_tai AS
SELECT tb.id AS thiet_bi_id, tb.ten AS thiet_bi, tk.id AS tai_khoan_id, tk.loai_may, l.nhan_vien_id, nv.ho_ten,
       l.gio_nhan, l.can_cu,
       (SELECT p.id FROM phan_ca p
          JOIN vi_tri_nhan_may v ON v.vi_tri_id = p.vi_tri_id AND v.tai_khoan_id = tk.id
         WHERE l.can_cu = 'Lịch ca' AND p.nhan_vien_id = l.nhan_vien_id AND p.trang_thai = 'Hiệu lực'
           AND p.ngay = date(l.gio_nhan, '-6 hours')
         ORDER BY p.id DESC LIMIT 1) AS phan_ca_id
FROM luot_truc_may l
JOIN thiet_bi tb  ON tb.id = l.thiet_bi_id
JOIN tai_khoan tk ON tk.id = tb.tai_khoan_id
JOIN nhan_vien nv ON nv.id = l.nhan_vien_id
WHERE l.gio_giao IS NULL;

-- Ca qua nửa đêm khi giờ kết thúc ≤ giờ bắt đầu (ca B kết thúc 00:00)
CREATE VIEW v_ca_lam_viec AS
SELECT c.*, (c.gio_ket_thuc <= c.gio_bat_dau) AS qua_nua_dem
FROM ca_lam_viec c;

-- Dòng lịch ca kèm lịch ca tuần (thứ Hai của tuần chứa ngày)
CREATE VIEW v_phan_ca AS
SELECT p.*, l.id AS lich_ca_tuan_id, l.trang_thai AS trang_thai_lich
FROM phan_ca p
LEFT JOIN lich_ca_tuan l ON l.tuan_bat_dau = date(p.ngay, '-6 days', 'weekday 1');

-- Khung giờ thực của từng dòng lịch ca, dùng kiểm tra ca đang hiệu lực (QT-NV-04).
-- Ứng dụng: ... WHERE nhan_vien_id = ? AND ? >= bat_dau AND ? < ket_thuc AND da_cham_vao = 1
-- Chỗ còn thiếu so với định biên trong lịch ca tuần (QT-NV-02): màn F1.6.2 cảnh báo khi xếp, không chặn
CREATE VIEW v_lich_ca_thieu_nguoi AS
WITH RECURSIVE so(n) AS (SELECT 0 UNION ALL SELECT n + 1 FROM so WHERE n < 6),
ngay AS (SELECT l.id AS lich_ca_tuan_id, date(l.tuan_bat_dau, '+' || n || ' days') AS ngay FROM lich_ca_tuan l, so),
dem AS (
    SELECT n.lich_ca_tuan_id, n.ngay, b.ca_lam_viec_id, b.vi_tri_id, b.so_toi_thieu,
           (SELECT count(*) FROM phan_ca p WHERE p.ngay = n.ngay AND p.ca_lam_viec_id = b.ca_lam_viec_id
               AND p.vi_tri_id = b.vi_tri_id AND p.trang_thai = 'Hiệu lực') AS so_da_xep
      FROM ngay n
      JOIN dinh_bien b ON b.loai_ngay = CASE WHEN strftime('%w', n.ngay) IN ('5', '6', '0') THEN 'Cuối tuần' ELSE 'Thường' END)
SELECT *, so_toi_thieu - so_da_xep AS so_con_thieu FROM dem WHERE so_da_xep < so_toi_thieu;

CREATE VIEW v_phan_ca_khung_gio AS
SELECT p.id AS phan_ca_id, p.nhan_vien_id, p.ngay, c.ma AS ca, p.vi_tri_id, p.vai_thu_ngan, p.khu_vuc_id,
       datetime(p.ngay || ' ' || c.gio_bat_dau) AS bat_dau,
       datetime(p.ngay || ' ' || c.gio_ket_thuc,
                CASE WHEN c.gio_ket_thuc <= c.gio_bat_dau THEN '+1 day' ELSE '+0 day' END) AS ket_thuc,
       (cc.gio_vao IS NOT NULL) AS da_cham_vao
FROM phan_ca p
JOIN ca_lam_viec c ON c.id = p.ca_lam_viec_id
LEFT JOIN cham_cong cc ON cc.phan_ca_id = p.id
WHERE p.trang_thai = 'Hiệu lực';

-- Đăng ký ca đã gửi, kèm cờ đã được xếp vào lịch chưa (F1.6.10 → F1.6.2).
-- Đúng hạn: gửi trước 00:00 thứ Năm của tuần trước tuần đăng ký (giả định cách hiểu "gửi trước thứ Năm").
CREATE VIEW v_dang_ky_ca AS
SELECT p.tuan_bat_dau, p.nhan_vien_id, nv.ho_ten, d.ngay, c.ma AS ca, d.ghi_chu,
       coalesce(p.thoi_diem_gui < date(p.tuan_bat_dau, '-4 days'), 0) AS dung_han,
       EXISTS (SELECT 1 FROM phan_ca pc
                WHERE pc.nhan_vien_id = p.nhan_vien_id AND pc.ngay = d.ngay
                  AND pc.ca_lam_viec_id = d.ca_lam_viec_id AND pc.trang_thai = 'Hiệu lực') AS da_xep
FROM phieu_dang_ky_ca p
JOIN dong_dang_ky_ca d ON d.phieu_dang_ky_ca_id = p.id
JOIN nhan_vien nv      ON nv.id = p.nhan_vien_id
JOIN ca_lam_viec c     ON c.id = d.ca_lam_viec_id
WHERE p.trang_thai = 'Đã gửi';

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

-- Giá bán kèm ngày hiệu lực của phiếu đã ban hành
CREATE VIEW v_gia_ban AS
SELECT g.*, p.hieu_luc_tu
FROM gia_ban g
JOIN phieu_ban_hanh_gia p ON p.id = g.phieu_ban_hanh_gia_id
WHERE p.trang_thai = 'Đã ban hành';

-- Giá hiện hành (QT-TD-01)
CREATE VIEW v_gia_hien_hanh AS
SELECT g.mon_id, g.gia, g.hieu_luc_tu
FROM v_gia_ban g
WHERE g.hieu_luc_tu = (SELECT max(g2.hieu_luc_tu) FROM v_gia_ban g2
                       WHERE g2.mon_id = g.mon_id
                         AND g2.hieu_luc_tu <= datetime('now', 'localtime'));

-- Định mức đang có hiệu lực (đã duyệt, chưa hết hiệu lực)
CREATE VIEW v_dinh_muc_hien_hanh AS
SELECT mon_id, nguyen_lieu_id, luong_dung
FROM dinh_muc
WHERE trang_thai = 'Đã duyệt'
  AND hieu_luc_tu <= datetime('now', 'localtime')
  AND (hieu_luc_den IS NULL OR hieu_luc_den > datetime('now', 'localtime'));

-- Tồn khả dụng = tồn sổ sách − lượng đang giữ − tồn các lô hết hạn (QT-KH-06, 10)
CREATE VIEW v_ton_kha_dung AS
SELECT nl.id AS nguyen_lieu_id, nl.ma, nl.ten, nl.loai, nl.dvt_kho,
       nl.ton_so_sach, nl.luong_dang_giu,
       coalesce(hh.ton_het_han, 0) AS ton_het_han,
       round(nl.ton_so_sach - nl.luong_dang_giu - coalesce(hh.ton_het_han, 0), 3) AS ton_kha_dung
FROM nguyen_lieu nl
LEFT JOIN (SELECT nguyen_lieu_id, sum(ton_lo) AS ton_het_han
           FROM lo_hang WHERE trang_thai = 'Hết hạn'
           GROUP BY nguyen_lieu_id) hh ON hh.nguyen_lieu_id = nl.id;

-- Số phần còn bán được của món có định mức (QT-KH-06)
CREATE VIEW v_so_phan_con_ban AS
SELECT dm.mon_id,
       min(CASE WHEN tk.ton_kha_dung <= 0 THEN 0
                ELSE CAST((tk.ton_kha_dung + 0.0005) / dm.luong_dung AS INTEGER) END) AS so_phan_con_ban
FROM v_dinh_muc_hien_hanh dm
JOIN v_ton_kha_dung tk ON tk.nguyen_lieu_id = dm.nguyen_lieu_id
GROUP BY dm.mon_id;

-- Thực đơn cho app gọi món: món đang bán, giá hiện hành, số phần còn bán
-- (NULL nghĩa là món không giới hạn theo tồn, ví dụ khăn lạnh, đá)
CREATE VIEW v_thuc_don AS
SELECT m.id AS mon_id, m.ma, m.ten, nm.ten AS nhom, nm.loai AS loai_nhom, m.don_vi_ban, m.noi_che_bien,
       m.thoi_gian_chuan_phut, g.gia, m.trang_thai, m.ly_do_tam_ngung,
       CASE WHEN m.co_dinh_muc = 1 THEN coalesce(sp.so_phan_con_ban, 0) END AS so_phan_con_ban
FROM mon m
JOIN nhom_mon nm ON nm.id = m.nhom_mon_id
LEFT JOIN v_gia_hien_hanh g ON g.mon_id = m.id
LEFT JOIN v_so_phan_con_ban sp ON sp.mon_id = m.id
WHERE m.trang_thai <> 'Ngừng kinh doanh';

-- Thẻ kho: mỗi giao dịch kèm tồn sau giao dịch (F1.4.12, YC-KH-05)
CREATE VIEW v_the_kho AS
SELECT g.id, g.thoi_diem, g.ngay_kd, g.nguyen_lieu_id, nl.ten AS nguyen_lieu, g.ma_lo, g.loai,
       g.so_luong, g.gia_von, CAST(round(g.so_luong * g.gia_von) AS INTEGER) + g.gia_tri_dieu_chinh AS gia_tri,
       round(sum(g.so_luong) OVER (PARTITION BY g.nguyen_lieu_id ORDER BY g.id), 3) AS ton_sau
FROM giao_dich_kho g
JOIN nguyen_lieu nl ON nl.id = g.nguyen_lieu_id;

-- Lô hàng và số ngày còn lại tính theo ngày kinh doanh hiện tại (QT-KH-09)
CREATE VIEW v_lo_hang_con_han AS
SELECT l.nguyen_lieu_id, l.ma_lo, nl.ten AS nguyen_lieu, l.ton_lo, l.han_su_dung, l.trang_thai,
       CAST(julianday(l.han_su_dung) - julianday(date('now', 'localtime', '-6 hours')) AS INTEGER) AS so_ngay_con_lai,
       nl.nguong_can_han_ngay
FROM lo_hang l
JOIN nguyen_lieu nl ON nl.id = l.nguyen_lieu_id
WHERE l.ton_lo > 0;

-- Doanh thu thuần theo ngày kinh doanh (QT-BC-01)
CREATE VIEW v_doanh_thu_ngay AS
WITH hd AS (
    SELECT ngay_kd,
           count(*)                                                        AS so_hoa_don,
           sum(CASE WHEN thu_tu_tach = 1 THEN so_khach ELSE 0 END)         AS luot_khach,
           sum(tam_tinh)                                                   AS tam_tinh,
           sum(tien_giam_uu_dai + tien_giam_ngoai_ct)                      AS giam_gia,
           sum(phu_thu_phong_rieng + phu_thu_ngay_le)                      AS phu_thu,
           sum(phi_decor)                                                  AS phi_decor
    FROM hoa_don WHERE trang_thai = 'Đã thanh toán' GROUP BY ngay_kd),
ht AS (
    SELECT ngay_kd, sum(so_tien_hoan) AS hoan_tien
    FROM phieu_hoan_tien WHERE trang_thai = 'Đã duyệt' GROUP BY ngay_kd),
coc AS (
    SELECT ngay_kd_ghi_doanh_thu AS ngay_kd, sum(so_tien) AS coc_bi_giu
    FROM phieu_thu_coc WHERE trang_thai = 'Đã chuyển doanh thu' GROUP BY ngay_kd_ghi_doanh_thu),
ngay AS (SELECT ngay_kd FROM hd UNION SELECT ngay_kd FROM ht UNION SELECT ngay_kd FROM coc)
SELECT n.ngay_kd,
       coalesce(hd.so_hoa_don, 0) AS so_hoa_don, coalesce(hd.luot_khach, 0) AS luot_khach,
       coalesce(hd.tam_tinh, 0) AS tam_tinh, coalesce(hd.giam_gia, 0) AS giam_gia,
       coalesce(hd.phu_thu, 0) AS phu_thu, coalesce(hd.phi_decor, 0) AS phi_decor,
       coalesce(ht.hoan_tien, 0) AS hoan_tien, coalesce(coc.coc_bi_giu, 0) AS coc_bi_giu,
       coalesce(hd.tam_tinh, 0) - coalesce(hd.giam_gia, 0) + coalesce(hd.phu_thu, 0)
         + coalesce(hd.phi_decor, 0) - coalesce(ht.hoan_tien, 0) + coalesce(coc.coc_bi_giu, 0) AS doanh_thu_thuan
FROM ngay n
LEFT JOIN hd  ON hd.ngay_kd  = n.ngay_kd
LEFT JOIN ht  ON ht.ngay_kd  = n.ngay_kd
LEFT JOIN coc ON coc.ngay_kd = n.ngay_kd;

-- Món bán chạy theo ngày kinh doanh (QT-BC-02)
CREATE VIEW v_mon_ban_chay AS
SELECT h.ngay_kd, m.id AS mon_id, m.ma, m.ten, nm.loai AS loai_nhom,
       sum(dh.so_luong) AS so_luong,
       sum(dh.so_luong * d.gia_luc_goi - dh.giam_gia_phan_bo)
         - coalesce(sum((SELECT sum(dho.so_tien) FROM dong_hoan dho
                          JOIN phieu_hoan_tien p ON p.id = dho.phieu_hoan_tien_id
                         WHERE dho.dong_hoa_don_id = dh.id AND p.trang_thai = 'Đã duyệt')), 0) AS doanh_thu
FROM dong_hoa_don dh
JOIN hoa_don h     ON h.id = dh.hoa_don_id AND h.trang_thai = 'Đã thanh toán'
JOIN dong_order d  ON d.id = dh.dong_order_id
JOIN mon m         ON m.id = d.mon_id
JOIN nhom_mon nm   ON nm.id = m.nhom_mon_id
GROUP BY h.ngay_kd, m.id;

-- Thời gian ra món của từng dòng (QT-BC-05); không tính dòng hủy trước chế biến
CREATE VIEW v_thoi_gian_ra_mon AS
SELECT d.id AS dong_order_id, o.ngay_kd, m.ma, m.ten, m.noi_che_bien,
       coalesce(d.thoi_diem_xac_nhan, d.thoi_diem_goi) AS bat_dau_tinh,
       d.han_ra_mon, d.thoi_diem_xong,
       CAST(round((julianday(d.thoi_diem_xong)
             - julianday(coalesce(d.thoi_diem_xac_nhan, d.thoi_diem_goi))) * 1440) AS INTEGER) AS so_phut,
       (d.thoi_diem_xong > d.han_ra_mon) AS tre_han
FROM dong_order d
JOIN don_goi_mon o ON o.id = d.don_goi_mon_id
JOIN mon m ON m.id = d.mon_id
WHERE d.thoi_diem_xong IS NOT NULL AND d.trang_thai <> 'Đã hủy';

-- =====================================================================
-- VIEW THUỘC TÍNH DẪN XUẤT (thiết kế mục 12, BCNF)
-- Giá trị tính được từ các cột khác (thành tiền, chênh lệch, tổng phải trả...) không lưu
-- trong bảng để bảng đạt BCNF; ứng dụng đọc qua view v_<tên bảng> dưới đây.
-- =====================================================================

CREATE VIEW v_dong_nhap AS
SELECT d.*,
       round(d.so_luong_giao - d.so_luong_tra_lai, 3)                                  AS so_luong_nhap,
       round((d.so_luong_giao - d.so_luong_tra_lai) * d.he_so_quy_doi, 3)              AS so_luong_kho,
       CAST(round((d.so_luong_giao - d.so_luong_tra_lai) * d.don_gia) AS INTEGER)      AS thanh_tien,
       l.ma_lo, l.han_su_dung, l.ngay_san_xuat
FROM dong_nhap d
LEFT JOIN lo_hang l ON l.dong_nhap_id = d.id;

CREATE VIEW v_dong_xuat AS
SELECT d.*, CAST(round(d.so_luong * d.gia_von) AS INTEGER) AS gia_tri
FROM dong_xuat d;

CREATE VIEW v_dong_kiem_ke AS
SELECT d.*, round(d.so_thuc_te - (d.ton_so_sach - d.luong_da_ra_mon), 3) AS chenh_lech
FROM dong_kiem_ke d;

-- Nguyên liệu, lô của dòng điều chỉnh lấy từ chứng từ gốc; thay đổi tồn có dấu
CREATE VIEW v_dong_dieu_chinh AS
SELECT d.*, p.loai AS loai_phieu,
       coalesce(dn.nguyen_lieu_id, dx.nguyen_lieu_id, kk.nguyen_lieu_id) AS nguyen_lieu_id,
       coalesce(ln.ma_lo, dx.ma_lo, kk.ma_lo, d.ma_lo)                    AS ma_lo_hieu_luc,
       round(CASE WHEN d.dong_xuat_id IS NOT NULL THEN d.so_luong_truoc - d.so_luong_sau
                  ELSE d.so_luong_sau - d.so_luong_truoc END, 3)           AS thay_doi_ton
FROM dong_dieu_chinh d
JOIN phieu_dieu_chinh p   ON p.id = d.phieu_dieu_chinh_id
LEFT JOIN dong_nhap dn    ON dn.id = d.dong_nhap_id
LEFT JOIN lo_hang ln      ON ln.dong_nhap_id = d.dong_nhap_id
LEFT JOIN dong_xuat dx    ON dx.id = d.dong_xuat_id
LEFT JOIN dong_kiem_ke kk ON kk.id = p.dong_kiem_ke_id;

CREATE VIEW v_giu_ton AS
SELECT g.*, round(g.luong_giu - g.luong_da_tra - g.luong_da_xuat, 3) AS luong_con_giu
FROM giu_ton g;

CREATE VIEW v_dong_order AS
SELECT d.*, d.so_luong_goi - d.so_luong_tra_lai - d.so_luong_huy AS so_luong_tinh,
       t.tach_tu_dong_id
FROM dong_order d
LEFT JOIN dong_order_tach t ON t.dong_order_id = d.id;

CREATE VIEW v_hoa_don AS
SELECT h.*, o.ban_id, v.id AS voucher_id,
       CASE WHEN h.chuong_trinh_giam_gia_id IS NOT NULL THEN 'Chương trình'
            WHEN v.id IS NOT NULL THEN 'Voucher'
            ELSE 'Không' END                                                    AS loai_uu_dai,
       h.tam_tinh - h.tien_giam_uu_dai - h.tien_giam_ngoai_ct
         + h.phu_thu_phong_rieng + h.phu_thu_ngay_le + h.phi_decor             AS tong_cong,
       h.tam_tinh - h.tien_giam_uu_dai - h.tien_giam_ngoai_ct
         + h.phu_thu_phong_rieng + h.phu_thu_ngay_le + h.phi_decor - h.tru_coc AS tong_phai_tra
FROM hoa_don h
JOIN don_goi_mon o ON o.id = h.don_goi_mon_id
LEFT JOIN voucher v ON v.hoa_don_id = h.id;

CREATE VIEW v_dong_hoa_don AS
SELECT dh.*, d.gia_luc_goi AS don_gia, dh.so_luong * d.gia_luc_goi AS thanh_tien
FROM dong_hoa_don dh
JOIN dong_order d ON d.id = dh.dong_order_id;

CREATE VIEW v_khoan_thanh_toan AS
SELECT k.*, k.tien_khach_dua - k.so_tien AS tien_thua
FROM khoan_thanh_toan k;

-- Số hệ thống của từng phương thức: thu − hoàn + thu cọc − hoàn cọc, tiền mặt cộng tiền đầu ca (QT-HD-07)
CREATE VIEW v_dong_chot_ca AS
SELECT x.*, x.so_thuc_te - x.so_he_thong AS chenh_lech
FROM (SELECT d.*, t.la_tien_mat,
             d.thu_hoa_don - d.hoan_tien + d.thu_coc - d.hoan_coc
               + CASE WHEN t.la_tien_mat = 1 THEN p.tien_dau_ca ELSE 0 END AS so_he_thong
        FROM dong_chot_ca d
        JOIN phieu_chot_ca p ON p.id = d.phieu_chot_ca_id
        JOIN phuong_thuc_tt t ON t.id = d.phuong_thuc_tt_id) x;

-- Tiền mặt của phiếu chốt ca lấy từ dòng tiền mặt
CREATE VIEW v_phieu_chot_ca AS
SELECT p.*, c.so_he_thong AS tien_mat_he_thong, c.so_thuc_te AS tien_mat_thuc_te, c.chenh_lech
FROM phieu_chot_ca p
LEFT JOIN v_dong_chot_ca c ON c.phieu_chot_ca_id = p.id AND c.la_tien_mat = 1;

-- Loại bàn hiệu lực của đặt bàn: loại của khu chứa bàn đã xếp, nếu chưa xếp thì của khu mong muốn,
-- nếu không có thì loại khách yêu cầu (QT-BG-01)
CREATE VIEW v_dat_ban AS
SELECT d.*, coalesce(kb.loai_xep, km.loai_xep, d.loai_ban_yeu_cau) AS loai_ban
FROM dat_ban d
LEFT JOIN ban b      ON b.id = d.ban_id
LEFT JOIN khu_vuc kb ON kb.id = b.khu_vuc_id
LEFT JOIN khu_vuc km ON km.id = d.khu_vuc_mong_muon_id;

-- Bàn liền kề đủ hai chiều (ban_lien_ke chỉ lưu cặp ban_id < ban_lien_ke_id)
CREATE VIEW v_ban_lien_ke AS
SELECT ban_id, ban_lien_ke_id FROM ban_lien_ke
UNION ALL
SELECT ban_lien_ke_id, ban_id FROM ban_lien_ke;

-- Bàn đang thuộc order mở: bàn chính và các bàn đang ghép (QT-BG-01, KT-65)
CREATE VIEW v_ban_dang_mo AS
SELECT o.ban_id, o.id AS don_goi_mon_id, 'Bàn chính' AS vai_tro
FROM don_goi_mon o WHERE o.trang_thai = 'Đang mở'
UNION ALL
SELECT g.ban_id, g.don_goi_mon_id, 'Bàn ghép'
FROM order_ban_ghep g JOIN don_goi_mon o ON o.id = g.don_goi_mon_id
WHERE o.trang_thai = 'Đang mở' AND g.thoi_diem_bo IS NULL;

-- Dòng order còn phần chưa nằm trên hóa đơn đã thanh toán (QT-HD-10, KT-40): số cần tính tiền
-- = gọi − trả lại − hủy; số đã tính = tổng số lượng trên các hóa đơn Đã thanh toán
CREATE VIEW v_dong_order_chua_tinh_tien AS
SELECT x.* FROM (
    SELECT d.don_goi_mon_id, d.id AS dong_order_id,
           d.so_luong_goi - d.so_luong_tra_lai - d.so_luong_huy AS so_luong_can_tinh,
           (SELECT coalesce(sum(dh.so_luong), 0) FROM dong_hoa_don dh
              JOIN hoa_don h ON h.id = dh.hoa_don_id AND h.trang_thai = 'Đã thanh toán'
             WHERE dh.dong_order_id = d.id) AS so_luong_da_tinh
      FROM dong_order d) x
WHERE x.so_luong_da_tinh < x.so_luong_can_tinh;

-- Doanh thu thuần của báo cáo đã chốt (QT-BC-01)
CREATE VIEW v_bao_cao_ngay AS
SELECT b.*, b.tam_tinh - b.giam_gia + b.phu_thu + b.phi_decor - b.hoan_tien + b.coc_bi_giu AS doanh_thu_thuan
FROM bao_cao_ngay b;

-- Kết quả xét hạng kèm chính sách đã dùng
CREATE VIEW v_lich_su_hang AS
SELECT l.*, (SELECT c.id FROM chinh_sach_diem c WHERE c.trang_thai = 'Đã ban hành' AND c.hieu_luc_tu <= l.ky_xet
              ORDER BY c.hieu_luc_tu DESC LIMIT 1) AS chinh_sach_diem_id
FROM lich_su_hang l;

-- =====================================================================
-- TRIGGER: CẬP NHẬT CỘT CACHE (mục 6.4 của thiết kế)
-- =====================================================================

-- Sổ cái kho → tồn sổ sách, giá vốn bình quân, tồn lô (QT-KH-01)
CREATE TRIGGER trg_gdk_cap_nhat_ton AFTER INSERT ON giao_dich_kho
BEGIN
    UPDATE nguyen_lieu
       SET gia_von_binh_quan = CASE
               -- Nhập, tồn đầu kỳ, hoặc điều chỉnh số lượng của một dòng nhập (F1.4.15):
               -- bình quân gia quyền theo đơn giá của giao dịch
               WHEN NEW.loai IN ('Tồn đầu kỳ', 'Nhập')
                 OR (NEW.loai = 'Điều chỉnh' AND EXISTS (SELECT 1 FROM dong_dieu_chinh
                                                         WHERE id = NEW.dong_dieu_chinh_id AND dong_nhap_id IS NOT NULL)) THEN
                   CASE WHEN ton_so_sach + NEW.so_luong <= 0 THEN gia_von_binh_quan
                        WHEN ton_so_sach <= 0 THEN round(NEW.gia_von, 2)
                        ELSE max(0, round((ton_so_sach * gia_von_binh_quan + NEW.so_luong * NEW.gia_von)
                                          / (ton_so_sach + NEW.so_luong), 2)) END
               -- Sửa đơn giá nhập: dồn phần chênh vào giá vốn của hàng đang tồn (đề xuất)
               WHEN NEW.loai = 'Điều chỉnh giá' THEN
                   CASE WHEN ton_so_sach > 0
                        THEN max(0, round((ton_so_sach * gia_von_binh_quan + NEW.gia_tri_dieu_chinh) / ton_so_sach, 2))
                        ELSE gia_von_binh_quan END
               ELSE gia_von_binh_quan END,
           ton_so_sach = round(ton_so_sach + NEW.so_luong, 3),
           gdk_da_ap_id = NEW.id
     WHERE id = NEW.nguyen_lieu_id;
    UPDATE lo_hang SET ton_lo = round((SELECT sum(so_luong) FROM giao_dich_kho
                                        WHERE nguyen_lieu_id = NEW.nguyen_lieu_id AND ma_lo = NEW.ma_lo), 3)
     WHERE nguyen_lieu_id = NEW.nguyen_lieu_id AND ma_lo = NEW.ma_lo;
END;

-- Giữ tồn → lượng đang giữ của nguyên liệu (lượng còn giữ = giữ − đã trả − đã xuất), tính lại từ giu_ton
CREATE TRIGGER trg_giu_ton_them AFTER INSERT ON giu_ton
BEGIN
    UPDATE nguyen_lieu SET luong_dang_giu = round((SELECT coalesce(sum(luong_giu - luong_da_tra - luong_da_xuat), 0)
                                                    FROM giu_ton WHERE nguyen_lieu_id = NEW.nguyen_lieu_id), 3)
     WHERE id = NEW.nguyen_lieu_id;
END;

CREATE TRIGGER trg_giu_ton_sua AFTER UPDATE ON giu_ton
BEGIN
    UPDATE nguyen_lieu SET luong_dang_giu = round((SELECT coalesce(sum(luong_giu - luong_da_tra - luong_da_xuat), 0)
                                                    FROM giu_ton WHERE nguyen_lieu_id = nguyen_lieu.id), 3)
     WHERE id IN (OLD.nguyen_lieu_id, NEW.nguyen_lieu_id);
END;

-- Dòng hóa đơn → tạm tính (số lượng × giá lúc gọi của dòng order)
CREATE TRIGGER trg_dhd_tam_tinh_them AFTER INSERT ON dong_hoa_don
BEGIN
    UPDATE hoa_don SET tam_tinh = (SELECT coalesce(sum(dh.so_luong * d.gia_luc_goi), 0)
                                     FROM dong_hoa_don dh JOIN dong_order d ON d.id = dh.dong_order_id
                                    WHERE dh.hoa_don_id = NEW.hoa_don_id)
     WHERE id = NEW.hoa_don_id;
END;

CREATE TRIGGER trg_dhd_tam_tinh_sua AFTER UPDATE OF so_luong ON dong_hoa_don
BEGIN
    UPDATE hoa_don SET tam_tinh = (SELECT coalesce(sum(dh.so_luong * d.gia_luc_goi), 0)
                                     FROM dong_hoa_don dh JOIN dong_order d ON d.id = dh.dong_order_id
                                    WHERE dh.hoa_don_id = NEW.hoa_don_id)
     WHERE id = NEW.hoa_don_id;
END;

-- Sổ điểm → điểm hiện có
CREATE TRIGGER trg_gdd_diem AFTER INSERT ON giao_dich_diem
BEGIN
    UPDATE tai_khoan_khach SET diem_hien_co = (SELECT sum(so_diem) FROM giao_dich_diem
                                                WHERE tai_khoan_khach_id = NEW.tai_khoan_khach_id)
     WHERE id = NEW.tai_khoan_khach_id;
END;

-- Tổng tiền phiếu nhập, tổng giá trị phiếu xuất, số khách nhận voucher: tính lại từ các dòng
CREATE TRIGGER trg_dong_nhap_tong AFTER INSERT ON dong_nhap
BEGIN
    UPDATE phieu_nhap SET tong_tien = (SELECT coalesce(sum(thanh_tien), 0) FROM v_dong_nhap
                                        WHERE phieu_nhap_id = NEW.phieu_nhap_id)
     WHERE id = NEW.phieu_nhap_id;
END;

CREATE TRIGGER trg_dong_xuat_tong AFTER INSERT ON dong_xuat
BEGIN
    UPDATE phieu_xuat SET tong_gia_tri = (SELECT coalesce(sum(gia_tri), 0) FROM v_dong_xuat
                                           WHERE phieu_xuat_id = NEW.phieu_xuat_id)
     WHERE id = NEW.phieu_xuat_id;
END;

-- Dòng xuất được sửa khi phiếu còn Chờ xác nhận (trg_dong_xuat_khoa): tính lại tổng phiếu cũ và mới
CREATE TRIGGER trg_dong_xuat_tong_sua AFTER UPDATE OF phieu_xuat_id, so_luong, gia_von ON dong_xuat
BEGIN
    UPDATE phieu_xuat SET tong_gia_tri = (SELECT coalesce(sum(gia_tri), 0) FROM v_dong_xuat
                                           WHERE phieu_xuat_id = phieu_xuat.id)
     WHERE id IN (OLD.phieu_xuat_id, NEW.phieu_xuat_id);
END;

CREATE TRIGGER trg_dong_dot_phat_dem AFTER INSERT ON dong_dot_phat
BEGIN
    UPDATE dot_phat_voucher SET so_khach_nhan = (SELECT count(*) FROM dong_dot_phat
                                                  WHERE dot_phat_voucher_id = NEW.dot_phat_voucher_id)
     WHERE id = NEW.dot_phat_voucher_id;
END;

-- Nhật ký hủy món, trả đồ uống → số lượng hủy, trả lại của dòng order (QT-BG-04, 06). Tính các lần
-- hủy đã có hiệu lực: Đã hủy (trước chế biến, dòng QR) và Đã duyệt (sau chế biến).
CREATE TRIGGER trg_huy_mon_so_luong_them AFTER INSERT ON huy_mon
WHEN NEW.trang_thai IN ('Đã hủy', 'Đã duyệt')
BEGIN
    UPDATE dong_order SET so_luong_huy = (SELECT coalesce(sum(so_luong), 0) FROM huy_mon
                                           WHERE dong_order_id = NEW.dong_order_id
                                             AND trang_thai IN ('Đã hủy', 'Đã duyệt'))
     WHERE id = NEW.dong_order_id;
END;

CREATE TRIGGER trg_huy_mon_so_luong_duyet AFTER UPDATE OF trang_thai ON huy_mon
WHEN NEW.trang_thai IN ('Đã hủy', 'Đã duyệt') AND OLD.trang_thai NOT IN ('Đã hủy', 'Đã duyệt')
BEGIN
    UPDATE dong_order SET so_luong_huy = (SELECT coalesce(sum(so_luong), 0) FROM huy_mon
                                           WHERE dong_order_id = NEW.dong_order_id
                                             AND trang_thai IN ('Đã hủy', 'Đã duyệt'))
     WHERE id = NEW.dong_order_id;
END;

CREATE TRIGGER trg_tra_lai_so_luong AFTER INSERT ON tra_lai_do_uong
BEGIN
    UPDATE dong_order SET so_luong_tra_lai = (SELECT coalesce(sum(so_luong), 0) FROM tra_lai_do_uong
                                               WHERE dong_order_id = NEW.dong_order_id)
     WHERE id = NEW.dong_order_id;
END;

-- =====================================================================
-- TRIGGER: CỘT CACHE LUÔN BẰNG NGUỒN (mục 6.4)
-- Các trigger trên tính lại cache từ nguồn. Các trigger dưới đây chặn ghi thẳng một giá trị
-- khác nguồn vào cột cache, kể cả khi thêm dòng mới với cache khác 0.
-- =====================================================================

CREATE TRIGGER trg_nguyen_lieu_cache_them BEFORE INSERT ON nguyen_lieu
WHEN NEW.ton_so_sach <> 0 OR NEW.luong_dang_giu <> 0 OR NEW.gia_von_binh_quan <> 0 OR NEW.gdk_da_ap_id IS NOT NULL
BEGIN
    SELECT RAISE(ABORT, 'Mục 6.4: nguyên liệu mới có tồn, lượng giữ, giá vốn bằng 0; tồn đầu kỳ ghi bằng giao_dich_kho');
END;

-- Tồn sổ sách = Σ sổ cái; lượng đang giữ = Σ lượng còn giữ; giá vốn bình quân chỉ đổi khi áp đúng
-- giao dịch kho mới nhất chưa áp (gdk_da_ap_id tăng lên id đó), tức là chỉ trg_gdk_cap_nhat_ton đổi được
CREATE TRIGGER trg_nguyen_lieu_cache BEFORE UPDATE OF ton_so_sach, luong_dang_giu, gia_von_binh_quan, gdk_da_ap_id
    ON nguyen_lieu
BEGIN
    SELECT RAISE(ABORT, 'Mục 6.4: ton_so_sach phải bằng tổng sổ cái kho; ghi giao_dich_kho thay vì sửa thẳng')
     WHERE round(NEW.ton_so_sach, 3) <> round((SELECT coalesce(sum(so_luong), 0) FROM giao_dich_kho
                                                WHERE nguyen_lieu_id = NEW.id), 3);
    SELECT RAISE(ABORT, 'Mục 6.4: luong_dang_giu phải bằng tổng lượng còn giữ của giu_ton')
     WHERE round(NEW.luong_dang_giu, 3) <> round((SELECT coalesce(sum(luong_giu - luong_da_tra - luong_da_xuat), 0)
                                                   FROM giu_ton WHERE nguyen_lieu_id = NEW.id), 3);
    SELECT RAISE(ABORT, 'Mục 6.4: giá vốn bình quân chỉ đổi khi ghi giao dịch kho mới')
     WHERE (NEW.gia_von_binh_quan IS NOT OLD.gia_von_binh_quan OR NEW.gdk_da_ap_id IS NOT OLD.gdk_da_ap_id)
       AND NOT (NEW.gdk_da_ap_id IS NOT OLD.gdk_da_ap_id
                AND NEW.gdk_da_ap_id = (SELECT max(id) FROM giao_dich_kho WHERE nguyen_lieu_id = NEW.id));
END;

CREATE TRIGGER trg_lo_hang_cache BEFORE UPDATE OF ton_lo ON lo_hang
WHEN round(NEW.ton_lo, 3) <> round((SELECT coalesce(sum(so_luong), 0) FROM giao_dich_kho
                                     WHERE nguyen_lieu_id = NEW.nguyen_lieu_id AND ma_lo = NEW.ma_lo), 3)
BEGIN
    SELECT RAISE(ABORT, 'Mục 6.4: ton_lo phải bằng tổng sổ cái kho của lô');
END;

CREATE TRIGGER trg_lo_hang_cache_them BEFORE INSERT ON lo_hang
WHEN NEW.ton_lo <> 0
BEGIN
    SELECT RAISE(ABORT, 'Mục 6.4: lô mới có ton_lo = 0; tồn của lô ghi bằng giao_dich_kho');
END;

CREATE TRIGGER trg_tai_khoan_khach_cache BEFORE UPDATE OF diem_hien_co ON tai_khoan_khach
WHEN NEW.diem_hien_co <> (SELECT coalesce(sum(so_diem), 0) FROM giao_dich_diem WHERE tai_khoan_khach_id = NEW.id)
BEGIN
    SELECT RAISE(ABORT, 'QT-KQ-03: điểm hiện có phải bằng tổng sổ điểm; ghi giao_dich_diem thay vì sửa thẳng');
END;

CREATE TRIGGER trg_tai_khoan_khach_cache_them BEFORE INSERT ON tai_khoan_khach
WHEN NEW.diem_hien_co <> 0
BEGIN
    SELECT RAISE(ABORT, 'QT-KQ-03: tài khoản mới có 0 điểm; điểm ghi bằng giao_dich_diem');
END;

CREATE TRIGGER trg_hoa_don_cache BEFORE UPDATE OF tam_tinh ON hoa_don
WHEN NEW.tam_tinh <> (SELECT coalesce(sum(dh.so_luong * d.gia_luc_goi), 0)
                        FROM dong_hoa_don dh JOIN dong_order d ON d.id = dh.dong_order_id
                       WHERE dh.hoa_don_id = NEW.id)
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-01: tạm tính phải bằng tổng dòng hóa đơn theo giá lúc gọi');
END;

CREATE TRIGGER trg_phieu_nhap_cache BEFORE UPDATE OF tong_tien ON phieu_nhap
WHEN NEW.tong_tien <> (SELECT coalesce(sum(thanh_tien), 0) FROM v_dong_nhap WHERE phieu_nhap_id = NEW.id)
BEGIN
    SELECT RAISE(ABORT, 'Mục 6.4: tổng tiền phiếu nhập phải bằng tổng thành tiền các dòng');
END;

CREATE TRIGGER trg_phieu_xuat_cache BEFORE UPDATE OF tong_gia_tri ON phieu_xuat
WHEN NEW.tong_gia_tri <> (SELECT coalesce(sum(gia_tri), 0) FROM v_dong_xuat WHERE phieu_xuat_id = NEW.id)
BEGIN
    SELECT RAISE(ABORT, 'Mục 6.4: tổng giá trị phiếu xuất phải bằng tổng giá trị các dòng');
END;

CREATE TRIGGER trg_dot_phat_cache BEFORE UPDATE OF so_khach_nhan ON dot_phat_voucher
WHEN NEW.so_khach_nhan <> (SELECT count(*) FROM dong_dot_phat WHERE dot_phat_voucher_id = NEW.id)
BEGIN
    SELECT RAISE(ABORT, 'F1.8.9: số khách nhận phải bằng số dòng đợt phát');
END;

-- Chứng từ mới chưa có dòng thì cache bằng 0
CREATE TRIGGER trg_cache_them_hoa_don BEFORE INSERT ON hoa_don WHEN NEW.tam_tinh <> 0
BEGIN SELECT RAISE(ABORT, 'QT-HD-01: hóa đơn mới có tạm tính 0; tạm tính cộng từ dòng hóa đơn'); END;
CREATE TRIGGER trg_cache_them_phieu_nhap BEFORE INSERT ON phieu_nhap WHEN NEW.tong_tien <> 0
BEGIN SELECT RAISE(ABORT, 'Mục 6.4: phiếu nhập mới có tổng tiền 0'); END;
CREATE TRIGGER trg_cache_them_phieu_xuat BEFORE INSERT ON phieu_xuat WHEN NEW.tong_gia_tri <> 0
BEGIN SELECT RAISE(ABORT, 'Mục 6.4: phiếu xuất mới có tổng giá trị 0'); END;
CREATE TRIGGER trg_cache_them_dot_phat BEFORE INSERT ON dot_phat_voucher WHEN NEW.so_khach_nhan <> 0
BEGIN SELECT RAISE(ABORT, 'F1.8.9: đợt phát mới có 0 khách nhận'); END;

-- Số lượng hủy, trả lại của dòng order bằng tổng nhật ký hủy món, trả đồ uống (QT-BG-04, 06)
CREATE TRIGGER trg_dong_order_cache BEFORE UPDATE OF so_luong_huy, so_luong_tra_lai ON dong_order
BEGIN
    SELECT RAISE(ABORT, 'QT-BG-04: số lượng hủy phải bằng tổng huy_mon đã có hiệu lực; ghi huy_mon thay vì sửa thẳng')
     WHERE NEW.so_luong_huy <> (SELECT coalesce(sum(so_luong), 0) FROM huy_mon
                                 WHERE dong_order_id = NEW.id AND trang_thai IN ('Đã hủy', 'Đã duyệt'));
    SELECT RAISE(ABORT, 'QT-BG-06: số lượng trả lại phải bằng tổng tra_lai_do_uong; ghi tra_lai_do_uong thay vì sửa thẳng')
     WHERE NEW.so_luong_tra_lai <> (SELECT coalesce(sum(so_luong), 0) FROM tra_lai_do_uong WHERE dong_order_id = NEW.id);
END;

CREATE TRIGGER trg_dong_order_cache_them BEFORE INSERT ON dong_order
WHEN NEW.so_luong_huy <> 0 OR NEW.so_luong_tra_lai <> 0
BEGIN
    SELECT RAISE(ABORT, 'QT-BG-04: dòng order mới chưa có hủy, trả lại');
END;

-- Lượng giữ = số lượng gọi × định mức chép lúc gửi; định mức chép đúng định mức đang hiệu lực
-- lúc giữ (QT-KH-06, QT-TD-02)
CREATE TRIGGER trg_giu_ton_luong_them BEFORE INSERT ON giu_ton
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-06: lượng giữ phải bằng số lượng gọi × định mức mỗi đơn vị')
     WHERE round(NEW.luong_giu, 3) <> round((SELECT so_luong_goi FROM dong_order WHERE id = NEW.dong_order_id)
                                             * NEW.luong_moi_don_vi, 3);
    SELECT RAISE(ABORT, 'QT-TD-02: định mức chép phải là định mức đã duyệt, đang hiệu lực của món lúc giữ')
     WHERE NOT EXISTS (SELECT 1 FROM dinh_muc dm JOIN dong_order d ON d.mon_id = dm.mon_id
                        WHERE d.id = NEW.dong_order_id AND dm.nguyen_lieu_id = NEW.nguyen_lieu_id
                          AND dm.trang_thai = 'Đã duyệt' AND dm.hieu_luc_tu <= NEW.thoi_diem_giu
                          AND (dm.hieu_luc_den IS NULL OR dm.hieu_luc_den > NEW.thoi_diem_giu)
                          AND round(dm.luong_dung, 3) = round(NEW.luong_moi_don_vi, 3));
END;

-- Sửa giữ tồn: không đổi dòng order, nguyên liệu, định mức chép; lượng giữ vẫn bằng số lượng gọi × định
-- mức (khi tách bàn, ứng dụng giảm so_luong_goi của dòng cũ rồi giảm luong_giu tương ứng)
CREATE TRIGGER trg_giu_ton_luong_sua BEFORE UPDATE OF dong_order_id, nguyen_lieu_id, luong_moi_don_vi, luong_giu, thoi_diem_giu
    ON giu_ton
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-06: không đổi dòng order, nguyên liệu, định mức chép, giờ giữ của giữ tồn')
     WHERE NEW.dong_order_id <> OLD.dong_order_id OR NEW.nguyen_lieu_id <> OLD.nguyen_lieu_id
        OR NEW.luong_moi_don_vi <> OLD.luong_moi_don_vi OR NEW.thoi_diem_giu <> OLD.thoi_diem_giu;
    SELECT RAISE(ABORT, 'QT-KH-06: lượng giữ phải bằng số lượng gọi × định mức mỗi đơn vị')
     WHERE round(NEW.luong_giu, 3) <> round((SELECT so_luong_goi FROM dong_order WHERE id = NEW.dong_order_id)
                                             * NEW.luong_moi_don_vi, 3);
END;

-- =====================================================================
-- TRIGGER: RÀNG BUỘC LIÊN BẢNG (mục 6.3 của thiết kế)
-- =====================================================================

-- Loại nguyên liệu (QT-KH-07, 12)
-- Cùng nguyên liệu nhập hai lần trong ngày thì mã theo mẫu <mã hàng>-<yymmdd> bị trùng (KT-25): báo cách đặt mã
CREATE TRIGGER trg_lo_hang_trung_ma BEFORE INSERT ON lo_hang
WHEN EXISTS (SELECT 1 FROM lo_hang WHERE nguyen_lieu_id = NEW.nguyen_lieu_id AND ma_lo = NEW.ma_lo)
BEGIN SELECT RAISE(ABORT, 'QT-KH-07: mã lô đã có ở nguyên liệu này; lần nhập sau trong ngày thêm số thứ tự, ví dụ BHN-261114-2'); END;

CREATE TRIGGER trg_lo_hang_chi_hsd BEFORE INSERT ON lo_hang
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-07: chỉ hàng có hạn sử dụng mới quản lý theo lô')
     WHERE (SELECT loai FROM nguyen_lieu WHERE id = NEW.nguyen_lieu_id) <> 'Có hạn sử dụng';
    SELECT RAISE(ABORT, 'QT-KH-07: lô phải cùng nguyên liệu với dòng nhập tạo ra lô')
     WHERE NEW.dong_nhap_id IS NOT NULL
       AND (SELECT nguyen_lieu_id FROM dong_nhap WHERE id = NEW.dong_nhap_id) <> NEW.nguyen_lieu_id;
END;

CREATE TRIGGER trg_dinh_muc_khong_vat_tu BEFORE INSERT ON dinh_muc
WHEN (SELECT loai FROM nguyen_lieu WHERE id = NEW.nguyen_lieu_id) = 'Vật tư'
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-07: vật tư không có định mức món');
END;

CREATE TRIGGER trg_vat_tu_goi_la_vat_tu BEFORE INSERT ON vat_tu_goi
WHEN (SELECT loai FROM nguyen_lieu WHERE id = NEW.nguyen_lieu_id) <> 'Vật tư'
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-12: danh mục vật tư của gói decor chỉ gồm nguyên liệu loại Vật tư');
END;

CREATE TRIGGER trg_phu_kien_la_vat_tu BEFORE INSERT ON phu_kien_decor
WHEN NEW.nguyen_lieu_id IS NOT NULL
 AND (SELECT loai FROM nguyen_lieu WHERE id = NEW.nguyen_lieu_id) <> 'Vật tư'
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-12: vật tư kèm phụ kiện decor phải là nguyên liệu loại Vật tư');
END;

-- Lô trên giao dịch kho, dòng xuất phải khớp loại hàng (QT-KH-07). Lô thuộc đúng nguyên liệu
-- do khóa ngoại (nguyen_lieu_id, ma_lo) → lo_hang bảo đảm.
CREATE TRIGGER trg_gdk_lo BEFORE INSERT ON giao_dich_kho
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-07: giao dịch hàng có hạn sử dụng phải ghi lô; hàng khác không có lô')
     WHERE ((SELECT loai FROM nguyen_lieu WHERE id = NEW.nguyen_lieu_id) = 'Có hạn sử dụng')
           <> (NEW.ma_lo IS NOT NULL);
    -- QT-KH-10: lô hết hạn không được xuất bán, xuất hao hụt, xuất decor (chỉ được hủy)
    SELECT RAISE(ABORT, 'QT-KH-10: lô đã hết hạn chỉ được xuất hủy')
     WHERE NEW.loai IN ('Xuất bán', 'Xuất hao hụt', 'Xuất decor')
       AND (SELECT trang_thai FROM lo_hang WHERE nguyen_lieu_id = NEW.nguyen_lieu_id AND ma_lo = NEW.ma_lo) = 'Hết hạn';
    -- Giao dịch khớp nguyên liệu, lô, số lượng của dòng nguồn (dòng nguồn là khóa ứng viên của sổ cái)
    SELECT RAISE(ABORT, 'YC-KH-05: giao dịch nhập khác nguyên liệu, lô hoặc số lượng của dòng nhập')
     WHERE NEW.dong_nhap_id IS NOT NULL
       AND NOT EXISTS (SELECT 1 FROM v_dong_nhap d WHERE d.id = NEW.dong_nhap_id
                        AND d.nguyen_lieu_id = NEW.nguyen_lieu_id AND d.ma_lo IS NEW.ma_lo
                        AND round(d.so_luong_kho, 3) = round(NEW.so_luong, 3));
    SELECT RAISE(ABORT, 'YC-KH-05: giao dịch xuất khác nguyên liệu, lô hoặc số lượng của dòng xuất')
     WHERE NEW.dong_xuat_id IS NOT NULL
       AND NOT EXISTS (SELECT 1 FROM dong_xuat d WHERE d.id = NEW.dong_xuat_id
                        AND d.nguyen_lieu_id = NEW.nguyen_lieu_id AND d.ma_lo IS NEW.ma_lo
                        AND round(d.so_luong, 3) = round(-NEW.so_luong, 3));
    SELECT RAISE(ABORT, 'QT-KH-01: giao dịch điều chỉnh khác nguyên liệu, lô hoặc thay đổi tồn của dòng điều chỉnh')
     WHERE NEW.dong_dieu_chinh_id IS NOT NULL
       AND NOT EXISTS (SELECT 1 FROM v_dong_dieu_chinh d WHERE d.id = NEW.dong_dieu_chinh_id
                        AND d.nguyen_lieu_id = NEW.nguyen_lieu_id AND d.ma_lo_hieu_luc IS NEW.ma_lo
                        AND d.thay_doi_ton = round(NEW.so_luong, 3));
END;

CREATE TRIGGER trg_dong_xuat_lo BEFORE INSERT ON dong_xuat
WHEN ((SELECT loai FROM nguyen_lieu WHERE id = NEW.nguyen_lieu_id) = 'Có hạn sử dụng') <> (NEW.ma_lo IS NOT NULL)
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-08: dòng xuất hàng có hạn sử dụng phải ghi lô; hàng khác không có lô');
END;

-- Duyệt chênh lệch kiểm kê: vượt ngưỡng, hoặc dòng do quản lý ca tự đếm, phải chủ quán duyệt (QT-KH-04)
CREATE TRIGGER trg_dong_kiem_ke_duyet BEFORE UPDATE OF trang_thai ON dong_kiem_ke
WHEN NEW.trang_thai = 'Đã duyệt'
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-04: dòng này phải do chủ quán duyệt')
     WHERE (NEW.vuot_nguong = 1
            OR EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_dem_id AND vai_tro = 'QUAN_LY_CA'))
       AND NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_duyet_id AND vai_tro = 'CHU_QUAN');
    SELECT RAISE(ABORT, 'QT-KH-04: người duyệt phải là quản lý ca hoặc chủ quán')
     WHERE NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_duyet_id
                        AND vai_tro IN ('QUAN_LY_CA', 'CHU_QUAN'));
END;

-- Phạm vi chương trình giảm giá (F1.5.10): nhóm món chỉ cho 'Theo nhóm món', món chỉ cho 'Theo món'
CREATE TRIGGER trg_ctgg_nhom_mon_them BEFORE INSERT ON ctgg_nhom_mon
WHEN (SELECT pham_vi FROM chuong_trinh_giam_gia WHERE id = NEW.chuong_trinh_giam_gia_id) <> 'Theo nhóm món'
BEGIN
    SELECT RAISE(ABORT, 'F1.5.10: chương trình không có phạm vi theo nhóm món');
END;

CREATE TRIGGER trg_ctgg_mon_them BEFORE INSERT ON ctgg_mon
WHEN (SELECT pham_vi FROM chuong_trinh_giam_gia WHERE id = NEW.chuong_trinh_giam_gia_id) <> 'Theo món'
BEGIN
    SELECT RAISE(ABORT, 'F1.5.10: chương trình không có phạm vi theo món');
END;

CREATE TRIGGER trg_ctgg_doi_pham_vi BEFORE UPDATE OF pham_vi ON chuong_trinh_giam_gia
WHEN NEW.pham_vi <> OLD.pham_vi
 AND (EXISTS (SELECT 1 FROM ctgg_nhom_mon WHERE chuong_trinh_giam_gia_id = NEW.id)
      OR EXISTS (SELECT 1 FROM ctgg_mon WHERE chuong_trinh_giam_gia_id = NEW.id))
BEGIN
    SELECT RAISE(ABORT, 'F1.5.10: bỏ các dòng phạm vi cũ trước khi đổi phạm vi');
END;

-- Ngưỡng hạng (F1.8.7, QT-KQ-04): trong một chính sách, hạng thấp nhất ngưỡng 0,
-- hạng cao hơn ngưỡng cao hơn; voucher lên hạng phải là mẫu nguồn 'Lên hạng'
CREATE TRIGGER trg_nguong_hang_them BEFORE INSERT ON nguong_hang
BEGIN
    SELECT RAISE(ABORT, 'QT-KQ-04: hạng thấp nhất có ngưỡng chi tiêu 0')
     WHERE (SELECT thu_tu FROM hang_thanh_vien WHERE id = NEW.hang_thanh_vien_id) = (SELECT min(thu_tu) FROM hang_thanh_vien)
       AND NEW.chi_tieu_toi_thieu <> 0;
    SELECT RAISE(ABORT, 'QT-KQ-04: hạng cao hơn phải có ngưỡng chi tiêu cao hơn')
     WHERE EXISTS (SELECT 1 FROM nguong_hang n
                     JOIN hang_thanh_vien h ON h.id = n.hang_thanh_vien_id
                    WHERE n.chinh_sach_diem_id = NEW.chinh_sach_diem_id
                      AND ((h.thu_tu < (SELECT thu_tu FROM hang_thanh_vien WHERE id = NEW.hang_thanh_vien_id)
                            AND n.chi_tieu_toi_thieu >= NEW.chi_tieu_toi_thieu)
                        OR (h.thu_tu > (SELECT thu_tu FROM hang_thanh_vien WHERE id = NEW.hang_thanh_vien_id)
                            AND n.chi_tieu_toi_thieu <= NEW.chi_tieu_toi_thieu)));
    SELECT RAISE(ABORT, 'QT-KQ-05: voucher lên hạng phải là mẫu có nguồn Lên hạng')
     WHERE NEW.mau_voucher_len_hang_id IS NOT NULL
       AND (SELECT nguon FROM mau_voucher WHERE id = NEW.mau_voucher_len_hang_id) <> 'Lên hạng';
END;

-- Chính sách đã có hiệu lực thì không sửa ngưỡng; muốn đổi thì ban hành chính sách mới
CREATE TRIGGER trg_nguong_hang_khoa BEFORE UPDATE ON nguong_hang
WHEN (SELECT trang_thai FROM chinh_sach_diem WHERE id = OLD.chinh_sach_diem_id) = 'Đã ban hành'
  OR (SELECT trang_thai FROM chinh_sach_diem WHERE id = NEW.chinh_sach_diem_id) = 'Đã ban hành'
BEGIN
    SELECT RAISE(ABORT, 'F1.8.7: chính sách đã ban hành, lập chính sách mới để đổi ngưỡng');
END;

-- Vòng đời chính sách điểm (F1.8.7, KT-68): Nháp → Đã ban hành; bản đã ban hành không sửa.
-- Chính sách lập thẳng ở Đã ban hành (khởi tạo) vẫn được, nhưng ngưỡng hạng chỉ thêm khi còn Nháp
-- hoặc trước khi chính sách có hiệu lực.
CREATE TRIGGER trg_chinh_sach_diem_khoa BEFORE UPDATE ON chinh_sach_diem
WHEN OLD.trang_thai = 'Đã ban hành'
BEGIN SELECT RAISE(ABORT, 'F1.8.7: chính sách điểm đã ban hành không sửa; lập chính sách mới'); END;

CREATE TRIGGER trg_chinh_sach_diem_ban_hanh BEFORE UPDATE OF trang_thai ON chinh_sach_diem
WHEN NEW.trang_thai = 'Đã ban hành'
BEGIN
    SELECT RAISE(ABORT, 'F1.8.7: chỉ chủ quán ban hành chính sách điểm')
     WHERE NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_ban_hanh_id AND vai_tro = 'CHU_QUAN');
    SELECT RAISE(ABORT, 'F1.8.7: chính sách chưa có ngưỡng hạng nào')
     WHERE NOT EXISTS (SELECT 1 FROM nguong_hang WHERE chinh_sach_diem_id = NEW.id);
END;

CREATE TRIGGER trg_nguong_hang_khoa_them BEFORE INSERT ON nguong_hang
WHEN (SELECT trang_thai FROM chinh_sach_diem WHERE id = NEW.chinh_sach_diem_id) = 'Đã ban hành'
 AND (SELECT hieu_luc_tu FROM chinh_sach_diem WHERE id = NEW.chinh_sach_diem_id) <= date('now', 'localtime')
BEGIN SELECT RAISE(ABORT, 'F1.8.7: chính sách đã có hiệu lực, lập chính sách mới để đổi ngưỡng'); END;

-- Đề xuất thời gian chuẩn (F1.3.2): chỉ người có quyền bếp trưởng đề xuất, món còn kinh doanh,
-- số phút hiện tại phải đúng số đang dùng
CREATE TRIGGER trg_de_xuat_tgc_them BEFORE INSERT ON de_xuat_thoi_gian_chuan
BEGIN
    SELECT RAISE(ABORT, 'F1.3.2: chỉ bếp trưởng được đề xuất thời gian chuẩn')
     WHERE NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_de_xuat_id
                        AND vai_tro = 'BEP_BAR' AND quyen_bep_truong = 1);
    SELECT RAISE(ABORT, 'F1.3.2: món đã ngừng kinh doanh')
     WHERE (SELECT trang_thai FROM mon WHERE id = NEW.mon_id) = 'Ngừng kinh doanh';
    SELECT RAISE(ABORT, 'F1.3.2: thời gian hiện tại không khớp với món')
     WHERE (SELECT thoi_gian_chuan_phut FROM mon WHERE id = NEW.mon_id) <> NEW.phut_hien_tai;
END;

-- Chỉ xử lý đề xuất đang chờ; duyệt hoặc từ chối phải là chủ quán; rút lại không có người duyệt
CREATE TRIGGER trg_de_xuat_tgc_doi BEFORE UPDATE ON de_xuat_thoi_gian_chuan
BEGIN
    SELECT RAISE(ABORT, 'F1.3.2: đề xuất đã được xử lý, không sửa được')
     WHERE OLD.trang_thai <> 'Chờ duyệt';
    SELECT RAISE(ABORT, 'F1.3.2: chỉ chủ quán duyệt hoặc từ chối thời gian chuẩn')
     WHERE NEW.trang_thai IN ('Đã duyệt', 'Từ chối')
       AND NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_duyet_id AND vai_tro = 'CHU_QUAN');
    SELECT RAISE(ABORT, 'F1.3.2: rút lại đề xuất không có người duyệt')
     WHERE NEW.trang_thai = 'Đã rút' AND NEW.nguoi_duyet_id IS NOT NULL;
END;

-- Duyệt: áp số phút mới cho món. Dòng order đã gửi giữ han_ra_mon cũ.
CREATE TRIGGER trg_de_xuat_tgc_duyet AFTER UPDATE OF trang_thai ON de_xuat_thoi_gian_chuan
WHEN NEW.trang_thai = 'Đã duyệt'
BEGIN
    UPDATE mon SET thoi_gian_chuan_phut = NEW.phut_de_xuat, sua_boi = NEW.nguoi_duyet_id, sua_luc = NEW.thoi_diem_duyet
     WHERE id = NEW.mon_id;
END;

-- Phiếu điều chỉnh (F1.4.15): phiếu xuất gốc phải là phiếu trả NCC hoặc phiếu hủy đã xác nhận
CREATE TRIGGER trg_phieu_dieu_chinh_them BEFORE INSERT ON phieu_dieu_chinh
WHEN NEW.phieu_xuat_id IS NOT NULL
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-01: chỉ sửa phiếu trả nhà cung cấp hoặc phiếu hủy đã xác nhận')
     WHERE NOT EXISTS (SELECT 1 FROM phieu_xuat WHERE id = NEW.phieu_xuat_id
                        AND trang_thai = 'Đã xác nhận' AND loai <> 'Xuất vật tư decor');
END;

-- Dòng điều chỉnh khớp chứng từ gốc và loại phiếu (QT-KH-01, 04)
CREATE TRIGGER trg_dong_dieu_chinh_them BEFORE INSERT ON dong_dieu_chinh
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-01: dòng điều chỉnh không khớp loại phiếu (dòng nhập, dòng xuất, đơn giá)')
     WHERE CASE (SELECT loai FROM phieu_dieu_chinh WHERE id = NEW.phieu_dieu_chinh_id)
             WHEN 'Kiểm kê'        THEN NEW.dong_nhap_id IS NOT NULL OR NEW.dong_xuat_id IS NOT NULL OR NEW.don_gia_sau IS NOT NULL
             WHEN 'Sửa phiếu nhập' THEN NEW.dong_nhap_id IS NULL
                                     OR (SELECT phieu_nhap_id FROM dong_nhap WHERE id = NEW.dong_nhap_id)
                                        IS NOT (SELECT phieu_nhap_id FROM phieu_dieu_chinh WHERE id = NEW.phieu_dieu_chinh_id)
             WHEN 'Sửa phiếu xuất' THEN NEW.dong_xuat_id IS NULL OR NEW.don_gia_sau IS NOT NULL
                                     OR (SELECT phieu_xuat_id FROM dong_xuat WHERE id = NEW.dong_xuat_id)
                                        IS NOT (SELECT phieu_xuat_id FROM phieu_dieu_chinh WHERE id = NEW.phieu_dieu_chinh_id)
           END;
    -- Phiếu kiểm kê: dòng kiểm kê đã ghi lô thì lô lấy từ đó; đếm cả nguyên liệu hàng có hạn
    -- thì dòng điều chỉnh ghi lô (đúng nguyên liệu); hàng khác không có lô (QT-KH-07)
    SELECT RAISE(ABORT, 'QT-KH-07: lô của dòng điều chỉnh kiểm kê không hợp lệ')
     WHERE (SELECT loai FROM phieu_dieu_chinh WHERE id = NEW.phieu_dieu_chinh_id) = 'Kiểm kê'
       AND (SELECT CASE WHEN kk.ma_lo IS NOT NULL THEN NEW.ma_lo IS NOT NULL
                        WHEN nl.loai = 'Có hạn sử dụng'
                             THEN NOT EXISTS (SELECT 1 FROM lo_hang WHERE nguyen_lieu_id = kk.nguyen_lieu_id AND ma_lo = NEW.ma_lo)
                        ELSE NEW.ma_lo IS NOT NULL END
              FROM phieu_dieu_chinh p
              JOIN dong_kiem_ke kk ON kk.id = p.dong_kiem_ke_id
              JOIN nguyen_lieu nl  ON nl.id = kk.nguyen_lieu_id
             WHERE p.id = NEW.phieu_dieu_chinh_id);
END;

-- Đăng ký ca: ngày phải thuộc tuần của phiếu (F1.6.10)
CREATE TRIGGER trg_dong_dang_ky_ca_them BEFORE INSERT ON dong_dang_ky_ca
WHEN NEW.ngay NOT BETWEEN (SELECT tuan_bat_dau FROM phieu_dang_ky_ca WHERE id = NEW.phieu_dang_ky_ca_id)
                      AND (SELECT date(tuan_bat_dau, '+6 days') FROM phieu_dang_ky_ca WHERE id = NEW.phieu_dang_ky_ca_id)
BEGIN
    SELECT RAISE(ABORT, 'F1.6.10: ngày đăng ký phải nằm trong tuần của phiếu');
END;

-- Ghép bàn (F1.1.1, QT-BG-01, KT-65): mỗi bàn ghép liền kề bàn chính hoặc một bàn đang ghép của
-- order; không bàn nào thuộc hai order đang mở (dù là bàn chính hay bàn ghép).
CREATE TRIGGER trg_order_ban_them BEFORE INSERT ON don_goi_mon
WHEN NEW.trang_thai = 'Đang mở'
BEGIN
    SELECT RAISE(ABORT, 'QT-BG-01: bàn đang thuộc một order đang mở khác')
     WHERE EXISTS (SELECT 1 FROM v_ban_dang_mo WHERE ban_id = NEW.ban_id);
END;

CREATE TRIGGER trg_order_ban_sua BEFORE UPDATE OF ban_id, trang_thai ON don_goi_mon
WHEN NEW.trang_thai = 'Đang mở'
BEGIN
    SELECT RAISE(ABORT, 'QT-BG-01: bàn đang thuộc một order đang mở khác')
     WHERE EXISTS (SELECT 1 FROM v_ban_dang_mo WHERE ban_id = NEW.ban_id AND don_goi_mon_id <> NEW.id);
END;

CREATE TRIGGER trg_order_ban_ghep_them BEFORE INSERT ON order_ban_ghep
BEGIN
    SELECT RAISE(ABORT, 'F1.1.1: chỉ ghép bàn vào order đang mở')
     WHERE (SELECT trang_thai FROM don_goi_mon WHERE id = NEW.don_goi_mon_id) <> 'Đang mở';
    SELECT RAISE(ABORT, 'F1.1.1: bàn ghép trùng bàn chính của order')
     WHERE NEW.ban_id = (SELECT ban_id FROM don_goi_mon WHERE id = NEW.don_goi_mon_id);
    SELECT RAISE(ABORT, 'F1.1.1: bàn ghép phải liền kề bàn chính hoặc một bàn đang ghép của order')
     WHERE NOT EXISTS (SELECT 1 FROM v_ban_lien_ke k
                        WHERE k.ban_id = NEW.ban_id
                          AND (k.ban_lien_ke_id = (SELECT ban_id FROM don_goi_mon WHERE id = NEW.don_goi_mon_id)
                               OR k.ban_lien_ke_id IN (SELECT ban_id FROM order_ban_ghep
                                                        WHERE don_goi_mon_id = NEW.don_goi_mon_id
                                                          AND thoi_diem_bo IS NULL)));
    SELECT RAISE(ABORT, 'QT-BG-01: bàn đang thuộc một order đang mở khác')
     WHERE EXISTS (SELECT 1 FROM v_ban_dang_mo WHERE ban_id = NEW.ban_id);
    SELECT RAISE(ABORT, 'F1.1.1: ghi bàn ghép ở trạng thái đang ghép')
     WHERE NEW.thoi_diem_bo IS NOT NULL;
END;

-- Chỉ được ghi giờ bỏ ghép một lần, các cột khác không sửa
CREATE TRIGGER trg_order_ban_ghep_sua BEFORE UPDATE ON order_ban_ghep
BEGIN
    SELECT RAISE(ABORT, 'F1.1.1: bàn ghép chỉ được ghi giờ bỏ ghép một lần')
     WHERE NEW.don_goi_mon_id <> OLD.don_goi_mon_id OR NEW.ban_id <> OLD.ban_id
        OR NEW.thoi_diem_ghep <> OLD.thoi_diem_ghep OR NEW.nguoi_thuc_hien_id <> OLD.nguoi_thuc_hien_id
        OR OLD.thoi_diem_bo IS NOT NULL;
END;

-- Phiếu ban hành giá do chủ quán ban hành (README §6, QT-NV-01)
CREATE TRIGGER trg_ban_hanh_gia_them BEFORE INSERT ON phieu_ban_hanh_gia
WHEN NEW.trang_thai = 'Đã ban hành'
 AND NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_lap_id AND vai_tro = 'CHU_QUAN')
BEGIN
    SELECT RAISE(ABORT, 'QT-NV-01: chỉ chủ quán ban hành giá bán');
END;

CREATE TRIGGER trg_ban_hanh_gia_sua BEFORE UPDATE OF trang_thai, nguoi_lap_id ON phieu_ban_hanh_gia
WHEN NEW.trang_thai = 'Đã ban hành'
BEGIN
    SELECT RAISE(ABORT, 'QT-TD-01: phiếu giá đã ban hành không sửa; ban hành phiếu mới')
     WHERE OLD.trang_thai = 'Đã ban hành';
    SELECT RAISE(ABORT, 'QT-NV-01: chỉ chủ quán ban hành giá bán')
     WHERE NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_lap_id AND vai_tro = 'CHU_QUAN');
END;

-- Vai trò chỉ cấp cho tài khoản cá nhân; tài khoản máy dùng vai trò của máy (QT-NV-01, 07)
CREATE TRIGGER trg_phan_quyen_ca_nhan BEFORE INSERT ON phan_quyen
WHEN (SELECT loai FROM tai_khoan WHERE id = NEW.tai_khoan_id) <> 'Cá nhân'
BEGIN
    SELECT RAISE(ABORT, 'QT-NV-07: tài khoản máy không được cấp vai trò; chức năng máy ghi ở tai_khoan.vai_tro_id');
END;

-- Vai trò của máy phải khớp loại máy
CREATE TRIGGER trg_tai_khoan_may BEFORE INSERT ON tai_khoan
WHEN NEW.loai = 'Máy' AND NEW.vai_tro_id IS NOT NULL
 AND (SELECT ma FROM vai_tro WHERE id = NEW.vai_tro_id) <> CASE NEW.loai_may
        WHEN 'Thu ngân' THEN 'THU_NGAN' WHEN 'Phục vụ' THEN 'PHUC_VU'
        WHEN 'Bếp' THEN 'BEP_BAR' WHEN 'Quầy bar' THEN 'BEP_BAR' WHEN 'Kho' THEN 'KHO' END
BEGIN
    SELECT RAISE(ABORT, 'QT-NV-07: vai trò của máy không khớp loại máy');
END;

-- Thiết bị và vị trí nhận máy chỉ gắn với tài khoản máy
CREATE TRIGGER trg_thiet_bi_la_may BEFORE INSERT ON thiet_bi
WHEN (SELECT loai FROM tai_khoan WHERE id = NEW.tai_khoan_id) <> 'Máy'
BEGIN
    SELECT RAISE(ABORT, 'NFR-02: thiết bị chỉ gắn với tài khoản máy');
END;

CREATE TRIGGER trg_vi_tri_nhan_may_la_may BEFORE INSERT ON vi_tri_nhan_may
WHEN (SELECT loai FROM tai_khoan WHERE id = NEW.tai_khoan_id) <> 'Máy'
BEGIN
    SELECT RAISE(ABORT, 'QT-NV-07: vị trí nhận máy chỉ khai báo cho tài khoản máy');
END;

-- Nhận máy: đúng tài khoản máy; người trực có lịch ca trong ngày ở vị trí máy nhận,
-- hoặc có tên trong danh sách đóng quán chưa khóa; tài khoản cá nhân còn hoạt động (QT-NV-07, QT-NV-04)
CREATE TRIGGER trg_luot_truc_them BEFORE INSERT ON luot_truc_may
BEGIN
    SELECT RAISE(ABORT, 'QT-NV-07: chỉ nhận máy trên thiết bị đang dùng của tài khoản máy nghiệp vụ')
     WHERE NOT EXISTS (SELECT 1 FROM thiet_bi tb JOIN tai_khoan tk ON tk.id = tb.tai_khoan_id
                        WHERE tb.id = NEW.thiet_bi_id AND tb.dang_dung = 1
                          AND tk.loai = 'Máy' AND tk.loai_may <> 'Chấm công' AND tk.trang_thai = 'Hoạt động');
    SELECT RAISE(ABORT, 'QT-NV-07: người trực phải có tài khoản cá nhân đang hoạt động')
     WHERE NOT EXISTS (SELECT 1 FROM tai_khoan WHERE nhan_vien_id = NEW.nhan_vien_id AND trang_thai = 'Hoạt động');
    SELECT RAISE(ABORT, 'QT-NV-07: người trực không có lịch ca trong ngày ở vị trí được nhận máy này')
     WHERE NEW.can_cu = 'Lịch ca'
       AND NOT EXISTS (SELECT 1 FROM phan_ca p
                        JOIN vi_tri_nhan_may v ON v.vi_tri_id = p.vi_tri_id
                         AND v.tai_khoan_id = (SELECT tai_khoan_id FROM thiet_bi WHERE id = NEW.thiet_bi_id)
                       WHERE p.nhan_vien_id = NEW.nhan_vien_id
                         AND p.trang_thai = 'Hiệu lực' AND p.ngay = date(NEW.gio_nhan, '-6 hours'));
    SELECT RAISE(ABORT, 'QT-NV-04: người trực không có tên trong danh sách đóng quán còn hiệu lực')
     WHERE NEW.can_cu = 'Danh sách đóng quán'
       AND NOT EXISTS (SELECT 1 FROM danh_sach_dong_quan d
                        JOIN dong_dong_quan x ON x.danh_sach_dong_quan_id = d.id
                       WHERE x.nhan_vien_id = NEW.nhan_vien_id
                         AND d.ngay_kd = date(NEW.gio_nhan, '-6 hours')
                         AND (d.thoi_diem_khoa IS NULL OR d.thoi_diem_khoa > NEW.gio_nhan)
                         AND NEW.gio_nhan < datetime(d.ngay_kd, '+1 day', '+2 hours'));
END;

-- Danh sách bán chạy chỉ gồm món đang bán, không bị chủ quán ẩn (QT-BC-06)
CREATE TRIGGER trg_dong_ds_ban_chay_them BEFORE INSERT ON dong_ds_ban_chay
WHEN NOT EXISTS (SELECT 1 FROM mon m JOIN nhom_mon n ON n.id = m.nhom_mon_id
                  WHERE m.id = NEW.mon_id AND m.trang_thai = 'Đang bán' AND m.an_khoi_ban_chay = 0
                    AND n.loai = NEW.loai_nhom)
BEGIN
    SELECT RAISE(ABORT, 'QT-BC-06: món phải Đang bán, không bị ẩn, và đúng loại nhóm');
END;

-- Quyền bếp trưởng chỉ gắn với vai trò Bếp và bar (QT-NV-01)
CREATE TRIGGER trg_phan_quyen_bep_truong BEFORE INSERT ON phan_quyen
WHEN NEW.quyen_bep_truong = 1 AND (SELECT ma FROM vai_tro WHERE id = NEW.vai_tro_id) <> 'BEP_BAR'
BEGIN
    SELECT RAISE(ABORT, 'QT-NV-01: quyền bếp trưởng chỉ cấp kèm vai trò Bếp và bar');
END;

-- Lịch ca: thuộc một lịch ca tuần đã lập; vai thu ngân, khu vực phục vụ đúng vị trí; không trùng giờ (QT-NV-02, 06)
CREATE TRIGGER trg_phan_ca_them BEFORE INSERT ON phan_ca
WHEN NEW.trang_thai = 'Hiệu lực'
BEGIN
    SELECT RAISE(ABORT, 'F1.6.2: chưa lập lịch ca cho tuần chứa ngày này')
     WHERE NOT EXISTS (SELECT 1 FROM lich_ca_tuan WHERE tuan_bat_dau = date(NEW.ngay, '-6 days', 'weekday 1'));
    SELECT RAISE(ABORT, 'QT-NV-06: vai trong ca chỉ ghi cho thu ngân, và thu ngân phải có vai')
     WHERE ((SELECT ma FROM vi_tri WHERE id = NEW.vi_tri_id) = 'THU_NGAN') <> (NEW.vai_thu_ngan IS NOT NULL);
    SELECT RAISE(ABORT, 'QT-NV-06: khu vực phụ trách chỉ ghi cho phục vụ, và phục vụ phải có khu vực')
     WHERE ((SELECT ma FROM vi_tri WHERE id = NEW.vi_tri_id) = 'PHUC_VU') <> (NEW.khu_vuc_id IS NOT NULL);
    SELECT RAISE(ABORT, 'QT-NV-02: nhân viên đã có ca khác trùng giờ')
     WHERE EXISTS (
        SELECT 1 FROM v_phan_ca_khung_gio k, ca_lam_viec c
         WHERE c.id = NEW.ca_lam_viec_id
           AND k.nhan_vien_id = NEW.nhan_vien_id
           AND k.bat_dau < datetime(NEW.ngay || ' ' || c.gio_ket_thuc,
                                    CASE WHEN c.gio_ket_thuc <= c.gio_bat_dau THEN '+1 day' ELSE '+0 day' END)
           AND datetime(NEW.ngay || ' ' || c.gio_bat_dau) < k.ket_thuc);
END;

-- Đặt bàn: không trùng khung chặn trên cùng bàn (QT-BG-02)
CREATE TRIGGER trg_dat_ban_trung_them BEFORE INSERT ON dat_ban
WHEN NEW.trang_thai = 'Chờ đến' AND NEW.ban_id IS NOT NULL
BEGIN
    SELECT RAISE(ABORT, 'QT-BG-02: đặt bàn đã xếp bàn phải có khung chặn chan_tu, chan_den')
     WHERE NEW.chan_tu IS NULL OR NEW.chan_den IS NULL;
    SELECT RAISE(ABORT, 'QT-BG-02: bàn đã có đặt bàn khác trong khung giờ này')
     WHERE EXISTS (SELECT 1 FROM dat_ban d
                    WHERE d.ban_id = NEW.ban_id AND d.trang_thai = 'Chờ đến'
                      AND d.chan_tu < NEW.chan_den AND NEW.chan_tu < d.chan_den);
END;

CREATE TRIGGER trg_dat_ban_trung_sua BEFORE UPDATE OF ban_id, chan_tu, chan_den, trang_thai ON dat_ban
WHEN NEW.trang_thai = 'Chờ đến' AND NEW.ban_id IS NOT NULL
BEGIN
    SELECT RAISE(ABORT, 'QT-BG-02: đặt bàn đã xếp bàn phải có khung chặn chan_tu, chan_den')
     WHERE NEW.chan_tu IS NULL OR NEW.chan_den IS NULL;
    SELECT RAISE(ABORT, 'QT-BG-02: bàn đã có đặt bàn khác trong khung giờ này')
     WHERE EXISTS (SELECT 1 FROM dat_ban d
                    WHERE d.ban_id = NEW.ban_id AND d.trang_thai = 'Chờ đến' AND d.id <> NEW.id
                      AND d.chan_tu < NEW.chan_den AND NEW.chan_tu < d.chan_den);
END;

-- Yêu cầu decor chỉ cho đặt trước phòng VIP, đặt đủ sớm theo gói (QT-BG-10).
-- Mốc tính: lúc quản lý ca lập yêu cầu; với yêu cầu khách gửi từ web kèm gói thì là
-- lúc khách gửi (dat_ban.thoi_diem_gui), để khách không bị chặn vì nhân viên xác nhận chậm
-- (đề xuất, thiết kế mục 11 vấn đề 19).
CREATE TRIGGER trg_yeu_cau_decor_them BEFORE INSERT ON yeu_cau_decor
BEGIN
    SELECT RAISE(ABORT, 'QT-BG-10: yêu cầu decor chỉ gắn với đặt trước phòng VIP')
     WHERE NOT EXISTS (SELECT 1 FROM v_dat_ban WHERE id = NEW.dat_ban_id
                        AND loai_ban = 'VIP' AND loai = 'Đặt trước');
    SELECT RAISE(ABORT, 'QT-BG-10: chưa đủ thời gian đặt trước tối thiểu của gói decor')
     WHERE (SELECT CASE WHEN d.kenh = 'Web' AND d.goi_decor_mong_muon_id IS NOT NULL
                        THEN d.thoi_diem_gui ELSE NEW.thoi_diem_tao END
              FROM dat_ban d WHERE d.id = NEW.dat_ban_id)
         > (SELECT datetime(d.gio_hen, '-' || g.dat_truoc_toi_thieu_gio || ' hours')
              FROM dat_ban d, goi_decor g
             WHERE d.id = NEW.dat_ban_id AND g.id = NEW.goi_decor_id);
END;

-- Khách chọn gói trên web: gói phải đang dùng và còn đủ thời gian đặt trước tối thiểu (QT-BG-10, QT-KQ-07)
CREATE TRIGGER trg_dat_ban_goi_decor BEFORE INSERT ON dat_ban
WHEN NEW.goi_decor_mong_muon_id IS NOT NULL
BEGIN
    SELECT RAISE(ABORT, 'QT-BG-10: gói decor đã ngừng dùng')
     WHERE (SELECT dang_dung FROM goi_decor WHERE id = NEW.goi_decor_mong_muon_id) = 0;
    SELECT RAISE(ABORT, 'QT-BG-10: chưa đủ thời gian đặt trước tối thiểu của gói decor')
     WHERE NEW.thoi_diem_gui > (SELECT datetime(NEW.gio_hen, '-' || dat_truoc_toi_thieu_gio || ' hours')
                                  FROM goi_decor WHERE id = NEW.goi_decor_mong_muon_id);
END;

-- Loại bàn của đặt bàn (QT-BG-01): bàn xếp phải cùng loại với khu mong muốn; gói decor chỉ cho phòng VIP
-- (QT-BG-10). Loại bàn không lưu ở dat_ban mà suy từ bàn, khu (v_dat_ban), nên kiểm ở đây.
CREATE TRIGGER trg_dat_ban_loai_them BEFORE INSERT ON dat_ban
BEGIN
    SELECT RAISE(ABORT, 'QT-BG-01: bàn xếp phải cùng loại (Thường, VIP) với khu khách mong muốn')
     WHERE (SELECT k.loai_xep FROM ban b JOIN khu_vuc k ON k.id = b.khu_vuc_id WHERE b.id = NEW.ban_id)
        <> (SELECT loai_xep FROM khu_vuc WHERE id = NEW.khu_vuc_mong_muon_id);
    SELECT RAISE(ABORT, 'QT-BG-10: gói decor chỉ đi kèm đặt trước phòng VIP')
     WHERE NEW.goi_decor_mong_muon_id IS NOT NULL
       AND coalesce((SELECT k.loai_xep FROM ban b JOIN khu_vuc k ON k.id = b.khu_vuc_id WHERE b.id = NEW.ban_id),
                    (SELECT loai_xep FROM khu_vuc WHERE id = NEW.khu_vuc_mong_muon_id),
                    NEW.loai_ban_yeu_cau) <> 'VIP';
END;

-- Xếp bàn, đổi khu, đổi bàn không được đổi loại bàn của đặt bàn: loại quyết định ai xác nhận và
-- xếp (QT-BG-01). Khách muốn đổi loại thì hủy và đặt lại.
CREATE TRIGGER trg_dat_ban_loai_sua BEFORE UPDATE OF ban_id, khu_vuc_mong_muon_id, loai_ban_yeu_cau,
                                                     goi_decor_mong_muon_id ON dat_ban
BEGIN
    SELECT RAISE(ABORT, 'QT-BG-01: bàn xếp phải cùng loại (Thường, VIP) với khu khách mong muốn')
     WHERE (SELECT k.loai_xep FROM ban b JOIN khu_vuc k ON k.id = b.khu_vuc_id WHERE b.id = NEW.ban_id)
        <> (SELECT loai_xep FROM khu_vuc WHERE id = NEW.khu_vuc_mong_muon_id);
    SELECT RAISE(ABORT, 'QT-BG-01: không đổi loại bàn (Thường, VIP) của đặt bàn; hủy và đặt lại')
     WHERE coalesce((SELECT k.loai_xep FROM ban b JOIN khu_vuc k ON k.id = b.khu_vuc_id WHERE b.id = NEW.ban_id),
                    (SELECT loai_xep FROM khu_vuc WHERE id = NEW.khu_vuc_mong_muon_id),
                    NEW.loai_ban_yeu_cau)
        <> (SELECT loai_ban FROM v_dat_ban WHERE id = OLD.id);
    SELECT RAISE(ABORT, 'QT-BG-10: gói decor chỉ đi kèm đặt trước phòng VIP')
     WHERE NEW.goi_decor_mong_muon_id IS NOT NULL
       AND (SELECT loai_ban FROM v_dat_ban WHERE id = OLD.id) <> 'VIP';
END;

-- Dòng order: không sửa món, giá lúc gọi, giờ gọi (QT-TD-01, QT-BG-05)
CREATE TRIGGER trg_dong_order_khoa_cot BEFORE UPDATE OF mon_id, gia_luc_goi, thoi_diem_goi ON dong_order
BEGIN
    SELECT RAISE(ABORT, 'QT-TD-01: không sửa món, giá lúc gọi, giờ gọi của dòng order');
END;

-- Giảm số lượng tính tiền của dòng order thì không được nhỏ hơn số đã đưa vào hóa đơn
-- (phải hủy hóa đơn tạm trước, QT-BG-07, QT-HD-01)
CREATE TRIGGER trg_dong_order_so_luong AFTER UPDATE OF so_luong_goi, so_luong_tra_lai, so_luong_huy ON dong_order
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-01: dòng đang nằm trên hóa đơn; hủy hóa đơn tạm trước khi đổi số lượng')
     WHERE (SELECT coalesce(sum(dh.so_luong), 0) FROM dong_hoa_don dh
              JOIN hoa_don h ON h.id = dh.hoa_don_id AND h.trang_thai <> 'Đã hủy'
             WHERE dh.dong_order_id = NEW.id) > NEW.so_luong_goi - NEW.so_luong_tra_lai - NEW.so_luong_huy;
END;

-- Dòng tách giữ món, giá lúc gọi, giờ gọi của dòng gốc (QT-BG-05)
CREATE TRIGGER trg_dong_order_tach_them BEFORE INSERT ON dong_order_tach
WHEN NOT EXISTS (SELECT 1 FROM dong_order m, dong_order g
                  WHERE m.id = NEW.dong_order_id AND g.id = NEW.tach_tu_dong_id
                    AND m.mon_id = g.mon_id AND m.gia_luc_goi = g.gia_luc_goi
                    AND m.thoi_diem_goi = g.thoi_diem_goi)
BEGIN
    SELECT RAISE(ABORT, 'QT-BG-05: dòng tách phải cùng món, giá lúc gọi, giờ gọi với dòng gốc');
END;

-- Dòng hóa đơn: chỉ thêm, sửa trên hóa đơn Tạm; đúng order; giảm giá phân bổ không vượt thành tiền
-- (đơn giá là giá lúc gọi, QT-HD-01, QT-TD-01)
CREATE TRIGGER trg_dhd_them BEFORE INSERT ON dong_hoa_don
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-05: chỉ thêm dòng vào hóa đơn Tạm')
     WHERE (SELECT trang_thai FROM hoa_don WHERE id = NEW.hoa_don_id) <> 'Tạm';
    SELECT RAISE(ABORT, 'QT-HD-01: dòng order không thuộc order của hóa đơn')
     WHERE (SELECT don_goi_mon_id FROM dong_order WHERE id = NEW.dong_order_id)
        <> (SELECT don_goi_mon_id FROM hoa_don WHERE id = NEW.hoa_don_id);
    SELECT RAISE(ABORT, 'QT-HD-02: giảm giá phân bổ vượt thành tiền của dòng')
     WHERE NEW.giam_gia_phan_bo > NEW.so_luong * (SELECT gia_luc_goi FROM dong_order WHERE id = NEW.dong_order_id);
END;

CREATE TRIGGER trg_dhd_sua BEFORE UPDATE ON dong_hoa_don
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-05: không sửa dòng của hóa đơn đã thanh toán hoặc đã hủy')
     WHERE (SELECT trang_thai FROM hoa_don WHERE id = OLD.hoa_don_id) <> 'Tạm';
    -- Dòng không chuyển sang hóa đơn khác hay dòng order khác: hủy hóa đơn tạm và lập lại (QT-HD-01)
    SELECT RAISE(ABORT, 'QT-HD-01: không đổi hóa đơn, dòng order của dòng hóa đơn; hủy hóa đơn tạm và lập lại')
     WHERE NEW.hoa_don_id <> OLD.hoa_don_id OR NEW.dong_order_id <> OLD.dong_order_id;
    SELECT RAISE(ABORT, 'QT-HD-02: giảm giá phân bổ vượt thành tiền của dòng')
     WHERE NEW.giam_gia_phan_bo > NEW.so_luong * (SELECT gia_luc_goi FROM dong_order WHERE id = NEW.dong_order_id);
END;

-- Mỗi đơn vị món vào đúng một hóa đơn (QT-HD-10)
CREATE TRIGGER trg_dhd_khong_vuot_them AFTER INSERT ON dong_hoa_don
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-10: tổng số lượng trên các hóa đơn vượt số lượng tính tiền của dòng order')
     WHERE (SELECT coalesce(sum(dh.so_luong), 0) FROM dong_hoa_don dh
              JOIN hoa_don h ON h.id = dh.hoa_don_id AND h.trang_thai <> 'Đã hủy'
             WHERE dh.dong_order_id = NEW.dong_order_id)
         > (SELECT so_luong_goi - so_luong_tra_lai - so_luong_huy FROM dong_order WHERE id = NEW.dong_order_id);
END;

CREATE TRIGGER trg_dhd_khong_vuot_sua AFTER UPDATE OF so_luong ON dong_hoa_don
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-10: tổng số lượng trên các hóa đơn vượt số lượng tính tiền của dòng order')
     WHERE (SELECT coalesce(sum(dh.so_luong), 0) FROM dong_hoa_don dh
              JOIN hoa_don h ON h.id = dh.hoa_don_id AND h.trang_thai <> 'Đã hủy'
             WHERE dh.dong_order_id = NEW.dong_order_id)
         > (SELECT so_luong_goi - so_luong_tra_lai - so_luong_huy FROM dong_order WHERE id = NEW.dong_order_id);
END;

-- Khoản thanh toán: chỉ trên hóa đơn Tạm; mã giao dịch, tiền khách đưa theo phương thức (QT-HD-04)
CREATE TRIGGER trg_ktt_them BEFORE INSERT ON khoan_thanh_toan
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-04: chỉ ghi khoản thanh toán cho hóa đơn Tạm, trước khi chuyển Đã thanh toán')
     WHERE (SELECT trang_thai FROM hoa_don WHERE id = NEW.hoa_don_id) <> 'Tạm';
    SELECT RAISE(ABORT, 'QT-HD-04: chuyển khoản, thẻ phải ghi mã giao dịch')
     WHERE (SELECT bat_buoc_ma_gd FROM phuong_thuc_tt WHERE id = NEW.phuong_thuc_tt_id) = 1
       AND NEW.ma_giao_dich IS NULL;
    SELECT RAISE(ABORT, 'QT-HD-04: tiền mặt phải ghi số tiền khách đưa')
     WHERE (SELECT la_tien_mat FROM phuong_thuc_tt WHERE id = NEW.phuong_thuc_tt_id) = 1
       AND NEW.tien_khach_dua IS NULL;
END;

-- Chuyển Đã thanh toán: tổng các khoản phải bằng tổng phải trả (QT-HD-04, 06).
-- Thứ tự trong giao dịch thanh toán: ghi khoan_thanh_toan trước, rồi mới đổi trạng thái.
CREATE TRIGGER trg_hoa_don_thanh_toan BEFORE UPDATE OF trang_thai ON hoa_don
WHEN NEW.trang_thai = 'Đã thanh toán' AND OLD.trang_thai = 'Tạm'
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-04: tổng các khoản thanh toán chưa bằng tổng phải trả')
     WHERE (SELECT coalesce(sum(so_tien), 0) FROM khoan_thanh_toan WHERE hoa_don_id = NEW.id)
        <> NEW.tam_tinh - NEW.tien_giam_uu_dai - NEW.tien_giam_ngoai_ct + NEW.phu_thu_phong_rieng
           + NEW.phu_thu_ngay_le + NEW.phi_decor - NEW.tru_coc;
    SELECT RAISE(ABORT, 'QT-KQ-06: tiền giảm ưu đãi phải theo chương trình hoặc voucher gắn vào hóa đơn')
     WHERE NEW.tien_giam_uu_dai > 0 AND NEW.chuong_trinh_giam_gia_id IS NULL
       AND NOT EXISTS (SELECT 1 FROM voucher WHERE hoa_don_id = NEW.id);
    -- Phí decor đúng phí của yêu cầu decor, trừ cọc đúng số cọc đang giữ của yêu cầu (QT-HD-09)
    SELECT RAISE(ABORT, 'QT-HD-09: phí decor trên hóa đơn khác phí của yêu cầu decor')
     WHERE NEW.yeu_cau_decor_id IS NOT NULL
       AND NEW.phi_decor <> (SELECT phi_decor FROM yeu_cau_decor WHERE id = NEW.yeu_cau_decor_id);
    SELECT RAISE(ABORT, 'QT-HD-09: trừ cọc khác số cọc đang giữ của yêu cầu decor')
     WHERE NEW.yeu_cau_decor_id IS NOT NULL
       AND NEW.tru_coc <> (SELECT coalesce(sum(so_tien), 0) FROM phieu_thu_coc
                            WHERE yeu_cau_decor_id = NEW.yeu_cau_decor_id
                              AND (trang_thai = 'Đang giữ' OR hoa_don_id = NEW.id));
    -- Yêu cầu decor của hóa đơn phải gắn với đặt bàn của order (QT-HD-09)
    SELECT RAISE(ABORT, 'QT-HD-09: yêu cầu decor không thuộc đặt bàn của order')
     WHERE NEW.yeu_cau_decor_id IS NOT NULL
       AND (SELECT dat_ban_id FROM yeu_cau_decor WHERE id = NEW.yeu_cau_decor_id)
           IS NOT (SELECT dat_ban_id FROM don_goi_mon WHERE id = NEW.don_goi_mon_id);
    -- Điểm cộng = (tổng phải trả − phí decor + trừ cọc) ÷ số tiền mỗi điểm của chính sách đang hiệu lực
    -- lúc thanh toán, làm tròn xuống; hóa đơn không gắn tài khoản khách thì 0 (QT-KQ-03, KT-40)
    SELECT RAISE(ABORT, 'QT-KQ-03: điểm cộng của hóa đơn khác công thức tích điểm của chính sách đang hiệu lực')
     WHERE NEW.diem_cong <> CASE
               WHEN NEW.tai_khoan_khach_id IS NULL THEN 0
               ELSE coalesce((SELECT (NEW.tam_tinh - NEW.tien_giam_uu_dai - NEW.tien_giam_ngoai_ct
                                      + NEW.phu_thu_phong_rieng + NEW.phu_thu_ngay_le) / c.so_tien_moi_diem
                                FROM chinh_sach_diem c
                               WHERE c.trang_thai = 'Đã ban hành' AND c.hieu_luc_tu <= date(NEW.thoi_diem_thanh_toan)
                               ORDER BY c.hieu_luc_tu DESC LIMIT 1), 0) END;
    SELECT RAISE(ABORT, 'QT-HD-04: hóa đơn đã thanh toán phải ghi giờ thanh toán')
     WHERE NEW.thoi_diem_thanh_toan IS NULL;
END;

-- =====================================================================
-- HẬU ĐIỀU KIỆN THANH TOÁN (giao dịch 7.7, QT-KH-03, 08, QT-HD-06, 09, QT-KQ-03, 06; KT-02, KT-40)
-- Khi hóa đơn chuyển Tạm → Đã thanh toán, trong cùng câu lệnh UPDATE (nên cùng giao dịch, lỗi ở bước
-- nào thì cả câu lệnh ROLLBACK), CSDL tự làm:
--   1. Xuất bán theo định mức đã chép lúc giữ tồn: cộng giu_ton.luong_da_xuat TRƯỚC (để tồn sổ sách
--      không nhỏ hơn lượng đang giữ), rồi ghi giao_dich_kho; hàng có hạn sử dụng chia theo lô hết hạn
--      trước xuất trước, bỏ qua lô Hết hạn; thiếu tồn ở lô còn hạn thì báo lỗi.
--   2. Tích điểm cho tài khoản khách (hạn điểm theo chính sách).
--   3. Voucher gắn hóa đơn: Đang dùng → Đã dùng, ghi tiền giảm thực tế.
--   4. Phiếu thu cọc đang giữ của yêu cầu decor: → Đã trừ vào hóa đơn.
--   5. Order đã tính tiền đủ mọi dòng (không còn hóa đơn Tạm): đóng order, bàn → Chờ dọn
--      (trg_order_dong_ban).
-- =====================================================================
CREATE TRIGGER trg_hoa_don_sau_thanh_toan AFTER UPDATE OF trang_thai ON hoa_don
WHEN NEW.trang_thai = 'Đã thanh toán' AND OLD.trang_thai = 'Tạm'
BEGIN
    -- 1a. Giữ tồn: lượng đã xuất cộng thêm số lượng trên hóa đơn × định mức mỗi đơn vị
    UPDATE giu_ton
       SET luong_da_xuat = round(luong_da_xuat + luong_moi_don_vi
                                 * (SELECT sum(dh.so_luong) FROM dong_hoa_don dh
                                     WHERE dh.hoa_don_id = NEW.id AND dh.dong_order_id = giu_ton.dong_order_id), 3)
     WHERE dong_order_id IN (SELECT dong_order_id FROM dong_hoa_don WHERE hoa_don_id = NEW.id);

    -- 1b. Sổ cái: hàng không theo lô một dòng mỗi (dòng hóa đơn, nguyên liệu); hàng theo lô chia theo
    -- khoảng chồng nhau giữa lũy kế nhu cầu và lũy kế tồn lô (sắp theo hạn sử dụng, mã lô).
    -- Tồn lô tính từ chính giao_dich_kho nên SQLite tính xong SELECT rồi mới chèn.
    INSERT INTO giao_dich_kho (thoi_diem, ngay_kd, nguyen_lieu_id, ma_lo, loai, so_luong, gia_von,
                               dong_hoa_don_id, nhan_vien_id)
    WITH can AS (
        SELECT dh.id AS dhd_id, g.nguyen_lieu_id AS nl, round(dh.so_luong * g.luong_moi_don_vi, 3) AS q
          FROM dong_hoa_don dh JOIN giu_ton g ON g.dong_order_id = dh.dong_order_id
         WHERE dh.hoa_don_id = NEW.id AND dh.so_luong > 0 AND g.luong_moi_don_vi > 0
    ),
    can_lk AS (
        SELECT dhd_id, nl, q,
               sum(q) OVER (PARTITION BY nl ORDER BY dhd_id) - q AS a0,
               sum(q) OVER (PARTITION BY nl ORDER BY dhd_id)     AS a1
          FROM can
    ),
    lo AS (
        SELECT l.nguyen_lieu_id AS nl, l.ma_lo, l.han_su_dung,
               round((SELECT coalesce(sum(k.so_luong), 0) FROM giao_dich_kho k
                       WHERE k.nguyen_lieu_id = l.nguyen_lieu_id AND k.ma_lo = l.ma_lo), 3) AS ton
          FROM lo_hang l
         WHERE l.trang_thai <> 'Hết hạn' AND l.nguyen_lieu_id IN (SELECT nl FROM can)
    ),
    lo_lk AS (
        SELECT nl, ma_lo,
               sum(ton) OVER (PARTITION BY nl ORDER BY han_su_dung, ma_lo) - ton AS b0,
               sum(ton) OVER (PARTITION BY nl ORDER BY han_su_dung, ma_lo)       AS b1
          FROM lo WHERE ton > 0
    )
    SELECT NEW.thoi_diem_thanh_toan, NEW.ngay_kd, c.nl, l.ma_lo, 'Xuất bán',
           -round(min(c.a1, l.b1) - max(c.a0, l.b0), 3),
           (SELECT gia_von_binh_quan FROM nguyen_lieu WHERE id = c.nl), c.dhd_id, NEW.nguoi_lap_id
      FROM can_lk c JOIN lo_lk l ON l.nl = c.nl
     WHERE round(min(c.a1, l.b1) - max(c.a0, l.b0), 3) > 0
    UNION ALL
    SELECT NEW.thoi_diem_thanh_toan, NEW.ngay_kd, c.nl, NULL, 'Xuất bán', -c.q,
           n.gia_von_binh_quan, c.dhd_id, NEW.nguoi_lap_id
      FROM can_lk c JOIN nguyen_lieu n ON n.id = c.nl
     WHERE n.loai <> 'Có hạn sử dụng';

    -- 1c. Mỗi (dòng hóa đơn, nguyên liệu) phải xuất đủ; thiếu là do lô còn hạn không đủ tồn
    SELECT RAISE(ABORT, 'QT-KH-08: không đủ tồn ở các lô còn hạn để xuất bán theo định mức')
     WHERE EXISTS (SELECT 1 FROM dong_hoa_don dh JOIN giu_ton g ON g.dong_order_id = dh.dong_order_id
                    WHERE dh.hoa_don_id = NEW.id AND dh.so_luong > 0 AND g.luong_moi_don_vi > 0
                      AND abs(round(dh.so_luong * g.luong_moi_don_vi, 3)
                              + (SELECT coalesce(sum(k.so_luong), 0) FROM giao_dich_kho k
                                  WHERE k.dong_hoa_don_id = dh.id AND k.nguyen_lieu_id = g.nguyen_lieu_id
                                    AND k.loai = 'Xuất bán')) > 0.0005);

    -- 2. Tích điểm
    INSERT INTO giao_dich_diem (tai_khoan_khach_id, thoi_diem, loai, so_diem, han_diem, diem_con_lai, hoa_don_id)
    SELECT NEW.tai_khoan_khach_id, NEW.thoi_diem_thanh_toan, 'Tích', NEW.diem_cong,
           date(NEW.thoi_diem_thanh_toan, '+' || (SELECT c.han_diem_thang FROM chinh_sach_diem c
                                                   WHERE c.trang_thai = 'Đã ban hành'
                                                     AND c.hieu_luc_tu <= date(NEW.thoi_diem_thanh_toan)
                                                   ORDER BY c.hieu_luc_tu DESC LIMIT 1) || ' months'),
           NEW.diem_cong, NEW.id
     WHERE NEW.tai_khoan_khach_id IS NOT NULL AND NEW.diem_cong > 0;
    UPDATE tai_khoan_khach
       SET lan_ghe_gan_nhat = max(coalesce(lan_ghe_gan_nhat, ''), NEW.thoi_diem_thanh_toan)
     WHERE id = NEW.tai_khoan_khach_id;

    -- 3. Voucher đã dùng
    UPDATE voucher SET trang_thai = 'Đã dùng', tien_giam_thuc_te = NEW.tien_giam_uu_dai
     WHERE hoa_don_id = NEW.id AND trang_thai = 'Đang dùng';

    -- 4. Cọc decor trừ vào hóa đơn
    UPDATE phieu_thu_coc SET trang_thai = 'Đã trừ vào hóa đơn', hoa_don_id = NEW.id
     WHERE NEW.yeu_cau_decor_id IS NOT NULL AND NEW.tru_coc > 0
       AND yeu_cau_decor_id = NEW.yeu_cau_decor_id AND trang_thai = 'Đang giữ';

    -- 5. Đóng order khi mọi dòng đã nằm đủ trên hóa đơn đã thanh toán và không còn hóa đơn Tạm
    UPDATE don_goi_mon
       SET trang_thai = 'Đã đóng', ly_do_dong = 'Thanh toán', thoi_diem_dong = NEW.thoi_diem_thanh_toan,
           phien_ban = phien_ban + 1
     WHERE id = NEW.don_goi_mon_id AND trang_thai = 'Đang mở'
       AND NOT EXISTS (SELECT 1 FROM hoa_don WHERE don_goi_mon_id = NEW.don_goi_mon_id AND trang_thai = 'Tạm')
       AND NOT EXISTS (SELECT 1 FROM v_dong_order_chua_tinh_tien WHERE don_goi_mon_id = NEW.don_goi_mon_id);
END;

-- Order chỉ đóng vì thanh toán khi mọi dòng đã tính tiền đủ trên hóa đơn đã thanh toán (KT-40)
CREATE TRIGGER trg_order_dong_kiem BEFORE UPDATE OF trang_thai ON don_goi_mon
WHEN NEW.trang_thai = 'Đã đóng' AND OLD.trang_thai = 'Đang mở' AND NEW.ly_do_dong = 'Thanh toán'
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-10: còn hóa đơn Tạm của order, chưa đóng được')
     WHERE EXISTS (SELECT 1 FROM hoa_don WHERE don_goi_mon_id = NEW.id AND trang_thai = 'Tạm');
    SELECT RAISE(ABORT, 'QT-HD-10: còn dòng order chưa tính tiền đủ trên hóa đơn đã thanh toán')
     WHERE EXISTS (SELECT 1 FROM v_dong_order_chua_tinh_tien WHERE don_goi_mon_id = NEW.id);
END;

-- Trạng thái bàn theo order (QT-BG-01, KT-40): mở order → bàn Đang phục vụ; chuyển bàn → bàn cũ Chờ dọn;
-- đóng order (thanh toán, gộp) → bàn chính và bàn đang ghép Chờ dọn; ghép, bỏ ghép bàn tương tự.
CREATE TRIGGER trg_order_mo_ban AFTER INSERT ON don_goi_mon WHEN NEW.trang_thai = 'Đang mở'
BEGIN
    UPDATE ban SET trang_thai = 'Đang phục vụ' WHERE id = NEW.ban_id AND trang_thai <> 'Đang phục vụ';
END;

CREATE TRIGGER trg_order_chuyen_ban AFTER UPDATE OF ban_id ON don_goi_mon
WHEN NEW.trang_thai = 'Đang mở' AND NEW.ban_id <> OLD.ban_id
BEGIN
    UPDATE ban SET trang_thai = 'Đang phục vụ' WHERE id = NEW.ban_id;
    UPDATE ban SET trang_thai = 'Chờ dọn'
     WHERE id = OLD.ban_id AND NOT EXISTS (SELECT 1 FROM v_ban_dang_mo WHERE ban_id = OLD.ban_id);
END;

CREATE TRIGGER trg_order_dong_ban AFTER UPDATE OF trang_thai ON don_goi_mon
WHEN NEW.trang_thai = 'Đã đóng' AND OLD.trang_thai = 'Đang mở'
BEGIN
    UPDATE ban SET trang_thai = 'Chờ dọn'
     WHERE (id = NEW.ban_id
            OR id IN (SELECT ban_id FROM order_ban_ghep WHERE don_goi_mon_id = NEW.id AND thoi_diem_bo IS NULL))
       AND NOT EXISTS (SELECT 1 FROM v_ban_dang_mo WHERE ban_id = ban.id);
END;

CREATE TRIGGER trg_order_ban_ghep_ban AFTER INSERT ON order_ban_ghep
BEGIN
    UPDATE ban SET trang_thai = 'Đang phục vụ' WHERE id = NEW.ban_id;
END;

CREATE TRIGGER trg_order_ban_ghep_bo AFTER UPDATE OF thoi_diem_bo ON order_ban_ghep
WHEN NEW.thoi_diem_bo IS NOT NULL AND OLD.thoi_diem_bo IS NULL
BEGIN
    UPDATE ban SET trang_thai = 'Chờ dọn'
     WHERE id = NEW.ban_id AND NOT EXISTS (SELECT 1 FROM v_ban_dang_mo WHERE ban_id = NEW.ban_id);
END;

-- Bàn có order mở thì Đang phục vụ hoặc Chờ thanh toán; không có thì không ở hai trạng thái đó
CREATE TRIGGER trg_ban_trang_thai BEFORE UPDATE OF trang_thai ON ban
WHEN NEW.trang_thai <> OLD.trang_thai
BEGIN
    SELECT RAISE(ABORT, 'QT-BG-01: bàn không có order đang mở, không ở trạng thái Đang phục vụ hay Chờ thanh toán')
     WHERE NEW.trang_thai IN ('Đang phục vụ', 'Chờ thanh toán')
       AND NOT EXISTS (SELECT 1 FROM v_ban_dang_mo WHERE ban_id = NEW.id);
    SELECT RAISE(ABORT, 'QT-BG-01: bàn đang có order mở, chỉ ở trạng thái Đang phục vụ hoặc Chờ thanh toán')
     WHERE NEW.trang_thai NOT IN ('Đang phục vụ', 'Chờ thanh toán')
       AND EXISTS (SELECT 1 FROM v_ban_dang_mo WHERE ban_id = NEW.id);
END;

-- Hóa đơn đã gắn voucher: không thêm chương trình hay giảm ngoài chương trình (QT-KQ-06)
CREATE TRIGGER trg_hoa_don_uu_dai BEFORE UPDATE OF chuong_trinh_giam_gia_id, tien_giam_ngoai_ct ON hoa_don
WHEN (NEW.chuong_trinh_giam_gia_id IS NOT NULL OR NEW.tien_giam_ngoai_ct > 0)
 AND EXISTS (SELECT 1 FROM voucher WHERE hoa_don_id = NEW.id)
BEGIN
    SELECT RAISE(ABORT, 'QT-KQ-06: hóa đơn đã áp voucher, không áp thêm chương trình hay giảm ngoài chương trình');
END;

-- Hóa đơn đã gắn voucher: tài khoản khách của hóa đơn phải là chủ voucher (QT-KQ-02).
-- Giữ phụ thuộc voucher → khách sau khi bỏ hoa_don.voucher_id.
CREATE TRIGGER trg_hoa_don_doi_khach_voucher BEFORE UPDATE OF tai_khoan_khach_id ON hoa_don
WHEN OLD.trang_thai = 'Tạm'
 AND EXISTS (SELECT 1 FROM voucher WHERE hoa_don_id = NEW.id AND tai_khoan_khach_id IS NOT NEW.tai_khoan_khach_id)
BEGIN
    SELECT RAISE(ABORT, 'QT-KQ-02: hóa đơn đang áp voucher, chỉ gắn đúng tài khoản chủ voucher; gỡ voucher trước');
END;

-- Hóa đơn đã thanh toán hoặc đã hủy thì không sửa (QT-HD-05).
-- Ngoại lệ: so_lan_in (in lại), phien_ban, và bỏ liên kết tài khoản khi khách xóa tài khoản.
CREATE TRIGGER trg_hoa_don_khoa BEFORE UPDATE OF
    so_hoa_don, don_goi_mon_id, thu_tu_tach, ngay_kd, so_khach, trang_thai, tam_tinh,
    chuong_trinh_giam_gia_id, tien_giam_uu_dai, tien_giam_ngoai_ct,
    phu_thu_phong_rieng, phu_thu_ngay_le, yeu_cau_decor_id, phi_decor, tru_coc,
    cach_gan_tai_khoan, diem_cong, phuc_vu_id, nguoi_lap_id, thoi_diem_lap,
    thoi_diem_thanh_toan, phan_ca_id, ly_do_huy, thoi_diem_huy ON hoa_don
WHEN OLD.trang_thai <> 'Tạm'
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-05: hóa đơn đã thanh toán hoặc đã hủy không được sửa; dùng phiếu hoàn tiền');
END;

CREATE TRIGGER trg_hoa_don_gan_khach BEFORE UPDATE OF tai_khoan_khach_id ON hoa_don
WHEN OLD.trang_thai <> 'Tạm' AND NEW.tai_khoan_khach_id IS NOT NULL
BEGIN
    SELECT RAISE(ABORT, 'QT-KQ-02: không gắn tài khoản khách sau khi hóa đơn đã thanh toán');
END;

-- Gắn voucher vào hóa đơn (voucher.hoa_don_id, trạng thái Đang dùng): hóa đơn Tạm chưa áp chương
-- trình, không giảm ngoài chương trình, gắn tài khoản bằng QR, đúng chủ voucher, tài khoản đã kích
-- hoạt, voucher còn hiệu lực và còn hạn (QT-KQ-01, 02, 05, 06)
CREATE TRIGGER trg_voucher_gan_hoa_don BEFORE UPDATE OF hoa_don_id ON voucher
WHEN NEW.hoa_don_id IS NOT NULL AND NEW.hoa_don_id IS NOT OLD.hoa_don_id
BEGIN
    SELECT RAISE(ABORT, 'QT-KQ-06: chỉ gắn voucher vào hóa đơn Tạm chưa áp chương trình hay giảm ngoài chương trình')
     WHERE NOT EXISTS (SELECT 1 FROM hoa_don WHERE id = NEW.hoa_don_id AND trang_thai = 'Tạm'
                        AND chuong_trinh_giam_gia_id IS NULL AND tien_giam_ngoai_ct = 0);
    SELECT RAISE(ABORT, 'QT-KQ-02: voucher chỉ dùng được khi gắn tài khoản bằng QR, đúng chủ voucher, tài khoản đã kích hoạt')
     WHERE NOT EXISTS (SELECT 1 FROM hoa_don h JOIN tai_khoan_khach k ON k.id = h.tai_khoan_khach_id
                        WHERE h.id = NEW.hoa_don_id AND k.id = NEW.tai_khoan_khach_id
                          AND k.trang_thai = 'Hoạt động' AND h.cach_gan_tai_khoan = 'QR');
    SELECT RAISE(ABORT, 'QT-KQ-05: voucher đã dùng, hết hạn hoặc đang gắn hóa đơn khác')
     WHERE OLD.trang_thai <> 'Còn hiệu lực'
        OR NEW.han_dung < (SELECT ngay_kd FROM hoa_don WHERE id = NEW.hoa_don_id);
END;

-- Voucher phát theo đợt: đúng mẫu của đợt, đúng khách, nguồn Đợt phát (F1.8.9)
CREATE TRIGGER trg_dong_dot_phat_them BEFORE INSERT ON dong_dot_phat
WHEN NOT EXISTS (SELECT 1 FROM voucher v, dot_phat_voucher d
                  WHERE v.id = NEW.voucher_id AND d.id = NEW.dot_phat_voucher_id
                    AND v.mau_voucher_id = d.mau_voucher_id AND v.tai_khoan_khach_id = NEW.tai_khoan_khach_id
                    AND v.nguon = 'Đợt phát')
BEGIN
    SELECT RAISE(ABORT, 'F1.8.9: voucher của đợt phát phải đúng mẫu, đúng khách và có nguồn Đợt phát');
END;

-- Đợt phát (F1.8.9, KT-68): chỉ phát voucher khi đợt đã chuyển Đã phát, voucher mang hạn dùng của đợt;
-- đợt đã phát không sửa (trừ số khách nhận là cache).
CREATE TRIGGER trg_dong_dot_phat_trang_thai BEFORE INSERT ON dong_dot_phat
BEGIN
    SELECT RAISE(ABORT, 'F1.8.9: đợt phát còn Nháp, chưa phát voucher')
     WHERE (SELECT trang_thai FROM dot_phat_voucher WHERE id = NEW.dot_phat_voucher_id) <> 'Đã phát';
    SELECT RAISE(ABORT, 'F1.8.9: voucher của đợt phải có hạn dùng của đợt')
     WHERE (SELECT han_dung FROM voucher WHERE id = NEW.voucher_id)
        <> (SELECT han_dung FROM dot_phat_voucher WHERE id = NEW.dot_phat_voucher_id);
END;

CREATE TRIGGER trg_dot_phat_them BEFORE INSERT ON dot_phat_voucher WHEN NEW.trang_thai <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'F1.8.9: đợt phát lập ở Nháp, chọn khách rồi mới phát'); END;

CREATE TRIGGER trg_dot_phat_khoa BEFORE UPDATE OF so_dot, mau_voucher_id, dk_hang_tu_id, dk_chi_tieu_tu, dk_khong_ghe_tu,
    nguoi_lap_id, han_dung, loi_nhan, trang_thai, thoi_diem_phat ON dot_phat_voucher
WHEN OLD.trang_thai = 'Đã phát'
BEGIN SELECT RAISE(ABORT, 'F1.8.9: đợt đã phát không sửa'); END;

-- Người duyệt phải có thẩm quyền (QT-NV-01, QT-BG-04, QT-HD-02, 05, 11)
CREATE TRIGGER trg_huy_mon_duyet BEFORE UPDATE OF trang_thai ON huy_mon
WHEN NEW.trang_thai IN ('Đã duyệt', 'Từ chối')
 AND NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_duyet_id
                  AND vai_tro IN ('QUAN_LY_CA', 'CHU_QUAN'))
BEGIN
    SELECT RAISE(ABORT, 'QT-BG-04: hủy món sau chế biến do quản lý ca duyệt');
END;

CREATE TRIGGER trg_giam_gia_duyet BEFORE UPDATE OF trang_thai ON de_nghi_giam_gia
WHEN NEW.trang_thai IN ('Đã duyệt', 'Từ chối')
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-02: giảm giá vượt 20% tạm tính phải do chủ quán duyệt')
     WHERE NEW.cap_duyet = 'Chủ quán'
       AND NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_duyet_id AND vai_tro = 'CHU_QUAN');
    SELECT RAISE(ABORT, 'QT-HD-02: người duyệt phải là quản lý ca hoặc chủ quán')
     WHERE NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_duyet_id
                        AND vai_tro IN ('QUAN_LY_CA', 'CHU_QUAN'));
END;

CREATE TRIGGER trg_hoan_tien_them BEFORE INSERT ON phieu_hoan_tien
WHEN (SELECT trang_thai FROM hoa_don WHERE id = NEW.hoa_don_id) <> 'Đã thanh toán'
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-05: chỉ hoàn tiền cho hóa đơn đã thanh toán');
END;

CREATE TRIGGER trg_hoan_tien_duyet BEFORE UPDATE OF trang_thai ON phieu_hoan_tien
WHEN NEW.trang_thai IN ('Đã duyệt', 'Từ chối')
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-05: hoàn tiền quá ngày kinh doanh của hóa đơn phải do chủ quán duyệt')
     WHERE NEW.cap_duyet = 'Chủ quán'
       AND NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_duyet_id AND vai_tro = 'CHU_QUAN');
    SELECT RAISE(ABORT, 'QT-HD-05: người duyệt phải là quản lý ca hoặc chủ quán')
     WHERE NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_duyet_id
                        AND vai_tro IN ('QUAN_LY_CA', 'CHU_QUAN'));
    -- QT-HD-07: không chi tiền mặt từ ca đã chốt
    SELECT RAISE(ABORT, 'QT-HD-07: ca đã chốt, không hoàn tiền mặt từ ca này')
     WHERE NEW.trang_thai = 'Đã duyệt'
       AND (SELECT la_tien_mat FROM phuong_thuc_tt WHERE id = NEW.phuong_thuc_tt_id) = 1
       AND EXISTS (SELECT 1 FROM phieu_chot_ca WHERE phan_ca_id = NEW.phan_ca_id);
END;

-- Phiếu hoàn cọc chỉ lập khi khách hủy trước giờ hẹn ít nhất GIO_HUY_HOAN_COC giờ, tính cả đúng mốc
-- (QT-BG-11, QT-HD-11)
CREATE TRIGGER trg_hoan_coc_them BEFORE INSERT ON phieu_hoan_coc
WHEN NEW.thoi_diem_khach_huy >
     (SELECT datetime(d.gio_hen, '-' || (SELECT gia_tri FROM tham_so WHERE ma = 'GIO_HUY_HOAN_COC') || ' hours')
        FROM phieu_thu_coc t
        JOIN yeu_cau_decor y ON y.id = t.yeu_cau_decor_id
        JOIN dat_ban d ON d.id = y.dat_ban_id
       WHERE t.id = NEW.phieu_thu_coc_id)
BEGIN
    SELECT RAISE(ABORT, 'QT-BG-11: hủy muộn hơn mốc hoàn cọc, không lập phiếu hoàn; tiền cọc chuyển doanh thu');
END;

-- Chốt ca: tiền mặt thực tế lệch số hệ thống thì phải có lý do (QT-HD-07). Số hệ thống không lưu
-- (v_dong_chot_ca), nên kiểm sau mỗi lần ghi dòng tiền mặt hoặc sửa tiền đầu ca, lý do của phiếu.
CREATE TRIGGER trg_chot_ca_ly_do_them AFTER INSERT ON dong_chot_ca
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-07: tiền mặt thực tế lệch số hệ thống, phải ghi lý do chênh lệch')
     WHERE EXISTS (SELECT 1 FROM v_dong_chot_ca c JOIN phieu_chot_ca p ON p.id = c.phieu_chot_ca_id
                    WHERE c.phieu_chot_ca_id = NEW.phieu_chot_ca_id AND c.la_tien_mat = 1
                      AND c.chenh_lech <> 0 AND p.ly_do_chenh_lech IS NULL);
END;

CREATE TRIGGER trg_chot_ca_ly_do_sua AFTER UPDATE ON dong_chot_ca
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-07: tiền mặt thực tế lệch số hệ thống, phải ghi lý do chênh lệch')
     WHERE EXISTS (SELECT 1 FROM v_dong_chot_ca c JOIN phieu_chot_ca p ON p.id = c.phieu_chot_ca_id
                    WHERE c.phieu_chot_ca_id = NEW.phieu_chot_ca_id AND c.la_tien_mat = 1
                      AND c.chenh_lech <> 0 AND p.ly_do_chenh_lech IS NULL);
END;

CREATE TRIGGER trg_chot_ca_ly_do_phieu AFTER UPDATE OF tien_dau_ca, ly_do_chenh_lech ON phieu_chot_ca
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-07: tiền mặt thực tế lệch số hệ thống, phải ghi lý do chênh lệch')
     WHERE EXISTS (SELECT 1 FROM v_dong_chot_ca c
                    WHERE c.phieu_chot_ca_id = NEW.id AND c.la_tien_mat = 1
                      AND c.chenh_lech <> 0 AND NEW.ly_do_chenh_lech IS NULL);
END;

CREATE TRIGGER trg_hoan_coc_duyet BEFORE UPDATE OF trang_thai ON phieu_hoan_coc
WHEN NEW.trang_thai IN ('Đã duyệt', 'Từ chối', 'Đã chi')
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-11: hoàn cọc do quản lý ca duyệt')
     WHERE NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_duyet_id
                        AND vai_tro IN ('QUAN_LY_CA', 'CHU_QUAN'));
    SELECT RAISE(ABORT, 'QT-HD-07: ca đã chốt, không chi tiền mặt từ ca này')
     WHERE NEW.trang_thai = 'Đã chi'
       AND (SELECT la_tien_mat FROM phuong_thuc_tt WHERE id = NEW.phuong_thuc_tt_id) = 1
       AND EXISTS (SELECT 1 FROM phieu_chot_ca WHERE phan_ca_id = NEW.phan_ca_id);
END;

CREATE TRIGGER trg_phieu_xuat_xac_nhan BEFORE UPDATE OF trang_thai ON phieu_xuat
WHEN NEW.trang_thai = 'Đã xác nhận'
 AND NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_xac_nhan_id
                  AND vai_tro IN ('QUAN_LY_CA', 'CHU_QUAN'))
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-10, 11, 12: phiếu hủy, phiếu xuất decor do quản lý ca xác nhận');
END;

-- Báo cáo ngày đã chốt không sửa số liệu (QT-BC-04)
CREATE TRIGGER trg_bao_cao_ngay_khoa BEFORE UPDATE OF
    trang_thai, so_hoa_don, luot_khach, tam_tinh, giam_gia, phu_thu, phi_decor, hoan_tien, coc_bi_giu,
    gia_tri_huy_mon, gia_tri_huy_kho, gia_tri_chenh_kiem_ke, chenh_lech_chot_ca,
    thoi_diem_chot, nguoi_chot_id ON bao_cao_ngay
WHEN OLD.trang_thai = 'Đã chốt'
BEGIN
    SELECT RAISE(ABORT, 'QT-BC-04: báo cáo ngày đã chốt không sửa; ghi phát sinh vào ngày phát sinh');
END;

-- =====================================================================
-- TRIGGER: CHỨNG TỪ LẬP Ở TRẠNG THÁI ĐẦU, KHÓA SAU TRẠNG THÁI CUỐI (QT-HD-05, QT-BC-04, NFR-03)
-- Trạng thái cuối chỉ đạt được bằng UPDATE, để các trigger kiểm điều kiện chuyển trạng thái
-- (tổng tiền, người duyệt...) luôn chạy. Sau trạng thái cuối, chứng từ và dòng của nó không sửa.
-- =====================================================================

CREATE TRIGGER trg_hoa_don_them BEFORE INSERT ON hoa_don WHEN NEW.trang_thai <> 'Tạm'
BEGIN SELECT RAISE(ABORT, 'QT-HD-04: hóa đơn lập ở trạng thái Tạm; ghi khoản thanh toán rồi mới chuyển Đã thanh toán'); END;

CREATE TRIGGER trg_hoan_tien_trang_thai_them BEFORE INSERT ON phieu_hoan_tien WHEN NEW.trang_thai <> 'Chờ duyệt'
BEGIN SELECT RAISE(ABORT, 'QT-HD-05: phiếu hoàn tiền lập ở trạng thái Chờ duyệt'); END;

CREATE TRIGGER trg_hoan_coc_trang_thai_them BEFORE INSERT ON phieu_hoan_coc WHEN NEW.trang_thai <> 'Chờ duyệt'
BEGIN SELECT RAISE(ABORT, 'QT-HD-11: phiếu hoàn cọc lập ở trạng thái Chờ duyệt'); END;

CREATE TRIGGER trg_thu_coc_trang_thai_them BEFORE INSERT ON phieu_thu_coc WHEN NEW.trang_thai <> 'Đang giữ'
BEGIN SELECT RAISE(ABORT, 'QT-HD-09: phiếu thu cọc lập ở trạng thái Đang giữ'); END;

CREATE TRIGGER trg_chot_ca_them BEFORE INSERT ON phieu_chot_ca WHEN NEW.trang_thai <> 'Chờ nhận'
BEGIN SELECT RAISE(ABORT, 'QT-HD-07: phiếu chốt ca lập ở trạng thái Chờ nhận; ghi các dòng rồi mới nhận'); END;

CREATE TRIGGER trg_giam_gia_trang_thai_them BEFORE INSERT ON de_nghi_giam_gia WHEN NEW.trang_thai <> 'Chờ duyệt'
BEGIN SELECT RAISE(ABORT, 'QT-HD-02: đề nghị giảm giá lập ở trạng thái Chờ duyệt'); END;

CREATE TRIGGER trg_phieu_xuat_them BEFORE INSERT ON phieu_xuat WHEN NEW.trang_thai NOT IN ('Nháp', 'Chờ xác nhận')
   OR NEW.ly_do_tra_lai IS NOT NULL
BEGIN SELECT RAISE(ABORT, 'QT-KH-10, 11, 12: phiếu xuất lập ở trạng thái Nháp hoặc Chờ xác nhận; ghi dòng rồi mới xác nhận'); END;

CREATE TRIGGER trg_huy_mon_them BEFORE INSERT ON huy_mon WHEN NEW.trang_thai IN ('Đã duyệt', 'Từ chối')
BEGIN SELECT RAISE(ABORT, 'QT-BG-04: hủy món sau chế biến lập ở trạng thái Chờ duyệt'); END;

-- Ảnh chụp tồn sổ sách lúc đếm: bằng tổng sổ cái của nguyên liệu (của lô, nếu dòng đếm theo lô) đến giờ đếm
-- (QT-KH-04, KT-39). Đếm lại thì chụp lại cùng giờ đếm mới. Trigger chỉ chạy khi ghi dòng kiểm kê; chứng từ
-- kho ghi lùi giờ về sau không làm sai ảnh chụp đã lưu.
CREATE TRIGGER trg_dong_kiem_ke_anh_chup_them BEFORE INSERT ON dong_kiem_ke
WHEN abs(NEW.ton_so_sach - (SELECT coalesce(sum(so_luong), 0) FROM giao_dich_kho
                             WHERE nguyen_lieu_id = NEW.nguyen_lieu_id
                               AND (NEW.ma_lo IS NULL OR ma_lo = NEW.ma_lo)
                               AND thoi_diem <= NEW.thoi_diem_dem)) > 0.0005
BEGIN SELECT RAISE(ABORT, 'QT-KH-04: tồn sổ sách chụp lúc đếm phải bằng tổng sổ cái kho đến giờ đếm'); END;

CREATE TRIGGER trg_dong_kiem_ke_anh_chup_sua BEFORE UPDATE OF ton_so_sach, nguyen_lieu_id, ma_lo, thoi_diem_dem ON dong_kiem_ke
WHEN abs(NEW.ton_so_sach - (SELECT coalesce(sum(so_luong), 0) FROM giao_dich_kho
                             WHERE nguyen_lieu_id = NEW.nguyen_lieu_id
                               AND (NEW.ma_lo IS NULL OR ma_lo = NEW.ma_lo)
                               AND thoi_diem <= NEW.thoi_diem_dem)) > 0.0005
BEGIN SELECT RAISE(ABORT, 'QT-KH-04: tồn sổ sách chụp lúc đếm phải bằng tổng sổ cái kho đến giờ đếm'); END;

CREATE TRIGGER trg_dong_kiem_ke_them BEFORE INSERT ON dong_kiem_ke WHEN NEW.trang_thai = 'Đã duyệt'
BEGIN SELECT RAISE(ABORT, 'QT-KH-04: dòng kiểm kê lập ở trạng thái Chờ duyệt, duyệt sau'); END;

CREATE TRIGGER trg_bao_cao_ngay_them BEFORE INSERT ON bao_cao_ngay WHEN NEW.trang_thai <> 'Chưa chốt'
BEGIN SELECT RAISE(ABORT, 'QT-BC-04: báo cáo ngày lập ở trạng thái Chưa chốt; ghi đủ số liệu rồi mới chốt'); END;

CREATE TRIGGER trg_voucher_them BEFORE INSERT ON voucher WHEN NEW.trang_thai <> 'Còn hiệu lực' OR NEW.hoa_don_id IS NOT NULL
BEGIN SELECT RAISE(ABORT, 'QT-KQ-05: voucher phát ở trạng thái Còn hiệu lực, chưa gắn hóa đơn'); END;

-- Khoản thanh toán: chỉ sửa khi hóa đơn còn Tạm, không chuyển sang hóa đơn khác (QT-HD-04, 05)
CREATE TRIGGER trg_ktt_sua BEFORE UPDATE ON khoan_thanh_toan
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-05: khoản thanh toán của hóa đơn đã thanh toán hoặc đã hủy không sửa')
     WHERE (SELECT trang_thai FROM hoa_don WHERE id = OLD.hoa_don_id) <> 'Tạm';
    SELECT RAISE(ABORT, 'QT-HD-04: không chuyển khoản thanh toán sang hóa đơn khác')
     WHERE NEW.hoa_don_id <> OLD.hoa_don_id;
    SELECT RAISE(ABORT, 'QT-HD-04: chuyển khoản, thẻ phải ghi mã giao dịch')
     WHERE (SELECT bat_buoc_ma_gd FROM phuong_thuc_tt WHERE id = NEW.phuong_thuc_tt_id) = 1
       AND NEW.ma_giao_dich IS NULL;
    SELECT RAISE(ABORT, 'QT-HD-04: tiền mặt phải ghi số tiền khách đưa')
     WHERE (SELECT la_tien_mat FROM phuong_thuc_tt WHERE id = NEW.phuong_thuc_tt_id) = 1
       AND NEW.tien_khach_dua IS NULL;
END;

-- Phiếu hoàn tiền đã duyệt hoặc từ chối không sửa; dòng hoàn chỉ ghi khi phiếu còn Chờ duyệt
CREATE TRIGGER trg_hoan_tien_khoa BEFORE UPDATE ON phieu_hoan_tien WHEN OLD.trang_thai <> 'Chờ duyệt'
BEGIN SELECT RAISE(ABORT, 'QT-HD-05: phiếu hoàn tiền đã duyệt hoặc từ chối không sửa'); END;

CREATE TRIGGER trg_dong_hoan_khoa_them BEFORE INSERT ON dong_hoan
WHEN (SELECT trang_thai FROM phieu_hoan_tien WHERE id = NEW.phieu_hoan_tien_id) <> 'Chờ duyệt'
BEGIN SELECT RAISE(ABORT, 'QT-HD-05: chỉ thêm dòng hoàn vào phiếu đang chờ duyệt'); END;

CREATE TRIGGER trg_dong_hoan_khoa_sua BEFORE UPDATE ON dong_hoan
WHEN (SELECT trang_thai FROM phieu_hoan_tien WHERE id = OLD.phieu_hoan_tien_id) <> 'Chờ duyệt'
  OR (SELECT trang_thai FROM phieu_hoan_tien WHERE id = NEW.phieu_hoan_tien_id) <> 'Chờ duyệt'
BEGIN SELECT RAISE(ABORT, 'QT-HD-05: dòng hoàn của phiếu đã duyệt hoặc từ chối không sửa'); END;

-- Phiếu chốt ca đã nhận không sửa; dòng chốt ca chỉ ghi khi phiếu còn Chờ nhận (QT-HD-07)
CREATE TRIGGER trg_chot_ca_khoa BEFORE UPDATE ON phieu_chot_ca WHEN OLD.trang_thai = 'Đã nhận'
BEGIN SELECT RAISE(ABORT, 'QT-HD-07: phiếu chốt ca đã nhận không sửa'); END;

-- Trả lại thu ngân đếm lại (F1.5.9, KT-69): chỉ từ Chờ nhận, do quản lý ca hoặc chủ quán; thu ngân gửi lại
-- từ Trả lại về Chờ nhận; không nhận thẳng phiếu đang Trả lại.
-- Lịch ca tuần (F1.6.2, KT-69): Nháp → Chờ duyệt → Đã duyệt; Chờ duyệt → Nháp là trả lại (chủ quán,
-- ghi lý do mới) hoặc rút lại (không ghi lý do mới). Lịch đã duyệt không quay lại.
-- Lịch ca tuần lập ở Nháp. Khi gửi duyệt và khi duyệt, mỗi ca A, B đã có người trong lịch phải có đúng một thu
-- ngân giữ vai phụ trách bàn, đúng một giữ vai thanh toán, và đủ số thu ngân theo định biên: ca A một người Cả hai,
-- ca B hai người mỗi người một vai (QT-BG-01, QT-NV-02, 06, KT-21). Ca chưa xếp ai: xem v_lich_ca_thieu_nguoi.
CREATE TRIGGER trg_lich_ca_tuan_them BEFORE INSERT ON lich_ca_tuan WHEN NEW.trang_thai <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'F1.6.2: lịch ca tuần lập ở Nháp, xếp ca rồi mới gửi duyệt'); END;

CREATE TRIGGER trg_lich_ca_tuan_vai BEFORE UPDATE OF trang_thai ON lich_ca_tuan
WHEN NEW.trang_thai IN ('Chờ duyệt', 'Đã duyệt') AND NEW.trang_thai <> OLD.trang_thai
BEGIN
    SELECT RAISE(ABORT, 'QT-NV-06: lịch ca tuần do chủ quán duyệt, có ghi giờ duyệt')
     WHERE NEW.trang_thai = 'Đã duyệt'
       AND (NEW.thoi_diem_duyet IS NULL
            OR NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_duyet_id AND vai_tro = 'CHU_QUAN'));
    SELECT RAISE(ABORT, 'F1.6.2: lịch ca tuần chưa xếp ca nào')
     WHERE NEW.trang_thai = 'Đã duyệt'
       AND NOT EXISTS (SELECT 1 FROM phan_ca WHERE trang_thai = 'Hiệu lực'
                          AND ngay BETWEEN NEW.tuan_bat_dau AND date(NEW.tuan_bat_dau, '+6 days'));
    SELECT RAISE(ABORT, 'QT-NV-06: mỗi ca phải có đúng một thu ngân phụ trách bàn và một thu ngân thanh toán, đúng số người của ca')
     WHERE EXISTS (
        SELECT 1 FROM phan_ca p JOIN ca_lam_viec c ON c.id = p.ca_lam_viec_id AND c.vi_tri_id IS NULL
         WHERE p.trang_thai = 'Hiệu lực' AND p.ngay BETWEEN NEW.tuan_bat_dau AND date(NEW.tuan_bat_dau, '+6 days')
         GROUP BY p.ngay, p.ca_lam_viec_id
        HAVING total(p.vai_thu_ngan IN ('Phụ trách bàn', 'Cả hai')) <> 1
            OR total(p.vai_thu_ngan IN ('Thanh toán', 'Cả hai')) <> 1
            OR count(p.vai_thu_ngan) <> coalesce(
                 (SELECT b.so_toi_thieu FROM dinh_bien b JOIN vi_tri v ON v.id = b.vi_tri_id AND v.ma = 'THU_NGAN'
                   WHERE b.ca_lam_viec_id = p.ca_lam_viec_id
                     AND b.loai_ngay = CASE WHEN strftime('%w', p.ngay) IN ('5', '6', '0') THEN 'Cuối tuần' ELSE 'Thường' END),
                 count(p.vai_thu_ngan)));
END;

-- Đổi vai, khu vực trong ca chỉ qua dieu_chuyen_trong_ca (QT-NV-06, KT-21): kiểm người đổi và giá trị cũ, rồi trigger tự
-- cập nhật phan_ca. Lịch đã duyệt thì không sửa thẳng vai, khu vực trên phan_ca.
CREATE TRIGGER trg_dieu_chuyen_them BEFORE INSERT ON dieu_chuyen_trong_ca
BEGIN
    SELECT RAISE(ABORT, 'QT-NV-06: chỉ quản lý ca được đổi vai, khu vực trong ca')
     WHERE NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_dieu_chuyen_id AND vai_tro = 'QUAN_LY_CA');
    SELECT RAISE(ABORT, 'QT-NV-06: dòng lịch ca đã đổi cho người khác, không điều chuyển')
     WHERE (SELECT trang_thai FROM phan_ca WHERE id = NEW.phan_ca_id) <> 'Hiệu lực';
    SELECT RAISE(ABORT, 'QT-NV-06: vai cũ, khu vực cũ phải đúng phân công đang có')
     WHERE EXISTS (SELECT 1 FROM phan_ca WHERE id = NEW.phan_ca_id
                      AND ((NEW.vai_moi IS NOT NULL AND NEW.vai_cu IS NOT vai_thu_ngan)
                           OR (NEW.khu_vuc_moi_id IS NOT NULL AND NEW.khu_vuc_cu_id IS NOT khu_vuc_id)));
END;

CREATE TRIGGER trg_dieu_chuyen_ap_dung AFTER INSERT ON dieu_chuyen_trong_ca
BEGIN
    UPDATE phan_ca SET vai_thu_ngan = coalesce(NEW.vai_moi, vai_thu_ngan), khu_vuc_id = coalesce(NEW.khu_vuc_moi_id, khu_vuc_id)
     WHERE id = NEW.phan_ca_id;
END;

CREATE TRIGGER trg_dieu_chuyen_khong_sua BEFORE UPDATE ON dieu_chuyen_trong_ca
BEGIN SELECT RAISE(ABORT, 'NFR-03: điều chuyển trong ca chỉ được thêm; đổi lại thì ghi dòng mới'); END;

CREATE TRIGGER trg_phan_ca_doi_vai BEFORE UPDATE OF vai_thu_ngan, khu_vuc_id ON phan_ca
WHEN (NEW.vai_thu_ngan IS NOT OLD.vai_thu_ngan OR NEW.khu_vuc_id IS NOT OLD.khu_vuc_id)
 AND (SELECT trang_thai FROM lich_ca_tuan WHERE tuan_bat_dau = date(OLD.ngay, '-6 days', 'weekday 1')) = 'Đã duyệt'
BEGIN
    SELECT RAISE(ABORT, 'QT-NV-06: lịch đã duyệt, đổi vai hoặc khu vực phải ghi điều chuyển trong ca')
     WHERE NOT EXISTS (SELECT 1 FROM dieu_chuyen_trong_ca d
                        WHERE d.id = (SELECT max(id) FROM dieu_chuyen_trong_ca WHERE phan_ca_id = OLD.id)
                          AND coalesce(d.vai_moi, OLD.vai_thu_ngan) IS NEW.vai_thu_ngan
                          AND coalesce(d.khu_vuc_moi_id, OLD.khu_vuc_id) IS NEW.khu_vuc_id);
END;

CREATE TRIGGER trg_lich_ca_tuan_trang_thai BEFORE UPDATE OF trang_thai, ly_do_tra_lai, nguoi_tra_lai_id, thoi_diem_tra_lai
    ON lich_ca_tuan
BEGIN
    SELECT RAISE(ABORT, 'QT-NV-06: chuyển trạng thái lịch ca tuần không hợp lệ')
     WHERE NEW.trang_thai <> OLD.trang_thai
       AND NOT ((OLD.trang_thai = 'Nháp' AND NEW.trang_thai = 'Chờ duyệt')
             OR (OLD.trang_thai = 'Chờ duyệt' AND NEW.trang_thai IN ('Nháp', 'Đã duyệt')));
    SELECT RAISE(ABORT, 'QT-NV-06: chỉ ghi lý do trả lại khi chủ quán trả lịch chờ duyệt về Nháp')
     WHERE NEW.thoi_diem_tra_lai IS NOT OLD.thoi_diem_tra_lai
       AND NOT (OLD.trang_thai = 'Chờ duyệt' AND NEW.trang_thai = 'Nháp'
                AND EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_tra_lai_id
                             AND vai_tro = 'CHU_QUAN'));
END;

CREATE TRIGGER trg_chot_ca_trang_thai BEFORE UPDATE OF trang_thai ON phieu_chot_ca
WHEN NEW.trang_thai <> OLD.trang_thai
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-07: chuyển trạng thái phiếu chốt ca không hợp lệ')
     WHERE NOT ((OLD.trang_thai = 'Chờ nhận' AND NEW.trang_thai IN ('Đã nhận', 'Trả lại'))
             OR (OLD.trang_thai = 'Trả lại' AND NEW.trang_thai = 'Chờ nhận'));
    SELECT RAISE(ABORT, 'QT-HD-07: trả lại phiếu chốt ca phải do quản lý ca hoặc chủ quán, ghi lý do và giờ mới')
     WHERE NEW.trang_thai = 'Trả lại'
       AND (NEW.thoi_diem_tra_lai IS OLD.thoi_diem_tra_lai
            OR NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_tra_lai_id
                            AND vai_tro IN ('QUAN_LY_CA', 'CHU_QUAN')));
END;

CREATE TRIGGER trg_dong_chot_ca_khoa_them BEFORE INSERT ON dong_chot_ca
WHEN (SELECT trang_thai FROM phieu_chot_ca WHERE id = NEW.phieu_chot_ca_id) = 'Đã nhận'
BEGIN SELECT RAISE(ABORT, 'QT-HD-07: phiếu chốt ca đã nhận, không thêm dòng'); END;

CREATE TRIGGER trg_dong_chot_ca_khoa_sua BEFORE UPDATE ON dong_chot_ca
WHEN (SELECT trang_thai FROM phieu_chot_ca WHERE id = OLD.phieu_chot_ca_id) = 'Đã nhận'
  OR (SELECT trang_thai FROM phieu_chot_ca WHERE id = NEW.phieu_chot_ca_id) = 'Đã nhận'
BEGIN SELECT RAISE(ABORT, 'QT-HD-07: dòng chốt ca của phiếu đã nhận không sửa'); END;

-- Hủy món đã xử lý không sửa; giá trị hao hụt ghi một lần (QT-BG-04)
CREATE TRIGGER trg_huy_mon_khoa BEFORE UPDATE OF dong_order_id, so_luong, giai_doan, ly_do, nguoi_de_nghi_id,
    thoi_diem_de_nghi, trang_thai, nguoi_duyet_id, thoi_diem_duyet ON huy_mon
WHEN OLD.trang_thai <> 'Chờ duyệt'
BEGIN SELECT RAISE(ABORT, 'QT-BG-04: hủy món đã có hiệu lực hoặc đã xử lý không sửa'); END;

CREATE TRIGGER trg_huy_mon_hao_hut BEFORE UPDATE OF gia_tri_hao_hut ON huy_mon
WHEN OLD.gia_tri_hao_hut IS NOT NULL AND NEW.gia_tri_hao_hut IS NOT OLD.gia_tri_hao_hut
BEGIN SELECT RAISE(ABORT, 'QT-BG-04: giá trị hao hụt đã ghi không sửa'); END;

-- Giờ do máy chấm công ghi không sửa; quên chấm thì bổ sung ở gio_vao, gio_ra (QT-NV-03)
CREATE TRIGGER trg_cham_cong_may BEFORE UPDATE OF gio_vao_he_thong, gio_ra_he_thong ON cham_cong
WHEN (OLD.gio_vao_he_thong IS NOT NULL AND NEW.gio_vao_he_thong IS NOT OLD.gio_vao_he_thong)
  OR (OLD.gio_ra_he_thong IS NOT NULL AND NEW.gio_ra_he_thong IS NOT OLD.gio_ra_he_thong)
BEGIN SELECT RAISE(ABORT, 'QT-NV-03: giờ máy chấm công đã ghi không sửa; bổ sung qua gio_vao, gio_ra có lý do'); END;

-- Định mức đã duyệt không sửa; chỉ được ghi hieu_luc_den một lần để thay bằng định mức mới (QT-TD-02)
CREATE TRIGGER trg_dinh_muc_khoa BEFORE UPDATE OF mon_id, nguyen_lieu_id, luong_dung, hieu_luc_tu, nguoi_lap_id,
    trang_thai, nguoi_duyet_id, thoi_diem_duyet, ly_do_tu_choi ON dinh_muc
WHEN OLD.trang_thai IN ('Đã duyệt', 'Từ chối')
BEGIN SELECT RAISE(ABORT, 'QT-TD-02: định mức đã duyệt hoặc đã từ chối không sửa; lập định mức mới và ghi hieu_luc_den cho bản cũ'); END;

CREATE TRIGGER trg_dinh_muc_het_hieu_luc BEFORE UPDATE OF hieu_luc_den ON dinh_muc
WHEN OLD.trang_thai = 'Đã duyệt' AND OLD.hieu_luc_den IS NOT NULL AND NEW.hieu_luc_den IS NOT OLD.hieu_luc_den
BEGIN SELECT RAISE(ABORT, 'QT-TD-02: định mức đã hết hiệu lực không sửa'); END;

-- Vòng đời định mức (F1.3.4, KT-67): lập ở Nháp hoặc gửi thẳng Chờ duyệt; Nháp ↔ Chờ duyệt (gửi, rút lại);
-- Chờ duyệt → Đã duyệt hoặc Từ chối, do chủ quán. Đang chờ duyệt thì không sửa nội dung, rút lại để sửa.
CREATE TRIGGER trg_dinh_muc_trang_thai_them BEFORE INSERT ON dinh_muc
WHEN NEW.trang_thai NOT IN ('Nháp', 'Chờ duyệt')
 AND NOT (NEW.trang_thai = 'Đã duyệt'
          AND EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_duyet_id AND vai_tro = 'CHU_QUAN'))
BEGIN SELECT RAISE(ABORT, 'QT-TD-02: định mức lập ở Nháp hoặc Chờ duyệt (chủ quán tự lập thì được duyệt ngay)'); END;

CREATE TRIGGER trg_dinh_muc_trang_thai BEFORE UPDATE OF trang_thai, mon_id, nguyen_lieu_id, luong_dung, hieu_luc_tu ON dinh_muc
BEGIN
    SELECT RAISE(ABORT, 'QT-TD-02: chuyển trạng thái định mức không hợp lệ')
     WHERE NEW.trang_thai <> OLD.trang_thai
       AND NOT ((OLD.trang_thai = 'Nháp' AND NEW.trang_thai = 'Chờ duyệt')
             OR (OLD.trang_thai = 'Chờ duyệt' AND NEW.trang_thai IN ('Nháp', 'Đã duyệt', 'Từ chối')));
    SELECT RAISE(ABORT, 'QT-TD-02: định mức đang chờ duyệt không sửa; rút lại về Nháp để sửa')
     WHERE OLD.trang_thai = 'Chờ duyệt' AND NEW.trang_thai = 'Chờ duyệt'
       AND (NEW.mon_id <> OLD.mon_id OR NEW.nguyen_lieu_id <> OLD.nguyen_lieu_id
            OR NEW.luong_dung <> OLD.luong_dung OR NEW.hieu_luc_tu <> OLD.hieu_luc_tu);
    SELECT RAISE(ABORT, 'QT-TD-02: chỉ chủ quán duyệt hoặc từ chối định mức')
     WHERE NEW.trang_thai IN ('Đã duyệt', 'Từ chối')
       AND NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_duyet_id AND vai_tro = 'CHU_QUAN');
END;

-- Phương thức thanh toán của báo cáo ngày đã chốt không thêm, sửa, xóa (QT-BC-04)
CREATE TRIGGER trg_bao_cao_pttt_them BEFORE INSERT ON bao_cao_ngay_pttt
WHEN (SELECT trang_thai FROM bao_cao_ngay WHERE ngay_kd = NEW.ngay_kd) = 'Đã chốt'
BEGIN SELECT RAISE(ABORT, 'QT-BC-04: báo cáo ngày đã chốt; ghi phát sinh vào ghi_chu_bao_cao'); END;

CREATE TRIGGER trg_bao_cao_pttt_sua BEFORE UPDATE ON bao_cao_ngay_pttt
WHEN (SELECT trang_thai FROM bao_cao_ngay WHERE ngay_kd = OLD.ngay_kd) = 'Đã chốt'
  OR (SELECT trang_thai FROM bao_cao_ngay WHERE ngay_kd = NEW.ngay_kd) = 'Đã chốt'
BEGIN SELECT RAISE(ABORT, 'QT-BC-04: báo cáo ngày đã chốt không sửa'); END;

-- Phiếu thu cọc: nội dung không sửa; chỉ chuyển từ Đang giữ sang một trạng thái cuối, đúng chứng từ (QT-HD-09, 11)
CREATE TRIGGER trg_thu_coc_khoa BEFORE UPDATE ON phieu_thu_coc
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-09: phiếu thu cọc đã xử lý không sửa')
     WHERE OLD.trang_thai <> 'Đang giữ';
    SELECT RAISE(ABORT, 'QT-HD-09: số tiền, phương thức, thời điểm, ca của phiếu thu cọc không sửa')
     WHERE NEW.so_phieu <> OLD.so_phieu OR NEW.yeu_cau_decor_id <> OLD.yeu_cau_decor_id OR NEW.so_tien <> OLD.so_tien
        OR NEW.phuong_thuc_tt_id <> OLD.phuong_thuc_tt_id OR NEW.ma_giao_dich IS NOT OLD.ma_giao_dich
        OR NEW.thoi_diem <> OLD.thoi_diem OR NEW.ngay_kd <> OLD.ngay_kd OR NEW.thu_ngan_id <> OLD.thu_ngan_id
        OR NEW.phan_ca_id <> OLD.phan_ca_id;
    SELECT RAISE(ABORT, 'QT-HD-09: chỉ trừ cọc vào hóa đơn đã thanh toán của chính yêu cầu decor')
     WHERE NEW.trang_thai = 'Đã trừ vào hóa đơn'
       AND NOT EXISTS (SELECT 1 FROM hoa_don WHERE id = NEW.hoa_don_id AND trang_thai = 'Đã thanh toán'
                        AND yeu_cau_decor_id = NEW.yeu_cau_decor_id);
    SELECT RAISE(ABORT, 'QT-HD-11: chỉ chuyển Đã hoàn khi phiếu hoàn cọc đã chi')
     WHERE NEW.trang_thai = 'Đã hoàn'
       AND NOT EXISTS (SELECT 1 FROM phieu_hoan_coc WHERE phieu_thu_coc_id = NEW.id AND trang_thai = 'Đã chi');
END;

-- Phiếu hoàn cọc: Chờ duyệt → Đã duyệt hoặc Từ chối; Đã duyệt → Đã chi; nội dung không sửa sau khi duyệt (QT-HD-11)
CREATE TRIGGER trg_hoan_coc_khoa BEFORE UPDATE ON phieu_hoan_coc
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-11: phiếu hoàn cọc đã từ chối hoặc đã chi không sửa')
     WHERE OLD.trang_thai IN ('Từ chối', 'Đã chi');
    SELECT RAISE(ABORT, 'QT-HD-11: phiếu hoàn cọc phải duyệt trước khi chi')
     WHERE OLD.trang_thai = 'Chờ duyệt' AND NEW.trang_thai = 'Đã chi';
    SELECT RAISE(ABORT, 'QT-HD-11: phiếu hoàn cọc đã duyệt chỉ chuyển Đã chi, không sửa nội dung')
     WHERE OLD.trang_thai = 'Đã duyệt'
       AND (NEW.trang_thai NOT IN ('Đã duyệt', 'Đã chi')
            OR NEW.so_phieu <> OLD.so_phieu OR NEW.phieu_thu_coc_id <> OLD.phieu_thu_coc_id
            OR NEW.thoi_diem_khach_huy <> OLD.thoi_diem_khach_huy OR NEW.so_tien <> OLD.so_tien
            OR NEW.han_hoan <> OLD.han_hoan OR NEW.nguoi_lap_id <> OLD.nguoi_lap_id
            OR NEW.nguoi_duyet_id IS NOT OLD.nguoi_duyet_id OR NEW.thoi_diem_duyet IS NOT OLD.thoi_diem_duyet);
END;

-- Dòng kiểm kê đã duyệt không sửa (QT-KH-04)
CREATE TRIGGER trg_dong_kiem_ke_khoa BEFORE UPDATE ON dong_kiem_ke WHEN OLD.trang_thai = 'Đã duyệt'
BEGIN SELECT RAISE(ABORT, 'QT-KH-04: dòng kiểm kê đã duyệt không sửa; lệch tiếp thì lập kiểm kê mới'); END;

-- Từ chối, đếm lại (F1.4.10, KT-69): Chờ duyệt → Đếm lại do người có quyền duyệt dòng đó, kèm lý do;
-- Đếm lại → Chờ duyệt khi người đếm ghi số đếm lại. Không chuyển thẳng Đếm lại → Đã duyệt.
CREATE TRIGGER trg_dong_kiem_ke_dem_lai BEFORE UPDATE OF trang_thai ON dong_kiem_ke
WHEN NEW.trang_thai IS NOT OLD.trang_thai
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-04: chuyển trạng thái dòng kiểm kê không hợp lệ')
     WHERE NOT ((OLD.trang_thai = 'Chờ duyệt' AND NEW.trang_thai IN ('Đã duyệt', 'Đếm lại'))
             OR (OLD.trang_thai = 'Đếm lại' AND NEW.trang_thai = 'Chờ duyệt'));
    SELECT RAISE(ABORT, 'QT-KH-04: trả về đếm lại phải do quản lý ca hoặc chủ quán, khác người đếm')
     WHERE NEW.trang_thai = 'Đếm lại'
       AND NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_duyet_id
                        AND vai_tro IN ('QUAN_LY_CA', 'CHU_QUAN'));
    SELECT RAISE(ABORT, 'QT-KH-04: đếm lại xong thì ghi giờ đếm mới')
     WHERE OLD.trang_thai = 'Đếm lại' AND NEW.thoi_diem_dem <= OLD.thoi_diem_dem;
END;

-- Đề nghị giảm giá đã xử lý không sửa (QT-HD-02)
CREATE TRIGGER trg_giam_gia_khoa BEFORE UPDATE ON de_nghi_giam_gia WHEN OLD.trang_thai <> 'Chờ duyệt'
BEGIN SELECT RAISE(ABORT, 'QT-HD-02: đề nghị giảm giá đã duyệt, từ chối hoặc hủy không sửa'); END;

-- Phiếu đổi ca (QT-NV-05, F1.6.5, KT-69, 70):
--   Nháp → Chờ người nhận (gửi) → Chờ duyệt (người nhận đồng ý, ghi thoi_diem_dong_y) → Đã duyệt | Từ chối;
--   Chờ người nhận → Từ chối khi người nhận không đồng ý; người xin rút lại khi chưa duyệt → Đã rút.
-- Phiếu đã duyệt, từ chối, rút không sửa.
CREATE TRIGGER trg_doi_ca_khoa BEFORE UPDATE ON phieu_doi_ca WHEN OLD.trang_thai IN ('Đã duyệt', 'Từ chối', 'Đã rút')
BEGIN SELECT RAISE(ABORT, 'QT-NV-05: phiếu đổi ca đã xử lý không sửa'); END;

CREATE TRIGGER trg_doi_ca_trang_thai BEFORE UPDATE OF trang_thai ON phieu_doi_ca
WHEN NEW.trang_thai <> OLD.trang_thai
BEGIN
    SELECT RAISE(ABORT, 'QT-NV-05: chuyển trạng thái phiếu đổi ca không hợp lệ')
     WHERE NOT ((OLD.trang_thai = 'Nháp' AND NEW.trang_thai IN ('Chờ người nhận', 'Đã rút'))
             OR (OLD.trang_thai = 'Chờ người nhận' AND NEW.trang_thai IN ('Chờ duyệt', 'Từ chối', 'Đã rút'))
             OR (OLD.trang_thai = 'Chờ duyệt' AND NEW.trang_thai IN ('Đã duyệt', 'Từ chối', 'Đã rút')));
    SELECT RAISE(ABORT, 'QT-NV-05: duyệt hoặc từ chối phiếu đổi ca do quản lý ca hoặc chủ quán')
     WHERE OLD.trang_thai = 'Chờ duyệt' AND NEW.trang_thai IN ('Đã duyệt', 'Từ chối')
       AND NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_duyet_id
                        AND vai_tro IN ('QUAN_LY_CA', 'CHU_QUAN'));
END;

CREATE TRIGGER trg_doi_ca_them BEFORE INSERT ON phieu_doi_ca
WHEN NEW.trang_thai NOT IN ('Nháp', 'Chờ người nhận')
BEGIN SELECT RAISE(ABORT, 'QT-NV-05: phiếu đổi ca lập ở Nháp hoặc gửi thẳng cho người nhận'); END;

-- Phiếu xuất (QT-KH-10, 11, 12, KT-68, 69): đã xác nhận hoặc đã hủy thì không sửa. Dòng xuất chỉ ghi khi
-- phiếu còn Nháp hoặc Chờ xác nhận và chưa ghi sổ cái.
CREATE TRIGGER trg_phieu_xuat_khoa BEFORE UPDATE ON phieu_xuat WHEN OLD.trang_thai IN ('Đã xác nhận', 'Đã hủy')
BEGIN SELECT RAISE(ABORT, 'QT-KH-01: phiếu xuất đã xác nhận hoặc đã hủy không sửa; lập phiếu điều chỉnh'); END;

CREATE TRIGGER trg_phieu_xuat_trang_thai BEFORE UPDATE OF trang_thai ON phieu_xuat
WHEN NEW.trang_thai <> OLD.trang_thai AND OLD.trang_thai IN ('Nháp', 'Chờ xác nhận')
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-01: chuyển trạng thái phiếu xuất không hợp lệ')
     WHERE NOT ((OLD.trang_thai = 'Nháp' AND NEW.trang_thai IN ('Chờ xác nhận', 'Đã hủy'))
             OR (OLD.trang_thai = 'Chờ xác nhận' AND NEW.trang_thai IN ('Nháp', 'Đã xác nhận', 'Đã hủy')));
    SELECT RAISE(ABORT, 'QT-KH-01: gửi phiếu xuất chưa có dòng nào')
     WHERE NEW.trang_thai = 'Chờ xác nhận' AND NOT EXISTS (SELECT 1 FROM dong_xuat WHERE phieu_xuat_id = NEW.id);
    -- Trả lại thủ kho sửa: quản lý ca ghi lý do mới; rút lại sửa: người lập không ghi lý do trả lại mới
    SELECT RAISE(ABORT, 'QT-KH-01: trả lại phiếu xuất phải do quản lý ca hoặc chủ quán, ghi lý do và giờ mới')
     WHERE OLD.trang_thai = 'Chờ xác nhận' AND NEW.trang_thai = 'Nháp'
       AND NEW.thoi_diem_tra_lai IS NOT OLD.thoi_diem_tra_lai
       AND NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_tra_lai_id
                        AND vai_tro IN ('QUAN_LY_CA', 'CHU_QUAN'));
    SELECT RAISE(ABORT, 'QT-KH-01: chỉ ghi lý do trả lại khi trả phiếu về Nháp')
     WHERE NEW.thoi_diem_tra_lai IS NOT OLD.thoi_diem_tra_lai
       AND NOT (OLD.trang_thai = 'Chờ xác nhận' AND NEW.trang_thai = 'Nháp');
END;

CREATE TRIGGER trg_dong_xuat_khoa_them BEFORE INSERT ON dong_xuat
WHEN (SELECT trang_thai FROM phieu_xuat WHERE id = NEW.phieu_xuat_id) NOT IN ('Nháp', 'Chờ xác nhận')
BEGIN SELECT RAISE(ABORT, 'QT-KH-01: chỉ thêm dòng vào phiếu xuất nháp hoặc đang chờ xác nhận'); END;

CREATE TRIGGER trg_dong_xuat_khoa BEFORE UPDATE ON dong_xuat
WHEN (SELECT trang_thai FROM phieu_xuat WHERE id = OLD.phieu_xuat_id) NOT IN ('Nháp', 'Chờ xác nhận')
  OR (SELECT trang_thai FROM phieu_xuat WHERE id = NEW.phieu_xuat_id) NOT IN ('Nháp', 'Chờ xác nhận')
  OR EXISTS (SELECT 1 FROM giao_dich_kho WHERE dong_xuat_id = OLD.id)
BEGIN SELECT RAISE(ABORT, 'QT-KH-01: dòng xuất đã xác nhận hoặc đã ghi sổ không sửa; lập phiếu điều chỉnh'); END;

-- Dòng nhập của phiếu đã nhập kho không sửa số lượng, giá, nguyên liệu; chỉ ghi xác nhận nhận hàng,
-- ghi chú (QT-KH-01, F1.4.15). Phiếu còn Nháp thì sửa được, tổng phiếu tính lại.
CREATE TRIGGER trg_dong_nhap_khoa BEFORE UPDATE OF phieu_nhap_id, nguyen_lieu_id, dvt_nhap, so_luong_giao,
    so_luong_tra_lai, he_so_quy_doi, don_gia ON dong_nhap
WHEN (SELECT trang_thai FROM phieu_nhap WHERE id = OLD.phieu_nhap_id) <> 'Nháp'
  OR (SELECT trang_thai FROM phieu_nhap WHERE id = NEW.phieu_nhap_id) <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'QT-KH-01: dòng nhập đã ghi sổ không sửa; lập phiếu điều chỉnh (F1.4.15)'); END;

CREATE TRIGGER trg_dong_nhap_khoa_them BEFORE INSERT ON dong_nhap
WHEN (SELECT trang_thai FROM phieu_nhap WHERE id = NEW.phieu_nhap_id) <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'QT-KH-01: phiếu nhập đã nhập kho không thêm dòng; lập phiếu nhập mới'); END;

-- Phiếu nhập (F1.4.4, KT-68): lập ở Nháp, Nháp → Đã nhập kho, có ít nhất một dòng
CREATE TRIGGER trg_phieu_nhap_them BEFORE INSERT ON phieu_nhap WHEN NEW.trang_thai <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'QT-KH-01: phiếu nhập lập ở Nháp; ghi dòng rồi mới nhập kho'); END;

CREATE TRIGGER trg_phieu_nhap_trang_thai BEFORE UPDATE OF trang_thai ON phieu_nhap
WHEN NEW.trang_thai <> OLD.trang_thai
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-01: phiếu nhập đã nhập kho không quay về Nháp; lập phiếu điều chỉnh')
     WHERE OLD.trang_thai = 'Đã nhập kho';
    SELECT RAISE(ABORT, 'QT-KH-01: nhập kho phiếu chưa có dòng nào')
     WHERE NOT EXISTS (SELECT 1 FROM dong_nhap WHERE phieu_nhap_id = NEW.id);
END;

-- Sổ cái chỉ nhận giao dịch của dòng thuộc phiếu nhập Đã nhập kho, phiếu điều chỉnh Đã ghi sổ (KT-68)
CREATE TRIGGER trg_gdk_chung_tu_ghi_so BEFORE INSERT ON giao_dich_kho
WHEN NEW.dong_nhap_id IS NOT NULL OR NEW.dong_dieu_chinh_id IS NOT NULL
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-01: phiếu nhập còn Nháp, chưa ghi sổ')
     WHERE NEW.dong_nhap_id IS NOT NULL
       AND (SELECT p.trang_thai FROM dong_nhap d JOIN phieu_nhap p ON p.id = d.phieu_nhap_id
             WHERE d.id = NEW.dong_nhap_id) <> 'Đã nhập kho';
    SELECT RAISE(ABORT, 'QT-KH-01: phiếu điều chỉnh còn Nháp, chưa ghi sổ')
     WHERE NEW.dong_dieu_chinh_id IS NOT NULL
       AND (SELECT p.trang_thai FROM dong_dieu_chinh d JOIN phieu_dieu_chinh p ON p.id = d.phieu_dieu_chinh_id
             WHERE d.id = NEW.dong_dieu_chinh_id) <> 'Đã ghi sổ';
END;

CREATE TRIGGER trg_dong_nhap_tong_sua AFTER UPDATE OF phieu_nhap_id, so_luong_giao, so_luong_tra_lai, don_gia ON dong_nhap
BEGIN
    UPDATE phieu_nhap SET tong_tien = (SELECT coalesce(sum(thanh_tien), 0) FROM v_dong_nhap
                                        WHERE phieu_nhap_id = phieu_nhap.id)
     WHERE id IN (OLD.phieu_nhap_id, NEW.phieu_nhap_id);
END;

CREATE TRIGGER trg_phieu_nhap_khoa BEFORE UPDATE OF so_phieu, ngay_kd, thoi_diem, nha_cung_cap_id, nguoi_lap_id,
    phieu_de_nghi_nhap_id, so_phieu_giao ON phieu_nhap
WHEN OLD.trang_thai = 'Đã nhập kho'
BEGIN SELECT RAISE(ABORT, 'QT-KH-01: phiếu nhập đã ghi sổ không sửa; lập phiếu điều chỉnh (F1.4.15)'); END;

-- Phiếu, dòng điều chỉnh đã ghi sổ cái không sửa (QT-KH-01, KT-68)
CREATE TRIGGER trg_phieu_dieu_chinh_khoa BEFORE UPDATE ON phieu_dieu_chinh
WHEN OLD.trang_thai = 'Đã ghi sổ'
BEGIN SELECT RAISE(ABORT, 'QT-KH-01: phiếu điều chỉnh đã ghi sổ không sửa; lập phiếu điều chỉnh mới'); END;

CREATE TRIGGER trg_phieu_dieu_chinh_ghi_so BEFORE UPDATE OF trang_thai ON phieu_dieu_chinh
WHEN NEW.trang_thai = 'Đã ghi sổ' AND OLD.trang_thai = 'Nháp'
 AND NOT EXISTS (SELECT 1 FROM dong_dieu_chinh WHERE phieu_dieu_chinh_id = NEW.id)
BEGIN SELECT RAISE(ABORT, 'QT-KH-01: ghi sổ phiếu điều chỉnh chưa có dòng nào'); END;

CREATE TRIGGER trg_phieu_dieu_chinh_trang_thai_them BEFORE INSERT ON phieu_dieu_chinh WHEN NEW.trang_thai <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'QT-KH-01: phiếu điều chỉnh lập ở Nháp; ghi dòng rồi mới ghi sổ'); END;

CREATE TRIGGER trg_dong_dieu_chinh_khoa_them BEFORE INSERT ON dong_dieu_chinh
WHEN (SELECT trang_thai FROM phieu_dieu_chinh WHERE id = NEW.phieu_dieu_chinh_id) <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'QT-KH-01: phiếu điều chỉnh đã ghi sổ không thêm dòng'); END;

CREATE TRIGGER trg_dong_dieu_chinh_khoa BEFORE UPDATE ON dong_dieu_chinh
WHEN (SELECT trang_thai FROM phieu_dieu_chinh WHERE id = OLD.phieu_dieu_chinh_id) <> 'Nháp'
  OR (SELECT trang_thai FROM phieu_dieu_chinh WHERE id = NEW.phieu_dieu_chinh_id) <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'QT-KH-01: dòng điều chỉnh đã ghi sổ không sửa; lập phiếu điều chỉnh mới'); END;

-- Nhật ký, lịch sử chỉ thêm (NFR-03). Riêng nhat_ky_het_ton được ghi giờ có lại một lần.
CREATE TRIGGER trg_lich_su_hang_khong_sua BEFORE UPDATE ON lich_su_hang
BEGIN SELECT RAISE(ABORT, 'NFR-03: lịch sử hạng chỉ được thêm'); END;
CREATE TRIGGER trg_nktt_mon_khong_sua BEFORE UPDATE ON nhat_ky_trang_thai_mon
BEGIN SELECT RAISE(ABORT, 'NFR-03: nhật ký trạng thái món chỉ được thêm'); END;
CREATE TRIGGER trg_lsbo_khong_sua BEFORE UPDATE ON lich_su_ban_order
BEGIN SELECT RAISE(ABORT, 'NFR-03: lịch sử bàn chỉ được thêm'); END;
CREATE TRIGGER trg_lsdd_khong_sua BEFORE UPDATE ON lich_su_doi_decor
BEGIN SELECT RAISE(ABORT, 'NFR-03: lịch sử đổi decor chỉ được thêm'); END;
CREATE TRIGGER trg_tra_lai_khong_sua BEFORE UPDATE ON tra_lai_do_uong
BEGIN SELECT RAISE(ABORT, 'NFR-03: nhật ký trả đồ uống chỉ được thêm'); END;
CREATE TRIGGER trg_nkgbc_khong_sua BEFORE UPDATE ON nhat_ky_goi_bi_chan
BEGIN SELECT RAISE(ABORT, 'NFR-03: nhật ký gọi bị chặn chỉ được thêm'); END;
CREATE TRIGGER trg_ds_ban_chay_khong_sua BEFORE UPDATE ON ds_ban_chay
BEGIN SELECT RAISE(ABORT, 'QT-BC-06: danh sách bán chạy đã lập không sửa'); END;
CREATE TRIGGER trg_dong_ds_ban_chay_khong_sua BEFORE UPDATE ON dong_ds_ban_chay
BEGIN SELECT RAISE(ABORT, 'QT-BC-06: danh sách bán chạy đã lập không sửa'); END;
CREATE TRIGGER trg_nkht_khong_sua BEFORE UPDATE OF nguyen_lieu_id, ngay_kd, thoi_diem_het, thoi_diem_co_lai ON nhat_ky_het_ton
WHEN NEW.nguyen_lieu_id <> OLD.nguyen_lieu_id OR NEW.ngay_kd <> OLD.ngay_kd OR NEW.thoi_diem_het <> OLD.thoi_diem_het
  OR (OLD.thoi_diem_co_lai IS NOT NULL AND NEW.thoi_diem_co_lai IS NOT OLD.thoi_diem_co_lai)
BEGIN SELECT RAISE(ABORT, 'NFR-03: nhật ký hết tồn chỉ được ghi giờ có lại một lần'); END;

-- =====================================================================
-- TRIGGER: GIÁ BÁN ĐÃ BAN HÀNH KHÔNG SỬA (QT-TD-01)
-- =====================================================================

CREATE TRIGGER trg_gia_ban_khoa_them BEFORE INSERT ON gia_ban
WHEN (SELECT trang_thai FROM phieu_ban_hanh_gia WHERE id = NEW.phieu_ban_hanh_gia_id) = 'Đã ban hành'
BEGIN SELECT RAISE(ABORT, 'QT-TD-01: phiếu giá đã ban hành không thêm dòng; lập phiếu mới'); END;

CREATE TRIGGER trg_gia_ban_khoa_sua BEFORE UPDATE ON gia_ban
WHEN (SELECT trang_thai FROM phieu_ban_hanh_gia WHERE id = OLD.phieu_ban_hanh_gia_id) = 'Đã ban hành'
  OR (SELECT trang_thai FROM phieu_ban_hanh_gia WHERE id = NEW.phieu_ban_hanh_gia_id) = 'Đã ban hành'
BEGIN SELECT RAISE(ABORT, 'QT-TD-01: giá trong phiếu đã ban hành không sửa; ban hành phiếu mới'); END;

CREATE TRIGGER trg_ban_hanh_gia_khoa BEFORE UPDATE OF so_phieu, hieu_luc_tu ON phieu_ban_hanh_gia
WHEN OLD.trang_thai = 'Đã ban hành'
BEGIN SELECT RAISE(ABORT, 'QT-TD-01: phiếu giá đã ban hành không sửa số phiếu, ngày hiệu lực'); END;

-- =====================================================================
-- TRIGGER: RÀNG BUỘC LIÊN BẢNG KHI SỬA (bản UPDATE của các trigger chỉ kiểm INSERT ở trên)
-- =====================================================================

CREATE TRIGGER trg_lo_hang_chi_hsd_sua BEFORE UPDATE OF nguyen_lieu_id, dong_nhap_id ON lo_hang
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-07: chỉ hàng có hạn sử dụng mới quản lý theo lô')
     WHERE (SELECT loai FROM nguyen_lieu WHERE id = NEW.nguyen_lieu_id) <> 'Có hạn sử dụng';
    SELECT RAISE(ABORT, 'QT-KH-07: lô phải cùng nguyên liệu với dòng nhập tạo ra lô')
     WHERE NEW.dong_nhap_id IS NOT NULL
       AND (SELECT nguyen_lieu_id FROM dong_nhap WHERE id = NEW.dong_nhap_id) <> NEW.nguyen_lieu_id;
    SELECT RAISE(ABORT, 'QT-KH-07: lô đã ghi sổ không đổi dòng nhập tạo ra lô')
     WHERE NEW.dong_nhap_id IS NOT OLD.dong_nhap_id
       AND EXISTS (SELECT 1 FROM giao_dich_kho WHERE nguyen_lieu_id = OLD.nguyen_lieu_id AND ma_lo = OLD.ma_lo);
END;

CREATE TRIGGER trg_dinh_muc_khong_vat_tu_sua BEFORE UPDATE OF nguyen_lieu_id ON dinh_muc
WHEN (SELECT loai FROM nguyen_lieu WHERE id = NEW.nguyen_lieu_id) = 'Vật tư'
BEGIN SELECT RAISE(ABORT, 'QT-KH-07: vật tư không có định mức món'); END;

CREATE TRIGGER trg_vat_tu_goi_la_vat_tu_sua BEFORE UPDATE OF nguyen_lieu_id ON vat_tu_goi
WHEN (SELECT loai FROM nguyen_lieu WHERE id = NEW.nguyen_lieu_id) <> 'Vật tư'
BEGIN SELECT RAISE(ABORT, 'QT-KH-12: danh mục vật tư của gói decor chỉ gồm nguyên liệu loại Vật tư'); END;

CREATE TRIGGER trg_phu_kien_la_vat_tu_sua BEFORE UPDATE OF nguyen_lieu_id ON phu_kien_decor
WHEN NEW.nguyen_lieu_id IS NOT NULL
 AND (SELECT loai FROM nguyen_lieu WHERE id = NEW.nguyen_lieu_id) <> 'Vật tư'
BEGIN SELECT RAISE(ABORT, 'QT-KH-12: vật tư kèm phụ kiện decor phải là nguyên liệu loại Vật tư'); END;

-- Loại nguyên liệu quyết định lô, định mức, vật tư; đã dùng thì không đổi loại (QT-KH-07)
CREATE TRIGGER trg_nguyen_lieu_doi_loai BEFORE UPDATE OF loai ON nguyen_lieu
WHEN NEW.loai <> OLD.loai
 AND (EXISTS (SELECT 1 FROM giao_dich_kho WHERE nguyen_lieu_id = OLD.id)
      OR EXISTS (SELECT 1 FROM lo_hang WHERE nguyen_lieu_id = OLD.id)
      OR EXISTS (SELECT 1 FROM dinh_muc WHERE nguyen_lieu_id = OLD.id)
      OR EXISTS (SELECT 1 FROM vat_tu_goi WHERE nguyen_lieu_id = OLD.id)
      OR EXISTS (SELECT 1 FROM phu_kien_decor WHERE nguyen_lieu_id = OLD.id))
BEGIN SELECT RAISE(ABORT, 'QT-KH-07: nguyên liệu đã có giao dịch, lô, định mức hoặc danh mục vật tư, không đổi loại'); END;

CREATE TRIGGER trg_dong_xuat_lo_sua BEFORE UPDATE OF nguyen_lieu_id, ma_lo ON dong_xuat
WHEN ((SELECT loai FROM nguyen_lieu WHERE id = NEW.nguyen_lieu_id) = 'Có hạn sử dụng') <> (NEW.ma_lo IS NOT NULL)
BEGIN SELECT RAISE(ABORT, 'QT-KH-08: dòng xuất hàng có hạn sử dụng phải ghi lô; hàng khác không có lô'); END;

CREATE TRIGGER trg_ctgg_nhom_mon_sua BEFORE UPDATE OF chuong_trinh_giam_gia_id ON ctgg_nhom_mon
WHEN (SELECT pham_vi FROM chuong_trinh_giam_gia WHERE id = NEW.chuong_trinh_giam_gia_id) <> 'Theo nhóm món'
BEGIN SELECT RAISE(ABORT, 'F1.5.10: chương trình không có phạm vi theo nhóm món'); END;

CREATE TRIGGER trg_ctgg_mon_sua BEFORE UPDATE OF chuong_trinh_giam_gia_id ON ctgg_mon
WHEN (SELECT pham_vi FROM chuong_trinh_giam_gia WHERE id = NEW.chuong_trinh_giam_gia_id) <> 'Theo món'
BEGIN SELECT RAISE(ABORT, 'F1.5.10: chương trình không có phạm vi theo món'); END;

CREATE TRIGGER trg_nguong_hang_sua BEFORE UPDATE OF chinh_sach_diem_id, hang_thanh_vien_id, chi_tieu_toi_thieu,
    mau_voucher_len_hang_id ON nguong_hang
BEGIN
    SELECT RAISE(ABORT, 'QT-KQ-04: hạng thấp nhất có ngưỡng chi tiêu 0')
     WHERE (SELECT thu_tu FROM hang_thanh_vien WHERE id = NEW.hang_thanh_vien_id) = (SELECT min(thu_tu) FROM hang_thanh_vien)
       AND NEW.chi_tieu_toi_thieu <> 0;
    SELECT RAISE(ABORT, 'QT-KQ-04: hạng cao hơn phải có ngưỡng chi tiêu cao hơn')
     WHERE EXISTS (SELECT 1 FROM nguong_hang n
                     JOIN hang_thanh_vien h ON h.id = n.hang_thanh_vien_id
                    WHERE n.chinh_sach_diem_id = NEW.chinh_sach_diem_id
                      AND NOT (n.chinh_sach_diem_id = OLD.chinh_sach_diem_id AND n.hang_thanh_vien_id = OLD.hang_thanh_vien_id)
                      AND ((h.thu_tu < (SELECT thu_tu FROM hang_thanh_vien WHERE id = NEW.hang_thanh_vien_id)
                            AND n.chi_tieu_toi_thieu >= NEW.chi_tieu_toi_thieu)
                        OR (h.thu_tu > (SELECT thu_tu FROM hang_thanh_vien WHERE id = NEW.hang_thanh_vien_id)
                            AND n.chi_tieu_toi_thieu <= NEW.chi_tieu_toi_thieu)));
    SELECT RAISE(ABORT, 'QT-KQ-05: voucher lên hạng phải là mẫu có nguồn Lên hạng')
     WHERE NEW.mau_voucher_len_hang_id IS NOT NULL
       AND (SELECT nguon FROM mau_voucher WHERE id = NEW.mau_voucher_len_hang_id) <> 'Lên hạng';
END;

CREATE TRIGGER trg_de_xuat_tgc_sua BEFORE UPDATE OF mon_id, phut_hien_tai, nguoi_de_xuat_id ON de_xuat_thoi_gian_chuan
WHEN OLD.trang_thai = 'Chờ duyệt'
BEGIN
    SELECT RAISE(ABORT, 'F1.3.2: chỉ bếp trưởng được đề xuất thời gian chuẩn')
     WHERE NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_de_xuat_id
                        AND vai_tro = 'BEP_BAR' AND quyen_bep_truong = 1);
    SELECT RAISE(ABORT, 'F1.3.2: món đã ngừng kinh doanh')
     WHERE (SELECT trang_thai FROM mon WHERE id = NEW.mon_id) = 'Ngừng kinh doanh';
    SELECT RAISE(ABORT, 'F1.3.2: thời gian hiện tại không khớp với món')
     WHERE (SELECT thoi_gian_chuan_phut FROM mon WHERE id = NEW.mon_id) <> NEW.phut_hien_tai;
END;

-- Thời gian chuẩn của món chỉ đổi qua đề xuất được chủ quán duyệt (F1.3.2, QT-BG-09)
CREATE TRIGGER trg_mon_thoi_gian_chuan BEFORE UPDATE OF thoi_gian_chuan_phut ON mon
WHEN NEW.thoi_gian_chuan_phut <> OLD.thoi_gian_chuan_phut
 AND NOT EXISTS (SELECT 1 FROM de_xuat_thoi_gian_chuan WHERE mon_id = NEW.id AND trang_thai = 'Đã duyệt'
                  AND phut_hien_tai = OLD.thoi_gian_chuan_phut AND phut_de_xuat = NEW.thoi_gian_chuan_phut
                  AND thoi_diem_duyet = NEW.sua_luc)
BEGIN SELECT RAISE(ABORT, 'F1.3.2: thời gian chuẩn chỉ đổi qua đề xuất của bếp trưởng được chủ quán duyệt'); END;

CREATE TRIGGER trg_phieu_dieu_chinh_sua BEFORE UPDATE OF loai, dong_kiem_ke_id, phieu_nhap_id, phieu_xuat_id ON phieu_dieu_chinh
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-01: phiếu đã có dòng, không đổi loại hay chứng từ gốc')
     WHERE EXISTS (SELECT 1 FROM dong_dieu_chinh WHERE phieu_dieu_chinh_id = OLD.id);
    SELECT RAISE(ABORT, 'QT-KH-01: chỉ sửa phiếu trả nhà cung cấp hoặc phiếu hủy đã xác nhận')
     WHERE NEW.phieu_xuat_id IS NOT NULL
       AND NOT EXISTS (SELECT 1 FROM phieu_xuat WHERE id = NEW.phieu_xuat_id
                        AND trang_thai = 'Đã xác nhận' AND loai <> 'Xuất vật tư decor');
END;

CREATE TRIGGER trg_dong_dieu_chinh_sua BEFORE UPDATE OF phieu_dieu_chinh_id, dong_nhap_id, dong_xuat_id, ma_lo, don_gia_sau
    ON dong_dieu_chinh
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-01: dòng điều chỉnh không khớp loại phiếu (dòng nhập, dòng xuất, đơn giá)')
     WHERE CASE (SELECT loai FROM phieu_dieu_chinh WHERE id = NEW.phieu_dieu_chinh_id)
             WHEN 'Kiểm kê'        THEN NEW.dong_nhap_id IS NOT NULL OR NEW.dong_xuat_id IS NOT NULL OR NEW.don_gia_sau IS NOT NULL
             WHEN 'Sửa phiếu nhập' THEN NEW.dong_nhap_id IS NULL
                                     OR (SELECT phieu_nhap_id FROM dong_nhap WHERE id = NEW.dong_nhap_id)
                                        IS NOT (SELECT phieu_nhap_id FROM phieu_dieu_chinh WHERE id = NEW.phieu_dieu_chinh_id)
             WHEN 'Sửa phiếu xuất' THEN NEW.dong_xuat_id IS NULL OR NEW.don_gia_sau IS NOT NULL
                                     OR (SELECT phieu_xuat_id FROM dong_xuat WHERE id = NEW.dong_xuat_id)
                                        IS NOT (SELECT phieu_xuat_id FROM phieu_dieu_chinh WHERE id = NEW.phieu_dieu_chinh_id)
           END;
    SELECT RAISE(ABORT, 'QT-KH-07: lô của dòng điều chỉnh kiểm kê không hợp lệ')
     WHERE (SELECT loai FROM phieu_dieu_chinh WHERE id = NEW.phieu_dieu_chinh_id) = 'Kiểm kê'
       AND (SELECT CASE WHEN kk.ma_lo IS NOT NULL THEN NEW.ma_lo IS NOT NULL
                        WHEN nl.loai = 'Có hạn sử dụng'
                             THEN NOT EXISTS (SELECT 1 FROM lo_hang WHERE nguyen_lieu_id = kk.nguyen_lieu_id AND ma_lo = NEW.ma_lo)
                        ELSE NEW.ma_lo IS NOT NULL END
              FROM phieu_dieu_chinh p
              JOIN dong_kiem_ke kk ON kk.id = p.dong_kiem_ke_id
              JOIN nguyen_lieu nl  ON nl.id = kk.nguyen_lieu_id
             WHERE p.id = NEW.phieu_dieu_chinh_id);
END;

CREATE TRIGGER trg_dong_dang_ky_ca_sua BEFORE UPDATE OF phieu_dang_ky_ca_id, ngay ON dong_dang_ky_ca
WHEN NEW.ngay NOT BETWEEN (SELECT tuan_bat_dau FROM phieu_dang_ky_ca WHERE id = NEW.phieu_dang_ky_ca_id)
                      AND (SELECT date(tuan_bat_dau, '+6 days') FROM phieu_dang_ky_ca WHERE id = NEW.phieu_dang_ky_ca_id)
BEGIN SELECT RAISE(ABORT, 'F1.6.10: ngày đăng ký phải nằm trong tuần của phiếu'); END;

CREATE TRIGGER trg_phan_quyen_sua BEFORE UPDATE OF tai_khoan_id, vai_tro_id, quyen_bep_truong ON phan_quyen
BEGIN
    SELECT RAISE(ABORT, 'QT-NV-07: tài khoản máy không được cấp vai trò; chức năng máy ghi ở tai_khoan.vai_tro_id')
     WHERE (SELECT loai FROM tai_khoan WHERE id = NEW.tai_khoan_id) <> 'Cá nhân';
    SELECT RAISE(ABORT, 'QT-NV-01: quyền bếp trưởng chỉ cấp kèm vai trò Bếp và bar')
     WHERE NEW.quyen_bep_truong = 1 AND (SELECT ma FROM vai_tro WHERE id = NEW.vai_tro_id) <> 'BEP_BAR';
END;

CREATE TRIGGER trg_tai_khoan_may_sua BEFORE UPDATE OF loai, nhan_vien_id, loai_may, vai_tro_id ON tai_khoan
BEGIN
    SELECT RAISE(ABORT, 'QT-NV-07: vai trò của máy không khớp loại máy')
     WHERE NEW.loai = 'Máy' AND NEW.vai_tro_id IS NOT NULL
       AND (SELECT ma FROM vai_tro WHERE id = NEW.vai_tro_id) <> CASE NEW.loai_may
              WHEN 'Thu ngân' THEN 'THU_NGAN' WHEN 'Phục vụ' THEN 'PHUC_VU'
              WHEN 'Bếp' THEN 'BEP_BAR' WHEN 'Quầy bar' THEN 'BEP_BAR' WHEN 'Kho' THEN 'KHO' END;
    SELECT RAISE(ABORT, 'QT-NV-07: tài khoản đã có vai trò, thiết bị hoặc vị trí nhận máy, không đổi loại, chủ, loại máy')
     WHERE (NEW.loai <> OLD.loai OR NEW.nhan_vien_id IS NOT OLD.nhan_vien_id OR NEW.loai_may IS NOT OLD.loai_may)
       AND (EXISTS (SELECT 1 FROM phan_quyen WHERE tai_khoan_id = OLD.id)
            OR EXISTS (SELECT 1 FROM thiet_bi WHERE tai_khoan_id = OLD.id)
            OR EXISTS (SELECT 1 FROM vi_tri_nhan_may WHERE tai_khoan_id = OLD.id));
END;

-- Mã vai trò, mã vị trí được trigger dùng để kiểm quyền; không đổi (QT-NV-01, 06)
CREATE TRIGGER trg_vai_tro_ma BEFORE UPDATE OF ma ON vai_tro WHEN NEW.ma <> OLD.ma
BEGIN SELECT RAISE(ABORT, 'QT-NV-01: không đổi mã vai trò'); END;
CREATE TRIGGER trg_vi_tri_ma BEFORE UPDATE OF ma ON vi_tri WHEN NEW.ma <> OLD.ma
BEGIN SELECT RAISE(ABORT, 'QT-NV-06: không đổi mã vị trí'); END;

CREATE TRIGGER trg_thiet_bi_la_may_sua BEFORE UPDATE OF tai_khoan_id ON thiet_bi
WHEN (SELECT loai FROM tai_khoan WHERE id = NEW.tai_khoan_id) <> 'Máy'
BEGIN SELECT RAISE(ABORT, 'NFR-02: thiết bị chỉ gắn với tài khoản máy'); END;

CREATE TRIGGER trg_vi_tri_nhan_may_la_may_sua BEFORE UPDATE OF tai_khoan_id ON vi_tri_nhan_may
WHEN (SELECT loai FROM tai_khoan WHERE id = NEW.tai_khoan_id) <> 'Máy'
BEGIN SELECT RAISE(ABORT, 'QT-NV-07: vị trí nhận máy chỉ khai báo cho tài khoản máy'); END;

CREATE TRIGGER trg_luot_truc_sua BEFORE UPDATE OF thiet_bi_id, nhan_vien_id, can_cu, gio_nhan ON luot_truc_may
BEGIN
    SELECT RAISE(ABORT, 'QT-NV-07: chỉ nhận máy trên thiết bị đang dùng của tài khoản máy nghiệp vụ')
     WHERE NOT EXISTS (SELECT 1 FROM thiet_bi tb JOIN tai_khoan tk ON tk.id = tb.tai_khoan_id
                        WHERE tb.id = NEW.thiet_bi_id AND tb.dang_dung = 1
                          AND tk.loai = 'Máy' AND tk.loai_may <> 'Chấm công' AND tk.trang_thai = 'Hoạt động');
    SELECT RAISE(ABORT, 'QT-NV-07: người trực phải có tài khoản cá nhân đang hoạt động')
     WHERE NOT EXISTS (SELECT 1 FROM tai_khoan WHERE nhan_vien_id = NEW.nhan_vien_id AND trang_thai = 'Hoạt động');
    SELECT RAISE(ABORT, 'QT-NV-07: người trực không có lịch ca trong ngày ở vị trí được nhận máy này')
     WHERE NEW.can_cu = 'Lịch ca'
       AND NOT EXISTS (SELECT 1 FROM phan_ca p
                        JOIN vi_tri_nhan_may v ON v.vi_tri_id = p.vi_tri_id
                         AND v.tai_khoan_id = (SELECT tai_khoan_id FROM thiet_bi WHERE id = NEW.thiet_bi_id)
                       WHERE p.nhan_vien_id = NEW.nhan_vien_id
                         AND p.trang_thai = 'Hiệu lực' AND p.ngay = date(NEW.gio_nhan, '-6 hours'));
    SELECT RAISE(ABORT, 'QT-NV-04: người trực không có tên trong danh sách đóng quán còn hiệu lực')
     WHERE NEW.can_cu = 'Danh sách đóng quán'
       AND NOT EXISTS (SELECT 1 FROM danh_sach_dong_quan d
                        JOIN dong_dong_quan x ON x.danh_sach_dong_quan_id = d.id
                       WHERE x.nhan_vien_id = NEW.nhan_vien_id
                         AND d.ngay_kd = date(NEW.gio_nhan, '-6 hours')
                         AND (d.thoi_diem_khoa IS NULL OR d.thoi_diem_khoa > NEW.gio_nhan)
                         AND NEW.gio_nhan < datetime(d.ngay_kd, '+1 day', '+2 hours'));
END;

CREATE TRIGGER trg_phan_ca_sua BEFORE UPDATE OF nhan_vien_id, ngay, ca_lam_viec_id, vi_tri_id, vai_thu_ngan, khu_vuc_id,
    trang_thai ON phan_ca
WHEN NEW.trang_thai = 'Hiệu lực'
BEGIN
    SELECT RAISE(ABORT, 'F1.6.2: chưa lập lịch ca cho tuần chứa ngày này')
     WHERE NOT EXISTS (SELECT 1 FROM lich_ca_tuan WHERE tuan_bat_dau = date(NEW.ngay, '-6 days', 'weekday 1'));
    SELECT RAISE(ABORT, 'QT-NV-06: vai trong ca chỉ ghi cho thu ngân, và thu ngân phải có vai')
     WHERE ((SELECT ma FROM vi_tri WHERE id = NEW.vi_tri_id) = 'THU_NGAN') <> (NEW.vai_thu_ngan IS NOT NULL);
    SELECT RAISE(ABORT, 'QT-NV-06: khu vực phụ trách chỉ ghi cho phục vụ, và phục vụ phải có khu vực')
     WHERE ((SELECT ma FROM vi_tri WHERE id = NEW.vi_tri_id) = 'PHUC_VU') <> (NEW.khu_vuc_id IS NOT NULL);
    SELECT RAISE(ABORT, 'QT-NV-02: nhân viên đã có ca khác trùng giờ')
     WHERE EXISTS (
        SELECT 1 FROM v_phan_ca_khung_gio k, ca_lam_viec c
         WHERE c.id = NEW.ca_lam_viec_id
           AND k.nhan_vien_id = NEW.nhan_vien_id AND k.phan_ca_id <> OLD.id
           AND k.bat_dau < datetime(NEW.ngay || ' ' || c.gio_ket_thuc,
                                    CASE WHEN c.gio_ket_thuc <= c.gio_bat_dau THEN '+1 day' ELSE '+0 day' END)
           AND datetime(NEW.ngay || ' ' || c.gio_bat_dau) < k.ket_thuc);
END;

-- Ca đã có lịch thì không đổi giờ: các dòng lịch cũ đã kiểm trùng giờ theo giờ cũ (QT-NV-02)
CREATE TRIGGER trg_ca_lam_viec_doi_gio BEFORE UPDATE OF gio_bat_dau, gio_ket_thuc ON ca_lam_viec
WHEN (NEW.gio_bat_dau <> OLD.gio_bat_dau OR NEW.gio_ket_thuc <> OLD.gio_ket_thuc)
 AND EXISTS (SELECT 1 FROM phan_ca WHERE ca_lam_viec_id = OLD.id)
BEGIN SELECT RAISE(ABORT, 'QT-NV-02: ca đã có lịch, không đổi giờ; lập ca mới'); END;

CREATE TRIGGER trg_yeu_cau_decor_sua BEFORE UPDATE OF dat_ban_id, goi_decor_id ON yeu_cau_decor
BEGIN
    SELECT RAISE(ABORT, 'QT-BG-10: yêu cầu decor chỉ gắn với đặt trước phòng VIP')
     WHERE NOT EXISTS (SELECT 1 FROM v_dat_ban WHERE id = NEW.dat_ban_id
                        AND loai_ban = 'VIP' AND loai = 'Đặt trước');
    SELECT RAISE(ABORT, 'QT-BG-10: chưa đủ thời gian đặt trước tối thiểu của gói decor')
     WHERE (SELECT CASE WHEN d.kenh = 'Web' AND d.goi_decor_mong_muon_id IS NOT NULL
                        THEN d.thoi_diem_gui ELSE NEW.thoi_diem_tao END
              FROM dat_ban d WHERE d.id = NEW.dat_ban_id)
         > (SELECT datetime(d.gio_hen, '-' || g.dat_truoc_toi_thieu_gio || ' hours')
              FROM dat_ban d, goi_decor g
             WHERE d.id = NEW.dat_ban_id AND g.id = NEW.goi_decor_id);
END;

CREATE TRIGGER trg_dat_ban_goi_decor_sua BEFORE UPDATE OF goi_decor_mong_muon_id, gio_hen, thoi_diem_gui ON dat_ban
WHEN NEW.goi_decor_mong_muon_id IS NOT NULL
BEGIN
    SELECT RAISE(ABORT, 'QT-BG-10: gói decor đã ngừng dùng')
     WHERE NEW.goi_decor_mong_muon_id IS NOT OLD.goi_decor_mong_muon_id
       AND (SELECT dang_dung FROM goi_decor WHERE id = NEW.goi_decor_mong_muon_id) = 0;
    SELECT RAISE(ABORT, 'QT-BG-10: chưa đủ thời gian đặt trước tối thiểu của gói decor')
     WHERE NEW.thoi_diem_gui > (SELECT datetime(NEW.gio_hen, '-' || dat_truoc_toi_thieu_gio || ' hours')
                                  FROM goi_decor WHERE id = NEW.goi_decor_mong_muon_id);
END;

-- Đổi loại xếp của khu, đổi khu của bàn làm đổi loại bàn của đặt bàn đang chờ (QT-BG-01)
CREATE TRIGGER trg_khu_vuc_doi_loai BEFORE UPDATE OF loai_xep ON khu_vuc
WHEN NEW.loai_xep <> OLD.loai_xep
 AND EXISTS (SELECT 1 FROM dat_ban d LEFT JOIN ban b ON b.id = d.ban_id
              WHERE (b.khu_vuc_id = OLD.id OR d.khu_vuc_mong_muon_id = OLD.id)
                AND d.trang_thai IN ('Chờ xác nhận', 'Chờ đến'))
BEGIN SELECT RAISE(ABORT, 'QT-BG-01: khu còn đặt bàn đang chờ, không đổi loại xếp'); END;

CREATE TRIGGER trg_ban_doi_khu BEFORE UPDATE OF khu_vuc_id ON ban
WHEN (SELECT loai_xep FROM khu_vuc WHERE id = NEW.khu_vuc_id) <> (SELECT loai_xep FROM khu_vuc WHERE id = OLD.khu_vuc_id)
 AND EXISTS (SELECT 1 FROM dat_ban WHERE ban_id = OLD.id AND trang_thai IN ('Chờ xác nhận', 'Chờ đến'))
BEGIN SELECT RAISE(ABORT, 'QT-BG-01: bàn còn đặt bàn đang chờ, không chuyển sang khu khác loại'); END;

CREATE TRIGGER trg_dong_order_tach_sua BEFORE UPDATE OF dong_order_id, tach_tu_dong_id ON dong_order_tach
WHEN NOT EXISTS (SELECT 1 FROM dong_order m, dong_order g
                  WHERE m.id = NEW.dong_order_id AND g.id = NEW.tach_tu_dong_id
                    AND m.mon_id = g.mon_id AND m.gia_luc_goi = g.gia_luc_goi
                    AND m.thoi_diem_goi = g.thoi_diem_goi)
BEGIN SELECT RAISE(ABORT, 'QT-BG-05: dòng tách phải cùng món, giá lúc gọi, giờ gọi với dòng gốc'); END;

CREATE TRIGGER trg_hoan_tien_sua BEFORE UPDATE OF hoa_don_id ON phieu_hoan_tien
WHEN (SELECT trang_thai FROM hoa_don WHERE id = NEW.hoa_don_id) <> 'Đã thanh toán'
BEGIN SELECT RAISE(ABORT, 'QT-HD-05: chỉ hoàn tiền cho hóa đơn đã thanh toán'); END;

CREATE TRIGGER trg_hoan_coc_sua BEFORE UPDATE OF thoi_diem_khach_huy, phieu_thu_coc_id ON phieu_hoan_coc
WHEN NEW.thoi_diem_khach_huy >
     (SELECT datetime(d.gio_hen, '-' || (SELECT gia_tri FROM tham_so WHERE ma = 'GIO_HUY_HOAN_COC') || ' hours')
        FROM phieu_thu_coc t
        JOIN yeu_cau_decor y ON y.id = t.yeu_cau_decor_id
        JOIN dat_ban d ON d.id = y.dat_ban_id
       WHERE t.id = NEW.phieu_thu_coc_id)
BEGIN SELECT RAISE(ABORT, 'QT-BG-11: hủy muộn hơn mốc hoàn cọc, không lập phiếu hoàn; tiền cọc chuyển doanh thu'); END;

-- Dòng đợt phát chỉ ghi cờ đã gửi thông báo (F1.8.9)
CREATE TRIGGER trg_dong_dot_phat_khoa BEFORE UPDATE OF dot_phat_voucher_id, tai_khoan_khach_id, voucher_id ON dong_dot_phat
BEGIN SELECT RAISE(ABORT, 'F1.8.9: dòng đợt phát không đổi đợt, khách, voucher'); END;

-- Nội dung voucher chép từ mẫu lúc phát, không sửa; mẫu đã phát voucher không đổi nguồn (QT-KQ-05)
CREATE TRIGGER trg_voucher_noi_dung BEFORE UPDATE OF ma_voucher, tai_khoan_khach_id, mau_voucher_id, loai_giam, muc_giam,
    giam_toi_da, hoa_don_toi_thieu, pham_vi, nguon, ngay_phat, han_dung ON voucher
BEGIN SELECT RAISE(ABORT, 'QT-KQ-05: nội dung voucher chép lúc phát, không sửa'); END;

CREATE TRIGGER trg_mau_voucher_nguon BEFORE UPDATE OF nguon ON mau_voucher
WHEN NEW.nguon <> OLD.nguon AND EXISTS (SELECT 1 FROM voucher WHERE mau_voucher_id = OLD.id)
BEGIN SELECT RAISE(ABORT, 'QT-KQ-05: mẫu đã phát voucher, không đổi nguồn'); END;

-- =====================================================================
-- TRIGGER: QUY TẮC TIỀN, ĐIỂM, KHO LIÊN BẢNG (QT-HD-02, 05, 09, 11; QT-KQ-03; QT-KH-03)
-- =====================================================================

-- Tiền cọc decor = TY_LE_COC_DECOR % phí decor khi chưa thu cọc; đã thu cọc thì không đổi (QT-HD-09)
CREATE TRIGGER trg_yeu_cau_decor_coc_them BEFORE INSERT ON yeu_cau_decor
WHEN NEW.trang_thai <> 'Chờ cọc'
  OR NEW.tien_coc <> CAST(round(NEW.phi_decor * coalesce((SELECT CAST(gia_tri AS REAL) FROM tham_so
                                                          WHERE ma = 'TY_LE_COC_DECOR'), 50) / 100.0) AS INTEGER)
BEGIN SELECT RAISE(ABORT, 'QT-HD-09: yêu cầu decor lập ở Chờ cọc, tiền cọc bằng tỷ lệ cọc × phí decor'); END;

CREATE TRIGGER trg_yeu_cau_decor_coc_sua BEFORE UPDATE OF phi_decor, tien_coc, trang_thai ON yeu_cau_decor
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-09: đã thu cọc, không đổi tiền cọc')
     WHERE NEW.tien_coc <> OLD.tien_coc AND OLD.trang_thai <> 'Chờ cọc';
    SELECT RAISE(ABORT, 'QT-HD-09: tiền cọc phải bằng tỷ lệ cọc × phí decor')
     WHERE NEW.trang_thai = 'Chờ cọc'
       AND NEW.tien_coc <> CAST(round(NEW.phi_decor * coalesce((SELECT CAST(gia_tri AS REAL) FROM tham_so
                                                                WHERE ma = 'TY_LE_COC_DECOR'), 50) / 100.0) AS INTEGER);
    SELECT RAISE(ABORT, 'QT-HD-09: yêu cầu decor chỉ xác nhận khi đã thu đủ cọc')
     WHERE OLD.trang_thai = 'Chờ cọc' AND NEW.trang_thai = 'Đã xác nhận'
       AND (SELECT coalesce(sum(so_tien), 0) FROM phieu_thu_coc
             WHERE yeu_cau_decor_id = NEW.id AND trang_thai = 'Đang giữ') <> NEW.tien_coc;
END;

-- Phiếu thu cọc đúng số cọc của yêu cầu đang chờ cọc, mỗi yêu cầu một phiếu đang giữ (QT-HD-09)
CREATE TRIGGER trg_thu_coc_them BEFORE INSERT ON phieu_thu_coc
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-09: số tiền thu cọc phải bằng tiền cọc của yêu cầu decor')
     WHERE NEW.so_tien <> (SELECT tien_coc FROM yeu_cau_decor WHERE id = NEW.yeu_cau_decor_id);
    SELECT RAISE(ABORT, 'QT-HD-09: chỉ thu cọc cho yêu cầu decor đang chờ cọc')
     WHERE (SELECT trang_thai FROM yeu_cau_decor WHERE id = NEW.yeu_cau_decor_id) <> 'Chờ cọc';
    SELECT RAISE(ABORT, 'QT-HD-09: yêu cầu decor đã có phiếu cọc đang giữ')
     WHERE EXISTS (SELECT 1 FROM phieu_thu_coc WHERE yeu_cau_decor_id = NEW.yeu_cau_decor_id AND trang_thai = 'Đang giữ');
END;

-- Hoàn cọc đủ số đã thu, chỉ cho cọc đang giữ (QT-BG-11, QT-HD-11)
CREATE TRIGGER trg_hoan_coc_so_tien_them BEFORE INSERT ON phieu_hoan_coc
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-11: số tiền hoàn cọc phải bằng số tiền đã thu cọc')
     WHERE NEW.so_tien <> (SELECT so_tien FROM phieu_thu_coc WHERE id = NEW.phieu_thu_coc_id);
    SELECT RAISE(ABORT, 'QT-HD-11: chỉ hoàn cọc đang giữ (chưa trừ vào hóa đơn, chưa chuyển doanh thu)')
     WHERE (SELECT trang_thai FROM phieu_thu_coc WHERE id = NEW.phieu_thu_coc_id) <> 'Đang giữ';
END;

CREATE TRIGGER trg_hoan_coc_so_tien_sua BEFORE UPDATE OF so_tien, phieu_thu_coc_id ON phieu_hoan_coc
WHEN NEW.so_tien <> (SELECT so_tien FROM phieu_thu_coc WHERE id = NEW.phieu_thu_coc_id)
BEGIN SELECT RAISE(ABORT, 'QT-HD-11: số tiền hoàn cọc phải bằng số tiền đã thu cọc'); END;

-- Phiếu hoàn tiền: tổng hoàn của hóa đơn không vượt tổng cộng; điểm trừ không vượt điểm đã cộng (QT-HD-05)
CREATE TRIGGER trg_hoan_tien_tong_them BEFORE INSERT ON phieu_hoan_tien
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-05: tổng tiền hoàn vượt số tiền hóa đơn')
     WHERE NEW.so_tien_hoan + (SELECT coalesce(sum(so_tien_hoan), 0) FROM phieu_hoan_tien
                                WHERE hoa_don_id = NEW.hoa_don_id AND trang_thai <> 'Từ chối')
         > (SELECT tong_cong FROM v_hoa_don WHERE id = NEW.hoa_don_id);
    SELECT RAISE(ABORT, 'QT-KQ-03: điểm trừ vượt điểm đã cộng của hóa đơn')
     WHERE NEW.diem_tru > (SELECT diem_cong FROM hoa_don WHERE id = NEW.hoa_don_id);
END;

CREATE TRIGGER trg_hoan_tien_tong_sua BEFORE UPDATE OF hoa_don_id, so_tien_hoan, diem_tru ON phieu_hoan_tien
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-05: tổng tiền hoàn vượt số tiền hóa đơn')
     WHERE NEW.so_tien_hoan + (SELECT coalesce(sum(so_tien_hoan), 0) FROM phieu_hoan_tien
                                WHERE hoa_don_id = NEW.hoa_don_id AND trang_thai <> 'Từ chối' AND id <> OLD.id)
         > (SELECT tong_cong FROM v_hoa_don WHERE id = NEW.hoa_don_id);
    SELECT RAISE(ABORT, 'QT-KQ-03: điểm trừ vượt điểm đã cộng của hóa đơn')
     WHERE NEW.diem_tru > (SELECT diem_cong FROM hoa_don WHERE id = NEW.hoa_don_id);
END;

-- Duyệt phiếu có dòng hoàn: số tiền phiếu bằng tổng các dòng (QT-HD-05)
CREATE TRIGGER trg_hoan_tien_dong_duyet BEFORE UPDATE OF trang_thai ON phieu_hoan_tien
WHEN NEW.trang_thai = 'Đã duyệt'
 AND EXISTS (SELECT 1 FROM dong_hoan WHERE phieu_hoan_tien_id = NEW.id)
 AND NEW.so_tien_hoan <> (SELECT sum(so_tien) FROM dong_hoan WHERE phieu_hoan_tien_id = NEW.id)
BEGIN SELECT RAISE(ABORT, 'QT-HD-05: số tiền hoàn phải bằng tổng các dòng hoàn'); END;

-- Dòng hoàn: dòng của chính hóa đơn được hoàn; số lượng đã hoàn không vượt số lượng trên hóa đơn;
-- tiền hoàn không vượt phần đã trả của số lượng đó (sau giảm, cộng phụ thu) (QT-HD-05)
CREATE TRIGGER trg_dong_hoan_them BEFORE INSERT ON dong_hoan
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-05: dòng hoàn không thuộc hóa đơn của phiếu hoàn')
     WHERE (SELECT hoa_don_id FROM dong_hoa_don WHERE id = NEW.dong_hoa_don_id)
        <> (SELECT hoa_don_id FROM phieu_hoan_tien WHERE id = NEW.phieu_hoan_tien_id);
    SELECT RAISE(ABORT, 'QT-HD-05: số lượng hoàn vượt số lượng trên hóa đơn')
     WHERE NEW.so_luong + (SELECT coalesce(sum(d.so_luong), 0) FROM dong_hoan d
                            JOIN phieu_hoan_tien p ON p.id = d.phieu_hoan_tien_id AND p.trang_thai <> 'Từ chối'
                           WHERE d.dong_hoa_don_id = NEW.dong_hoa_don_id)
         > (SELECT so_luong FROM dong_hoa_don WHERE id = NEW.dong_hoa_don_id);
    SELECT RAISE(ABORT, 'QT-HD-05: tiền hoàn vượt số tiền đã trả của phần hoàn')
     WHERE NEW.so_tien * (SELECT so_luong FROM dong_hoa_don WHERE id = NEW.dong_hoa_don_id)
         > NEW.so_luong * (SELECT dh.so_luong * d.gia_luc_goi - dh.giam_gia_phan_bo + dh.phu_thu_phan_bo
                             FROM dong_hoa_don dh JOIN dong_order d ON d.id = dh.dong_order_id
                            WHERE dh.id = NEW.dong_hoa_don_id);
END;

CREATE TRIGGER trg_dong_hoan_sua BEFORE UPDATE OF phieu_hoan_tien_id, dong_hoa_don_id, so_luong, so_tien ON dong_hoan
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-05: dòng hoàn không thuộc hóa đơn của phiếu hoàn')
     WHERE (SELECT hoa_don_id FROM dong_hoa_don WHERE id = NEW.dong_hoa_don_id)
        <> (SELECT hoa_don_id FROM phieu_hoan_tien WHERE id = NEW.phieu_hoan_tien_id);
    SELECT RAISE(ABORT, 'QT-HD-05: số lượng hoàn vượt số lượng trên hóa đơn')
     WHERE NEW.so_luong + (SELECT coalesce(sum(d.so_luong), 0) FROM dong_hoan d
                            JOIN phieu_hoan_tien p ON p.id = d.phieu_hoan_tien_id AND p.trang_thai <> 'Từ chối'
                           WHERE d.dong_hoa_don_id = NEW.dong_hoa_don_id AND d.id <> OLD.id)
         > (SELECT so_luong FROM dong_hoa_don WHERE id = NEW.dong_hoa_don_id);
    SELECT RAISE(ABORT, 'QT-HD-05: tiền hoàn vượt số tiền đã trả của phần hoàn')
     WHERE NEW.so_tien * (SELECT so_luong FROM dong_hoa_don WHERE id = NEW.dong_hoa_don_id)
         > NEW.so_luong * (SELECT dh.so_luong * d.gia_luc_goi - dh.giam_gia_phan_bo + dh.phu_thu_phan_bo
                             FROM dong_hoa_don dh JOIN dong_order d ON d.id = dh.dong_order_id
                            WHERE dh.id = NEW.dong_hoa_don_id);
END;

-- Sổ điểm: đúng khách, đúng số điểm của chứng từ nguồn (QT-KQ-03, 05)
CREATE TRIGGER trg_gdd_them BEFORE INSERT ON giao_dich_diem
BEGIN
    SELECT RAISE(ABORT, 'QT-KQ-03: tích điểm theo hóa đơn đã thanh toán, đúng khách và đúng điểm cộng của hóa đơn')
     WHERE NEW.loai = 'Tích'
       AND NOT EXISTS (SELECT 1 FROM hoa_don WHERE id = NEW.hoa_don_id AND trang_thai = 'Đã thanh toán'
                        AND tai_khoan_khach_id = NEW.tai_khoan_khach_id AND diem_cong = NEW.so_diem);
    SELECT RAISE(ABORT, 'QT-KQ-03: trừ điểm theo phiếu hoàn đã duyệt, đúng khách của hóa đơn và đúng điểm trừ')
     WHERE NEW.loai = 'Trừ do hoàn tiền'
       AND NOT EXISTS (SELECT 1 FROM phieu_hoan_tien p JOIN hoa_don h ON h.id = p.hoa_don_id
                        WHERE p.id = NEW.phieu_hoan_tien_id AND p.trang_thai = 'Đã duyệt'
                          AND h.tai_khoan_khach_id = NEW.tai_khoan_khach_id AND -p.diem_tru = NEW.so_diem);
    SELECT RAISE(ABORT, 'QT-KQ-05: đổi điểm lấy voucher của chính khách, đúng số điểm của mẫu')
     WHERE NEW.loai = 'Đổi voucher'
       AND NOT EXISTS (SELECT 1 FROM voucher v JOIN mau_voucher m ON m.id = v.mau_voucher_id
                        WHERE v.id = NEW.voucher_id AND v.tai_khoan_khach_id = NEW.tai_khoan_khach_id
                          AND v.nguon = 'Đổi điểm' AND -m.so_diem_doi = NEW.so_diem);
END;

-- Đề nghị giảm giá: số tiền khớp loại và mức giảm; tỷ lệ đúng trên tạm tính hiện tại của order,
-- để ngưỡng 20% chọn đúng cấp duyệt (QT-HD-02, 08)
CREATE TRIGGER trg_giam_gia_ty_le_them BEFORE INSERT ON de_nghi_giam_gia
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-02: order chưa có món tính tiền để giảm giá')
     WHERE (SELECT coalesce(sum((so_luong_goi - so_luong_tra_lai - so_luong_huy) * gia_luc_goi), 0)
              FROM dong_order WHERE don_goi_mon_id = NEW.don_goi_mon_id) <= 0;
    SELECT RAISE(ABORT, 'QT-HD-02: giảm theo số tiền thì số tiền giảm bằng mức giảm')
     WHERE NEW.loai_giam = 'Số tiền' AND NEW.so_tien_giam <> NEW.muc_giam;
    SELECT RAISE(ABORT, 'QT-HD-02: số tiền giảm theo % không khớp tạm tính của order')
     WHERE NEW.loai_giam = '%'
       AND abs(NEW.so_tien_giam - (SELECT sum((so_luong_goi - so_luong_tra_lai - so_luong_huy) * gia_luc_goi)
                                     FROM dong_order WHERE don_goi_mon_id = NEW.don_goi_mon_id) * NEW.muc_giam / 100.0)
           >= coalesce((SELECT CAST(gia_tri AS REAL) FROM tham_so WHERE ma = 'DON_VI_LAM_TRON'), 1000);
    SELECT RAISE(ABORT, 'QT-HD-02: tỷ lệ trên tạm tính không khớp số tiền giảm và tạm tính của order')
     WHERE abs(NEW.ty_le_tren_tam_tinh
               - NEW.so_tien_giam * 100.0 / (SELECT sum((so_luong_goi - so_luong_tra_lai - so_luong_huy) * gia_luc_goi)
                                               FROM dong_order WHERE don_goi_mon_id = NEW.don_goi_mon_id)) > 0.05;
END;

CREATE TRIGGER trg_giam_gia_ty_le_sua BEFORE UPDATE OF don_goi_mon_id, loai_giam, muc_giam, so_tien_giam,
    ty_le_tren_tam_tinh ON de_nghi_giam_gia
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-02: giảm theo số tiền thì số tiền giảm bằng mức giảm')
     WHERE NEW.loai_giam = 'Số tiền' AND NEW.so_tien_giam <> NEW.muc_giam;
    SELECT RAISE(ABORT, 'QT-HD-02: tỷ lệ trên tạm tính không khớp số tiền giảm và tạm tính của order')
     WHERE abs(NEW.ty_le_tren_tam_tinh
               - NEW.so_tien_giam * 100.0 / (SELECT sum((so_luong_goi - so_luong_tra_lai - so_luong_huy) * gia_luc_goi)
                                               FROM dong_order WHERE don_goi_mon_id = NEW.don_goi_mon_id)) > 0.05;
END;

-- Xuất bán, xuất hao hụt, hoàn nhập theo định mức đã chép lúc gửi món (giu_ton.luong_moi_don_vi):
-- nguyên liệu phải có trong giữ tồn của dòng order, tổng lượng (mọi lô) không vượt số lượng × định mức
-- (QT-KH-03, QT-HD-06, QT-BG-04)
CREATE TRIGGER trg_gdk_dinh_muc BEFORE INSERT ON giao_dich_kho
WHEN NEW.loai IN ('Xuất bán', 'Xuất hao hụt', 'Hoàn nhập')
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-03: chỉ xuất bán theo hóa đơn đã thanh toán')
     WHERE NEW.loai = 'Xuất bán'
       AND (SELECT h.trang_thai FROM dong_hoa_don dh JOIN hoa_don h ON h.id = dh.hoa_don_id
             WHERE dh.id = NEW.dong_hoa_don_id) <> 'Đã thanh toán';
    SELECT RAISE(ABORT, 'QT-BG-04: chỉ xuất hao hụt theo hủy món sau chế biến đã duyệt')
     WHERE NEW.loai = 'Xuất hao hụt'
       AND NOT EXISTS (SELECT 1 FROM huy_mon WHERE id = NEW.huy_mon_id AND giai_doan = 'Sau chế biến' AND trang_thai = 'Đã duyệt');
    SELECT RAISE(ABORT, 'QT-HD-06: chỉ hoàn nhập dòng hoàn có đánh dấu hoàn nhập kho, của phiếu hoàn đã duyệt')
     WHERE NEW.loai = 'Hoàn nhập'
       AND NOT EXISTS (SELECT 1 FROM dong_hoan d JOIN phieu_hoan_tien p ON p.id = d.phieu_hoan_tien_id
                        WHERE d.id = NEW.dong_hoan_id AND d.hoan_nhap_kho = 1 AND p.trang_thai = 'Đã duyệt');
    SELECT RAISE(ABORT, 'QT-KH-03: nguyên liệu không có trong định mức đã giữ của món, hoặc vượt số lượng × định mức')
     WHERE NOT EXISTS (
        SELECT 1
          FROM (SELECT CASE NEW.loai
                         WHEN 'Xuất bán'     THEN (SELECT dong_order_id FROM dong_hoa_don WHERE id = NEW.dong_hoa_don_id)
                         WHEN 'Xuất hao hụt' THEN (SELECT dong_order_id FROM huy_mon WHERE id = NEW.huy_mon_id)
                         ELSE (SELECT dh.dong_order_id FROM dong_hoan d JOIN dong_hoa_don dh ON dh.id = d.dong_hoa_don_id
                                WHERE d.id = NEW.dong_hoan_id) END AS dong_order_id,
                       CASE NEW.loai
                         WHEN 'Xuất bán'     THEN (SELECT so_luong FROM dong_hoa_don WHERE id = NEW.dong_hoa_don_id)
                         WHEN 'Xuất hao hụt' THEN (SELECT so_luong FROM huy_mon WHERE id = NEW.huy_mon_id)
                         ELSE (SELECT so_luong FROM dong_hoan WHERE id = NEW.dong_hoan_id) END AS so_luong) x
          JOIN giu_ton g ON g.dong_order_id = x.dong_order_id AND g.nguyen_lieu_id = NEW.nguyen_lieu_id
         WHERE abs(NEW.so_luong + (SELECT coalesce(sum(so_luong), 0) FROM giao_dich_kho
                                    WHERE nguyen_lieu_id = NEW.nguyen_lieu_id AND loai = NEW.loai
                                      AND (dong_hoa_don_id = NEW.dong_hoa_don_id OR huy_mon_id = NEW.huy_mon_id
                                           OR dong_hoan_id = NEW.dong_hoan_id)))
               <= x.so_luong * g.luong_moi_don_vi + 0.0005);
END;

-- =====================================================================
-- TRIGGER: CHUYỂN TRẠNG THÁI HỢP LỆ (README §3, thiết kế mục 5)
-- =====================================================================

-- Dòng order chỉ đi tới: Chờ xác nhận → Chờ làm → Đang làm → Đã xong → Đã phục vụ (được bỏ qua bước,
-- ví dụ đồ uống ra ngay). Đã hủy chỉ trước chế biến; Hủy sau chế biến từ Đang làm trở đi. Hai trạng
-- thái hủy là cuối (QT-BG-04, 09)
CREATE TRIGGER trg_dong_order_trang_thai BEFORE UPDATE OF trang_thai ON dong_order
WHEN NEW.trang_thai <> OLD.trang_thai
BEGIN
    SELECT RAISE(ABORT, 'QT-BG-04: dòng order đã hủy không đổi trạng thái')
     WHERE OLD.trang_thai IN ('Đã hủy', 'Hủy sau chế biến');
    SELECT RAISE(ABORT, 'QT-BG-04: chỉ hủy trước chế biến dòng Chờ xác nhận, Chờ làm')
     WHERE NEW.trang_thai = 'Đã hủy' AND OLD.trang_thai NOT IN ('Chờ xác nhận', 'Chờ làm');
    SELECT RAISE(ABORT, 'QT-BG-04: hủy sau chế biến chỉ cho dòng đã bắt đầu làm')
     WHERE NEW.trang_thai = 'Hủy sau chế biến' AND OLD.trang_thai NOT IN ('Đang làm', 'Đã xong', 'Đã phục vụ');
    SELECT RAISE(ABORT, 'QT-BG-09: trạng thái dòng order không được lùi')
     WHERE NEW.trang_thai IN ('Chờ xác nhận', 'Chờ làm', 'Đang làm', 'Đã xong', 'Đã phục vụ')
       AND CASE NEW.trang_thai WHEN 'Chờ xác nhận' THEN 0 WHEN 'Chờ làm' THEN 1 WHEN 'Đang làm' THEN 2
                               WHEN 'Đã xong' THEN 3 ELSE 4 END
         < CASE OLD.trang_thai WHEN 'Chờ xác nhận' THEN 0 WHEN 'Chờ làm' THEN 1 WHEN 'Đang làm' THEN 2
                               WHEN 'Đã xong' THEN 3 ELSE 4 END;
END;

-- Voucher: Còn hiệu lực → Đang dùng (gắn hóa đơn) hoặc Hết hạn; Đang dùng → Còn hiệu lực (hóa đơn tạm
-- bị hủy) hoặc Đã dùng (hóa đơn đã thanh toán, đúng tiền giảm). Đã dùng, Hết hạn là cuối (QT-KQ-05, 06)
CREATE TRIGGER trg_voucher_trang_thai BEFORE UPDATE OF trang_thai ON voucher
WHEN NEW.trang_thai <> OLD.trang_thai
BEGIN
    SELECT RAISE(ABORT, 'QT-KQ-05: chuyển trạng thái voucher không hợp lệ')
     WHERE NOT ((OLD.trang_thai = 'Còn hiệu lực' AND NEW.trang_thai IN ('Đang dùng', 'Hết hạn'))
             OR (OLD.trang_thai = 'Đang dùng' AND NEW.trang_thai IN ('Còn hiệu lực', 'Đã dùng')));
    SELECT RAISE(ABORT, 'QT-KQ-06: voucher chỉ Đã dùng khi hóa đơn đã thanh toán, với đúng tiền giảm ưu đãi của hóa đơn')
     WHERE NEW.trang_thai = 'Đã dùng'
       AND NOT EXISTS (SELECT 1 FROM hoa_don WHERE id = NEW.hoa_don_id AND trang_thai = 'Đã thanh toán'
                        AND tien_giam_uu_dai = NEW.tien_giam_thuc_te);
END;

-- Nhân viên Đang làm không có ngày nghỉ việc đã qua; nghỉ thì chuyển Đã nghỉ (QT-NV-01)
CREATE TRIGGER trg_nhan_vien_trang_thai_them BEFORE INSERT ON nhan_vien
WHEN NEW.trang_thai = 'Đang làm' AND NEW.ngay_nghi_viec IS NOT NULL AND NEW.ngay_nghi_viec <= date('now', 'localtime')
BEGIN SELECT RAISE(ABORT, 'QT-NV-01: ngày nghỉ việc đã qua, nhân viên phải ở trạng thái Đã nghỉ'); END;

CREATE TRIGGER trg_nhan_vien_trang_thai BEFORE UPDATE OF trang_thai, ngay_nghi_viec ON nhan_vien
WHEN NEW.trang_thai = 'Đang làm' AND NEW.ngay_nghi_viec IS NOT NULL AND NEW.ngay_nghi_viec <= date('now', 'localtime')
BEGIN SELECT RAISE(ABORT, 'QT-NV-01: ngày nghỉ việc đã qua, nhân viên phải ở trạng thái Đã nghỉ'); END;

-- =====================================================================
-- TRIGGER: THAM CHIẾU ĐA HÌNH (bảng, id) CỦA NHẬT KÝ VÀ THÔNG BÁO
-- Không khai báo được khóa ngoại vì bảng đích thay đổi theo dòng; kiểm tên bảng có thật.
-- =====================================================================

CREATE TRIGGER trg_nktt_bang BEFORE INSERT ON nhat_ky_thao_tac
WHEN NOT EXISTS (SELECT 1 FROM sqlite_schema WHERE type = 'table' AND name = NEW.bang)
BEGIN SELECT RAISE(ABORT, 'NFR-03: nhật ký thao tác ghi tên bảng không có trong cơ sở dữ liệu'); END;

CREATE TRIGGER trg_thong_bao_bang_them BEFORE INSERT ON thong_bao
WHEN NEW.bang_lien_quan IS NOT NULL
 AND NOT EXISTS (SELECT 1 FROM sqlite_schema WHERE type = 'table' AND name = NEW.bang_lien_quan)
BEGIN SELECT RAISE(ABORT, 'YC-BG-06: thông báo ghi tên bảng liên quan không có trong cơ sở dữ liệu'); END;

CREATE TRIGGER trg_thong_bao_huy BEFORE UPDATE OF da_huy, thoi_diem_huy ON thong_bao
WHEN OLD.da_huy = 1 OR NEW.thoi_diem_huy IS NOT OLD.thoi_diem_huy AND OLD.thoi_diem_huy IS NOT NULL
BEGIN SELECT RAISE(ABORT, 'YC-BG-06: thông báo đã hủy không bỏ hủy, không sửa giờ hủy'); END;

CREATE TRIGGER trg_thong_bao_huy_them BEFORE INSERT ON thong_bao WHEN NEW.da_huy = 1
BEGIN SELECT RAISE(ABORT, 'YC-BG-06: thông báo mới chưa hủy'); END;

CREATE TRIGGER trg_thong_bao_bang_sua BEFORE UPDATE OF bang_lien_quan ON thong_bao
WHEN NEW.bang_lien_quan IS NOT NULL
 AND NOT EXISTS (SELECT 1 FROM sqlite_schema WHERE type = 'table' AND name = NEW.bang_lien_quan)
BEGIN SELECT RAISE(ABORT, 'YC-BG-06: thông báo ghi tên bảng liên quan không có trong cơ sở dữ liệu'); END;

-- =====================================================================
-- TRIGGER: SỔ CÁI CHỈ THÊM, KHÔNG XÓA CHỨNG TỪ VÀ DANH MỤC (NFR-03)
-- =====================================================================

CREATE TRIGGER trg_gdk_khong_sua BEFORE UPDATE ON giao_dich_kho
BEGIN SELECT RAISE(ABORT, 'NFR-03: sổ cái kho chỉ được thêm; sai thì lập phiếu điều chỉnh'); END;

CREATE TRIGGER trg_gdd_khong_sua BEFORE UPDATE OF
    tai_khoan_khach_id, thoi_diem, loai, so_diem, han_diem, hoa_don_id, phieu_hoan_tien_id, voucher_id
    ON giao_dich_diem
BEGIN SELECT RAISE(ABORT, 'NFR-03: sổ điểm chỉ được thêm (riêng diem_con_lai của dòng Tích được cập nhật)'); END;

CREATE TRIGGER trg_nktt_khong_sua BEFORE UPDATE ON nhat_ky_thao_tac
BEGIN SELECT RAISE(ABORT, 'NFR-03: nhật ký thao tác chỉ được thêm'); END;

-- Không xóa cứng. Muốn bỏ thì đổi trạng thái hoặc lập chứng từ điều chỉnh.
CREATE TRIGGER trg_xoa_giao_dich_kho      BEFORE DELETE ON giao_dich_kho      BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa giao dịch kho'); END;
CREATE TRIGGER trg_xoa_giao_dich_diem     BEFORE DELETE ON giao_dich_diem     BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa sổ điểm'); END;
CREATE TRIGGER trg_xoa_nhat_ky_thao_tac   BEFORE DELETE ON nhat_ky_thao_tac   BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa nhật ký thao tác'); END;
CREATE TRIGGER trg_xoa_giu_ton            BEFORE DELETE ON giu_ton            BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa giữ tồn; trả tồn bằng luong_da_tra'); END;
CREATE TRIGGER trg_xoa_don_goi_mon        BEFORE DELETE ON don_goi_mon        BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa order'); END;
CREATE TRIGGER trg_xoa_dong_order         BEFORE DELETE ON dong_order         BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa dòng order; hủy món theo QT-BG-04'); END;
CREATE TRIGGER trg_xoa_lich_su_ban_order  BEFORE DELETE ON lich_su_ban_order  BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa lịch sử bàn'); END;
CREATE TRIGGER trg_xoa_huy_mon            BEFORE DELETE ON huy_mon            BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa nhật ký hủy món'); END;
CREATE TRIGGER trg_xoa_tra_lai_do_uong    BEFORE DELETE ON tra_lai_do_uong    BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa nhật ký trả đồ uống'); END;
CREATE TRIGGER trg_xoa_nhat_ky_goi_bi_chan BEFORE DELETE ON nhat_ky_goi_bi_chan BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa nhật ký gọi bị chặn'); END;
CREATE TRIGGER trg_xoa_hoa_don            BEFORE DELETE ON hoa_don            BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa hóa đơn; đổi sang Đã hủy'); END;
CREATE TRIGGER trg_xoa_dong_hoa_don       BEFORE DELETE ON dong_hoa_don       BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa dòng hóa đơn; hủy hóa đơn tạm và lập lại'); END;
CREATE TRIGGER trg_xoa_khoan_thanh_toan   BEFORE DELETE ON khoan_thanh_toan   BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa khoản thanh toán'); END;
CREATE TRIGGER trg_xoa_de_nghi_giam_gia   BEFORE DELETE ON de_nghi_giam_gia   BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa đề nghị giảm giá; đổi sang Đã hủy'); END;
CREATE TRIGGER trg_xoa_phieu_hoan_tien    BEFORE DELETE ON phieu_hoan_tien    BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa phiếu hoàn tiền'); END;
CREATE TRIGGER trg_xoa_dong_hoan          BEFORE DELETE ON dong_hoan          BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa dòng hoàn tiền'); END;
CREATE TRIGGER trg_xoa_phieu_thu_coc      BEFORE DELETE ON phieu_thu_coc      BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa phiếu thu cọc'); END;
CREATE TRIGGER trg_xoa_phieu_hoan_coc     BEFORE DELETE ON phieu_hoan_coc     BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa phiếu hoàn cọc'); END;
CREATE TRIGGER trg_xoa_phieu_chot_ca      BEFORE DELETE ON phieu_chot_ca      BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa phiếu chốt ca'); END;
CREATE TRIGGER trg_xoa_dong_chot_ca       BEFORE DELETE ON dong_chot_ca       BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa dòng chốt ca'); END;
CREATE TRIGGER trg_xoa_phieu_nhap         BEFORE DELETE ON phieu_nhap         BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa phiếu nhập; lập phiếu điều chỉnh'); END;
CREATE TRIGGER trg_xoa_dong_nhap          BEFORE DELETE ON dong_nhap          BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa dòng nhập; lập phiếu điều chỉnh'); END;
CREATE TRIGGER trg_xoa_phieu_xuat         BEFORE DELETE ON phieu_xuat         BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa phiếu xuất; đổi sang Đã hủy'); END;
CREATE TRIGGER trg_xoa_dong_xuat          BEFORE DELETE ON dong_xuat          BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa dòng xuất'); END;
CREATE TRIGGER trg_xoa_bien_ban_kiem_ke   BEFORE DELETE ON bien_ban_kiem_ke   BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa biên bản kiểm kê'); END;
CREATE TRIGGER trg_xoa_dong_kiem_ke       BEFORE DELETE ON dong_kiem_ke       BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa dòng kiểm kê'); END;
CREATE TRIGGER trg_xoa_phieu_dieu_chinh   BEFORE DELETE ON phieu_dieu_chinh   BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa phiếu điều chỉnh'); END;
CREATE TRIGGER trg_xoa_dong_dieu_chinh    BEFORE DELETE ON dong_dieu_chinh    BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa dòng điều chỉnh'); END;
CREATE TRIGGER trg_xoa_phieu_ban_hanh_gia BEFORE DELETE ON phieu_ban_hanh_gia BEGIN SELECT RAISE(ABORT, 'QT-TD-01: không xóa phiếu ban hành giá'); END;
CREATE TRIGGER trg_xoa_cham_cong          BEFORE DELETE ON cham_cong          BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa chấm công'); END;
CREATE TRIGGER trg_xoa_phan_ca            BEFORE DELETE ON phan_ca            BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa dòng lịch ca; dùng phiếu đổi ca'); END;
CREATE TRIGGER trg_xoa_phieu_doi_ca       BEFORE DELETE ON phieu_doi_ca       BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa phiếu đổi ca'); END;
CREATE TRIGGER trg_xoa_dieu_chuyen        BEFORE DELETE ON dieu_chuyen_trong_ca BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa điều chuyển trong ca'); END;
CREATE TRIGGER trg_xoa_dat_ban            BEFORE DELETE ON dat_ban            BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa đặt bàn; đổi sang Đã hủy'); END;
CREATE TRIGGER trg_xoa_yeu_cau_decor      BEFORE DELETE ON yeu_cau_decor      BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa yêu cầu decor; đổi sang Đã hủy'); END;
CREATE TRIGGER trg_xoa_lich_su_doi_decor  BEFORE DELETE ON lich_su_doi_decor  BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa lịch sử đổi decor'); END;
CREATE TRIGGER trg_xoa_voucher            BEFORE DELETE ON voucher            BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa voucher; đổi sang Hết hạn'); END;
CREATE TRIGGER trg_xoa_bao_cao_ngay       BEFORE DELETE ON bao_cao_ngay       BEGIN SELECT RAISE(ABORT, 'QT-BC-04: không xóa báo cáo ngày'); END;
CREATE TRIGGER trg_xoa_gia_ban            BEFORE DELETE ON gia_ban            BEGIN SELECT RAISE(ABORT, 'QT-TD-01: không xóa giá cũ; ban hành giá mới'); END;
CREATE TRIGGER trg_xoa_dinh_muc           BEFORE DELETE ON dinh_muc           BEGIN SELECT RAISE(ABORT, 'QT-TD-02: không xóa định mức; ghi hieu_luc_den'); END;
CREATE TRIGGER trg_xoa_mon                BEFORE DELETE ON mon                BEGIN SELECT RAISE(ABORT, 'QT-TD-03: không xóa món; chuyển Ngừng kinh doanh'); END;
CREATE TRIGGER trg_xoa_de_xuat_tgc        BEFORE DELETE ON de_xuat_thoi_gian_chuan BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa đề xuất thời gian chuẩn; chuyển Đã rút'); END;
CREATE TRIGGER trg_xoa_nguyen_lieu        BEFORE DELETE ON nguyen_lieu        BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa nguyên liệu; đặt dang_dung = 0'); END;
CREATE TRIGGER trg_xoa_nhan_vien          BEFORE DELETE ON nhan_vien          BEGIN SELECT RAISE(ABORT, 'QT-NV-01: không xóa nhân viên; chuyển Đã nghỉ'); END;
CREATE TRIGGER trg_xoa_tai_khoan          BEFORE DELETE ON tai_khoan          BEGIN SELECT RAISE(ABORT, 'QT-NV-01: không xóa tài khoản; khóa tài khoản'); END;
CREATE TRIGGER trg_xoa_ban                BEFORE DELETE ON ban                BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa bàn; đặt dang_dung = 0'); END;
CREATE TRIGGER trg_xoa_luot_truc_may      BEFORE DELETE ON luot_truc_may      BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa lượt trực máy'); END;
CREATE TRIGGER trg_xoa_ds_ban_chay        BEFORE DELETE ON ds_ban_chay        BEGIN SELECT RAISE(ABORT, 'QT-BC-06: không xóa danh sách bán chạy đã lập'); END;
CREATE TRIGGER trg_xoa_tai_khoan_khach    BEFORE DELETE ON tai_khoan_khach    BEGIN SELECT RAISE(ABORT, 'QT-KQ-01: không xóa dòng tài khoản khách; ẩn danh và chuyển Đã xóa'); END;

-- Chứng từ, lịch sử, nhật ký: không xóa
CREATE TRIGGER trg_xoa_anh_xac_nhan_decor BEFORE DELETE ON anh_xac_nhan_decor BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa ảnh xác nhận decor'); END;
CREATE TRIGGER trg_xoa_chinh_sach_diem    BEFORE DELETE ON chinh_sach_diem    BEGIN SELECT RAISE(ABORT, 'F1.8.7: không xóa chính sách điểm; ban hành chính sách mới'); END;
CREATE TRIGGER trg_xoa_danh_sach_dong_quan BEFORE DELETE ON danh_sach_dong_quan BEGIN SELECT RAISE(ABORT, 'QT-NV-04: không xóa danh sách đóng quán'); END;
CREATE TRIGGER trg_xoa_dong_dong_quan     BEFORE DELETE ON dong_dong_quan     BEGIN SELECT RAISE(ABORT, 'QT-NV-04: không xóa dòng danh sách đóng quán'); END;
CREATE TRIGGER trg_xoa_dong_dot_phat      BEFORE DELETE ON dong_dot_phat      BEGIN SELECT RAISE(ABORT, 'F1.8.9: không xóa dòng đợt phát voucher'); END;
CREATE TRIGGER trg_xoa_dong_ds_ban_chay   BEFORE DELETE ON dong_ds_ban_chay   BEGIN SELECT RAISE(ABORT, 'QT-BC-06: không xóa danh sách bán chạy đã lập'); END;
CREATE TRIGGER trg_xoa_dong_order_tach    BEFORE DELETE ON dong_order_tach    BEGIN SELECT RAISE(ABORT, 'QT-BG-05: không xóa liên kết dòng tách'); END;
CREATE TRIGGER trg_xoa_dot_phat_voucher   BEFORE DELETE ON dot_phat_voucher   BEGIN SELECT RAISE(ABORT, 'F1.8.9: không xóa đợt phát voucher'); END;
CREATE TRIGGER trg_xoa_ghi_chu_bao_cao    BEFORE DELETE ON ghi_chu_bao_cao    BEGIN SELECT RAISE(ABORT, 'QT-BC-04: không xóa ghi chú phát sinh của báo cáo ngày'); END;
CREATE TRIGGER trg_xoa_hang_muc_decor     BEFORE DELETE ON hang_muc_decor     BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa hạng mục việc decor'); END;
CREATE TRIGGER trg_xoa_lich_su_hang       BEFORE DELETE ON lich_su_hang       BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa lịch sử hạng'); END;
CREATE TRIGGER trg_xoa_lo_hang            BEFORE DELETE ON lo_hang            BEGIN SELECT RAISE(ABORT, 'QT-KH-07: không xóa lô hàng'); END;
CREATE TRIGGER trg_xoa_nguong_hang        BEFORE DELETE ON nguong_hang        BEGIN SELECT RAISE(ABORT, 'F1.8.7: không xóa ngưỡng hạng; ban hành chính sách mới'); END;
CREATE TRIGGER trg_xoa_nhat_ky_het_ton    BEFORE DELETE ON nhat_ky_het_ton    BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa nhật ký hết tồn'); END;
CREATE TRIGGER trg_xoa_nhat_ky_trang_thai_mon BEFORE DELETE ON nhat_ky_trang_thai_mon BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa nhật ký trạng thái món'); END;
CREATE TRIGGER trg_xoa_phieu_de_nghi_nhap BEFORE DELETE ON phieu_de_nghi_nhap BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa phiếu đề nghị nhập; đổi sang Hủy'); END;
CREATE TRIGGER trg_xoa_viec_decor         BEFORE DELETE ON viec_decor         BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa việc decor'); END;

-- Danh mục có cờ dang_dung, hạng, vai trò, tham số: không xóa (thiết kế 1.4)
CREATE TRIGGER trg_xoa_chuong_trinh_giam_gia BEFORE DELETE ON chuong_trinh_giam_gia BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa chương trình giảm giá; đặt dang_dung = 0'); END;
CREATE TRIGGER trg_xoa_goi_decor          BEFORE DELETE ON goi_decor          BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa gói decor; đặt dang_dung = 0'); END;
CREATE TRIGGER trg_xoa_hang_thanh_vien    BEFORE DELETE ON hang_thanh_vien    BEGIN SELECT RAISE(ABORT, 'QT-KQ-04: không xóa hạng thành viên'); END;
CREATE TRIGGER trg_xoa_khu_vuc            BEFORE DELETE ON khu_vuc            BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa khu vực; đặt dang_dung = 0'); END;
CREATE TRIGGER trg_xoa_mau_voucher        BEFORE DELETE ON mau_voucher        BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa mẫu voucher; đặt dang_dung = 0'); END;
CREATE TRIGGER trg_xoa_nha_cung_cap       BEFORE DELETE ON nha_cung_cap       BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa nhà cung cấp; đặt dang_dung = 0'); END;
CREATE TRIGGER trg_xoa_phu_kien_decor     BEFORE DELETE ON phu_kien_decor     BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa phụ kiện decor; đặt dang_dung = 0'); END;
CREATE TRIGGER trg_xoa_phu_thu            BEFORE DELETE ON phu_thu            BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa phụ thu; đặt dang_dung = 0'); END;
CREATE TRIGGER trg_xoa_phuong_thuc_tt     BEFORE DELETE ON phuong_thuc_tt     BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa phương thức thanh toán; đặt dang_dung = 0'); END;
-- Tham số sửa ở F1.0.6, chỉ chủ quán, mỗi lần sửa ghi nhật ký (NFR-03, NFR-07, KT-30)
CREATE TRIGGER trg_tham_so_sua BEFORE UPDATE ON tham_so
BEGIN
    SELECT RAISE(ABORT, 'NFR-07: không đổi mã, kiểu của tham số')
     WHERE NEW.ma <> OLD.ma OR NEW.kieu <> OLD.kieu;
    SELECT RAISE(ABORT, 'F1.0.6: chỉ chủ quán sửa tham số, có ghi người sửa và giờ sửa')
     WHERE NEW.gia_tri <> OLD.gia_tri
       AND (NEW.sua_luc IS NULL OR NEW.sua_luc <= coalesce(OLD.sua_luc, '')
            OR NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.sua_boi AND vai_tro = 'CHU_QUAN'));
END;

CREATE TRIGGER trg_tham_so_nhat_ky AFTER UPDATE OF gia_tri ON tham_so WHEN NEW.gia_tri <> OLD.gia_tri
BEGIN
    INSERT INTO nhat_ky_thao_tac (thoi_diem, nhan_vien_id, bang, ban_ghi_id, hanh_dong, du_lieu_cu, du_lieu_moi)
    VALUES (NEW.sua_luc, NEW.sua_boi, 'tham_so', NEW.rowid, 'Sửa',
            json_object('ma', OLD.ma, 'gia_tri', OLD.gia_tri), json_object('ma', NEW.ma, 'gia_tri', NEW.gia_tri));
END;

CREATE TRIGGER trg_xoa_tham_so            BEFORE DELETE ON tham_so            BEGIN SELECT RAISE(ABORT, 'NFR-07: không xóa tham số; trigger và ứng dụng đọc tham số theo mã'); END;
CREATE TRIGGER trg_xoa_thiet_bi           BEFORE DELETE ON thiet_bi           BEGIN SELECT RAISE(ABORT, 'NFR-02: không xóa thiết bị; đặt dang_dung = 0'); END;
CREATE TRIGGER trg_xoa_vai_tro            BEFORE DELETE ON vai_tro            BEGIN SELECT RAISE(ABORT, 'QT-NV-01: không xóa vai trò'); END;

-- Xóa có điều kiện: chỉ khi chứng từ còn nháp, chưa dùng hoặc chưa chốt
CREATE TRIGGER trg_xoa_bao_cao_ngay_pttt BEFORE DELETE ON bao_cao_ngay_pttt
WHEN (SELECT trang_thai FROM bao_cao_ngay WHERE ngay_kd = OLD.ngay_kd) = 'Đã chốt'
BEGIN SELECT RAISE(ABORT, 'QT-BC-04: báo cáo ngày đã chốt không xóa số liệu'); END;
CREATE TRIGGER trg_xoa_lich_ca_tuan BEFORE DELETE ON lich_ca_tuan WHEN OLD.trang_thai <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'F1.6.2: chỉ xóa lịch ca tuần còn nháp'); END;
CREATE TRIGGER trg_xoa_phieu_dang_ky_ca BEFORE DELETE ON phieu_dang_ky_ca WHEN OLD.trang_thai <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'F1.6.10: phiếu đăng ký ca đã gửi không xóa'); END;
CREATE TRIGGER trg_xoa_dong_dang_ky_ca BEFORE DELETE ON dong_dang_ky_ca
WHEN (SELECT trang_thai FROM phieu_dang_ky_ca WHERE id = OLD.phieu_dang_ky_ca_id) <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'F1.6.10: phiếu đăng ký ca đã gửi không xóa dòng'); END;
CREATE TRIGGER trg_xoa_dong_de_nghi_nhap BEFORE DELETE ON dong_de_nghi_nhap
WHEN (SELECT trang_thai FROM phieu_de_nghi_nhap WHERE id = OLD.phieu_de_nghi_nhap_id) <> 'Mới'
BEGIN SELECT RAISE(ABORT, 'F1.4.3: phiếu đề nghị nhập đã đặt hàng không xóa dòng'); END;
CREATE TRIGGER trg_xoa_phan_cong_decor BEFORE DELETE ON phan_cong_decor
WHEN (SELECT thoi_diem_hoan_tat FROM viec_decor WHERE id = OLD.viec_decor_id) IS NOT NULL
BEGIN SELECT RAISE(ABORT, 'QT-BG-12: việc decor đã hoàn tất không đổi phân công'); END;
CREATE TRIGGER trg_xoa_yc_decor_phu_kien BEFORE DELETE ON yc_decor_phu_kien
WHEN (SELECT trang_thai FROM yeu_cau_decor WHERE id = OLD.yeu_cau_decor_id) <> 'Chờ cọc'
BEGIN SELECT RAISE(ABORT, 'QT-BG-10: đã thu cọc, bỏ phụ kiện bằng cách sửa yêu cầu decor có ghi lịch sử'); END;
CREATE TRIGGER trg_xoa_ctgg_nhom_mon BEFORE DELETE ON ctgg_nhom_mon
WHEN EXISTS (SELECT 1 FROM hoa_don WHERE chuong_trinh_giam_gia_id = OLD.chuong_trinh_giam_gia_id)
BEGIN SELECT RAISE(ABORT, 'F1.5.10: chương trình đã áp vào hóa đơn, không đổi phạm vi; lập chương trình mới'); END;
CREATE TRIGGER trg_xoa_ctgg_mon BEFORE DELETE ON ctgg_mon
WHEN EXISTS (SELECT 1 FROM hoa_don WHERE chuong_trinh_giam_gia_id = OLD.chuong_trinh_giam_gia_id)
BEGIN SELECT RAISE(ABORT, 'F1.5.10: chương trình đã áp vào hóa đơn, không đổi phạm vi; lập chương trình mới'); END;

-- =====================================================================
-- INDEX: CỘT KHÓA NGOẠI CHƯA CÓ INDEX (KT-58)
-- Tra cứu theo cha (dòng của một hóa đơn, một phiếu...) và kiểm khóa ngoại khi xóa cha không quét cả bảng.
-- Bỏ qua tao_boi, sua_boi và cột trỏ nhan_vien: ít tra, không xóa nhân viên.
-- =====================================================================
CREATE INDEX ix_anh_xac_nhan_decor_viec_decor_id ON anh_xac_nhan_decor(viec_decor_id);
CREATE INDEX ix_ban_khu_vuc_id ON ban(khu_vuc_id);
CREATE INDEX ix_ban_lien_ke_ban_lien_ke_id ON ban_lien_ke(ban_lien_ke_id);
CREATE INDEX ix_bao_cao_ngay_pttt_phuong_thuc_tt_id ON bao_cao_ngay_pttt(phuong_thuc_tt_id);
CREATE INDEX ix_ca_lam_viec_vi_tri_id ON ca_lam_viec(vi_tri_id);
CREATE INDEX ix_ctgg_mon_mon_id ON ctgg_mon(mon_id);
CREATE INDEX ix_ctgg_nhom_mon_nhom_mon_id ON ctgg_nhom_mon(nhom_mon_id);
CREATE INDEX ix_dat_ban_goi_decor_mong_muon_id ON dat_ban(goi_decor_mong_muon_id);
CREATE INDEX ix_dat_ban_khu_vuc_mong_muon_id ON dat_ban(khu_vuc_mong_muon_id);
CREATE INDEX ix_dat_ban_tai_khoan_khach_id ON dat_ban(tai_khoan_khach_id);
CREATE INDEX ix_de_nghi_giam_gia_don_goi_mon_id ON de_nghi_giam_gia(don_goi_mon_id);
CREATE INDEX ix_dieu_chuyen_trong_ca_khu_vuc_moi_id ON dieu_chuyen_trong_ca(khu_vuc_moi_id);
CREATE INDEX ix_dieu_chuyen_trong_ca_khu_vuc_cu_id ON dieu_chuyen_trong_ca(khu_vuc_cu_id);
CREATE INDEX ix_dieu_chuyen_trong_ca_phan_ca_id ON dieu_chuyen_trong_ca(phan_ca_id);
CREATE INDEX ix_dinh_bien_vi_tri_id ON dinh_bien(vi_tri_id);
CREATE INDEX ix_dinh_muc_nguyen_lieu_id ON dinh_muc(nguyen_lieu_id);
CREATE INDEX ix_don_goi_mon_tach_tu_order_id ON don_goi_mon(tach_tu_order_id);
CREATE INDEX ix_don_goi_mon_gop_vao_order_id ON don_goi_mon(gop_vao_order_id);
CREATE INDEX ix_dong_chot_ca_phuong_thuc_tt_id ON dong_chot_ca(phuong_thuc_tt_id);
CREATE INDEX ix_dong_dang_ky_ca_ca_lam_viec_id ON dong_dang_ky_ca(ca_lam_viec_id);
CREATE INDEX ix_dong_de_nghi_nhap_nguyen_lieu_id ON dong_de_nghi_nhap(nguyen_lieu_id);
CREATE INDEX ix_dong_dieu_chinh_dong_xuat_id ON dong_dieu_chinh(dong_xuat_id);
CREATE INDEX ix_dong_dieu_chinh_dong_nhap_id ON dong_dieu_chinh(dong_nhap_id);
CREATE INDEX ix_dong_dieu_chinh_phieu_dieu_chinh_id ON dong_dieu_chinh(phieu_dieu_chinh_id);
CREATE INDEX ix_dong_dot_phat_tai_khoan_khach_id ON dong_dot_phat(tai_khoan_khach_id);
CREATE INDEX ix_dong_ds_ban_chay_mon_id ON dong_ds_ban_chay(mon_id);
CREATE INDEX ix_dong_hoan_dong_hoa_don_id ON dong_hoan(dong_hoa_don_id);
CREATE INDEX ix_dong_hoan_phieu_hoan_tien_id ON dong_hoan(phieu_hoan_tien_id);
CREATE INDEX ix_dong_kiem_ke_lo ON dong_kiem_ke(nguyen_lieu_id, ma_lo);
CREATE INDEX ix_dong_kiem_ke_bien_ban_kiem_ke_id ON dong_kiem_ke(bien_ban_kiem_ke_id);
CREATE INDEX ix_dong_nhap_nguyen_lieu_id ON dong_nhap(nguyen_lieu_id);
CREATE INDEX ix_dong_nhap_phieu_nhap_id ON dong_nhap(phieu_nhap_id);
CREATE INDEX ix_dong_order_tai_khoan_khach_id ON dong_order(tai_khoan_khach_id);
CREATE INDEX ix_dong_order_mon_id ON dong_order(mon_id);
CREATE INDEX ix_dong_order_tach_tach_tu_dong_id ON dong_order_tach(tach_tu_dong_id);
CREATE INDEX ix_dong_xuat_lo ON dong_xuat(nguyen_lieu_id, ma_lo);
CREATE INDEX ix_dong_xuat_phieu_xuat_id ON dong_xuat(phieu_xuat_id);
CREATE INDEX ix_dot_phat_voucher_dk_hang_tu_id ON dot_phat_voucher(dk_hang_tu_id);
CREATE INDEX ix_dot_phat_voucher_mau_voucher_id ON dot_phat_voucher(mau_voucher_id);
CREATE INDEX ix_ghi_chu_bao_cao_ngay_kd ON ghi_chu_bao_cao(ngay_kd);
CREATE INDEX ix_gia_ban_mon_id ON gia_ban(mon_id);
CREATE INDEX ix_giao_dich_kho_dong_hoan_id ON giao_dich_kho(dong_hoan_id);
CREATE INDEX ix_giao_dich_kho_huy_mon_id ON giao_dich_kho(huy_mon_id);
CREATE INDEX ix_giao_dich_kho_dong_hoa_don_id ON giao_dich_kho(dong_hoa_don_id);
CREATE INDEX ix_hoa_don_phan_ca_id ON hoa_don(phan_ca_id);
CREATE INDEX ix_hoa_don_chuong_trinh_giam_gia_id ON hoa_don(chuong_trinh_giam_gia_id);
CREATE INDEX ix_huy_mon_dong_order_id ON huy_mon(dong_order_id);
CREATE INDEX ix_khoan_thanh_toan_phuong_thuc_tt_id ON khoan_thanh_toan(phuong_thuc_tt_id);
CREATE INDEX ix_khoan_thanh_toan_hoa_don_id ON khoan_thanh_toan(hoa_don_id);
CREATE INDEX ix_lich_su_ban_order_order_lien_quan_id ON lich_su_ban_order(order_lien_quan_id);
CREATE INDEX ix_lich_su_ban_order_ban_den_id ON lich_su_ban_order(ban_den_id);
CREATE INDEX ix_lich_su_ban_order_ban_tu_id ON lich_su_ban_order(ban_tu_id);
CREATE INDEX ix_lich_su_ban_order_don_goi_mon_id ON lich_su_ban_order(don_goi_mon_id);
CREATE INDEX ix_lich_su_doi_decor_yeu_cau_decor_id ON lich_su_doi_decor(yeu_cau_decor_id);
CREATE INDEX ix_lich_su_hang_hang_moi_id ON lich_su_hang(hang_moi_id);
CREATE INDEX ix_lich_su_hang_hang_cu_id ON lich_su_hang(hang_cu_id);
CREATE INDEX ix_ma_xac_nhan_sms_dat_ban_id ON ma_xac_nhan_sms(dat_ban_id);
CREATE INDEX ix_mon_nhom_mon_id ON mon(nhom_mon_id);
CREATE INDEX ix_ncc_nguyen_lieu_nguyen_lieu_id ON ncc_nguyen_lieu(nguyen_lieu_id);
CREATE INDEX ix_ngay_le_phu_thu_id ON ngay_le(phu_thu_id);
CREATE INDEX ix_nguong_hang_mau_voucher_len_hang_id ON nguong_hang(mau_voucher_len_hang_id);
CREATE INDEX ix_nguong_hang_hang_thanh_vien_id ON nguong_hang(hang_thanh_vien_id);
CREATE INDEX ix_nhan_vien_vi_tri_id ON nhan_vien(vi_tri_id);
CREATE INDEX ix_nhat_ky_goi_bi_chan_mon_id ON nhat_ky_goi_bi_chan(mon_id);
CREATE INDEX ix_nhat_ky_goi_bi_chan_don_goi_mon_id ON nhat_ky_goi_bi_chan(don_goi_mon_id);
CREATE INDEX ix_nhat_ky_het_ton_nguyen_lieu_id ON nhat_ky_het_ton(nguyen_lieu_id);
CREATE INDEX ix_nhat_ky_thao_tac_tai_khoan_id ON nhat_ky_thao_tac(tai_khoan_id);
CREATE INDEX ix_nhat_ky_trang_thai_mon_mon_id ON nhat_ky_trang_thai_mon(mon_id);
CREATE INDEX ix_phan_ca_khu_vuc_id ON phan_ca(khu_vuc_id);
CREATE INDEX ix_phan_ca_vi_tri_id ON phan_ca(vi_tri_id);
CREATE INDEX ix_phan_ca_ca_lam_viec_id ON phan_ca(ca_lam_viec_id);
CREATE INDEX ix_phan_quyen_vai_tro_id ON phan_quyen(vai_tro_id);
CREATE INDEX ix_phieu_dieu_chinh_phieu_xuat_id ON phieu_dieu_chinh(phieu_xuat_id);
CREATE INDEX ix_phieu_dieu_chinh_phieu_nhap_id ON phieu_dieu_chinh(phieu_nhap_id);
CREATE INDEX ix_phieu_doi_ca_phan_ca_nhan_id ON phieu_doi_ca(phan_ca_nhan_id);
CREATE INDEX ix_phieu_doi_ca_phan_ca_xin_id ON phieu_doi_ca(phan_ca_xin_id);
CREATE INDEX ix_phieu_hoan_coc_phan_ca_id ON phieu_hoan_coc(phan_ca_id);
CREATE INDEX ix_phieu_hoan_coc_phuong_thuc_tt_id ON phieu_hoan_coc(phuong_thuc_tt_id);
CREATE INDEX ix_phieu_hoan_tien_phan_ca_id ON phieu_hoan_tien(phan_ca_id);
CREATE INDEX ix_phieu_hoan_tien_phuong_thuc_tt_id ON phieu_hoan_tien(phuong_thuc_tt_id);
CREATE INDEX ix_phieu_hoan_tien_hoa_don_id ON phieu_hoan_tien(hoa_don_id);
CREATE INDEX ix_phieu_nhap_nha_cung_cap_id ON phieu_nhap(nha_cung_cap_id);
CREATE INDEX ix_phieu_thu_coc_hoa_don_id ON phieu_thu_coc(hoa_don_id);
CREATE INDEX ix_phieu_thu_coc_phan_ca_id ON phieu_thu_coc(phan_ca_id);
CREATE INDEX ix_phieu_thu_coc_phuong_thuc_tt_id ON phieu_thu_coc(phuong_thuc_tt_id);
CREATE INDEX ix_phieu_thu_coc_yeu_cau_decor_id ON phieu_thu_coc(yeu_cau_decor_id);
CREATE INDEX ix_phieu_xuat_viec_decor_id ON phieu_xuat(viec_decor_id);
CREATE INDEX ix_phieu_xuat_phieu_nhap_id ON phieu_xuat(phieu_nhap_id);
CREATE INDEX ix_phieu_nhap_phieu_de_nghi_nhap_id ON phieu_nhap(phieu_de_nghi_nhap_id);
CREATE INDEX ix_yc_decor_phu_kien_nguyen_lieu_id ON yc_decor_phu_kien(nguyen_lieu_id);
CREATE INDEX ix_phieu_xuat_nha_cung_cap_id ON phieu_xuat(nha_cung_cap_id);
CREATE INDEX ix_phu_kien_decor_nguyen_lieu_id ON phu_kien_decor(nguyen_lieu_id);
CREATE INDEX ix_tai_khoan_vai_tro_id ON tai_khoan(vai_tro_id);
CREATE INDEX ix_tai_khoan_khach_hang_thanh_vien_id ON tai_khoan_khach(hang_thanh_vien_id);
CREATE INDEX ix_thiet_bi_tai_khoan_id ON thiet_bi(tai_khoan_id);
CREATE INDEX ix_thong_bao_tai_khoan_khach_id ON thong_bao(tai_khoan_khach_id);
CREATE INDEX ix_tra_lai_do_uong_dong_order_id ON tra_lai_do_uong(dong_order_id);
CREATE INDEX ix_vat_tu_goi_nguyen_lieu_id ON vat_tu_goi(nguyen_lieu_id);
CREATE INDEX ix_vi_tri_nhan_may_vi_tri_id ON vi_tri_nhan_may(vi_tri_id);
CREATE INDEX ix_voucher_mau_voucher_id ON voucher(mau_voucher_id);
CREATE INDEX ix_yc_decor_phu_kien_phu_kien_decor_id ON yc_decor_phu_kien(phu_kien_decor_id);
CREATE INDEX ix_yc_decor_phu_kien_yeu_cau_decor_id ON yc_decor_phu_kien(yeu_cau_decor_id);
CREATE INDEX ix_yeu_cau_decor_goi_decor_id ON yeu_cau_decor(goi_decor_id);
