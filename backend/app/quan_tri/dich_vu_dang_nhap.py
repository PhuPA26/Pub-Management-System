"""F1.0.1 Đăng nhập, mở máy, nhận và giao máy, đổi mật khẩu, PIN (thiết kế CSDL 7.18, QT-NV-07, NFR-02)."""
from __future__ import annotations

from app.chung import dong_ho, mat_khau, nhat_ky
from app.chung.ket_noi import gia_tri, giao_dich, mot, nhieu, them
from app.chung.kieu import nguoi as kieu_nguoi
from app.chung.loi import chua_dang_nhap, khong_hop_le, vi_pham, xung_dot
from app.chung.xac_thuc import NguoiGoi, con_han_chot_ca, dung_nguoi_goi, kiem_con_lam, phan_ca_hien_tai, tao_token
from app.nhan_vien.dong_quan import PHUC_VU_BAN_CUOI

_SAI = "Sai tên đăng nhập hoặc mật khẩu"


_TEN_DN = (" (SELECT t.ten_dang_nhap FROM tai_khoan t WHERE t.nhan_vien_id = nv.id AND t.loai = 'Cá nhân'"
           " AND t.trang_thai = 'Hoạt động') AS ten_dang_nhap")


def thong_tin_nguoi_goi(conn, ng: NguoiGoi) -> dict:
    """Trả cho màn hình biết ai đang thao tác, vai trò, ca hiện tại (vai thu ngân, khu vực phục vụ)."""
    tk = mot(conn, "SELECT id, loai, ten_dang_nhap, loai_may, phut_tu_khoa, cach_doi_nguoi_truc, lan_dang_nhap_cuoi"
                   " FROM tai_khoan WHERE id = ?", (ng.tai_khoan_id,))
    p = phan_ca_hien_tai(conn, ng)
    ca = None
    if p:
        c = mot(conn, "SELECT k.bat_dau, k.ket_thuc, k.ca, kv.ten AS khu FROM v_phan_ca_khung_gio k"
                      " LEFT JOIN khu_vuc kv ON kv.id = k.khu_vuc_id WHERE k.phan_ca_id = ?", (p["id"],))
        ca = {"phanCaId": p["id"], "ca": c["ca"], "batDau": c["bat_dau"], "ketThuc": c["ket_thuc"],
              "viTri": p["ma_vi_tri"], "vaiThuNgan": p["vai_thu_ngan"],
              "khuVuc": {"id": p["khu_vuc_id"], "ten": c["khu"]} if p["khu_vuc_id"] else None}
    tb = mot(conn, "SELECT id, ma, ten FROM thiet_bi WHERE id = ?", (ng.thiet_bi_id,)) if ng.thiet_bi_id else None
    return {
        "taiKhoan": {"id": tk["id"], "loai": tk["loai"], "tenDangNhap": tk["ten_dang_nhap"], "loaiMay": tk["loai_may"],
                     "phutTuKhoa": tk["phut_tu_khoa"], "cachDoiNguoiTruc": tk["cach_doi_nguoi_truc"],
                     "lanDangNhapCuoi": tk["lan_dang_nhap_cuoi"]},
        "thietBi": {"id": tb["id"], "ma": tb["ma"], "ten": tb["ten"]} if tb else None,
        "nguoiThaoTac": kieu_nguoi(ng.nhan_vien_id, ng.ho_ten),
        "viTri": ng.vi_tri, "vaiTro": sorted(ng.vai_tro), "laBepTruong": ng.la_bep_truong, "caHienTai": ca,
    }


def dang_nhap(conn, ten: str, mk: str) -> tuple[str, NguoiGoi]:
    """Đăng nhập tài khoản cá nhân. Tài khoản máy mở bằng mo_may (cần mã định danh thiết bị)."""
    tk = mot(conn, "SELECT * FROM tai_khoan WHERE ten_dang_nhap = ?", (ten.strip().lower(),))
    if tk is None or tk["loai"] != "Cá nhân" or not mat_khau.kiem(tk["mat_khau_bam"], mk):
        raise chua_dang_nhap(_SAI)
    if tk["trang_thai"] != "Hoạt động":
        raise chua_dang_nhap("Tài khoản đã khóa")
    with giao_dich(conn):
        conn.execute("UPDATE tai_khoan SET lan_dang_nhap_cuoi = ? WHERE id = ?", (dong_ho.bay_gio(conn), tk["id"]))
        ng = dung_nguoi_goi(conn, tk["id"])
        nhat_ky.ghi(conn, ng, "tai_khoan", tk["id"], "Đăng nhập")
    return tao_token("nv", tk["id"], tk["mat_khau_bam"]), ng


