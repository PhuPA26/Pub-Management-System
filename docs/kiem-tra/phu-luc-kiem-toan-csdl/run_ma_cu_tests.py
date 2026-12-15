"""Thử các sửa đổi của ba mã cũ KT-21 (lịch ca), KT-25 (mã lô), KT-30 (tham số).
Mỗi ca chạy trên một bản sao trong bộ nhớ của CSDL, có PRAGMA foreign_keys = ON.
Ca "chặn" chỉ đạt khi bước cuối bị chặn VÀ thông báo lỗi chứa đúng chuỗi mong đợi.
Ca "nhận" đạt khi mọi bước chạy được và câu kiểm cho đúng giá trị mong đợi.
Cách chạy: python -I run_ma_cu_tests.py <đường dẫn quan_nhau.db>"""
import sqlite3
import sys

LICH = "INSERT INTO lich_ca_tuan(id,tuan_bat_dau,nguoi_lap_id,thoi_diem_lap) VALUES(9,'2026-11-23',2,'2026-11-19 15:00:00')"
PC = ("INSERT INTO phan_ca(id,nhan_vien_id,ngay,ca_lam_viec_id,vi_tri_id,vai_thu_ngan) VALUES({id},{nv},'2026-11-23',{ca},3,'{vai}')")
GUI = "UPDATE lich_ca_tuan SET trang_thai='Chờ duyệt' WHERE id=9"
DUYET = "UPDATE lich_ca_tuan SET trang_thai='Đã duyệt', nguoi_duyet_id={nv}, thoi_diem_duyet='2026-11-20 18:00:00' WHERE id=9"
CA_A = PC.format(id=901, nv=4, ca=1, vai="Cả hai")
CA_B = [PC.format(id=902, nv=5, ca=2, vai="Phụ trách bàn"), PC.format(id=903, nv=6, ca=2, vai="Thanh toán")]
DC = ("INSERT INTO dieu_chuyen_trong_ca(phan_ca_id,vai_cu,vai_moi,thoi_diem,ly_do,nguoi_dieu_chuyen_id) "
      "VALUES({pc},'{cu}','{moi}','2026-11-14 20:00:00','Đổi việc giữa ca',{nv})")
LO = "INSERT INTO lo_hang(nguyen_lieu_id,ma_lo,dong_nhap_id,han_su_dung,so_luong_nhap) VALUES({nl},'{ma}',NULL,'2027-12-01',24)"
VAI = "SELECT group_concat(vai_thu_ngan,'|') FROM (SELECT vai_thu_ngan FROM phan_ca WHERE id IN (11,12) ORDER BY id)"
SAI_VAI = "QT-NV-06: mỗi ca phải có đúng một thu ngân"

