"""F1.6 Nhân viên – đường dẫn API (thiết kế backend 10)."""
from __future__ import annotations

from datetime import date, timedelta
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query
from pydantic import Field

from app.chung import dong_ho, xuat_excel
from app.chung.ket_noi import gia_tri, ket_noi, nhieu
from app.chung.kieu import ChuoiCo, MoHinh, Ngay, NgayGio, NgaySinh, Sdt, SoDong, Thang, Trang, danh_sach, khop
from app.chung.loi import khong_tim_thay
from app.chung.xac_thuc import NguoiGoi, co_mot_quyen, yeu_cau_quyen
from app.nhan_vien import dich_vu_cham_cong as cc, dich_vu_ho_so as hs, dich_vu_lich_ca as lc

router = APIRouter(tags=["F1.6 Nhân viên"])
DA_DANG_NHAP = yeu_cau_quyen("DA_DANG_NHAP")
NHAN_VIEN = yeu_cau_quyen("NHAN_VIEN")
CQ = yeu_cau_quyen("CHU_QUAN")
QLC = yeu_cau_quyen("QUAN_LY_CA")
QLC_CQ = yeu_cau_quyen("QUAN_LY_CA", "CHU_QUAN")
# Chấm bổ sung và xác nhận làm thêm diễn ra sau khi ca B kết thúc, trong quyền tạm đóng quán (QT-NV-03, QT-NV-04)
_DONG_QUAN = "DONG_QUAN:Duyệt và chốt báo cáo"
QLC_DQ = yeu_cau_quyen("QUAN_LY_CA", _DONG_QUAN)
QLC_CQ_DQ = yeu_cau_quyen("QUAN_LY_CA", "CHU_QUAN", _DONG_QUAN)
SoCccd = Annotated[str, Field(pattern=r"^[0-9]{12}$")]


# ============================================================ 10.1 danh mục chỉ đọc
@router.get("/nhan-vien/vi-tri")
def vi_tri(conn=Depends(ket_noi), _=Depends(DA_DANG_NHAP)):
    return [{"id": r["id"], "ma": r["ma"], "ten": r["ten"]} for r in nhieu(conn, "SELECT * FROM vi_tri ORDER BY id")]


@router.get("/nhan-vien/ca-lam-viec")
def ca_lam_viec(conn=Depends(ket_noi), _=Depends(DA_DANG_NHAP)):
    return [{"id": r["id"], "ma": r["ma"], "ten": r["ten"], "gioBatDau": r["gio_bat_dau"], "gioKetThuc": r["gio_ket_thuc"],
             "viTriId": r["vi_tri_id"], "quaNuaDem": bool(r["qua_nua_dem"]), "coDsDongQuan": bool(r["co_ds_dong_quan"])}
            for r in nhieu(conn, "SELECT * FROM v_ca_lam_viec ORDER BY gio_bat_dau")]


@router.get("/nhan-vien/dinh-bien")
def dinh_bien(conn=Depends(ket_noi), _=Depends(QLC_CQ)):
    return [{"caLamViecId": r["ca_lam_viec_id"], "viTriId": r["vi_tri_id"], "loaiNgay": r["loai_ngay"],
             "soToiThieu": r["so_toi_thieu"]} for r in nhieu(conn, "SELECT * FROM dinh_bien")]


# ============================================================ 10.2 hồ sơ
class NhanVienMoi(MoHinh):
    ma: ChuoiCo | None = None
    ho_ten: str = Field(min_length=1)
    ngay_sinh: NgaySinh | None = None
    sdt: Sdt | None = None
    so_cccd: SoCccd | None = None
    dia_chi: str | None = None
    vi_tri_id: int
    hinh_thuc: Literal["Chính thức", "Bán thời gian"]
    ngay_vao_lam: Ngay


class NhanVienSua(MoHinh):
    ho_ten: ChuoiCo | None = None
    ngay_sinh: NgaySinh | None = None
    sdt: Sdt | None = None
    so_cccd: SoCccd | None = None
    dia_chi: str | None = None
    vi_tri_id: int | None = None
    hinh_thuc: Literal["Chính thức", "Bán thời gian"] | None = None
    ngay_nghi_viec: Ngay | None = None


def _nv(conn, nv_id: int) -> dict:
    kq = hs.ho_so(conn, nv_id)
    if not kq:
        raise khong_tim_thay("nhân viên")
    return kq[0]


