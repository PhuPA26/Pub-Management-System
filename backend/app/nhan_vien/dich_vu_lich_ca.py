"""F1.6.2 Lịch ca tuần, F1.6.3 Điều chuyển, F1.6.4 Đóng quán, F1.6.5 Đổi ca, F1.6.10 Đăng ký ca
(thiết kế backend 10.3–10.6, 10.11; thiết kế CSDL 7.16)."""
from __future__ import annotations

import sqlite3
from datetime import date, timedelta

from app.chung import dong_ho, nhat_ky, so_chung_tu, thong_bao
from app.chung.ket_noi import gia_tri, giao_dich, mot, nhieu, them
from app.chung.kieu import nguoi
from app.chung.loi import khong_du_quyen, khong_hop_le, khong_tim_thay, tu_loi_sqlite, vi_pham, xung_dot
from app.chung.xac_thuc import NguoiGoi, co_mot_quyen
from app.chung.xac_thuc import tu_choi as tu_choi_quyen
from app.nhan_vien.dong_quan import PHUC_VU_BAN_CUOI, VIEC_DONG_QUAN


def _ngay_tuan(tuan: str) -> list[str]:
    d = date.fromisoformat(tuan)
    if d.weekday() != 0:
        raise khong_hop_le("Tuần phải bắt đầu từ thứ Hai")
    return [(d + timedelta(days=i)).isoformat() for i in range(7)]


def _loai_ngay(ngay: str) -> str:
    return "Cuối tuần" if date.fromisoformat(ngay).weekday() >= 4 else "Thường"


# --------------------------------------------------------------------------- 10.3 lịch ca tuần
def canh_bao_dinh_bien(conn, tuan: str) -> tuple[list[dict], list[dict]]:
    canh_bao, tong = [], []
    for ngay in _ngay_tuan(tuan):
        for db in nhieu(conn, "SELECT d.*, c.ma AS ca, v.ma AS vi_tri FROM dinh_bien d JOIN ca_lam_viec c ON c.id = d.ca_lam_viec_id"
                              " JOIN vi_tri v ON v.id = d.vi_tri_id WHERE d.loai_ngay = ?", (_loai_ngay(ngay),)):
            co = gia_tri(conn, "SELECT count(*) FROM phan_ca WHERE ngay = ? AND ca_lam_viec_id = ? AND vi_tri_id = ?"
                               " AND trang_thai = 'Hiệu lực'", (ngay, db["ca_lam_viec_id"], db["vi_tri_id"]))
            tong.append({"ngay": ngay, "ca": db["ca"], "viTri": db["vi_tri"], "can": db["so_toi_thieu"], "co": co})
            if co < db["so_toi_thieu"]:
                canh_bao.append({"loai": "Thiếu định biên", "ngay": ngay, "ca": db["ca"], "viTri": db["vi_tri"],
                                 "can": db["so_toi_thieu"], "co": co})
    return canh_bao, tong


def canh_bao_khac_vi_tri(conn, tuan: str) -> list[dict]:
    """Xếp người làm khác vị trí ghi trong hồ sơ: vẫn cho, nhưng quản lý ca và chủ quán phải thấy trước khi duyệt."""
    ngay = _ngay_tuan(tuan)
    return [{"loai": "Khác vị trí hồ sơ", "ngay": r["ngay"], "ca": r["ca"], "viTri": r["ma_xep"],
             "noiDung": f"{r['ho_ten']} ({r['ten_ho_so']}) được xếp làm {r['ten_xep']}, khác vị trí hồ sơ"}
            for r in nhieu(conn, "SELECT p.ngay, c.ma AS ca, nv.ho_ten, a.ma AS ma_xep, a.ten AS ten_xep, b.ten AS ten_ho_so"
                                 " FROM phan_ca p JOIN nhan_vien nv ON nv.id = p.nhan_vien_id JOIN vi_tri a ON a.id = p.vi_tri_id"
                                 " JOIN vi_tri b ON b.id = nv.vi_tri_id JOIN ca_lam_viec c ON c.id = p.ca_lam_viec_id"
                                 " WHERE p.trang_thai = 'Hiệu lực' AND p.vi_tri_id <> nv.vi_tri_id AND p.ngay BETWEEN ? AND ?"
                                 " ORDER BY p.ngay", (ngay[0], ngay[-1]))]


GIO_LIEN_TUC_TOI_DA = 12


def canh_bao_lien_tuc(conn, tuan: str) -> list[dict]:
    """QT-NV-02: các ca nối nhau không nghỉ quá 12 giờ. Vẫn cho xếp, chỉ nhắc quản lý ca và chủ quán trước khi duyệt."""
    ngay = _ngay_tuan(tuan)
    kq, chuoi = [], None

    def het(c: dict | None) -> None:
        gio = (dong_ho.doc(c["den"]) - dong_ho.doc(c["tu"])).total_seconds() / 3600 if c else 0
        if gio > GIO_LIEN_TUC_TOI_DA and c["tu"][:10] >= ngay[0]:
            kq.append({"loai": "Làm liên tục quá lâu", "ngay": c["ngay"], "ca": " + ".join(c["ca"]), "viTri": c["vi_tri"],
                       "noiDung": f"{c['ho_ten']} làm {gio:g} giờ liên tục ({c['tu'][11:16]}–{c['den'][11:16]}),"
                                  f" quá {GIO_LIEN_TUC_TOI_DA} giờ"})
    # lấy thêm hôm trước để chuỗi ca bắc qua đầu tuần không bị cắt ngắn
    for r in nhieu(conn, "SELECT k.nhan_vien_id, k.ngay, k.ca, k.bat_dau, k.ket_thuc, nv.ho_ten, v.ma AS vi_tri"
                         " FROM v_phan_ca_khung_gio k JOIN nhan_vien nv ON nv.id = k.nhan_vien_id JOIN vi_tri v ON v.id = k.vi_tri_id"
                         " WHERE k.ngay BETWEEN date(?, '-1 day') AND ? ORDER BY k.nhan_vien_id, k.bat_dau", (ngay[0], ngay[-1])):
        if chuoi and chuoi["nv"] == r["nhan_vien_id"] and r["bat_dau"] <= chuoi["den"]:
            chuoi["den"] = max(chuoi["den"], r["ket_thuc"])
            chuoi["ca"].append(r["ca"])
            continue
        het(chuoi)
        chuoi = {"nv": r["nhan_vien_id"], "ngay": r["ngay"], "ca": [r["ca"]], "tu": r["bat_dau"], "den": r["ket_thuc"],
                 "ho_ten": r["ho_ten"], "vi_tri": r["vi_tri"]}
    het(chuoi)
    return kq


def da_cong_bo(conn, tuan: str) -> bool:
    return bool(gia_tri(conn, "SELECT 1 FROM lich_ca_tuan WHERE tuan_bat_dau = ? AND trang_thai = 'Đã duyệt'", (tuan,)))


def _phan_cong_goc(conn, p: dict) -> tuple[str | None, dict | None, list[dict]]:
    """Vai, khu theo lịch đã duyệt và các lần điều chuyển trong ca (QT-NV-06): phan_ca chỉ giữ phân công hiện tại."""
    ds = nhieu(conn, "SELECT d.*, a.ten AS khu_cu, b.ten AS khu_moi FROM dieu_chuyen_trong_ca d"
                     " LEFT JOIN khu_vuc a ON a.id = d.khu_vuc_cu_id LEFT JOIN khu_vuc b ON b.id = d.khu_vuc_moi_id"
                     " WHERE d.phan_ca_id = ? ORDER BY d.id", (p["id"],))
    vai = next((d["vai_cu"] for d in ds if d["vai_moi"]), p["vai_thu_ngan"])
    khu = next(({"id": d["khu_vuc_cu_id"], "ten": d["khu_cu"]} for d in ds if d["khu_vuc_moi_id"]),
               {"id": p["khu_vuc_id"], "ten": p["ten_khu"]} if p["khu_vuc_id"] else None)
    return vai, khu, [{"thoiDiem": d["thoi_diem"], "sang": d["vai_moi"] or d["khu_moi"], "lyDo": d["ly_do"]} for d in ds]


