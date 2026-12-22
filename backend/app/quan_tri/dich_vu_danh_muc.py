"""F1.0.2–F1.0.6: tài khoản và phân quyền, khu vực và bàn, ca và định biên, phương thức thanh toán, tham số."""
from __future__ import annotations

import json
import re
import secrets
from app.chung import dong_ho, mat_khau, nhat_ky
from app.chung.ket_noi import gia_tri, giao_dich, mot, nhieu, sua, them
from app.chung.kieu import nguoi as kieu_nguoi
from app.chung.loi import khong_hop_le, khong_tim_thay, vi_pham, xung_dot
from app.chung.xac_thuc import NguoiGoi


def _lay(conn, bang: str, id_: int, ten: str) -> dict:
    r = mot(conn, f"SELECT * FROM {bang} WHERE id = ?", (id_,))
    if r is None:
        raise khong_tim_thay(ten)
    return r


def _kiem_mat_khau(mk: str, truong: str) -> None:
    loi = mat_khau.kiem_tra_do_manh(mk)
    if loi:
        raise khong_hop_le(loi, [{"truong": truong, "message": loi}])


def _kiem_pin(pin: str, truong: str) -> None:
    loi = mat_khau.kiem_tra_pin(pin)
    if loi:
        raise khong_hop_le(loi, [{"truong": truong, "message": loi}])


# --------------------------------------------------------------------------- F1.0.2 tài khoản và phân quyền
def tai_khoan(conn, id_: int | None = None) -> list[dict]:
    ds = nhieu(conn, "SELECT tk.*, nv.ma AS ma_nv, nv.ho_ten, nv.trang_thai AS tt_nv, v.ten AS vi_tri FROM tai_khoan tk"
                     " LEFT JOIN nhan_vien nv ON nv.id = tk.nhan_vien_id LEFT JOIN vi_tri v ON v.id = nv.vi_tri_id"
                     + (" WHERE tk.id = ?" if id_ is not None else "") + " ORDER BY tk.loai, tk.id", (id_,) if id_ is not None else ())
    kq = []
    for t in ds:
        d = {"id": t["id"], "loai": t["loai"], "tenDangNhap": t["ten_dang_nhap"], "trangThai": t["trang_thai"],
             "thoiDiemKhoa": t["thoi_diem_khoa"], "lanDangNhapCuoi": t["lan_dang_nhap_cuoi"],
             "daDatPin": bool(t["ma_pin_bam"] and t["ma_pin_bam"].startswith("pbkdf2"))}
        if t["loai"] == "Cá nhân":
            vt = nhieu(conn, "SELECT vt.ma, vt.ten, pq.quyen_bep_truong, pq.ngay_cap FROM phan_quyen pq"
                             " JOIN vai_tro vt ON vt.id = pq.vai_tro_id WHERE pq.tai_khoan_id = ? ORDER BY vt.id", (t["id"],))
            d.update({"nhanVien": {"id": t["nhan_vien_id"], "ma": t["ma_nv"], "hoTen": t["ho_ten"], "viTri": t["vi_tri"],
                                   "trangThai": t["tt_nv"]},
                      "vaiTro": [{"ma": v["ma"], "ten": v["ten"], "ngayCap": v["ngay_cap"]} for v in vt],
                      "quyenBepTruong": any(v["quyen_bep_truong"] for v in vt)})
        else:
            d.update({"loaiMay": t["loai_may"], "phutTuKhoa": t["phut_tu_khoa"],
                      "cachDoiNguoiTruc": t["cach_doi_nguoi_truc"],
                      "vaiTro": gia_tri(conn, "SELECT ma FROM vai_tro WHERE id = ?", (t["vai_tro_id"],)),
                      "viTriNhanMay": [{"id": r["id"], "ma": r["ma"], "ten": r["ten"]} for r in nhieu(
                          conn, "SELECT v.* FROM vi_tri_nhan_may m JOIN vi_tri v ON v.id = m.vi_tri_id"
                                " WHERE m.tai_khoan_id = ? ORDER BY v.id", (t["id"],))],
                      "thietBi": [{"id": r["id"], "ma": r["ma"], "ten": r["ten"], "maDinhDanh": r["ma_dinh_danh"],
                                   "dangDung": bool(r["dang_dung"])} for r in nhieu(
                          conn, "SELECT * FROM thiet_bi WHERE tai_khoan_id = ? ORDER BY ma", (t["id"],))]})
        kq.append(d)
    return kq


