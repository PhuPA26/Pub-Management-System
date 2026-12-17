"""BỘ CŨ, chỉ chạy được với schema ngày 12/12/2026 (trước khi chuẩn hóa BCNF); giữ làm minh chứng cho báo cáo
kiểm toán CSDL SQLite. Schema hiện tại kiểm bằng run_bcnf_tests, run_dong_bo_tests, run_kich_ban_tests,
run_ma_cu_tests, run_nhom_a_tests.

Chạy các ca thử ràng buộc trên bản sao trong bộ nhớ của t.db. Mỗi ca một bản sao mới."""
import sqlite3, sys, json
sys.stdout.reconfigure(encoding="utf-8")

SRC = sys.argv[1]
src = sqlite3.connect(SRC)

def fresh():
    c = sqlite3.connect(":memory:", isolation_level=None)
    src.backup(c)
    c.execute("PRAGMA foreign_keys = ON")
    for s in FIXTURE:
        c.execute(s)
    return c

TESTS = []
def t(tid, desc, expect, setup, check=None):
    TESTS.append((tid, desc, expect, setup, check))

# expect: 'reject' = thiết kế đúng thì phải bị chặn; 'accept' = hợp lệ phải nhận
t("T01", "Giá trong phiếu ban hành giá còn Nháp có hiệu lực trong v_gia_hien_hanh", "reject-view",
  ["INSERT INTO phieu_ban_hanh_gia(id,so_phieu,hieu_luc_tu,nguoi_lap_id,trang_thai) VALUES(90,'BHG-NHAP','2026-11-02 00:00:00',2,'Nháp')",
   "INSERT INTO gia_ban(phieu_ban_hanh_gia_id,mon_id,gia,hieu_luc_tu) VALUES(90,1,1,'2026-11-02 00:00:00')"],
  "SELECT gia FROM v_gia_hien_hanh WHERE mon_id=1")
t("T02", "gia_ban.hieu_luc_tu khác hieu_luc_tu của phiếu ban hành", "reject",
  ["INSERT INTO gia_ban(phieu_ban_hanh_gia_id,mon_id,gia,hieu_luc_tu) VALUES(1,1,40000,'2026-12-01 00:00:00')"])
t("T03", "Sửa giá trong phiếu đã ban hành (UPDATE gia_ban)", "reject",
  ["UPDATE gia_ban SET gia=1 WHERE id=1"])
t("T04", "Thêm dòng giá vào phiếu đã ban hành", "reject",
  ["INSERT INTO gia_ban(phieu_ban_hanh_gia_id,mon_id,gia,hieu_luc_tu) VALUES(1,1,99000,'2026-11-01 00:00:01')"])
t("T05", "phan_ca ngày 20/11 gắn lịch tuần 09/11", "reject",
  ["INSERT INTO phan_ca(lich_ca_tuan_id,nhan_vien_id,ngay,ca_lam_viec_id,vi_tri_id) VALUES(1,2,'2026-11-20',1,2)"])
t("T06", "UPDATE phan_ca sang ca trùng giờ (bỏ qua trigger chống trùng)", "reject",
  ["INSERT INTO phan_ca(id,lich_ca_tuan_id,nhan_vien_id,ngay,ca_lam_viec_id,vi_tri_id) VALUES(900,1,2,'2026-11-11',1,2)",
   "INSERT INTO phan_ca(id,lich_ca_tuan_id,nhan_vien_id,ngay,ca_lam_viec_id,vi_tri_id) VALUES(901,1,2,'2026-11-11',2,2)",
   "UPDATE phan_ca SET ca_lam_viec_id=4 WHERE id=901"])
t("T07", "UPDATE dong_xuat sang lô của nguyên liệu khác", "reject",
  ["UPDATE dong_xuat SET lo_hang_id=(SELECT id FROM lo_hang WHERE nguyen_lieu_id<>dong_xuat.nguyen_lieu_id LIMIT 1) WHERE id=(SELECT min(id) FROM dong_xuat WHERE lo_hang_id IS NOT NULL)"])
t("T08", "UPDATE dong_nhap.don_gia: phieu_nhap.tong_tien không cập nhật", "reject-cache",
  ["UPDATE dong_nhap SET don_gia=don_gia+1000 WHERE id=1"],
  "SELECT p.tong_tien - (SELECT sum(thanh_tien) FROM dong_nhap WHERE phieu_nhap_id=p.id) FROM phieu_nhap p WHERE p.id=(SELECT phieu_nhap_id FROM dong_nhap WHERE id=1)")
