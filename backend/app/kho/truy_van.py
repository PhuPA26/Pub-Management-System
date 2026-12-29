"""F1.4 Kho – đọc dữ liệu và dựng đối tượng trả về (thiết kế backend 9)."""
from __future__ import annotations

from app.chung import dong_ho
from app.chung.ket_noi import gia_tri, mot, nhieu
from app.chung.kieu import lam_tron, nguoi
from app.chung.xac_thuc import NguoiGoi, co_mot_quyen


# --------------------------------------------------------------------------- 9.1 nguyên liệu
def nguyen_lieu(conn, nl_id: int | None = None, loai: str | None = None, dang_dung: bool | None = True) -> list[dict]:
    dk, ts = [], []
    if nl_id is not None:
        dk.append("id = ?"); ts.append(nl_id)
    if loai:
        dk.append("loai = ?"); ts.append(loai)
    if dang_dung is not None and nl_id is None:
        dk.append("dang_dung = ?"); ts.append(int(dang_dung))
    quy_doi: dict[int, list] = {}
    for q in nhieu(conn, "SELECT * FROM quy_doi_dvt ORDER BY dvt_nhap"):
        quy_doi.setdefault(q["nguyen_lieu_id"], []).append({"dvtNhap": q["dvt_nhap"], "heSo": q["he_so"]})
    return [{"id": r["id"], "ma": r["ma"], "ten": r["ten"], "loai": r["loai"], "dvtKho": r["dvt_kho"],
             "quyDoi": quy_doi.get(r["id"], []), "tonToiThieu": r["ton_toi_thieu"],
             "nguongCanHanNgay": r["nguong_can_han_ngay"], "kiemKeHangNgay": bool(r["kiem_ke_hang_ngay"]),
             "dangDung": bool(r["dang_dung"]), "tonSoSach": lam_tron(r["ton_so_sach"]),
             "luongDangGiu": lam_tron(r["luong_dang_giu"]), "giaVonBinhQuan": round(r["gia_von_binh_quan"], 2)}
            for r in nhieu(conn, "SELECT * FROM nguyen_lieu" + (" WHERE " + " AND ".join(dk) if dk else "")
                           + " ORDER BY ma", ts)]


def nguyen_lieu_chi_tiet(conn, nl_id: int) -> dict | None:
    ds = nguyen_lieu(conn, nl_id)
    if not ds:
        return None
    kq = ds[0]
    kq["nhaCungCap"] = [{"id": r["id"], "ten": r["ten"], "giaGanNhat": r["gia_gan_nhat"]} for r in nhieu(
        conn, "SELECT n.id, n.ten, x.gia_gan_nhat FROM ncc_nguyen_lieu x JOIN nha_cung_cap n ON n.id = x.nha_cung_cap_id"
              " WHERE x.nguyen_lieu_id = ? ORDER BY n.ten", (nl_id,))]
    return kq


