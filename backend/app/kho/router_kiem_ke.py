"""F1.4.10 Kiểm kê, F1.4.15 Phiếu điều chỉnh – đường dẫn API (thiết kế backend 9.11, 9.16)."""
from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, Query
from pydantic import Field

from app.chung.ket_noi import ket_noi, nhieu
from app.chung.kieu import MaLo, MoHinh, Ngay, danh_sach
from app.chung.loi import khong_tim_thay
from app.chung.xac_thuc import NguoiGoi, yeu_cau_quyen
from app.kho import dich_vu_dieu_chinh as dc, dich_vu_kiem_ke as kk

router = APIRouter(tags=["F1.4 Kho"])
XEM_KK = yeu_cau_quyen("MAY_KHO", "MAY_BAR", "QUAN_LY_CA", "CHU_QUAN", "DONG_QUAN:Kiểm kê")
DEM = yeu_cau_quyen("MAY_KHO", "MAY_BAR", "QUAN_LY_CA", "DONG_QUAN:Kiểm kê")
DUYET = yeu_cau_quyen("QUAN_LY_CA", "CHU_QUAN", "DONG_QUAN:Duyệt và chốt báo cáo")
RA_SOAT = yeu_cau_quyen("MAY_KHO", "QUAN_LY_CA", "CHU_QUAN", "DONG_QUAN:Duyệt và chốt báo cáo")
XEM_DC = yeu_cau_quyen("MAY_KHO", "QUAN_LY_CA", "CHU_QUAN")
KHO = yeu_cau_quyen("MAY_KHO")


class BienBanMoi(MoHinh):
    loai: Literal["Cuối ngày", "Toàn bộ", "Giữa ca"]
    ngay_kd: Ngay | None = None


class DongDem(MoHinh):
    nguyen_lieu_id: int
    ma_lo: MaLo | None = None
    so_thuc_te: float = Field(ge=0)
    ly_do: str | None = None


class NhapSoDem(MoHinh):
    dong: list[DongDem]


class LyDo(MoHinh):
    ly_do: str = Field(min_length=1)


def _bb(conn, bb_id: int, nguoi: NguoiGoi, loc: str = "tat-ca") -> dict:
    kq = kk.bien_ban(conn, bb_id, nguoi, loc)
    if kq is None:
        raise khong_tim_thay("biên bản kiểm kê")
    return kq


@router.get("/kho/kiem-ke")
def ds_bien_ban(ngay_kd: Ngay | None = Query(None, alias="ngayKd"), loai: str | None = None, trang: int = 1,
                so_dong: int = Query(50, alias="soDong"), conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(XEM_KK)):
    ids = [r["id"] for r in nhieu(conn, "SELECT id FROM bien_ban_kiem_ke WHERE (? IS NULL OR ngay_kd = ?)"
                                        " AND (? IS NULL OR loai = ?) ORDER BY thoi_diem_bat_dau DESC",
                                  (ngay_kd, ngay_kd, loai, loai))]
    return danh_sach([kk.bien_ban(conn, i, nguoi, kem_dong=False) for i in ids], trang, so_dong)


@router.get("/kho/kiem-ke/{bb_id}")
def xem_bien_ban(bb_id: int, loc: Literal["tat-ca", "co-chenh-lech", "cho-toi-duyet", "cho-chu-quan", "da-duyet"] = "tat-ca",
                 conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(XEM_KK)):
    return _bb(conn, bb_id, nguoi, loc)


@router.post("/kho/kiem-ke", status_code=201)
def lap_bien_ban(body: BienBanMoi, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(DEM)):
    bb_id = kk.lap(conn, nguoi, body.loai, body.ngay_kd)
    return {**_bb(conn, bb_id, nguoi), "danhSachCanDem": kk.danh_sach_can_dem(conn, body.loai)}


@router.get("/kho/kiem-ke/{bb_id}/can-dem")
def can_dem(bb_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(DEM)):
    """Mặt hàng cần đếm của biên bản đang làm dở; biên bản Giữa ca trả mọi mặt hàng để người đếm tự chọn."""
    loai = _bb(conn, bb_id, nguoi)["loai"]
    return kk.danh_sach_can_dem(conn, "Toàn bộ" if loai == "Giữa ca" else loai)


@router.put("/kho/kiem-ke/{bb_id}/dong")
def nhap_so_dem(bb_id: int, body: NhapSoDem, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(DEM)):
    kk.nhap_so_dem(conn, nguoi, bb_id, [d.model_dump() for d in body.dong])
    return _bb(conn, bb_id, nguoi)


