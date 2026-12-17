"""BỘ CŨ, chỉ chạy được với schema ngày 12/12/2026 (trước khi chuẩn hóa BCNF); giữ làm minh chứng cho báo cáo
kiểm toán CSDL SQLite. Schema hiện tại kiểm bằng run_bcnf_tests, run_dong_bo_tests, run_kich_ban_tests,
run_ma_cu_tests, run_nhom_a_tests.

Ca thử cơ chế SQLite: khóa ngoại theo kết nối, giao dịch, chỉ mục."""
import sqlite3, sys, shutil, os, tempfile
sys.stdout.reconfigure(encoding="utf-8")
SRC = sys.argv[1]
tmp = tempfile.mkdtemp()
db = os.path.join(tmp, "e.db")
shutil.copy(SRC, db)
for ext in ("-wal", "-shm"):
    if os.path.exists(SRC + ext):
        shutil.copy(SRC + ext, db + ext)

# E1: kết nối mới không bật PRAGMA thì khóa ngoại tắt
c = sqlite3.connect(db, isolation_level=None)
print("E1 PRAGMA foreign_keys mặc định của kết nối mới:", c.execute("PRAGMA foreign_keys").fetchone()[0])
c.execute("BEGIN")
try:
    c.execute("INSERT INTO ban(ma,khu_vuc_id,so_cho,ma_qr) VALUES('BX',999,4,'QR-X')")
    print("E1 chèn ban với khu_vuc_id=999 (không tồn tại) khi chưa bật PRAGMA: NHẬN")
except Exception as e:
    print("E1 bị chặn:", e)
c.execute("ROLLBACK")
c.execute("PRAGMA foreign_keys=ON")
try:
    c.execute("INSERT INTO ban(ma,khu_vuc_id,so_cho,ma_qr) VALUES('BX',999,4,'QR-X')")
    print("E1b sau khi bật: NHẬN (sai)")
except Exception as e:
    print("E1b sau khi bật PRAGMA: CHẶN –", e)
print("E2 journal_mode:", c.execute("PRAGMA journal_mode").fetchone()[0])

# E3: ON DELETE mặc định NO ACTION; xóa danh mục cha có con
for t, w in [("khu_vuc", "id=1"), ("nhom_mon", "id=1"), ("phuong_thuc_tt", "id=1"), ("goi_decor", "id=1"), ("vi_tri", "id=1")]:
    c.execute("SAVEPOINT s")
    try:
        c.execute(f"DELETE FROM {t} WHERE {w}")
        print(f"E3 xóa {t} {w}: NHẬN")
    except Exception as e:
        print(f"E3 xóa {t} {w}: CHẶN – {e}")
    c.execute("ROLLBACK TO s"); c.execute("RELEASE s")

# E4: thanh toán không bọc giao dịch: khoản thanh toán còn lại sau khi đổi trạng thái thất bại
c.execute("INSERT INTO don_goi_mon(id,so_order,ngay_kd,ban_id,so_khach,thoi_diem_mo,nguoi_mo_id) VALUES(800,'OD-E4','2026-11-15',(SELECT id FROM ban WHERE ma='B01'),4,'2026-11-15 19:00:00',5)")
c.execute("INSERT INTO dong_order(id,don_goi_mon_id,mon_id,so_luong_goi,gia_luc_goi,nguoi_goi_id,thoi_diem_goi,han_ra_mon,trang_thai) VALUES(8001,800,2,3,65000,7,'2026-11-15 19:05:00','2026-11-15 19:15:00','Chờ làm')")
c.execute("INSERT INTO hoa_don(id,so_hoa_don,don_goi_mon_id,ngay_kd,ban_id,so_khach,nguoi_lap_id,thoi_diem_lap) VALUES(900,'HD-E4',800,'2026-11-15',(SELECT id FROM ban WHERE ma='B01'),4,6,'2026-11-15 21:00:00')")
c.execute("INSERT INTO dong_hoa_don(hoa_don_id,dong_order_id,so_luong,don_gia) VALUES(900,8001,3,65000)")
c.execute("INSERT INTO khoan_thanh_toan(hoa_don_id,phuong_thuc_tt_id,so_tien,tien_khach_dua,thoi_diem,thu_ngan_id) VALUES(900,1,100000,100000,'2026-11-15 21:05:00',6)")
try:
    c.execute("UPDATE hoa_don SET trang_thai='Đã thanh toán', thoi_diem_thanh_toan='2026-11-15 21:05:00', phan_ca_id=(SELECT min(id) FROM phan_ca) WHERE id=900")
except Exception as e:
    print("E4 đổi trạng thái bị chặn:", e)
print("E4 khoản thanh toán còn lại khi không bọc BEGIN…ROLLBACK:", c.execute("SELECT count(*), sum(so_tien) FROM khoan_thanh_toan WHERE hoa_don_id=900").fetchone())
# E5: bổ sung khoản đủ rồi thanh toán
c.execute("INSERT INTO khoan_thanh_toan(hoa_don_id,phuong_thuc_tt_id,so_tien,ma_giao_dich,thoi_diem,thu_ngan_id) VALUES(900,2,95000,'FT1','2026-11-15 21:06:00',6)")
c.execute("UPDATE hoa_don SET trang_thai='Đã thanh toán', thoi_diem_thanh_toan='2026-11-15 21:06:00', phan_ca_id=(SELECT min(id) FROM phan_ca) WHERE id=900")
print("E5 thanh toán đủ 195.000: trạng thái", c.execute("SELECT trang_thai FROM hoa_don WHERE id=900").fetchone()[0])
# E6: thanh toán xong nhưng order vẫn Đang mở, giữ tồn không xuất – CSDL không kiểm
print("E6 order sau thanh toán:", c.execute("SELECT trang_thai FROM don_goi_mon WHERE id=800").fetchone()[0],
      "; giao_dich_kho Xuất bán của hóa đơn:", c.execute("SELECT count(*) FROM giao_dich_kho g JOIN dong_hoa_don d ON d.id=g.dong_hoa_don_id WHERE d.hoa_don_id=900").fetchone()[0])
