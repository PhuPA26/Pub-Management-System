"""F1.6.6 Chấm công, F1.6.7 Bổ sung và làm thêm, F1.6.8 Của tôi, F1.6.9 Bảng công
(thiết kế backend 10.7–10.10; thiết kế CSDL 7.16; QT-NV-03)."""
from __future__ import annotations

from datetime import date, timedelta

from app.chung import dong_ho, nhat_ky, xac_thuc
from app.chung.ket_noi import gia_tri, giao_dich, mot, nhieu, them
from app.chung.kieu import nguoi
from app.chung.loi import khong_hop_le, khong_tim_thay, vi_pham, xung_dot

PHUT_TRUOC_CA = 120


def _phut_di_muon(conn) -> int:
    return int(float(gia_tri(conn, "SELECT gia_tri FROM tham_so WHERE ma = 'PHUT_DI_MUON'") or 10))


def _khung(conn, phan_ca_id: int) -> dict:
    """Khung giờ của dòng ca, kể cả dòng đã đổi (v_phan_ca_khung_gio chỉ có dòng Hiệu lực)."""
    p = mot(conn, "SELECT p.*, c.ma AS ca, c.gio_bat_dau, c.gio_ket_thuc, kv.ten AS khu FROM phan_ca p"
                  " JOIN ca_lam_viec c ON c.id = p.ca_lam_viec_id LEFT JOIN khu_vuc kv ON kv.id = p.khu_vuc_id"
                  " WHERE p.id = ?", (phan_ca_id,))
    bd = f"{p['ngay']} {p['gio_bat_dau']}:00"
    kt = dong_ho.viet(dong_ho.doc(f"{p['ngay']} {p['gio_ket_thuc']}:00")
                      + timedelta(days=1 if p["gio_ket_thuc"] <= p["gio_bat_dau"] else 0))
    return {**p, "bat_dau": bd, "ket_thuc": kt}


def _gio_xong_dong_quan(conn, nhan_vien_id: int, ngay: str) -> str | None:
    """None: không có tên trong danh sách đóng quán. '': có tên nhưng chưa xong việc."""
    ds = nhieu(conn, "SELECT l.gio_xong FROM dong_dong_quan l JOIN danh_sach_dong_quan d ON d.id = l.danh_sach_dong_quan_id"
                     " WHERE d.ngay_kd = ? AND l.nhan_vien_id = ?", (ngay, nhan_vien_id))
    if not ds:
        return None
    return "" if any(r["gio_xong"] is None for r in ds) else max(r["gio_xong"] for r in ds)


def tinh_cong(conn, phan_ca_id: int, so_phut_lam_them: int | None = None) -> None:
    """Tính đi muộn, về sớm, làm thêm, giờ công theo QT-NV-03 và ghi vào cham_cong."""
    k = _khung(conn, phan_ca_id)
    c = mot(conn, "SELECT * FROM cham_cong WHERE phan_ca_id = ?", (phan_ca_id,))
    di_muon = ve_som = lam_them = 0
    gio_cong = None
    xac_nhan = c["lam_them_da_xac_nhan"]
    if c["gio_vao"]:
        tre = dong_ho.so_phut(k["bat_dau"], c["gio_vao"])
        # được gọi vào thay sau khi ca đã bắt đầu thì không tính đi muộn (QT-NV-05)
        goi_tre = gia_tri(conn, "SELECT 1 FROM phieu_doi_ca d JOIN phan_ca x ON x.id = d.phan_ca_xin_id WHERE d.quan_ly_xep_id IS NOT NULL"
                                " AND d.trang_thai = 'Đã duyệt' AND d.nguoi_nhan_id = ? AND x.ngay = ? AND x.ca_lam_viec_id = ?"
                                " AND d.thoi_diem_duyet > ?", (k["nhan_vien_id"], k["ngay"], k["ca_lam_viec_id"], k["bat_dau"]))
        di_muon = tre if tre > _phut_di_muon(conn) and not goi_tre else 0
    if c["gio_ra"]:
        ve_som = max(0, dong_ho.so_phut(c["gio_ra"], k["ket_thuc"]))
        lam_them = max(0, dong_ho.so_phut(k["ket_thuc"], c["gio_ra"]))
        xong = _gio_xong_dong_quan(conn, k["nhan_vien_id"], k["ngay"])
        if xong is not None and lam_them > 0:            # đóng quán: tự xác nhận làm thêm đến giờ xong việc
            if xong:
                lam_them = max(0, min(lam_them, dong_ho.so_phut(k["ket_thuc"], xong)))
            xac_nhan = 1
    if c["gio_vao"] and c["gio_ra"]:
        bd = max(c["gio_vao"], k["bat_dau"])
        kt = min(c["gio_ra"], k["ket_thuc"])
        co_ban = max(0, dong_ho.so_phut(bd, kt))
        them_phut = 0
        if xac_nhan:
            # Xác nhận một phần chỉ có ở F1.6.7 (so_phut_lam_them); tính lại sau đó thì tính đủ (thiết kế backend 14, O-18)
            them_phut = lam_them if so_phut_lam_them is None else min(so_phut_lam_them, lam_them)
        gio_cong = co_ban + them_phut
    conn.execute("UPDATE cham_cong SET di_muon_phut = ?, ve_som_phut = ?, lam_them_phut = ?, lam_them_da_xac_nhan = ?,"
                 " gio_cong_phut = ? WHERE phan_ca_id = ?", (di_muon, ve_som, lam_them, xac_nhan, gio_cong, phan_ca_id))