def mo_may(conn, ten_may: str, ma_dinh_danh: str, mk: str) -> tuple[str, NguoiGoi]:
    """Mở máy dùng chung (7.18 bước 1): thiết bị phải thuộc thiet_bi đang dùng của tài khoản máy."""
    tk = mot(conn, "SELECT * FROM tai_khoan WHERE ten_dang_nhap = ? OR loai_may = ?", (ten_may.strip().lower(), ten_may))
    if tk is None or tk["loai"] != "Máy" or not mat_khau.kiem(tk["mat_khau_bam"], mk):
        raise chua_dang_nhap(_SAI)
    if tk["trang_thai"] != "Hoạt động":
        raise chua_dang_nhap("Tài khoản máy đã khóa")
    tb = mot(conn, "SELECT id FROM thiet_bi WHERE ma_dinh_danh = ? AND tai_khoan_id = ? AND dang_dung = 1",
             (ma_dinh_danh, tk["id"]))
    if tb is None:
        raise chua_dang_nhap("Thiết bị chưa được đăng ký cho tài khoản máy này (NFR-02)")
    with giao_dich(conn):
        conn.execute("UPDATE tai_khoan SET lan_dang_nhap_cuoi = ? WHERE id = ?", (dong_ho.bay_gio(conn), tk["id"]))
        ng = dung_nguoi_goi(conn, tk["id"], tb["id"])
        nhat_ky.ghi(conn, ng, "thiet_bi", tb["id"], "Đăng nhập")
    return tao_token("nv", tk["id"], tk["mat_khau_bam"], tb["id"]), ng


# Việc trong danh sách đóng quán làm trên máy nào (thiết kế CSDL 7.18 bước 2, QT-NV-04, QT-NV-07). Việc không có máy
# ở đây làm trên tài khoản cá nhân: hủy hàng tươi cuối ngày (bếp trưởng, F1.4.8), duyệt và chốt báo cáo (F1.7.6).
VIEC_THEO_MAY = {
    "Thu ngân": ("Thanh toán bàn cuối", "Chốt ca"),
    "Kho": ("Kiểm kê",),
    "Quầy bar": ("Kiểm kê", PHUC_VU_BAN_CUOI),
    "Phục vụ": (PHUC_VU_BAN_CUOI,),
    "Bếp": (PHUC_VU_BAN_CUOI,),
}


def nguoi_co_the_truc(conn, ng: NguoiGoi) -> list[dict]:
    """7.18 bước 2: có lịch ca hiệu lực trong ngày ở vị trí được nhận máy (thu ngân vừa hết ca còn hạn chốt ca), hoặc có tên trong danh sách đóng quán
    với việc làm trên máy này (VIEC_THEO_MAY)."""
    if ng.loai_tai_khoan != "Máy" or ng.loai_may == "Chấm công":
        raise vi_pham("QT-NV-07", "Chỉ máy nghiệp vụ mới có người trực")
    bay_gio = dong_ho.bay_gio(conn)
    ngay = dong_ho.ngay_kd_cua(bay_gio)
    viec = VIEC_THEO_MAY.get(ng.loai_may, ())
    chot_tre = [r["nhan_vien_id"] for r in nhieu(conn, "SELECT DISTINCT nhan_vien_id FROM v_phan_ca_khung_gio WHERE ngay = ?", (ngay,))
                if con_han_chot_ca(conn, r["nhan_vien_id"], bay_gio)] if ng.loai_may == "Thu ngân" else []
    theo_ca = nhieu(conn, "SELECT DISTINCT nv.id, nv.ho_ten, v.ten AS vi_tri, 'Lịch ca' AS can_cu,"
                          + _TEN_DN +
                          " FROM phan_ca p"
                          " JOIN vi_tri_nhan_may m ON m.vi_tri_id = p.vi_tri_id AND m.tai_khoan_id = ?"
                          " JOIN nhan_vien nv ON nv.id = p.nhan_vien_id JOIN vi_tri v ON v.id = p.vi_tri_id"
                          " JOIN v_phan_ca_khung_gio k ON k.phan_ca_id = p.id"
                          f" AND (k.ket_thuc > ? OR nv.id IN ({','.join(map(str, chot_tre)) or 'NULL'}))"    # ca đã hết: không nhận máy
                          " WHERE (p.ngay = ? OR k.bat_dau <= ?) AND p.trang_thai = 'Hiệu lực' ORDER BY nv.ma",     # ca bắt đầu trước 06:00
                    (ng.tai_khoan_id, bay_gio, ngay, bay_gio))
    co = {r["id"] for r in theo_ca}
    dong_quan = nhieu(conn, "SELECT DISTINCT nv.id, nv.ho_ten, v.ten AS vi_tri, 'Danh sách đóng quán' AS can_cu,"
                            + _TEN_DN +
                            " FROM danh_sach_dong_quan d JOIN dong_dong_quan x ON x.danh_sach_dong_quan_id = d.id"
                            " JOIN nhan_vien nv ON nv.id = x.nhan_vien_id JOIN vi_tri v ON v.id = nv.vi_tri_id"
                            " WHERE d.ngay_kd = ? AND (d.thoi_diem_khoa IS NULL OR d.thoi_diem_khoa > ?)"
                            " AND ? < datetime(d.ngay_kd, '+1 day', '+2 hours')"
                            f" AND x.viec_duoc_giao IN ({','.join('?' for _ in viec) or 'NULL'})"
                            # phục vụ bàn cuối: ở máy nào cũng phải đúng vị trí được nhận máy đó
                            " AND (x.viec_duoc_giao <> ? OR EXISTS (SELECT 1 FROM vi_tri_nhan_may m"
                            " WHERE m.vi_tri_id = nv.vi_tri_id AND m.tai_khoan_id = ?))",
                      (ngay, bay_gio, bay_gio, *viec, PHUC_VU_BAN_CUOI, ng.tai_khoan_id))
    dang_truc = ng.nhan_vien_id
    return [{"nhanVien": kieu_nguoi(r["id"], r["ho_ten"]), "tenDangNhap": r["ten_dang_nhap"], "viTri": r["vi_tri"],
             "canCu": r["can_cu"], "dangTruc": r["id"] == dang_truc} for r in theo_ca + [r for r in dong_quan if r["id"] not in co]]


