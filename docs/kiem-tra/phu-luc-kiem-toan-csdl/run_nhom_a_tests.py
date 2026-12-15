"""Thử lại các lỗi nhóm A của báo cáo kiểm toán SQLite (KT-34…39, 51, 54…58, 66) trên schema đã sửa.
Mỗi ca chạy trên một bản sao trong bộ nhớ của CSDL, có PRAGMA foreign_keys = ON.
Ca "chặn" chỉ đạt khi bước cuối bị chặn VÀ thông báo lỗi chứa đúng chuỗi mong đợi (không nhận lỗi bất kỳ).
Cách chạy: python -I run_nhom_a_tests.py <đường dẫn quan_nhau.db> <đường dẫn db/ket-noi.sql>"""
import sqlite3
import sys

FIXTURE = [
    "INSERT INTO tai_khoan_khach(id,ma_thanh_vien,sdt,ho_ten,mat_khau_bam,dong_y_dieu_khoan_luc,kenh_tao,ngay_dang_ky,trang_thai,hang_thanh_vien_id) "
    "VALUES(9001,'TV-T1','0999999991','Khách A','x','2026-11-01 10:00:00','Tự đăng ký','2026-11-01 10:00:00','Hoạt động',(SELECT min(id) FROM hang_thanh_vien))",
    "INSERT INTO don_goi_mon(id,so_order,ngay_kd,ban_id,so_khach,thoi_diem_mo,nguoi_mo_id) VALUES(800,'OD-FIX','2026-11-15',(SELECT id FROM ban WHERE ma='B01'),4,'2026-11-15 19:00:00',5)",
    "INSERT INTO dong_order(id,don_goi_mon_id,mon_id,so_luong_goi,gia_luc_goi,nguoi_goi_id,thoi_diem_goi,han_ra_mon,trang_thai) VALUES(8001,800,2,3,65000,7,'2026-11-15 19:05:00','2026-11-15 19:15:00','Chờ làm')",
    "INSERT INTO voucher(id,ma_voucher,tai_khoan_khach_id,mau_voucher_id,loai_giam,muc_giam,hoa_don_toi_thieu,pham_vi,nguon,ngay_phat,han_dung) "
    "SELECT 9101,'V-FIX',9001,id,loai_giam,muc_giam,hoa_don_toi_thieu,pham_vi,nguon,'2026-11-01','2026-12-31' FROM mau_voucher WHERE nguon<>'Đợt phát' LIMIT 1",
]
YCD = ("INSERT INTO yeu_cau_decor(id,so_phieu,dat_ban_id,goi_decor_id,dip,gio_phai_xong,gio_bat_dau_chuan_bi,phi_decor,tien_coc,"
       "han_coc,nguoi_tao_id,thoi_diem_tao) VALUES(970,'YCD-A39',3,2,'Sinh nhật','2026-11-22 18:30:00','2026-11-22 17:30:00',"
       "900000,{coc},'2026-11-21 11:00:00',3,'2026-11-20 11:20:00')")
THU_COC = ("INSERT INTO phieu_thu_coc(id,so_phieu,yeu_cau_decor_id,so_tien,phuong_thuc_tt_id,ma_giao_dich,thoi_diem,ngay_kd,"
           "thu_ngan_id,phan_ca_id) VALUES(970,'TC-A39',970,{tien},2,'GD-A39','2026-11-10 15:10:00','2026-11-10',4,1)")
XUAT_BIA = ("INSERT INTO giao_dich_kho(thoi_diem,ngay_kd,nguyen_lieu_id,ma_lo,loai,so_luong,gia_von,dong_hoa_don_id) "
            "SELECT thoi_diem,ngay_kd,nguyen_lieu_id,ma_lo,loai,-1,gia_von,dong_hoa_don_id FROM giao_dich_kho WHERE dong_hoa_don_id=5 AND loai='Xuất bán'")
XUAT_COCA = ("INSERT INTO giao_dich_kho(thoi_diem,ngay_kd,nguyen_lieu_id,ma_lo,loai,so_luong,gia_von,dong_hoa_don_id) "
             "SELECT g.thoi_diem,g.ngay_kd,2,(SELECT ma_lo FROM lo_hang WHERE nguyen_lieu_id=2 AND trang_thai<>'Hết hạn' LIMIT 1),"
             "'Xuất bán',-1,g.gia_von,g.dong_hoa_don_id FROM giao_dich_kho g WHERE g.dong_hoa_don_id=5 AND g.loai='Xuất bán'")
