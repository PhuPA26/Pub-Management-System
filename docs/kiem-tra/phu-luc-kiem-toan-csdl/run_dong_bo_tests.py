"""Thử các sửa đổi đồng bộ BFD – giao diện – CSDL (KT-62, 65, 67…71) và hậu điều kiện thanh toán
do trigger tự làm (KT-02, KT-40) trên schema đã sửa.
Mỗi ca chạy trên một bản sao trong bộ nhớ của CSDL, có PRAGMA foreign_keys = ON.
Ca "chặn" chỉ đạt khi bước cuối bị chặn VÀ thông báo lỗi chứa đúng chuỗi mong đợi.
Ca "nhận" đạt khi mọi bước chạy được và (nếu có) câu kiểm cho đúng giá trị mong đợi.
Cách chạy: python -I run_dong_bo_tests.py <đường dẫn quan_nhau.db>"""
import sqlite3
import sys

# Sau seed, bia còn 87 chai lô BHN-261114, thịt ba chỉ 0 kg. Sáng 16/11 nhập thêm lô BHN-T95 100 chai và 1 kg thịt.
NHAP = [
    "INSERT INTO phieu_nhap(id,so_phieu,ngay_kd,thoi_diem,nha_cung_cap_id,nguoi_lap_id) "
    "VALUES(95,'PN-T95','2026-11-16','2026-11-16 08:00:00',2,13)",
    "INSERT INTO dong_nhap(id,phieu_nhap_id,nguyen_lieu_id,dvt_nhap,so_luong_giao,don_gia) VALUES"
    "(95,95,1,'chai',100,12500),(96,95,8,'kg',1,140000)",
    "INSERT INTO lo_hang(nguyen_lieu_id,ma_lo,dong_nhap_id,han_su_dung,so_luong_nhap) VALUES(1,'BHN-T95',95,'2027-12-01',100)",
    "UPDATE phieu_nhap SET trang_thai='Đã nhập kho' WHERE id=95",
    "INSERT INTO giao_dich_kho(thoi_diem,ngay_kd,nguyen_lieu_id,ma_lo,loai,so_luong,gia_von,dong_nhap_id,nhan_vien_id) VALUES"
    "('2026-11-16 08:00:00','2026-11-16',1,'BHN-T95','Nhập',100,12500,95,13),"
    "('2026-11-16 08:00:00','2026-11-16',8,NULL,'Nhập',1,140000,96,13)",
]
# Order 810 bàn B02 ngày 16/11: 140 chai bia (vượt 87 chai của lô BHN-261114, nên FEFO phải sang lô
# BHN-T95) và 2 phần ba chỉ nướng (hàng tươi, không lô, 0,2 kg mỗi phần)
ORDER = [
    "INSERT INTO don_goi_mon(id,so_order,ngay_kd,ban_id,so_khach,thoi_diem_mo,nguoi_mo_id) "
    "VALUES(810,'OD-T810','2026-11-16',2,2,'2026-11-16 18:00:00',5)",
    *NHAP,
    "INSERT INTO dong_order(id,don_goi_mon_id,mon_id,so_luong_goi,gia_luc_goi,nguoi_goi_id,thoi_diem_goi,han_ra_mon,trang_thai) VALUES"
    "(8101,810,8,140,18000,7,'2026-11-16 18:05:00','2026-11-16 18:08:00','Chờ làm'),"
    "(8102,810,6,2,120000,7,'2026-11-16 18:05:00','2026-11-16 18:20:00','Chờ làm')",
    "INSERT INTO giu_ton(dong_order_id,nguyen_lieu_id,luong_moi_don_vi,luong_giu,thoi_diem_giu) VALUES"
    "(8101,1,1,140,'2026-11-16 18:05:00'),(8102,8,0.2,0.4,'2026-11-16 18:05:00')",
]
HD = ("INSERT INTO hoa_don(id,so_hoa_don,don_goi_mon_id,thu_tu_tach,ngay_kd,so_khach,phuc_vu_id,nguoi_lap_id,thoi_diem_lap) "
      "VALUES({id},'HD-T{id}',810,{tt},'2026-11-16',2,7,6,'2026-11-16 19:55:00')")
DHD_BIA = "INSERT INTO dong_hoa_don(hoa_don_id,dong_order_id,so_luong,thuoc_dien_giam,giam_gia_phan_bo) VALUES({hd},8101,140,0,0)"
DHD_THIT = "INSERT INTO dong_hoa_don(hoa_don_id,dong_order_id,so_luong,thuoc_dien_giam,giam_gia_phan_bo) VALUES({hd},8102,2,1,0)"
KTT = ("INSERT INTO khoan_thanh_toan(hoa_don_id,phuong_thuc_tt_id,so_tien,ma_giao_dich,thoi_diem,thu_ngan_id) "
       "VALUES({hd},2,{tien},'FT-T{hd}','2026-11-16 20:00:00',6)")
TT = ("UPDATE hoa_don SET trang_thai='Đã thanh toán', thoi_diem_thanh_toan='2026-11-16 20:00:00', phan_ca_id=12 "
      "{them} WHERE id={hd}")