def _ghi_vai_tro(conn, ng: NguoiGoi, tk_id: int, vai_tro: list[str], bep_truong: bool) -> None:
    if not vai_tro:
        raise khong_hop_le("Chọn ít nhất một vai trò")
    if bep_truong and "BEP_BAR" not in vai_tro:
        raise vi_pham("QT-NV-01", "Quyền bếp trưởng chỉ cấp kèm vai trò Bếp và bar")
    co = {r["ma"]: r for r in nhieu(conn, "SELECT vt.ma, pq.* FROM phan_quyen pq JOIN vai_tro vt ON vt.id = pq.vai_tro_id"
                                          " WHERE pq.tai_khoan_id = ?", (tk_id,))}
    ngay = dong_ho.ngay_kd(conn)
    for ma in set(co) - set(vai_tro):
        conn.execute("DELETE FROM phan_quyen WHERE tai_khoan_id = ? AND vai_tro_id = ?", (tk_id, co[ma]["vai_tro_id"]))
    for ma in vai_tro:
        vt_id = gia_tri(conn, "SELECT id FROM vai_tro WHERE ma = ?", (ma,))
        if vt_id is None:
            raise khong_hop_le(f"Không có vai trò {ma}")
        bt = int(bep_truong and ma == "BEP_BAR")
        if ma in co:
            if co[ma]["quyen_bep_truong"] != bt:
                conn.execute("UPDATE phan_quyen SET quyen_bep_truong = ? WHERE tai_khoan_id = ? AND vai_tro_id = ?",
                             (bt, tk_id, vt_id))
        else:
            them(conn, "phan_quyen", {"tai_khoan_id": tk_id, "vai_tro_id": vt_id, "quyen_bep_truong": bt,
                                      "ngay_cap": ngay, "nguoi_cap_id": ng.nhan_vien_id})


def them_tai_khoan(conn, ng: NguoiGoi, d: dict) -> int:
    nv = _lay(conn, "nhan_vien", d["nhan_vien_id"], "nhân viên")
    if nv["trang_thai"] != "Đang làm":
        raise vi_pham("QT-NV-01", "Nhân viên đã nghỉ việc, không cấp tài khoản")
    _kiem_mat_khau(d["mat_khau_tam"], "matKhauTam")
    if d.get("ma_pin_tam"):
        _kiem_pin(d["ma_pin_tam"], "maPinTam")
    ten = (d.get("ten_dang_nhap") or nv["ma"]).strip().lower()
    with giao_dich(conn):
        if gia_tri(conn, "SELECT 1 FROM tai_khoan WHERE nhan_vien_id = ?", (nv["id"],)):
            raise xung_dot("Nhân viên đã có tài khoản")
        id_ = them(conn, "tai_khoan", {"loai": "Cá nhân", "nhan_vien_id": nv["id"], "ten_dang_nhap": ten,
                                       "mat_khau_bam": mat_khau.bam(d["mat_khau_tam"]),
                                       "ma_pin_bam": mat_khau.bam(d["ma_pin_tam"]) if d.get("ma_pin_tam") else None})
        _ghi_vai_tro(conn, ng, id_, d["vai_tro"], d.get("quyen_bep_truong", False))
        nhat_ky.ghi(conn, ng, "tai_khoan", id_, "Thêm", moi={"tenDangNhap": ten, "vaiTro": d["vai_tro"]})
    return id_


def _tk_ca_nhan(conn, id_: int) -> dict:
    tk = _lay(conn, "tai_khoan", id_, "tài khoản")
    if tk["loai"] != "Cá nhân":
        raise vi_pham("QT-NV-07", "Tài khoản máy không được cấp vai trò; chức năng máy theo loại máy")
    return tk