def lam_them_duoc_tinh(conn, c: dict) -> int:
    """Số phút làm thêm đã tính vào giờ công: quản lý ca có thể chỉ xác nhận một phần (QT-NV-03)."""
    if not c.get("lam_them_da_xac_nhan") or c.get("gio_cong_phut") is None:
        return 0
    k = _khung(conn, c["phan_ca_id"])
    trong_ca = max(0, dong_ho.so_phut(max(c["gio_vao"], k["bat_dau"]), min(c["gio_ra"], k["ket_thuc"])))
    return max(0, c["gio_cong_phut"] - trong_ca)


def _ket_qua(conn, phan_ca_id: int, kieu: str, gio: str) -> dict:
    k = _khung(conn, phan_ca_id)
    c = mot(conn, "SELECT * FROM cham_cong WHERE phan_ca_id = ?", (phan_ca_id,))
    ten = gia_tri(conn, "SELECT ho_ten FROM nhan_vien WHERE id = ?", (k["nhan_vien_id"],))
    tin = []
    if kieu == "vao":
        tin.append(f"Đi muộn {c['di_muon_phut']} phút. Giờ công tính từ {gio[11:16]}." if c["di_muon_phut"] else "Đúng giờ.")
    else:
        if c["ve_som_phut"]:
            tin.append(f"Về sớm {c['ve_som_phut']} phút.")
        if c["lam_them_phut"]:
            tin.append(f"Làm thêm {c['lam_them_phut']} phút" + ("." if c["lam_them_da_xac_nhan"] else ", chờ quản lý ca xác nhận."))
    return {"nhanVien": {"id": k["nhan_vien_id"], "hoTen": ten, "vietTat": "".join(w[0] for w in ten.split()[-2:]).upper()},
            "kieu": kieu, "gio": gio[11:16], "thoiDiem": gio,
            "ca": {"ma": k["ca"], "gioBatDau": k["gio_bat_dau"], "gioKetThuc": k["gio_ket_thuc"], "khuVuc": k["khu"]},
            "diMuonPhut": c["di_muon_phut"], "veSomPhut": c["ve_som_phut"], "lamThemPhut": c["lam_them_phut"],
            "gioCongPhut": c["gio_cong_phut"], "thongDiep": " ".join(tin)}


