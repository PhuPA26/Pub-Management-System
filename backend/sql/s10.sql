-- =====================================================================
-- S10. Bảng, trigger mới để sửa các lỗi vô lý thực tế (docs/kiem-tra/bao-cao-loi-vo-ly-thuc-te.md)
--
-- bo_sung_csdl.nang_cap() đọc file này: đối tượng nào CSDL chưa có thì tạo, nên dùng chung cho CSDL tạo mới
-- và CSDL đang có dữ liệu. Mỗi câu lệnh tạo đúng một đối tượng.
-- =====================================================================

-- VL-08: khách ăn xong bỏ về không trả tiền. Phục vụ hoặc thu ngân báo, quản lý ca duyệt rồi order mới đóng (QT-HD-12)
CREATE TABLE phieu_khach_bo_ve (
    id                  INTEGER PRIMARY KEY,
    don_goi_mon_id      INTEGER NOT NULL REFERENCES don_goi_mon(id),
    nguoi_bao_id        INTEGER NOT NULL REFERENCES nhan_vien(id),
    thoi_diem_bao       TEXT NOT NULL,
    ly_do               TEXT NOT NULL,
    trang_thai          TEXT NOT NULL DEFAULT 'Chờ duyệt' CHECK (trang_thai IN ('Chờ duyệt', 'Đã duyệt', 'Từ chối', 'Đã hủy')),
    nguoi_duyet_id      INTEGER REFERENCES nhan_vien(id),
    thoi_diem_duyet     TEXT,
    ly_do_tu_choi       TEXT,
    so_tien             INTEGER CHECK (so_tien >= 0),          -- tiền món đã làm mà không thu được, chụp lúc duyệt
    CHECK (trang_thai NOT IN ('Đã duyệt', 'Từ chối')
           OR (nguoi_duyet_id IS NOT NULL AND thoi_diem_duyet IS NOT NULL AND nguoi_duyet_id <> nguoi_bao_id)),
    CHECK ((trang_thai = 'Đã duyệt') = (so_tien IS NOT NULL)),
    CHECK ((trang_thai = 'Từ chối') = (ly_do_tu_choi IS NOT NULL)),
    CHECK (datetime(thoi_diem_bao) IS thoi_diem_bao),
    CHECK (datetime(thoi_diem_duyet) IS thoi_diem_duyet)
) STRICT;

CREATE UNIQUE INDEX ux_khach_bo_ve_order ON phieu_khach_bo_ve (don_goi_mon_id) WHERE trang_thai IN ('Chờ duyệt', 'Đã duyệt');

CREATE TRIGGER trg_khach_bo_ve_khoa BEFORE UPDATE ON phieu_khach_bo_ve
WHEN OLD.trang_thai <> 'Chờ duyệt'
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-12: phiếu khách bỏ về đã xử lý không sửa');
END;

CREATE TRIGGER trg_khach_bo_ve_duyet BEFORE UPDATE OF trang_thai ON phieu_khach_bo_ve
WHEN NEW.trang_thai IN ('Đã duyệt', 'Từ chối')
 AND NOT EXISTS (SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = NEW.nguoi_duyet_id
                  AND vai_tro IN ('QUAN_LY_CA', 'CHU_QUAN'))
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-12: khách bỏ về không trả tiền do quản lý ca duyệt');
END;

CREATE TRIGGER trg_xoa_phieu_khach_bo_ve BEFORE DELETE ON phieu_khach_bo_ve
BEGIN
    SELECT RAISE(ABORT, 'NFR-03: không xóa phiếu khách bỏ về');
END;

-- Order đóng mà không thanh toán: chỉ khi không còn món phải tính tiền; khách bỏ về thì phải có phiếu đã duyệt
CREATE TRIGGER trg_order_dong_khong_tra BEFORE UPDATE OF trang_thai ON don_goi_mon
WHEN NEW.trang_thai = 'Đã đóng' AND OLD.trang_thai = 'Đang mở'
 AND NEW.ly_do_dong IN ('Khách đi, chưa gọi món', 'Khách bỏ về không trả tiền')
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-10: còn hóa đơn Tạm của order, chưa đóng được')
     WHERE EXISTS (SELECT 1 FROM hoa_don WHERE don_goi_mon_id = NEW.id AND trang_thai = 'Tạm');
    SELECT RAISE(ABORT, 'QT-HD-10: order còn món phải tính tiền')
     WHERE EXISTS (SELECT 1 FROM v_dong_order_chua_tinh_tien WHERE don_goi_mon_id = NEW.id);
    SELECT RAISE(ABORT, 'QT-HD-12: khách bỏ về không trả tiền phải có phiếu quản lý ca đã duyệt')
     WHERE NEW.ly_do_dong = 'Khách bỏ về không trả tiền'
       AND NOT EXISTS (SELECT 1 FROM phieu_khach_bo_ve WHERE don_goi_mon_id = NEW.id AND trang_thai = 'Đã duyệt');
END;

-- Order đóng theo cách khác (khách quay lại trả tiền, gộp bàn) thì phiếu đang chờ hết tác dụng
CREATE TRIGGER trg_order_dong_huy_phieu_bo_ve AFTER UPDATE OF trang_thai ON don_goi_mon
WHEN NEW.trang_thai = 'Đã đóng' AND OLD.trang_thai = 'Đang mở'
BEGIN
    UPDATE phieu_khach_bo_ve SET trang_thai = 'Đã hủy' WHERE don_goi_mon_id = NEW.id AND trang_thai = 'Chờ duyệt';
END;

-- VL-07: tiền đầu ca do quản lý ca giao, thu ngân đếm rồi xác nhận; phiếu chốt ca lấy số này (QT-HD-07)
CREATE TABLE tien_dau_ca (
    id                  INTEGER PRIMARY KEY,
    phan_ca_id          INTEGER NOT NULL UNIQUE REFERENCES phan_ca(id),
    so_tien             INTEGER NOT NULL CHECK (so_tien >= 0),
    nguoi_giao_id       INTEGER NOT NULL REFERENCES nhan_vien(id),
    thoi_diem_giao      TEXT NOT NULL,
    thoi_diem_xac_nhan  TEXT,                                  -- thu ngân của ca xác nhận đã đếm đủ
    CHECK (datetime(thoi_diem_giao) IS thoi_diem_giao),
    CHECK (datetime(thoi_diem_xac_nhan) IS thoi_diem_xac_nhan)
) STRICT;

CREATE TRIGGER trg_tien_dau_ca_khoa BEFORE UPDATE ON tien_dau_ca
WHEN OLD.thoi_diem_xac_nhan IS NOT NULL
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-07: thu ngân đã xác nhận tiền đầu ca, không sửa');
END;

CREATE TRIGGER trg_xoa_tien_dau_ca BEFORE DELETE ON tien_dau_ca
BEGIN
    SELECT RAISE(ABORT, 'NFR-03: không xóa tiền đầu ca đã giao');
END;

-- VL-19: duyệt xong thu ngân mới chi. Chi từ ca nào thì trừ vào ca đó, nên ca đó phải chưa chốt (QT-HD-05, 07)
CREATE TRIGGER trg_hoan_tien_chi BEFORE UPDATE OF thoi_diem_chi ON phieu_hoan_tien
WHEN NEW.thoi_diem_chi IS NOT NULL AND EXISTS (SELECT 1 FROM phieu_chot_ca WHERE phan_ca_id = NEW.phan_ca_id
                                                       AND thoi_diem_chot <= NEW.thoi_diem_chi)
BEGIN
    SELECT RAISE(ABORT, 'QT-HD-07: ca đã chốt, không hoàn tiền từ ca này');
END;
