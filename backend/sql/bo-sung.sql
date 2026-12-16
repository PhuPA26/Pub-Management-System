-- =====================================================================
-- Thay đổi schema của backend (docs/design/thiet-ke-backend.md, mục 7)
--
-- Chạy SAU db/schema.sql và TRƯỚC db/seed.sql (tao_csdl.py làm việc này).
-- Không sửa db/schema.sql của nhánh database: khi Người 1 duyệt, các khối
-- dưới đây được chuyển vào schema.sql và file này bỏ đi.
--
-- Phần S1 đổi 8 chỗ đang lấy giờ thật trong view và trigger sang v_bay_gio
-- do Python làm (app/chung/bo_sung_csdl.py), vì phải chép lại định nghĩa
-- view, trigger hiện có trong schema.
-- =====================================================================

-- ---------------------------------------------------------------------
-- S1. Đồng hồ giả lập (mục 7.1)
-- ---------------------------------------------------------------------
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

-- ---------------------------------------------------------------------
-- S2. Lần chạy việc tự động (mục 7.2)
-- ---------------------------------------------------------------------
CREATE TABLE lan_chay_viec (
    id              INTEGER PRIMARY KEY,
    ma_viec         TEXT NOT NULL,
    ky              TEXT NOT NULL,
    kich_hoat       TEXT NOT NULL CHECK (kich_hoat IN ('Tự động', 'Bấm tay')),
    nhan_vien_id    INTEGER REFERENCES nhan_vien(id),
    bat_dau         TEXT NOT NULL,
    ket_thuc        TEXT,
    trang_thai      TEXT NOT NULL CHECK (trang_thai IN ('Đang chạy', 'Xong', 'Lỗi')),
    so_ban_ghi      INTEGER,
    ket_qua         TEXT,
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

-- ---------------------------------------------------------------------
-- S3. Cho xóa bản ghi nháp (mục 7.3)
-- ---------------------------------------------------------------------
DROP TRIGGER trg_xoa_phieu_ban_hanh_gia;
CREATE TRIGGER trg_xoa_phieu_ban_hanh_gia BEFORE DELETE ON phieu_ban_hanh_gia
WHEN OLD.trang_thai <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'QT-TD-01: không xóa phiếu ban hành giá đã ban hành'); END;

DROP TRIGGER trg_xoa_gia_ban;
CREATE TRIGGER trg_xoa_gia_ban BEFORE DELETE ON gia_ban
WHEN (SELECT trang_thai FROM phieu_ban_hanh_gia WHERE id = OLD.phieu_ban_hanh_gia_id) <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'QT-TD-01: không xóa giá cũ; ban hành giá mới'); END;

DROP TRIGGER trg_xoa_dinh_muc;
CREATE TRIGGER trg_xoa_dinh_muc BEFORE DELETE ON dinh_muc
WHEN OLD.trang_thai <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'QT-TD-02: không xóa định mức; ghi hieu_luc_den'); END;

DROP TRIGGER trg_xoa_phieu_de_nghi_nhap;
CREATE TRIGGER trg_xoa_phieu_de_nghi_nhap BEFORE DELETE ON phieu_de_nghi_nhap
WHEN OLD.trang_thai <> 'Mới'
BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa đề nghị nhập đã xử lý'); END;

DROP TRIGGER trg_xoa_dong_de_nghi_nhap;
CREATE TRIGGER trg_xoa_dong_de_nghi_nhap BEFORE DELETE ON dong_de_nghi_nhap
WHEN (SELECT trang_thai FROM phieu_de_nghi_nhap WHERE id = OLD.phieu_de_nghi_nhap_id) <> 'Mới'
BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa dòng đề nghị nhập đã xử lý'); END;

DROP TRIGGER trg_xoa_phieu_nhap;
CREATE TRIGGER trg_xoa_phieu_nhap BEFORE DELETE ON phieu_nhap
WHEN OLD.trang_thai <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa phiếu nhập; lập phiếu điều chỉnh'); END;

DROP TRIGGER trg_xoa_dong_nhap;
CREATE TRIGGER trg_xoa_dong_nhap BEFORE DELETE ON dong_nhap
WHEN (SELECT trang_thai FROM phieu_nhap WHERE id = OLD.phieu_nhap_id) <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa dòng nhập đã ghi sổ; lập phiếu điều chỉnh'); END;

DROP TRIGGER trg_xoa_lo_hang;
CREATE TRIGGER trg_xoa_lo_hang BEFORE DELETE ON lo_hang
WHEN OLD.dong_nhap_id IS NULL
  OR (SELECT p.trang_thai FROM dong_nhap d JOIN phieu_nhap p ON p.id = d.phieu_nhap_id
       WHERE d.id = OLD.dong_nhap_id) <> 'Nháp'
  OR EXISTS (SELECT 1 FROM giao_dich_kho WHERE nguyen_lieu_id = OLD.nguyen_lieu_id AND ma_lo = OLD.ma_lo)