@router.get("/nhan-vien/ho-so")
def ds_ho_so(vi_tri_id: int | None = Query(None, alias="viTriId"), trang_thai: str | None = Query("Đang làm", alias="trangThai"),
             tu_khoa: str | None = Query(None, alias="tuKhoa"), trang: Trang = 1, so_dong: SoDong = 50,
             conn=Depends(ket_noi), _=Depends(CQ)):
    tat_ca = [n for n in hs.ho_so(conn, trang_thai=trang_thai) if khop(tu_khoa, n["hoTen"], n["sdt"], n["ma"])]
    dem = {}
    for n in tat_ca:
        dem[n["viTri"]["ten"]] = dem.get(n["viTri"]["ten"], 0) + 1
    dem["Đã nghỉ"] = gia_tri(conn, "SELECT count(*) FROM nhan_vien WHERE trang_thai = 'Đã nghỉ'")
    return danh_sach([n for n in tat_ca if vi_tri_id is None or n["viTri"]["id"] == vi_tri_id], trang, so_dong, demTheo=dem)


@router.get("/nhan-vien/ho-so/{nv_id}")
def xem_ho_so(nv_id: int, conn=Depends(ket_noi), _=Depends(CQ)):
    return _nv(conn, nv_id)


@router.get("/nhan-vien/ho-so/{nv_id}/cccd")
def xem_cccd(nv_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ)):
    return {"soCccd": hs.xem_cccd(conn, nguoi, nv_id)}


@router.post("/nhan-vien/ho-so", status_code=201)
def them_ho_so(body: NhanVienMoi, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ)):
    return _nv(conn, hs.them_nhan_vien(conn, nguoi, body.model_dump()))


@router.patch("/nhan-vien/ho-so/{nv_id}")
def sua_ho_so(nv_id: int, body: NhanVienSua, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ)):
    hs.sua_nhan_vien(conn, nguoi, nv_id, body.model_dump(exclude_unset=True))
    return _nv(conn, nv_id)


# ============================================================ 10.3 lịch ca tuần
class LapLich(MoHinh):
    tuan_bat_dau: Ngay
    chep_tu_tuan: Ngay | None = None


class ThayDoiCa(MoHinh):
    nhan_vien_id: int
    ngay: Ngay
    ca_lam_viec_id: int | None
    vi_tri_id: int | None = None
    vai_thu_ngan: Literal["Phụ trách bàn", "Thanh toán", "Cả hai"] | None = None
    khu_vuc_id: int | None = None


class SuaLich(MoHinh):
    thay_doi: list[ThayDoiCa]


class LyDo(MoHinh):
    ly_do: str = Field(min_length=1)


def _lich_theo_id(conn, lich_id: int, nguoi: NguoiGoi) -> dict:
    tuan = gia_tri(conn, "SELECT tuan_bat_dau FROM lich_ca_tuan WHERE id = ?", (lich_id,))
    if tuan is None:
        raise khong_tim_thay("lịch ca tuần")
    return lc.lich_ca(conn, tuan, None, nguoi)


@router.get("/nhan-vien/lich-ca")
def xem_lich(tuan: Ngay, vi_tri_id: int | None = Query(None, alias="viTriId"), conn=Depends(ket_noi),
             nguoi: NguoiGoi = Depends(QLC_CQ)):
    return lc.lich_ca(conn, tuan, vi_tri_id, nguoi)


@router.post("/nhan-vien/lich-ca", status_code=201)
def lap_lich(body: LapLich, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(QLC)):
    lc.lap_lich(conn, nguoi, body.tuan_bat_dau, body.chep_tu_tuan)
    return lc.lich_ca(conn, body.tuan_bat_dau, None, nguoi)


@router.put("/nhan-vien/lich-ca/{lich_id}/phan-ca")
def sua_lich(lich_id: int, body: SuaLich, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(QLC)):
    lc.sua_phan_ca(conn, nguoi, lich_id, [t.model_dump() for t in body.thay_doi])
    return _lich_theo_id(conn, lich_id, nguoi)


def _doi_lich(hanh_dong: str, quyen):
    def _ham(lich_id: int, body: LyDo | None = None, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(quyen)):
        canh_bao = lc.doi_trang_thai_lich(conn, nguoi, lich_id, hanh_dong, body.ly_do if body else None)
        return {**_lich_theo_id(conn, lich_id, nguoi), "canhBaoDuyet": canh_bao}
    _ham.__name__ = "lich_" + hanh_dong.replace("-", "_")
    return _ham