def doi_vai_tro(conn, ng: NguoiGoi, id_: int, vai_tro: list[str], bep_truong: bool) -> None:
    tk = _tk_ca_nhan(conn, id_)
    with giao_dich(conn):
        cu = [r["ma"] for r in nhieu(conn, "SELECT vt.ma FROM phan_quyen pq JOIN vai_tro vt ON vt.id = pq.vai_tro_id"
                                           " WHERE pq.tai_khoan_id = ?", (id_,))]
        if tk["nhan_vien_id"] == ng.nhan_vien_id and "CHU_QUAN" in cu and "CHU_QUAN" not in vai_tro:
            raise vi_pham("QT-NV-01", "Không tự bỏ vai trò chủ quán của chính mình")
        _ghi_vai_tro(conn, ng, id_, vai_tro, bep_truong)
        nhat_ky.ghi(conn, ng, "tai_khoan", id_, "Đổi vai trò", {"vaiTro": cu}, {"vaiTro": vai_tro, "bepTruong": bep_truong})


def khoa(conn, ng: NguoiGoi, id_: int, khoa_: bool, ly_do: str | None) -> None:
    tk = _lay(conn, "tai_khoan", id_, "tài khoản")
    with giao_dich(conn):
        if khoa_:
            if tk["trang_thai"] == "Đã khóa":
                raise xung_dot("Tài khoản đã khóa")
            if tk["nhan_vien_id"] == ng.nhan_vien_id:
                raise vi_pham("QT-NV-01", "Không tự khóa tài khoản của chính mình")
            bay_gio = dong_ho.bay_gio(conn)
            conn.execute("UPDATE tai_khoan SET trang_thai = 'Đã khóa', thoi_diem_khoa = ? WHERE id = ?", (bay_gio, id_))
            if tk["nhan_vien_id"]:
                conn.execute("UPDATE luot_truc_may SET gio_giao = ? WHERE nhan_vien_id = ? AND gio_giao IS NULL"
                             " AND gio_nhan < ?", (bay_gio, tk["nhan_vien_id"], bay_gio))
        else:
            if tk["trang_thai"] == "Hoạt động":
                raise xung_dot("Tài khoản đang hoạt động")
            if tk["nhan_vien_id"] and gia_tri(conn, "SELECT trang_thai FROM nhan_vien WHERE id = ?",
                                              (tk["nhan_vien_id"],)) != "Đang làm":
                raise vi_pham("QT-NV-01", "Nhân viên đã nghỉ việc, không mở khóa")
            conn.execute("UPDATE tai_khoan SET trang_thai = 'Hoạt động', thoi_diem_khoa = NULL WHERE id = ?", (id_,))
        nhat_ky.ghi(conn, ng, "tai_khoan", id_, "Khóa" if khoa_ else "Mở khóa", ly_do=ly_do)


def dat_lai(conn, ng: NguoiGoi, id_: int, mat_khau_moi: str | None, pin_moi: str | None) -> None:
    tk = _lay(conn, "tai_khoan", id_, "tài khoản")
    gt = {}
    if mat_khau_moi:
        _kiem_mat_khau(mat_khau_moi, "matKhauMoi")
        gt["mat_khau_bam"] = mat_khau.bam(mat_khau_moi)
    if pin_moi:
        if tk["loai"] != "Cá nhân":
            raise vi_pham("NFR-02", "Chỉ tài khoản cá nhân có mã PIN")
        _kiem_pin(pin_moi, "maPinMoi")
        gt["ma_pin_bam"] = mat_khau.bam(pin_moi)
    if not gt:
        raise khong_hop_le("Nhập mật khẩu mới hoặc mã PIN mới")
    with giao_dich(conn):
        sua(conn, "tai_khoan", gt, "id = ?", (id_,))
        nhat_ky.ghi(conn, ng, "tai_khoan", id_, "Đặt lại " + " và ".join(
            (["mật khẩu"] if mat_khau_moi else []) + (["mã PIN"] if pin_moi else [])))