def _xac_thuc_ca_nhan(conn, cach: str, ten: str, ma_pin: str | None, mk: str | None) -> dict:
    tk = mot(conn, "SELECT * FROM tai_khoan WHERE ten_dang_nhap = ? AND loai = 'Cá nhân' AND trang_thai = 'Hoạt động'",
             ((ten or "").strip().lower(),))
    dung = tk is not None and (mat_khau.kiem(tk["ma_pin_bam"], ma_pin) if cach == "PIN cá nhân"
                               else mat_khau.kiem(tk["mat_khau_bam"], mk))
    if not dung:
        raise chua_dang_nhap("Sai tên đăng nhập hoặc " + ("mã PIN" if cach == "PIN cá nhân" else "mật khẩu"))
    kiem_con_lam(conn, tk["nhan_vien_id"])
    return tk


def nhan_may(conn, ng: NguoiGoi, ten: str, ma_pin: str | None, mk: str | None) -> NguoiGoi:
    """7.18 bước 3–4: đóng lượt đang mở của thiết bị, mở lượt mới cho người nhận."""
    if ng.loai_tai_khoan != "Máy" or ng.thiet_bi_id is None or ng.loai_may == "Chấm công":
        raise vi_pham("QT-NV-07", "Chỉ nhận máy trên thiết bị của máy nghiệp vụ")
    cach = gia_tri(conn, "SELECT cach_doi_nguoi_truc FROM tai_khoan WHERE id = ?", (ng.tai_khoan_id,))
    tk = _xac_thuc_ca_nhan(conn, cach, ten, ma_pin, mk)
    ds = {r["nhanVien"]["id"]: r["canCu"] for r in nguoi_co_the_truc(conn, ng)}
    if tk["nhan_vien_id"] not in ds:
        raise vi_pham("QT-NV-07", "Người này không còn ca hôm nay ở vị trí được nhận máy (không có lịch hoặc ca đã hết),"
                                  " cũng không có tên trong danh sách đóng quán với việc làm trên máy này")
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        cu = mot(conn, "SELECT id, nhan_vien_id, gio_nhan FROM luot_truc_may WHERE thiet_bi_id = ? AND gio_giao IS NULL",
                 (ng.thiet_bi_id,))
        if cu and cu["nhan_vien_id"] == tk["nhan_vien_id"]:
            raise xung_dot("Người này đang trực máy")
        if cu:
            if cu["gio_nhan"] >= bay_gio:
                raise xung_dot("Vừa nhận máy, đợi ít nhất một giây rồi đổi người trực")
            conn.execute("UPDATE luot_truc_may SET gio_giao = ? WHERE id = ?", (bay_gio, cu["id"]))
        id_ = them(conn, "luot_truc_may", {"thiet_bi_id": ng.thiet_bi_id, "nhan_vien_id": tk["nhan_vien_id"],
                                           "can_cu": ds[tk["nhan_vien_id"]], "gio_nhan": bay_gio})
        moi = dung_nguoi_goi(conn, ng.tai_khoan_id, ng.thiet_bi_id)
        nhat_ky.ghi(conn, moi, "luot_truc_may", id_, "Nhận máy",
                    {"nguoiTruc": cu["nhan_vien_id"]} if cu else None, {"nguoiTruc": tk["nhan_vien_id"]})
    return moi