for _hd, _q in (("trinh-duyet", QLC), ("rut-lai", QLC), ("duyet", CQ)):
    router.add_api_route(f"/nhan-vien/lich-ca/{{lich_id}}/{_hd}", _doi_lich(_hd, _q), methods=["POST"])


@router.post("/nhan-vien/lich-ca/{lich_id}/tra-lai")
def tra_lai_lich(lich_id: int, body: LyDo, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ)):
    lc.doi_trang_thai_lich(conn, nguoi, lich_id, "tra-lai", body.ly_do)
    return _lich_theo_id(conn, lich_id, nguoi)


# ============================================================ 10.4 điều chuyển
class DieuChuyen(MoHinh):
    phan_ca_id: int
    vai_moi: Literal["Phụ trách bàn", "Thanh toán", "Cả hai"] | None = None
    khu_vuc_moi_id: int | None = None
    ly_do: str = Field(min_length=1)


@router.get("/nhan-vien/dieu-chuyen/ca-hien-tai")
def ca_hien_tai(conn=Depends(ket_noi), _=Depends(QLC)):
    return lc.ca_hien_tai(conn)


@router.post("/nhan-vien/dieu-chuyen")
def dieu_chuyen(body: DieuChuyen, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(QLC)):
    canh_bao = lc.dieu_chuyen(conn, nguoi, body.model_dump())
    return {**lc.ca_hien_tai(conn), "canhBao": canh_bao}


# ============================================================ 10.5 đóng quán
class DongDongQuan(MoHinh):
    nhan_vien_id: int
    viec: list[Literal["Phục vụ bàn cuối", "Thanh toán bàn cuối", "Chốt ca", "Kiểm kê", "Hủy hàng tươi cuối ngày", "Duyệt và chốt báo cáo"]]


class DongQuan(MoHinh):
    ngay_kd: Ngay
    dong: list[DongDongQuan]


class XongViec(MoHinh):
    nhan_vien_id: int
    viec: str


@router.get("/nhan-vien/dong-quan")
def xem_dong_quan(ngay_kd: Ngay | None = Query(None, alias="ngayKd"), conn=Depends(ket_noi),
                  nguoi: NguoiGoi = Depends(DA_DANG_NHAP)):
    ngay = ngay_kd or dong_ho.ngay_kd(conn)
    kq = lc.danh_sach_dong_quan(conn, ngay)
    if not co_mot_quyen(conn, nguoi, "QUAN_LY_CA", "CHU_QUAN") and \
            not any(d["nhanVien"]["id"] == nguoi.nhan_vien_id for d in kq["dong"]):
        from app.chung.xac_thuc import tu_choi
        raise tu_choi(nguoi, "QUAN_LY_CA", "CHU_QUAN")
    return kq


@router.put("/nhan-vien/dong-quan")
def luu_dong_quan(body: DongQuan, conn=Depends(ket_noi),
                  nguoi: NguoiGoi = Depends(yeu_cau_quyen("QUAN_LY_CA", "DONG_QUAN:Duyệt và chốt báo cáo"))):
    canh_bao = lc.luu_dong_quan(conn, nguoi, body.ngay_kd, [d.model_dump() for d in body.dong])
    return {**lc.danh_sach_dong_quan(conn, body.ngay_kd), "canhBao": canh_bao}


@router.post("/nhan-vien/dong-quan/{ds_id}/xong-viec")
def xong_viec(ds_id: int, body: XongViec, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(DA_DANG_NHAP)):
    lc.xong_viec(conn, nguoi, ds_id, body.nhan_vien_id, body.viec)
    ngay = gia_tri(conn, "SELECT ngay_kd FROM danh_sach_dong_quan WHERE id = ?", (ds_id,))
    return lc.danh_sach_dong_quan(conn, ngay)


# ============================================================ 10.6 đổi ca, xếp người thay khi báo nghỉ đột xuất
class ThayCa(MoHinh):
    phan_ca_id: int
    nguoi_thay_id: int
    ly_do: str = Field(min_length=1)


