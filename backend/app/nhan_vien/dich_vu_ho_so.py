"""F1.6.1 Hồ sơ nhân viên (thiết kế backend 10.2)."""
from __future__ import annotations

from app.chung import dong_ho, nhat_ky, xac_thuc
from app.chung.ket_noi import gia_tri, giao_dich, mot, nhieu, sua, them
from app.chung.kieu import tuoi
from app.chung.loi import khong_hop_le, khong_tim_thay, vi_pham

TUOI_TOI_THIEU = 15         # Bộ luật Lao động 2019, điều 143


def _kiem_ngay_sinh(conn, ngay_sinh: str | None) -> None:
    if ngay_sinh and tuoi(ngay_sinh, dong_ho.ngay_kd(conn)) < TUOI_TOI_THIEU:
        cau = f"Ngày sinh không hợp lệ: nhân viên phải đủ {TUOI_TOI_THIEU} tuổi"
        raise khong_hop_le(cau, [{"truong": "ngaySinh", "message": cau}])


def che_cccd(so: str | None) -> str | None:
    if not so:
        return so
    return so[:4] + "•" * max(0, len(so) - 7) + so[-3:] if len(so) > 7 else "•" * len(so)


def ho_so(conn, nv_id: int | None = None, vi_tri_id: int | None = None, trang_thai: str | None = None) -> list[dict]:
    dk, ts = [], []
    if nv_id is not None:
        dk.append("nv.id = ?"); ts.append(nv_id)
    if vi_tri_id is not None:
        dk.append("nv.vi_tri_id = ?"); ts.append(vi_tri_id)
    if trang_thai:
        dk.append("nv.trang_thai = ?"); ts.append(trang_thai)
    return [{"id": r["id"], "ma": r["ma"], "hoTen": r["ho_ten"], "ngaySinh": r["ngay_sinh"], "sdt": r["sdt"],
             "soCccd": che_cccd(r["so_cccd"]), "diaChi": r["dia_chi"],
             "viTri": {"id": r["vi_tri_id"], "ma": r["ma_vi_tri"], "ten": r["ten_vi_tri"]}, "hinhThuc": r["hinh_thuc"],
             "ngayVaoLam": r["ngay_vao_lam"], "ngayNghiViec": r["ngay_nghi_viec"], "trangThai": r["trang_thai"],
             "taiKhoan": {"tenDangNhap": r["ten_dang_nhap"], "trangThai": r["tt_tai_khoan"]} if r["ten_dang_nhap"] else None}
            for r in nhieu(conn, "SELECT nv.*, v.ma AS ma_vi_tri, v.ten AS ten_vi_tri, tk.ten_dang_nhap,"
                                 " tk.trang_thai AS tt_tai_khoan FROM nhan_vien nv JOIN vi_tri v ON v.id = nv.vi_tri_id"
                                 " LEFT JOIN tai_khoan tk ON tk.nhan_vien_id = nv.id AND tk.loai = 'Cá nhân'"
                                 + (" WHERE " + " AND ".join(dk) if dk else "") + " ORDER BY nv.ma", ts)]


def xem_cccd(conn, nguoi, nv_id: int) -> str | None:
    with giao_dich(conn):
        so = mot(conn, "SELECT so_cccd FROM nhan_vien WHERE id = ?", (nv_id,))
        if so is None:
            raise khong_tim_thay("nhân viên")
        nhat_ky.ghi(conn, nguoi, "nhan_vien", nv_id, "Xem CCCD", ly_do="QT-NV-01: chủ quán xem số CCCD")
    return so["so_cccd"]


def them_nhan_vien(conn, nguoi, d: dict) -> int:
    with giao_dich(conn):
        if not gia_tri(conn, "SELECT 1 FROM vi_tri WHERE id = ?", (d["vi_tri_id"],)):
            raise khong_hop_le("Không có vị trí")
        _kiem_ngay_sinh(conn, d.get("ngay_sinh"))
        if not d.get("ma"):
            so = max((int(r["ma"][2:]) for r in nhieu(conn, "SELECT ma FROM nhan_vien WHERE ma GLOB 'NV[0-9]*'")), default=0)
            d["ma"] = f"NV{so + 1:03d}"
        id_ = them(conn, "nhan_vien", {**d, "trang_thai": "Đang làm", "tao_boi": nguoi.nhan_vien_id,
                                       "tao_luc": dong_ho.bay_gio(conn)})
        nhat_ky.ghi(conn, nguoi, "nhan_vien", id_, "Thêm", moi={k: v for k, v in d.items() if k != "so_cccd"})
    return id_


def sua_nhan_vien(conn, nguoi, nv_id: int, d: dict) -> None:
    with giao_dich(conn):
        cu = mot(conn, "SELECT * FROM nhan_vien WHERE id = ?", (nv_id,))
        if cu is None:
            raise khong_tim_thay("nhân viên")
        _kiem_ngay_sinh(conn, d.get("ngay_sinh"))
        hom_nay = dong_ho.ngay_kd(conn)
        nghi = d.get("ngay_nghi_viec")
        if "ngay_nghi_viec" in d and nghi:
            if nghi < cu["ngay_vao_lam"]:
                raise khong_hop_le("Ngày nghỉ việc trước ngày vào làm")
            if not gia_tri(conn, "SELECT 1 FROM v_nhan_vien_vai_tro v JOIN nhan_vien nv ON nv.id = v.nhan_vien_id"
                                 " WHERE v.vai_tro = 'CHU_QUAN' AND v.nhan_vien_id <> ? AND nv.trang_thai = 'Đang làm'"
                                 " AND nv.ngay_nghi_viec IS NULL", (nv_id,)) and \
                    gia_tri(conn, "SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = ? AND vai_tro = 'CHU_QUAN'", (nv_id,)):
                raise vi_pham("QT-NV-01", "Đây là chủ quán duy nhất; cấp vai trò chủ quán cho người khác trước khi ghi ngày nghỉ")
            # Tài khoản khóa từ 00:00 ngày nghỉ việc nên ca của chính ngày đó cũng không làm được
            con_ca = nhieu(conn, "SELECT ngay FROM phan_ca WHERE nhan_vien_id = ? AND trang_thai = 'Hiệu lực' AND ngay >= ?"
                                 " ORDER BY ngay", (nv_id, nghi))
            if con_ca:
                raise vi_pham("QT-NV-01", "Còn ca từ ngày nghỉ việc trở đi; đổi người cho các ca trước",
                              [{"truong": "ngayNghiViec", "message": f"Ca ngày {c['ngay']}"} for c in con_ca])
            if nghi <= hom_nay:
                d["trang_thai"] = "Đã nghỉ"
        moi = dict(d)
        sua(conn, "nhan_vien", {**moi, "sua_boi": nguoi.nhan_vien_id, "sua_luc": dong_ho.bay_gio(conn)}, "id = ?", (nv_id,))
        if moi.get("trang_thai") == "Đã nghỉ" and cu["trang_thai"] != "Đã nghỉ":
            xac_thuc.khoa_tai_khoan_cua_nhan_vien(conn, nv_id, f"Nghỉ việc từ {nghi}")
        nhat_ky.ghi(conn, nguoi, "nhan_vien", nv_id, "Sửa", {k: cu[k] for k in moi if k != "so_cccd"},
                    {k: v for k, v in moi.items() if k != "so_cccd"})
