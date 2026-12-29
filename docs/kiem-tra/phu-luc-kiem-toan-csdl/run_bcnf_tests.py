"""Ca thử BCNF trên schema đã chuẩn hóa (nhánh database).

Mỗi ca chạy trên một bản sao trong bộ nhớ của CSDL, có PRAGMA foreign_keys = ON.
- "chặn": câu lệnh cuối phải lỗi. Lỗi "no such column" nghĩa là cột gây vi phạm đã bị bỏ,
  nên bất thường không còn ghi được về cấu trúc.
- "nhận": mọi câu lệnh phải chạy được (thao tác hợp lệ không bị chặn nhầm).

Cách chạy: python -I run_bcnf_tests.py <đường dẫn CSDL đã .read schema.sql, seed.sql>
"""
import sqlite3
import sys

FIXTURE = [
    "INSERT INTO tai_khoan_khach(id,ma_thanh_vien,sdt,ho_ten,mat_khau_bam,dong_y_dieu_khoan_luc,kenh_tao,ngay_dang_ky,trang_thai,hang_thanh_vien_id) "
    "VALUES(9001,'TV-T1','0999999991','Khách A','x','2026-11-01 10:00:00','Tự đăng ký','2026-11-01 10:00:00','Hoạt động',(SELECT min(id) FROM hang_thanh_vien))",
    "INSERT INTO tai_khoan_khach(id,ma_thanh_vien,sdt,ho_ten,mat_khau_bam,dong_y_dieu_khoan_luc,kenh_tao,ngay_dang_ky,trang_thai,hang_thanh_vien_id) "
    "VALUES(9002,'TV-T2','0999999992','Khách B','x','2026-11-01 10:00:00','Tự đăng ký','2026-11-01 10:00:00','Hoạt động',(SELECT min(id) FROM hang_thanh_vien))",
    "INSERT INTO don_goi_mon(id,so_order,ngay_kd,ban_id,so_khach,thoi_diem_mo,nguoi_mo_id) VALUES(800,'OD-FIX','2026-11-15',(SELECT id FROM ban WHERE ma='B01'),4,'2026-11-15 19:00:00',5)",
    "INSERT INTO dong_order(id,don_goi_mon_id,mon_id,so_luong_goi,gia_luc_goi,nguoi_goi_id,thoi_diem_goi,han_ra_mon,trang_thai) VALUES(8001,800,2,3,65000,7,'2026-11-15 19:05:00','2026-11-15 19:15:00','Chờ làm')",
    "INSERT INTO voucher(id,ma_voucher,tai_khoan_khach_id,mau_voucher_id,loai_giam,muc_giam,hoa_don_toi_thieu,pham_vi,nguon,ngay_phat,han_dung) "
    "SELECT 9101,'V-FIX',9001,id,loai_giam,muc_giam,hoa_don_toi_thieu,pham_vi,nguon,'2026-11-01','2026-12-31' FROM mau_voucher WHERE nguon<>'Đợt phát' LIMIT 1",
]

HD_TAM = ("INSERT INTO hoa_don(id,so_hoa_don,don_goi_mon_id,thu_tu_tach,ngay_kd,so_khach,tai_khoan_khach_id,cach_gan_tai_khoan,"
          "nguoi_lap_id,thoi_diem_lap) VALUES(950,'HD-B04',800,1,'2026-11-15',2,9001,'QR',6,'2026-11-15 21:00:00')")
GAN_VOUCHER = "UPDATE voucher SET hoa_don_id=950, trang_thai='Đang dùng' WHERE id=9101"
DB_CHO = ("INSERT INTO dat_ban(id,so_phieu,kenh,loai_ban_yeu_cau,so_khach,gio_hen,trang_thai,thoi_diem_gui,ten_khach,sdt_khach) "
          "VALUES(960,'DB-B03',  'Điện thoại','Thường',4,'2026-12-20 19:00:00','Chờ xác nhận','2026-12-12 10:00:00','A','0900000000')")
XEP_BAN = ("UPDATE dat_ban SET ban_id={ban}, loai_ban_yeu_cau=NULL, trang_thai='Chờ đến', chan_tu='2026-12-20 18:45:00', "
           "chan_den='2026-12-20 21:00:00' WHERE id=960")
