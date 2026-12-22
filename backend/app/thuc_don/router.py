"""F1.3 Thực đơn – đường dẫn API (thiết kế backend 8)."""
from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, File, Query, UploadFile
from fastapi.responses import FileResponse
from pydantic import Field

from app.chung import cau_hinh, dong_ho
from app.chung.ket_noi import ket_noi
from app.chung.kieu import ChuoiCo, LuongDuong, MoHinh, NgayGio, SoDong, Trang, danh_sach, khop
from app.chung.loi import khong_tim_thay
from app.chung.xac_thuc import NguoiGoi, yeu_cau_quyen
from app.thuc_don import dich_vu, truy_van

router = APIRouter(tags=["F1.3 Thực đơn"])

DA_DANG_NHAP = yeu_cau_quyen("NHAN_VIEN")       # F1.3 mở trên tài khoản cá nhân, máy của quán không dùng (QT-NV-07)
CQ = yeu_cau_quyen("CHU_QUAN")
CQ_QLC = yeu_cau_quyen("CHU_QUAN", "QUAN_LY_CA")
BT = yeu_cau_quyen("BEP_TRUONG")
XEM_DINH_MUC = yeu_cau_quyen("CHU_QUAN", "QUAN_LY_CA", "BEP_TRUONG", "MAY_KHO")
LAP_DINH_MUC = yeu_cau_quyen("BEP_TRUONG", "CHU_QUAN")
XEM_TINH_TRANG = yeu_cau_quyen("QUAN_LY_CA", "BEP_TRUONG", "CHU_QUAN", "MAY_BEP", "MAY_BAR")
DOI_TINH_TRANG = yeu_cau_quyen("QUAN_LY_CA", "BEP_TRUONG")


# ============================================================ 8.1 Nhóm món
class NhomMoi(MoHinh):
    ma: str = Field(min_length=1)
    ten: str = Field(min_length=1)
    loai: Literal["Món ăn", "Đồ uống", "Khác"]
    thu_tu: int | None = None
    hien_tren_app: bool = True


class NhomSua(MoHinh):
    ten: ChuoiCo | None = None
    loai: Literal["Món ăn", "Đồ uống", "Khác"] | None = None
    hien_tren_app: bool | None = None
    dang_dung: bool | None = None


class ThuTu(MoHinh):
    id: int
    thu_tu: int


class DoiThuTu(MoHinh):
    thu_tu: list[ThuTu]


@router.get("/thuc-don/nhom-mon")
def ds_nhom(dang_dung: bool | None = Query(None, alias="dangDung"), conn=Depends(ket_noi), _=Depends(DA_DANG_NHAP)):
    nhom = truy_van.nhom_mon(conn, dang_dung=dang_dung)
    return {**danh_sach(nhom, 1, 200), "nhomHeThong": truy_van.nhom_he_thong(conn)}


@router.post("/thuc-don/nhom-mon", status_code=201)
def them_nhom(body: NhomMoi, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ_QLC)):
    return truy_van.nhom_mon(conn, dich_vu.them_nhom(conn, nguoi, body.model_dump()))[0]


@router.put("/thuc-don/nhom-mon/thu-tu")
def doi_thu_tu(body: DoiThuTu, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ_QLC)):
    dich_vu.doi_thu_tu(conn, nguoi, [t.model_dump() for t in body.thu_tu])
    return truy_van.nhom_mon(conn)


@router.patch("/thuc-don/nhom-mon/{nhom_id}")
def sua_nhom(nhom_id: int, body: NhomSua, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ_QLC)):
    dich_vu.sua_nhom(conn, nguoi, nhom_id, body.model_dump(exclude_unset=True))
    return truy_van.nhom_mon(conn, nhom_id)[0]


# ============================================================ 8.2 Món
NoiCheBien = Literal["Bếp", "Bếp nướng", "Bar"]


class MonMoi(MoHinh):
    ma: str = Field(min_length=1)
    ten: str = Field(min_length=1)
    nhom_mon_id: int
    don_vi_ban: str = Field(min_length=1)
    noi_che_bien: NoiCheBien
    thoi_gian_chuan_phut: int = Field(gt=0)
    co_dinh_muc: bool = True
    mo_ta: str | None = None


class MonSua(MoHinh):
    ten: ChuoiCo | None = None
    nhom_mon_id: int | None = None
    don_vi_ban: ChuoiCo | None = None
    noi_che_bien: NoiCheBien | None = None
    mo_ta: str | None = None
    co_dinh_muc: bool | None = None
    an_khoi_ban_chay: bool | None = None


class LyDo(MoHinh):
    ly_do: str = Field(min_length=1)


class LyDoTuyChon(MoHinh):
    ly_do: str | None = None


