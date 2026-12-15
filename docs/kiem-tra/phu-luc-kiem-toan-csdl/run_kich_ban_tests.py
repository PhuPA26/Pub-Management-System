"""Thử kịch bản ngày 14/11 của seed (KT-59) và trigger ảnh chụp kiểm kê (T47 của KT-39).
Mỗi số tính từ chứng từ phải bằng số của biểu mẫu 01, 02, 03, 05, không đọc từ bảng chụp số liệu.
Mỗi ca ghi chạy trên một bản sao trong bộ nhớ, có PRAGMA foreign_keys = ON.
Cách chạy: python -I run_kich_ban_tests.py <đường dẫn quan_nhau.db>"""
import sqlite3
import sys

N = "'2026-11-14'"
HD = f"FROM hoa_don h WHERE h.ngay_kd={N} AND h.trang_thai='Đã thanh toán'"
TIEN = ("SELECT group_concat(x, '|') FROM (SELECT sum(k.so_tien) AS x FROM khoan_thanh_toan k JOIN hoa_don h ON h.id=k.hoa_don_id "
        "WHERE h.phan_ca_id={ca} GROUP BY k.phuong_thuc_tt_id ORDER BY k.phuong_thuc_tt_id)")
TON = ("SELECT group_concat(x, '|') FROM (SELECT round(sum(so_luong),3) AS x FROM giao_dich_kho "
       "WHERE nguyen_lieu_id IN (1,2,3,4,5,7,8) AND thoi_diem <= '2026-11-15 00:50:00' GROUP BY nguyen_lieu_id ORDER BY nguyen_lieu_id)")
# Các bảng để trống đúng quy tắc hoặc vì kịch bản không có sự việc đó
RONG = "dong_ds_ban_chay,dong_order_tach,ds_ban_chay,order_ban_ghep"