# Cọc còn Đang giữ của đặt bàn 3 (giờ hẹn 22/11 19:00). Phiếu cọc 1 của mẫu đã trừ vào hóa đơn P02,
# mà sau nhóm A chỉ được hoàn cọc đang giữ (trg_hoan_coc_so_tien_them).
COC_MOI = [
    "INSERT INTO yeu_cau_decor(id,so_phieu,dat_ban_id,goi_decor_id,dip,gio_phai_xong,gio_bat_dau_chuan_bi,phi_decor,tien_coc,"
    "han_coc,nguoi_tao_id,thoi_diem_tao) VALUES(970,'YCD-B14',3,2,'Sinh nhật','2026-11-22 18:30:00','2026-11-22 17:30:00',"
    "900000,450000,'2026-11-21 11:00:00',3,'2026-11-20 11:20:00')",
    "INSERT INTO phieu_thu_coc(id,so_phieu,yeu_cau_decor_id,so_tien,phuong_thuc_tt_id,ma_giao_dich,thoi_diem,ngay_kd,phan_ca_id) "
    "VALUES(970,'TC-B14',970,450000,2,'GD-B14','2026-11-10 15:10:00','2026-11-10',1)",
]
HOAN_COC = ("INSERT INTO phieu_hoan_coc(so_phieu,phieu_thu_coc_id,thoi_diem_khach_huy,so_tien,phuong_thuc_tt_id,han_hoan,nguoi_lap_id) "
            "VALUES('HCO-B15',970,'{huy}',450000,2,'2026-11-24',3)")

# (mã, vi phạm, mô tả, kỳ vọng, câu lệnh)
PHIEU_TRA = ("INSERT INTO phieu_xuat(so_phieu,loai,ngay_kd,thoi_diem_lap,nguoi_lap_id,nha_cung_cap_id,phieu_nhap_id,trang_thai) "
             "VALUES('TR-B19','Trả nhà cung cấp','2026-11-16','2026-11-16 10:00:00',13,{ncc},{pn},'Nháp')")