KHACH = ("INSERT INTO tai_khoan_khach(id,ma_thanh_vien,sdt,ho_ten,mat_khau_bam,dong_y_dieu_khoan_luc,kenh_tao,ngay_dang_ky,"
         "trang_thai,hang_thanh_vien_id) VALUES(9001,'TV-T1','0999999991','Khách A','x','2026-11-01 10:00:00','Tự đăng ký',"
         "'2026-11-01 10:00:00','Hoạt động',1)")
HD_DU = ORDER + [HD.format(id=810, tt=1), DHD_BIA.format(hd=810), DHD_THIT.format(hd=810)]

# Ghép bàn: order 820 bàn chính B13 (B13–B14 liền kề trong seed); thêm cặp B14–B15 để thử chuỗi
ORDER_B13 = ("INSERT INTO don_goi_mon(id,so_order,ngay_kd,ban_id,so_khach,thoi_diem_mo,nguoi_mo_id) "
             "VALUES(820,'OD-T820','2026-11-16',13,12,'2026-11-16 18:00:00',5)")
GHEP = "INSERT INTO order_ban_ghep(don_goi_mon_id,ban_id,thoi_diem_ghep,nguoi_thuc_hien_id) VALUES(820,{b},'2026-11-16 18:01:00',5)"

PHIEU_XUAT = [
    "INSERT INTO phieu_xuat(id,so_phieu,loai,ngay_kd,thoi_diem_lap,nguoi_lap_id,ly_do) "
    "VALUES(90,'HH-T90','Hủy hàng hỏng','2026-11-16','2026-11-16 08:00:00',13,'Vỡ chai')",
    "INSERT INTO dong_xuat(phieu_xuat_id,nguyen_lieu_id,ma_lo,so_luong,gia_von,ly_do) VALUES(90,1,'BHN-261114',1,12500,'Vỡ khi bê')",
]
CHOT_CA = ("INSERT INTO phieu_chot_ca(id,so_phieu,phan_ca_id,ngay_kd,tien_dau_ca,so_hoa_don,thoi_diem_chot) "
           "VALUES(9,'CC-T9',(SELECT min(id) FROM phan_ca WHERE id NOT IN (SELECT phan_ca_id FROM phieu_chot_ca)),"
           "'2026-11-10',2000000,0,'2026-11-10 16:05:00')")
DOI_CA = ("INSERT INTO phieu_doi_ca(id,so_phieu,phan_ca_xin_id,nguoi_nhan_id,ly_do,thoi_diem_lap) "
          "VALUES(9,'DOICA-T9',1,5,'Việc riêng','2026-11-09 09:00:00')")
DINH_MUC = ("INSERT INTO dinh_muc(id,mon_id,nguyen_lieu_id,luong_dung,hieu_luc_tu,nguoi_lap_id,trang_thai) "
            "VALUES(90,7,3,0.12,'2026-12-01 00:00:00',11,'{tt}')")