def cham_cong(conn, may, ten_dang_nhap: str, ma_pin: str, kieu: str) -> dict:
    with giao_dich(conn):
        nv_id = xac_thuc.xac_minh_pin(conn, ten_dang_nhap, ma_pin)
        bay_gio = dong_ho.bay_gio(conn)
        if kieu == "vao":
            p = mot(conn, "SELECT k.phan_ca_id FROM v_phan_ca_khung_gio k LEFT JOIN cham_cong c ON c.phan_ca_id = k.phan_ca_id"
                          " WHERE k.nhan_vien_id = ? AND c.gio_vao IS NULL AND ? >= datetime(k.bat_dau, ?) AND ? < k.ket_thuc"
                          " ORDER BY abs(julianday(k.bat_dau) - julianday(?)) LIMIT 1",
                    (nv_id, bay_gio, f"-{PHUT_TRUOC_CA} minutes", bay_gio, bay_gio))
            if p is None:
                raise vi_pham("QT-NV-03", "Không có ca nào để chấm vào lúc này")
            if gia_tri(conn, "SELECT 1 FROM cham_cong WHERE phan_ca_id = ?", (p["phan_ca_id"],)):
                conn.execute("UPDATE cham_cong SET gio_vao_he_thong = ?, gio_vao = ? WHERE phan_ca_id = ?",
                             (bay_gio, bay_gio, p["phan_ca_id"]))
            else:
                them(conn, "cham_cong", {"phan_ca_id": p["phan_ca_id"], "gio_vao_he_thong": bay_gio, "gio_vao": bay_gio})
        else:
            p = mot(conn, "SELECT c.phan_ca_id, c.gio_vao FROM cham_cong c JOIN phan_ca pc ON pc.id = c.phan_ca_id"
                          " WHERE pc.nhan_vien_id = ? AND c.gio_vao IS NOT NULL AND c.gio_ra IS NULL AND c.gio_vao <= ?"
                          " ORDER BY c.gio_vao DESC LIMIT 1", (nv_id, bay_gio))
            if p is None:
                raise vi_pham("QT-NV-03", "Chưa chấm vào ca nào")
            if p["gio_vao"] >= bay_gio:
                raise vi_pham("QT-NV-03", f"Bạn vừa chấm vào lúc {p['gio_vao'][11:16]}, chưa chấm ra được ngay")
            conn.execute("UPDATE cham_cong SET gio_ra_he_thong = ?, gio_ra = ? WHERE phan_ca_id = ?",
                         (bay_gio, bay_gio, p["phan_ca_id"]))
        tinh_cong(conn, p["phan_ca_id"])
        nhat_ky.ghi(conn, may, "cham_cong", p["phan_ca_id"], "Sửa", moi={"kieu": kieu, "nhanVienId": nv_id, "gio": bay_gio})
        return _ket_qua(conn, p["phan_ca_id"], kieu, bay_gio)


def vua_cham(conn) -> list[dict]:
    tu, den = dong_ho.khoang_ngay_kd(dong_ho.ngay_kd(conn))
    kq = []
    for r in nhieu(conn, "SELECT c.*, p.nhan_vien_id, nv.ho_ten, ca.ma AS ca FROM cham_cong c JOIN phan_ca p ON p.id = c.phan_ca_id"
                         " JOIN nhan_vien nv ON nv.id = p.nhan_vien_id JOIN ca_lam_viec ca ON ca.id = p.ca_lam_viec_id"
                         " WHERE coalesce(c.gio_ra_he_thong, c.gio_vao_he_thong) BETWEEN ? AND ?", (tu, den)):
        for kieu, gio in (("vao", r["gio_vao_he_thong"]), ("ra", r["gio_ra_he_thong"])):
            if gio and tu <= gio <= den:
                kq.append({"hoTen": r["ho_ten"], "kieu": kieu, "gio": gio, "ca": r["ca"],
                           "nhan": (f"Đi muộn {r['di_muon_phut']} phút" if kieu == "vao" and r["di_muon_phut"] else
                                    "Đúng giờ" if kieu == "vao" else "Chấm ra")})
    return sorted(kq, key=lambda x: x["gio"], reverse=True)[:10]