# --------------------------------------------------------------------------- 9.2 nhà cung cấp
def nha_cung_cap(conn, ncc_id: int | None = None, dang_dung: bool | None = None, kem_phieu: bool = False) -> list[dict]:
    dk, ts = [], []
    if ncc_id is not None:
        dk.append("id = ?"); ts.append(ncc_id)
    if dang_dung is not None:
        dk.append("dang_dung = ?"); ts.append(int(dang_dung))
    kq = []
    for r in nhieu(conn, "SELECT * FROM nha_cung_cap" + (" WHERE " + " AND ".join(dk) if dk else "") + " ORDER BY ten", ts):
        d = {"id": r["id"], "ma": r["ma"], "ten": r["ten"], "sdt": r["sdt"], "diaChi": r["dia_chi"],
             "nguoiLienHe": r["nguoi_lien_he"], "ghiChu": r["ghi_chu"], "dangDung": bool(r["dang_dung"]),
             "matHang": [{"nguyenLieuId": m["nguyen_lieu_id"], "ten": m["ten"], "giaGanNhat": m["gia_gan_nhat"]}
                         for m in nhieu(conn, "SELECT x.nguyen_lieu_id, nl.ten, x.gia_gan_nhat FROM ncc_nguyen_lieu x"
                                              " JOIN nguyen_lieu nl ON nl.id = x.nguyen_lieu_id"
                                              " WHERE x.nha_cung_cap_id = ? ORDER BY nl.ten", (r["id"],))]}
        if kem_phieu:
            d["phieuGanNhat"] = [{"id": p["id"], "soPhieu": p["so_phieu"], "ngay": p["ngay"], "loai": p["loai"],
                                  "giaTri": p["gia_tri"]} for p in nhieu(
                conn, "SELECT id, so_phieu, thoi_diem AS ngay, 'Phiếu nhập' AS loai, tong_tien AS gia_tri FROM phieu_nhap"
                      " WHERE nha_cung_cap_id = ? AND trang_thai = 'Đã nhập kho'"
                      " UNION ALL SELECT id, so_phieu, thoi_diem_lap, 'Trả nhà cung cấp', tong_gia_tri FROM phieu_xuat"
                      " WHERE coalesce(nha_cung_cap_id, (SELECT n.nha_cung_cap_id FROM phieu_nhap n WHERE n.id = phieu_nhap_id)) = ? AND trang_thai = 'Đã xác nhận' ORDER BY ngay DESC LIMIT 10",
                (r["id"], r["id"]))]
        kq.append(d)
    return kq


# --------------------------------------------------------------------------- 9.3 đề nghị nhập
def goi_y_nguyen_lieu(conn, nl_id: int) -> str | None:
    """Giờ hết tồn gần nhất, số lần gọi bị chặn 7 ngày, lượng hủy cuối ngày gần nhất."""
    ngay = dong_ho.ngay_kd(conn)
    phan = []
    het = mot(conn, "SELECT ngay_kd, thoi_diem_het FROM nhat_ky_het_ton WHERE nguyen_lieu_id = ? AND ngay_kd > date(?, '-7 days')"
                    " ORDER BY thoi_diem_het DESC LIMIT 1", (nl_id, ngay))
    if het:
        phan.append(f"{dong_ho.ten_thu(het['ngay_kd'])} {het['ngay_kd'][8:10]}/{het['ngay_kd'][5:7]}"
                    f" hết lúc {het['thoi_diem_het'][11:16]}")
    chan = gia_tri(conn, "SELECT count(*) FROM nhat_ky_goi_bi_chan b JOIN v_dinh_muc_hien_hanh d ON d.mon_id = b.mon_id"
                         " WHERE d.nguyen_lieu_id = ? AND b.ngay_kd > date(?, '-7 days')", (nl_id, ngay))
    if chan:
        phan.append(f"{chan} lần gọi bị chặn")
    huy = mot(conn, "SELECT p.ngay_kd, d.so_luong FROM dong_xuat d JOIN phieu_xuat p ON p.id = d.phieu_xuat_id"
                    " WHERE d.nguyen_lieu_id = ? AND p.loai = 'Hủy hàng tươi cuối ngày' AND p.trang_thai = 'Đã xác nhận'"
                    " ORDER BY p.ngay_kd DESC LIMIT 1", (nl_id,))
    if huy:
        phan.append(f"{huy['ngay_kd'][8:10]}/{huy['ngay_kd'][5:7]} thừa {huy['so_luong']:g} phải hủy")
    return ", ".join(phan) or None