GIAM = ("INSERT INTO de_nghi_giam_gia(don_goi_mon_id,loai_giam,muc_giam,so_tien_giam,ty_le_tren_tam_tinh,nhom_ly_do,"
        "ly_do_chi_tiet,nguoi_de_nghi_id,thoi_diem_de_nghi,cap_duyet) "
        "VALUES(800,'Số tiền',50000,50000,{tl},'Phục vụ chậm','Món ra chậm',6,'2026-11-15 20:00:00','Chủ quán')")

# (mã, KT, mô tả, kỳ vọng, câu lệnh, chuỗi lỗi mong đợi khi chặn)
CASES = [
    # KT-34: chứng từ lập thẳng ở trạng thái cuối
    ("A34a", "KT-34", "Lập hóa đơn thẳng ở Đã thanh toán", "chặn",
     ["INSERT INTO hoa_don(id,so_hoa_don,don_goi_mon_id,thu_tu_tach,ngay_kd,so_khach,nguoi_lap_id,thoi_diem_lap,trang_thai) "
      "VALUES(951,'HD-A34',800,1,'2026-11-15',2,6,'2026-11-15 21:00:00','Đã thanh toán')"], "QT-HD-04: hóa đơn lập ở trạng thái Tạm"),
    ("A34b", "KT-34", "Lập hóa đơn Tạm", "nhận",
     ["INSERT INTO hoa_don(id,so_hoa_don,don_goi_mon_id,thu_tu_tach,ngay_kd,so_khach,nguoi_lap_id,thoi_diem_lap) "
      "VALUES(951,'HD-A34',800,1,'2026-11-15',2,6,'2026-11-15 21:00:00')"], None),
    ("A34c", "KT-34", "Lập phiếu chốt ca thẳng ở Đã nhận", "chặn",
     ["INSERT INTO phieu_chot_ca(so_phieu,phan_ca_id,ngay_kd,tien_dau_ca,so_hoa_don,thoi_diem_chot,trang_thai) "
      "VALUES('CC-A34',11,'2026-11-14',2000000,1,'2026-11-14 23:00:00','Đã nhận')"], "QT-HD-07: phiếu chốt ca lập"),
    ("A34d", "KT-34", "Lập báo cáo ngày thẳng ở Đã chốt", "chặn",
     ["INSERT INTO bao_cao_ngay(ngay_kd,trang_thai) VALUES('2026-11-15','Đã chốt')"], "QT-BC-04: báo cáo ngày lập"),
    ("A34e", "KT-34", "Phát voucher thẳng ở Đã dùng", "chặn",
     ["INSERT INTO voucher(ma_voucher,tai_khoan_khach_id,mau_voucher_id,loai_giam,muc_giam,"
      "hoa_don_toi_thieu,pham_vi,nguon,ngay_phat,han_dung,trang_thai) SELECT 'V-A34',9001,mau_voucher_id,loai_giam,muc_giam,"
      "hoa_don_toi_thieu,pham_vi,nguon,ngay_phat,han_dung,'Đã dùng' FROM voucher WHERE id=9101"], "QT-KQ-05: voucher phát"),
    # KT-35: khóa sửa, xóa chứng từ sau trạng thái cuối
    ("A35a", "KT-35", "Sửa khoản thanh toán của hóa đơn B05 đã thanh toán", "chặn",
     ["UPDATE khoan_thanh_toan SET so_tien=500001 WHERE id=1"], "QT-HD-05: khoản thanh toán của hóa đơn đã thanh toán"),
    ("A35b", "KT-35", "Sửa lượng dùng của định mức đã duyệt", "chặn",
     ["UPDATE dinh_muc SET luong_dung=0.6 WHERE id=1"], "QT-TD-02: định mức đã duyệt"),
    ("A35c", "KT-35", "Sửa giờ vào do máy chấm công ghi", "chặn",
     ["UPDATE cham_cong SET gio_vao_he_thong='2026-11-14 16:00:00' WHERE id=1"], "QT-NV-03"),
    ("A35d", "KT-35", "Sửa đơn giá dòng nhập đã ghi sổ", "chặn",
     ["UPDATE dong_nhap SET don_gia=1 WHERE id=1"], "QT-KH-01: dòng nhập đã ghi sổ"),
    ("A35e", "KT-35", "Hủy phiếu xuất đã xác nhận", "chặn",
     ["UPDATE phieu_xuat SET trang_thai='Đã hủy' WHERE id=1"], "QT-KH-01: phiếu xuất đã xác nhận"),
    ("A35f", "KT-35", "Sửa số tiền theo phương thức của báo cáo ngày đã chốt", "chặn",
     ["UPDATE bao_cao_ngay_pttt SET so_tien=1 WHERE phuong_thuc_tt_id=1"], "QT-BC-04: báo cáo ngày đã chốt không sửa"),
    ("A35g", "KT-35", "Sửa dòng chốt ca của phiếu đã nhận", "chặn",
     ["UPDATE dong_chot_ca SET so_thuc_te=19700000 WHERE phieu_chot_ca_id=2 AND phuong_thuc_tt_id=1"], "QT-HD-07"),
    ("A35h", "KT-35", "Sửa lịch sử bàn của order", "chặn",
     ["UPDATE lich_su_ban_order SET thoi_diem=thoi_diem"], "NFR-03: lịch sử bàn chỉ được thêm"),
    ("A35i", "KT-35", "Ghi giờ có lại cho nhật ký hết tồn mực", "nhận",
     ["UPDATE nhat_ky_het_ton SET thoi_diem_co_lai='2026-11-14 21:00:00' WHERE id=1"], None),
    ("A35j", "KT-35", "Sửa giờ có lại đã ghi", "chặn",
     ["UPDATE nhat_ky_het_ton SET thoi_diem_co_lai='2026-11-14 21:00:00' WHERE id=1",
      "UPDATE nhat_ky_het_ton SET thoi_diem_co_lai='2026-11-14 22:00:00' WHERE id=1"], "NFR-03: nhật ký hết tồn"),
    ("A35k", "KT-35", "Xóa lô hàng", "chặn", ["DELETE FROM lo_hang WHERE nguyen_lieu_id=1"], "QT-KH-07: không xóa lô hàng"),
    ("A35l", "KT-35", "Xóa tham số tỷ lệ cọc decor", "chặn",
     ["DELETE FROM tham_so WHERE ma='TY_LE_COC_DECOR'"], "NFR-07: không xóa tham số"),
    ("A35m", "KT-35", "Xóa hạng mục decor", "chặn", ["DELETE FROM hang_muc_decor WHERE id=1"], "NFR-03: không xóa hạng mục"),
    # KT-36: bản UPDATE của trigger chỉ kiểm INSERT
    ("A36a", "KT-36", "Đổi vật tư của gói decor sang bia (không phải vật tư)", "chặn",
     ["UPDATE vat_tu_goi SET nguyen_lieu_id=1 WHERE goi_decor_id=1 AND nguyen_lieu_id=9"], "QT-KH-12"),
    ("A36b", "KT-36", "Đổi loại nguyên liệu đã có giao dịch", "chặn",
     ["UPDATE nguyen_lieu SET loai='Tươi trong ngày' WHERE id=1"], "QT-KH-07: nguyên liệu đã có"),
    ("A36c", "KT-36", "Đổi mã vai trò", "chặn", ["UPDATE vai_tro SET ma='X' WHERE id=1"], "QT-NV-01: không đổi mã vai trò"),
    ("A36d", "KT-36", "Đổi giờ ca đã có lịch", "chặn",
     ["UPDATE ca_lam_viec SET gio_bat_dau='07:00' WHERE id=1"], "QT-NV-02: ca đã có lịch"),
    ("A36e", "KT-36", "Sửa nội dung voucher đã phát", "chặn",
     ["UPDATE voucher SET muc_giam=muc_giam*2 WHERE id=9101"], "QT-KQ-05: nội dung voucher"),
    # KT-37: giá đã ban hành
    ("A37a", "KT-37", "Thêm dòng giá vào phiếu đã ban hành", "chặn",
     ["INSERT INTO gia_ban(phieu_ban_hanh_gia_id,mon_id,gia) VALUES(1,1,1)"], "QT-TD-01: phiếu giá đã ban hành không thêm"),
    ("A37b", "KT-37", "Sửa giá trong phiếu đã ban hành", "chặn",
     ["UPDATE gia_ban SET gia=1 WHERE phieu_ban_hanh_gia_id=1 AND mon_id=1"], "QT-TD-01: giá trong phiếu"),
    # KT-38: cột cache luôn bằng nguồn
    ("A38a", "KT-38", "Sửa thẳng tồn sổ sách bia", "chặn",
     ["UPDATE nguyen_lieu SET ton_so_sach=999 WHERE id=1"], "Mục 6.4: ton_so_sach"),
    ("A38b", "KT-38", "Sửa thẳng tạm tính của hóa đơn Tạm chưa có dòng", "chặn",
     ["INSERT INTO hoa_don(id,so_hoa_don,don_goi_mon_id,thu_tu_tach,ngay_kd,so_khach,nguoi_lap_id,thoi_diem_lap) "
      "VALUES(951,'HD-A38',800,1,'2026-11-15',2,6,'2026-11-15 21:00:00')",
      "UPDATE hoa_don SET tam_tinh=195000 WHERE id=951"], "QT-HD-01: tạm tính phải bằng"),
    ("A38c", "KT-38", "Xóa số lượng hủy của dòng đã hủy sau chế biến", "chặn",
     ["UPDATE dong_order SET so_luong_huy=0 WHERE id=8"], "QT-BG-04: số lượng hủy phải bằng"),
    ("A38d", "KT-38", "Sửa thẳng tồn lô", "chặn",
     ["UPDATE lo_hang SET ton_lo=ton_lo+1 WHERE nguyen_lieu_id=1"], "Mục 6.4: ton_lo"),
    # KT-39: quy tắc tiền, điểm, kho liên bảng
    ("A39a", "KT-39", "Yêu cầu decor 900.000 ghi tiền cọc 400.000", "chặn", [YCD.format(coc=400000)], "QT-HD-09: yêu cầu decor lập"),
    ("A39b", "KT-39", "Thu cọc 400.000 cho yêu cầu cọc 450.000", "chặn",
     [YCD.format(coc=450000), THU_COC.format(tien=400000)], "QT-HD-09: số tiền thu cọc"),
    ("A39c", "KT-39", "Thu cọc đúng 450.000", "nhận", [YCD.format(coc=450000), THU_COC.format(tien=450000)], None),
    ("A39d", "KT-39", "Xuất bán thêm 1 chai bia cho dòng đã xuất đủ 21 × 1", "chặn", [XUAT_BIA], "QT-KH-03: nguyên liệu không có"),
    ("A39e", "KT-39", "Xuất bán Coca cho dòng bia (không có trong định mức đã giữ)", "chặn", [XUAT_COCA], "QT-KH-03: nguyên liệu không có"),
    ("A39f", "KT-39", "Hoàn tiền 2.000.000 cho hóa đơn B05 tổng 1.018.000", "chặn",
     ["INSERT INTO phieu_hoan_tien(so_phieu,hoa_don_id,so_tien_hoan) VALUES('HT-A39',1,2000000)"], "QT-HD-05: tổng tiền hoàn"),
    ("A39g", "KT-39", "Đề nghị giảm 50.000 ghi tỷ lệ 10% trên tạm tính 195.000", "chặn",
     [GIAM.format(tl=10)], "QT-HD-02: tỷ lệ trên tạm tính"),
    ("A39h", "KT-39", "Đề nghị giảm 50.000 ghi đúng tỷ lệ 25,64%", "nhận", [GIAM.format(tl=25.64)], None),
    ("A39i", "KT-39", "Tích điểm sai số điểm của hóa đơn", "chặn",
     ["INSERT INTO giao_dich_diem(tai_khoan_khach_id,loai,so_diem,hoa_don_id,thoi_diem) "
      "VALUES(9001,'Tích',100,1,'2026-11-14 22:00:00')"], "QT-KQ-03: tích điểm"),
    # KT-51, 54, 55: CHECK
    ("A51", "KT-51", "Ca kết thúc lúc 25:00", "chặn",
     ["INSERT INTO ca_lam_viec(ma,ten,gio_bat_dau,gio_ket_thuc) VALUES('C','Ca C','18:00','25:00')"],
     "CHECK constraint failed: gio_ket_thuc GLOB"),
    ("A51b", "KT-51", "Ca bắt đầu lúc 9:5 (sai định dạng)", "chặn",
     ["INSERT INTO ca_lam_viec(ma,ten,gio_bat_dau,gio_ket_thuc) VALUES('C','Ca C','9:5','12:00')"],
     "CHECK constraint failed: gio_bat_dau GLOB"),
    ("A51c", "KT-51", "Ca 18:00–02:00 (qua nửa đêm)", "nhận",
     ["INSERT INTO ca_lam_viec(ma,ten,gio_bat_dau,gio_ket_thuc) VALUES('C','Ca C','18:00','02:00')"], None),
    ("A54", "KT-54", "Hai hạng mục cùng thứ tự trong một việc decor", "chặn",
     ["UPDATE hang_muc_decor SET thu_tu=1 WHERE id=2"], "UNIQUE constraint failed: hang_muc_decor"),
    ("A55a", "KT-55", "Ngày vào làm ghi 2026-13-01", "chặn",
     ["UPDATE nhan_vien SET ngay_vao_lam='2026-13-01' WHERE id=13"], "CHECK constraint failed: date(ngay_vao_lam)"),
    ("A55b", "KT-55", "Ngày vào làm ghi 14/11/2026", "chặn",
     ["UPDATE nhan_vien SET ngay_vao_lam='14/11/2026' WHERE id=13"], "CHECK constraint failed: date(ngay_vao_lam)"),
    ("A55c", "KT-55", "Thời điểm thông báo thiếu giây", "chặn",
     ["UPDATE thong_bao SET thoi_diem='2026-11-14 18:41' WHERE id=1"], "CHECK constraint failed: datetime(thoi_diem)"),
    ("A55d", "KT-55", "Thời điểm thông báo đúng định dạng", "nhận",
     ["UPDATE thong_bao SET thoi_diem='2026-11-14 18:42:00' WHERE id=1"], None),
    # KT-56: chuyển trạng thái
    ("A56a", "KT-56", "Dòng order Chờ làm → Đang làm", "nhận",
     ["UPDATE dong_order SET trang_thai='Đang làm', thoi_diem_bat_dau='2026-11-15 19:06:00' WHERE id=8001"], None),
    ("A56b", "KT-56", "Dòng order Đang làm lùi về Chờ làm", "chặn",
     ["UPDATE dong_order SET trang_thai='Đang làm', thoi_diem_bat_dau='2026-11-15 19:06:00' WHERE id=8001",
      "UPDATE dong_order SET trang_thai='Chờ làm' WHERE id=8001"], "QT-BG-09: trạng thái dòng order không được lùi"),
    ("A56c", "KT-56", "Dòng order đang làm chuyển Đã hủy (hủy trước chế biến)", "chặn",
     ["UPDATE dong_order SET trang_thai='Đang làm', thoi_diem_bat_dau='2026-11-15 19:06:00' WHERE id=8001",
      "UPDATE dong_order SET trang_thai='Đã hủy' WHERE id=8001"], "QT-BG-04: chỉ hủy trước chế biến"),
    ("A56d", "KT-56", "Voucher Còn hiệu lực nhảy thẳng Đã dùng", "chặn",
     ["UPDATE voucher SET trang_thai='Đã dùng' WHERE id=9101"], "QT-KQ-05: chuyển trạng thái voucher"),
    ("A56e", "KT-56", "Nhân viên Đang làm có ngày nghỉ việc đã qua", "chặn",
     ["UPDATE nhan_vien SET ngay_nghi_viec='2026-11-30' WHERE id=13 AND trang_thai='Đang làm'"], "QT-NV-01: ngày nghỉ việc đã qua"),
    # KT-66: tham chiếu đa hình
    ("A66a", "KT-66", "Nhật ký thao tác ghi bảng không tồn tại", "chặn",
     ["INSERT INTO nhat_ky_thao_tac(bang,ban_ghi_id,hanh_dong) VALUES('khong_co',1,'Thêm')"], "NFR-03: nhật ký thao tác ghi tên bảng"),
    ("A66b", "KT-66", "Nhật ký thao tác ghi bảng hoa_don", "nhận",
     ["INSERT INTO nhat_ky_thao_tac(thoi_diem,bang,ban_ghi_id,hanh_dong) VALUES('2026-11-14 22:00:00','hoa_don',1,'Sửa')"], None),
    ("A66c", "KT-66", "Thông báo trỏ bảng không tồn tại", "chặn",
     ["UPDATE thong_bao SET bang_lien_quan='khong_co' WHERE id=1"], "YC-BG-06"),
    ("A66d", "KT-66", "Thông báo có tên bảng nhưng không có id bản ghi", "chặn",
     ["UPDATE thong_bao SET ban_ghi_lien_quan_id=NULL WHERE id=1"], "CHECK constraint failed"),
]