CASES = [
    ("B01a", "V1 gia_ban", "Dòng giá ghi giờ hiệu lực riêng (T02)", "chặn",
     ["INSERT INTO gia_ban(phieu_ban_hanh_gia_id,mon_id,gia,hieu_luc_tu) VALUES(1,1,40000,'2026-12-01 00:00:00')"]),
    ("B01b", "V1 gia_ban", "Hai phiếu ban hành cùng mốc hiệu lực (giữ M H → id)", "chặn",
     ["INSERT INTO phieu_ban_hanh_gia(so_phieu,hieu_luc_tu,nguoi_lap_id) SELECT 'BHG-B01', hieu_luc_tu, 1 FROM phieu_ban_hanh_gia LIMIT 1"]),
    ("B02", "V2 phan_ca", "Dòng lịch ca của tuần chưa lập lịch (T05)", "chặn",
     ["INSERT INTO phan_ca(nhan_vien_id,ngay,ca_lam_viec_id,vi_tri_id) VALUES(2,'2026-11-20',1,2)"]),
    ("B02b", "V2 phan_ca", "Ghi lich_ca_tuan_id vào dòng lịch", "chặn",
     ["INSERT INTO phan_ca(lich_ca_tuan_id,nhan_vien_id,ngay,ca_lam_viec_id,vi_tri_id) VALUES(1,2,'2026-11-11',1,2)"]),
    ("B03a", "V3 dat_ban", "Khu mong muốn thường nhưng xếp phòng VIP P01 (T09)", "chặn",
     ["INSERT INTO dat_ban(so_phieu,kenh,so_khach,khu_vuc_mong_muon_id,gio_hen,ban_id,chan_tu,chan_den,trang_thai,thoi_diem_gui,ten_khach,sdt_khach) "
      "VALUES('DB-B03a','Điện thoại',4,1,'2026-12-20 19:00:00',27,'2026-12-20 18:45:00','2026-12-20 21:00:00','Chờ đến','2026-12-12 10:00:00','A','0900000000')"]),
    ("B03b", "V3 dat_ban", "Yêu cầu bàn thường, xếp vào phòng VIP P01", "chặn", [DB_CHO, XEP_BAN.format(ban=27)]),
    ("B03c", "V3 dat_ban", "Yêu cầu bàn thường, xếp bàn S04 (thường)", "nhận", [DB_CHO, XEP_BAN.format(ban=20)]),
    ("B03d", "V3 dat_ban", "Đặt phòng VIP có decor đổi sang bàn thường S04 (T54)", "chặn",
     ["UPDATE dat_ban SET ban_id=20 WHERE id=1"]),
    ("B03e", "V3 dat_ban", "Đặt phòng VIP kèm gói decor đổi khu mong muốn sang khu thường", "chặn",
     ["UPDATE dat_ban SET khu_vuc_mong_muon_id=1 WHERE id=3"]),
    ("B03f", "V3 dat_ban", "Ghi loại bàn yêu cầu khi đã có khu mong muốn", "chặn",
     ["INSERT INTO dat_ban(so_phieu,kenh,loai_ban_yeu_cau,so_khach,khu_vuc_mong_muon_id,gio_hen,trang_thai,thoi_diem_gui,ten_khach,sdt_khach) "
      "VALUES('DB-B03f','Điện thoại','VIP',4,1,'2026-12-20 19:00:00','Chờ xác nhận','2026-12-12 10:00:00','A','0900000000')"]),
    ("B03g", "V3 dat_ban", "Gói decor cho đặt bàn khu thường", "chặn",
     ["INSERT INTO dat_ban(so_phieu,kenh,so_khach,khu_vuc_mong_muon_id,goi_decor_mong_muon_id,gio_hen,trang_thai,thoi_diem_gui,ten_khach,sdt_khach) "
      "VALUES('DB-B03g','Web',4,1,2,'2026-12-25 19:00:00','Chờ xác nhận','2026-12-12 10:00:00','A','0900000000')"]),
    ("B03h", "V3 dat_ban", "Sửa cột loai_ban cũ", "chặn", ["UPDATE dat_ban SET loai_ban='Thường' WHERE id=1"]),
    ("B04a", "V4 hoa_don", "Gắn voucher của khách A vào hóa đơn Tạm của khách A", "nhận", FIXTURE + [HD_TAM, GAN_VOUCHER]),
    ("B04b", "V4 hoa_don", "Hóa đơn đang áp voucher của A đổi tài khoản sang khách B (T10)", "chặn",
     FIXTURE + [HD_TAM, GAN_VOUCHER, "UPDATE hoa_don SET tai_khoan_khach_id=9002 WHERE id=950"]),
    ("B04c", "V4 hoa_don", "Hóa đơn đang áp voucher thêm chương trình giảm giá", "chặn",
     FIXTURE + [HD_TAM, GAN_VOUCHER, "UPDATE hoa_don SET chuong_trinh_giam_gia_id=1 WHERE id=950"]),
    ("B04d", "V4 hoa_don", "Hóa đơn đã áp chương trình gắn thêm voucher", "chặn",
     FIXTURE + [HD_TAM, "UPDATE hoa_don SET chuong_trinh_giam_gia_id=1 WHERE id=950", GAN_VOUCHER]),
    ("B04e", "V4 hoa_don", "Ghi cột loai_uu_dai", "chặn", ["UPDATE hoa_don SET loai_uu_dai='Voucher' WHERE id=1"]),
    ("B05", "V5 dong_hoa_don", "Sửa đơn giá dòng hóa đơn (T20)", "chặn", ["UPDATE dong_hoa_don SET don_gia=1"]),
    ("B06", "V6 luot_truc_may", "Ghi phan_ca_id vào lượt trực (T14)", "chặn",
     ["UPDATE luot_truc_may SET phan_ca_id=1"]),
    ("B07", "V7 kho", "Dòng xuất đổi sang lô của nguyên liệu khác (T07)", "chặn",
     ["UPDATE dong_xuat SET ma_lo=(SELECT ma_lo FROM lo_hang WHERE nguyen_lieu_id<>dong_xuat.nguyen_lieu_id LIMIT 1) "
      "WHERE id=(SELECT min(id) FROM dong_xuat WHERE ma_lo IS NOT NULL)"]),
    ("B08", "V8 lich_su_hang", "Ghi chính sách vào lịch sử hạng (T52)", "chặn",
     ["UPDATE lich_su_hang SET chinh_sach_diem_id=1"]),
    ("B09", "V9 phieu_doi_ca", "Phiếu đổi ca ghi cả ca nhận lại lẫn người nhận khác chủ ca (T66)", "chặn",
     ["INSERT INTO phieu_doi_ca(so_phieu,phan_ca_xin_id,phan_ca_nhan_id,nguoi_nhan_id,ly_do,thoi_diem_lap) "
      "VALUES('DOICA-B09',1,2,13,'x','2026-11-09 10:00:00')"]),
    ("B10", "V10 tai_khoan", "Thêm tài khoản máy Bếp thứ hai (loai_may là khóa ứng viên, T15)", "chặn",
     ["INSERT INTO tai_khoan(loai,ten_dang_nhap,mat_khau_bam,loai_may,vai_tro_id,cach_doi_nguoi_truc) "
      "SELECT 'Máy','may-bep-2','x','Bếp',vai_tro_id,'PIN cá nhân' FROM tai_khoan WHERE loai_may='Bếp'"]),
    ("B11", "V11 ca_lam_viec", "Ca 08:00–12:00 ghi qua_nua_dem = 1 (T19)", "chặn",
     ["INSERT INTO ca_lam_viec(ma,ten,gio_bat_dau,gio_ket_thuc,qua_nua_dem) VALUES('Y','Y','08:00','12:00',1)"]),
    ("B12a", "V12 dong_chot_ca", "Sửa số tiền mặt thực tế ca A, lệch mà không có lý do (T25)", "chặn",
     ["UPDATE dong_chot_ca SET so_thuc_te=3400000 WHERE phieu_chot_ca_id=1 AND phuong_thuc_tt_id=1"]),
    ("B12b", "V12 dong_chot_ca", "Xóa lý do chênh lệch của ca B đang thiếu 20.000", "chặn",
     ["UPDATE phieu_chot_ca SET ly_do_chenh_lech=NULL WHERE id=2"]),
    ("B12c", "V12 dong_chot_ca", "Sửa tiền đầu ca A làm lệch tiền mặt", "chặn",
     ["UPDATE phieu_chot_ca SET tien_dau_ca=1900000 WHERE id=1"]),
    ("B12d", "V12 dong_chot_ca", "Ghi số hệ thống vào dòng chốt ca", "chặn",
     ["UPDATE dong_chot_ca SET so_he_thong=0"]),
    ("B12e", "V12 phieu_chot_ca", "Ghi tiền mặt hệ thống vào đầu phiếu", "chặn",
     ["UPDATE phieu_chot_ca SET tien_mat_he_thong=0"]),
    ("B13", "V13 voucher", "Voucher ghi đợt phát (T13)", "chặn", ["UPDATE voucher SET dot_phat_voucher_id=1"]),
    ("B14a", "V14 phieu_hoan_coc", "Hoàn cọc khi khách hủy 9 giờ trước giờ hẹn", "chặn",
     COC_MOI + [HOAN_COC.format(huy="2026-11-22 10:00:00")]),
    ("B14b", "V14 phieu_hoan_coc", "Hoàn cọc khi khách hủy đúng 24 giờ trước giờ hẹn", "nhận",
     COC_MOI + [HOAN_COC.format(huy="2026-11-21 19:00:00")]),
    ("B14c", "V14 phieu_hoan_coc", "Ghi cột hằng du_dieu_kien_hoan", "chặn",
     ["UPDATE phieu_hoan_coc SET du_dieu_kien_hoan=1"]),
    ("B15", "V15 khoan_thanh_toan", "Ghi giờ thu, thu ngân khác hóa đơn vào khoản thanh toán", "chặn",
     ["UPDATE khoan_thanh_toan SET thoi_diem='2026-11-14 10:00:00', thu_ngan_id=4 WHERE id=1"]),
    ("B16", "V16 phieu_thu_coc", "Ghi thu ngân khác chủ ca vào phiếu thu cọc", "chặn",
     ["UPDATE phieu_thu_coc SET thu_ngan_id=6 WHERE id=1"]),
    ("B18", "V16 phieu_thu_coc", "Ghi hóa đơn của yêu cầu decor khác vào phiếu thu cọc", "chặn",
     ["UPDATE phieu_thu_coc SET hoa_don_id=1 WHERE id=1"]),
    ("B17", "V17 giu_ton", "Hai nguyên liệu của một dòng order giữ ở hai giờ khác nhau", "chặn",
     ["UPDATE giu_ton SET thoi_diem_giu='2026-11-14 10:00:00' WHERE rowid=1"]),
    ("B19a", "V18 phieu_xuat", "Phiếu trả ghi cả phiếu nhập gốc lẫn nhà cung cấp", "chặn", [PHIEU_TRA.format(ncc=1, pn=1)]),
    ("B19b", "V18 phieu_xuat", "Phiếu trả không ghi phiếu nhập gốc, không ghi nhà cung cấp", "chặn", [PHIEU_TRA.format(ncc="NULL", pn="NULL")]),
    ("B19c", "V18 phieu_xuat", "Phiếu trả chỉ ghi phiếu nhập gốc", "nhận", [PHIEU_TRA.format(ncc="NULL", pn=1)]),
    ("B19d", "V18 phieu_xuat", "Phiếu trả chỉ ghi nhà cung cấp", "nhận", [PHIEU_TRA.format(ncc=1, pn="NULL")]),
]