class DeXuatMoi(MoHinh):
    phut_de_xuat: int = Field(gt=0)
    ly_do: str = Field(min_length=1)


def _mon(conn, mon_id: int, nguoi: NguoiGoi) -> dict:
    kq = truy_van.mon_chi_tiet(conn, mon_id, nguoi)
    if kq is None:
        raise khong_tim_thay("món")
    return kq


@router.get("/thuc-don/mon")
def ds_mon(nhom_mon_id: int | None = Query(None, alias="nhomMonId"), trang_thai: str | None = Query(None, alias="trangThai"),
           noi_che_bien: str | None = Query(None, alias="noiCheBien"),
           co_de_xuat_cho: bool | None = Query(None, alias="coDeXuatCho"), tu_khoa: str | None = Query(None, alias="tuKhoa"),
           trang: Trang = 1, so_dong: SoDong = 50, conn=Depends(ket_noi), _=Depends(DA_DANG_NHAP)):
    mon = [m for m in truy_van.ds_mon(conn, nhom_mon_id, trang_thai, noi_che_bien, co_de_xuat_cho)
           if khop(tu_khoa, m["ma"], m["ten"])]
    return danh_sach(mon, trang, so_dong, demTheo=truy_van.dem_mon(conn))


@router.get("/thuc-don/mon/{mon_id}")
def xem_mon(mon_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(DA_DANG_NHAP)):
    return _mon(conn, mon_id, nguoi)


@router.post("/thuc-don/mon", status_code=201)
def them_mon(body: MonMoi, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ_QLC)):
    return _mon(conn, dich_vu.them_mon(conn, nguoi, body.model_dump()), nguoi)


@router.patch("/thuc-don/mon/{mon_id}")
def sua_mon(mon_id: int, body: MonSua, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ_QLC)):
    dich_vu.sua_mon(conn, nguoi, mon_id, body.model_dump(exclude_unset=True))
    return _mon(conn, mon_id, nguoi)


@router.post("/thuc-don/mon/{mon_id}/anh")
async def doi_anh(mon_id: int, tep: UploadFile = File(...), conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ_QLC)):
    noi_dung = await tep.read()
    return {"hinhAnh": dich_vu.luu_anh(conn, nguoi, mon_id, tep.filename or "", noi_dung, tep.content_type or "")}


@router.get("/tep/anh/{ten_tep}", include_in_schema=False)
def xem_anh(ten_tep: str):
    try:
        duong_dan = (cau_hinh.lay().thu_muc_anh / ten_tep).resolve()
        co = duong_dan.parent == cau_hinh.lay().thu_muc_anh.resolve() and duong_dan.is_file()
    except (ValueError, OSError):        # tên có ký tự hệ điều hành không nhận
        co = False
    if not co:
        raise khong_tim_thay("ảnh")
    return FileResponse(duong_dan)


@router.post("/thuc-don/mon/{mon_id}/ngung-kinh-doanh")
def ngung_kinh_doanh(mon_id: int, body: LyDo, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ)):
    dich_vu.ngung_kinh_doanh(conn, nguoi, mon_id, body.ly_do)
    return _mon(conn, mon_id, nguoi)


@router.post("/thuc-don/mon/{mon_id}/kinh-doanh-lai")
def kinh_doanh_lai(mon_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ)):
    kq = dich_vu.kinh_doanh_lai(conn, nguoi, mon_id)
    return {**_mon(conn, mon_id, nguoi), **kq}


@router.post("/thuc-don/mon/{mon_id}/de-xuat-thoi-gian", status_code=201)
def de_xuat_thoi_gian(mon_id: int, body: DeXuatMoi, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(BT)):
    return truy_van.mot_de_xuat(conn, dich_vu.de_xuat_thoi_gian(conn, nguoi, mon_id, body.phut_de_xuat, body.ly_do))


@router.post("/thuc-don/de-xuat-thoi-gian/{de_xuat_id}/rut-lai")
def rut_de_xuat(de_xuat_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(BT)):
    dich_vu.xu_ly_de_xuat(conn, nguoi, de_xuat_id, "rut-lai")
    return truy_van.mot_de_xuat(conn, de_xuat_id)


@router.post("/thuc-don/de-xuat-thoi-gian/{de_xuat_id}/duyet")
def duyet_de_xuat(de_xuat_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ)):
    dich_vu.xu_ly_de_xuat(conn, nguoi, de_xuat_id, "duyet")
    return truy_van.mot_de_xuat(conn, de_xuat_id)


@router.post("/thuc-don/de-xuat-thoi-gian/{de_xuat_id}/tu-choi")
def tu_choi_de_xuat(de_xuat_id: int, body: LyDoTuyChon | None = None, conn=Depends(ket_noi),
                    nguoi: NguoiGoi = Depends(CQ)):
    dich_vu.xu_ly_de_xuat(conn, nguoi, de_xuat_id, "tu-choi", body.ly_do if body else None)
    return truy_van.mot_de_xuat(conn, de_xuat_id)