CASES = [
    # --- KT-21: đúng một người phụ trách bàn, một người thanh toán ---
    ("C01", "KT-21", "Hai người cùng phụ trách bàn một ca", "chặn",
     [LICH, CA_B[0], PC.format(id=903, nv=6, ca=2, vai="Phụ trách bàn")], "UNIQUE constraint failed: phan_ca.ngay, phan_ca.ca_lam_viec_id"),
    ("C02", "KT-21", "Gửi duyệt lịch ca B chỉ có thu ngân thanh toán", "chặn", [LICH, CA_B[1], GUI], SAI_VAI),
    ("C03", "KT-21", "Gửi duyệt lịch ca B một người giữ cả hai vai", "chặn",
     [LICH, PC.format(id=902, nv=5, ca=2, vai="Cả hai"), GUI], SAI_VAI),
    ("C04", "KT-21", "Gửi duyệt ca có quản lý ca mà chưa có thu ngân", "chặn",
     [LICH, "INSERT INTO phan_ca(id,nhan_vien_id,ngay,ca_lam_viec_id,vi_tri_id) VALUES(904,2,'2026-11-23',2,2)", GUI], SAI_VAI),
    ("C05", "KT-21", "Lịch đủ vai ca A và ca B: gửi, chủ quán duyệt", "nhận",
     [LICH, CA_A, *CA_B, GUI, DUYET.format(nv=1)], ("SELECT trang_thai FROM lich_ca_tuan WHERE id=9", "Đã duyệt")),
    ("C06", "KT-21", "Quản lý ca tự duyệt lịch tuần", "chặn",
     [LICH, CA_A, *CA_B, GUI, DUYET.format(nv=2)], "QT-NV-06: lịch ca tuần do chủ quán duyệt"),
    ("C07", "KT-21", "Duyệt lịch chưa xếp ca nào", "chặn", [LICH, GUI, DUYET.format(nv=1)], "F1.6.2: lịch ca tuần chưa xếp ca nào"),
    ("C08", "KT-21", "Lập lịch thẳng ở Đã duyệt", "chặn",
     ["INSERT INTO lich_ca_tuan(tuan_bat_dau,nguoi_lap_id,thoi_diem_lap,trang_thai,nguoi_duyet_id,thoi_diem_duyet) "
      "VALUES('2026-11-23',2,'2026-11-19 15:00:00','Đã duyệt',1,'2026-11-20 18:00:00')"], "F1.6.2: lịch ca tuần lập ở Nháp"),
    ("C09", "KT-21", "Sửa dòng lịch sang ca trùng giờ (T06)", "chặn",
     [LICH, CA_A, "INSERT INTO phan_ca(id,nhan_vien_id,ngay,ca_lam_viec_id,vi_tri_id) VALUES(904,13,'2026-11-23',3,8)",
      "UPDATE phan_ca SET nhan_vien_id=4 WHERE id=904"], "QT-NV-02: nhân viên đã có ca khác trùng giờ"),
    # --- KT-21: đổi vai, khu vực trong ca ---
    ("C10", "KT-21", "Sửa thẳng khu vực của lịch đã duyệt", "chặn", ["UPDATE phan_ca SET khu_vuc_id=2 WHERE id=8"],
     "QT-NV-06: lịch đã duyệt, đổi vai hoặc khu vực phải ghi điều chuyển"),
    ("C11", "KT-21", "Điều chuyển do quản lý ca: phân công hiện hành tự đổi", "nhận",
     ["INSERT INTO dieu_chuyen_trong_ca(phan_ca_id,khu_vuc_cu_id,khu_vuc_moi_id,thoi_diem,ly_do,nguoi_dieu_chuyen_id) "
      "VALUES(9,2,1,'2026-11-14 19:00:00','Trời mưa, sân ngừng phục vụ',2)"], ("SELECT khu_vuc_id FROM phan_ca WHERE id=9", "1")),
    ("C12", "KT-21", "Thu ngân tự điều chuyển", "chặn", [DC.format(pc=11, cu="Phụ trách bàn", moi="Thanh toán", nv=5)],
     "QT-NV-06: chỉ quản lý ca được đổi vai"),
    ("C13", "KT-21", "Điều chuyển ghi sai vai cũ", "chặn", [DC.format(pc=11, cu="Cả hai", moi="Thanh toán", nv=2)],
     "QT-NV-06: vai cũ, khu vực cũ phải đúng"),
    ("C14", "KT-21", "Hằng và Hoa đổi vai cho nhau giữa ca", "nhận",
     [DC.format(pc=11, cu="Phụ trách bàn", moi="Thanh toán", nv=2), DC.format(pc=12, cu="Thanh toán", moi="Phụ trách bàn", nv=2)],
     (VAI, "Thanh toán|Phụ trách bàn")),
    ("C15", "KT-21", "Giao Hoa phụ trách bàn khi Hằng chưa thôi vai", "chặn",
     [DC.format(pc=12, cu="Thanh toán", moi="Phụ trách bàn", nv=2)], "UNIQUE constraint failed: phan_ca.ngay, phan_ca.ca_lam_viec_id"),
    ("C16", "KT-21", "Sửa dòng điều chuyển đã ghi", "chặn", ["UPDATE dieu_chuyen_trong_ca SET ly_do='x' WHERE id=1"],
     "NFR-03: điều chuyển trong ca chỉ được thêm"),
    ("C17", "KT-21", "View báo thiếu người: ca B thứ Hai lịch mới thiếu 1 thu ngân", "nhận", [LICH, CA_B[0]],
     ("SELECT so_con_thieu FROM v_lich_ca_thieu_nguoi WHERE lich_ca_tuan_id=9 AND ngay='2026-11-23' AND ca_lam_viec_id=2 AND vi_tri_id=3", "1")),
    # --- KT-25: mã lô, mã bàn ---
    ("C18", "KT-25", "Nhập bia lần hai trong ngày với mã lô trùng", "chặn", [LO.format(nl=1, ma="BHN-261114")],
     "QT-KH-07: mã lô đã có ở nguyên liệu này"),
    ("C19", "KT-25", "Lần nhập hai thêm số thứ tự", "nhận", [LO.format(nl=1, ma="BHN-261114-2")],
     ("SELECT count(*) FROM lo_hang WHERE nguyen_lieu_id=1 AND ma_lo LIKE 'BHN-261114%'", "2")),
    ("C20", "KT-25", "Mã lô viết thường, trùng lô cũ", "chặn", [LO.format(nl=1, ma="bhn-261114")], "CHECK constraint failed"),
    ("C21", "KT-25", "Bàn mã S đặt ở khu phòng riêng: phụ thu theo khu, không theo mã", "nhận",
     ["INSERT INTO ban(id,ma,khu_vuc_id,so_cho,ma_qr) VALUES(99,'S99',3,10,'QR-T99')"],
     ("SELECT count(*) FROM ban b JOIN phu_thu_khu_vuc k ON k.khu_vuc_id=b.khu_vuc_id WHERE b.id=99", "1")),
    # --- KT-30: tham số ---
    ("C22", "KT-30", "Chủ quán sửa tham số: nhật ký tự ghi giá trị cũ, mới", "nhận",
     ["UPDATE tham_so SET gia_tri='15', sua_boi=1, sua_luc='2026-11-20 09:00:00' WHERE ma='NGUONG_GIAM_GIA_QLC'"],
     ("SELECT json_extract(du_lieu_cu,'$.gia_tri')||'|'||json_extract(du_lieu_moi,'$.gia_tri')||'|'||nhan_vien_id FROM nhat_ky_thao_tac WHERE bang='tham_so'", "20|15|1")),
    ("C23", "KT-30", "Quản lý ca sửa tham số", "chặn",
     ["UPDATE tham_so SET gia_tri='50', sua_boi=2, sua_luc='2026-11-20 09:00:00' WHERE ma='NGUONG_GIAM_GIA_QLC'"],
     "F1.0.6: chỉ chủ quán sửa tham số"),
    ("C24", "KT-30", "Sửa tham số không ghi người, giờ", "chặn", ["UPDATE tham_so SET gia_tri='50' WHERE ma='NGUONG_GIAM_GIA_QLC'"],
     "F1.0.6: chỉ chủ quán sửa tham số"),
]