t("T09", "Đặt bàn loai_ban 'Thường' nhưng ban_id là phòng VIP P01", "reject",
  ["INSERT INTO dat_ban(so_phieu,kenh,loai_ban,so_khach,gio_hen,ban_id,chan_tu,chan_den,trang_thai,thoi_diem_gui,ten_khach,sdt_khach) VALUES('DB-T09','Điện thoại','Thường',4,'2026-12-20 19:00:00',27,'2026-12-20 18:45:00','2026-12-20 21:00:00','Chờ đến','2026-12-12 10:00:00','A','0900000000')"])
t("T10", "Đổi tài khoản khách của hóa đơn Tạm đang áp voucher của khách khác", "reject",
  None)  # dựng động bên dưới
t("T11", "voucher.hoa_don_id trỏ hóa đơn không áp voucher đó", "reject", ["UPDATE voucher SET trang_thai='Đang dùng', hoa_don_id=1 WHERE id=9101"])
t("T12", "dong_dot_phat ghi tài khoản khác chủ voucher", "reject", None)
t("T13", "voucher thuộc đợt phát nhưng mẫu voucher khác mẫu của đợt", "reject", None)
t("T14", "UPDATE luot_truc_may.nhan_vien_id khác chủ phan_ca", "reject",
  ["UPDATE luot_truc_may SET nhan_vien_id=13 WHERE id=(SELECT min(id) FROM luot_truc_may WHERE phan_ca_id IS NOT NULL)"])
t("T15", "UPDATE tai_khoan máy bếp sang vai trò THU_NGAN", "reject",
  ["UPDATE tai_khoan SET vai_tro_id=3 WHERE id=103"])
t("T16", "UPDATE phan_quyen quyen_bep_truong=1 cho vai trò PHUC_VU", "reject",
  ["UPDATE phan_quyen SET quyen_bep_truong=1 WHERE tai_khoan_id=7"])
t("T17", "UPDATE phan_quyen chuyển vai trò sang tài khoản máy", "reject",
  ["UPDATE phan_quyen SET tai_khoan_id=101 WHERE tai_khoan_id=7"])
t("T18", "Ca làm việc giờ '25:30'", "reject",
  ["INSERT INTO ca_lam_viec(ma,ten,gio_bat_dau,gio_ket_thuc) VALUES('X','X','08:00','25:30')"])
t("T19", "Ca 08:00–12:00 đánh dấu qua_nua_dem = 1", "reject",
  ["INSERT INTO ca_lam_viec(ma,ten,gio_bat_dau,gio_ket_thuc,qua_nua_dem) VALUES('Y','Y','08:00','12:00',1)"])
t("T20", "UPDATE dong_hoa_don.don_gia của hóa đơn Tạm khác giá lúc gọi", "reject", None)
t("T21", "UPDATE khoan_thanh_toan.so_tien sau khi hóa đơn đã thanh toán", "reject",
  ["UPDATE khoan_thanh_toan SET so_tien=1 WHERE id=(SELECT min(id) FROM khoan_thanh_toan)"])
t("T22", "UPDATE khoan_thanh_toan chuyển sang hóa đơn khác", "reject",
  ["UPDATE khoan_thanh_toan SET hoa_don_id=2 WHERE id=(SELECT min(id) FROM khoan_thanh_toan)"])
t("T23", "UPDATE phieu_hoan_tien.so_tien_hoan sau khi Đã duyệt", "reject",
  ["INSERT INTO phieu_hoan_tien(id,so_phieu,hoa_don_id,ngay_kd,so_tien_hoan,phuong_thuc_tt_id,ly_do,nguoi_de_nghi_id,thoi_diem_lap,cap_duyet) VALUES(961,'HT-T23',1,'2026-11-15',10000,2,'x',6,'2026-11-15 10:00:00','Chủ quán')", "UPDATE phieu_hoan_tien SET trang_thai='Đã duyệt', nguoi_duyet_id=1, thoi_diem_duyet='2026-11-15 10:05:00', phan_ca_id=(SELECT min(id) FROM phan_ca) WHERE id=961", "UPDATE phieu_hoan_tien SET so_tien_hoan=900000 WHERE id=961"])
t("T24", "UPDATE phieu_chot_ca.tien_mat_thuc_te sau khi Đã nhận", "reject",
  ["UPDATE phieu_chot_ca SET tien_mat_thuc_te=tien_mat_he_thong, ly_do_chenh_lech=NULL WHERE trang_thai='Đã nhận'"])