def sua_tai_khoan_may(conn, ng: NguoiGoi, id_: int, d: dict) -> None:
    tk = _lay(conn, "tai_khoan", id_, "tài khoản")
    if tk["loai"] != "Máy":
        raise khong_hop_le("Không phải tài khoản máy")
    with giao_dich(conn):
        gt = {k: d[k] for k in ("phut_tu_khoa", "cach_doi_nguoi_truc") if k in d}
        if "phut_tu_khoa" in gt and tk["loai_may"] in ("Bếp", "Quầy bar") and gt["phut_tu_khoa"]:
            raise vi_pham("F1.0.1", "Màn hình bếp và bar không tự khóa")
        if "phut_tu_khoa" in gt and gt["phut_tu_khoa"] is None and tk["loai_may"] in ("Thu ngân", "Phục vụ", "Kho"):
            raise vi_pham("QT-NV-07", f"Máy {tk['loai_may'].lower()} dùng chung phải tự khóa; nhập số phút")
        sua(conn, "tai_khoan", gt, "id = ?", (id_,))
        if "vi_tri_nhan_may" in d:
            if tk["loai_may"] == "Chấm công":
                raise vi_pham("QT-NV-07", "Máy chấm công không có người trực")
            conn.execute("DELETE FROM vi_tri_nhan_may WHERE tai_khoan_id = ?", (id_,))
            for vt in sorted(set(d["vi_tri_nhan_may"])):
                them(conn, "vi_tri_nhan_may", {"tai_khoan_id": id_, "vi_tri_id": vt})
        nhat_ky.ghi(conn, ng, "tai_khoan", id_, "Sửa", moi=d)


def them_thiet_bi(conn, ng: NguoiGoi, d: dict) -> int:
    with giao_dich(conn):
        id_ = them(conn, "thiet_bi", {"ma": d["ma"], "ten": d["ten"], "ma_dinh_danh": d["ma_dinh_danh"],
                                      "tai_khoan_id": d["tai_khoan_id"], "tao_boi": ng.nhan_vien_id,
                                      "tao_luc": dong_ho.bay_gio(conn)})
        nhat_ky.ghi(conn, ng, "thiet_bi", id_, "Thêm", moi=d)
    return id_


def sua_thiet_bi(conn, ng: NguoiGoi, id_: int, d: dict) -> None:
    _lay(conn, "thiet_bi", id_, "thiết bị")
    with giao_dich(conn):
        gt = {k: (int(v) if isinstance(v, bool) else v) for k, v in d.items()}
        sua(conn, "thiet_bi", {**gt, "sua_boi": ng.nhan_vien_id, "sua_luc": dong_ho.bay_gio(conn)}, "id = ?", (id_,))
        if d.get("dang_dung") is False:
            bay_gio = dong_ho.bay_gio(conn)
            conn.execute("UPDATE luot_truc_may SET gio_giao = ? WHERE thiet_bi_id = ? AND gio_giao IS NULL AND gio_nhan < ?",
                         (bay_gio, id_, bay_gio))
        nhat_ky.ghi(conn, ng, "thiet_bi", id_, "Sửa", moi=d)


# --------------------------------------------------------------------------- F1.0.3 khu vực và bàn
def them_khu_vuc(conn, ng: NguoiGoi, d: dict) -> int:
    with giao_dich(conn):
        id_ = them(conn, "khu_vuc", {"ma": d["ma"], "ten": d["ten"], "loai_xep": d["loai_xep"],
                                     "la_phong_rieng": int(d.get("la_phong_rieng", False)),
                                     "tien_to_ma_ban": d["tien_to_ma_ban"].upper(), "tao_boi": ng.nhan_vien_id,
                                     "tao_luc": dong_ho.bay_gio(conn)})
        nhat_ky.ghi(conn, ng, "khu_vuc", id_, "Thêm", moi=d)
    return id_


def sua_khu_vuc(conn, ng: NguoiGoi, id_: int, d: dict) -> None:
    kv = _lay(conn, "khu_vuc", id_, "khu vực")
    with giao_dich(conn):
        if d.get("dang_dung") is False and gia_tri(conn, "SELECT 1 FROM ban WHERE khu_vuc_id = ? AND dang_dung = 1", (id_,)):
            raise vi_pham("F1.0.3", "Khu còn bàn đang dùng; ngừng dùng các bàn trước")
        gt = {k: (int(v) if isinstance(v, bool) else v) for k, v in d.items()}
        sua(conn, "khu_vuc", {**gt, "sua_boi": ng.nhan_vien_id, "sua_luc": dong_ho.bay_gio(conn)}, "id = ?", (id_,))
        nhat_ky.ghi(conn, ng, "khu_vuc", id_, "Sửa", {k: kv[k] for k in d}, d)


