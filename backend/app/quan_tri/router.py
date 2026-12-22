"""F1.0 Quản trị hệ thống: đăng nhập (F1.0.1) và các danh mục F1.0.2–F1.0.6 (thiết kế backend 16)."""
from __future__ import annotations

import re
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Path, Query
from pydantic import AfterValidator, Field

from app.chung.ket_noi import ket_noi, nhieu
from app.chung.kieu import ChuoiCo, MatKhau, MoHinh, SoDong, Trang, danh_sach
from app.chung.loi import khong_tim_thay
from app.chung.xac_thuc import NguoiGoi, nguoi_goi, yeu_cau_quyen
from app.quan_tri import dich_vu_dang_nhap as dn, dich_vu_danh_muc as dm

router = APIRouter(tags=["F1.0 Quản trị hệ thống"])
CHU_QUAN = yeu_cau_quyen("CHU_QUAN")
GIO = r"^([01][0-9]|2[0-3]):[0-5][0-9]$"


# --------------------------------------------------------------------------- F1.0.1 đăng nhập
class DangNhap(MoHinh):
    ten_dang_nhap: str = Field(min_length=1)
    mat_khau: MatKhau


class MoMay(MoHinh):
    may: str = Field(min_length=1, description="Tên đăng nhập máy (may-thu-ngan) hoặc loại máy (Thu ngân)")
    ma_dinh_danh: str = Field(min_length=1)
    mat_khau: MatKhau
    nguoi_truc: str | None = Field(None, description="Tên đăng nhập người nhận máy, nếu nhận luôn")
    ma_pin: str | None = None


class NhanMay(MoHinh):
    ten_dang_nhap: str = Field(min_length=1)
    ma_pin: str | None = None
    mat_khau: MatKhau | None = None


class MaPin(MoHinh):
    ma_pin: str = Field(min_length=1)


class DoiMatKhau(MoHinh):
    mat_khau_cu: MatKhau
    mat_khau_moi: MatKhau


class DoiPin(MoHinh):
    mat_khau: MatKhau
    ma_pin_moi: str = Field(min_length=1)


@router.post("/auth/dang-nhap")
def dang_nhap(body: DangNhap, conn=Depends(ket_noi)):
    token, ng = dn.dang_nhap(conn, body.ten_dang_nhap, body.mat_khau)
    return {"token": token, **dn.thong_tin_nguoi_goi(conn, ng)}


@router.post("/auth/may")
def mo_may(body: MoMay, conn=Depends(ket_noi)):
    token, ng = dn.mo_may(conn, body.may, body.ma_dinh_danh, body.mat_khau)
    if body.nguoi_truc:
        ng = dn.nhan_may(conn, ng, body.nguoi_truc, body.ma_pin, None)
    kq = {"token": token, **dn.thong_tin_nguoi_goi(conn, ng)}
    if ng.loai_may != "Chấm công":
        kq["coTheTruc"] = dn.nguoi_co_the_truc(conn, ng)
    return kq


@router.get("/auth/toi")
def toi(conn=Depends(ket_noi), ng: NguoiGoi = Depends(nguoi_goi)):
    return dn.thong_tin_nguoi_goi(conn, ng)


@router.get("/auth/may/co-the-truc")
def co_the_truc(conn=Depends(ket_noi), ng: NguoiGoi = Depends(nguoi_goi)):
    return dn.nguoi_co_the_truc(conn, ng)


@router.post("/auth/may/nhan-may")
def nhan_may(body: NhanMay, conn=Depends(ket_noi), ng: NguoiGoi = Depends(nguoi_goi)):
    return dn.thong_tin_nguoi_goi(conn, dn.nhan_may(conn, ng, body.ten_dang_nhap, body.ma_pin, body.mat_khau))


@router.post("/auth/may/giao-may")
def giao_may(conn=Depends(ket_noi), ng: NguoiGoi = Depends(nguoi_goi)):
    dn.giao_may(conn, ng)
    return {"ok": True}


@router.post("/auth/mo-khoa")
def mo_khoa(body: MaPin, conn=Depends(ket_noi), ng: NguoiGoi = Depends(nguoi_goi)):
    dn.mo_khoa(conn, ng, body.ma_pin)
    return {"ok": True}