CHECKS = [
    ("S1", "Không còn cột sinh (GENERATED) nào", "0",
     "SELECT count(*) FROM sqlite_master m, pragma_table_xinfo(m.name) x WHERE m.type='table' AND x.hidden IN (2,3)"),
    ("S2", "Hóa đơn B05: tổng phải trả", "1018000", "SELECT tong_phai_tra FROM v_hoa_don WHERE id=1"),
    ("S3", "Hóa đơn P02: tổng phải trả", "4927000", "SELECT tong_phai_tra FROM v_hoa_don WHERE id=2"),
    ("S4", "Loại ưu đãi hóa đơn B05", "Chương trình", "SELECT loai_uu_dai FROM v_hoa_don WHERE id=1"),
    ("S5", "Ca B: tiền mặt hệ thống | thực tế | chênh lệch", "19700000|19680000|-20000",
     "SELECT tien_mat_he_thong||'|'||tien_mat_thuc_te||'|'||chenh_lech FROM v_phieu_chot_ca WHERE id=2"),
    ("S6", "Loại bàn hiệu lực của 4 đặt bàn mẫu", "VIP,Thường,VIP,VIP",
     "SELECT group_concat(loai_ban, ',') FROM (SELECT loai_ban FROM v_dat_ban ORDER BY id)"),
]