def _ma_qr_moi(conn) -> str:
    while True:
        ma = "QR-" + secrets.token_hex(6).upper()
        if not gia_tri(conn, "SELECT 1 FROM ban WHERE ma_qr = ?", (ma,)):
            return ma


def them_ban(conn, ng: NguoiGoi, d: dict) -> int:
    kv = _lay(conn, "khu_vuc", d["khu_vuc_id"], "khu vực")
    if not kv["dang_dung"]:
        raise vi_pham("F1.0.3", f"Khu {kv['ten']} đã ngừng dùng; mở lại khu rồi thêm bàn")
    with giao_dich(conn):
        ma = d.get("ma")
        if not ma:
            so = [int(r["ma"][len(kv["tien_to_ma_ban"]):]) for r in nhieu(
                conn, "SELECT ma FROM ban WHERE ma LIKE ?", (kv["tien_to_ma_ban"] + "%",))
                  if r["ma"][len(kv["tien_to_ma_ban"]):].isdigit()]
            ma = f"{kv['tien_to_ma_ban']}{(max(so) if so else 0) + 1:02d}"
        id_ = them(conn, "ban", {"ma": ma.upper(), "khu_vuc_id": kv["id"], "so_cho": d["so_cho"], "ma_qr": _ma_qr_moi(conn),
                                 "tao_boi": ng.nhan_vien_id, "tao_luc": dong_ho.bay_gio(conn)})
        nhat_ky.ghi(conn, ng, "ban", id_, "Thêm", moi={**d, "ma": ma})
    return id_


def canh_bao_ma_ban(conn, id_: int) -> list[str]:
    """Mã bàn không theo tiền tố của khu vẫn nhận, nhưng dễ nhầm khu (bàn P05 ở tầng 1 tưởng là phòng VIP)."""
    b = mot(conn, "SELECT b.ma, k.ten, k.tien_to_ma_ban FROM ban b JOIN khu_vuc k ON k.id = b.khu_vuc_id WHERE b.id = ?", (id_,))
    if b["ma"].startswith(b["tien_to_ma_ban"]):
        return []
    return [f"Mã {b['ma']} không theo tiền tố {b['tien_to_ma_ban']} của {b['ten']}, dễ nhầm khu"]


def sua_ban(conn, ng: NguoiGoi, id_: int, d: dict) -> None:
    b = _lay(conn, "ban", id_, "bàn")
    with giao_dich(conn):
        if d.get("khu_vuc_id") not in (None, b["khu_vuc_id"]):
            # Phụ thu phòng riêng và quyền xếp bàn đi theo khu: đổi khi đang có khách làm sai hóa đơn (QT-HD-03, QT-BG-01)
            if b["trang_thai"] != "Trống":
                raise vi_pham("QT-HD-03", f"Bàn đang {b['trang_thai']}, chưa đổi khu được")
            if not _lay(conn, "khu_vuc", d["khu_vuc_id"], "khu vực")["dang_dung"]:
                raise vi_pham("F1.0.3", "Khu chuyển đến đã ngừng dùng")
        if d.get("dang_dung") is False:
            if b["trang_thai"] != "Trống":
                raise vi_pham("F1.0.3", f"Bàn đang {b['trang_thai']}, chưa ngừng dùng được")
            if gia_tri(conn, "SELECT 1 FROM dat_ban WHERE ban_id = ? AND trang_thai IN ('Chờ xác nhận', 'Chờ đến')", (id_,)):
                raise vi_pham("QT-BG-02", "Bàn còn đặt bàn đang chờ")
        gt = {k: (int(v) if isinstance(v, bool) else v) for k, v in d.items()}
        sua(conn, "ban", {**gt, "sua_boi": ng.nhan_vien_id, "sua_luc": dong_ho.bay_gio(conn)}, "id = ?", (id_,))
        nhat_ky.ghi(conn, ng, "ban", id_, "Sửa", {k: b[k] for k in d}, d)