@router.post("/auth/doi-mat-khau")
def doi_mat_khau(body: DoiMatKhau, conn=Depends(ket_noi), ng: NguoiGoi = Depends(nguoi_goi)):
    return {"ok": True, "token": dn.doi_mat_khau(conn, ng, body.mat_khau_cu, body.mat_khau_moi)}


@router.post("/auth/doi-pin")
def doi_pin(body: DoiPin, conn=Depends(ket_noi), ng: NguoiGoi = Depends(nguoi_goi)):
    dn.doi_pin(conn, ng, body.mat_khau, body.ma_pin_moi)
    return {"ok": True}


@router.post("/auth/dang-xuat")
def dang_xuat(_: NguoiGoi = Depends(nguoi_goi)):
    """Token không lưu ở máy chủ: màn hình xóa token là xong (giao máy dùng /auth/may/giao-may)."""
    return {"ok": True}


# --------------------------------------------------------------------------- F1.0.2 tài khoản và phân quyền
MaVaiTro = Literal["CHU_QUAN", "QUAN_LY_CA", "THU_NGAN", "PHUC_VU", "BEP_BAR", "KHO"]


class TaiKhoanMoi(MoHinh):
    nhan_vien_id: int
    ten_dang_nhap: str | None = None
    mat_khau_tam: MatKhau
    ma_pin_tam: str | None = None
    vai_tro: list[MaVaiTro] = Field(min_length=1)
    quyen_bep_truong: bool = False


class VaiTro(MoHinh):
    vai_tro: list[MaVaiTro] = Field(min_length=1)
    quyen_bep_truong: bool = False


class LyDo(MoHinh):
    ly_do: str | None = None


class DatLai(MoHinh):
    mat_khau_moi: MatKhau | None = None
    ma_pin_moi: str | None = None


class TaiKhoanMay(MoHinh):
    phut_tu_khoa: int | None = Field(None, gt=0)
    cach_doi_nguoi_truc: Literal["PIN cá nhân", "Mật khẩu cá nhân"] | None = None
    vi_tri_nhan_may: list[int] | None = Field(None, min_length=1)


class ThietBiMoi(MoHinh):
    ma: str = Field(min_length=1)
    ten: str = Field(min_length=1)
    ma_dinh_danh: str = Field(min_length=1)
    tai_khoan_id: int


class ThietBiSua(MoHinh):
    ten: ChuoiCo | None = None
    ma_dinh_danh: ChuoiCo | None = None
    dang_dung: bool | None = None


def _tk(conn, id_: int) -> dict:
    kq = dm.tai_khoan(conn, id_)
    if not kq:
        raise khong_tim_thay("tài khoản")
    return kq[0]


@router.get("/quan-tri/tai-khoan")
def ds_tai_khoan(loai: str | None = None, trang: Trang = 1, so_dong: SoDong = 50, conn=Depends(ket_noi), _=Depends(CHU_QUAN)):
    ds = [t for t in dm.tai_khoan(conn) if not loai or t["loai"] == loai]
    return danh_sach(ds, trang, so_dong, vaiTro=[{"ma": r["ma"], "ten": r["ten"], "heThongCon": r["he_thong_con"],
                                          "gioiHanCa": bool(r["gioi_han_ca"])}
                                         for r in nhieu(conn, "SELECT * FROM vai_tro ORDER BY id")])


@router.get("/quan-tri/tai-khoan/{id_}")
def xem_tai_khoan(id_: int, conn=Depends(ket_noi), _=Depends(CHU_QUAN)):
    return _tk(conn, id_)