# (mã, nguồn, mô tả, câu kiểm, giá trị mong đợi)
CHECKS = [
    ("K01", "Mẫu 05 §1", "Số hóa đơn, lượt khách, tạm tính, giảm, phụ thu, hoàn, doanh thu thuần cả ngày",
     f"SELECT so_hoa_don||'|'||luot_khach||'|'||tam_tinh||'|'||giam_gia||'|'||phu_thu||'|'||hoan_tien||'|'||doanh_thu_thuan "
     f"FROM v_doanh_thu_ngay WHERE ngay_kd={N}", "62|218|49060000|1240000|980000|150000|48650000"),
    ("K02", "Mẫu 05 §1", "Ca A: hóa đơn, khách, tạm tính, giảm, phụ thu",
     f"SELECT count(*)||'|'||sum(so_khach)||'|'||sum(tam_tinh)||'|'||sum(tien_giam_uu_dai+tien_giam_ngoai_ct)||'|'||sum(phu_thu_phong_rieng) {HD} AND phan_ca_id=10",
     "14|41|7760000|110000|0"),
    ("K03", "Mẫu 05 §1", "Ca B: hóa đơn, khách, tạm tính, giảm, phụ thu",
     f"SELECT count(*)||'|'||sum(so_khach)||'|'||sum(tam_tinh)||'|'||sum(tien_giam_uu_dai+tien_giam_ngoai_ct)||'|'||sum(phu_thu_phong_rieng) {HD} AND phan_ca_id=12",
     "48|177|41300000|1130000|980000"),
    ("K04", "Mẫu 03 §3", "Ca A: tiền mặt, chuyển khoản, thẻ theo từng khoản thanh toán", TIEN.format(ca=10), "1500000|5550000|600000"),
    ("K05", "Mẫu 03 §3", "Ca B: tiền mặt, chuyển khoản, thẻ theo từng khoản thanh toán", TIEN.format(ca=12), "17850000|21400000|1900000"),
    ("K06", "Mẫu 05 §5", "KM-11: số hóa đơn, tiền giảm",
     f"SELECT count(*)||'|'||sum(tien_giam_uu_dai) {HD} AND chuong_trinh_giam_gia_id=1", "19|820000"),
    ("K07", "QT-HD-02", "Hóa đơn từ 1.000.000 đồng không áp KM-11, hoặc dưới mức mà được áp",
     f"SELECT count(*) {HD} AND (h.tam_tinh >= 1000000) <> (h.chuong_trinh_giam_gia_id IS NOT NULL)", "0"),
    ("K08", "QT-HD-02, 08", "Tiền giảm KM-11 khác 5% tiền món ăn làm tròn 1.000 đồng",
     f"SELECT count(*) {HD} AND h.chuong_trinh_giam_gia_id=1 AND h.tien_giam_uu_dai <> 1000*CAST(round((SELECT sum(d.so_luong*o.gia_luc_goi) "
     "FROM dong_hoa_don d JOIN dong_order o ON o.id=d.dong_order_id JOIN mon m ON m.id=o.mon_id JOIN nhom_mon n ON n.id=m.nhom_mon_id "
     "WHERE d.hoa_don_id=h.id AND n.loai='Món ăn')*0.05/1000) AS INTEGER)", "0"),
    ("K09", "Mẫu 05 §5", "Giảm ngoài chương trình: số hóa đơn, tiền, đều có đề nghị đã duyệt cùng số tiền",
     f"SELECT count(*)||'|'||sum(h.tien_giam_ngoai_ct)||'|'||sum(EXISTS(SELECT 1 FROM de_nghi_giam_gia g WHERE g.don_goi_mon_id=h.don_goi_mon_id "
     f"AND g.trang_thai='Đã duyệt' AND g.so_tien_giam=h.tien_giam_ngoai_ct)) {HD} AND h.tien_giam_ngoai_ct>0", "3|420000|3"),
    ("K10", "QT-HD-03", "Phụ thu phòng riêng khác 10% sau giảm, hoặc tính cho bàn ngoài khu P",
     f"SELECT count(*) {HD} AND h.phu_thu_phong_rieng <> CASE WHEN (SELECT ban_id FROM don_goi_mon WHERE id=h.don_goi_mon_id) >= 27 "
     "THEN 1000*CAST(round((h.tam_tinh-h.tien_giam_uu_dai-h.tien_giam_ngoai_ct)*0.1/1000) AS INTEGER) ELSE 0 END", "0"),
    ("K11", "Mẫu 03 §2", "Phiếu hoàn HT-20261114-01: hóa đơn, bàn, món, tiền, trạng thái",
     "SELECT h.so_hoa_don||'|'||b.ma||'|'||m.ma||'|'||r.so_tien||'|'||p.trang_thai FROM phieu_hoan_tien p JOIN dong_hoan r ON r.phieu_hoan_tien_id=p.id "
     "JOIN hoa_don h ON h.id=p.hoa_don_id JOIN don_goi_mon o ON o.id=h.don_goi_mon_id JOIN ban b ON b.id=o.ban_id "
     "JOIN dong_hoa_don d ON d.id=r.dong_hoa_don_id JOIN dong_order g ON g.id=d.dong_order_id JOIN mon m ON m.id=g.mon_id",
     "HD-20261114-0039|S07|M034|150000|Đã duyệt"),
    ("K12", "Mẫu 05 §2", "Số bán: nem, ngô, ba chỉ, lẩu, gà, mực, bia hơi, bia chai, coca",
     "SELECT group_concat(so_luong, '|') FROM (SELECT v.so_luong FROM (VALUES (1,2),(2,3),(3,6),(4,7),(5,4),(6,5),(7,9),(8,8),(9,10)) t "
     f"JOIN v_mon_ban_chay v ON v.mon_id=t.column2 AND v.ngay_kd={N} ORDER BY t.column1)", "38|31|23|22|19|7|240|186|41"),
    ("K13", "Mẫu 05 §4", "Bar, Bếp, Bếp nướng: số món, số món trễ, giây trung bình",
     "SELECT group_concat(x, ' ') FROM (SELECT count(*)||'/'||sum(tre_han)||'/'||CAST(round(avg(strftime('%s',thoi_diem_xong)-strftime('%s',bat_dau_tinh))) AS INTEGER) AS x "
     f"FROM v_thoi_gian_ra_mon WHERE ngay_kd={N} GROUP BY noi_che_bien ORDER BY noi_che_bien)", "512/4/130 214/17/700 86/5/785"),
    ("K14", "Mẫu 05 §4", "Gà rang muối trễ, hạn trong 19:30–20:30",
     "SELECT count(*) FROM v_thoi_gian_ra_mon WHERE ma='M021' AND tre_han=1 AND han_ra_mon BETWEEN '2026-11-14 19:30:00' AND '2026-11-14 20:30:00'", "6"),
    ("K15", "Mẫu 05 §4", "Gọi mực bị chặn: số lần, lần đầu sau lúc hết tồn 20:31",
     f"SELECT count(*)||'|'||(min(thoi_diem) > '2026-11-14 20:31:00') FROM nhat_ky_goi_bi_chan WHERE ngay_kd={N} AND mon_id=5", "9|1"),
    ("K16", "Mẫu 05 §5", "Hủy món sau chế biến: số lần, giá trị theo giá bán, người duyệt",
     "SELECT count(*)||'|'||sum(h.so_luong*d.gia_luc_goi)||'|'||group_concat(DISTINCT h.nguoi_duyet_id) FROM huy_mon h JOIN dong_order d ON d.id=h.dong_order_id "
     "WHERE h.giai_doan='Sau chế biến' AND h.trang_thai='Đã duyệt'", "6|410000|2"),
    ("K17", "Mẫu 02 §3", "Sổ cái lúc đếm 00:50: bia, coca, tôm, ngô, đậu phộng, mực, thịt", TON, "174.0|67.0|1.4|0.8|6.0|0.0|0.0"),
    ("K18", "Mẫu 02 §2.2", "Xuất bán theo lô ngày 14/11",
     f"SELECT group_concat(x, ' ') FROM (SELECT ma_lo||':'||round(-sum(so_luong),3) AS x FROM giao_dich_kho WHERE ngay_kd={N} AND loai='Xuất bán' "
     "AND ma_lo IS NOT NULL AND nguyen_lieu_id<>6 GROUP BY nguyen_lieu_id, ma_lo ORDER BY nguyen_lieu_id, ma_lo)",
     "BHN-260926:186.0 COC-261020:41.0 TOM-261110:0.6 TOM-261114:1.6 NGO-261030:3.1 DP-261101:4.0"),
    ("K19", "Mẫu 01 §3", "Bia lúc 18:44 trước khi B05 gửi: sổ sách, bàn khác đang giữ",
     "SELECT (SELECT round(sum(so_luong)) FROM giao_dich_kho WHERE nguyen_lieu_id=1 AND thoi_diem<'2026-11-14 18:44:00')||'|'||"
     "(SELECT sum(g.luong_giu) FROM giu_ton g JOIN dong_order d ON d.id=g.dong_order_id JOIN hoa_don h ON h.don_goi_mon_id=d.don_goi_mon_id "
     "WHERE g.nguyen_lieu_id=1 AND d.don_goi_mon_id<>1 AND d.thoi_diem_goi<'2026-11-14 18:44:00' AND h.thoi_diem_thanh_toan>'2026-11-14 18:44:00')",
     "334.0|66.0"),
    ("K20", "Mẫu 01 §3", "Số phần đã gọi trước B05: lẩu lúc 18:45, ngô lúc 19:55 và 20:10 (còn bán 21, 19, 15)",
     "SELECT (SELECT 36-sum(so_luong_goi) FROM dong_order WHERE mon_id=7 AND id<>4 AND thoi_diem_goi<='2026-11-14 18:45:00')||'|'||"
     "(SELECT 40-sum(so_luong_goi) FROM dong_order WHERE mon_id=3 AND id<>7 AND thoi_diem_goi<='2026-11-14 19:55:00')||'|'||"
     "(SELECT 40-sum(so_luong_goi) FROM dong_order WHERE mon_id=3 AND id<>8 AND thoi_diem_goi<='2026-11-14 20:10:00')", "21|19|15"),
    ("K21", "Mẫu 05", "Báo cáo ngày đã chốt lệch số tính từ chứng từ",
     "SELECT count(*) FROM bao_cao_ngay b JOIN v_doanh_thu_ngay v ON v.ngay_kd=b.ngay_kd WHERE b.so_hoa_don<>v.so_hoa_don OR b.luot_khach<>v.luot_khach "
     "OR b.tam_tinh<>v.tam_tinh OR b.giam_gia<>v.giam_gia OR b.phu_thu<>v.phu_thu OR b.hoan_tien<>v.hoan_tien", "0"),
    ("K22", "QT-BG-01", "Hai order trùng giờ trên cùng một bàn",
     "SELECT count(*) FROM don_goi_mon a JOIN don_goi_mon b ON a.ban_id=b.ban_id AND a.id<b.id AND a.thoi_diem_mo<b.thoi_diem_dong AND b.thoi_diem_mo<a.thoi_diem_dong", "0"),
    ("K23", "KT-59", "Bảng còn trống sau seed", None, RONG),
]