def lich_ca(conn, tuan: str, vi_tri_id: int | None, ng: NguoiGoi) -> dict:
    ngay = _ngay_tuan(tuan)
    l = mot(conn, "SELECT l.*, a.ho_ten AS ten_lap, b.ho_ten AS ten_duyet, c.ho_ten AS ten_tra FROM lich_ca_tuan l"
                  " JOIN nhan_vien a ON a.id = l.nguoi_lap_id LEFT JOIN nhan_vien b ON b.id = l.nguoi_duyet_id"
                  " LEFT JOIN nhan_vien c ON c.id = l.nguoi_tra_lai_id WHERE l.tuan_bat_dau = ?", (tuan,))
    dang_ky = {}
    for r in nhieu(conn, "SELECT * FROM v_dang_ky_ca WHERE tuan_bat_dau = ?", (tuan,)):
        dang_ky.setdefault(r["nhan_vien_id"], []).append(r)
    nv_ds = []
    for nv in nhieu(conn, "SELECT nv.id, nv.ho_ten, nv.hinh_thuc, v.ma AS vi_tri FROM nhan_vien nv JOIN vi_tri v"
                          " ON v.id = nv.vi_tri_id WHERE nv.trang_thai = 'Đang làm' AND (? IS NULL OR nv.vi_tri_id = ?)"
                          " AND v.ma <> 'CHU_QUAN' ORDER BY v.id, nv.ma", (vi_tri_id, vi_tri_id)):
        o = []
        for p in nhieu(conn, "SELECT p.*, c.ma AS ca, k.ten AS ten_khu FROM phan_ca p JOIN ca_lam_viec c ON c.id = p.ca_lam_viec_id"
                             " LEFT JOIN khu_vuc k ON k.id = p.khu_vuc_id WHERE p.nhan_vien_id = ? AND p.ngay BETWEEN ? AND ?"
                             " AND p.trang_thai = 'Hiệu lực' ORDER BY p.ngay", (nv["id"], ngay[0], ngay[-1])):
            vai, khu, chuyen = _phan_cong_goc(conn, p)
            o.append({"ngay": p["ngay"], "phanCaId": p["id"], "ca": p["ca"], "caLamViecId": p["ca_lam_viec_id"],
                      "khuVuc": khu, "vaiThuNgan": vai, "dieuChuyen": chuyen, "trangThai": p["trang_thai"],
                      "dangKy": any(d["ngay"] == p["ngay"] and d["ca"] == p["ca"] for d in dang_ky.get(nv["id"], []))})
        nv_ds.append({"id": nv["id"], "hoTen": nv["ho_ten"], "viTri": nv["vi_tri"], "hinhThuc": nv["hinh_thuc"], "o": o,
                      "dangKyChuaXep": [{"ngay": d["ngay"], "ca": d["ca"], "ghiChu": d["ghi_chu"]}
                                        for d in dang_ky.get(nv["id"], []) if not d["da_xep"]]})
    canh_bao, tong = canh_bao_dinh_bien(conn, tuan)
    canh_bao += canh_bao_khac_vi_tri(conn, tuan) + canh_bao_lien_tuc(conn, tuan)
    thao_tac = []
    if l and l["trang_thai"] == "Nháp" and co_mot_quyen(conn, ng, "QUAN_LY_CA"):
        thao_tac = ["sua", "trinhDuyet"]
    elif l and l["trang_thai"] == "Chờ duyệt":
        thao_tac = (["rutLai"] if co_mot_quyen(conn, ng, "QUAN_LY_CA") else []) + \
                   (["duyet", "traLai"] if co_mot_quyen(conn, ng, "CHU_QUAN") else [])
    elif l is None and co_mot_quyen(conn, ng, "QUAN_LY_CA"):
        thao_tac = ["lap"]
    return {"id": l["id"] if l else None, "tuanBatDau": tuan, "trangThai": l["trang_thai"] if l else None,
            "nguoiLap": nguoi(l["nguoi_lap_id"], l["ten_lap"]) if l else None, "thoiDiemLap": l["thoi_diem_lap"] if l else None,
            "nguoiDuyet": nguoi(l["nguoi_duyet_id"], l["ten_duyet"]) if l else None,
            "thoiDiemDuyet": l["thoi_diem_duyet"] if l else None,
            "traLai": {"lyDo": l["ly_do_tra_lai"], "nguoi": nguoi(l["nguoi_tra_lai_id"], l["ten_tra"]),
                       "thoiDiem": l["thoi_diem_tra_lai"]} if l else None,
            "ngay": ngay, "nhanVien": nv_ds, "canhBao": canh_bao if l else [], "dinhBien": tong,
            "thaoTacDuocPhep": thao_tac}


def lap_lich(conn, ng: NguoiGoi, tuan: str, chep_tu_tuan: str | None) -> None:
    ngay = _ngay_tuan(tuan)
    with giao_dich(conn):
        if gia_tri(conn, "SELECT 1 FROM lich_ca_tuan WHERE tuan_bat_dau = ?", (tuan,)):
            raise xung_dot("Tuần này đã có lịch ca")
        id_ = them(conn, "lich_ca_tuan", {"tuan_bat_dau": tuan, "nguoi_lap_id": ng.nhan_vien_id,
                                          "thoi_diem_lap": dong_ho.bay_gio(conn), "trang_thai": "Nháp"})
        if chep_tu_tuan:
            nguon = _ngay_tuan(chep_tu_tuan)
            for p in nhieu(conn, "SELECT p.* FROM phan_ca p JOIN nhan_vien nv ON nv.id = p.nhan_vien_id WHERE p.ngay BETWEEN ? AND ?"
                                 " AND p.trang_thai = 'Hiệu lực' AND nv.trang_thai = 'Đang làm'", (nguon[0], nguon[-1])):
                moi = ngay[nguon.index(p["ngay"])]
                if _da_nghi(conn, p["nhan_vien_id"], moi):
                    continue
                them(conn, "phan_ca", {"nhan_vien_id": p["nhan_vien_id"], "ngay": moi,
                                       "ca_lam_viec_id": p["ca_lam_viec_id"], "vi_tri_id": p["vi_tri_id"],
                                       "vai_thu_ngan": p["vai_thu_ngan"], "khu_vuc_id": p["khu_vuc_id"]})
        nhat_ky.ghi(conn, ng, "lich_ca_tuan", id_, "Thêm", moi={"tuan": tuan, "chepTuTuan": chep_tu_tuan})


def _lich(conn, lich_id: int) -> dict:
    l = mot(conn, "SELECT * FROM lich_ca_tuan WHERE id = ?", (lich_id,))
    if l is None:
        raise khong_tim_thay("lịch ca tuần")
    return l


_PHU_TRACH = ("Phụ trách bàn", "Cả hai")


def _vai_thu_ngan(conn, ngay: str, ca_id: int, vai: str | None, bo_qua: list[int]) -> str:
    """Vai thu ngân của ô lịch (QT-BG-01, QT-NV-06, KT-21): mỗi ca đúng một người phụ trách bàn, một người thanh toán.

    Không chọn vai thì tự gán: ca một thu ngân (định biên 1) là Cả hai; ca hai thu ngân lấy vai còn trống.
    """
    khac = [r["vai_thu_ngan"] for r in nhieu(
        conn, "SELECT p.vai_thu_ngan FROM phan_ca p JOIN vi_tri v ON v.id = p.vi_tri_id AND v.ma = 'THU_NGAN'"
              " WHERE p.ngay = ? AND p.ca_lam_viec_id = ? AND p.trang_thai = 'Hiệu lực'"
              f" AND p.id NOT IN ({','.join('?' for _ in bo_qua) or '-1'})", (ngay, ca_id, *bo_qua))]
    if vai is None:
        dinh_bien = gia_tri(conn, "SELECT b.so_toi_thieu FROM dinh_bien b JOIN vi_tri v ON v.id = b.vi_tri_id"
                                  " AND v.ma = 'THU_NGAN' WHERE b.ca_lam_viec_id = ? AND b.loai_ngay = CASE WHEN"
                                  " strftime('%w', ?) IN ('5', '6', '0') THEN 'Cuối tuần' ELSE 'Thường' END",
                            (ca_id, ngay)) or 1
        if not khac:
            vai = "Cả hai" if dinh_bien <= 1 else "Phụ trách bàn"
        elif khac == ["Phụ trách bàn"]:
            vai = "Thanh toán"
        elif khac == ["Thanh toán"]:
            vai = "Phụ trách bàn"
        else:
            raise ValueError("ca đã có thu ngân giữ đủ vai; chọn vai thu ngân và đổi vai người kia trước")
    if vai in _PHU_TRACH and any(k in _PHU_TRACH for k in khac):
        raise ValueError("ca này đã có thu ngân phụ trách bàn; đổi vai người kia trước (QT-BG-01)")
    return vai


def _da_nghi(conn, nhan_vien_id: int, ngay: str) -> bool:
    """QT-NV-01: từ ngày nghỉ việc tài khoản bị khóa nên không xếp ca được nữa."""
    nghi = gia_tri(conn, "SELECT ngay_nghi_viec FROM nhan_vien WHERE id = ?", (nhan_vien_id,))
    return bool(nghi and ngay >= nghi)