# ============================================================ 8.3 Phiếu ban hành giá
class DongGia(MoHinh):
    mon_id: int
    gia: int = Field(gt=0)


class PhieuGia(MoHinh):
    hieu_luc_tu: NgayGio
    ly_do: str | None = None
    ghi_chu: str | None = None
    dong: list[DongGia]


def _phieu_gia(conn, phieu_id: int, nguoi: NguoiGoi) -> dict:
    kq = truy_van.phieu_gia(conn, phieu_id, nguoi)
    if kq is None:
        raise khong_tim_thay("phiếu ban hành giá")
    return kq


@router.get("/thuc-don/phieu-ban-hanh-gia")
def ds_phieu_gia(trang_thai: str | None = Query(None, alias="trangThai"), trang: Trang = 1,
                 so_dong: SoDong = 50, conn=Depends(ket_noi), _=Depends(CQ_QLC)):
    from app.chung.ket_noi import nhieu
    ids = [r["id"] for r in nhieu(conn, "SELECT id FROM phieu_ban_hanh_gia WHERE ? IS NULL OR trang_thai = ?"
                                        " ORDER BY hieu_luc_tu DESC", (trang_thai, trang_thai))]
    return danh_sach([truy_van.phieu_gia(conn, i, kem_dong=False) for i in ids], trang, so_dong)


@router.get("/thuc-don/phieu-ban-hanh-gia/{phieu_id}")
def xem_phieu_gia(phieu_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ_QLC)):
    return _phieu_gia(conn, phieu_id, nguoi)


@router.post("/thuc-don/phieu-ban-hanh-gia", status_code=201)
def lap_phieu_gia(body: PhieuGia, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ)):
    return _phieu_gia(conn, dich_vu.lap_phieu_gia(conn, nguoi, body.model_dump()), nguoi)


@router.put("/thuc-don/phieu-ban-hanh-gia/{phieu_id}")
def sua_phieu_gia(phieu_id: int, body: PhieuGia, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ)):
    dich_vu.sua_phieu_gia(conn, nguoi, phieu_id, body.model_dump())
    return _phieu_gia(conn, phieu_id, nguoi)


@router.delete("/thuc-don/phieu-ban-hanh-gia/{phieu_id}", status_code=204)
def xoa_phieu_gia(phieu_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ)):
    dich_vu.xoa_phieu_gia(conn, nguoi, phieu_id)


@router.post("/thuc-don/phieu-ban-hanh-gia/{phieu_id}/ban-hanh")
def ban_hanh(phieu_id: int, body: LyDo, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ)):
    dich_vu.ban_hanh_gia(conn, nguoi, phieu_id, body.ly_do)
    return _phieu_gia(conn, phieu_id, nguoi)


# ============================================================ 8.4 Định mức
class DongDinhMuc(MoHinh):
    nguyen_lieu_id: int
    luong_dung: LuongDuong


class BanMoi(MoHinh):
    hieu_luc_tu: NgayGio | None = None
    dong: list[DongDinhMuc]
    duyet_ngay: bool = False


@router.get("/thuc-don/dinh-muc")
def tong_quan_dinh_muc(loc: Literal["tat-ca", "hieu-luc", "cho-duyet", "chua-co"] = "tat-ca",
                       tu_khoa: str | None = Query(None, alias="tuKhoa"), conn=Depends(ket_noi), _=Depends(XEM_DINH_MUC)):
    tat_ca = [m for m in truy_van.tong_quan_dinh_muc(conn) if khop(tu_khoa, m["ma"], m["ten"])]
    loc_ham = {"tat-ca": lambda m: True, "hieu-luc": lambda m: m["soBanHieuLuc"],
               "cho-duyet": lambda m: m["banMoi"] and m["banMoi"]["trangThai"] == "Chờ duyệt",
               "chua-co": lambda m: not m["soBanHieuLuc"]}[loc]
    dem = {"Chờ chủ quán duyệt": sum(1 for m in tat_ca if m["banMoi"] and m["banMoi"]["trangThai"] == "Chờ duyệt"),
           "Chưa có định mức": sum(1 for m in tat_ca if not m["soBanHieuLuc"])}
    return danh_sach([m for m in tat_ca if loc_ham(m)], 1, 200, demTheo=dem)


@router.get("/thuc-don/mon/{mon_id}/dinh-muc")
def dinh_muc_mon(mon_id: int, conn=Depends(ket_noi), _=Depends(XEM_DINH_MUC)):
    if not conn.execute("SELECT 1 FROM mon WHERE id = ?", (mon_id,)).fetchone():
        raise khong_tim_thay("món")
    return truy_van.dinh_muc_cua_mon(conn, mon_id)