def giao_may(conn, ng: NguoiGoi) -> None:
    if ng.thiet_bi_id is None:
        raise vi_pham("QT-NV-07", "Chỉ giao máy trên thiết bị của máy nghiệp vụ")
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        cu = mot(conn, "SELECT id, gio_nhan FROM luot_truc_may WHERE thiet_bi_id = ? AND gio_giao IS NULL",
                 (ng.thiet_bi_id,))
        if cu is None:
            raise xung_dot("Máy đang không có người trực")
        if cu["gio_nhan"] >= bay_gio:
            raise xung_dot("Vừa nhận máy, đợi ít nhất một giây rồi giao máy")
        conn.execute("UPDATE luot_truc_may SET gio_giao = ? WHERE id = ?", (bay_gio, cu["id"]))
        nhat_ky.ghi(conn, ng, "luot_truc_may", cu["id"], "Giao máy")


def mo_khoa(conn, ng: NguoiGoi, ma_pin: str) -> None:
    """Mở màn hình đã tự khóa (phut_tu_khoa) bằng PIN của chính người thao tác (7.18 bước 6)."""
    if ng.nhan_vien_id is None:
        raise vi_pham("QT-NV-07", "Máy chưa có người trực")
    pin = gia_tri(conn, "SELECT ma_pin_bam FROM tai_khoan WHERE nhan_vien_id = ? AND trang_thai = 'Hoạt động'",
                  (ng.nhan_vien_id,))
    if not mat_khau.kiem(pin, ma_pin):
        raise chua_dang_nhap("Sai mã PIN")


def doi_mat_khau(conn, ng: NguoiGoi, cu: str, moi: str) -> str:
    tk = mot(conn, "SELECT * FROM tai_khoan WHERE id = ?", (ng.tai_khoan_id,))
    if tk["loai"] != "Cá nhân":
        raise vi_pham("NFR-02", "Mật khẩu tài khoản máy do chủ quán đặt ở F1.0.2")
    if not mat_khau.kiem(tk["mat_khau_bam"], cu):
        raise chua_dang_nhap("Mật khẩu hiện tại không đúng")
    loi = mat_khau.kiem_tra_do_manh(moi)
    if loi:
        raise khong_hop_le(loi, [{"truong": "matKhauMoi", "message": loi}])
    if cu == moi:
        raise khong_hop_le("Mật khẩu mới phải khác mật khẩu cũ")
    bam = mat_khau.bam(moi)
    with giao_dich(conn):
        conn.execute("UPDATE tai_khoan SET mat_khau_bam = ? WHERE id = ?", (bam, tk["id"]))
        nhat_ky.ghi(conn, ng, "tai_khoan", tk["id"], "Đổi mật khẩu")
    return tao_token("nv", tk["id"], bam)


def doi_pin(conn, ng: NguoiGoi, mk: str, pin_moi: str) -> None:
    tk = mot(conn, "SELECT * FROM tai_khoan WHERE id = ?", (ng.tai_khoan_id,))
    if tk["loai"] != "Cá nhân":
        raise vi_pham("NFR-02", "Chỉ tài khoản cá nhân có mã PIN")
    if not mat_khau.kiem(tk["mat_khau_bam"], mk):
        raise chua_dang_nhap("Mật khẩu không đúng")
    loi = mat_khau.kiem_tra_pin(pin_moi)
    if loi:
        raise khong_hop_le(loi, [{"truong": "maPinMoi", "message": loi}])
    with giao_dich(conn):
        conn.execute("UPDATE tai_khoan SET ma_pin_bam = ? WHERE id = ?", (mat_khau.bam(pin_moi), tk["id"]))
        nhat_ky.ghi(conn, ng, "tai_khoan", tk["id"], "Đổi mã PIN")