def sua_phan_ca(conn, ng: NguoiGoi, lich_id: int, thay_doi: list[dict]) -> None:
    """Các ô cùng người, cùng ngày trong một lần gửi là toàn bộ ca của người đó trong ngày: một ô thì thay ca đang có,
    nhiều ô thì người đó làm nhiều ca không trùng giờ (QT-NV-02)."""
    with giao_dich(conn):
        l = _lich(conn, lich_id)
        if l["trang_thai"] != "Nháp":
            huong_dan = {"Đã duyệt": "đổi người thì lập phiếu đổi ca, đổi vai hoặc khu vực thì điều chuyển trong ca",
                         "Chờ duyệt": "rút lại để sửa"}.get(l["trang_thai"], "chỉ sửa được bản nháp")
            raise xung_dot(f"Lịch đang {l['trang_thai']}: {huong_dan}", "QT-NV-06")
        ngay = _ngay_tuan(l["tuan_bat_dau"])
        loi = []
        so_ca, da_xep = {}, set()
        for t in thay_doi:
            if t.get("ca_lam_viec_id") is not None:
                so_ca[t["nhan_vien_id"], t["ngay"]] = so_ca.get((t["nhan_vien_id"], t["ngay"]), 0) + 1
        for i, t in enumerate(thay_doi):
            if t["ngay"] not in ngay:
                loi.append({"truong": f"thayDoi[{i}].ngay", "message": "Ngày không thuộc tuần của lịch"})
                continue
            nv = mot(conn, "SELECT nv.*, v.ma AS ma_vi_tri FROM nhan_vien nv JOIN vi_tri v ON v.id = nv.vi_tri_id"
                           " WHERE nv.id = ?", (t["nhan_vien_id"],))
            if nv is None or nv["trang_thai"] != "Đang làm":
                loi.append({"truong": f"thayDoi[{i}].nhanVienId", "message": "Nhân viên không còn làm"})
                continue
            o = (t["nhan_vien_id"], t["ngay"])
            if t.get("ca_lam_viec_id") is None and o in so_ca:
                continue
            if t.get("ca_lam_viec_id") is not None and _da_nghi(conn, *o):
                loi.append({"truong": f"thayDoi[{i}].ngay", "message": f"{nv['ho_ten']} nghỉ việc từ {nv['ngay_nghi_viec']}"})
                continue
            nhieu_ca = so_ca.get(o, 0) > 1
            cu = [] if o in da_xep else nhieu(conn, "SELECT id FROM phan_ca WHERE nhan_vien_id = ? AND ngay = ?"
                                                    " AND trang_thai = 'Hiệu lực' ORDER BY id", o)
            da_xep.add(o)
            try:
                conn.execute("SAVEPOINT o")
                for c in cu if nhieu_ca else cu[1:]:            # một ô: giữ dòng cũ để sửa; nhiều ô: xếp lại cả ngày
                    conn.execute("DELETE FROM phan_ca WHERE id = ?", (c["id"],))
                cu = [] if nhieu_ca else cu[:1]
                if t.get("ca_lam_viec_id") is None:
                    for c in cu:
                        conn.execute("DELETE FROM phan_ca WHERE id = ?", (c["id"],))
                else:
                    vi_tri = t.get("vi_tri_id") or nv["vi_tri_id"]
                    ma_vt = gia_tri(conn, "SELECT ma FROM vi_tri WHERE id = ?", (vi_tri,))
                    if ma_vt is None or not gia_tri(conn, "SELECT 1 FROM ca_lam_viec WHERE id = ?", (t["ca_lam_viec_id"],)):
                        raise ValueError("ca hoặc vị trí được chọn không tồn tại")
                    if t.get("khu_vuc_id") and not gia_tri(conn, "SELECT 1 FROM khu_vuc WHERE id = ?", (t["khu_vuc_id"],)):
                        raise ValueError("khu vực được chọn không tồn tại")
                    vai = t.get("vai_thu_ngan")
                    if ma_vt == "THU_NGAN":
                        vai = _vai_thu_ngan(conn, t["ngay"], t["ca_lam_viec_id"], t.get("vai_thu_ngan"),
                                            [c["id"] for c in cu])
                    gt = {"ca_lam_viec_id": t["ca_lam_viec_id"], "vi_tri_id": vi_tri, "vai_thu_ngan": vai,
                          "khu_vuc_id": t.get("khu_vuc_id")}     # sai vị trí thì trg_phan_ca_them, _sua báo lỗi (QT-NV-06)
                    if cu:
                        conn.execute("UPDATE phan_ca SET ca_lam_viec_id = ?, vi_tri_id = ?, vai_thu_ngan = ?, khu_vuc_id = ?"
                                     " WHERE id = ?", (*gt.values(), cu[0]["id"]))
                    else:
                        them(conn, "phan_ca", {"nhan_vien_id": t["nhan_vien_id"], "ngay": t["ngay"], **gt})
                conn.execute("RELEASE o")
            except (ValueError, sqlite3.Error) as e:
                conn.execute("ROLLBACK TO o")
                conn.execute("RELEASE o")
                cau = tu_loi_sqlite(e).message if isinstance(e, sqlite3.Error) else str(e)
                if "bị trùng" in cau:
                    cau = "bị xếp trùng ca"
                loi.append({"truong": f"thayDoi[{i}]", "message": f"{nv['ho_ten']} ngày {t['ngay']}: {cau}"})
        if loi:
            raise vi_pham("QT-NV-02", "Có ô lịch không hợp lệ", loi)
        nhat_ky.ghi(conn, ng, "lich_ca_tuan", lich_id, "Sửa", moi={"thayDoi": thay_doi})


def doi_trang_thai_lich(conn, ng: NguoiGoi, lich_id: int, hanh_dong: str, ly_do: str | None = None) -> list[str]:
    canh_bao_tra = []
    with giao_dich(conn):
        l = _lich(conn, lich_id)
        tt, bay_gio = l["trang_thai"], dong_ho.bay_gio(conn)
        can = {"trinh-duyet": "Nháp", "rut-lai": "Chờ duyệt", "duyet": "Chờ duyệt", "tra-lai": "Chờ duyệt"}[hanh_dong]
        if tt != can:
            raise xung_dot(f"Lịch đang {tt}", "QT-NV-06")
        if hanh_dong == "trinh-duyet":
            if not gia_tri(conn, "SELECT 1 FROM phan_ca WHERE trang_thai = 'Hiệu lực' AND ngay BETWEEN ? AND date(?, '+6 days')",
                           (l["tuan_bat_dau"], l["tuan_bat_dau"])):
                raise vi_pham("QT-NV-02", "Lịch chưa xếp ca nào, chưa gửi duyệt được")
            conn.execute("UPDATE lich_ca_tuan SET trang_thai = 'Chờ duyệt' WHERE id = ?", (lich_id,))
            thong_bao.gui(conn, thong_bao.nguoi_co_vai_tro(conn, "CHU_QUAN"), "Chờ duyệt",
                          f"Lịch ca tuần {l['tuan_bat_dau']} chờ duyệt", "lich_ca_tuan", lich_id)
        elif hanh_dong == "rut-lai":
            conn.execute("UPDATE lich_ca_tuan SET trang_thai = 'Nháp' WHERE id = ?", (lich_id,))
        elif hanh_dong == "tra-lai":
            conn.execute("UPDATE lich_ca_tuan SET trang_thai = 'Nháp', ly_do_tra_lai = ?, nguoi_tra_lai_id = ?,"
                         " thoi_diem_tra_lai = ? WHERE id = ?", (ly_do, ng.nhan_vien_id, bay_gio, lich_id))
            thong_bao.gui(conn, [l["nguoi_lap_id"]], "Phiếu bị trả lại", f"Lịch ca tuần {l['tuan_bat_dau']} bị trả lại: {ly_do}",
                          "lich_ca_tuan", lich_id)
        else:
            conn.execute("UPDATE lich_ca_tuan SET trang_thai = 'Đã duyệt', nguoi_duyet_id = ?, thoi_diem_duyet = ? WHERE id = ?",
                         (ng.nhan_vien_id, bay_gio, lich_id))
            han = f"{date.fromisoformat(l['tuan_bat_dau']) - timedelta(days=3)} 20:00:00"
            if bay_gio > han:
                canh_bao_tra.append("Duyệt sau 20:00 thứ Sáu tuần trước")
            ngay = _ngay_tuan(l["tuan_bat_dau"])
            nv = [r["nhan_vien_id"] for r in nhieu(conn, "SELECT DISTINCT nhan_vien_id FROM phan_ca WHERE ngay BETWEEN ? AND ?"
                                                         " AND trang_thai = 'Hiệu lực'", (ngay[0], ngay[-1]))]
            thong_bao.gui(conn, nv, "Lịch ca đã công bố", f"Lịch ca tuần {l['tuan_bat_dau']} đã công bố", "lich_ca_tuan", lich_id)
        nhat_ky.ghi(conn, ng, "lich_ca_tuan", lich_id, "Đổi trạng thái", {"trang_thai": tt}, {"hanhDong": hanh_dong}, ly_do)
    return canh_bao_tra


# --------------------------------------------------------------------------- 10.4 điều chuyển trong ca
def ca_hien_tai(conn) -> dict:
    bay_gio = dong_ho.bay_gio(conn)
    dong = nhieu(conn, "SELECT k.*, nv.ho_ten, nv.hinh_thuc, v.ma AS ma_vi_tri, v.ten AS ten_vi_tri, kv.ten AS ten_khu,"
                       " c.gio_bat_dau, c.gio_ket_thuc FROM v_phan_ca_khung_gio k JOIN nhan_vien nv ON nv.id = k.nhan_vien_id"
                       " JOIN vi_tri v ON v.id = k.vi_tri_id JOIN ca_lam_viec c ON c.ma = k.ca"
                       " LEFT JOIN khu_vuc kv ON kv.id = k.khu_vuc_id"
                       " WHERE ? >= k.bat_dau AND ? < k.ket_thuc AND v.ma IN ('THU_NGAN', 'PHUC_VU') ORDER BY v.id, nv.ma",
                 (bay_gio, bay_gio))
    ca = None
    if dong:
        ca = {"ma": dong[0]["ca"], "ngay": dong[0]["ngay"], "gioBatDau": dong[0]["gio_bat_dau"],
              "gioKetThuc": dong[0]["gio_ket_thuc"]}
    kq = []
    for r in dong:
        tu = gia_tri(conn, "SELECT max(thoi_diem) FROM dieu_chuyen_trong_ca WHERE phan_ca_id = ?", (r["phan_ca_id"],))
        kq.append({"phanCaId": r["phan_ca_id"], "hoTen": r["ho_ten"], "viTri": r["ten_vi_tri"], "hinhThuc": r["hinh_thuc"],
                   "ca": r["ca"], "vaiHienTai": r["vai_thu_ngan"],
                   "khuVucHienTai": {"id": r["khu_vuc_id"], "ten": r["ten_khu"]} if r["khu_vuc_id"] else None,
                   "tu": (tu or r["bat_dau"])[11:16]})
    ids = [r["phan_ca_id"] for r in dong] or [0]
    da = nhieu(conn, "SELECT d.*, nv.ho_ten, a.ten AS khu_cu, b.ten AS khu_moi, n2.ho_ten AS ten_nguoi FROM dieu_chuyen_trong_ca d"
                     " JOIN phan_ca p ON p.id = d.phan_ca_id JOIN nhan_vien nv ON nv.id = p.nhan_vien_id"
                     " LEFT JOIN khu_vuc a ON a.id = d.khu_vuc_cu_id LEFT JOIN khu_vuc b ON b.id = d.khu_vuc_moi_id"
                     " JOIN nhan_vien n2 ON n2.id = d.nguoi_dieu_chuyen_id"
                     f" WHERE d.phan_ca_id IN ({','.join('?' for _ in ids)}) ORDER BY d.thoi_diem", ids)
    return {"ca": ca, "nhanVien": kq, "daDieuChuyen": [
        {"thoiDiem": d["thoi_diem"], "hoTen": d["ho_ten"], "vaiCu": d["vai_cu"], "vaiMoi": d["vai_moi"],
         "khuVucCu": d["khu_cu"], "khuVucMoi": d["khu_moi"], "lyDo": d["ly_do"],
         "nguoi": nguoi(d["nguoi_dieu_chuyen_id"], d["ten_nguoi"])} for d in da]}