BEGIN SELECT RAISE(ABORT, 'QT-KH-07: không xóa lô hàng'); END;

DROP TRIGGER trg_xoa_dong_xuat;
CREATE TRIGGER trg_xoa_dong_xuat BEFORE DELETE ON dong_xuat
WHEN (SELECT trang_thai FROM phieu_xuat WHERE id = OLD.phieu_xuat_id) <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa dòng xuất'); END;

DROP TRIGGER trg_xoa_phieu_dieu_chinh;
CREATE TRIGGER trg_xoa_phieu_dieu_chinh BEFORE DELETE ON phieu_dieu_chinh
WHEN OLD.trang_thai <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa phiếu điều chỉnh'); END;

DROP TRIGGER trg_xoa_dong_dieu_chinh;
CREATE TRIGGER trg_xoa_dong_dieu_chinh BEFORE DELETE ON dong_dieu_chinh
WHEN (SELECT trang_thai FROM phieu_dieu_chinh WHERE id = OLD.phieu_dieu_chinh_id) <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa dòng điều chỉnh'); END;

DROP TRIGGER trg_xoa_phan_ca;
CREATE TRIGGER trg_xoa_phan_ca BEFORE DELETE ON phan_ca
WHEN coalesce((SELECT trang_thai FROM lich_ca_tuan
                WHERE tuan_bat_dau = date(OLD.ngay, '-6 days', 'weekday 1')), 'Nháp') <> 'Nháp'
  OR EXISTS (SELECT 1 FROM cham_cong WHERE phan_ca_id = OLD.id)
BEGIN SELECT RAISE(ABORT, 'NFR-03: không xóa dòng lịch ca; dùng phiếu đổi ca'); END;

DROP TRIGGER trg_xoa_phieu_dang_ky_ca;
CREATE TRIGGER trg_xoa_phieu_dang_ky_ca BEFORE DELETE ON phieu_dang_ky_ca
WHEN OLD.trang_thai <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'F1.6.10: không xóa phiếu đăng ký ca đã gửi'); END;

DROP TRIGGER trg_xoa_dong_dang_ky_ca;
CREATE TRIGGER trg_xoa_dong_dang_ky_ca BEFORE DELETE ON dong_dang_ky_ca
WHEN (SELECT trang_thai FROM phieu_dang_ky_ca WHERE id = OLD.phieu_dang_ky_ca_id) <> 'Nháp'
BEGIN SELECT RAISE(ABORT, 'F1.6.10: không xóa dòng của phiếu đăng ký ca đã gửi'); END;

DROP TRIGGER trg_xoa_dong_dong_quan;
CREATE TRIGGER trg_xoa_dong_dong_quan BEFORE DELETE ON dong_dong_quan
WHEN OLD.gio_xong IS NOT NULL
  OR (SELECT thoi_diem_khoa FROM danh_sach_dong_quan WHERE id = OLD.danh_sach_dong_quan_id) IS NOT NULL
BEGIN SELECT RAISE(ABORT, 'QT-NV-04: không xóa dòng danh sách đóng quán đã xong việc hoặc đã khóa'); END;

-- Xóa dòng nháp thì tính lại tổng của phiếu (cache, thiết kế CSDL 6.4)
CREATE TRIGGER trg_dong_nhap_tong_xoa AFTER DELETE ON dong_nhap
BEGIN
    UPDATE phieu_nhap SET tong_tien = (SELECT coalesce(sum(thanh_tien), 0) FROM v_dong_nhap
                                        WHERE phieu_nhap_id = OLD.phieu_nhap_id)
     WHERE id = OLD.phieu_nhap_id;
END;
CREATE TRIGGER trg_dong_xuat_tong_xoa AFTER DELETE ON dong_xuat
BEGIN
    UPDATE phieu_xuat SET tong_gia_tri = (SELECT coalesce(sum(gia_tri), 0) FROM v_dong_xuat
                                           WHERE phieu_xuat_id = OLD.phieu_xuat_id)
     WHERE id = OLD.phieu_xuat_id;
END;

-- ---------------------------------------------------------------------
-- S4. Kết quả nhận hàng của bếp, bar (mục 7.4)
-- ---------------------------------------------------------------------
ALTER TABLE dong_nhap ADD COLUMN ket_qua_nhan TEXT CHECK (ket_qua_nhan IN ('Đủ', 'Thiếu hoặc hỏng'));
ALTER TABLE dong_nhap ADD COLUMN ghi_chu_nhan TEXT;

