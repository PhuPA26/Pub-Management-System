"""F1.4.1, F1.4.2 – đường dẫn API (thiết kế backend 9.1, 9.2)."""
from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, Query
from pydantic import Field

from app.chung.ket_noi import ket_noi
from app.chung.kieu import ChuoiCo, MoHinh, SdtNhaCungCap, danh_sach, dem_theo, khop
from app.chung.loi import khong_tim_thay
from app.chung.xac_thuc import NguoiGoi, yeu_cau_quyen
from app.kho import dich_vu_danh_muc as dv, truy_van

router = APIRouter(tags=["F1.4 Kho"])
DA_DANG_NHAP = yeu_cau_quyen("DA_DANG_NHAP")
KHO = yeu_cau_quyen("MAY_KHO")
XEM_NL = yeu_cau_quyen("NHAN_VIEN", "MAY_KHO", "MAY_BEP", "MAY_BAR")       # bếp, bar cần để lập đề nghị nhập (F1.4.3)
XEM_NCC = yeu_cau_quyen("MAY_KHO", "QUAN_LY_CA", "CHU_QUAN")
LoaiNL = Literal["Tươi trong ngày", "Có hạn sử dụng", "Vật tư"]


class QuyDoi(MoHinh):
    dvt_nhap: str = Field(min_length=1)
    he_so: float = Field(gt=0)


class NguyenLieuMoi(MoHinh):
    ma: str = Field(min_length=1)
    ten: str = Field(min_length=1)
    loai: LoaiNL
    dvt_kho: str = Field(min_length=1)
    ton_toi_thieu: float | None = Field(None, ge=0)
    nguong_can_han_ngay: int | None = Field(None, ge=0)
    kiem_ke_hang_ngay: bool = False
    quy_doi: list[QuyDoi] = []


class NguyenLieuSua(MoHinh):
    ten: ChuoiCo | None = None
    loai: LoaiNL | None = None
    dvt_kho: str | None = None
    ton_toi_thieu: float | None = Field(None, ge=0)
    nguong_can_han_ngay: int | None = Field(None, ge=0)
    kiem_ke_hang_ngay: bool | None = None
    dang_dung: bool | None = None
    quy_doi: list[QuyDoi] | None = None


def _nl(conn, nl_id: int) -> dict:
    kq = truy_van.nguyen_lieu_chi_tiet(conn, nl_id)
    if kq is None:
        raise khong_tim_thay("nguyên liệu")
    return kq


@router.get("/kho/nguyen-lieu")
def ds_nguyen_lieu(loai: str | None = None, dang_dung: bool | None = Query(True, alias="dangDung"),
                   tu_khoa: str | None = Query(None, alias="tuKhoa"), trang: int = 1, so_dong: int = Query(50, alias="soDong"),
                   conn=Depends(ket_noi), _=Depends(XEM_NL)):
    tat_ca = [n for n in truy_van.nguyen_lieu(conn, dang_dung=dang_dung) if khop(tu_khoa, n["ma"], n["ten"])]
    return danh_sach([n for n in tat_ca if not loai or n["loai"] == loai], trang, so_dong,
                     demTheo=dem_theo(tat_ca, "loai"))


@router.get("/kho/nguyen-lieu/{nl_id}")
def xem_nguyen_lieu(nl_id: int, conn=Depends(ket_noi), _=Depends(XEM_NL)):
    return _nl(conn, nl_id)


@router.post("/kho/nguyen-lieu", status_code=201)
def them_nguyen_lieu(body: NguyenLieuMoi, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(KHO)):
    id_, canh_bao = dv.them_nguyen_lieu(conn, nguoi, body.model_dump())
    return {**_nl(conn, id_), "canhBao": canh_bao}


@router.patch("/kho/nguyen-lieu/{nl_id}")
def sua_nguyen_lieu(nl_id: int, body: NguyenLieuSua, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(KHO)):
    canh_bao = dv.sua_nguyen_lieu(conn, nguoi, nl_id, body.model_dump(exclude_unset=True))
    return {**_nl(conn, nl_id), "canhBao": canh_bao}


class NccMoi(MoHinh):
    ma: str = Field(min_length=1)
    ten: str = Field(min_length=1)
    sdt: SdtNhaCungCap | None = None
    dia_chi: str | None = None
    nguoi_lien_he: str | None = None
    ghi_chu: str | None = None
    mat_hang: list[int] = []


class NccSua(MoHinh):
    ten: ChuoiCo | None = None
    sdt: SdtNhaCungCap | None = None
    dia_chi: str | None = None
    nguoi_lien_he: str | None = None
    ghi_chu: str | None = None
    mat_hang: list[int] | None = None


def _ncc(conn, ncc_id: int) -> dict:
    kq = truy_van.nha_cung_cap(conn, ncc_id, kem_phieu=True)
    if not kq:
        raise khong_tim_thay("nhà cung cấp")
    return kq[0]


@router.get("/kho/nha-cung-cap")
def ds_ncc(dang_dung: bool | None = Query(None, alias="dangDung"), tu_khoa: str | None = Query(None, alias="tuKhoa"),
           trang: int = 1, so_dong: int = Query(50, alias="soDong"), conn=Depends(ket_noi), _=Depends(XEM_NCC)):
    ds = [n for n in truy_van.nha_cung_cap(conn, dang_dung=dang_dung)
          if khop(tu_khoa, n["ten"], n["sdt"], *[m["ten"] for m in n["matHang"]])]
    return danh_sach(ds, trang, so_dong)


@router.get("/kho/nha-cung-cap/{ncc_id}")
def xem_ncc(ncc_id: int, conn=Depends(ket_noi), _=Depends(XEM_NCC)):
    return _ncc(conn, ncc_id)


@router.post("/kho/nha-cung-cap", status_code=201)
def them_ncc(body: NccMoi, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(KHO)):
    return _ncc(conn, dv.them_ncc(conn, nguoi, body.model_dump()))


@router.patch("/kho/nha-cung-cap/{ncc_id}")
def sua_ncc(ncc_id: int, body: NccSua, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(KHO)):
    dv.sua_ncc(conn, nguoi, ncc_id, body.model_dump(exclude_unset=True))
    return _ncc(conn, ncc_id)


@router.post("/kho/nha-cung-cap/{ncc_id}/ngung-giao-dich")
def ngung_ncc(ncc_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(KHO)):
    dv.sua_ncc(conn, nguoi, ncc_id, {"dang_dung": False})
    return _ncc(conn, ncc_id)


@router.post("/kho/nha-cung-cap/{ncc_id}/giao-dich-lai")
def mo_lai_ncc(ncc_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(KHO)):
    dv.sua_ncc(conn, nguoi, ncc_id, {"dang_dung": True})
    return _ncc(conn, ncc_id)