def doi_ma_qr(conn, ng: NguoiGoi, id_: int) -> str:
    _lay(conn, "ban", id_, "bàn")
    with giao_dich(conn):
        ma = _ma_qr_moi(conn)
        conn.execute("UPDATE ban SET ma_qr = ?, sua_boi = ?, sua_luc = ? WHERE id = ?",
                     (ma, ng.nhan_vien_id, dong_ho.bay_gio(conn), id_))
        nhat_ky.ghi(conn, ng, "ban", id_, "Đổi mã QR", ly_do="Mã QR cũ hết hiệu lực")
    return ma


def doi_lien_ke(conn, ng: NguoiGoi, id_: int, ban_ids: list[int]) -> None:
    b = _lay(conn, "ban", id_, "bàn")
    with giao_dich(conn):
        for k in ban_ids:
            kb = _lay(conn, "ban", k, "bàn liền kề")
            if k == id_ or kb["khu_vuc_id"] != b["khu_vuc_id"]:
                raise vi_pham("F1.0.3", f"Bàn {kb['ma']} phải là bàn khác, cùng khu với {b['ma']}")
        conn.execute("DELETE FROM ban_lien_ke WHERE ban_id = ? OR ban_lien_ke_id = ?", (id_, id_))
        for k in sorted(set(ban_ids)):
            them(conn, "ban_lien_ke", {"ban_id": min(id_, k), "ban_lien_ke_id": max(id_, k)})
        nhat_ky.ghi(conn, ng, "ban", id_, "Sửa", moi={"banLienKe": ban_ids})


# --------------------------------------------------------------------------- F1.0.4 ca làm việc và định biên
def ca_lam_viec(conn) -> list[dict]:
    kq = []
    for c in nhieu(conn, "SELECT c.*, v.ten AS ten_vi_tri FROM v_ca_lam_viec c LEFT JOIN vi_tri v ON v.id = c.vi_tri_id"
                         " ORDER BY c.gio_bat_dau, c.id"):
        kq.append({"id": c["id"], "ma": c["ma"], "ten": c["ten"], "gioBatDau": c["gio_bat_dau"],
                   "gioKetThuc": c["gio_ket_thuc"], "quaNuaDem": bool(c["qua_nua_dem"]),
                   "viTri": {"id": c["vi_tri_id"], "ten": c["ten_vi_tri"]} if c["vi_tri_id"] else None,
                   "coDsDongQuan": bool(c["co_ds_dong_quan"]),
                   "daCoLich": bool(gia_tri(conn, "SELECT 1 FROM phan_ca WHERE ca_lam_viec_id = ? LIMIT 1", (c["id"],))),
                   "dinhBien": [{"viTriId": r["vi_tri_id"], "viTri": r["ten"], "loaiNgay": r["loai_ngay"],
                                 "soToiThieu": r["so_toi_thieu"]} for r in nhieu(
                       conn, "SELECT b.*, v.ten FROM dinh_bien b JOIN vi_tri v ON v.id = b.vi_tri_id"
                             " WHERE b.ca_lam_viec_id = ? ORDER BY v.id, b.loai_ngay", (c["id"],))]})
    return kq


def them_ca(conn, ng: NguoiGoi, d: dict) -> int:
    with giao_dich(conn):
        id_ = them(conn, "ca_lam_viec", {"ma": d["ma"], "ten": d["ten"], "gio_bat_dau": d["gio_bat_dau"],
                                         "gio_ket_thuc": d["gio_ket_thuc"], "vi_tri_id": d.get("vi_tri_id"),
                                         "co_ds_dong_quan": int(d.get("co_ds_dong_quan", False)),
                                         "tao_boi": ng.nhan_vien_id, "tao_luc": dong_ho.bay_gio(conn)})
        nhat_ky.ghi(conn, ng, "ca_lam_viec", id_, "Thêm", moi=d)
    return id_


def sua_ca(conn, ng: NguoiGoi, id_: int, d: dict) -> None:
    c = _lay(conn, "ca_lam_viec", id_, "ca làm việc")
    with giao_dich(conn):
        gt = {k: (int(v) if isinstance(v, bool) else v) for k, v in d.items()}
        sua(conn, "ca_lam_viec", {**gt, "sua_boi": ng.nhan_vien_id, "sua_luc": dong_ho.bay_gio(conn)}, "id = ?", (id_,))
        nhat_ky.ghi(conn, ng, "ca_lam_viec", id_, "Sửa", {k: c[k] for k in d}, d)