def de_nghi(conn, dn_id: int, nguoi_goi: NguoiGoi | None = None, kem_dong: bool = True) -> dict | None:
    r = mot(conn, "SELECT p.*, nv.ho_ten FROM phieu_de_nghi_nhap p JOIN nhan_vien nv ON nv.id = p.nguoi_lap_id"
                  " WHERE p.id = ?", (dn_id,))
    if r is None:
        return None
    kq = {"id": r["id"], "soPhieu": r["so_phieu"], "trangThai": r["trang_thai"], "ngayCanHang": r["ngay_can_hang"],
          "nguoiLap": nguoi(r["nguoi_lap_id"], r["ho_ten"]), "thoiDiemLap": r["thoi_diem_lap"], "ghiChu": r["ghi_chu"],
          "phieuNhap": [{"id": p["id"], "soPhieu": p["so_phieu"]} for p in nhieu(
              conn, "SELECT id, so_phieu FROM phieu_nhap WHERE phieu_de_nghi_nhap_id = ?", (dn_id,))]}
    if kem_dong:
        kq["dong"] = [{"nguyenLieuId": d["nguyen_lieu_id"], "ten": d["ten"], "loai": d["loai"], "dvtKho": d["dvt_kho"],
                       "tonKhaDung": lam_tron(d["ton_kha_dung"]), "soLuong": d["so_luong"], "ghiChu": d["ghi_chu"],
                       "goiY": goi_y_nguyen_lieu(conn, d["nguyen_lieu_id"])} for d in nhieu(
            conn, "SELECT d.*, nl.ten, nl.loai, nl.dvt_kho, t.ton_kha_dung FROM dong_de_nghi_nhap d"
                  " JOIN nguyen_lieu nl ON nl.id = d.nguyen_lieu_id JOIN v_ton_kha_dung t ON t.nguyen_lieu_id = d.nguyen_lieu_id"
                  " WHERE d.phieu_de_nghi_nhap_id = ? ORDER BY nl.ten", (dn_id,))]
        thao_tac = []
        if nguoi_goi is not None:
            la_nguoi_lap = nguoi_goi.nhan_vien_id == r["nguoi_lap_id"]
            if r["trang_thai"] == "Mới" and la_nguoi_lap:
                thao_tac += ["sua", "rutLai"]
            if co_mot_quyen(conn, nguoi_goi, "MAY_KHO") and r["trang_thai"] in ("Mới", "Đã đặt hàng"):
                thao_tac += ["huy", "lapPhieuNhap"] + (["daDatHang"] if r["trang_thai"] == "Mới" else [])
        kq["thaoTacDuocPhep"] = thao_tac
    return kq


# --------------------------------------------------------------------------- 9.4 phiếu nhập
def _he_so(conn, nl_id: int, dvt_nhap: str) -> float | None:
    if gia_tri(conn, "SELECT dvt_kho FROM nguyen_lieu WHERE id = ?", (nl_id,)) == dvt_nhap:
        return 1.0
    return gia_tri(conn, "SELECT he_so FROM quy_doi_dvt WHERE nguyen_lieu_id = ? AND dvt_nhap = ?", (nl_id, dvt_nhap))


def kiem_tra_phieu_nhap(conn, phieu_id: int) -> list[dict]:
    loi = []
    ngay = dong_ho.ngay_kd(conn)
    for i, d in enumerate(nhieu(conn, "SELECT * FROM v_dong_nhap d JOIN nguyen_lieu nl ON nl.id = d.nguyen_lieu_id"
                                      " WHERE d.phieu_nhap_id = ? ORDER BY d.id", (phieu_id,))):
        if d["so_luong_kho"] > 0 and d["loai"] == "Có hạn sử dụng":
            if not d["ma_lo"] or not d["han_su_dung"]:
                loi.append({"truong": f"dong[{i}].hanSuDung",
                            "message": f"Dòng {d['ten']} thiếu mã lô hoặc hạn sử dụng. Hàng có hạn sử dụng phải có mã lô và hạn dùng."})
            elif d["han_su_dung"] <= ngay:
                loi.append({"truong": f"dong[{i}].hanSuDung", "message": f"Dòng {d['ten']}: hạn sử dụng phải sau hôm nay"})
        if d["so_luong_tra_lai"] > 0 and not (d["ly_do_tra_lai"] or "").strip():
            loi.append({"truong": f"dong[{i}].lyDoTraLai", "message": f"Dòng {d['ten']}: nhập lý do trả lại."})
    if not gia_tri(conn, "SELECT count(*) FROM dong_nhap WHERE phieu_nhap_id = ?", (phieu_id,)):
        loi.append({"truong": "dong", "message": "Phiếu chưa có dòng nào"})
    return loi