def fresh(src):
    c = sqlite3.connect(":memory:")
    src.backup(c)
    c.execute("PRAGMA foreign_keys = ON")
    return c


def main(path):
    src = sqlite3.connect(path)
    ok = 0
    out = []
    for cid, vp, mota, ky_vong, sqls in CASES:
        c = fresh(src)
        loi, buoc = None, 0
        for i, s in enumerate(sqls):
            try:
                c.execute(s)
            except sqlite3.Error as e:
                loi, buoc = str(e), i
                break
        if ky_vong == "chặn":
            dat = loi is not None and buoc == len(sqls) - 1
        else:
            dat = loi is None
        if loi and ky_vong == "chặn" and not dat:
            loi = f"lỗi ở bước chuẩn bị {buoc + 1}: {loi}"
        ket_qua = "Chặn" if loi else "Nhận"
        ok += dat
        out.append(f"{cid:5} {'ĐẠT ' if dat else 'SAI '} {vp:18} kỳ vọng {ky_vong:4} → {ket_qua}: {mota}"
                   + (f"\n      {loi}" if loi else ""))
        c.close()
    for cid, mota, mong, sql in CHECKS:
        c = fresh(src)
        v = str(c.execute(sql).fetchone()[0])
        dat = v == mong
        ok += dat
        out.append(f"{cid:5} {'ĐẠT ' if dat else 'SAI '} {mota}: {v}" + ("" if dat else f" (mong {mong})"))
        c.close()
    tong = len(CASES) + len(CHECKS)
    out.append(f"\nĐạt {ok}/{tong}")
    print("\n".join(out))
    return ok == tong


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(0 if main(sys.argv[1]) else 1)