CREATE TRIGGER trg_dong_nhap_nhan_hang BEFORE UPDATE OF nguoi_nhan_id, ket_qua_nhan, ghi_chu_nhan ON dong_nhap
BEGIN
    -- Dữ liệu cũ (seed) chỉ có người nhận: kết quả trống hiểu là nhận đủ. Backend luôn ghi cả hai.
    SELECT RAISE(ABORT, 'F1.4.4: kết quả nhận hàng phải kèm người nhận')
     WHERE NEW.ket_qua_nhan IS NOT NULL AND NEW.nguoi_nhan_id IS NULL;
    SELECT RAISE(ABORT, 'F1.4.4: báo thiếu hoặc hỏng phải ghi rõ thiếu, hỏng gì')
     WHERE NEW.ket_qua_nhan = 'Thiếu hoặc hỏng' AND NEW.ghi_chu_nhan IS NULL;
END;

-- ---------------------------------------------------------------------
-- S5. Thủ kho tự xác nhận phiếu trả nhà cung cấp (mục 7.5)
-- ---------------------------------------------------------------------
DROP TRIGGER trg_phieu_xuat_xac_nhan;
CREATE TRIGGER trg_phieu_xuat_xac_nhan BEFORE UPDATE OF trang_thai ON phieu_xuat
WHEN NEW.trang_thai = 'Đã xác nhận' AND NEW.loai <> 'Trả nhà cung cấp'
 AND NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_xac_nhan_id
                  AND vai_tro IN ('QUAN_LY_CA', 'CHU_QUAN'))
BEGIN
    SELECT RAISE(ABORT, 'QT-KH-10, 11, 12: phiếu hủy, phiếu xuất decor do quản lý ca xác nhận');
END;

-- ---------------------------------------------------------------------
-- S6. Ghi chú của quản lý ca trên báo cáo ngày (mục 7.6)
-- ---------------------------------------------------------------------
ALTER TABLE bao_cao_ngay ADD COLUMN ghi_chu_quan_ly TEXT;

DROP TRIGGER trg_bao_cao_ngay_khoa;
CREATE TRIGGER trg_bao_cao_ngay_khoa BEFORE UPDATE OF
    trang_thai, so_hoa_don, luot_khach, tam_tinh, giam_gia, phu_thu, phi_decor, hoan_tien, coc_bi_giu,
    gia_tri_huy_mon, gia_tri_huy_kho, gia_tri_chenh_kiem_ke, chenh_lech_chot_ca,
    thoi_diem_chot, nguoi_chot_id, ghi_chu_quan_ly ON bao_cao_ngay
WHEN OLD.trang_thai = 'Đã chốt'
BEGIN
    SELECT RAISE(ABORT, 'QT-BC-04: báo cáo ngày đã chốt không sửa; ghi phát sinh vào ngày phát sinh');
END;

-- ---------------------------------------------------------------------
-- S7. Mã OTP để khách không có tài khoản tra cứu đặt bàn (mục 20, F1.8.4, NFR-10)
-- Tra cứu theo số điện thoại phải có mã gửi về số đó. SQLite không sửa được CHECK, nên dựng lại bảng
-- (bảng chỉ chứa mã tạm, không có trigger, view hay khóa ngoại nào trỏ tới).
-- ---------------------------------------------------------------------
CREATE TABLE ma_xac_nhan_sms_moi (
    id              INTEGER PRIMARY KEY,
    sdt             TEXT NOT NULL,
    muc_dich        TEXT NOT NULL CHECK (muc_dich IN ('Đăng ký', 'Quên mật khẩu', 'Hủy đặt bàn', 'Tra cứu đặt bàn')),
    dat_ban_id      INTEGER REFERENCES dat_ban(id),
    ma_bam          TEXT NOT NULL,
    thoi_diem_gui   TEXT NOT NULL,
    het_han         TEXT NOT NULL,
    so_lan_thu      INTEGER NOT NULL DEFAULT 0 CHECK (so_lan_thu BETWEEN 0 AND 5),
    da_dung_luc     TEXT,
    CHECK ((muc_dich = 'Hủy đặt bàn') = (dat_ban_id IS NOT NULL)),
    CHECK (het_han > thoi_diem_gui),
    CHECK (datetime(thoi_diem_gui) IS thoi_diem_gui),
    CHECK (datetime(het_han) IS het_han),
    CHECK (datetime(da_dung_luc) IS da_dung_luc)
) STRICT;
INSERT INTO ma_xac_nhan_sms_moi SELECT * FROM ma_xac_nhan_sms;
DROP TABLE ma_xac_nhan_sms;
ALTER TABLE ma_xac_nhan_sms_moi RENAME TO ma_xac_nhan_sms;
CREATE INDEX ix_ma_sms ON ma_xac_nhan_sms (sdt, muc_dich, thoi_diem_gui);
CREATE INDEX ix_ma_xac_nhan_sms_dat_ban_id ON ma_xac_nhan_sms(dat_ban_id);