t("T25", "UPDATE dong_chot_ca sau khi phiếu chốt Đã nhận", "reject",
  ["UPDATE dong_chot_ca SET so_thuc_te=so_he_thong"])
t("T26", "dong_order.so_luong_huy tăng mà không có huy_mon", "reject",
  ["UPDATE dong_order SET so_luong_huy=1 WHERE id=8001"])
t("T27", "giu_ton.luong_giu không bằng so_luong × luong_moi_don_vi", "reject",
  ["UPDATE giu_ton SET luong_giu=luong_giu+5 WHERE rowid=(SELECT min(rowid) FROM giu_ton)"])
t("T28", "Nhân viên 'Đang làm' nhưng có ngày nghỉ việc", "reject",
  ["UPDATE nhan_vien SET ngay_nghi_viec='2026-11-01' WHERE id=13"])
t("T29", "Hai lô cùng một dong_nhap_id", "reject",
  ["INSERT INTO lo_hang(nguyen_lieu_id,ma_lo,dong_nhap_id,han_su_dung,so_luong_nhap) SELECT nguyen_lieu_id,'LO-TRUNG',dong_nhap_id,han_su_dung,1 FROM lo_hang WHERE dong_nhap_id IS NOT NULL LIMIT 1"])
t("T30", "hang_muc_decor trùng (viec_decor_id, thu_tu)", "reject",
  ["INSERT INTO hang_muc_decor(viec_decor_id,thu_tu,noi_dung) SELECT viec_decor_id,thu_tu,'trùng' FROM hang_muc_decor LIMIT 1"])
t("T31", "dieu_chuyen_trong_ca.vai_moi ngoài miền", "reject",
  ["INSERT INTO dieu_chuyen_trong_ca(phan_ca_id,vai_moi,thoi_diem,ly_do,nguoi_dieu_chuyen_id) VALUES(1,'Bất kỳ','2026-11-10 12:00:00','x',2)"])
t("T32", "dong_order lùi trạng thái Đã phục vụ → Chờ làm", "reject",
  ["UPDATE dong_order SET trang_thai='Chờ làm' WHERE id=(SELECT min(id) FROM dong_order WHERE trang_thai='Đã phục vụ')"])
t("T33", "yeu_cau_decor.tien_coc khác 50% phí", "reject",
  ["UPDATE yeu_cau_decor SET tien_coc=1 WHERE id=(SELECT min(id) FROM yeu_cau_decor)"])
t("T34", "phieu_thu_coc.so_tien khác tien_coc của yêu cầu", "reject",
  ["UPDATE phieu_thu_coc SET so_tien=so_tien+1 WHERE id=(SELECT min(id) FROM phieu_thu_coc)"])
t("T35", "phieu_hoan_coc.so_tien lớn hơn tiền cọc đã thu", "reject", None)
t("T36", "dong_hoan.so_luong lớn hơn số lượng dòng hóa đơn", "reject", None)
t("T37", "Tổng hoàn tiền lớn hơn tổng phải trả của hóa đơn", "reject", None)
t("T38", "giao_dich_diem Tích cho hóa đơn của khách khác", "reject", None)
t("T39", "de_nghi_giam_gia: ty_le_tren_tam_tinh 5% cho số tiền 900.000 trên tạm tính 1.050.000", "reject",
  ["INSERT INTO de_nghi_giam_gia(don_goi_mon_id,loai_giam,muc_giam,so_tien_giam,ty_le_tren_tam_tinh,nhom_ly_do,ly_do_chi_tiet,nguoi_de_nghi_id,thoi_diem_de_nghi,cap_duyet) VALUES(1,'Số tiền',900000,900000,5,'Khác','x',6,'2026-11-14 21:40:00','Quản lý ca')"])
t("T40", "huy_mon sửa số lượng sau khi đã duyệt", "reject",
  ["UPDATE huy_mon SET so_luong=5 WHERE trang_thai='Đã duyệt'"])
t("T41", "voucher Đã dùng quay lại Còn hiệu lực", "reject", None)
t("T42", "UPDATE cham_cong.gio_vao_he_thong (máy ghi, không sửa)", "reject",
  ["UPDATE cham_cong SET gio_vao_he_thong='2026-11-14 09:00:00' WHERE id=(SELECT min(id) FROM cham_cong WHERE gio_vao_he_thong IS NOT NULL)"])
