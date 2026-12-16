"""F1.4.3 Đề nghị nhập, F1.4.4 Phiếu nhập – đường dẫn API (thiết kế backend 9.3, 9.4)."""
from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, Query
from pydantic import Field

from app.chung import dong_ho
from app.chung.ket_noi import ket_noi, nhieu
from app.chung.kieu import MaLo, MoHinh, danh_sach
from app.chung.loi import khong_tim_thay
from app.chung.xac_thuc import NguoiGoi, yeu_cau_quyen
from app.kho import dich_vu_nhap as dv, truy_van

router = APIRouter(tags=["F1.4 Kho"])
XEM_DN = yeu_cau_quyen("MAY_KHO", "MAY_BEP", "MAY_BAR", "BEP_TRUONG", "QUAN_LY_CA")
LAP_DN = yeu_cau_quyen("MAY_BEP", "MAY_BAR", "BEP_TRUONG", "MAY_KHO")
KHO = yeu_cau_quyen("MAY_KHO")
XEM_PN = yeu_cau_quyen("MAY_KHO", "MAY_BEP", "MAY_BAR", "QUAN_LY_CA", "CHU_QUAN")
NGAY = r"^\d{4}-\d{2}-\d{2}$"


class DongDeNghi(MoHinh):
    nguyen_lieu_id: int
    so_luong: float = Field(gt=0)
    ghi_chu: str | None = None


class DeNghi(MoHinh):
    ngay_can_hang: str = Field(pattern=NGAY)
    ghi_chu: str | None = None
    dong: list[DongDeNghi]


class LyDo(MoHinh):
    ly_do: str = Field(min_length=1)


def _dn(conn, dn_id: int, nguoi: NguoiGoi) -> dict:
    kq = truy_van.de_nghi(conn, dn_id, nguoi)
    if kq is None:
        raise khong_tim_thay("đề nghị nhập")
    return kq


@router.get("/kho/de-nghi-nhap")
def ds_de_nghi(trang_thai: str | None = Query(None, alias="trangThai"), cua_toi: bool = Query(False, alias="cuaToi"),
               trang: int = 1, so_dong: int = Query(50, alias="soDong"), conn=Depends(ket_noi),
               nguoi: NguoiGoi = Depends(XEM_DN)):
    ids = [r["id"] for r in nhieu(conn, "SELECT id FROM phieu_de_nghi_nhap WHERE (? IS NULL OR trang_thai = ?)"
                                        " AND (? = 0 OR nguoi_lap_id = ?) ORDER BY thoi_diem_lap DESC",
                                  (trang_thai, trang_thai, int(cua_toi), nguoi.nhan_vien_id))]
    return danh_sach([truy_van.de_nghi(conn, i, kem_dong=False) for i in ids], trang, so_dong)


@router.get("/kho/de-nghi-nhap/{dn_id}")
def xem_de_nghi(dn_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(XEM_DN)):
    return _dn(conn, dn_id, nguoi)


@router.post("/kho/de-nghi-nhap", status_code=201)
def lap_de_nghi(body: DeNghi, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(LAP_DN)):
    return _dn(conn, dv.lap_de_nghi(conn, nguoi, body.model_dump()), nguoi)


@router.put("/kho/de-nghi-nhap/{dn_id}")
def sua_de_nghi(dn_id: int, body: DeNghi, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(LAP_DN)):
    dv.sua_de_nghi(conn, nguoi, dn_id, body.model_dump())
    return _dn(conn, dn_id, nguoi)


@router.post("/kho/de-nghi-nhap/{dn_id}/rut-lai")
def rut_de_nghi(dn_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(LAP_DN)):
    dv.doi_trang_thai_de_nghi(conn, nguoi, dn_id, "rut-lai")
    return _dn(conn, dn_id, nguoi)


@router.post("/kho/de-nghi-nhap/{dn_id}/huy")
def huy_de_nghi(dn_id: int, body: LyDo, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(KHO)):
    dv.doi_trang_thai_de_nghi(conn, nguoi, dn_id, "huy", body.ly_do)
    return _dn(conn, dn_id, nguoi)


@router.post("/kho/de-nghi-nhap/{dn_id}/da-dat-hang")
def da_dat_hang(dn_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(KHO)):
    dv.doi_trang_thai_de_nghi(conn, nguoi, dn_id, "da-dat-hang")
    return _dn(conn, dn_id, nguoi)