# (mã, KT, mô tả, kỳ vọng, câu lệnh, chuỗi lỗi mong đợi khi chặn | (câu kiểm, giá trị mong đợi) khi nhận)
CASES = [
    # --- KT-40/02: thanh toán tự làm hậu điều kiện ---
    ("D01", "KT-40", "Thanh toán đủ: xuất bia theo FEFO qua hai lô, ba chỉ không lô", "nhận",
     HD_DU + [KTT.format(hd=810, tien=2760000), TT.format(hd=810, them="")],
     ("SELECT group_concat(coalesce(ma_lo,'-') || ':' || so_luong, ' ') FROM "
      "(SELECT ma_lo, so_luong FROM giao_dich_kho WHERE loai='Xuất bán' AND dong_hoa_don_id IN "
      "(SELECT id FROM dong_hoa_don WHERE hoa_don_id=810) ORDER BY id)",
      "BHN-261114:-87.0 BHN-T95:-53.0 -:-0.4")),
    ("D02", "KT-40", "Thanh toán đủ: giữ tồn đã xuất hết, tồn bia 187 − 140, lượng đang giữ về 0", "nhận",
     HD_DU + [KTT.format(hd=810, tien=2760000), TT.format(hd=810, them="")],
     ("SELECT (SELECT group_concat(luong_da_xuat) FROM giu_ton WHERE dong_order_id IN (8101,8102)) || '|' || "
      "ton_so_sach || '|' || luong_dang_giu FROM nguyen_lieu WHERE id=1", "140.0,0.4|47.0|0.0")),
    ("D03", "KT-40", "Thanh toán đủ: order tự đóng, bàn B02 Chờ dọn", "nhận",
     HD_DU + [KTT.format(hd=810, tien=2760000), TT.format(hd=810, them="")],
     ("SELECT o.trang_thai || '|' || o.ly_do_dong || '|' || b.trang_thai FROM don_goi_mon o JOIN ban b ON b.id=o.ban_id "
      "WHERE o.id=810", "Đã đóng|Thanh toán|Chờ dọn")),
    ("D04", "KT-40", "Tách hóa đơn: trả riêng phần bia, order vẫn mở, bàn vẫn có khách", "nhận",
     ORDER + [HD.format(id=810, tt=1), DHD_BIA.format(hd=810), KTT.format(hd=810, tien=2520000),
              TT.format(hd=810, them="")],
     ("SELECT o.trang_thai || '|' || b.trang_thai FROM don_goi_mon o JOIN ban b ON b.id=o.ban_id WHERE o.id=810",
      "Đang mở|Đang phục vụ")),
    ("D05", "KT-40", "Tách hóa đơn: trả nốt phần ba chỉ ở hóa đơn thứ hai thì order đóng", "nhận",
     ORDER + [HD.format(id=810, tt=1), DHD_BIA.format(hd=810), KTT.format(hd=810, tien=2520000),
              TT.format(hd=810, them=""), HD.format(id=811, tt=2), DHD_THIT.format(hd=811),
              KTT.format(hd=811, tien=240000), TT.format(hd=811, them="")],
     ("SELECT trang_thai FROM don_goi_mon WHERE id=810", "Đã đóng")),
    ("D06", "KT-40", "Đóng order tay khi còn dòng chưa tính tiền", "chặn",
     ORDER + [HD.format(id=810, tt=1), DHD_BIA.format(hd=810), KTT.format(hd=810, tien=2520000),
              TT.format(hd=810, them=""),
              "UPDATE don_goi_mon SET trang_thai='Đã đóng', ly_do_dong='Thanh toán', thoi_diem_dong='2026-11-16 20:05:00' WHERE id=810"],
     "QT-HD-10: còn dòng order chưa tính tiền"),
    ("D07", "KT-40", "Lô BHN-261114 hết hạn: lô còn hạn không đủ 140 chai, cả lần thanh toán bị hủy", "chặn",
     HD_DU + [KTT.format(hd=810, tien=2760000),
              "UPDATE lo_hang SET trang_thai='Hết hạn' WHERE ma_lo='BHN-261114'",
              TT.format(hd=810, them="")],
     "QT-KH-08: không đủ tồn ở các lô còn hạn"),
    ("D08", "KT-40", "Có tài khoản khách: tự tích 276 điểm, hạn 12 tháng", "nhận",
     HD_DU + [KHACH, KTT.format(hd=810, tien=2760000),
              TT.format(hd=810, them=", tai_khoan_khach_id=9001, cach_gan_tai_khoan='QR', diem_cong=276")],
     ("SELECT so_diem || '|' || han_diem || '|' || diem_con_lai || '|' || "
      "(SELECT diem_hien_co || '|' || lan_ghe_gan_nhat FROM tai_khoan_khach WHERE id=9001) "
      "FROM giao_dich_diem WHERE hoa_don_id=810",
      "276|2027-11-16|276|276|2026-11-16 20:00:00")),
    ("D09", "KT-40", "Điểm cộng ghi sai công thức", "chặn",
     HD_DU + [KHACH, KTT.format(hd=810, tien=2760000),
              TT.format(hd=810, them=", tai_khoan_khach_id=9001, cach_gan_tai_khoan='QR', diem_cong=300")],
     "QT-KQ-03: điểm cộng của hóa đơn khác công thức"),
    ("D10", "KT-40", "Hóa đơn không gắn khách mà ghi điểm cộng", "chặn",
     HD_DU + [KTT.format(hd=810, tien=2760000), TT.format(hd=810, them=", diem_cong=10")],
     "QT-KQ-03: điểm cộng của hóa đơn khác công thức"),
    ("D11", "KT-40", "Voucher gắn hóa đơn tự chuyển Đã dùng với tiền giảm thực tế", "nhận",
     HD_DU + [KHACH,
              "INSERT INTO voucher(id,ma_voucher,tai_khoan_khach_id,mau_voucher_id,loai_giam,muc_giam,hoa_don_toi_thieu,"
              "pham_vi,nguon,ngay_phat,han_dung) VALUES(9101,'V-T1',9001,1,'Số tiền',50000,300000,'Tất cả','Đổi điểm',"
              "'2026-11-01','2026-12-31')",
              "UPDATE hoa_don SET tai_khoan_khach_id=9001, cach_gan_tai_khoan='QR' WHERE id=810",
              "UPDATE voucher SET trang_thai='Đang dùng', hoa_don_id=810 WHERE id=9101",
              "UPDATE hoa_don SET tien_giam_uu_dai=50000 WHERE id=810",
              KTT.format(hd=810, tien=2710000), TT.format(hd=810, them=", diem_cong=271")],
     ("SELECT trang_thai || '|' || tien_giam_thuc_te FROM voucher WHERE id=9101", "Đã dùng|50000")),
    ("D12", "KT-40", "Seed P02: cọc TC-20261110-01 do trigger chuyển Đã trừ vào hóa đơn", "nhận", [],
     ("SELECT trang_thai || '|' || hoa_don_id FROM phieu_thu_coc WHERE id=1", "Đã trừ vào hóa đơn|2")),
    ("D13", "KT-40", "Mở order thì bàn tự Đang phục vụ", "nhận", ORDER[:1],
     ("SELECT trang_thai FROM ban WHERE id=2", "Đang phục vụ")),
    ("D14", "KT-40", "Đặt bàn trống sang Đang phục vụ khi không có order", "chặn",
     ["UPDATE ban SET trang_thai='Đang phục vụ' WHERE id=3"], "QT-BG-01: bàn không có order đang mở"),
    ("D15", "KT-40", "Đặt bàn đang có khách về Trống", "chặn",
     ORDER[:1] + ["UPDATE ban SET trang_thai='Trống' WHERE id=2"], "QT-BG-01: bàn đang có order mở"),
    ("D16", "KT-40", "Chuyển bàn: bàn cũ Chờ dọn, bàn mới Đang phục vụ", "nhận",
     ORDER[:1] + ["UPDATE don_goi_mon SET ban_id=3 WHERE id=810"],
     ("SELECT group_concat(trang_thai, '|') FROM (SELECT trang_thai FROM ban WHERE id IN (2,3) ORDER BY id)",
      "Chờ dọn|Đang phục vụ")),
    # --- KT-65: ghép nhiều bàn ---
    ("D17", "KT-65", "Ghép hai bàn nối tiếp B14, B15 vào order bàn B13", "nhận",
     [ORDER_B13, "INSERT INTO ban_lien_ke(ban_id,ban_lien_ke_id) VALUES(14,15)", GHEP.format(b=14), GHEP.format(b=15)],
     ("SELECT count(*) || '|' || (SELECT group_concat(trang_thai) FROM ban WHERE id IN (14,15)) "
      "FROM v_ban_dang_mo WHERE don_goi_mon_id=820", "3|Đang phục vụ,Đang phục vụ")),
    ("D18", "KT-65", "Ghép bàn không liền kề (P04)", "chặn",
     [ORDER_B13, GHEP.format(b=30)], "F1.1.1: bàn ghép phải liền kề"),
    ("D19", "KT-65", "Mở order mới trên bàn đang được ghép", "chặn",
     [ORDER_B13, GHEP.format(b=14),
      "INSERT INTO don_goi_mon(id,so_order,ngay_kd,ban_id,so_khach,thoi_diem_mo,nguoi_mo_id) "
      "VALUES(821,'OD-T821','2026-11-16',14,2,'2026-11-16 18:30:00',5)"],
     "QT-BG-01: bàn đang thuộc một order đang mở khác"),
    ("D20", "KT-65", "Bỏ ghép B14: bàn về Chờ dọn, order vẫn mở trên B13", "nhận",
     [ORDER_B13, GHEP.format(b=14),
      "UPDATE order_ban_ghep SET thoi_diem_bo='2026-11-16 19:00:00' WHERE don_goi_mon_id=820 AND ban_id=14"],
     ("SELECT trang_thai FROM ban WHERE id=14", "Chờ dọn")),
    ("D21", "KT-65", "Cột ban_ghep_id đã bỏ khỏi don_goi_mon", "nhận", [],
     ("SELECT count(*) FROM pragma_table_info('don_goi_mon') WHERE name='ban_ghep_id'", "0")),
    # --- KT-67: định mức có trạng thái ---
    ("D22", "KT-67", "Định mức: gửi, rút lại về Nháp, sửa, gửi lại, chủ quán từ chối có lý do", "nhận",
     [DINH_MUC.format(tt="Chờ duyệt"), "UPDATE dinh_muc SET trang_thai='Nháp' WHERE id=90",
      "UPDATE dinh_muc SET luong_dung=0.11 WHERE id=90", "UPDATE dinh_muc SET trang_thai='Chờ duyệt' WHERE id=90",
      "UPDATE dinh_muc SET trang_thai='Từ chối', nguoi_duyet_id=1, thoi_diem_duyet='2026-11-20 09:00:00', "
      "ly_do_tu_choi='Chưa đo lại' WHERE id=90"],
     ("SELECT trang_thai || '|' || ly_do_tu_choi FROM dinh_muc WHERE id=90", "Từ chối|Chưa đo lại")),
    ("D23", "KT-67", "Sửa định mức đang chờ duyệt (phải rút lại trước)", "chặn",
     [DINH_MUC.format(tt="Chờ duyệt"), "UPDATE dinh_muc SET luong_dung=0.11 WHERE id=90"],
     "QT-TD-02: định mức đang chờ duyệt không sửa"),
    ("D24", "KT-67", "Quản lý ca duyệt định mức", "chặn",
     [DINH_MUC.format(tt="Chờ duyệt"),
      "UPDATE dinh_muc SET trang_thai='Đã duyệt', nguoi_duyet_id=2, thoi_diem_duyet='2026-11-20 09:00:00' WHERE id=90"],
     "QT-TD-02: chỉ chủ quán duyệt"),
    ("D25", "KT-67", "Từ chối định mức không ghi lý do", "chặn",
     [DINH_MUC.format(tt="Chờ duyệt"),
      "UPDATE dinh_muc SET trang_thai='Từ chối', nguoi_duyet_id=1, thoi_diem_duyet='2026-11-20 09:00:00' WHERE id=90"],
     "CHECK constraint failed"),
    ("D26", "KT-67", "Bản định mức bị từ chối không có hiệu lực giữ tồn", "nhận",
     [DINH_MUC.format(tt="Chờ duyệt"),
      "UPDATE dinh_muc SET trang_thai='Từ chối', nguoi_duyet_id=1, thoi_diem_duyet='2026-11-20 09:00:00', "
      "ly_do_tu_choi='x' WHERE id=90"],
     ("SELECT count(*) FROM dinh_muc WHERE trang_thai='Đã duyệt' AND id=90", "0")),
    # --- KT-68: nháp ---
    ("D27", "KT-68", "Ghi sổ cái dòng nhập khi phiếu nhập còn Nháp", "chặn",
     ["INSERT INTO phieu_nhap(id,so_phieu,ngay_kd,thoi_diem,nha_cung_cap_id,nguoi_lap_id) "
      "VALUES(90,'PN-T90','2026-11-16','2026-11-16 07:30:00',1,13)",
      "INSERT INTO dong_nhap(id,phieu_nhap_id,nguyen_lieu_id,dvt_nhap,so_luong_giao,don_gia) VALUES(90,90,8,'kg',1,140000)",
      "INSERT INTO giao_dich_kho(thoi_diem,ngay_kd,nguyen_lieu_id,loai,so_luong,gia_von,dong_nhap_id,nhan_vien_id) "
      "VALUES('2026-11-16 07:30:00','2026-11-16',8,'Nhập',1,140000,90,13)"],
     "QT-KH-01: phiếu nhập còn Nháp"),
    ("D28", "KT-68", "Phiếu nhập Nháp → Đã nhập kho rồi ghi sổ; sau đó không thêm dòng", "chặn",
     ["INSERT INTO phieu_nhap(id,so_phieu,ngay_kd,thoi_diem,nha_cung_cap_id,nguoi_lap_id) "
      "VALUES(90,'PN-T90','2026-11-16','2026-11-16 07:30:00',1,13)",
      "INSERT INTO dong_nhap(id,phieu_nhap_id,nguyen_lieu_id,dvt_nhap,so_luong_giao,don_gia) VALUES(90,90,8,'kg',1,140000)",
      "UPDATE phieu_nhap SET trang_thai='Đã nhập kho' WHERE id=90",
      "INSERT INTO giao_dich_kho(thoi_diem,ngay_kd,nguyen_lieu_id,loai,so_luong,gia_von,dong_nhap_id,nhan_vien_id) "
      "VALUES('2026-11-16 07:30:00','2026-11-16',8,'Nhập',1,140000,90,13)",
      "INSERT INTO dong_nhap(phieu_nhap_id,nguyen_lieu_id,dvt_nhap,so_luong_giao,don_gia) VALUES(90,7,'kg',1,280000)"],
     "QT-KH-01: phiếu nhập đã nhập kho không thêm dòng"),
    ("D29", "KT-68", "Phiếu điều chỉnh lập thẳng ở Đã ghi sổ", "chặn",
     ["INSERT INTO phieu_dieu_chinh(so_phieu,loai,phieu_nhap_id,ly_do,nguoi_lap_id,thoi_diem,ngay_kd,trang_thai) "
      "VALUES('ĐC-T','Sửa phiếu nhập',1,'x',13,'2026-11-16 08:00:00','2026-11-16','Đã ghi sổ')"],
     "QT-KH-01: phiếu điều chỉnh lập ở Nháp"),
    ("D30", "KT-68", "Phiếu xuất lưu nháp, gửi quản lý ca xác nhận", "nhận",
     ["INSERT INTO phieu_xuat(id,so_phieu,loai,ngay_kd,thoi_diem_lap,nguoi_lap_id,trang_thai) "
      "VALUES(91,'HH-T91','Hủy hàng hỏng','2026-11-16','2026-11-16 08:00:00',13,'Nháp')",
      "INSERT INTO dong_xuat(phieu_xuat_id,nguyen_lieu_id,ma_lo,so_luong,gia_von) VALUES(91,1,'BHN-261114',1,12500)",
      "UPDATE phieu_xuat SET trang_thai='Chờ xác nhận' WHERE id=91"],
     ("SELECT trang_thai FROM phieu_xuat WHERE id=91", "Chờ xác nhận")),
    ("D31", "KT-68", "Chính sách điểm lưu nháp chưa có ngày hiệu lực, người ban hành", "nhận",
     ["INSERT INTO chinh_sach_diem(id,so_tien_moi_diem,han_diem_thang,so_thang_xet_hang,ngay_xet_hang,nguoi_lap_id) "
      "VALUES(9,20000,12,12,1,1)"],
     ("SELECT trang_thai FROM chinh_sach_diem WHERE id=9", "Nháp")),
    ("D32", "KT-68", "Ban hành chính sách điểm chưa có ngưỡng hạng", "chặn",
     ["INSERT INTO chinh_sach_diem(id,so_tien_moi_diem,han_diem_thang,so_thang_xet_hang,ngay_xet_hang,hieu_luc_tu,nguoi_lap_id) "
      "VALUES(9,20000,12,12,1,'2027-01-01',1)",
      "UPDATE chinh_sach_diem SET trang_thai='Đã ban hành', nguoi_ban_hanh_id=1, thoi_diem_ban_hanh='2026-12-01 09:00:00' WHERE id=9"],
     "F1.8.7: chính sách chưa có ngưỡng hạng"),
    ("D33", "KT-68", "Chính sách nháp không được đọc ở view ngưỡng hạng hiện hành", "nhận",
     ["INSERT INTO chinh_sach_diem(id,so_tien_moi_diem,han_diem_thang,so_thang_xet_hang,ngay_xet_hang,hieu_luc_tu,nguoi_lap_id) "
      "VALUES(9,20000,12,12,1,'2026-11-10',1)",
      "INSERT INTO nguong_hang(chinh_sach_diem_id,hang_thanh_vien_id,chi_tieu_toi_thieu) VALUES(9,1,0)"],
     ("SELECT DISTINCT chinh_sach_diem_id FROM v_nguong_hang_hien_hanh", "1")),
    ("D34", "KT-68", "Phát voucher theo đợt còn Nháp", "chặn",
     ["INSERT INTO dot_phat_voucher(id,so_dot,mau_voucher_id,nguoi_lap_id,han_dung,loi_nhan) "
      "VALUES(9,'DPV-T9',5,1,'2026-12-31','Lâu rồi chưa gặp')",
      "INSERT INTO voucher(id,ma_voucher,tai_khoan_khach_id,mau_voucher_id,loai_giam,muc_giam,hoa_don_toi_thieu,pham_vi,nguon,"
      "ngay_phat,han_dung) VALUES(9102,'V-T2',1,5,'Số tiền',50000,300000,'Tất cả','Đợt phát','2026-11-16','2026-12-31')",
      "INSERT INTO dong_dot_phat(dot_phat_voucher_id,tai_khoan_khach_id,voucher_id) VALUES(9,1,9102)"],
     "F1.8.9: đợt phát còn Nháp"),
    ("D35", "KT-68", "Đợt phát lập thẳng ở Đã phát", "chặn",
     ["INSERT INTO dot_phat_voucher(id,so_dot,mau_voucher_id,nguoi_lap_id,han_dung,trang_thai,thoi_diem_phat) "
      "VALUES(9,'DPV-T9',5,1,'2026-12-31','Đã phát','2026-11-16 09:00:00')"],
     "F1.8.9: đợt phát lập ở Nháp"),
    # --- KT-69: trả lại, rút lại, đếm lại ---
    ("D36", "KT-69", "Quản lý ca trả phiếu hủy hỏng về thủ kho sửa, có lý do", "nhận",
     PHIEU_XUAT + ["UPDATE phieu_xuat SET trang_thai='Nháp', ly_do_tra_lai='Ghi sai lô', nguoi_tra_lai_id=2, "
                   "thoi_diem_tra_lai='2026-11-16 09:00:00' WHERE id=90"],
     ("SELECT trang_thai || '|' || ly_do_tra_lai FROM phieu_xuat WHERE id=90", "Nháp|Ghi sai lô")),
    ("D37", "KT-69", "Thủ kho tự ghi lý do trả lại phiếu của mình", "chặn",
     PHIEU_XUAT + ["UPDATE phieu_xuat SET trang_thai='Nháp', ly_do_tra_lai='x', nguoi_tra_lai_id=13, "
                   "thoi_diem_tra_lai='2026-11-16 09:00:00' WHERE id=90"],
     "QT-KH-01: trả lại phiếu xuất phải do quản lý ca"),
    ("D38", "KT-69", "Chủ quán trả dòng kiểm kê tôm về đếm lại, có lý do", "nhận",
     ["UPDATE dong_kiem_ke SET trang_thai='Đếm lại', nguoi_duyet_id=1, thoi_diem_duyet='2026-11-15 07:30:00', "
      "ly_do_tu_choi='Đếm lại tủ đông số 2' WHERE id=3"],
     ("SELECT trang_thai FROM dong_kiem_ke WHERE id=3", "Đếm lại")),
    ("D39", "KT-69", "Dòng đang Đếm lại chuyển thẳng Đã duyệt", "chặn",
     ["UPDATE dong_kiem_ke SET trang_thai='Đếm lại', nguoi_duyet_id=1, thoi_diem_duyet='2026-11-15 07:30:00', "
      "ly_do_tu_choi='x' WHERE id=3",
      "UPDATE dong_kiem_ke SET trang_thai='Đã duyệt' WHERE id=3"],
     "QT-KH-04: chuyển trạng thái dòng kiểm kê không hợp lệ"),
    ("D40", "KT-69", "Quản lý ca trả phiếu chốt ca cho thu ngân đếm lại", "nhận",
     [CHOT_CA, "UPDATE phieu_chot_ca SET trang_thai='Trả lại', ly_do_tra_lai='Đếm lại két', nguoi_tra_lai_id=3, "
               "thoi_diem_tra_lai='2026-11-10 16:10:00' WHERE id=9"],
     ("SELECT trang_thai FROM phieu_chot_ca WHERE id=9", "Trả lại")),
    ("D41", "KT-69", "Nhận thẳng phiếu chốt ca đang Trả lại", "chặn",
     [CHOT_CA, "UPDATE phieu_chot_ca SET trang_thai='Trả lại', ly_do_tra_lai='x', nguoi_tra_lai_id=3, "
               "thoi_diem_tra_lai='2026-11-10 16:10:00' WHERE id=9",
      "UPDATE phieu_chot_ca SET trang_thai='Đã nhận', nguoi_nhan_id=3, thoi_diem_nhan='2026-11-10 16:20:00' WHERE id=9"],
     "QT-HD-07: chuyển trạng thái phiếu chốt ca không hợp lệ"),
    ("D42", "KT-69", "Trả lại việc decor đã hoàn tất", "chặn",
     ["UPDATE viec_decor SET ly_do_tra_lai='x', nguoi_tra_lai_id=2, thoi_diem_tra_lai='2026-11-15 18:25:00' WHERE id=1"],
     "QT-BG-12: chỉ trả lại việc decor đã báo xong, chưa hoàn tất"),
    ("D43", "KT-69", "Chủ quán trả lịch ca tuần chờ duyệt về Nháp, có lý do", "nhận",
     ["INSERT INTO lich_ca_tuan(id,tuan_bat_dau,nguoi_lap_id,thoi_diem_lap) VALUES(9,'2026-11-23',2,'2026-11-19 15:00:00')",
      "UPDATE lich_ca_tuan SET trang_thai='Chờ duyệt' WHERE id=9",
      "UPDATE lich_ca_tuan SET trang_thai='Nháp', ly_do_tra_lai='Thiếu phục vụ tối thứ Bảy', nguoi_tra_lai_id=1, "
      "thoi_diem_tra_lai='2026-11-19 18:00:00' WHERE id=9"],
     ("SELECT trang_thai || '|' || ly_do_tra_lai FROM lich_ca_tuan WHERE id=9", "Nháp|Thiếu phục vụ tối thứ Bảy")),
    # --- KT-70: đổi ca chờ người nhận ---
    ("D44", "KT-70", "Đổi ca: chờ người nhận → người nhận đồng ý → quản lý ca duyệt", "nhận",
     [DOI_CA, "UPDATE phieu_doi_ca SET trang_thai='Chờ duyệt', thoi_diem_dong_y='2026-11-09 09:30:00' WHERE id=9",
      "UPDATE phieu_doi_ca SET trang_thai='Đã duyệt', nguoi_duyet_id=2, thoi_diem_duyet='2026-11-09 10:00:00' WHERE id=9"],
     ("SELECT trang_thai FROM phieu_doi_ca WHERE id=9", "Đã duyệt")),
    ("D45", "KT-70", "Quản lý ca duyệt khi người nhận chưa đồng ý", "chặn",
     [DOI_CA, "UPDATE phieu_doi_ca SET trang_thai='Đã duyệt', nguoi_duyet_id=2, thoi_diem_duyet='2026-11-09 10:00:00' WHERE id=9"],
     "QT-NV-05: chuyển trạng thái phiếu đổi ca không hợp lệ"),
    ("D46", "KT-69", "Người xin rút lại phiếu đổi ca đang chờ người nhận", "nhận",
     [DOI_CA, "UPDATE phieu_doi_ca SET trang_thai='Đã rút', thoi_diem_rut='2026-11-09 09:10:00' WHERE id=9"],
     ("SELECT trang_thai FROM phieu_doi_ca WHERE id=9", "Đã rút")),
    # --- KT-71: hủy yêu cầu ---
    ("D47", "KT-71", "Khách hủy yêu cầu gọi thanh toán: thông báo đánh dấu hủy", "nhận",
     ["UPDATE thong_bao SET da_huy=1, thoi_diem_huy='2026-11-14 18:42:00' WHERE id=1"],
     ("SELECT da_huy FROM thong_bao WHERE id=1", "1")),
    ("D48", "KT-71", "Bỏ hủy thông báo đã hủy", "chặn",
     ["UPDATE thong_bao SET da_huy=1, thoi_diem_huy='2026-11-14 18:42:00' WHERE id=1",
      "UPDATE thong_bao SET da_huy=0, thoi_diem_huy=NULL WHERE id=1"],
     "YC-BG-06: thông báo đã hủy không bỏ hủy"),
    # --- KT-62: cột còn thiếu ---
    ("D49", "KT-62", "Đủ 27 cột và bảng phu_thu_khu_vuc bổ sung theo màn hình", "nhận", [],
     ("SELECT count(*) FROM (VALUES ('tai_khoan','cach_doi_nguoi_truc'),('khu_vuc','tien_to_ma_ban'),"
      "('ca_lam_viec','co_ds_dong_quan'),('phuong_thuc_tt','mau_noi_dung_ck'),('phuong_thuc_tt','hien_tren_man_tt'),"
      "('phu_kien_decor','don_vi'),('yc_decor_phu_kien','nguyen_lieu_id'),('yc_decor_phu_kien','so_luong_vat_tu'),"
      "('yc_decor_phu_kien','ly_do_tu_choi'),('huy_mon','ly_do_tu_choi'),('nhom_mon','hien_tren_app'),"
      "('nhom_mon','dang_dung'),('mon','mo_ta'),('phieu_ban_hanh_gia','ly_do'),('nha_cung_cap','nguoi_lien_he'),"
      "('nha_cung_cap','ghi_chu'),('phieu_de_nghi_nhap','ghi_chu'),('phieu_nhap','phieu_de_nghi_nhap_id'),"
      "('phieu_xuat','phieu_nhap_id'),('dong_xuat','ly_do'),('dong_xuat','so_can_thuc_te'),('dong_xuat','nguon'),"
      "('de_nghi_giam_gia','ly_do_tu_choi'),('nhan_vien','dia_chi'),('cham_cong','ghi_chu'),"
      "('nguong_hang','hien_tren_hd_dat_ban'),('dot_phat_voucher','loi_nhan'),('phu_thu_khu_vuc','khu_vuc_id')) v "
      "WHERE EXISTS (SELECT 1 FROM pragma_table_info(v.column1) WHERE name=v.column2)", "28")),
    ("D50", "KT-62", "Ban hành phiếu giá không ghi lý do", "chặn",
     ["INSERT INTO phieu_ban_hanh_gia(id,so_phieu,hieu_luc_tu,nguoi_lap_id) VALUES(9,'BHG-T9','2026-12-01 00:00:00',1)",
      "UPDATE phieu_ban_hanh_gia SET trang_thai='Đã ban hành' WHERE id=9"],
     "CHECK constraint failed"),
    ("D51", "KT-62", "Gắn phụ thu phòng riêng cho khu tầng 1", "chặn",
     ["INSERT INTO phu_thu_khu_vuc(phu_thu_id,khu_vuc_id) VALUES(1,1)"],
     "QT-HD-03: chỉ gắn phụ thu phòng riêng cho khu phòng riêng"),
]