t("T43", "UPDATE dinh_muc.luong_dung sau khi đã duyệt", "reject",
  ["UPDATE dinh_muc SET luong_dung=99 WHERE nguoi_duyet_id IS NOT NULL AND id=(SELECT min(id) FROM dinh_muc WHERE nguoi_duyet_id IS NOT NULL)"])
t("T44", "UPDATE mon.thoi_gian_chuan_phut trực tiếp, không qua đề xuất", "reject",
  ["UPDATE mon SET thoi_gian_chuan_phut=1 WHERE id=1"])
t("T45", "ngay_kd không đúng định dạng ngày", "reject",
  ["UPDATE hoa_don SET so_lan_in=so_lan_in WHERE 0", "INSERT INTO nhat_ky_het_ton(nguyen_lieu_id,ngay_kd,thoi_diem_het) VALUES(1,'14/11/2026','abc')"])
t("T46", "tham_so kiểu 'so' nhận giá trị 'abc'", "reject",
  ["INSERT INTO tham_so(ma,gia_tri,kieu) VALUES('X_TEST','abc','so')"])
t("T47", "dong_kiem_ke.ton_so_sach khác tồn sổ sách thật lúc đếm", "reject",
  ["INSERT INTO dong_kiem_ke(bien_ban_kiem_ke_id,nguyen_lieu_id,ton_so_sach,so_thuc_te,nguoi_dem_id,thoi_diem_dem) VALUES(1,2,9999,9999,12,'2026-11-15 00:30:00')"])
t("T48", "giao_dich_kho Xuất bán nguyên liệu không có trong định mức của món", "reject", None)
t("T49", "UPDATE phieu_nhap.ngay_kd khác ngày của thoi_diem", "reject",
  ["UPDATE phieu_nhap SET ngay_kd='2025-01-01' WHERE id=1"])
t("T50", "UPDATE dong_order.so_luong_goi giảm dưới giu_ton đã xuất", "reject", None)
t("T51", "Hóa đơn phi_decor khác phí của yêu cầu decor", "reject", None)
t("T52", "lich_su_hang ghi chính sách không hiệu lực ở kỳ xét", "reject", None)
t("T53", "UPDATE yeu_cau_decor.dat_ban_id sang đặt bàn thường (bỏ qua trigger chèn)", "reject",
  ["UPDATE yeu_cau_decor SET dat_ban_id=2 WHERE id=(SELECT min(id) FROM yeu_cau_decor)"])
t("T54", "UPDATE dat_ban.loai_ban VIP→Thường khi đã có yêu cầu decor", "reject",
  ["UPDATE dat_ban SET loai_ban='Thường' WHERE id=1"])
t("T55", "UPDATE dong_ds_ban_chay/ds: (không có dữ liệu) bỏ qua", "skip", None)
t("T56", "Xóa thong_bao, ban_lien_ke, khu_vuc (không có trigger chặn)", "info",
  ["DELETE FROM thong_bao", "DELETE FROM ban_lien_ke"])
t("T57", "Insert giao_dich_kho thiếu ngay_kd khớp; UPDATE nguyen_lieu.ton_so_sach trực tiếp", "reject",
  ["UPDATE nguyen_lieu SET ton_so_sach=ton_so_sach+100 WHERE id=1"])
t("T58", "UPDATE tai_khoan_khach.diem_hien_co trực tiếp", "reject",
  ["UPDATE tai_khoan_khach SET diem_hien_co=diem_hien_co+1000 WHERE id=(SELECT min(id) FROM tai_khoan_khach)"])
t("T59", "UPDATE hoa_don.tam_tinh trực tiếp trên hóa đơn Tạm", "reject", None)
t("T60", "Chèn hoa_don Đã thanh toán trực tiếp (bỏ qua trigger tổng tiền)", "reject",
  ["INSERT INTO hoa_don(so_hoa_don,don_goi_mon_id,thu_tu_tach,ngay_kd,ban_id,so_khach,trang_thai,tam_tinh,nguoi_lap_id,thoi_diem_lap,thoi_diem_thanh_toan,phan_ca_id) "
   "VALUES('HD-T60',(SELECT id FROM don_goi_mon WHERE trang_thai='Đang mở' LIMIT 1),5,'2026-11-14',1,2,'Đã thanh toán',999999,6,'2026-11-14 22:00:00','2026-11-14 22:00:00',(SELECT min(id) FROM phan_ca))"])