@router.post("/quan-tri/tai-khoan", status_code=201)
def them_tai_khoan(body: TaiKhoanMoi, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    return _tk(conn, dm.them_tai_khoan(conn, ng, body.model_dump()))


@router.put("/quan-tri/tai-khoan/{id_}/vai-tro")
def doi_vai_tro(id_: int, body: VaiTro, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dm.doi_vai_tro(conn, ng, id_, body.vai_tro, body.quyen_bep_truong)
    return _tk(conn, id_)


@router.post("/quan-tri/tai-khoan/{id_}/khoa")
def khoa_tai_khoan(id_: int, body: LyDo | None = None, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dm.khoa(conn, ng, id_, True, (body or LyDo()).ly_do)
    return _tk(conn, id_)


@router.post("/quan-tri/tai-khoan/{id_}/mo-khoa")
def mo_khoa_tai_khoan(id_: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dm.khoa(conn, ng, id_, False, None)
    return _tk(conn, id_)


@router.post("/quan-tri/tai-khoan/{id_}/dat-lai")
def dat_lai(id_: int, body: DatLai, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dm.dat_lai(conn, ng, id_, body.mat_khau_moi, body.ma_pin_moi)
    return _tk(conn, id_)


@router.patch("/quan-tri/tai-khoan-may/{id_}")
def sua_tai_khoan_may(id_: int, body: TaiKhoanMay, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dm.sua_tai_khoan_may(conn, ng, id_, body.model_dump(exclude_unset=True))
    return _tk(conn, id_)


@router.post("/quan-tri/thiet-bi", status_code=201)
def them_thiet_bi(body: ThietBiMoi, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dm.them_thiet_bi(conn, ng, body.model_dump())
    return _tk(conn, body.tai_khoan_id)


@router.patch("/quan-tri/thiet-bi/{id_}")
def sua_thiet_bi(id_: int, body: ThietBiSua, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dm.sua_thiet_bi(conn, ng, id_, body.model_dump(exclude_unset=True))
    from app.chung.ket_noi import gia_tri
    return _tk(conn, gia_tri(conn, "SELECT tai_khoan_id FROM thiet_bi WHERE id = ?", (id_,)))


# --------------------------------------------------------------------------- F1.0.3 khu vực và bàn
class KhuVucMoi(MoHinh):
    ma: str = Field(min_length=1)
    ten: str = Field(min_length=1)
    loai_xep: Literal["Thường", "VIP"]
    la_phong_rieng: bool = False
    tien_to_ma_ban: str = Field(min_length=1, max_length=3)


class KhuVucSua(MoHinh):
    ten: ChuoiCo | None = None
    loai_xep: Literal["Thường", "VIP"] | None = None
    la_phong_rieng: bool | None = None
    dang_dung: bool | None = None


class BanMoi(MoHinh):
    khu_vuc_id: int
    so_cho: int = Field(gt=0)
    ma: ChuoiCo | None = None


class BanSua(MoHinh):
    so_cho: int | None = Field(None, gt=0)
    khu_vuc_id: int | None = None
    dang_dung: bool | None = None


class LienKe(MoHinh):
    ban_ids: list[int]


def _khu_vuc(conn) -> list[dict]:
    return [{"id": r["id"], "ma": r["ma"], "ten": r["ten"], "loaiXep": r["loai_xep"], "laPhongRieng": bool(r["la_phong_rieng"]),
             "tienToMaBan": r["tien_to_ma_ban"], "dangDung": bool(r["dang_dung"]), "soBan": r["so_ban"]}
            for r in nhieu(conn, "SELECT k.*, (SELECT count(*) FROM ban b WHERE b.khu_vuc_id = k.id AND b.dang_dung = 1)"
                                 " AS so_ban FROM khu_vuc k ORDER BY k.id")]


def _ban_qt(conn, khu_vuc_id: int | None = None, ban_id: int | None = None) -> list[dict]:
    dk, ts = [], []
    if khu_vuc_id is not None:
        dk.append("b.khu_vuc_id = ?"); ts.append(khu_vuc_id)
    if ban_id is not None:
        dk.append("b.id = ?"); ts.append(ban_id)
    ds = nhieu(conn, "SELECT b.*, k.ten AS ten_khu FROM ban b JOIN khu_vuc k ON k.id = b.khu_vuc_id"
                     + (" WHERE " + " AND ".join(dk) if dk else "") + " ORDER BY b.khu_vuc_id, b.ma", ts)
    return [{"id": b["id"], "ma": b["ma"], "khuVuc": {"id": b["khu_vuc_id"], "ten": b["ten_khu"]}, "soCho": b["so_cho"],
             "maQr": b["ma_qr"], "trangThai": b["trang_thai"], "dangDung": bool(b["dang_dung"]),
             "lienKe": [r["ma"] for r in nhieu(conn, "SELECT b2.ma FROM v_ban_lien_ke k JOIN ban b2 ON b2.id = k.ban_lien_ke_id"
                                                     " WHERE k.ban_id = ? ORDER BY b2.ma", (b["id"],))]} for b in ds]


@router.get("/quan-tri/khu-vuc")
def ds_khu_vuc(conn=Depends(ket_noi), _=Depends(CHU_QUAN)):
    return _khu_vuc(conn)


@router.post("/quan-tri/khu-vuc", status_code=201)
def them_khu_vuc(body: KhuVucMoi, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    id_ = dm.them_khu_vuc(conn, ng, body.model_dump())
    return next(k for k in _khu_vuc(conn) if k["id"] == id_)


@router.patch("/quan-tri/khu-vuc/{id_}")
def sua_khu_vuc(id_: int, body: KhuVucSua, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dm.sua_khu_vuc(conn, ng, id_, body.model_dump(exclude_unset=True))
    return next(k for k in _khu_vuc(conn) if k["id"] == id_)


@router.get("/quan-tri/ban")
def ds_ban_qt(khu_vuc_id: int | None = Query(None, alias="khuVucId"), conn=Depends(ket_noi), _=Depends(CHU_QUAN)):
    return _ban_qt(conn, khu_vuc_id)


@router.post("/quan-tri/ban", status_code=201)
def them_ban(body: BanMoi, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    b = _ban_qt(conn, ban_id=dm.them_ban(conn, ng, body.model_dump()))[0]
    return {**b, "canhBao": dm.canh_bao_ma_ban(conn, b["id"])}


@router.patch("/quan-tri/ban/{id_}")
def sua_ban(id_: int, body: BanSua, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dm.sua_ban(conn, ng, id_, body.model_dump(exclude_unset=True))
    return _ban_qt(conn, ban_id=id_)[0]


@router.post("/quan-tri/ban/{id_}/doi-ma-qr")
def doi_ma_qr(id_: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dm.doi_ma_qr(conn, ng, id_)
    return _ban_qt(conn, ban_id=id_)[0]


@router.put("/quan-tri/ban/{id_}/lien-ke")
def doi_lien_ke(id_: int, body: LienKe, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dm.doi_lien_ke(conn, ng, id_, body.ban_ids)
    return _ban_qt(conn, ban_id=id_)[0]


# --------------------------------------------------------------------------- F1.0.4 ca làm việc và định biên
class CaMoi(MoHinh):
    ma: str = Field(min_length=1)
    ten: str = Field(min_length=1)
    gio_bat_dau: str = Field(pattern=GIO)
    gio_ket_thuc: str = Field(pattern=GIO)
    vi_tri_id: int | None = None
    co_ds_dong_quan: bool = False


class CaSua(MoHinh):
    ten: ChuoiCo | None = None
    gio_bat_dau: str | None = Field(None, pattern=GIO)
    gio_ket_thuc: str | None = Field(None, pattern=GIO)
    co_ds_dong_quan: bool | None = None


class DongDinhBien(MoHinh):
    ca_lam_viec_id: int
    vi_tri_id: int
    loai_ngay: Literal["Thường", "Cuối tuần"]
    so_toi_thieu: int = Field(ge=0)


class DinhBien(MoHinh):
    dong: list[DongDinhBien] = Field(min_length=1)


@router.get("/quan-tri/ca-lam-viec")
def ds_ca(conn=Depends(ket_noi), _=Depends(CHU_QUAN)):
    return dm.ca_lam_viec(conn)


@router.post("/quan-tri/ca-lam-viec", status_code=201)
def them_ca(body: CaMoi, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    id_ = dm.them_ca(conn, ng, body.model_dump())
    return next(c for c in dm.ca_lam_viec(conn) if c["id"] == id_)


@router.patch("/quan-tri/ca-lam-viec/{id_}")
def sua_ca(id_: int, body: CaSua, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dm.sua_ca(conn, ng, id_, body.model_dump(exclude_unset=True))
    return next(c for c in dm.ca_lam_viec(conn) if c["id"] == id_)


@router.put("/quan-tri/dinh-bien")
def ghi_dinh_bien(body: DinhBien, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dm.ghi_dinh_bien(conn, ng, [d.model_dump() for d in body.dong])
    return dm.ca_lam_viec(conn)


# --------------------------------------------------------------------------- F1.0.5 phương thức thanh toán
def _kiem_so_tai_khoan(v: str) -> str:
    """Sai số tài khoản thì khách chuyển nhầm tiền: bỏ khoảng trắng gõ xen, còn lại phải toàn chữ số."""
    so = v.replace(" ", "")
    if not re.fullmatch(r"[0-9]{6,19}", so):
        raise ValueError("Số tài khoản chỉ gồm chữ số, từ 6 đến 19 số")
    return so


SoTaiKhoan = Annotated[str, AfterValidator(_kiem_so_tai_khoan)]


class PhuongThuc(MoHinh):
    ma: ChuoiCo | None = None
    ten: ChuoiCo | None = None
    la_tien_mat: bool | None = None
    bat_buoc_ma_gd: bool | None = None
    ngan_hang: str | None = None
    so_tai_khoan: SoTaiKhoan | None = None
    chu_tai_khoan: str | None = None
    mau_noi_dung_ck: str | None = None
    hien_tren_man_tt: bool | None = None
    dang_dung: bool | None = None


@router.get("/quan-tri/phuong-thuc-tt")
def ds_phuong_thuc(conn=Depends(ket_noi), _=Depends(CHU_QUAN)):
    return dm.phuong_thuc(conn)


@router.post("/quan-tri/phuong-thuc-tt", status_code=201)
def them_phuong_thuc(body: PhuongThuc, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    d = body.model_dump(exclude_unset=True)
    if not d.get("ma") or not d.get("ten"):
        from app.chung.loi import khong_hop_le
        raise khong_hop_le("Nhập mã và tên phương thức")
    id_ = dm.ghi_phuong_thuc(conn, ng, None, d)
    return next(p for p in dm.phuong_thuc(conn) if p["id"] == id_)


@router.patch("/quan-tri/phuong-thuc-tt/{id_}")
def sua_phuong_thuc(id_: int, body: PhuongThuc, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dm.ghi_phuong_thuc(conn, ng, id_, body.model_dump(exclude_unset=True))
    return next(p for p in dm.phuong_thuc(conn) if p["id"] == id_)


# --------------------------------------------------------------------------- F1.0.6 tham số
class GiaTri(MoHinh):
    gia_tri: str = Field(min_length=1)


class DongThamSo(GiaTri):
    ma: str = Field(pattern=r"^[A-Z_]+$")


class NhieuThamSo(MoHinh):
    dong: list[DongThamSo] = Field(min_length=1)


@router.get("/quan-tri/tham-so/nhat-ky")
def nhat_ky_tham_so(conn=Depends(ket_noi), _=Depends(CHU_QUAN)):
    return {"duLieu": dm.nhat_ky_tham_so(conn)}


@router.put("/quan-tri/tham-so")
def sua_nhieu_tham_so(body: NhieuThamSo, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    """Màn F1.0.6 lưu nhiều ô một lần: một ô sai thì không ô nào được lưu."""
    dm.sua_tham_so(conn, ng, {d.ma: d.gia_tri for d in body.dong})
    return dm.tham_so(conn)


@router.get("/quan-tri/tham-so")
def ds_tham_so(conn=Depends(ket_noi), _=Depends(CHU_QUAN)):
    return dm.tham_so(conn)


@router.put("/quan-tri/tham-so/{ma}")
def sua_tham_so(body: GiaTri, ma: str = Path(pattern=r"^[A-Z_]+$"), conn=Depends(ket_noi),
                ng: NguoiGoi = Depends(CHU_QUAN)):
    dm.sua_tham_so(conn, ng, {ma: body.gia_tri})
    return next(t for t in dm.tham_so(conn) if t["ma"] == ma)