def _canh_bao_sau_dieu_chuyen(conn, p: dict, khu_cu: int | None, bay_gio: str) -> list[str]:
    """Đổi chéo vai phải làm hai bước nên trạng thái giữa chừng không chặn được, chỉ nhắc (QT-BG-01, QT-NV-06)."""
    kq = []
    trong_ca = nhieu(conn, "SELECT vai_thu_ngan, khu_vuc_id FROM v_phan_ca_khung_gio WHERE ? >= bat_dau AND ? < ket_thuc",
                     (bay_gio, bay_gio))
    if p["ma_vi_tri"] == "THU_NGAN":
        vai = [r["vai_thu_ngan"] for r in trong_ca]
        for ten in ("Phụ trách bàn", "Thanh toán"):
            if ten not in vai and "Cả hai" not in vai:
                kq.append(f"Ca hiện không còn thu ngân nào giữ vai {ten}; điều chuyển thêm một người")
    if khu_cu and not any(r["khu_vuc_id"] == khu_cu for r in trong_ca):
        so = gia_tri(conn, "SELECT count(*) FROM ban WHERE khu_vuc_id = ? AND trang_thai <> 'Trống'", (khu_cu,))
        if so:
            ten = gia_tri(conn, "SELECT ten FROM khu_vuc WHERE id = ?", (khu_cu,))
            kq.append(f"{ten} còn {so} bàn có khách mà không còn phục vụ nào")
    return kq


def dieu_chuyen(conn, ng: NguoiGoi, d: dict) -> list[str]:
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        p = mot(conn, "SELECT k.*, v.ma AS ma_vi_tri FROM v_phan_ca_khung_gio k JOIN vi_tri v ON v.id = k.vi_tri_id"
                      " WHERE k.phan_ca_id = ?", (d["phan_ca_id"],))
        if p is None:
            raise khong_tim_thay("dòng lịch ca")
        if not (p["bat_dau"] <= bay_gio < p["ket_thuc"]):
            raise vi_pham("QT-NV-06", "Chỉ điều chuyển trong ca đang diễn ra")
        vai, khu = d.get("vai_moi"), d.get("khu_vuc_moi_id")
        if vai and p["ma_vi_tri"] != "THU_NGAN":
            raise khong_hop_le("Vai trong ca chỉ áp dụng cho thu ngân")
        if khu and p["ma_vi_tri"] != "PHUC_VU":
            raise khong_hop_le("Khu vực chỉ áp dụng cho phục vụ")
        if not vai and not khu:
            raise khong_hop_le("Chọn vai mới hoặc khu vực mới")
        if (vai and vai == p["vai_thu_ngan"]) or (khu and khu == p["khu_vuc_id"]):
            raise khong_hop_le("Giá trị mới trùng giá trị hiện tại")
        if vai in _PHU_TRACH:
            dang_giu = gia_tri(conn, "SELECT nv.ho_ten FROM phan_ca k JOIN phan_ca p ON p.ngay = k.ngay AND p.ca_lam_viec_id = k.ca_lam_viec_id"
                                     " JOIN nhan_vien nv ON nv.id = p.nhan_vien_id WHERE k.id = ? AND p.id <> k.id"
                                     " AND p.trang_thai = 'Hiệu lực' AND p.vai_thu_ngan IN (?, ?)", (d["phan_ca_id"], *_PHU_TRACH))
            if dang_giu:
                raise vi_pham("QT-BG-01", f"Ca này đã có {dang_giu} phụ trách bàn; điều chuyển {dang_giu} sang Thanh toán trước")
        them(conn, "dieu_chuyen_trong_ca", {
            "phan_ca_id": d["phan_ca_id"], "vai_cu": p["vai_thu_ngan"] if vai else None, "vai_moi": vai,
            "khu_vuc_cu_id": p["khu_vuc_id"] if khu else None, "khu_vuc_moi_id": khu, "thoi_diem": bay_gio,
            "ly_do": d["ly_do"], "nguoi_dieu_chuyen_id": ng.nhan_vien_id})
        # trg_dieu_chuyen_ap_dung tự cập nhật vai, khu vực trên phan_ca (KT-21)
        thong_bao.gui(conn, [p["nhan_vien_id"]], "Đổi ca", f"Bạn được điều chuyển trong ca: {d['ly_do']}",
                      "phan_ca", d["phan_ca_id"])
        nhat_ky.ghi(conn, ng, "phan_ca", d["phan_ca_id"], "Sửa", {"vai": p["vai_thu_ngan"], "khu": p["khu_vuc_id"]},
                    {"vai": vai, "khu": khu}, d["ly_do"])
        return _canh_bao_sau_dieu_chuyen(conn, p, p["khu_vuc_id"] if khu else None, bay_gio)


# --------------------------------------------------------------------------- 10.5 danh sách đóng quán
VIEC_THEO_VI_TRI = {"THU_NGAN": ("Thanh toán bàn cuối", "Chốt ca"), "PHA_CHE": ("Kiểm kê", PHUC_VU_BAN_CUOI), "THU_KHO": ("Kiểm kê",),
                    "PHUC_VU": (PHUC_VU_BAN_CUOI,), "PHU_BEP": (PHUC_VU_BAN_CUOI,),
                    "BEP_TRUONG": ("Hủy hàng tươi cuối ngày", PHUC_VU_BAN_CUOI), "QUAN_LY_CA": ("Duyệt và chốt báo cáo", "Kiểm kê")}


def danh_sach_dong_quan(conn, ngay_kd: str) -> dict:
    d = mot(conn, "SELECT d.*, nv.ho_ten FROM danh_sach_dong_quan d JOIN nhan_vien nv ON nv.id = d.nguoi_lap_id"
                  " WHERE d.ngay_kd = ?", (ngay_kd,))
    gio_khoa = gia_tri(conn, "SELECT gia_tri FROM tham_so WHERE ma = 'GIO_KHOA_DONG_QUAN'") or "02:00"
    if d is None:
        return {"id": None, "ngayKd": ngay_kd, "trangThai": "Chưa lập", "gioKhoaDuKien": gio_khoa, "thoiDiemKhoa": None,
                "nguoiLap": None, "dong": []}
    theo_nv: dict[int, dict] = {}
    for r in nhieu(conn, "SELECT l.*, nv.ho_ten, v.ten AS vi_tri FROM dong_dong_quan l JOIN nhan_vien nv ON nv.id = l.nhan_vien_id"
                         " JOIN vi_tri v ON v.id = nv.vi_tri_id WHERE l.danh_sach_dong_quan_id = ? ORDER BY v.id, nv.ma",
                   (d["id"],)):
        e = theo_nv.setdefault(r["nhan_vien_id"], {"nhanVien": nguoi(r["nhan_vien_id"], r["ho_ten"]), "viTri": r["vi_tri"],
                                                   "viec": []})
        e["viec"].append({"ten": r["viec_duoc_giao"], "gioXong": r["gio_xong"]})
    for e in theo_nv.values():
        e["trangThai"] = "Xong" if all(v["gioXong"] for v in e["viec"]) else "Đang làm"
    khoa = d["thoi_diem_khoa"] is not None and d["thoi_diem_khoa"] <= dong_ho.bay_gio(conn)
    return {"id": d["id"], "ngayKd": ngay_kd, "trangThai": "Đã khóa" if khoa else "Đang hiệu lực",
            "gioKhoaDuKien": gio_khoa, "thoiDiemKhoa": d["thoi_diem_khoa"], "nguoiLap": nguoi(d["nguoi_lap_id"], d["ho_ten"]),
            "dong": list(theo_nv.values())}