def thuoc_tram(conn, nl_id: int, ng: NguoiGoi) -> bool:
    """Bếp nhận nguyên liệu của món bếp, bar nhận nguyên liệu của món bar (theo định mức). Nguyên liệu chưa vào
    định mức nào thì trạm nào nhận cũng được."""
    tram = {r["noi"] for r in nhieu(conn, "SELECT DISTINCT m.noi_che_bien AS noi FROM dinh_muc d JOIN mon m ON m.id = d.mon_id"
                                          " WHERE d.nguyen_lieu_id = ? AND d.trang_thai = 'Đã duyệt'", (nl_id,))}
    return not tram or ("Bar" in tram and co_mot_quyen(conn, ng, "MAY_BAR")) \
        or (bool(tram - {"Bar"}) and co_mot_quyen(conn, ng, "MAY_BEP"))


def phieu_nhap(conn, phieu_id: int, nguoi_goi: NguoiGoi | None = None, kem_dong: bool = True) -> dict | None:
    r = mot(conn, "SELECT p.*, n.ten AS ten_ncc, nv.ho_ten, dn.so_phieu AS so_de_nghi FROM phieu_nhap p"
                  " JOIN nha_cung_cap n ON n.id = p.nha_cung_cap_id JOIN nhan_vien nv ON nv.id = p.nguoi_lap_id"
                  " LEFT JOIN phieu_de_nghi_nhap dn ON dn.id = p.phieu_de_nghi_nhap_id WHERE p.id = ?", (phieu_id,))
    if r is None:
        return None
    kq = {"id": r["id"], "soPhieu": r["so_phieu"], "trangThai": r["trang_thai"], "ngayKd": r["ngay_kd"],
          "thoiDiem": r["thoi_diem"], "nhaCungCap": {"id": r["nha_cung_cap_id"], "ten": r["ten_ncc"]},
          "phieuDeNghiNhap": {"id": r["phieu_de_nghi_nhap_id"], "soPhieu": r["so_de_nghi"]}
          if r["phieu_de_nghi_nhap_id"] else None,
          "soPhieuGiao": r["so_phieu_giao"], "nguoiLap": nguoi(r["nguoi_lap_id"], r["ho_ten"]), "ghiChu": r["ghi_chu"],
          "tongTien": r["tong_tien"]}
    if not kem_dong:
        return kq
    dong = nhieu(conn, "SELECT d.*, nl.ten, nl.loai, nl.dvt_kho, nl.ton_so_sach, nl.gia_von_binh_quan, l.ngay_san_xuat,"
                       " nv.ho_ten AS ten_nhan FROM v_dong_nhap d JOIN nguyen_lieu nl ON nl.id = d.nguyen_lieu_id"
                       " LEFT JOIN lo_hang l ON l.dong_nhap_id = d.id LEFT JOIN nhan_vien nv ON nv.id = d.nguoi_nhan_id"
                       " WHERE d.phieu_nhap_id = ? ORDER BY d.id", (phieu_id,))
    kq["dong"] = [{
        "id": d["id"], "nguyenLieuId": d["nguyen_lieu_id"], "ten": d["ten"], "loai": d["loai"],
        "dvtNhap": d["dvt_nhap"], "heSoQuyDoi": d["he_so_quy_doi"], "soLuongGiao": d["so_luong_giao"],
        "soLuongTraLai": d["so_luong_tra_lai"], "soLuongNhap": lam_tron(d["so_luong_nhap"]),
        "lyDoTraLai": d["ly_do_tra_lai"],
        "soLuongKho": lam_tron(d["so_luong_kho"]), "dvtKho": d["dvt_kho"], "maLo": d["ma_lo"],
        "hanSuDung": d["han_su_dung"], "ngaySanXuat": d["ngay_san_xuat"], "donGia": d["don_gia"],
        "thanhTien": d["thanh_tien"], "ghiChu": d["ghi_chu"], "nguoiNhan": nguoi(d["nguoi_nhan_id"], d["ten_nhan"]),
        "thoiDiemNhan": d["thoi_diem_nhan"], "ketQuaNhan": d.get("ket_qua_nhan"), "ghiChuNhan": d.get("ghi_chu_nhan"),
    } for d in dong]
    kq["phieuDieuChinh"] = [{"id": p["id"], "soPhieu": p["so_phieu"], "trangThai": p["trang_thai"], "lyDo": p["ly_do"]}
                            for p in nhieu(conn, "SELECT id, so_phieu, trang_thai, ly_do FROM phieu_dieu_chinh"
                                                 " WHERE phieu_nhap_id = ? ORDER BY id", (phieu_id,))]
    kq["kiemTra"] = kiem_tra_phieu_nhap(conn, phieu_id) if r["trang_thai"] == "Nháp" else []
    # giá vốn sau nhập: nháp thì ước tính theo QT-KH-01, đã nhập thì đọc sổ cái
    gv = {}
    for d in dong:
        nl = d["nguyen_lieu_id"]
        if r["trang_thai"] == "Nháp":
            e = gv.setdefault(nl, {"nguyenLieuId": nl, "dvtKho": d["dvt_kho"], "giaVonTruoc": d["gia_von_binh_quan"],
                                   "_ton": d["ton_so_sach"], "_gt": d["ton_so_sach"] * d["gia_von_binh_quan"],
                                   "_dvt": d["dvt_nhap"], "_hs": d["he_so_quy_doi"]})
            e["_ton"] += d["so_luong_kho"]
            e["_gt"] += d["so_luong_kho"] * d["don_gia"] / d["he_so_quy_doi"]
        else:
            gd = mot(conn, "SELECT id FROM giao_dich_kho WHERE dong_nhap_id = ?", (d["id"],))
            truoc = mot(conn, "SELECT sum(so_luong) AS ton FROM giao_dich_kho WHERE nguyen_lieu_id = ? AND id < ?",
                        (nl, gd["id"])) if gd else None
            gv.setdefault(nl, {"nguyenLieuId": nl, "dvtKho": d["dvt_kho"], "giaVonTruoc": None,
                               "giaVonSau": round(d["gia_von_binh_quan"], 2) if gd else None,
                               "_dvt": d["dvt_nhap"], "_hs": d["he_so_quy_doi"]})
    kq["giaVonSauNhap"] = []
    for e in gv.values():
        if "_ton" in e:
            e["giaVonSau"] = round(e["_gt"] / e["_ton"], 2) if e["_ton"] else None
        sau = e.get("giaVonSau")
        kq["giaVonSauNhap"].append({
            "nguyenLieuId": e["nguyenLieuId"], "giaVonTruoc": lam_tron(e["giaVonTruoc"], 2), "giaVonSau": sau,
            "dvtKho": e["dvtKho"],
            "theoDvtNhap": {"dvt": e["_dvt"], "gia": round(sau * e["_hs"])} if sau is not None and e["_hs"] != 1 else None})
    xn = [d for d in kq["dong"] if d["nguoiNhan"]]
    kq["nhanHang"] = None if r["trang_thai"] != "Đã nhập kho" else {
        "trangThai": "Báo thiếu/hỏng" if any(d["ketQuaNhan"] == "Thiếu hoặc hỏng" for d in kq["dong"])
        else ("Không có hàng cần nhận" if not any(d["soLuongKho"] > 0 for d in kq["dong"])
              else ("Đã nhận đủ" if len(xn) == sum(d["soLuongKho"] > 0 for d in kq["dong"]) else "Chờ xác nhận")),
        "lan": [{"nguoi": d["nguoiNhan"], "thoiDiem": d["thoiDiemNhan"], "ketQua": d["ketQuaNhan"] or "Đủ",
                 "ghiChu": d["ghiChuNhan"], "dongId": d["id"]} for d in xn]}
    thao_tac = []
    if nguoi_goi is not None:
        if r["trang_thai"] == "Nháp" and co_mot_quyen(conn, nguoi_goi, "MAY_KHO"):
            thao_tac = ["sua", "xoa", "nhapKho"]
        if r["trang_thai"] == "Đã nhập kho" and r["ngay_kd"] == dong_ho.ngay_kd(conn) \
                and co_mot_quyen(conn, nguoi_goi, "MAY_BEP", "MAY_BAR") \
                and any(d["soLuongKho"] > 0 and not d["nguoiNhan"] and thuoc_tram(conn, d["nguyenLieuId"], nguoi_goi) for d in kq["dong"]):
            thao_tac = ["xacNhanNhan"]
    kq["thaoTacDuocPhep"] = thao_tac
    return kq


