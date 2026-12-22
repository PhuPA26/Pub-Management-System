"""F1.4.5–F1.4.9 Phiếu xuất – đường dẫn API (thiết kế backend 9.5–9.10)."""
from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, Query
from pydantic import Field

from app.chung.ket_noi import ket_noi, nhieu
from app.chung.kieu import MaLo, MoHinh, Ngay, danh_sach
from app.chung.loi import khong_tim_thay
from app.chung.xac_thuc import NguoiGoi, yeu_cau_quyen
from app.kho import dich_vu_phieu_xuat as dv, quy_tac_xuat, truy_van

router = APIRouter(tags=["F1.4 Kho"])
XEM = yeu_cau_quyen(*quy_tac_xuat.XEM)
DA_DANG_NHAP = yeu_cau_quyen("DA_DANG_NHAP")
LoaiPhieu = Literal["Trả nhà cung cấp", "Hủy hàng hỏng", "Hủy hết hạn", "Hủy hàng tươi cuối ngày"]


class DongXuat(MoHinh):
    nguyen_lieu_id: int
    ma_lo: MaLo | None = None
    so_luong: float | None = Field(None, gt=0)
    ly_do: str | None = None
    so_can_thuc_te: float | None = Field(None, ge=0)


class PhieuXuatMoi(MoHinh):
    loai: LoaiPhieu
    ly_do: str | None = None
    nha_cung_cap_id: int | None = None
    phieu_nhap_id: int | None = None
    gui: bool = False
    dong: list[DongXuat]


class PhieuXuatSua(MoHinh):
    ly_do: str | None = None
    nha_cung_cap_id: int | None = None
    phieu_nhap_id: int | None = None
    dong: list[DongXuat]


class LyDo(MoHinh):
    ly_do: str = Field(min_length=1)


class DongThucXuat(MoHinh):
    id: int | None = None
    nguyen_lieu_id: int | None = None
    so_luong: float = Field(ge=0)
    ly_do_chenh: str | None = None


class SuaThucXuat(MoHinh):
    dong: list[DongThucXuat]


def _px(conn, phieu_id: int, nguoi: NguoiGoi) -> dict:
    kq = truy_van.phieu_xuat(conn, phieu_id, nguoi)
    if kq is None:
        raise khong_tim_thay("phiếu xuất")
    return kq


@router.get("/kho/phieu-xuat")
def ds_phieu_xuat(loai: str | None = None, trang_thai: str | None = Query(None, alias="trangThai"),
                  ngay_kd: Ngay | None = Query(None, alias="ngayKd"), cho_toi_xac_nhan: bool = Query(False, alias="choToiXacNhan"),
                  trang: int = 1, so_dong: int = Query(50, alias="soDong"), conn=Depends(ket_noi),
                  nguoi: NguoiGoi = Depends(XEM)):
    ds = [truy_van.phieu_xuat(conn, r["id"], kem_dong=False) for r in nhieu(
        conn, "SELECT id FROM phieu_xuat WHERE (? IS NULL OR loai = ?) AND (? IS NULL OR trang_thai = ?)"
              " AND (? IS NULL OR ngay_kd = ?) ORDER BY thoi_diem_lap DESC",
        (loai, loai, trang_thai, trang_thai, ngay_kd, ngay_kd))]
    if cho_toi_xac_nhan:
        ds = [p for p in ds if p["trangThai"] == "Chờ xác nhận" and quy_tac_xuat.duoc_xac_nhan(conn, p["loai"], nguoi)]
    return danh_sach(ds, trang, so_dong)


@router.get("/kho/phieu-xuat/goi-y")
def goi_y(loai: str, ngay_kd: Ngay | None = Query(None, alias="ngayKd"),
          nguyen_lieu_id: int | None = Query(None, alias="nguyenLieuId"), so_luong: float | None = Query(None, alias="soLuong"),
          conn=Depends(ket_noi), _=Depends(XEM)):
    return {"duLieu": dv.goi_y(conn, loai, ngay_kd, nguyen_lieu_id, so_luong)}


@router.get("/kho/phieu-xuat/{phieu_id}")
def xem_phieu_xuat(phieu_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(XEM)):
    return _px(conn, phieu_id, nguoi)


@router.post("/kho/phieu-xuat", status_code=201)
def lap_phieu_xuat(body: PhieuXuatMoi, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(DA_DANG_NHAP)):
    return _px(conn, dv.lap(conn, nguoi, body.model_dump()), nguoi)


@router.put("/kho/phieu-xuat/{phieu_id}")
def sua_phieu_xuat(phieu_id: int, body: PhieuXuatSua, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(DA_DANG_NHAP)):
    dv.sua(conn, nguoi, phieu_id, body.model_dump())
    return _px(conn, phieu_id, nguoi)


@router.patch("/kho/phieu-xuat/{phieu_id}/dong")
def sua_thuc_xuat(phieu_id: int, body: SuaThucXuat, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(DA_DANG_NHAP)):
    dv.sua_thuc_xuat_decor(conn, nguoi, phieu_id, [d.model_dump() for d in body.dong])
    return _px(conn, phieu_id, nguoi)


def _doi(hanh_dong: str, can_ly_do: bool = False):
    def _ham(phieu_id: int, body: LyDo | None = None, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(DA_DANG_NHAP)):
        kq = dv.doi_trang_thai(conn, nguoi, phieu_id, hanh_dong, body.ly_do if body else None)
        return {**_px(conn, phieu_id, nguoi), **kq}
    _ham.__name__ = "phieu_xuat_" + hanh_dong.replace("-", "_")
    return _ham


for _hd in ("gui", "rut-lai", "tra-lai", "xac-nhan", "huy"):
    router.add_api_route(f"/kho/phieu-xuat/{{phieu_id}}/{_hd}", _doi(_hd), methods=["POST"])