KK = ("INSERT INTO dong_kiem_ke(bien_ban_kiem_ke_id,nguyen_lieu_id,ma_lo,ton_so_sach,so_thuc_te,nguoi_dem_id,thoi_diem_dem) "
      "VALUES(90,1,{lo},{ton},{ton},12,'2026-11-16 01:00:00')")
BB = ("INSERT INTO bien_ban_kiem_ke(id,so_bien_ban,ngay_kd,loai,thoi_diem_bat_dau,nguoi_lap_id) "
      "VALUES(90,'KK-T90','2026-11-15','Cuối ngày','2026-11-16 01:00:00',2)")
LOI = "QT-KH-04: tồn sổ sách chụp lúc đếm"
CASES = [
    ("T47a", "chặn", "Chụp tồn bia 174 khi sổ cái là 87", [BB, KK.format(lo="NULL", ton=174)]),
    ("T47b", "nhận", "Chụp tồn bia 87 đúng sổ cái, đếm cả nguyên liệu", [BB, KK.format(lo="NULL", ton=87)]),
    ("T47c", "chặn", "Đếm theo lô BHN-260926 (đã hết) mà chụp tồn cả nguyên liệu", [BB, KK.format(lo="'BHN-260926'", ton=87)]),
    ("T47d", "nhận", "Đếm theo lô BHN-261114, chụp tồn của lô", [BB, KK.format(lo="'BHN-261114'", ton=87)]),
    ("T47e", "chặn", "Sửa ảnh chụp của dòng tôm chờ duyệt", ["UPDATE dong_kiem_ke SET ton_so_sach=0.8 WHERE id=3"]),
]