def _them_quan_ly_ca(conn, ngay_kd: str, dong: list[dict]) -> list[dict]:
    """QT-NV-04: quản lý ca B luôn có tên, vì là người duyệt và chốt báo cáo sau cùng."""
    viec = "Duyệt và chốt báo cáo"
    for r in nhieu(conn, "SELECT p.nhan_vien_id FROM phan_ca p JOIN ca_lam_viec c ON c.id = p.ca_lam_viec_id"
                         " JOIN nhan_vien nv ON nv.id = p.nhan_vien_id JOIN vi_tri v ON v.id = nv.vi_tri_id"
                         " WHERE p.ngay = ? AND p.trang_thai = 'Hiệu lực' AND c.co_ds_dong_quan = 1 AND v.ma = 'QUAN_LY_CA'",
                   (ngay_kd,)):
        if not any(x["nhan_vien_id"] == r["nhan_vien_id"] and viec in x["viec"] for x in dong):
            dong = dong + [{"nhan_vien_id": r["nhan_vien_id"], "viec": [viec]}]
    return dong


def luu_dong_quan(conn, ng: NguoiGoi, ngay_kd: str, dong: list[dict]) -> list[str]:
    canh_bao = [] if any(x["viec"] for x in dong) else ["Chưa giao việc đóng quán cho nhân viên nào"]
    with giao_dich(conn):
        ca_b = gia_tri(conn, "SELECT c.co_ds_dong_quan FROM phan_ca p JOIN ca_lam_viec c ON c.id = p.ca_lam_viec_id"
                             " WHERE p.id = ?", (ng.phan_ca_id,))
        if not ca_b and not co_mot_quyen(conn, ng, "DONG_QUAN:Duyệt và chốt báo cáo"):
            raise khong_du_quyen("Danh sách đóng quán do quản lý ca B lập (QT-NV-04)")
        d = mot(conn, "SELECT * FROM danh_sach_dong_quan WHERE ngay_kd = ?", (ngay_kd,))
        if d and d["thoi_diem_khoa"] and d["thoi_diem_khoa"] <= dong_ho.bay_gio(conn):
            raise xung_dot("Danh sách đã khóa", "QT-NV-04")
        dong = _them_quan_ly_ca(conn, ngay_kd, dong)
        da_co = {r["nhan_vien_id"] for r in nhieu(conn, "SELECT nhan_vien_id FROM dong_dong_quan WHERE danh_sach_dong_quan_id = ?",
                                                  (d["id"],))} if d else set()
        bay_gio = dong_ho.bay_gio(conn)
        loi = []
        for i, x in enumerate(dong):
            nv = mot(conn, "SELECT nv.ho_ten, v.ma FROM nhan_vien nv JOIN vi_tri v ON v.id = nv.vi_tri_id WHERE nv.id = ?",
                     (x["nhan_vien_id"],))
            if nv is None:
                loi.append({"truong": f"dong[{i}].nhanVienId", "message": "Không có nhân viên"})
                continue
            if not gia_tri(conn, "SELECT 1 FROM phan_ca WHERE nhan_vien_id = ? AND ngay = ? AND trang_thai = 'Hiệu lực'",
                           (x["nhan_vien_id"], ngay_kd)):
                loi.append({"truong": f"dong[{i}].nhanVienId", "message": f"{nv['ho_ten']} không có ca trong ngày"})
            elif x["nhan_vien_id"] not in da_co and gia_tri(
                    conn, "SELECT max(coalesce(c.gio_ra, '9999')) FROM cham_cong c JOIN phan_ca p ON p.id = c.phan_ca_id"
                          " WHERE p.nhan_vien_id = ? AND p.ngay = ? AND p.trang_thai = 'Hiệu lực' AND c.gio_vao IS NOT NULL",
                    (x["nhan_vien_id"], ngay_kd)) not in (None, "9999"):
                loi.append({"truong": f"dong[{i}].nhanVienId", "message": f"{nv['ho_ten']} đã chấm công ra, không ở lại đóng quán"})
            for v in x["viec"]:
                if v not in VIEC_THEO_VI_TRI.get(nv["ma"], ()):
                    loi.append({"truong": f"dong[{i}].viec", "message": f"{nv['ho_ten']} không làm việc '{v}' ở vị trí này"})
        if loi:
            raise vi_pham("QT-NV-04", "Danh sách đóng quán chưa hợp lệ", loi)
        if d is None:
            ds_id = them(conn, "danh_sach_dong_quan", {"ngay_kd": ngay_kd, "nguoi_lap_id": ng.nhan_vien_id,
                                                       "thoi_diem_lap": dong_ho.bay_gio(conn)})
        else:
            ds_id = d["id"]
        moi = {(x["nhan_vien_id"], v) for x in dong for v in x["viec"]}
        for r in nhieu(conn, "SELECT * FROM dong_dong_quan WHERE danh_sach_dong_quan_id = ?", (ds_id,)):
            if (r["nhan_vien_id"], r["viec_duoc_giao"]) not in moi:
                conn.execute("DELETE FROM dong_dong_quan WHERE danh_sach_dong_quan_id = ? AND nhan_vien_id = ?"
                             " AND viec_duoc_giao = ?", (ds_id, r["nhan_vien_id"], r["viec_duoc_giao"]))
            else:
                moi.discard((r["nhan_vien_id"], r["viec_duoc_giao"]))
        for nv_id, viec in moi:
            them(conn, "dong_dong_quan", {"danh_sach_dong_quan_id": ds_id, "nhan_vien_id": nv_id, "viec_duoc_giao": viec})
        nhat_ky.ghi(conn, ng, "danh_sach_dong_quan", ds_id, "Sửa", moi={"dong": dong})
    return canh_bao


def xong_viec(conn, ng: NguoiGoi, ds_id: int, nhan_vien_id: int, viec: str) -> None:
    with giao_dich(conn):
        d = mot(conn, "SELECT * FROM danh_sach_dong_quan WHERE id = ?", (ds_id,))
        if d is None:
            raise khong_tim_thay("danh sách đóng quán")
        if nhan_vien_id != ng.nhan_vien_id and not co_mot_quyen(conn, ng, "QUAN_LY_CA", "DONG_QUAN:Duyệt và chốt báo cáo"):
            raise tu_choi_quyen(ng, "QUAN_LY_CA")
        so = conn.execute("UPDATE dong_dong_quan SET gio_xong = ? WHERE danh_sach_dong_quan_id = ? AND nhan_vien_id = ?"
                          " AND viec_duoc_giao = ? AND gio_xong IS NULL", (dong_ho.bay_gio(conn), ds_id, nhan_vien_id, viec)).rowcount
        if not so:
            raise xung_dot("Việc không có trong danh sách hoặc đã xong")
        nhat_ky.ghi(conn, ng, "danh_sach_dong_quan", ds_id, "Sửa", moi={"xongViec": viec, "nhanVienId": nhan_vien_id})


# --------------------------------------------------------------------------- 10.6 phiếu đổi ca
def _ca(conn, phan_ca_id: int | None) -> dict | None:
    if not phan_ca_id:
        return None
    r = mot(conn, "SELECT p.*, nv.ho_ten, c.ma AS ca, v.ten AS vi_tri, kv.ten AS khu, k.bat_dau FROM phan_ca p"
                  " JOIN nhan_vien nv ON nv.id = p.nhan_vien_id JOIN ca_lam_viec c ON c.id = p.ca_lam_viec_id"
                  " JOIN vi_tri v ON v.id = p.vi_tri_id LEFT JOIN khu_vuc kv ON kv.id = p.khu_vuc_id"
                  " LEFT JOIN v_phan_ca_khung_gio k ON k.phan_ca_id = p.id WHERE p.id = ?", (phan_ca_id,))
    return {"phanCaId": r["id"], "nhanVien": nguoi(r["nhan_vien_id"], r["ho_ten"]), "ngay": r["ngay"], "ca": r["ca"],
            "viTri": r["vi_tri"], "khuVuc": r["khu"], "vaiThuNgan": r["vai_thu_ngan"], "trangThai": r["trang_thai"]}


def _trung_gio(conn, nhan_vien_id: int, phan_ca_id: int, bo_qua: tuple = ()) -> bool:
    """Nhân viên đã có ca Hiệu lực chồng giờ với dòng ca phan_ca_id (bỏ qua các dòng sắp đổi)."""
    p = mot(conn, "SELECT p.ngay, c.gio_bat_dau, c.gio_ket_thuc FROM phan_ca p JOIN ca_lam_viec c ON c.id = p.ca_lam_viec_id"
                  " WHERE p.id = ?", (phan_ca_id,))
    bd = f"{p['ngay']} {p['gio_bat_dau']}:00"
    kt = dong_ho.viet(dong_ho.doc(f"{p['ngay']} {p['gio_ket_thuc']}:00") + timedelta(days=1 if p['gio_ket_thuc'] <= p['gio_bat_dau'] else 0))
    bo_qua = bo_qua or (-1,)
    dau = ",".join("?" for _ in bo_qua)
    return bool(gia_tri(conn, f"SELECT 1 FROM v_phan_ca_khung_gio WHERE nhan_vien_id = ? AND bat_dau < ? AND ? < ket_thuc"
                              f" AND phan_ca_id NOT IN ({dau})", (nhan_vien_id, kt, bd, *bo_qua)))


def _duoc_duyet_doi_ca(conn, ng: NguoiGoi, *nguoi_trong_phieu: int) -> bool:
    """QT-NV-05: quản lý ca duyệt, nhưng không tự duyệt phiếu có tên mình; phiếu đó do quản lý ca khác hoặc chủ quán duyệt."""
    return co_mot_quyen(conn, ng, "CHU_QUAN") or \
        (ng.nhan_vien_id not in nguoi_trong_phieu and co_mot_quyen(conn, ng, "QUAN_LY_CA"))