CHECKS = [
    ("S2", "Hóa đơn B05: tổng phải trả", "1018000", "SELECT tong_phai_tra FROM v_hoa_don WHERE id=1"),
    ("S3", "Hóa đơn P02: tổng phải trả", "4927000", "SELECT tong_phai_tra FROM v_hoa_don WHERE id=2"),
    ("S5", "Ca B: chênh lệch tiền mặt", "-20000", "SELECT chenh_lech FROM v_dong_chot_ca WHERE phieu_chot_ca_id=2 AND phuong_thuc_tt_id=1"),
    ("S7", "Mọi nguyên liệu: tồn sổ sách bằng tổng sổ cái", "0",
     "SELECT count(*) FROM nguyen_lieu n WHERE abs(n.ton_so_sach - (SELECT coalesce(sum(so_luong),0) FROM giao_dich_kho "
     "WHERE nguyen_lieu_id=n.id)) > 0.0005"),
    ("S8", "Xuất bán của B05, P02 do trigger ghi (đúng lô FEFO sau khi bán cả ngày 14/11)",
     "BHN-260926:-21.0 TOM-261114:-0.1 NGO-261030:-0.1 BHN-260926:-52.0 BHN-261114:-33.0 TOM-261114:-0.4 NGO-261030:-0.8 NGO-261115:-0.2",
     "SELECT group_concat(ma_lo || ':' || so_luong, ' ') FROM (SELECT ma_lo, so_luong FROM giao_dich_kho "
     "WHERE loai='Xuất bán' AND dong_hoa_don_id IN (SELECT id FROM dong_hoa_don WHERE hoa_don_id IN (1,2)) ORDER BY id)"),
    ("S9", "Bàn có order mở mà không Đang phục vụ/Chờ thanh toán, hoặc ngược lại", "0",
     "SELECT count(*) FROM ban b WHERE (EXISTS (SELECT 1 FROM v_ban_dang_mo WHERE ban_id=b.id)) "
     "<> (b.trang_thai IN ('Đang phục vụ','Chờ thanh toán'))"),
]