# ---------------------------------------------------------------- phiếu nhập
class DongNhap(MoHinh):
    id: int | None = None
    nguyen_lieu_id: int
    dvt_nhap: str = Field(min_length=1)
    so_luong_giao: float = Field(gt=0)
    so_luong_tra_lai: float = Field(0, ge=0)
    don_gia: int = Field(ge=0)
    ma_lo: MaLo | None = None
    han_su_dung: str | None = Field(None, pattern=NGAY)
    ngay_san_xuat: str | None = Field(None, pattern=NGAY)
    ghi_chu: str | None = None


class PhieuNhap(MoHinh):
    nha_cung_cap_id: int
    phieu_de_nghi_nhap_id: int | None = None
    so_phieu_giao: str | None = None
    ghi_chu: str | None = None
    dong: list[DongNhap]


class XacNhanNhan(MoHinh):
    ket_qua: Literal["Đủ", "Thiếu hoặc hỏng"]
    ghi_chu: str | None = None
    dong_ids: list[int] | None = None


def _pn(conn, phieu_id: int, nguoi: NguoiGoi) -> dict:
    kq = truy_van.phieu_nhap(conn, phieu_id, nguoi)
    if kq is None:
        raise khong_tim_thay("phiếu nhập")
    return kq


@router.get("/kho/phieu-nhap")
def ds_phieu_nhap(ngay_kd: str | None = Query(None, alias="ngayKd"), trang_thai: str | None = Query(None, alias="trangThai"),
                  nha_cung_cap_id: int | None = Query(None, alias="nhaCungCapId"),
                  cho_nhan_hang: bool = Query(False, alias="choNhanHang"), trang: int = 1,
                  so_dong: int = Query(50, alias="soDong"), conn=Depends(ket_noi), _=Depends(XEM_PN)):
    if cho_nhan_hang:
        ngay_kd, trang_thai = dong_ho.ngay_kd(conn), "Đã nhập kho"
    ids = [r["id"] for r in nhieu(
        conn, "SELECT id FROM phieu_nhap p WHERE (? IS NULL OR ngay_kd = ?) AND (? IS NULL OR trang_thai = ?)"
              " AND (? IS NULL OR nha_cung_cap_id = ?) AND (? = 0 OR EXISTS (SELECT 1 FROM dong_nhap d"
              " WHERE d.phieu_nhap_id = p.id AND d.nguoi_nhan_id IS NULL)) ORDER BY thoi_diem DESC",
        (ngay_kd, ngay_kd, trang_thai, trang_thai, nha_cung_cap_id, nha_cung_cap_id, int(cho_nhan_hang)))]
    return danh_sach([truy_van.phieu_nhap(conn, i, kem_dong=False) for i in ids], trang, so_dong)


@router.get("/kho/phieu-nhap/{phieu_id}")
def xem_phieu_nhap(phieu_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(XEM_PN)):
    return _pn(conn, phieu_id, nguoi)


@router.post("/kho/phieu-nhap", status_code=201)
def lap_phieu_nhap(body: PhieuNhap, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(KHO)):
    return _pn(conn, dv.lap_phieu_nhap(conn, nguoi, body.model_dump()), nguoi)


@router.put("/kho/phieu-nhap/{phieu_id}")
def sua_phieu_nhap(phieu_id: int, body: PhieuNhap, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(KHO)):
    dv.sua_phieu_nhap(conn, nguoi, phieu_id, body.model_dump())
    return _pn(conn, phieu_id, nguoi)


@router.delete("/kho/phieu-nhap/{phieu_id}", status_code=204)
def xoa_phieu_nhap(phieu_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(KHO)):
    dv.xoa_phieu_nhap(conn, nguoi, phieu_id)


@router.post("/kho/phieu-nhap/{phieu_id}/nhap-kho")
def nhap_kho(phieu_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(KHO)):
    kq = dv.nhap_kho(conn, nguoi, phieu_id)
    return {**_pn(conn, phieu_id, nguoi), **kq}


@router.post("/kho/phieu-nhap/{phieu_id}/xac-nhan-nhan")
def xac_nhan_nhan(phieu_id: int, body: XacNhanNhan, conn=Depends(ket_noi),
                  nguoi: NguoiGoi = Depends(yeu_cau_quyen("MAY_BEP", "MAY_BAR"))):
    dv.xac_nhan_nhan(conn, nguoi, phieu_id, body.ket_qua, body.ghi_chu, body.dong_ids)
    return _pn(conn, phieu_id, nguoi)