def phieu_doi_ca(conn, pid: int, ng: NguoiGoi | None = None) -> dict | None:
    r = mot(conn, "SELECT p.*, a.ho_ten AS ten_nhan, b.ho_ten AS ten_duyet, x.ho_ten AS ten_xep FROM phieu_doi_ca p"
                  " LEFT JOIN phan_ca pn ON pn.id = p.phan_ca_nhan_id"
                  " LEFT JOIN nhan_vien a ON a.id = coalesce(p.nguoi_nhan_id, pn.nhan_vien_id)"
                  " LEFT JOIN nhan_vien b ON b.id = p.nguoi_duyet_id"
                  " LEFT JOIN nhan_vien x ON x.id = p.quan_ly_xep_id WHERE p.id = ?", (pid,))
    if r is None:
        return None
    xin = _ca(conn, r["phan_ca_xin_id"])
    nhan_lai = _ca(conn, r["phan_ca_nhan_id"])
    nguoi_nhan_id = r["nguoi_nhan_id"] or (nhan_lai["nhanVien"]["id"] if nhan_lai else None)
    vi_tri_xin = gia_tri(conn, "SELECT vi_tri_id FROM phan_ca WHERE id = ?", (r["phan_ca_xin_id"],))
    cung_vi_tri = gia_tri(conn, "SELECT vi_tri_id FROM nhan_vien WHERE id = ?", (nguoi_nhan_id,)) == vi_tri_xin
    bo_qua = tuple(x for x in (r["phan_ca_xin_id"], r["phan_ca_nhan_id"]) if x)
    trung = _trung_gio(conn, nguoi_nhan_id, r["phan_ca_xin_id"], bo_qua) or \
        (nhan_lai is not None and _trung_gio(conn, xin["nhanVien"]["id"], r["phan_ca_nhan_id"], bo_qua))
    thao_tac = []
    if ng is not None:
        la_xin = ng.nhan_vien_id == xin["nhanVien"]["id"]
        tt = r["trang_thai"]
        if la_xin and tt == "Nháp":
            thao_tac += ["gui", "rutLai"]
        if la_xin and tt in ("Chờ người nhận", "Chờ duyệt"):
            thao_tac.append("rutLai")
        if ng.nhan_vien_id == nguoi_nhan_id and tt == "Chờ người nhận":
            thao_tac += ["dongY", "tuChoiNhan"]
        if tt == "Chờ duyệt" and _duoc_duyet_doi_ca(conn, ng, xin["nhanVien"]["id"], nguoi_nhan_id):
            thao_tac += ["duyet", "tuChoi"]
    return {"id": r["id"], "soPhieu": r["so_phieu"], "trangThai": r["trang_thai"], "caXin": xin,
            "nguoiNhan": nguoi(nguoi_nhan_id, r["ten_nhan"]), "caNhanLai": nhan_lai, "lyDo": r["ly_do"],
            "thoiDiemLap": r["thoi_diem_lap"], "thoiDiemDongY": r["thoi_diem_dong_y"],
            "nguoiDuyet": nguoi(r["nguoi_duyet_id"], r["ten_duyet"]), "thoiDiemDuyet": r["thoi_diem_duyet"],
            "lyDoTuChoi": r["ly_do_tu_choi"], "thoiDiemRut": r["thoi_diem_rut"],
            "quanLyXep": nguoi(r["quan_ly_xep_id"], r["ten_xep"]),      # có: báo nghỉ đột xuất, quản lý ca xếp người thay
            "kiemTra": {"cungViTri": cung_vi_tri, "trungCa": trung}, "thaoTacDuocPhep": thao_tac}


def lua_chon_doi_ca(conn, ng: NguoiGoi, phan_ca_xin_id: int) -> list[dict]:
    p = mot(conn, "SELECT * FROM phan_ca WHERE id = ?", (phan_ca_xin_id,))
    if p is None or p["nhan_vien_id"] != ng.nhan_vien_id:
        raise khong_tim_thay("ca của bạn")
    kq = []
    for nv in nhieu(conn, "SELECT id, ho_ten FROM nhan_vien WHERE vi_tri_id = ? AND trang_thai = 'Đang làm' AND id <> ?"
                          " ORDER BY ma", (p["vi_tri_id"], ng.nhan_vien_id)):
        if _trung_gio(conn, nv["id"], phan_ca_xin_id):
            continue
        ca_doi = [_ca(conn, c["id"]) for c in nhieu(
            conn, "SELECT p.id FROM phan_ca p JOIN v_phan_ca_khung_gio k ON k.phan_ca_id = p.id WHERE p.nhan_vien_id = ?"
                  " AND p.trang_thai = 'Hiệu lực' AND k.bat_dau > ? ORDER BY p.ngay", (nv["id"], dong_ho.bay_gio(conn)))
                  if not _trung_gio(conn, ng.nhan_vien_id, c["id"], (phan_ca_xin_id, c["id"]))]
        kq.append({"nhanVien": nguoi(nv["id"], nv["ho_ten"]), "caCoTheNhanLai": ca_doi})
    return kq


def lap_doi_ca(conn, ng: NguoiGoi, d: dict) -> int:
    with giao_dich(conn):
        if (d.get("nguoi_nhan_id") is None) == (d.get("phan_ca_nhan_id") is None):
            raise khong_hop_le("Chọn đúng một: người nhận ca, hoặc ca nhận lại của người đó")
        p = mot(conn, "SELECT p.*, k.bat_dau FROM phan_ca p JOIN v_phan_ca_khung_gio k ON k.phan_ca_id = p.id WHERE p.id = ?",
                (d["phan_ca_xin_id"],))
        chu_ca = gia_tri(conn, "SELECT nhan_vien_id FROM phan_ca WHERE id = ?", (d["phan_ca_xin_id"],))
        if chu_ca is not None and chu_ca != ng.nhan_vien_id:
            raise khong_du_quyen("Chỉ xin đổi ca của chính mình (QT-NV-05)")
        if p is None:
            raise vi_pham("QT-NV-05", "Ca này không còn hiệu lực")
        if gia_tri(conn, "SELECT trang_thai_lich FROM v_phan_ca WHERE id = ?", (p["id"],)) != "Đã duyệt":
            raise vi_pham("QT-NV-05", "Chỉ đổi ca trong lịch đã công bố")
        if p["bat_dau"] <= dong_ho.bay_gio(conn):
            raise vi_pham("QT-NV-05", "Ca đã bắt đầu")
        if gia_tri(conn, "SELECT 1 FROM phieu_doi_ca WHERE phan_ca_xin_id = ? AND trang_thai IN"
                         " ('Nháp', 'Chờ người nhận', 'Chờ duyệt')", (p["id"],)):
            raise xung_dot("Ca này đã có phiếu đổi đang mở")
        nhan = d.get("nguoi_nhan_id") or gia_tri(conn, "SELECT nhan_vien_id FROM phan_ca WHERE id = ?", (d["phan_ca_nhan_id"],))
        if nhan == ng.nhan_vien_id:
            raise vi_pham("QT-NV-05", "Chọn người khác nhận ca, không chọn chính mình")
        if gia_tri(conn, "SELECT vi_tri_id FROM nhan_vien WHERE id = ?", (nhan,)) != p["vi_tri_id"]:
            raise vi_pham("QT-NV-05", "Người nhận phải cùng vị trí")
        bo_qua = tuple(x for x in (p["id"], d.get("phan_ca_nhan_id")) if x)
        if _trung_gio(conn, nhan, p["id"], bo_qua) or (d.get("phan_ca_nhan_id") and
                                                       _trung_gio(conn, ng.nhan_vien_id, d["phan_ca_nhan_id"], bo_qua)):
            raise vi_pham("QT-NV-02", "Sau khi đổi sẽ trùng ca")
        bay_gio = dong_ho.bay_gio(conn)
        tt = "Chờ người nhận" if d.get("gui", True) else "Nháp"
        id_ = them(conn, "phieu_doi_ca", {
            "so_phieu": so_chung_tu.cap_so(conn, "DOICA", p["ngay"], "phieu_doi_ca"),    # số phiếu theo ngày của ca xin đổi
            "phan_ca_xin_id": p["id"], "phan_ca_nhan_id": d.get("phan_ca_nhan_id"), "nguoi_nhan_id": d.get("nguoi_nhan_id"),
            "ly_do": d["ly_do"], "trang_thai": tt, "thoi_diem_lap": bay_gio})
        if tt == "Chờ người nhận":
            thong_bao.gui(conn, [nhan], "Đổi ca", f"{ng.ho_ten} xin đổi ca ngày {p['ngay']}", "phieu_doi_ca", id_)
        nhat_ky.ghi(conn, ng, "phieu_doi_ca", id_, "Thêm", moi=d)
    return id_


def _chuyen_ca(conn, doi: list[tuple[dict, int]]) -> None:
    """Chuyển từng dòng ca cho người mới, giữ nguyên vai và khu vực."""
    for ca, _ in doi:
        conn.execute("UPDATE phan_ca SET trang_thai = 'Đã đổi' WHERE id = ?", (ca["id"],))
    for ca, cho in doi:
        them(conn, "phan_ca", {"nhan_vien_id": cho, "ngay": ca["ngay"], "ca_lam_viec_id": ca["ca_lam_viec_id"],
                               "vi_tri_id": ca["vi_tri_id"], "vai_thu_ngan": ca["vai_thu_ngan"], "khu_vuc_id": ca["khu_vuc_id"]})