t("T61", "Khoản thanh toán cho hóa đơn Tạm rồi chèn khoản vượt tổng", "info", None)
t("T62", "Chèn dong_hoa_don cho dòng order không thuộc order (sanity, phải chặn)", "reject", None)
t("T63", "Đặt bàn thường trùng khung (sanity, phải chặn)", "reject",
  ["INSERT INTO dat_ban(so_phieu,kenh,loai_ban,so_khach,gio_hen,ban_id,chan_tu,chan_den,trang_thai,thoi_diem_gui,ten_khach,sdt_khach) VALUES('DB-T63','Điện thoại','Thường',4,'2026-11-21 19:30:00',20,'2026-11-21 19:15:00','2026-11-21 21:30:00','Chờ đến','2026-11-15 10:00:00','B','0911111111')"])
t("T64", "Nhập dòng hàng có HSD không ghi lô (sanity, phải chặn)", "reject",
  ["INSERT INTO dong_nhap(phieu_nhap_id,nguyen_lieu_id,dvt_nhap,so_luong_giao,don_gia) VALUES(1,1,'chai',1,1)"])
t("T65", "Chèn don_goi_mon trùng bàn đang mở (sanity, phải chặn)", "reject", None)

FIXTURE = [
    # hai khách hoạt động, một order đang mở trên bàn B01 với 2 dòng, một voucher còn hiệu lực của khách 9001
    "INSERT INTO tai_khoan_khach(id,ma_thanh_vien,sdt,ho_ten,mat_khau_bam,dong_y_dieu_khoan_luc,kenh_tao,ngay_dang_ky,trang_thai,hang_thanh_vien_id) "
    "VALUES(9001,'TV-T1','0999999991','Khách A','x','2026-11-01 10:00:00','Tự đăng ký','2026-11-01','Hoạt động',(SELECT min(id) FROM hang_thanh_vien))",
    "INSERT INTO tai_khoan_khach(id,ma_thanh_vien,sdt,ho_ten,mat_khau_bam,dong_y_dieu_khoan_luc,kenh_tao,ngay_dang_ky,trang_thai,hang_thanh_vien_id) "
    "VALUES(9002,'TV-T2','0999999992','Khách B','x','2026-11-01 10:00:00','Tự đăng ký','2026-11-01','Hoạt động',(SELECT min(id) FROM hang_thanh_vien))",
    "INSERT INTO don_goi_mon(id,so_order,ngay_kd,ban_id,so_khach,thoi_diem_mo,nguoi_mo_id) VALUES(800,'OD-FIX','2026-11-15',(SELECT id FROM ban WHERE ma='B01'),4,'2026-11-15 19:00:00',5)",
    "INSERT INTO dong_order(id,don_goi_mon_id,mon_id,so_luong_goi,gia_luc_goi,nguoi_goi_id,thoi_diem_goi,han_ra_mon,trang_thai) VALUES(8001,800,2,3,65000,7,'2026-11-15 19:05:00','2026-11-15 19:15:00','Chờ làm')",
    "INSERT INTO dong_order(id,don_goi_mon_id,mon_id,so_luong_goi,gia_luc_goi,nguoi_goi_id,thoi_diem_goi,han_ra_mon,thoi_diem_phuc_vu,trang_thai) VALUES(8002,800,3,2,50000,7,'2026-11-15 19:05:00','2026-11-15 19:13:00','2026-11-15 19:14:00','Đã phục vụ')",
    "INSERT INTO voucher(id,ma_voucher,tai_khoan_khach_id,mau_voucher_id,loai_giam,muc_giam,hoa_don_toi_thieu,pham_vi,nguon,ngay_phat,han_dung) "
    "SELECT 9101,'V-FIX',9001,id,loai_giam,muc_giam,hoa_don_toi_thieu,pham_vi,nguon,'2026-11-01','2026-12-31' FROM mau_voucher WHERE nguon<>'Đợt phát' LIMIT 1",
]