# (mã, KT, mô tả, giá trị mong đợi, câu truy vấn)
CHECKS = [
    ("S58", "KT-58", "Cột khóa ngoại chưa có index (trừ tao_boi, sua_boi, cột trỏ nhan_vien)", "0",
     "SELECT count(*) FROM sqlite_schema m, pragma_foreign_key_list(m.name) f "
     "WHERE m.type='table' AND f.\"from\" NOT IN ('tao_boi','sua_boi') AND f.\"table\" <> 'nhan_vien' "
     "AND NOT EXISTS (SELECT 1 FROM pragma_index_list(m.name) il, pragma_index_info(il.name) ii "
     "                 WHERE ii.seqno = 0 AND ii.name = f.\"from\") "
     "AND NOT EXISTS (SELECT 1 FROM pragma_table_info(m.name) t WHERE t.pk = 1 AND t.name = f.\"from\") "
     "AND NOT (f.seq > 0 AND EXISTS (SELECT 1 FROM pragma_index_list(m.name) il, pragma_index_info(il.name) ii "
     "                               WHERE ii.seqno = f.seq AND ii.name = f.\"from\"))"),
    ("S54", "KT-54", "Ràng buộc UNIQUE (việc decor, thứ tự) của hạng mục", "1",
     "SELECT count(*) FROM pragma_index_list('hang_muc_decor') il WHERE il.\"unique\" = 1 AND "
     "(SELECT group_concat(name) FROM pragma_index_info(il.name)) = 'viec_decor_id,thu_tu'"),
    ("S2", "—", "Hóa đơn B05: tổng phải trả", "1018000", "SELECT tong_phai_tra FROM v_hoa_don WHERE id=1"),
    ("S3", "—", "Hóa đơn P02: tổng phải trả", "4927000", "SELECT tong_phai_tra FROM v_hoa_don WHERE id=2"),
    ("S5", "—", "Ca B: chênh lệch tiền mặt", "-20000", "SELECT chenh_lech FROM v_phieu_chot_ca WHERE id=2"),
    ("S7", "—", "Bia Hà Nội: tồn sổ sách bằng tổng sổ cái", "1",
     "SELECT ton_so_sach = (SELECT sum(so_luong) FROM giao_dich_kho WHERE nguyen_lieu_id=1) FROM nguyen_lieu WHERE id=1"),
]