# E7: sau khi thanh toán, sửa khoản tiền mặt
c.execute("UPDATE khoan_thanh_toan SET so_tien=1 WHERE hoa_don_id=900 AND phuong_thuc_tt_id=1")
print("E7 tổng khoản sau UPDATE:", c.execute("SELECT sum(so_tien) FROM khoan_thanh_toan WHERE hoa_don_id=900").fetchone()[0], "so với tong_phai_tra",
      c.execute("SELECT tong_phai_tra FROM hoa_don WHERE id=900").fetchone()[0])
# E8: đóng order Thanh toán khi dòng chưa vào hóa đơn đủ
c.execute("INSERT INTO dong_order(id,don_goi_mon_id,mon_id,so_luong_goi,gia_luc_goi,nguoi_goi_id,thoi_diem_goi,han_ra_mon,trang_thai) VALUES(8003,800,3,2,50000,7,'2026-11-15 21:10:00','2026-11-15 21:18:00','Chờ làm')")
c.execute("UPDATE don_goi_mon SET trang_thai='Đã đóng', ly_do_dong='Thanh toán', thoi_diem_dong='2026-11-15 21:20:00' WHERE id=800")
print("E8 đóng order khi dòng 8003 (100.000) chưa có hóa đơn:", c.execute("SELECT trang_thai FROM don_goi_mon WHERE id=800").fetchone()[0])
# E9: mở order trên bàn trạng thái 'Chờ dọn' / ban.trang_thai không đồng bộ với order
print("E9 trạng thái bàn B01 trong khi có order (đã đóng):", c.execute("SELECT trang_thai FROM ban WHERE ma='B01'").fetchone()[0])

# E10: chỉ mục cho các cột khóa ngoại
fk_cols = []
for (t,) in c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall():
    for row in c.execute(f"PRAGMA foreign_key_list({t})").fetchall():
        fk_cols.append((t, row[3], row[2]))
idx_first = {}
for (t,) in c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall():
    firsts = set()
    pk = [r[1] for r in sorted(c.execute(f"PRAGMA table_info({t})").fetchall(), key=lambda r: r[5]) if r[5] > 0]
    if pk: firsts.add(pk[0])
    for il in c.execute(f"PRAGMA index_list({t})").fetchall():
        cols = c.execute(f"PRAGMA index_info({il[1]})").fetchall()
        if cols:
            partial = il[4]
            firsts.add(cols[0][2] + ("*" if partial else ""))
    idx_first[t] = firsts
missing = [(t, col, ref) for t, col, ref in fk_cols if col not in idx_first[t]]
partial_only = [(t, col, ref) for t, col, ref in fk_cols if col not in idx_first[t] and col + "*" in idx_first[t]]
print(f"E10 số khóa ngoại: {len(fk_cols)}; không có chỉ mục (kể cả chỉ có chỉ mục điều kiện): {len(missing)}")
audit_cols = {"tao_boi", "sua_boi"}
print("E10 không tính tao_boi/sua_boi:", len([m for m in missing if m[1] not in audit_cols]))
print("E10 danh sách:", "; ".join(f"{t}.{col}" for t, col, ref in missing if col not in audit_cols))
print("E10 chỉ có chỉ mục có điều kiện:", "; ".join(f"{t}.{col}" for t, col, ref in partial_only))

# E11: kế hoạch truy vấn các truy vấn trigger nóng
for label, q in [
    ("tổng khoan_thanh_toan theo hóa đơn", "SELECT sum(so_tien) FROM khoan_thanh_toan WHERE hoa_don_id=1"),
    ("hóa đơn theo order (không lọc trạng thái)", "SELECT * FROM hoa_don WHERE don_goi_mon_id=1"),
    ("giao_dich_diem theo hóa đơn", "SELECT * FROM giao_dich_diem WHERE hoa_don_id=1"),
    ("huy_mon theo dòng order", "SELECT * FROM huy_mon WHERE dong_order_id=1"),
    ("dong_nhap theo phiếu", "SELECT * FROM dong_nhap WHERE phieu_nhap_id=1"),
    ("lo_hang theo dong_nhap", "SELECT * FROM lo_hang WHERE dong_nhap_id=1"),
    ("phieu_chot_ca theo phan_ca", "SELECT 1 FROM phieu_chot_ca WHERE phan_ca_id=1"),
    ("v_gia_hien_hanh", "SELECT * FROM v_gia_hien_hanh"),
    ("order mở chứa bàn (trigger trg_order_ban_them)", "SELECT 1 FROM don_goi_mon o WHERE o.trang_thai='Đang mở' AND (o.ban_ghep_id=5 OR 5 IN (o.ban_id,o.ban_ghep_id))"),
]:
    plan = " / ".join(r[3] for r in c.execute("EXPLAIN QUERY PLAN " + q).fetchall())
    print(f"E11 {label}: {plan}")