def build_dynamic(c, tid):
    q = lambda s, *a: c.execute(s, a).fetchone()
    if tid == "T10":
        # hóa đơn Tạm mới trên order đang mở, gắn khách A + voucher của A, rồi đổi khách sang B
        v = q("SELECT v.id, v.tai_khoan_khach_id FROM voucher v JOIN tai_khoan_khach k ON k.id=v.tai_khoan_khach_id WHERE v.trang_thai='Còn hiệu lực' AND k.trang_thai='Hoạt động' AND v.han_dung>='2026-11-14' LIMIT 1")
        other = q("SELECT id FROM tai_khoan_khach WHERE id<>? AND trang_thai='Hoạt động' LIMIT 1", v[1]) if v else None
        o = q("SELECT id, ban_id FROM don_goi_mon WHERE trang_thai='Đang mở' LIMIT 1")
        if not (v and other and o):
            return None, f"thiếu dữ liệu v={v} other={other} o={o}"
        return [f"INSERT INTO hoa_don(id,so_hoa_don,don_goi_mon_id,thu_tu_tach,ngay_kd,ban_id,so_khach,loai_uu_dai,voucher_id,tai_khoan_khach_id,cach_gan_tai_khoan,nguoi_lap_id,thoi_diem_lap) VALUES(950,'HD-T10',{o[0]},7,'2026-11-14',{o[1]},2,'Voucher',{v[0]},{v[1]},'QR',6,'2026-11-14 21:00:00')",
                f"UPDATE hoa_don SET tai_khoan_khach_id={other[0]} WHERE id=950"], None
    if tid == "T12":
        r = q("SELECT d.dot_phat_voucher_id, d.tai_khoan_khach_id, d.voucher_id FROM dong_dot_phat d LIMIT 1")
        if r:
            other = q("SELECT id FROM tai_khoan_khach WHERE id<>? LIMIT 1", r[1])
            return [f"UPDATE dong_dot_phat SET tai_khoan_khach_id={other[0]} WHERE voucher_id={r[2]}"], None
        k = q("SELECT id FROM tai_khoan_khach LIMIT 2 OFFSET 0"); k2 = q("SELECT id FROM tai_khoan_khach LIMIT 1 OFFSET 1")
        m = q("SELECT id FROM mau_voucher WHERE nguon='Đợt phát' LIMIT 1") or q("SELECT id FROM mau_voucher LIMIT 1")
        return [f"INSERT INTO dot_phat_voucher(id,so_dot,mau_voucher_id,nguoi_lap_id,thoi_diem_phat) VALUES(90,'DPV-T',{m[0]},1,'2026-11-20 10:00:00')",
                f"INSERT INTO voucher(id,ma_voucher,tai_khoan_khach_id,mau_voucher_id,loai_giam,muc_giam,hoa_don_toi_thieu,pham_vi,nguon,dot_phat_voucher_id,ngay_phat,han_dung) VALUES(990,'V-T12',{k[0]},{m[0]},'%',10,0,'Tất cả','Đợt phát',90,'2026-11-20','2026-12-20')",
                f"INSERT INTO dong_dot_phat(dot_phat_voucher_id,tai_khoan_khach_id,voucher_id) VALUES(90,{k2[0]},990)"], None
    if tid == "T13":
        k = q("SELECT id FROM tai_khoan_khach LIMIT 1")
        ms = c.execute("SELECT id FROM mau_voucher LIMIT 2").fetchall()
        return [f"INSERT INTO dot_phat_voucher(id,so_dot,mau_voucher_id,nguoi_lap_id,thoi_diem_phat) VALUES(91,'DPV-T13',{ms[0][0]},1,'2026-11-20 10:00:00')",
                f"INSERT INTO voucher(ma_voucher,tai_khoan_khach_id,mau_voucher_id,loai_giam,muc_giam,hoa_don_toi_thieu,pham_vi,nguon,dot_phat_voucher_id,ngay_phat,han_dung) VALUES('V-T13',{k[0]},{ms[1][0]},'%',10,0,'Tất cả','Đợt phát',91,'2026-11-20','2026-12-20')"], None
    if tid == "T20":
        o = q("SELECT d.id, d.don_goi_mon_id, d.gia_luc_goi, o.ban_id FROM dong_order d JOIN don_goi_mon o ON o.id=d.don_goi_mon_id WHERE o.trang_thai='Đang mở' AND d.so_luong_tinh>0 LIMIT 1")
        if not o: return None, "không có order đang mở"
        return [f"INSERT INTO hoa_don(id,so_hoa_don,don_goi_mon_id,thu_tu_tach,ngay_kd,ban_id,so_khach,nguoi_lap_id,thoi_diem_lap) VALUES(951,'HD-T20',{o[1]},8,'2026-11-15',{o[3]},2,6,'2026-11-15 21:00:00')",
                f"INSERT INTO dong_hoa_don(hoa_don_id,dong_order_id,so_luong,don_gia) VALUES(951,{o[0]},1,{o[2]})",
                f"UPDATE dong_hoa_don SET don_gia=1 WHERE hoa_don_id=951"], None
    if tid in ("T35",):
        p = q("SELECT id, so_tien, phuong_thuc_tt_id FROM phieu_thu_coc LIMIT 1")
        return [f"INSERT INTO phieu_hoan_coc(so_phieu,phieu_thu_coc_id,thoi_diem_khach_huy,du_dieu_kien_hoan,so_tien,phuong_thuc_tt_id,han_hoan,nguoi_lap_id) VALUES('HCO-T',{p[0]},'2026-11-12 10:00:00',1,{p[1]*10},{p[2]},'2026-11-19',3)"], None
    if tid in ("T36", "T37"):
        d = q("SELECT dh.id, dh.so_luong, h.id, h.tong_phai_tra FROM dong_hoa_don dh JOIN hoa_don h ON h.id=dh.hoa_don_id WHERE h.trang_thai='Đã thanh toán' LIMIT 1")
        sl = d[1] + 100 if tid == "T36" else 1
        st = 1000 if tid == "T36" else d[3] * 5
        return [f"INSERT INTO phieu_hoan_tien(id,so_phieu,hoa_don_id,ngay_kd,so_tien_hoan,phuong_thuc_tt_id,ly_do,nguoi_de_nghi_id,thoi_diem_lap,cap_duyet) VALUES(960,'HT-T',{d[2]},'2026-11-15',{st},2,'x',6,'2026-11-15 10:00:00','Chủ quán')",
                f"INSERT INTO dong_hoan(phieu_hoan_tien_id,dong_hoa_don_id,so_luong,so_tien,da_phuc_vu) VALUES(960,{d[0]},{sl},{st},1)"], None
    if tid == "T38":
        h = q("SELECT id FROM hoa_don WHERE trang_thai='Đã thanh toán' AND tai_khoan_khach_id IS NULL LIMIT 1")
        k = q("SELECT id FROM tai_khoan_khach WHERE trang_thai='Hoạt động' LIMIT 1")
        return [f"INSERT INTO giao_dich_diem(tai_khoan_khach_id,thoi_diem,loai,so_diem,han_diem,diem_con_lai,hoa_don_id) VALUES({k[0]},'2026-11-14 22:00:00','Tích',500,'2027-11-14',500,{h[0]})"], None
    if tid == "T41":
        v = q("SELECT id FROM voucher WHERE trang_thai='Đã dùng' LIMIT 1")
        if not v:
            v = q("SELECT id FROM voucher WHERE trang_thai='Hết hạn' LIMIT 1")
            if not v: return None, "không có voucher Đã dùng/Hết hạn trong seed"
            return [f"UPDATE voucher SET trang_thai='Còn hiệu lực' WHERE id={v[0]}"], None
        return [f"UPDATE voucher SET trang_thai='Còn hiệu lực', hoa_don_id=NULL, tien_giam_thuc_te=NULL WHERE id={v[0]}"], None
    if tid == "T48":
        dh = q("SELECT id FROM dong_hoa_don LIMIT 1")
        nl = q("SELECT id FROM nguyen_lieu WHERE loai='Tươi trong ngày' LIMIT 1")
        return [f"INSERT INTO giao_dich_kho(thoi_diem,ngay_kd,nguyen_lieu_id,loai,so_luong,gia_von,dong_hoa_don_id) VALUES('2026-11-14 21:50:00','2026-11-14',{nl[0]},'Xuất bán',-0.001,1,{dh[0]})"], None
    if tid == "T50":
        g = q("SELECT g.dong_order_id FROM giu_ton g JOIN dong_order d ON d.id=g.dong_order_id WHERE g.luong_da_xuat>0 AND d.so_luong_goi>1 AND d.id NOT IN (SELECT dong_order_id FROM dong_hoa_don) LIMIT 1")
        if not g: return None, "không có dòng phù hợp"
        return [f"UPDATE dong_order SET so_luong_goi=1 WHERE id={g[0]}"], None
    if tid == "T51":
        h = q("SELECT id FROM hoa_don WHERE yeu_cau_decor_id IS NOT NULL LIMIT 1")
        # sửa trên bản Tạm mới: tạo hóa đơn tạm đã hủy? dùng hóa đơn Tạm mới có yeu_cau_decor_id của YC khác giá
        o = q("SELECT id, ban_id FROM don_goi_mon WHERE trang_thai='Đang mở' LIMIT 1")
        y = q("SELECT id, phi_decor FROM yeu_cau_decor WHERE id NOT IN (SELECT yeu_cau_decor_id FROM hoa_don WHERE yeu_cau_decor_id IS NOT NULL AND trang_thai<>'Đã hủy') LIMIT 1")
        if not (o and y): return None, f"thiếu dữ liệu o={o} y={y}"
        return [f"INSERT INTO hoa_don(so_hoa_don,don_goi_mon_id,thu_tu_tach,ngay_kd,ban_id,so_khach,yeu_cau_decor_id,phi_decor,tru_coc,nguoi_lap_id,thoi_diem_lap) VALUES('HD-T51',{o[0]},9,'2026-11-15',{o[1]},2,{y[0]},1,0,6,'2026-11-15 21:00:00')"], None
    if tid == "T52":
        k = q("SELECT id, hang_thanh_vien_id FROM tai_khoan_khach LIMIT 1")
        cs = q("SELECT max(id) FROM chinh_sach_diem")
        return [f"INSERT INTO chinh_sach_diem(id,so_tien_moi_diem,han_diem_thang,so_thang_xet_hang,ngay_xet_hang,hieu_luc_tu,nguoi_ban_hanh_id) VALUES(99,10000,12,12,1,'2030-01-01',1)",
                f"INSERT INTO lich_su_hang(tai_khoan_khach_id,ky_xet,chinh_sach_diem_id,chi_tieu_12_thang,hang_cu_id,hang_moi_id) VALUES({k[0]},'2026-10',99,0,{k[1]},{k[1]})"], None
    if tid == "T59":
        o = q("SELECT id, ban_id FROM don_goi_mon WHERE trang_thai='Đang mở' LIMIT 1")
        return [f"INSERT INTO hoa_don(id,so_hoa_don,don_goi_mon_id,thu_tu_tach,ngay_kd,ban_id,so_khach,nguoi_lap_id,thoi_diem_lap) VALUES(952,'HD-T59',{o[0]},10,'2026-11-15',{o[1]},2,6,'2026-11-15 21:00:00')",
                "UPDATE hoa_don SET tam_tinh=5000000 WHERE id=952"], None
    if tid == "T61":
        return None, "bỏ"
    if tid == "T62":
        o = q("SELECT id, ban_id FROM don_goi_mon WHERE trang_thai='Đang mở' LIMIT 1")
        d = q("SELECT id, gia_luc_goi FROM dong_order WHERE don_goi_mon_id<>? LIMIT 1", o[0])
        return [f"INSERT INTO hoa_don(id,so_hoa_don,don_goi_mon_id,thu_tu_tach,ngay_kd,ban_id,so_khach,nguoi_lap_id,thoi_diem_lap) VALUES(953,'HD-T62',{o[0]},11,'2026-11-15',{o[1]},2,6,'2026-11-15 21:00:00')",
                f"INSERT INTO dong_hoa_don(hoa_don_id,dong_order_id,so_luong,don_gia) VALUES(953,{d[0]},1,{d[1]})"], None
    if tid == "T65":
        o = q("SELECT ban_id FROM don_goi_mon WHERE trang_thai='Đang mở' LIMIT 1")
        return [f"INSERT INTO don_goi_mon(so_order,ngay_kd,ban_id,so_khach,thoi_diem_mo,nguoi_mo_id) VALUES('OD-T65','2026-11-15',{o[0]},2,'2026-11-15 20:00:00',5)"], None
    return None, "chưa dựng"

results = []
for tid, desc, expect, setup, check in TESTS:
    if expect == "skip":
        continue
    c = fresh()
    note = None
    if setup is None:
        try:
            setup, note = build_dynamic(c, tid)
        except Exception as e:
            setup, note = None, f"lỗi dựng ca: {e}"
        if setup is None:
            results.append((tid, desc, expect, "KHÔNG CHẠY", note)); continue
    out, err = "ACCEPT", None
    try:
        c.execute("BEGIN")
        for s in setup:
            cur = c.execute(s)
        rc = c.execute("SELECT changes()").fetchone()[0]
        val = c.execute(check).fetchall() if check else None
        c.execute("COMMIT")
        out = f"ACCEPT (changes={rc})" + (f" check={val}" if check else "")
    except Exception as e:
        out = "REJECT"; err = str(e)
        try: c.execute("ROLLBACK")
        except Exception: pass
    results.append((tid, desc, expect, out, err))

for r in results:
    print(" | ".join("" if x is None else str(x) for x in r))