# --------------------------------------------------------------------------- 10.8 bổ sung, làm thêm
def dong_cham_cong(conn, ngay_kd: str, ca_id: int | None = None, nhan_vien_id: int | None = None) -> list[dict]:
    bay_gio = dong_ho.bay_gio(conn)
    kq = []
    for p in nhieu(conn, "SELECT p.id FROM phan_ca p JOIN nhan_vien nv ON nv.id = p.nhan_vien_id WHERE p.ngay = ?"
                         " AND p.trang_thai = 'Hiệu lực' AND (? IS NULL OR p.ca_lam_viec_id = ?) AND (? IS NULL OR p.nhan_vien_id = ?)"
                         " ORDER BY p.ca_lam_viec_id, nv.ma", (ngay_kd, ca_id, ca_id, nhan_vien_id, nhan_vien_id)):
        k = _khung(conn, p["id"])
        c = mot(conn, "SELECT * FROM cham_cong WHERE phan_ca_id = ?", (p["id"],)) or {}
        can = []
        if not c.get("gio_vao") and bay_gio >= k["bat_dau"]:
            can.append("Thiếu giờ vào")
        if not c.get("gio_ra") and bay_gio >= k["ket_thuc"]:
            can.append("Thiếu giờ ra")
        if c.get("lam_them_phut") and not c.get("lam_them_da_xac_nhan"):
            can.append("Làm thêm chờ xác nhận")
        kq.append({"phanCaId": p["id"], "nhanVien": nguoi(k["nhan_vien_id"],
                                                          gia_tri(conn, "SELECT ho_ten FROM nhan_vien WHERE id = ?",
                                                                  (k["nhan_vien_id"],))),
                   "ca": k["ca"], "ngay": k["ngay"], "khuVuc": k["khu"], "gioBatDauCa": k["bat_dau"], "gioKetThucCa": k["ket_thuc"],
                   "gioVao": c.get("gio_vao"), "gioRa": c.get("gio_ra"), "gioVaoHeThong": c.get("gio_vao_he_thong"),
                   "gioRaHeThong": c.get("gio_ra_he_thong"), "laBoSung": bool(c.get("la_bo_sung")),
                   "lyDoBoSung": c.get("ly_do_bo_sung"), "diMuonPhut": c.get("di_muon_phut", 0),
                   "veSomPhut": c.get("ve_som_phut", 0), "lamThemPhut": c.get("lam_them_phut", 0),
                   "lamThemDaXacNhan": bool(c.get("lam_them_da_xac_nhan")), "lamThemDuocTinhPhut": lam_them_duoc_tinh(conn, c),
                   "gioCongPhut": c.get("gio_cong_phut"),
                   "ghiChu": c.get("ghi_chu"), "canXuLy": can})
    return kq


def bo_sung(conn, ng, phan_ca_id: int, gio_vao: str | None, gio_ra: str | None, ly_do: str) -> None:
    with giao_dich(conn):
        if not gia_tri(conn, "SELECT 1 FROM phan_ca WHERE id = ? AND trang_thai = 'Hiệu lực'", (phan_ca_id,)):
            raise khong_tim_thay("dòng lịch ca")
        if not gio_vao and not gio_ra:
            raise khong_hop_le("Nhập giờ vào hoặc giờ ra cần bổ sung")
        k = _khung(conn, phan_ca_id)
        if max(filter(None, (gio_vao, gio_ra))) > dong_ho.bay_gio(conn):
            raise khong_hop_le("Giờ bổ sung không được sau giờ hiện tại")
        bien_duoi, bien_tren = dong_ho.cong_phut(k["bat_dau"], -240), dong_ho.cong_phut(k["ket_thuc"], 240)
        for g in filter(None, (gio_vao, gio_ra)):
            if not (bien_duoi <= g <= bien_tren):
                raise khong_hop_le("Giờ bổ sung phải trong khung ca ± 4 giờ")
        c = mot(conn, "SELECT * FROM cham_cong WHERE phan_ca_id = ?", (phan_ca_id,))
        if c is None:
            them(conn, "cham_cong", {"phan_ca_id": phan_ca_id})
            c = {"gio_vao": None, "gio_ra": None}
        vao, ra = gio_vao or c["gio_vao"], gio_ra or c["gio_ra"]
        if vao and ra and ra <= vao:
            raise khong_hop_le("Giờ ra phải sau giờ vào")
        conn.execute("UPDATE cham_cong SET gio_vao = ?, gio_ra = ?, la_bo_sung = 1, nguoi_bo_sung_id = ?, ly_do_bo_sung = ?,"
                     " thoi_diem_bo_sung = ? WHERE phan_ca_id = ?",
                     (vao, ra, ng.nhan_vien_id, ly_do, dong_ho.bay_gio(conn), phan_ca_id))
        tinh_cong(conn, phan_ca_id)
        nhat_ky.ghi(conn, ng, "cham_cong", phan_ca_id, "Sửa", {"gio_vao": c["gio_vao"], "gio_ra": c["gio_ra"]},
                    {"gio_vao": vao, "gio_ra": ra}, ly_do)