def fresh(src):
    c = sqlite3.connect(":memory:")
    src.backup(c)
    c.execute("PRAGMA foreign_keys = ON")
    for s in FIXTURE:
        c.execute(s)
    return c


def main(path, ket_noi):
    src = sqlite3.connect(path)
    ok, out = 0, []
    for cid, kt, mota, ky_vong, sqls, mong in CASES:
        c = fresh(src)
        loi, buoc = None, 0
        for i, s in enumerate(sqls):
            try:
                c.execute(s)
            except sqlite3.Error as e:
                loi, buoc = str(e), i
                break
        if ky_vong == "chặn":
            dat = loi is not None and buoc == len(sqls) - 1 and mong in loi
        else:
            dat = loi is None
        ok += dat
        out.append(f"{cid:5} {'ĐẠT ' if dat else 'SAI '} {kt:6} kỳ vọng {ky_vong:4} → {'Chặn' if loi else 'Nhận'}: {mota}"
                   + (f"\n      {loi}" if loi else "") + ("" if dat or not mong else f"\n      (mong lỗi chứa: {mong})"))
        c.close()
    for cid, kt, mota, mong, sql in CHECKS:
        c = fresh(src)
        v = str(c.execute(sql).fetchone()[0])
        dat = v == mong
        ok += dat
        out.append(f"{cid:5} {'ĐẠT ' if dat else 'SAI '} {kt:6} {mota}: {v}" + ("" if dat else f" (mong {mong})"))
        c.close()
    # KT-57: kết nối mới tắt khóa ngoại; chạy db/ket-noi.sql thì bật
    c = sqlite3.connect(path)
    truoc = c.execute("PRAGMA foreign_keys").fetchone()[0]
    c.executescript(open(ket_noi, encoding="utf-8").read())
    sau = c.execute("PRAGMA foreign_keys").fetchone()[0]
    c.close()
    dat = truoc == 0 and sau == 1
    ok += dat
    out.append(f"S57   {'ĐẠT ' if dat else 'SAI '} KT-57  Khóa ngoại của kết nối mới trước | sau khi chạy ket-noi.sql: {truoc} | {sau}")
    tong = len(CASES) + len(CHECKS) + 1
    out.append(f"\nĐạt {ok}/{tong}")
    print("\n".join(out))
    return ok == tong


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(0 if main(sys.argv[1], sys.argv[2]) else 1)