_CAN_THAY = ("SELECT k.phan_ca_id AS id, k.nhan_vien_id, k.ngay, k.bat_dau, k.ket_thuc, k.vi_tri_id FROM v_phan_ca_khung_gio k"
             " JOIN v_phan_ca l ON l.id = k.phan_ca_id LEFT JOIN cham_cong c ON c.phan_ca_id = k.phan_ca_id"
             " WHERE l.trang_thai_lich = 'Đã duyệt' AND k.ket_thuc > ? AND (c.gio_vao IS NULL OR c.gio_vao > ?)")


def ca_can_thay(conn, ng: NguoiGoi, ngay: str) -> list[dict]:
    """Ca trong ngày còn báo nghỉ được (chưa hết giờ, người làm chưa chấm công vào), kèm người cùng vị trí đang rảnh."""
    bay_gio, kq = dong_ho.bay_gio(conn), []
    for p in nhieu(conn, _CAN_THAY + " AND k.ngay = ? ORDER BY k.bat_dau, k.vi_tri_id, k.phan_ca_id", (bay_gio, bay_gio, ngay)):
        if not _duoc_duyet_doi_ca(conn, ng, p["nhan_vien_id"]):
            continue
        ranh = [nguoi(nv["id"], nv["ho_ten"]) for nv in nhieu(
            conn, "SELECT id, ho_ten FROM nhan_vien WHERE vi_tri_id = ? AND trang_thai = 'Đang làm' AND id <> ? ORDER BY ma",
            (p["vi_tri_id"], p["nhan_vien_id"])) if nv["id"] != ng.nhan_vien_id and not _da_nghi(conn, nv["id"], ngay)
            and not _trung_gio(conn, nv["id"], p["id"])]
        kq.append({"ca": _ca(conn, p["id"]), "batDau": p["bat_dau"], "ketThuc": p["ket_thuc"], "nguoiRanh": ranh})
    return kq


def xep_nguoi_thay(conn, ng: NguoiGoi, d: dict) -> int:
    """QT-NV-05: nhân viên báo nghỉ đột xuất, quản lý ca gọi được người thay thì ghi phiếu đã duyệt và đổi lịch ngay,
    kể cả khi ca đã bắt đầu. Phiếu giữ lý do, người xếp và giờ xếp."""
    with giao_dich(conn):
        bay_gio, thay = dong_ho.bay_gio(conn), d["nguoi_thay_id"]
        ca = mot(conn, "SELECT p.*, nv.ho_ten FROM phan_ca p JOIN nhan_vien nv ON nv.id = p.nhan_vien_id WHERE p.id = ?", (d["phan_ca_id"],))
        nv = mot(conn, "SELECT * FROM nhan_vien WHERE id = ?", (thay,))
        if ca is None or nv is None:
            raise khong_tim_thay("dòng lịch ca" if ca is None else "nhân viên")
        if not _duoc_duyet_doi_ca(conn, ng, ca["nhan_vien_id"], thay):
            raise khong_du_quyen("Không tự xếp người thay ca có tên mình; quản lý ca khác hoặc chủ quán xếp (QT-NV-05)")
        if mot(conn, _CAN_THAY + " AND k.phan_ca_id = ?", (bay_gio, bay_gio, ca["id"])) is None:
            raise vi_pham("QT-NV-05", "Chỉ xếp người thay cho ca trong lịch đã công bố, chưa hết giờ và người làm chưa chấm công vào")
        if thay == ca["nhan_vien_id"]:
            raise vi_pham("QT-NV-05", "Chọn người khác vào thay")
        if nv["vi_tri_id"] != ca["vi_tri_id"]:
            raise vi_pham("QT-NV-05", "Người thay phải cùng vị trí")
        if nv["trang_thai"] != "Đang làm" or _da_nghi(conn, thay, ca["ngay"]):
            raise vi_pham("QT-NV-01", f"{nv['ho_ten']} đã nghỉ việc")
        if _trung_gio(conn, thay, ca["id"]):
            raise vi_pham("QT-NV-02", f"{nv['ho_ten']} đã có ca trùng giờ")
        for r in nhieu(conn, "SELECT id, so_phieu FROM phieu_doi_ca WHERE ? IN (phan_ca_xin_id, phan_ca_nhan_id)"
                             " AND trang_thai IN ('Nháp', 'Chờ người nhận', 'Chờ duyệt')", (ca["id"],)):
            conn.execute("UPDATE phieu_doi_ca SET trang_thai = 'Đã rút', thoi_diem_rut = ? WHERE id = ?", (bay_gio, r["id"]))
            nhat_ky.ghi(conn, ng, "phieu_doi_ca", r["id"], "Đổi trạng thái", moi={"trang_thai": "Đã rút"},
                        ly_do="Quản lý ca đã xếp người thay ca này")
        id_ = them(conn, "phieu_doi_ca", {
            "so_phieu": so_chung_tu.cap_so(conn, "DOICA", ca["ngay"], "phieu_doi_ca"), "phan_ca_xin_id": ca["id"],
            "nguoi_nhan_id": thay, "ly_do": d["ly_do"], "trang_thai": "Chờ người nhận", "thoi_diem_lap": bay_gio,
            "quan_ly_xep_id": ng.nhan_vien_id})
        # người thay đã nhận lời với quản lý ca qua điện thoại, nên phiếu đi thẳng hai bước còn lại
        conn.execute("UPDATE phieu_doi_ca SET trang_thai = 'Chờ duyệt', thoi_diem_dong_y = ? WHERE id = ?", (bay_gio, id_))
        _chuyen_ca(conn, [(ca, thay)])
        conn.execute("UPDATE phieu_doi_ca SET trang_thai = 'Đã duyệt', nguoi_duyet_id = ?, thoi_diem_duyet = ? WHERE id = ?",
                     (ng.nhan_vien_id, bay_gio, id_))
        ten_ca = gia_tri(conn, "SELECT ten FROM ca_lam_viec WHERE id = ?", (ca["ca_lam_viec_id"],))
        thong_bao.gui(conn, [thay], "Đổi ca", f"Bạn vào thay {ca['ho_ten']} {ten_ca} ngày {ca['ngay']}", "phieu_doi_ca", id_)
        thong_bao.gui(conn, [ca["nhan_vien_id"]], "Đổi ca",
                      f"Đã ghi bạn nghỉ {ten_ca} ngày {ca['ngay']}, {nv['ho_ten']} làm thay", "phieu_doi_ca", id_)
        nhat_ky.ghi(conn, ng, "phieu_doi_ca", id_, "Thêm", moi=d, ly_do=d["ly_do"])
    return id_