def ghi_dinh_bien(conn, ng: NguoiGoi, dong: list[dict]) -> None:
    if len({(x["ca_lam_viec_id"], x["vi_tri_id"], x["loai_ngay"]) for x in dong}) < len(dong):
        raise khong_hop_le("Một vị trí của cùng ca, cùng loại ngày chỉ có một dòng định biên")
    with giao_dich(conn):
        for x in dong:
            conn.execute("INSERT INTO dinh_bien (ca_lam_viec_id, vi_tri_id, loai_ngay, so_toi_thieu) VALUES (?, ?, ?, ?)"
                         " ON CONFLICT (ca_lam_viec_id, vi_tri_id, loai_ngay) DO UPDATE SET so_toi_thieu = excluded.so_toi_thieu",
                         (x["ca_lam_viec_id"], x["vi_tri_id"], x["loai_ngay"], x["so_toi_thieu"]))
        nhat_ky.ghi(conn, ng, "dinh_bien", 0, "Sửa", moi={"dong": dong})


# --------------------------------------------------------------------------- F1.0.5 phương thức thanh toán
def phuong_thuc(conn, chi_dang_dung: bool = False) -> list[dict]:
    return [{"id": r["id"], "ma": r["ma"], "ten": r["ten"], "laTienMat": bool(r["la_tien_mat"]),
             "batBuocMaGd": bool(r["bat_buoc_ma_gd"]), "nganHang": r["ngan_hang"], "soTaiKhoan": r["so_tai_khoan"],
             "chuTaiKhoan": r["chu_tai_khoan"], "mauNoiDungCk": r["mau_noi_dung_ck"],
             "hienTrenManTt": bool(r["hien_tren_man_tt"]), "dangDung": bool(r["dang_dung"])}
            for r in nhieu(conn, "SELECT * FROM phuong_thuc_tt" + (" WHERE dang_dung = 1" if chi_dang_dung else "")
                           + " ORDER BY id")]


def ghi_phuong_thuc(conn, ng: NguoiGoi, id_: int | None, d: dict) -> int:
    with giao_dich(conn):
        gt = {k: (int(v) if isinstance(v, bool) else v) for k, v in d.items()}
        if id_ is None:
            id_ = them(conn, "phuong_thuc_tt", {**gt, "tao_boi": ng.nhan_vien_id, "tao_luc": dong_ho.bay_gio(conn)})
            nhat_ky.ghi(conn, ng, "phuong_thuc_tt", id_, "Thêm", moi=d)
        else:
            cu = _lay(conn, "phuong_thuc_tt", id_, "phương thức thanh toán")
            sua(conn, "phuong_thuc_tt", {**gt, "sua_boi": ng.nhan_vien_id, "sua_luc": dong_ho.bay_gio(conn)},
                "id = ?", (id_,))
            nhat_ky.ghi(conn, ng, "phuong_thuc_tt", id_, "Sửa", {k: cu[k] for k in d}, d)
    return id_


# --------------------------------------------------------------------------- F1.0.6 tham số
def tham_so(conn) -> list[dict]:
    return [{"ma": r["ma"], "giaTri": r["gia_tri"], "kieu": r["kieu"], "moTa": r["mo_ta"],
             "nguoiSua": kieu_nguoi(r["sua_boi"], r["ho_ten"]), "suaLuc": r["sua_luc"]}
            for r in nhieu(conn, "SELECT t.*, nv.ho_ten FROM tham_so t LEFT JOIN nhan_vien nv ON nv.id = t.sua_boi"
                                 " ORDER BY t.rowid")]


_LAM_TRON = (1, 10, 100, 500, 1000, 5000, 10000)