@router.get("/nhan-vien/thay-ca")
def ca_can_thay(ngay: Ngay | None = None, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(QLC_CQ)):
    return lc.ca_can_thay(conn, nguoi, ngay or dong_ho.ngay_kd(conn))


@router.post("/nhan-vien/thay-ca", status_code=201)
def xep_nguoi_thay(body: ThayCa, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(QLC_CQ)):
    return _pdc(conn, lc.xep_nguoi_thay(conn, nguoi, body.model_dump()), nguoi)


class DoiCaMoi(MoHinh):
    phan_ca_xin_id: int
    nguoi_nhan_id: int | None = None
    phan_ca_nhan_id: int | None = None
    ly_do: str = Field(min_length=1)
    gui: bool = True


def _pdc(conn, pid: int, nguoi: NguoiGoi) -> dict:
    kq = lc.phieu_doi_ca(conn, pid, nguoi)
    if kq is None:
        raise khong_tim_thay("phiếu đổi ca")
    return kq


def _xem_moi_phieu(conn, nguoi: NguoiGoi) -> bool:
    return co_mot_quyen(conn, nguoi, "QUAN_LY_CA", "CHU_QUAN")


def _co_ten(p: dict, nguoi: NguoiGoi) -> bool:
    return nguoi.nhan_vien_id in (p["caXin"]["nhanVien"]["id"], p["nguoiNhan"]["id"])


@router.get("/nhan-vien/doi-ca")
def ds_doi_ca(trang_thai: str | None = Query(None, alias="trangThai"), cua_toi: bool = Query(False, alias="cuaToi"),
              conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(NHAN_VIEN)):
    ds = [lc.phieu_doi_ca(conn, r["id"], nguoi) for r in nhieu(
        conn, "SELECT id FROM phieu_doi_ca WHERE ? IS NULL OR trang_thai = ? ORDER BY thoi_diem_lap DESC", (trang_thai, trang_thai))]
    if cua_toi or not _xem_moi_phieu(conn, nguoi):
        ds = [p for p in ds if _co_ten(p, nguoi)]
    return danh_sach(ds, 1, 200)


@router.get("/nhan-vien/doi-ca/lua-chon")
def lua_chon(phan_ca_xin_id: int = Query(alias="phanCaXinId"), conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(NHAN_VIEN)):
    return {"nguoiNhan": lc.lua_chon_doi_ca(conn, nguoi, phan_ca_xin_id)}


@router.get("/nhan-vien/doi-ca/{pid}")
def xem_doi_ca(pid: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(NHAN_VIEN)):
    p = _pdc(conn, pid, nguoi)
    if not _xem_moi_phieu(conn, nguoi) and not _co_ten(p, nguoi):
        raise khong_tim_thay("phiếu đổi ca")        # như không có, để không lộ là hai người khác đang đổi ca
    return p


@router.post("/nhan-vien/doi-ca", status_code=201)
def lap_doi_ca(body: DoiCaMoi, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(NHAN_VIEN)):
    return _pdc(conn, lc.lap_doi_ca(conn, nguoi, body.model_dump()), nguoi)


def _doi_ca(hanh_dong: str):
    def _ham(pid: int, body: LyDo | None = None, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(NHAN_VIEN)):
        lc.doi_trang_thai_doi_ca(conn, nguoi, pid, hanh_dong, body.ly_do if body else None)
        return _pdc(conn, pid, nguoi)
    _ham.__name__ = "doi_ca_" + hanh_dong.replace("-", "_")
    return _ham


for _hd in ("gui", "rut-lai", "dong-y", "tu-choi-nhan", "duyet", "tu-choi"):
    router.add_api_route(f"/nhan-vien/doi-ca/{{pid}}/{_hd}", _doi_ca(_hd), methods=["POST"])


# ============================================================ 10.7, 10.8 chấm công
class ChamCong(MoHinh):
    ten_dang_nhap: str = Field(min_length=1)
    ma_pin: str = Field(min_length=1)
    kieu: Literal["vao", "ra"]


class BoSung(MoHinh):
    gio_vao: NgayGio | None = None
    gio_ra: NgayGio | None = None
    ly_do: str = Field(min_length=1)


class LamThem(MoHinh):
    xac_nhan: bool
    so_phut: int | None = Field(None, ge=0)
    ghi_chu: str | None = None