# --------------------------------------------------------------------------- 9.5 phiếu xuất
TIEN_TO_XUAT = {"Trả nhà cung cấp": "TR", "Hủy hàng hỏng": "HU", "Hủy hết hạn": "HH",
                "Hủy hàng tươi cuối ngày": "HC", "Xuất vật tư decor": "XD"}
LOAI_SO_CAI = {"Trả nhà cung cấp": "Trả NCC", "Hủy hàng hỏng": "Xuất hủy", "Hủy hết hạn": "Xuất hủy",
               "Hủy hàng tươi cuối ngày": "Xuất hủy", "Xuất vật tư decor": "Xuất decor"}


def phieu_xuat(conn, phieu_id: int, nguoi_goi: NguoiGoi | None = None, kem_dong: bool = True) -> dict | None:
    r = mot(conn, "SELECT p.*, a.ho_ten AS ten_lap, b.ho_ten AS ten_xn, c.ho_ten AS ten_tra, n.id AS ncc_id, n.ten AS ten_ncc,"
                  " pn.so_phieu AS so_pn FROM phieu_xuat p LEFT JOIN nhan_vien a ON a.id = p.nguoi_lap_id"
                  " LEFT JOIN nhan_vien b ON b.id = p.nguoi_xac_nhan_id LEFT JOIN nhan_vien c ON c.id = p.nguoi_tra_lai_id"
                  " LEFT JOIN phieu_nhap pn ON pn.id = p.phieu_nhap_id"
                  " LEFT JOIN nha_cung_cap n ON n.id = coalesce(p.nha_cung_cap_id, pn.nha_cung_cap_id)"
                  " WHERE p.id = ?", (phieu_id,))
    if r is None:
        return None
    kq = {"id": r["id"], "soPhieu": r["so_phieu"], "loai": r["loai"], "trangThai": r["trang_thai"], "ngayKd": r["ngay_kd"],
          "thoiDiemLap": r["thoi_diem_lap"], "nguoiLap": nguoi(r["nguoi_lap_id"], r["ten_lap"]),
          "lapBoiHeThong": r["nguoi_lap_id"] is None, "lyDo": r["ly_do"],
          "nhaCungCap": {"id": r["ncc_id"], "ten": r["ten_ncc"]} if r["ncc_id"] else None,
          "phieuNhap": {"id": r["phieu_nhap_id"], "soPhieu": r["so_pn"]} if r["phieu_nhap_id"] else None,
          "viecDecor": viec_decor(conn, r["viec_decor_id"]) if r["viec_decor_id"] else None,
          "nguoiXacNhan": nguoi(r["nguoi_xac_nhan_id"], r["ten_xn"]), "thoiDiemXacNhan": r["thoi_diem_xac_nhan"],
          "traLai": {"lyDo": r["ly_do_tra_lai"], "nguoi": nguoi(r["nguoi_tra_lai_id"], r["ten_tra"]),
                     "thoiDiem": r["thoi_diem_tra_lai"]}, "tongGiaTri": r["tong_gia_tri"]}
    if not kem_dong:
        return kq
    kq["dong"] = [{
        "id": d["id"], "nguyenLieuId": d["nguyen_lieu_id"], "ten": d["ten"], "dvtKho": d["dvt_kho"], "maLo": d["ma_lo"],
        "hanSuDung": d["han_su_dung"], "trangThaiLo": d["trang_thai_lo"], "tonLo": lam_tron(d["ton_lo"]),
        "tonSoSach": lam_tron(d["ton_so_sach"]), "dangGiu": lam_tron(d["luong_dang_giu"]),
        "soLuongDeXuat": d["so_luong_de_xuat"], "soLuong": lam_tron(d["so_luong"]), "soCanThucTe": d["so_can_thuc_te"],
        "lechKhiCan": lam_tron(d["so_can_thuc_te"] - d["so_luong"]) if d["so_can_thuc_te"] is not None else None,
        "giaVon": round(d["gia_von"], 2), "giaTri": d["gia_tri"], "lyDo": d["ly_do"], "lyDoChenh": d["ly_do_chenh"],
        "nguon": d["nguon"],
        "thieu": max(0, lam_tron(d["so_luong"] - (d["ton_so_sach"] - d["luong_dang_giu"])))
        if r["loai"] == "Xuất vật tư decor" and r["trang_thai"] == "Chờ xác nhận" else 0,
    } for d in nhieu(conn, "SELECT d.*, nl.ten, nl.dvt_kho, nl.ton_so_sach, nl.luong_dang_giu, l.han_su_dung, l.ton_lo,"
                           " l.trang_thai AS trang_thai_lo FROM v_dong_xuat d JOIN nguyen_lieu nl ON nl.id = d.nguyen_lieu_id"
                           " LEFT JOIN lo_hang l ON l.nguyen_lieu_id = d.nguyen_lieu_id AND l.ma_lo = d.ma_lo"
                           " WHERE d.phieu_xuat_id = ? ORDER BY d.id", (phieu_id,))]
    kq["thaoTacDuocPhep"] = thao_tac_phieu_xuat(conn, r, nguoi_goi) if nguoi_goi else []
    return kq