def doi_trang_thai_doi_ca(conn, ng: NguoiGoi, pid: int, hanh_dong: str, ly_do: str | None = None) -> None:
    with giao_dich(conn):
        r = mot(conn, "SELECT * FROM phieu_doi_ca WHERE id = ?", (pid,))
        if r is None:
            raise khong_tim_thay("phiếu đổi ca")
        xin = mot(conn, "SELECT * FROM phan_ca WHERE id = ?", (r["phan_ca_xin_id"],))
        nhan_lai = mot(conn, "SELECT * FROM phan_ca WHERE id = ?", (r["phan_ca_nhan_id"],)) if r["phan_ca_nhan_id"] else None
        nguoi_nhan = r["nguoi_nhan_id"] or nhan_lai["nhan_vien_id"]
        tt, bay_gio = r["trang_thai"], dong_ho.bay_gio(conn)
        if hanh_dong in ("gui", "rut-lai") and ng.nhan_vien_id != xin["nhan_vien_id"]:
            raise khong_du_quyen("Chỉ người xin đổi làm được thao tác này")
        if hanh_dong in ("dong-y", "tu-choi-nhan") and ng.nhan_vien_id != nguoi_nhan:
            raise khong_du_quyen("Chỉ người nhận làm được thao tác này")
        if hanh_dong in ("duyet", "tu-choi") and not co_mot_quyen(conn, ng, "QUAN_LY_CA", "CHU_QUAN"):
            raise tu_choi_quyen(ng, "QUAN_LY_CA", "CHU_QUAN")
        if hanh_dong in ("duyet", "tu-choi") and not _duoc_duyet_doi_ca(conn, ng, xin["nhan_vien_id"], nguoi_nhan):
            raise khong_du_quyen("Không tự duyệt phiếu đổi ca có tên mình; quản lý ca khác hoặc chủ quán duyệt")
        hop_le = {"gui": ("Nháp",), "rut-lai": ("Nháp", "Chờ người nhận", "Chờ duyệt"), "dong-y": ("Chờ người nhận",),
                  "tu-choi-nhan": ("Chờ người nhận",), "duyet": ("Chờ duyệt",), "tu-choi": ("Chờ duyệt",)}[hanh_dong]
        if tt not in hop_le:
            raise xung_dot(f"Phiếu đang {tt}", "QT-NV-05")
        if hanh_dong in ("tu-choi-nhan", "tu-choi") and not ly_do:
            raise khong_hop_le("Ghi lý do từ chối")
        if hanh_dong == "gui":
            conn.execute("UPDATE phieu_doi_ca SET trang_thai = 'Chờ người nhận' WHERE id = ?", (pid,))
            thong_bao.gui(conn, [nguoi_nhan], "Đổi ca", f"{ng.ho_ten} xin đổi ca ngày {xin['ngay']}", "phieu_doi_ca", pid)
        elif hanh_dong == "rut-lai":
            conn.execute("UPDATE phieu_doi_ca SET trang_thai = 'Đã rút', thoi_diem_rut = ? WHERE id = ?", (bay_gio, pid))
        elif hanh_dong == "dong-y":
            conn.execute("UPDATE phieu_doi_ca SET trang_thai = 'Chờ duyệt', thoi_diem_dong_y = ? WHERE id = ?", (bay_gio, pid))
            thong_bao.gui(conn, thong_bao.nguoi_theo_vi_tri(conn, "QUAN_LY_CA"), "Chờ duyệt",
                          f"Phiếu đổi ca {r['so_phieu']} chờ duyệt", "phieu_doi_ca", pid)
        elif hanh_dong == "tu-choi-nhan":
            conn.execute("UPDATE phieu_doi_ca SET trang_thai = 'Từ chối', ly_do_tu_choi = ? WHERE id = ?", (ly_do, pid))
            thong_bao.gui(conn, [xin["nhan_vien_id"]], "Đổi ca", f"Người nhận từ chối đổi ca: {ly_do}", "phieu_doi_ca", pid)
        elif hanh_dong == "tu-choi":
            conn.execute("UPDATE phieu_doi_ca SET trang_thai = 'Từ chối', nguoi_duyet_id = ?, thoi_diem_duyet = ?,"
                         " ly_do_tu_choi = ? WHERE id = ?", (ng.nhan_vien_id, bay_gio, ly_do, pid))
            thong_bao.gui(conn, [xin["nhan_vien_id"], nguoi_nhan], "Đổi ca", f"Phiếu đổi ca bị từ chối: {ly_do}",
                          "phieu_doi_ca", pid)
        else:
            if gia_tri(conn, "SELECT bat_dau FROM v_phan_ca_khung_gio WHERE phan_ca_id = ?", (xin["id"],)) is None or \
                    gia_tri(conn, "SELECT bat_dau FROM v_phan_ca_khung_gio WHERE phan_ca_id = ?", (xin["id"],)) <= bay_gio:
                raise vi_pham("QT-NV-05", "Ca xin đổi đã bắt đầu hoặc không còn hiệu lực")
            if gia_tri(conn, "SELECT vi_tri_id FROM nhan_vien WHERE id = ?", (nguoi_nhan,)) != xin["vi_tri_id"]:
                raise vi_pham("QT-NV-05", "Người nhận phải cùng vị trí")
            doi = [(xin, nguoi_nhan)] + ([(nhan_lai, xin["nhan_vien_id"])] if nhan_lai else [])
            _chuyen_ca(conn, doi)
            conn.execute("UPDATE phieu_doi_ca SET trang_thai = 'Đã duyệt', nguoi_duyet_id = ?, thoi_diem_duyet = ? WHERE id = ?",
                         (ng.nhan_vien_id, bay_gio, pid))
            thong_bao.gui(conn, [xin["nhan_vien_id"], nguoi_nhan], "Đổi ca", f"Phiếu đổi ca {r['so_phieu']} đã duyệt",
                          "phieu_doi_ca", pid)
        nhat_ky.ghi(conn, ng, "phieu_doi_ca", pid, "Đổi trạng thái", {"trang_thai": tt}, {"hanhDong": hanh_dong}, ly_do)


# --------------------------------------------------------------------------- 10.11 đăng ký ca mong muốn
def han_gui(tuan: str) -> str:
    return f"{date.fromisoformat(tuan) - timedelta(days=4)} 00:00:00"


def phieu_dang_ky(conn, ng: NguoiGoi, tuan: str) -> dict:
    _ngay_tuan(tuan)
    vi_tri = gia_tri(conn, "SELECT vi_tri_id FROM nhan_vien WHERE id = ?", (ng.nhan_vien_id,))
    ca = [{"caLamViecId": c["id"], "ma": c["ma"], "gioBatDau": c["gio_bat_dau"], "gioKetThuc": c["gio_ket_thuc"]}
          for c in nhieu(conn, "SELECT * FROM ca_lam_viec WHERE vi_tri_id IS NULL OR vi_tri_id = ? ORDER BY gio_bat_dau",
                         (vi_tri,))]
    p = mot(conn, "SELECT * FROM phieu_dang_ky_ca WHERE nhan_vien_id = ? AND tuan_bat_dau = ?", (ng.nhan_vien_id, tuan))
    dong = [] if p is None else [{"ngay": d["ngay"], "caLamViecId": d["ca_lam_viec_id"], "ghiChu": d["ghi_chu"]}
                                 for d in nhieu(conn, "SELECT * FROM dong_dang_ky_ca WHERE phieu_dang_ky_ca_id = ?"
                                                      " ORDER BY ngay, ca_lam_viec_id", (p["id"],))]
    ngay_co = {d["ngay"] for d in dong}
    dung_han = None
    if p and p["thoi_diem_gui"]:
        dung_han = p["thoi_diem_gui"] < han_gui(tuan)
    return {"id": p["id"] if p else None, "tuanBatDau": tuan, "trangThai": p["trang_thai"] if p else "Chưa lập",
            "thoiDiemGui": p["thoi_diem_gui"] if p else None, "hanGui": han_gui(tuan), "dungHan": dung_han,
            "ghiChu": p["ghi_chu"] if p else None, "caCoTheDangKy": ca, "dong": dong,
            "tomTat": {"soCa": len(dong), "soNgay": len(ngay_co),
                       "ngayNghi": [n for n in _ngay_tuan(tuan) if n not in ngay_co]}}


def luu_dang_ky(conn, ng: NguoiGoi, d: dict) -> None:
    ngay = _ngay_tuan(d["tuan_bat_dau"])
    if d["tuan_bat_dau"] <= dong_ho.ngay_kd(conn):
        raise khong_hop_le("Chỉ đăng ký ca cho tuần sau trở đi")
    if len({(x["ngay"], x["ca_lam_viec_id"]) for x in d["dong"]}) < len(d["dong"]):
        raise khong_hop_le("Một ca của cùng ngày chỉ đăng ký một lần")
    vi_tri = gia_tri(conn, "SELECT vi_tri_id FROM nhan_vien WHERE id = ?", (ng.nhan_vien_id,))
    ca_duoc = {c["id"] for c in nhieu(conn, "SELECT id FROM ca_lam_viec WHERE vi_tri_id IS NULL OR vi_tri_id = ?", (vi_tri,))}
    if any(x["ca_lam_viec_id"] not in ca_duoc for x in d["dong"]):
        raise khong_hop_le("Có ca không dành cho vị trí của bạn")
    with giao_dich(conn):
        p = mot(conn, "SELECT * FROM phieu_dang_ky_ca WHERE nhan_vien_id = ? AND tuan_bat_dau = ?",
                (ng.nhan_vien_id, d["tuan_bat_dau"]))
        if p and p["trang_thai"] != "Nháp":
            raise xung_dot("Phiếu đã gửi, không sửa được (F1.6.10)")
        if p is None:
            pid = them(conn, "phieu_dang_ky_ca", {"nhan_vien_id": ng.nhan_vien_id, "tuan_bat_dau": d["tuan_bat_dau"],
                                                  "trang_thai": "Nháp", "ghi_chu": d.get("ghi_chu")})
        else:
            pid = p["id"]
            conn.execute("UPDATE phieu_dang_ky_ca SET ghi_chu = ? WHERE id = ?", (d.get("ghi_chu"), pid))
            conn.execute("DELETE FROM dong_dang_ky_ca WHERE phieu_dang_ky_ca_id = ?", (pid,))
        for x in d["dong"]:
            if x["ngay"] not in ngay:
                raise khong_hop_le(f"Ngày {x['ngay']} không thuộc tuần đăng ký")
            them(conn, "dong_dang_ky_ca", {"phieu_dang_ky_ca_id": pid, "ngay": x["ngay"],
                                           "ca_lam_viec_id": x["ca_lam_viec_id"], "ghi_chu": x.get("ghi_chu")})
        nhat_ky.ghi(conn, ng, "phieu_dang_ky_ca", pid, "Sửa", moi=d)


def gui_dang_ky(conn, ng: NguoiGoi, tuan: str) -> list[str]:
    with giao_dich(conn):
        p = mot(conn, "SELECT * FROM phieu_dang_ky_ca WHERE nhan_vien_id = ? AND tuan_bat_dau = ?", (ng.nhan_vien_id, tuan))
        if p is None:
            raise khong_tim_thay("phiếu đăng ký ca của tuần này")
        if p["trang_thai"] != "Nháp":
            raise xung_dot("Phiếu đã gửi")
        if not gia_tri(conn, "SELECT 1 FROM dong_dang_ky_ca WHERE phieu_dang_ky_ca_id = ?", (p["id"],)):
            raise khong_hop_le("Chọn ít nhất một ca rồi mới gửi")
        if tuan <= dong_ho.ngay_kd(conn):
            raise khong_hop_le("Tuần này đã bắt đầu, không gửi đăng ký được nữa")
        bay_gio = dong_ho.bay_gio(conn)
        conn.execute("UPDATE phieu_dang_ky_ca SET trang_thai = 'Đã gửi', thoi_diem_gui = ? WHERE id = ?", (bay_gio, p["id"]))
        nhat_ky.ghi(conn, ng, "phieu_dang_ky_ca", p["id"], "Đổi trạng thái", {"trang_thai": "Nháp"}, {"trang_thai": "Đã gửi"})
    return [] if bay_gio < han_gui(tuan) else ["Gửi sau hạn 00:00 thứ Năm; quản lý ca vẫn nhận nhưng có thể không kịp xếp"]