@router.post("/nhan-vien/cham-cong")
def cham_cong(body: ChamCong, conn=Depends(ket_noi), may: NguoiGoi = Depends(yeu_cau_quyen("MAY_CHAM_CONG"))):
    return cc.cham_cong(conn, may, body.ten_dang_nhap, body.ma_pin, body.kieu)


@router.get("/nhan-vien/cham-cong/vua-cham")
def vua_cham(conn=Depends(ket_noi), _=Depends(yeu_cau_quyen("MAY_CHAM_CONG"))):
    return {"duLieu": cc.vua_cham(conn)}


@router.get("/nhan-vien/cham-cong")
def ds_cham_cong(ngay_kd: Ngay | None = Query(None, alias="ngayKd"), ca_lam_viec_id: int | None = Query(None, alias="caLamViecId"),
                 can_xu_ly: bool = Query(False, alias="canXuLy"), conn=Depends(ket_noi), _=Depends(QLC_CQ_DQ)):
    ds = cc.dong_cham_cong(conn, ngay_kd or dong_ho.ngay_kd(conn), ca_lam_viec_id)
    dem = {"Cần xử lý": sum(1 for d in ds if d["canXuLy"]), "Tất cả": len(ds)}
    return danh_sach([d for d in ds if not can_xu_ly or d["canXuLy"]], 1, 200, demTheo=dem)


@router.post("/nhan-vien/cham-cong/{phan_ca_id}/bo-sung")
def bo_sung(phan_ca_id: int, body: BoSung, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(QLC_DQ)):
    cc.bo_sung(conn, nguoi, phan_ca_id, body.gio_vao, body.gio_ra, body.ly_do)
    return next(d for d in cc.dong_cham_cong(conn, gia_tri(conn, "SELECT ngay FROM phan_ca WHERE id = ?", (phan_ca_id,)))
                if d["phanCaId"] == phan_ca_id)


@router.post("/nhan-vien/cham-cong/{phan_ca_id}/lam-them")
def lam_them(phan_ca_id: int, body: LamThem, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(QLC_DQ)):
    cc.lam_them(conn, nguoi, phan_ca_id, body.xac_nhan, body.so_phut, body.ghi_chu)
    return next(d for d in cc.dong_cham_cong(conn, gia_tri(conn, "SELECT ngay FROM phan_ca WHERE id = ?", (phan_ca_id,)))
                if d["phanCaId"] == phan_ca_id)


# ============================================================ 10.9 của tôi
@router.get("/nhan-vien/cua-toi/tong-quan")
def cua_toi(conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(NHAN_VIEN)):
    return cc.tong_quan_cua_toi(conn, nguoi.nhan_vien_id)


@router.get("/nhan-vien/cua-toi/lich-ca")
def lich_cua_toi(tuan: Ngay | None = None, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(NHAN_VIEN)):
    tuan = tuan or dong_ho.thu_hai(dong_ho.ngay_kd(conn))
    return {"duLieu": cc.lich_cua_toi(conn, nguoi.nhan_vien_id, tuan), "daCongBo": lc.da_cong_bo(conn, tuan)}


@router.get("/nhan-vien/cua-toi/loi")
def loi_cua_toi(thang: Thang | None = None, conn=Depends(ket_noi),
                nguoi: NguoiGoi = Depends(NHAN_VIEN)):
    return {"duLieu": cc.loi_cua_toi(conn, nguoi.nhan_vien_id, thang or dong_ho.ngay_kd(conn)[:7])}


@router.get("/nhan-vien/cua-toi/cham-cong")
def cham_cong_cua_toi(thang: Thang | None = None, conn=Depends(ket_noi),
                      nguoi: NguoiGoi = Depends(NHAN_VIEN)):
    return {"duLieu": cc.chi_tiet_cong(conn, nguoi.nhan_vien_id, thang or dong_ho.ngay_kd(conn)[:7])}


# ============================================================ 10.10 bảng công
def _dong_bang_cong(conn, d: dict, thang: str) -> list[dict]:
    """Excel: một dòng tổng của nhân viên, sau đó mỗi ca một dòng có giờ vào, giờ ra (YC-NV, QT-NV-03)."""
    ten = {"hoTen": d["nhanVien"]["hoTen"], "viTri": d["viTri"]}
    return [{**d, **ten, "gio": round(d["tongGioCongPhut"] / 60, 2)}] + [
        {**ten, "ngay": c["ngay"], "ca": c["ca"], "gioVao": c["gioVao"], "gioRa": c["gioRa"],
         "gioCa": None if c["gioCongPhut"] is None else round(c["gioCongPhut"] / 60, 2)}
        for c in reversed(cc.chi_tiet_cong(conn, d["nhanVien"]["id"], thang))]