def viec_decor(conn, viec_id: int) -> dict | None:
    r = mot(conn, "SELECT v.id, b.ma AS phong, g.ten AS goi, d.gio_hen FROM viec_decor v"
                  " JOIN yeu_cau_decor y ON y.id = v.yeu_cau_decor_id JOIN goi_decor g ON g.id = y.goi_decor_id"
                  " JOIN dat_ban d ON d.id = y.dat_ban_id LEFT JOIN ban b ON b.id = d.ban_id WHERE v.id = ?", (viec_id,))
    if r is None:
        return {"id": viec_id}
    return {"id": r["id"], "phong": r["phong"], "goi": r["goi"], "gioHen": r["gio_hen"]}


def thao_tac_phieu_xuat(conn, r: dict, ng: NguoiGoi) -> list[str]:
    from app.kho import quy_tac_xuat
    tt, kq = r["trang_thai"], []
    la_nguoi_lap = r["nguoi_lap_id"] is not None and r["nguoi_lap_id"] == ng.nhan_vien_id
    if tt == "Nháp" and la_nguoi_lap:
        kq += ["sua", "gui", "huy"]
    if tt == "Chờ xác nhận":
        if la_nguoi_lap:
            kq += ["rutLai", "huy"]
        if quy_tac_xuat.duoc_xac_nhan(conn, r["loai"], ng) and not (la_nguoi_lap and r["loai"] != "Trả nhà cung cấp"):
            kq += ["xacNhan"] + (["traLai"] if r["nguoi_lap_id"] is not None else [])
            if r["loai"] == "Xuất vật tư decor":
                kq.append("suaThucXuat")
    return kq