def lam_them(conn, ng, phan_ca_id: int, xac_nhan: bool, so_phut: int | None, ghi_chu: str | None) -> None:
    with giao_dich(conn):
        if not gia_tri(conn, "SELECT 1 FROM phan_ca WHERE id = ?", (phan_ca_id,)):
            raise khong_tim_thay("ca làm")
        c = mot(conn, "SELECT * FROM cham_cong WHERE phan_ca_id = ?", (phan_ca_id,))
        if c is None or not c["gio_ra"]:
            raise xung_dot("Chưa có giờ ra để xác nhận làm thêm")
        if not c["lam_them_phut"]:
            raise vi_pham("QT-NV-03", "Không có giờ làm thêm")
        if xac_nhan and so_phut is not None and so_phut > c["lam_them_phut"]:
            raise khong_hop_le(f"Người này chỉ ở lại {c['lam_them_phut']} phút sau ca; nhập tối đa {c['lam_them_phut']}")
        conn.execute("UPDATE cham_cong SET lam_them_da_xac_nhan = ?, ghi_chu = coalesce(?, ghi_chu) WHERE phan_ca_id = ?",
                     (int(xac_nhan), ghi_chu, phan_ca_id))
        tinh_cong(conn, phan_ca_id, so_phut if xac_nhan else None)
        nhat_ky.ghi(conn, ng, "cham_cong", phan_ca_id, "Sửa", moi={"lamThem": xac_nhan, "soPhut": so_phut}, ly_do=ghi_chu)


# --------------------------------------------------------------------------- 10.9 của tôi, 10.10 bảng công
def _thang(thang: str) -> tuple[str, str]:
    d = date.fromisoformat(thang + "-01")
    sau = (d.replace(day=28) + timedelta(days=4)).replace(day=1)
    return d.isoformat(), (sau - timedelta(days=1)).isoformat()


def bang_cong(conn, thang: str, vi_tri_id: int | None = None, nhan_vien_id: int | None = None) -> list[dict]:
    tu, den = _thang(thang)
    kq = []
    for r in nhieu(conn, "SELECT nv.id, nv.ho_ten, v.ten AS vi_tri, count(p.id) AS so_ca, coalesce(sum(c.gio_cong_phut), 0) AS gio_cong,"
                         " sum(CASE WHEN c.di_muon_phut > 0 THEN 1 ELSE 0 END) AS di_muon,"
                         " sum(CASE WHEN c.ve_som_phut > 0 THEN 1 ELSE 0 END) AS ve_som,"
                         " sum(CASE WHEN c.la_bo_sung = 1 THEN 1 ELSE 0 END) AS bo_sung"
                         " FROM phan_ca p JOIN nhan_vien nv ON nv.id = p.nhan_vien_id JOIN vi_tri v ON v.id = nv.vi_tri_id"
                         " LEFT JOIN cham_cong c ON c.phan_ca_id = p.id WHERE p.ngay BETWEEN ? AND ? AND p.trang_thai = 'Hiệu lực'"
                         " AND (? IS NULL OR nv.vi_tri_id = ?) AND (? IS NULL OR nv.id = ?) GROUP BY nv.id ORDER BY v.id, nv.ma",
                   (tu, den, vi_tri_id, vi_tri_id, nhan_vien_id, nhan_vien_id)):
        lam_them = sum(lam_them_duoc_tinh(conn, c) for c in nhieu(
            conn, "SELECT c.* FROM cham_cong c JOIN phan_ca p ON p.id = c.phan_ca_id WHERE p.nhan_vien_id = ?"
                  " AND p.ngay BETWEEN ? AND ? AND p.trang_thai = 'Hiệu lực' AND c.lam_them_da_xac_nhan = 1", (r["id"], tu, den)))
        kq.append({"nhanVien": nguoi(r["id"], r["ho_ten"]), "viTri": r["vi_tri"], "soCa": r["so_ca"],
                   "tongGioCongPhut": r["gio_cong"], "diMuon": r["di_muon"] or 0, "veSom": r["ve_som"] or 0,
                   "boSung": r["bo_sung"] or 0, "lamThemPhut": lam_them})
    return kq