def fresh(src):
    c = sqlite3.connect(":memory:")
    src.backup(c)
    c.execute("PRAGMA foreign_keys = ON")
    return c


def main(path):
    src = sqlite3.connect(path)
    ok = 0
    for ma, nguon, mota, sql, mong in CHECKS:
        if sql is None:
            ten = [r[0] for r in src.execute("SELECT name FROM sqlite_schema WHERE type='table' AND name NOT LIKE 'sqlite%' ORDER BY name")]
            v = ",".join(t for t in ten if not src.execute(f"SELECT EXISTS(SELECT 1 FROM {t})").fetchone()[0])
        else:
            v = str(src.execute(sql).fetchone()[0])
        ok += v == mong
        print(f"{ma:5} {'ĐẠT ' if v == mong else 'SAI '} {nguon:12} {mota}: {v}" + ("" if v == mong else f" (mong {mong})"))
    for ma, ky_vong, mota, sqls in CASES:
        c, loi, buoc = fresh(src), None, 0
        for i, s in enumerate(sqls):
            try:
                c.execute(s)
            except sqlite3.Error as e:
                loi, buoc = str(e), i
                break
        dat = loi is None if ky_vong == "nhận" else loi is not None and buoc == len(sqls) - 1 and LOI in loi
        ok += dat
        print(f"{ma:5} {'ĐẠT ' if dat else 'SAI '} KT-39        kỳ vọng {ky_vong} → {'Chặn' if loi else 'Nhận'}: {mota}" + (f"\n      {loi}" if loi else ""))
        c.close()
    tong = len(CHECKS) + len(CASES)
    print(f"\nĐạt {ok}/{tong}")
    return ok == tong


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(0 if main(sys.argv[1]) else 1)