@router.get("/nhan-vien/bang-cong")
def bang_cong(thang: Thang, vi_tri_id: int | None = Query(None, alias="viTriId"),
              dinh_dang: str | None = Query(None, alias="dinhDang"), conn=Depends(ket_noi), _=Depends(QLC_CQ)):
    ds = cc.bang_cong(conn, thang, vi_tri_id)
    if dinh_dang == "xlsx":
        return xuat_excel.tao(f"bang-cong_{thang}.xlsx", f"Bảng công tháng {thang}",
                              [("hoTen", "Nhân viên"), ("viTri", "Vị trí"), ("soCa", "Số ca"), ("gio", "Tổng giờ công"),
                               ("diMuon", "Đi muộn"), ("veSom", "Về sớm"), ("boSung", "Bổ sung"), ("lamThemPhut", "Làm thêm (phút)"),
                               ("ngay", "Ngày"), ("ca", "Ca"), ("gioVao", "Giờ vào"), ("gioRa", "Giờ ra"), ("gioCa", "Giờ công ca")],
                              [x for d in ds for x in _dong_bang_cong(conn, d, thang)])
    ngay = dong_ho.ngay_kd(conn)
    return {"thang": thang, "tinhDen": ngay if ngay.startswith(thang) else None, "duLieu": ds}


@router.get("/nhan-vien/bang-cong/{nv_id}")
def chi_tiet_bang_cong(nv_id: int, thang: Thang, conn=Depends(ket_noi), _=Depends(QLC_CQ)):
    if not gia_tri(conn, "SELECT 1 FROM nhan_vien WHERE id = ?", (nv_id,)):
        raise khong_tim_thay("nhân viên")
    return {"thang": thang, "duLieu": cc.chi_tiet_cong(conn, nv_id, thang)}


# ============================================================ 10.11 đăng ký ca
class DongDangKy(MoHinh):
    ngay: Ngay
    ca_lam_viec_id: int
    ghi_chu: str | None = None


class DangKy(MoHinh):
    tuan_bat_dau: Ngay
    ghi_chu: str | None = None
    dong: list[DongDangKy]


class GuiDangKy(MoHinh):
    tuan_bat_dau: Ngay


def _tuan_sau(conn) -> str:
    return (date.fromisoformat(dong_ho.thu_hai(dong_ho.ngay_kd(conn))) + timedelta(days=7)).isoformat()


@router.get("/nhan-vien/dang-ky-ca/cua-toi")
def xem_dang_ky(tuan: Ngay | None = None, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(NHAN_VIEN)):
    return lc.phieu_dang_ky(conn, nguoi, tuan or _tuan_sau(conn))


@router.put("/nhan-vien/dang-ky-ca/cua-toi")
def luu_dang_ky(body: DangKy, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(NHAN_VIEN)):
    lc.luu_dang_ky(conn, nguoi, body.model_dump())
    return lc.phieu_dang_ky(conn, nguoi, body.tuan_bat_dau)


@router.post("/nhan-vien/dang-ky-ca/cua-toi/gui")
def gui_dang_ky(body: GuiDangKy, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(NHAN_VIEN)):
    canh_bao = lc.gui_dang_ky(conn, nguoi, body.tuan_bat_dau)
    return {**lc.phieu_dang_ky(conn, nguoi, body.tuan_bat_dau), "canhBao": canh_bao}


@router.get("/nhan-vien/dang-ky-ca")
def ds_dang_ky(tuan: Ngay, conn=Depends(ket_noi), _=Depends(QLC_CQ)):
    return {"duLieu": [{"nhanVienId": r["nhan_vien_id"], "hoTen": r["ho_ten"], "ngay": r["ngay"], "ca": r["ca"],
                        "ghiChu": r["ghi_chu"], "dungHan": bool(r["dung_han"]), "daXep": bool(r["da_xep"])}
                       for r in nhieu(conn, "SELECT * FROM v_dang_ky_ca WHERE tuan_bat_dau = ? ORDER BY ho_ten, ngay", (tuan,))]}