def fresh(src):
    c = sqlite3.connect(":memory:")
    src.backup(c)
    c.execute("PRAGMA foreign_keys = ON")
    return c


def main(path):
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
        ghi = ""
        if ky_vong == "chặn":
            dat = loi is not None and buoc == len(sqls) - 1 and mong in loi
            if not dat:
                ghi = f"\n      (mong lỗi ở bước cuối, chứa: {mong})"
        else:
            dat = loi is None
            if dat and mong:
                v = str(c.execute(mong[0]).fetchone()[0])
                dat = v == mong[1]
                ghi = f"\n      → {v}" + ("" if dat else f" (mong {mong[1]})")
        ok += dat
        out.append(f"{cid:5} {'ĐẠT ' if dat else 'SAI '} {kt:6} kỳ vọng {ky_vong:4} → {'Chặn' if loi else 'Nhận'}: {mota}"
                   + (f"\n      {loi}" if loi else "") + ghi)
        c.close()
    for cid, mota, mong, sql in CHECKS:
        c = fresh(src)
        v = str(c.execute(sql).fetchone()[0])
        dat = v == mong
        ok += dat
        out.append(f"{cid:5} {'ĐẠT ' if dat else 'SAI '} —      {mota}: {v}" + ("" if dat else f" (mong {mong})"))
        c.close()
    tong = len(CASES) + len(CHECKS)
    out.append(f"\nĐạt {ok}/{tong}")
    print("\n".join(out))
    return ok == tong


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(0 if main(sys.argv[1]) else 1)