def main(path):
    src = sqlite3.connect(path)
    ok = 0
    for ma, kt, mota, ky_vong, sqls, mong in CASES:
        c = sqlite3.connect(":memory:")
        src.backup(c)
        c.execute("PRAGMA foreign_keys = ON")
        loi, buoc, ghi = None, 0, ""
        for i, s in enumerate(sqls):
            try:
                c.execute(s)
            except sqlite3.Error as e:
                loi, buoc = str(e), i
                break
        if ky_vong == "chặn":
            dat = loi is not None and buoc == len(sqls) - 1 and mong in loi
            ghi = "" if dat else f"\n      (mong lỗi ở bước cuối, chứa: {mong})"
        else:
            dat = loi is None
            if dat:
                v = str(c.execute(mong[0]).fetchone()[0])
                dat = v == mong[1]
                ghi = f"\n      → {v}" + ("" if dat else f" (mong {mong[1]})")
        ok += dat
        print(f"{ma:5} {'ĐẠT ' if dat else 'SAI '} {kt} kỳ vọng {ky_vong:4} → {'Chặn' if loi else 'Nhận'}: {mota}" + (f"\n      {loi}" if loi else "") + ghi)
        c.close()
    print(f"\nĐạt {ok}/{len(CASES)}")
    return ok == len(CASES)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(0 if main(sys.argv[1]) else 1)