def chi_tiet_cong(conn, nhan_vien_id: int, thang: str) -> list[dict]:
    tu, den = _thang(thang)
    bay_gio = dong_ho.bay_gio(conn)
    return [{"ngay": r["ngay"], "ca": r["ca"], "khuVuc": r["khu"], "gioVao": r["gio_vao"], "gioRa": r["gio_ra"],
             "gioCongPhut": r["gio_cong_phut"], "diMuonPhut": r["di_muon_phut"] or 0, "veSomPhut": r["ve_som_phut"] or 0,
             "lamThemPhut": lam_them_duoc_tinh(conn, r) if r["lam_them_da_xac_nhan"] else r["lam_them_phut"] or 0,
             "lamThemDaXacNhan": bool(r["lam_them_da_xac_nhan"]),
             "thieuGioRa": bool(r["gio_vao"] and not r["gio_ra"] and _khung(conn, r["id_ca"])["ket_thuc"] <= bay_gio),
             "boSung": bool(r["la_bo_sung"]), "ghiChu": r["ghi_chu"] or r["ly_do_bo_sung"]}
            for r in nhieu(conn, "SELECT p.id AS id_ca, p.ngay, ca.ma AS ca, kv.ten AS khu, c.* FROM phan_ca p"
                                 " JOIN ca_lam_viec ca ON ca.id = p.ca_lam_viec_id LEFT JOIN khu_vuc kv ON kv.id = p.khu_vuc_id"
                                 " LEFT JOIN cham_cong c ON c.phan_ca_id = p.id WHERE p.nhan_vien_id = ? AND p.ngay BETWEEN ? AND ?"
                                 " AND p.trang_thai = 'Hiệu lực' ORDER BY p.ngay DESC", (nhan_vien_id, tu, den))]


def loi_cua_toi(conn, nhan_vien_id: int, thang: str) -> list[dict]:
    tu, den = _thang(thang)
    kq = []
    for r in nhieu(conn, "SELECT * FROM v_loi_nhan_vien WHERE nhan_vien_id = ? AND ngay_kd BETWEEN ? AND ? ORDER BY ngay_kd DESC",
                   (nhan_vien_id, tu, den)):
        anh = {"Đi muộn": f"Trừ {r['chi_tiet']} công", "Về sớm": f"Trừ {r['chi_tiet']} công"}.get(
            r["loai_loi"], "Ghi nhận, không trừ công")
        ghi = "Hệ thống chấm công" if r["loai_loi"] in ("Đi muộn", "Về sớm") else "Quản lý ca"
        kq.append({"ngay": r["ngay_kd"], "loai": r["loai_loi"], "chiTiet": r["chi_tiet"], "anhHuong": anh, "nguoiGhiNhan": ghi})
    return kq