@router.put("/thuc-don/mon/{mon_id}/dinh-muc/ban-moi")
def luu_ban_moi(mon_id: int, body: BanMoi, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(LAP_DINH_MUC)):
    dich_vu.luu_ban_moi(conn, nguoi, mon_id, body.model_dump())
    return truy_van.dinh_muc_cua_mon(conn, mon_id)


@router.delete("/thuc-don/mon/{mon_id}/dinh-muc/ban-moi", status_code=204)
def xoa_ban_moi(mon_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(LAP_DINH_MUC)):
    dich_vu.xu_ly_ban_moi(conn, nguoi, mon_id, "xoa")


@router.post("/thuc-don/mon/{mon_id}/dinh-muc/ban-moi/gui")
def gui_ban_moi(mon_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(BT)):
    dich_vu.xu_ly_ban_moi(conn, nguoi, mon_id, "gui")
    return truy_van.dinh_muc_cua_mon(conn, mon_id)


@router.post("/thuc-don/mon/{mon_id}/dinh-muc/ban-moi/rut-lai")
def rut_ban_moi(mon_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(BT)):
    dich_vu.xu_ly_ban_moi(conn, nguoi, mon_id, "rut-lai")
    return truy_van.dinh_muc_cua_mon(conn, mon_id)


@router.post("/thuc-don/mon/{mon_id}/dinh-muc/ban-moi/duyet")
def duyet_ban_moi(mon_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ)):
    kq = dich_vu.xu_ly_ban_moi(conn, nguoi, mon_id, "duyet")
    return {**truy_van.dinh_muc_cua_mon(conn, mon_id), **(kq or {})}


@router.post("/thuc-don/mon/{mon_id}/dinh-muc/ban-moi/tu-choi")
def tu_choi_ban_moi(mon_id: int, body: LyDo, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CQ)):
    dich_vu.xu_ly_ban_moi(conn, nguoi, mon_id, "tu-choi", body.ly_do)
    return truy_van.dinh_muc_cua_mon(conn, mon_id)


# ============================================================ 8.5 Tình trạng bán
@router.get("/thuc-don/tinh-trang-ban")
def tinh_trang_ban(noi_che_bien: str | None = Query(None, alias="noiCheBien"),
                   trang_thai: str | None = Query(None, alias="trangThai"), tu_khoa: str | None = Query(None, alias="tuKhoa"),
                   conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(XEM_TINH_TRANG)):
    tat_ca = [m for m in truy_van.tinh_trang_ban(conn, ng=nguoi) if khop(tu_khoa, m["ma"], m["ten"])
              and (not noi_che_bien or m["noiCheBien"] == noi_che_bien)]
    dem = {"Đang bán": sum(m["trangThai"] == "Đang bán" for m in tat_ca),
           "Tạm ngưng": sum(m["trangThai"] == "Tạm ngưng" for m in tat_ca)}
    return danh_sach([m for m in tat_ca if not trang_thai or m["trangThai"] == trang_thai], 1, 200, demTheo=dem)


@router.post("/thuc-don/mon/{mon_id}/tam-ngung")
def tam_ngung(mon_id: int, body: LyDo, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(DOI_TINH_TRANG)):
    dich_vu.tam_ngung(conn, nguoi, mon_id, body.ly_do)
    return truy_van.tinh_trang_ban(conn, mon_id)[0]


@router.post("/thuc-don/mon/{mon_id}/mo-ban-lai")
def mo_ban_lai(mon_id: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(DOI_TINH_TRANG)):
    dich_vu.mo_ban_lai(conn, nguoi, mon_id)
    return truy_van.tinh_trang_ban(conn, mon_id)[0]


@router.get("/thuc-don/thuc-don-dang-ban")
def thuc_don_dang_ban(conn=Depends(ket_noi), _=Depends(yeu_cau_quyen("QUAN_LY_CA", "BEP_TRUONG", "CHU_QUAN"))):
    from app.chung.ket_noi import nhieu
    dong = nhieu(conn, "SELECT n.ten AS nhom, m.ten, m.don_vi_ban, g.gia FROM mon m JOIN nhom_mon n ON n.id = m.nhom_mon_id"
                       " JOIN v_gia_hien_hanh g ON g.mon_id = m.id WHERE m.trang_thai = 'Đang bán'"
                       " ORDER BY n.thu_tu, m.ma")
    nhom: dict[str, list] = {}
    for d in dong:
        nhom.setdefault(d["nhom"], []).append({"ten": d["ten"], "donViBan": d["don_vi_ban"], "gia": d["gia"]})
    return {"inLuc": dong_ho.bay_gio(conn), "nhom": [{"ten": k, "mon": v} for k, v in nhom.items()]}