@router.post("/kho/kiem-ke/dong/{dong_id}/duyet")
def duyet_dong(dong_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(DUYET)):
    kk.duyet(conn, nguoi, dong_id)
    bb = conn.execute("SELECT bien_ban_kiem_ke_id FROM dong_kiem_ke WHERE id = ?", (dong_id,)).fetchone()[0]
    return next(d for d in _bb(conn, bb, nguoi)["dong"] if d["id"] == dong_id)


@router.post("/kho/kiem-ke/dong/{dong_id}/tu-choi")
def tu_choi_dong(dong_id: int, body: LyDo, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(DUYET)):
    kk.tu_choi(conn, nguoi, dong_id, body.ly_do)
    bb = conn.execute("SELECT bien_ban_kiem_ke_id FROM dong_kiem_ke WHERE id = ?", (dong_id,)).fetchone()[0]
    return next(d for d in _bb(conn, bb, nguoi)["dong"] if d["id"] == dong_id)


@router.post("/kho/kiem-ke/{bb_id}/ra-soat")
def ra_soat(bb_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(RA_SOAT)):
    kk.ra_soat(conn, nguoi, bb_id)
    return _bb(conn, bb_id, nguoi)


# ---------------------------------------------------------------- 9.16 phiếu điều chỉnh
class DongDieuChinh(MoHinh):
    dong_nhap_id: int | None = None
    dong_xuat_id: int | None = None
    so_luong_sau: float | None = Field(None, ge=0)
    don_gia_sau: float | None = Field(None, ge=0)
    ly_do: str | None = None


class PhieuDieuChinh(MoHinh):
    loai: Literal["Sửa phiếu nhập", "Sửa phiếu xuất"]
    phieu_nhap_id: int | None = None
    phieu_xuat_id: int | None = None
    ly_do: str = Field(min_length=1)
    dong: list[DongDieuChinh]


class PhieuDieuChinhSua(MoHinh):
    ly_do: str = Field(min_length=1)
    dong: list[DongDieuChinh]


def _dc(conn, pid: int, nguoi: NguoiGoi) -> dict:
    kq = dc.phieu(conn, pid, nguoi)
    if kq is None:
        raise khong_tim_thay("phiếu điều chỉnh")
    return kq


@router.get("/kho/phieu-dieu-chinh")
def ds_dieu_chinh(loai: str | None = None, trang_thai: str | None = Query(None, alias="trangThai"),
                  ngay_kd: Ngay | None = Query(None, alias="ngayKd"), trang: int = 1, so_dong: int = Query(50, alias="soDong"),
                  conn=Depends(ket_noi), _=Depends(XEM_DC)):
    ids = [r["id"] for r in nhieu(conn, "SELECT id FROM phieu_dieu_chinh WHERE (? IS NULL OR loai = ?)"
                                        " AND (? IS NULL OR trang_thai = ?) AND (? IS NULL OR ngay_kd = ?) ORDER BY thoi_diem DESC",
                                  (loai, loai, trang_thai, trang_thai, ngay_kd, ngay_kd))]
    return danh_sach([dc.phieu(conn, i, kem_dong=False) for i in ids], trang, so_dong)


@router.get("/kho/phieu-dieu-chinh/chung-tu-goc")
def chung_tu_goc(loai: Literal["phieu-nhap", "phieu-xuat"], tu_khoa: str | None = Query(None, alias="tuKhoa"),
                 conn=Depends(ket_noi), _=Depends(KHO)):
    from app.chung.kieu import khop
    return {"duLieu": [c for c in dc.chung_tu_goc(conn, loai) if khop(tu_khoa, c["so"], *[d["ten"] for d in c["dong"]])]}


@router.get("/kho/phieu-dieu-chinh/{pid}")
def xem_dieu_chinh(pid: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(XEM_DC)):
    return _dc(conn, pid, nguoi)


@router.post("/kho/phieu-dieu-chinh", status_code=201)
def lap_dieu_chinh(body: PhieuDieuChinh, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(KHO)):
    return _dc(conn, dc.lap(conn, nguoi, body.model_dump()), nguoi)


@router.put("/kho/phieu-dieu-chinh/{pid}")
def sua_dieu_chinh(pid: int, body: PhieuDieuChinhSua, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(KHO)):
    dc.sua(conn, nguoi, pid, body.model_dump())
    return _dc(conn, pid, nguoi)


@router.delete("/kho/phieu-dieu-chinh/{pid}", status_code=204)
def xoa_dieu_chinh(pid: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(KHO)):
    dc.xoa(conn, nguoi, pid)


@router.post("/kho/phieu-dieu-chinh/{pid}/ghi-so")
def ghi_so(pid: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(KHO)):
    kq = dc.ghi_so(conn, nguoi, pid)
    return {**_dc(conn, pid, nguoi), **kq}