def tong_quan_cua_toi(conn, nhan_vien_id: int) -> dict:
    bay_gio = dong_ho.bay_gio(conn)
    tiep = mot(conn, "SELECT k.*, kv.ten AS khu FROM v_phan_ca_khung_gio k JOIN v_phan_ca p ON p.id = k.phan_ca_id"
                     " LEFT JOIN khu_vuc kv ON kv.id = k.khu_vuc_id WHERE k.nhan_vien_id = ? AND k.ket_thuc > ?"
                     " AND p.trang_thai_lich = 'Đã duyệt' ORDER BY k.bat_dau LIMIT 1", (nhan_vien_id, bay_gio))
    ngay = dong_ho.ngay_kd(conn)
    thang = ngay[:7]
    bc = bang_cong(conn, thang, nhan_vien_id=nhan_vien_id)
    loi = loi_cua_toi(conn, nhan_vien_id, thang)
    t2 = dong_ho.thu_hai(ngay)
    ca_tuan = [r["ngay"] for r in nhieu(conn, "SELECT ngay FROM phan_ca WHERE nhan_vien_id = ? AND trang_thai = 'Hiệu lực'"
                                              " AND ngay BETWEEN ? AND date(?, '+6 days')", (nhan_vien_id, t2, t2))]
    return {
        "caTiepTheo": {"ngay": tiep["ngay"], "ca": tiep["ca"], "gioBatDau": tiep["bat_dau"][11:16], "khuVuc": tiep["khu"],
                       "vai": tiep["vai_thu_ngan"], "batDauSauPhut": max(0, dong_ho.so_phut(bay_gio, tiep["bat_dau"])),
                       "dangTrongCa": tiep["bat_dau"] <= bay_gio} if tiep else None,
        "thang": {"thang": thang, "gioCongPhut": bc[0]["tongGioCongPhut"] if bc else 0, "soCa": bc[0]["soCa"] if bc else 0,
                  "tinhDen": ngay},
        "loiThang": {"diMuon": sum(l["loai"] == "Đi muộn" for l in loi), "veSom": sum(l["loai"] == "Về sớm" for l in loi),
                     "quenCham": sum(l["loai"].startswith("Quên") for l in loi),
                     "huyMon": sum(l["loai"] == "Hủy món sau chế biến" for l in loi)},
        "caTuanNay": {"soCa": len(ca_tuan), "ngayNghi": [(date.fromisoformat(t2) + timedelta(days=i)).isoformat()
                                                         for i in range(7)
                                                         if (date.fromisoformat(t2) + timedelta(days=i)).isoformat() not in ca_tuan]},
    }


def lich_cua_toi(conn, nhan_vien_id: int, tuan: str) -> list[dict]:
    kq = []
    for i in range(7):
        ngay = (date.fromisoformat(tuan) + timedelta(days=i)).isoformat()
        ca = nhieu(conn, "SELECT p.*, c.ma AS ca, c.gio_bat_dau, c.gio_ket_thuc, kv.ten AS khu FROM v_phan_ca p"
                         " JOIN ca_lam_viec c ON c.id = p.ca_lam_viec_id LEFT JOIN khu_vuc kv ON kv.id = p.khu_vuc_id"
                         " WHERE p.nhan_vien_id = ? AND p.ngay = ? AND p.trang_thai = 'Hiệu lực' AND p.trang_thai_lich = 'Đã duyệt'",
                   (nhan_vien_id, ngay))
        kq.append({"ngay": ngay, "thu": dong_ho.ten_thu(ngay), "nghi": not ca,
                   "ca": [{"phanCaId": c["id"], "ca": c["ca"], "gioBatDau": c["gio_bat_dau"], "gioKetThuc": c["gio_ket_thuc"], "khuVuc": c["khu"],
                           "vai": c["vai_thu_ngan"],
                           "dieuChuyen": [{"gio": d["thoi_diem"][11:16], "tu": d["vai_cu"] or d["khu_cu"], "sang": d["vai_moi"] or d["khu_moi"]}
                                          for d in nhieu(conn, "SELECT d.*, a.ten AS khu_cu, b.ten AS khu_moi FROM dieu_chuyen_trong_ca d"
                                                               " LEFT JOIN khu_vuc a ON a.id = d.khu_vuc_cu_id"
                                                               " LEFT JOIN khu_vuc b ON b.id = d.khu_vuc_moi_id"
                                                               " WHERE d.phan_ca_id = ? ORDER BY d.id", (c["id"],))]} for c in ca]})
    return kq