def _loi_tham_so(ma: str, kieu: str, v: str) -> str | None:
    """Miền giá trị của tham số theo ý nghĩa của nó; None là hợp lệ."""
    if kieu == "gio":
        ok = re.fullmatch(r"([01][0-9]|2[0-3]):[0-5][0-9]|24:00", v)
        return None if ok else "Giờ dạng HH:MM, từ 00:00 đến 24:00"
    if kieu != "so":
        return None
    if not re.fullmatch(r"[0-9]+(\.[0-9]+)?", v):
        return "Phải là số từ 0 trở lên"
    so = float(v)
    if ma == "TY_LE_CANH_BAO_VANG":
        return None if 0 < so < 100 else "Phải lớn hơn 0 và nhỏ hơn 100"
    if ma.startswith("TY_LE_") or ma in ("NGUONG_GIAM_GIA_QLC", "NGUONG_KK_TY_LE"):
        return None if so <= 100 else "Tỷ lệ phần trăm phải từ 0 đến 100"
    if ma == "DON_VI_LAM_TRON":
        return None if so in _LAM_TRON else "Chọn một trong các mức " + ", ".join(str(x) for x in _LAM_TRON)
    if ma.startswith(("PHUT_", "NGUONG_")) and "." in v:
        return "Phải là số nguyên"
    return None


def sua_tham_so(conn, ng: NguoiGoi, moi: dict[str, str]) -> None:
    """Lưu một hay nhiều tham số, sai một là không lưu gì. Trigger trg_tham_so_sua kiểm chủ quán và giờ sửa;
    trg_tham_so_nhat_ky ghi nhật ký (NFR-07, KT-30)."""
    with giao_dich(conn):
        co = {r["ma"]: r for r in nhieu(conn, "SELECT * FROM tham_so")}
        for ma in moi:
            if ma not in co:
                raise khong_tim_thay(f"tham số {ma}")
        loi = [{"truong": ma, "message": x} for ma, v in moi.items() if (x := _loi_tham_so(ma, co[ma]["kieu"], v))]
        if not loi and {"GIO_MO_CUA", "GIO_DONG_CUA"} & set(moi):
            mo, dong = (moi.get(m, co[m]["gia_tri"]) for m in ("GIO_MO_CUA", "GIO_DONG_CUA"))
            if dong <= mo:
                loi = [{"truong": "GIO_DONG_CUA" if "GIO_DONG_CUA" in moi else "GIO_MO_CUA",
                        "message": "Giờ đóng cửa phải sau giờ mở cửa"}]
        if loi:
            raise khong_hop_le(loi[0]["message"] if len(loi) == 1 else "Có tham số chưa hợp lệ, chưa lưu tham số nào", loi)
        bay_gio = dong_ho.bay_gio(conn)
        for ma, v in moi.items():
            r = co[ma]
            if r["gia_tri"] == v:
                continue
            if r["sua_luc"] and r["sua_luc"] >= bay_gio:
                raise xung_dot("Tham số vừa được sửa, thử lại sau ít giây")
            conn.execute("UPDATE tham_so SET gia_tri = ?, sua_boi = ?, sua_luc = ? WHERE ma = ?",
                         (v, ng.nhan_vien_id, bay_gio, ma))


def nhat_ky_tham_so(conn) -> list[dict]:
    """50 lần sửa gần nhất, do trg_tham_so_nhat_ky ghi (NFR-03)."""
    kq = []
    for r in nhieu(conn, "SELECT n.*, nv.ho_ten FROM nhat_ky_thao_tac n LEFT JOIN nhan_vien nv ON nv.id = n.nhan_vien_id"
                         " WHERE n.bang = 'tham_so' ORDER BY n.id DESC LIMIT 50"):
        cu, moi = json.loads(r["du_lieu_cu"] or "{}"), json.loads(r["du_lieu_moi"] or "{}")
        kq.append({"thoiDiem": r["thoi_diem"], "nguoi": kieu_nguoi(r["nhan_vien_id"], r["ho_ten"]), "ma": moi.get("ma"),
                   "giaTriCu": cu.get("gia_tri"), "giaTriMoi": moi.get("gia_tri")})
    return kq


def doc_tham_so(conn, ma: str, mac_dinh: float) -> float:
    """Đọc tham số dạng số (dùng chung cho các module của Người 1)."""
    v = gia_tri(conn, "SELECT gia_tri FROM tham_so WHERE ma = ?", (ma,))
    try:
        return float(v) if v is not None else mac_dinh
    except ValueError:
        return mac_dinh
