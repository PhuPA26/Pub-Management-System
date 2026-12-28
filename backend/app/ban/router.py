"""F1.1 Bàn, đặt bàn và decor – đường dẫn API (thiết kế backend 17)."""
from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, File, Path, Query, UploadFile
from fastapi.responses import FileResponse
from pydantic import Field

from app.ban import dich_vu_ban as dvb, dich_vu_dat_ban as dvd, dich_vu_decor as dvc, khach_bo_ve as dvk
from app.ban.chung import quyen_xep
from app.chung import cau_hinh, dong_ho
from app.chung.ket_noi import ket_noi
from app.chung.kieu import ChuoiCo, MoHinh, Ngay, NgayGio, Sdt, SoDong, Trang, che_sdt, danh_sach, dem_theo
from app.chung.loi import khong_tim_thay
from app.chung.xac_thuc import NguoiGoi, co_mot_quyen, yeu_cau_quyen

router = APIRouter(tags=["F1.1 Bàn, đặt bàn, decor"])
DA_DANG_NHAP = yeu_cau_quyen("DA_DANG_NHAP")
XEP = yeu_cau_quyen("THU_NGAN_BAN", "QUAN_LY_CA")
PHU_TRACH_BAN = yeu_cau_quyen("THU_NGAN_BAN")
QLC = yeu_cau_quyen("QUAN_LY_CA")
XEM_DAT = yeu_cau_quyen("THU_NGAN_BAN", "THU_NGAN", "QUAN_LY_CA", "CHU_QUAN")
CHU_QUAN = yeu_cau_quyen("CHU_QUAN")
XEM_DECOR = yeu_cau_quyen("QUAN_LY_CA", "CHU_QUAN")
# Đọc dữ liệu dùng chung: tài khoản cá nhân, và máy nào có màn dùng tới (QT-NV-07)
XEM_BAN = yeu_cau_quyen("NHAN_VIEN", "THU_NGAN", "PHUC_VU", "DONG_QUAN:Thanh toán bàn cuối", "DONG_QUAN:Chốt ca")
XEM_BANG_GIA_DECOR = yeu_cau_quyen("NHAN_VIEN")
PHUC_VU = yeu_cau_quyen("PHUC_VU", "QUAN_LY_CA")
DON_BAN = yeu_cau_quyen("PHUC_VU", "THU_NGAN_BAN", "QUAN_LY_CA")


def _dat(conn, ng: NguoiGoi, d: dict) -> dict:
    """Đặt bàn trả cho nhân viên: người xử lý đặt bàn đó phải gọi được cho khách nên thấy đủ số điện thoại (QT-BG-01),
    chủ quán cũng vậy; người khác thấy số đã che (NFR-10)."""
    return d if co_mot_quyen(conn, ng, "CHU_QUAN", *quyen_xep(d["loaiBan"])) else {**d, "sdtKhach": che_sdt(d["sdtKhach"])}
# --------------------------------------------------------------------------- F1.1.1 sơ đồ bàn, xếp bàn
class XepBan(MoHinh):
    so_khach: int = Field(gt=0)
    nhan_dat_truoc: bool = False
    dat_ban_id: int | None = None
    ghep: list[str] = []


class YeuCauVip(MoHinh):
    so_khach: int = Field(gt=0)
    ban: str | None = None


class BanDich(MoHinh):
    ban_dich: str = Field(min_length=1)


class GopBan(BanDich):
    cach: Literal["Dồn sang", "Kê chung"]


class DongTach(MoHinh):
    dong_order_id: int
    so_luong: int = Field(gt=0)


class TachBan(MoHinh):
    ban_dich: str = Field(min_length=1)
    so_khach: int = Field(gt=0)
    dong: list[DongTach] = Field(min_length=1)


@router.get("/khu-vuc")
def ds_khu_vuc(conn=Depends(ket_noi), _=Depends(DA_DANG_NHAP)):
    return dvb.khu_vuc(conn)


@router.get("/ban")
def ds_ban(khu_vuc: str | None = Query(None, alias="khuVuc"), so_khach: int | None = Query(None, alias="soKhach"),
           trang_thai: str | None = Query(None, alias="trangThai"), conn=Depends(ket_noi), _=Depends(XEM_BAN)):
    ds = dvb.ban(conn, khu_vuc, so_khach)
    return danh_sach([b for b in ds if not trang_thai or b["trangThai"] == trang_thai], 1, 200,
                     demTheo=dem_theo(ds, "trangThai"))


@router.get("/ban/{ma}")
def xem_ban(ma: str, conn=Depends(ket_noi), _=Depends(XEM_BAN)):
    from app.ban.chung import lay_ban
    return dvb.ban(conn, ban_id=lay_ban(conn, ma)["id"])[0]


@router.post("/ban/{ma}/xep")
def xep_ban(ma: str, body: XepBan, conn=Depends(ket_noi), ng: NguoiGoi = Depends(XEP)):
    return dvb.xep_ban(conn, ng, ma, body.so_khach, body.nhan_dat_truoc, body.dat_ban_id, body.ghep)


@router.post("/ban/yeu-cau-vip")
def yeu_cau_vip(body: YeuCauVip, conn=Depends(ket_noi), ng: NguoiGoi = Depends(PHU_TRACH_BAN)):
    return dvb.yeu_cau_vip(conn, ng, body.so_khach, body.ban)


@router.post("/ban/{ma}/chuyen")
def chuyen_ban(ma: str, body: BanDich, conn=Depends(ket_noi), ng: NguoiGoi = Depends(XEP)):
    return dvb.chuyen_ban(conn, ng, ma, body.ban_dich)


@router.post("/ban/{ma}/gop")
def gop_ban(ma: str, body: GopBan, conn=Depends(ket_noi), ng: NguoiGoi = Depends(XEP)):
    return dvb.gop_ban(conn, ng, ma, body.ban_dich, body.cach)


@router.post("/ban/{ma}/tach")
def tach_ban(ma: str, body: TachBan, conn=Depends(ket_noi), ng: NguoiGoi = Depends(XEP)):
    return dvb.tach_ban(conn, ng, ma, body.ban_dich, body.so_khach, [d.model_dump() for d in body.dong])


@router.post("/ban/{ma}/don-xong")
def don_xong(ma: str, conn=Depends(ket_noi), ng: NguoiGoi = Depends(DON_BAN)):
    return dvb.don_xong(conn, ng, ma)


@router.post("/ban/{ma}/yeu-cau-thanh-toan")
def yeu_cau_thanh_toan(ma: str, conn=Depends(ket_noi), ng: NguoiGoi = Depends(PHUC_VU)):
    return dvb.yeu_cau_thanh_toan(conn, ng, ma)


# --------------------------------------------------------------------------- khách đi mà không trả tiền (QT-HD-12)
class LyDoKhachDi(MoHinh):
    ly_do: str = Field(min_length=1)


@router.post("/ban/{ma}/khach-di")
def khach_di(ma: str, body: LyDoKhachDi, conn=Depends(ket_noi), ng: NguoiGoi = Depends(DON_BAN)):
    return dvk.khach_di(conn, ng, ma, body.ly_do)


@router.post("/ban/{ma}/khach-bo-ve", status_code=201)
def bao_khach_bo_ve(ma: str, body: LyDoKhachDi, conn=Depends(ket_noi),
                    ng: NguoiGoi = Depends(yeu_cau_quyen("PHUC_VU", "THU_NGAN_BAN", "THU_NGAN"))):
    return {"id": dvk.bao(conn, ng, ma, body.ly_do)}


@router.get("/khach-bo-ve/cho-duyet")
def khach_bo_ve_cho_duyet(conn=Depends(ket_noi), _=Depends(QLC)):
    return dvk.cho_duyet(conn)


@router.post("/khach-bo-ve/{id_}/duyet")
def duyet_khach_bo_ve(id_: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(QLC)):
    return dvk.duyet(conn, ng, id_)


@router.post("/khach-bo-ve/{id_}/tu-choi")
def tu_choi_khach_bo_ve(id_: int, body: LyDoKhachDi, conn=Depends(ket_noi), ng: NguoiGoi = Depends(QLC)):
    return dvk.tu_choi(conn, ng, id_, body.ly_do)


# --------------------------------------------------------------------------- F1.1.2 đặt bàn, F1.1.5 phòng VIP
class PhuKienChon(MoHinh):
    phu_kien_decor_id: int | None = None
    ten_ngoai_bang_gia: str | None = None
    so_luong: int = Field(1, gt=0)


class DecorChon(MoHinh):
    goi_decor_id: int | None = None
    dip: str | None = None
    chu_the_hien: str | None = None
    mau_chu_dao: str | None = None
    ghi_chu_decor: str | None = None
    phu_kien: list[PhuKienChon] = []


class DatBanMoi(MoHinh):
    loai: Literal["Đặt trước", "Danh sách chờ"] = "Đặt trước"
    kenh: Literal["Tại quầy", "Điện thoại", "Zalo"]
    ten_khach: ChuoiCo | None = None
    sdt_khach: Sdt | None = None
    so_khach: int = Field(gt=0)
    gio_hen: NgayGio | None = None
    ban_id: int | None = None
    khu_vuc_mong_muon_id: int | None = None
    ghi_chu: str | None = None


class DatBanSua(MoHinh):
    gio_hen: NgayGio | None = None
    so_khach: int | None = Field(None, gt=0)
    ban_id: int | None = None
    ten_khach: ChuoiCo | None = None
    sdt_khach: Sdt | None = None
    ghi_chu: str | None = None


class XacNhanDat(MoHinh):
    ban_id: int
    decor: DecorChon | None = None


class LyDo(MoHinh):
    ly_do: str = Field(min_length=1)


class HuyDat(MoHinh):
    ly_do: str = Field(min_length=1)
    ben_huy: Literal["Khách", "Nhân viên"] = "Khách"


class DatPhong(DecorChon):
    kenh: Literal["Tại quầy", "Điện thoại", "Zalo"]
    ten_khach: str = Field(min_length=1)
    sdt_khach: Sdt
    so_khach: int = Field(gt=0)
    gio_hen: NgayGio
    ban_id: int
    ghi_chu: str | None = None


class SuaDecor(MoHinh):
    goi_decor_id: int | None = None
    dip: str | None = None
    chu_the_hien: str | None = None
    mau_chu_dao: str | None = None
    ghi_chu: str | None = None
    phu_kien_them: list[PhuKienChon] = []


@router.get("/dat-ban")
def ds_dat_ban(ngay: Ngay | None = None, trang_thai: str | None = Query(None, alias="trangThai"),
               loai_ban: str | None = Query(None, alias="loaiBan"), loai: str | None = None,
               tu_ngay: Ngay | None = Query(None, alias="tuNgay"), trang: Trang = 1, so_dong: SoDong = 50,
               conn=Depends(ket_noi), ng: NguoiGoi = Depends(XEM_DAT)):
    """Theo một ngày kinh doanh (mặc định hôm nay), hoặc tuNgay: mọi đặt bàn từ ngày đó trở đi (F1.1.5)."""
    ds = dvd.danh_sach(conn, None if tu_ngay else ngay or dong_ho.ngay_kd(conn), trang_thai, loai_ban, loai, tu_ngay)
    return danh_sach([_dat(conn, ng, d) for d in ds], trang, so_dong, demTheo=dem_theo(ds, "trangThai"))


@router.get("/dat-ban/{id_}")
def xem_dat_ban(id_: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(XEM_DAT)):
    return _dat(conn, ng, dvd.chi_tiet(conn, id_))


@router.post("/dat-ban", status_code=201)
def dat_ban(body: DatBanMoi, conn=Depends(ket_noi), ng: NguoiGoi = Depends(yeu_cau_quyen("THU_NGAN_BAN"))):
    return _dat(conn, ng, dvd.chi_tiet(conn, dvd.dat_ban(conn, ng, body.model_dump())))


@router.patch("/dat-ban/{id_}")
def sua_dat_ban(id_: int, body: DatBanSua, conn=Depends(ket_noi), ng: NguoiGoi = Depends(XEP)):
    dvd.sua_dat_ban(conn, ng, id_, body.model_dump(exclude_unset=True))
    return _dat(conn, ng, dvd.chi_tiet(conn, id_))


@router.post("/dat-ban/{id_}/xac-nhan")
def xac_nhan_dat(id_: int, body: XacNhanDat, conn=Depends(ket_noi), ng: NguoiGoi = Depends(XEP)):
    dvd.xac_nhan(conn, ng, id_, body.ban_id, body.decor.model_dump() if body.decor else None)
    return _dat(conn, ng, dvd.chi_tiet(conn, id_))


@router.post("/dat-ban/{id_}/tu-choi")
def tu_choi_dat(id_: int, body: LyDo, conn=Depends(ket_noi), ng: NguoiGoi = Depends(XEP)):
    dvd.tu_choi(conn, ng, id_, body.ly_do)
    return _dat(conn, ng, dvd.chi_tiet(conn, id_))


@router.post("/dat-ban/{id_}/huy")
def huy_dat(id_: int, body: HuyDat, conn=Depends(ket_noi), ng: NguoiGoi = Depends(XEP)):
    kq = dvd.huy(conn, ng, id_, body.ly_do, body.ben_huy)
    return {**_dat(conn, ng, dvd.chi_tiet(conn, id_)), "xuLyCoc": kq["coc"]}


@router.post("/dat-ban/{id_}/khong-den")
def khong_den(id_: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(XEP)):
    kq = dvd.khong_den(conn, ng, id_)
    return {**_dat(conn, ng, dvd.chi_tiet(conn, id_)), "xuLyCoc": kq["coc"]}


@router.post("/dat-phong", status_code=201)
def dat_phong(body: DatPhong, conn=Depends(ket_noi), ng: NguoiGoi = Depends(QLC)):
    return _dat(conn, ng, dvd.chi_tiet(conn, dvd.dat_phong(conn, ng, body.model_dump())))


@router.get("/yeu-cau-decor/{id_}")
def xem_yeu_cau_decor(id_: int, conn=Depends(ket_noi), _=Depends(XEM_DAT)):
    return dvd.yeu_cau_decor(conn, id_)


@router.put("/yeu-cau-decor/{id_}")
def sua_yeu_cau_decor(id_: int, body: SuaDecor, conn=Depends(ket_noi), ng: NguoiGoi = Depends(QLC)):
    d = body.model_dump(exclude_unset=True)
    d["phu_kien_them"] = [p.model_dump() for p in body.phu_kien_them]
    dvd.sua_yeu_cau_decor(conn, ng, id_, d)
    return dvd.yeu_cau_decor(conn, id_)


# --------------------------------------------------------------------------- F1.1.6 duyệt phụ kiện ngoài bảng giá
class DuyetPhuKien(MoHinh):
    gia: int = Field(ge=0)
    nguyen_lieu_id: int | None = None
    so_luong_vat_tu: float | None = Field(None, gt=0)


@router.get("/decor/phu-kien-cho-duyet")
def ds_phu_kien_cho_duyet(conn=Depends(ket_noi), _=Depends(CHU_QUAN)):
    return dvc.phu_kien_cho_duyet(conn)


@router.post("/decor/phu-kien-cho-duyet/{id_}/duyet")
def duyet_phu_kien(id_: int, body: DuyetPhuKien, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dvc.duyet_phu_kien(conn, ng, id_, True, body.gia, body.nguyen_lieu_id, body.so_luong_vat_tu, None)
    return dvc.phu_kien_cho_duyet(conn)


@router.post("/decor/phu-kien-cho-duyet/{id_}/tu-choi")
def tu_choi_phu_kien(id_: int, body: LyDo, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dvc.duyet_phu_kien(conn, ng, id_, False, None, None, None, body.ly_do)
    return dvc.phu_kien_cho_duyet(conn)


# --------------------------------------------------------------------------- F1.1.7 lịch decor, F1.1.8 thực hiện
class PhanCong(MoHinh):
    nhan_vien_ids: list[int] = Field(min_length=1)


class HangMuc(MoHinh):
    da_xong: bool = True


@router.get("/decor/lich")
def lich_decor(ngay: Ngay | None = None, conn=Depends(ket_noi), _=Depends(XEM_DECOR)):
    return dvc.lich(conn, ngay or dong_ho.ngay_kd(conn))


@router.get("/decor/viec/{id_}")
def xem_viec(id_: int, conn=Depends(ket_noi), _=Depends(yeu_cau_quyen("QUAN_LY_CA", "CHU_QUAN", "PHUC_VU"))):
    return dvc.chi_tiet_viec(conn, id_)


@router.put("/decor/viec/{id_}/phan-cong")
def phan_cong(id_: int, body: PhanCong, conn=Depends(ket_noi), ng: NguoiGoi = Depends(QLC)):
    dvc.phan_cong(conn, ng, id_, body.nhan_vien_ids)
    return dvc.chi_tiet_viec(conn, id_)


@router.post("/decor/viec/{id_}/hoan-tat")
def hoan_tat(id_: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(QLC)):
    dvc.hoan_tat(conn, ng, id_)
    return dvc.chi_tiet_viec(conn, id_)


@router.post("/decor/viec/{id_}/tra-lai")
def tra_lai(id_: int, body: LyDo, conn=Depends(ket_noi), ng: NguoiGoi = Depends(QLC)):
    dvc.tra_lai(conn, ng, id_, body.ly_do)
    return dvc.chi_tiet_viec(conn, id_)


@router.get("/decor/phuc-vu")
def ds_phuc_vu(ngay: Ngay | None = None, conn=Depends(ket_noi), _=Depends(XEM_DECOR)):
    """Phục vụ có ca trong ngày để giao việc decor (F1.1.7)."""
    return dvc.phuc_vu(conn, ngay or dong_ho.ngay_kd(conn))


@router.get("/decor/viec-cua-toi")
def viec_cua_toi(conn=Depends(ket_noi), ng: NguoiGoi = Depends(PHUC_VU)):
    return dvc.viec_cua_toi(conn, ng)


@router.post("/decor/viec/{id_}/bat-dau")
def bat_dau(id_: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(PHUC_VU)):
    dvc.bat_dau(conn, ng, id_)
    return dvc.chi_tiet_viec(conn, id_)


@router.post("/decor/hang-muc/{id_}")
def danh_dau_hang_muc(id_: int, body: HangMuc | None = None, conn=Depends(ket_noi), ng: NguoiGoi = Depends(PHUC_VU)):
    return dvc.chi_tiet_viec(conn, dvc.danh_dau_hang_muc(conn, ng, id_, (body or HangMuc()).da_xong))


@router.post("/decor/viec/{id_}/anh")
async def tai_anh(id_: int, tep: UploadFile = File(...), conn=Depends(ket_noi), ng: NguoiGoi = Depends(PHUC_VU)):
    dvc.tai_anh(conn, ng, id_, await tep.read(), tep.content_type or "")
    return dvc.chi_tiet_viec(conn, id_)


@router.post("/decor/viec/{id_}/bao-xong")
def bao_xong(id_: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(PHUC_VU)):
    dvc.bao_xong(conn, ng, id_)
    return dvc.chi_tiet_viec(conn, id_)


@router.get("/tep/anh/decor/{ten}", include_in_schema=False)
def anh_decor(ten: str = Path(pattern=r"^decor-\d+-[0-9a-f]{8}\.(jpg|png)$")):
    p = cau_hinh.lay().thu_muc_anh / "decor" / ten
    if not p.exists():
        raise khong_tim_thay("ảnh")
    return FileResponse(p)


# --------------------------------------------------------------------------- F1.1.9 gói decor, F1.1.10 phụ kiện
class VatTuGoi(MoHinh):
    nguyen_lieu_id: int
    so_luong_moi_lan: float = Field(gt=0)


class GoiDecor(MoHinh):
    ma: ChuoiCo | None = None
    ten: ChuoiCo | None = None
    noi_dung: str | None = None
    gia: int | None = Field(None, ge=0)
    dat_truoc_toi_thieu_gio: int | None = Field(None, ge=0)
    thoi_gian_chuan_bi_phut: int | None = Field(None, gt=0)
    dang_dung: bool | None = None
    vat_tu: list[VatTuGoi] | None = None
    hang_muc: list[ChuoiCo] | None = None


class PhuKien(MoHinh):
    ma: ChuoiCo | None = None
    ten: ChuoiCo | None = None
    gia: int | None = Field(None, ge=0)
    don_vi: str | None = None
    nguyen_lieu_id: int | None = None
    so_luong_vat_tu: float | None = Field(None, gt=0)
    dang_dung: bool | None = None


def _bat_buoc(d: dict, *truong: str) -> None:
    thieu = [t for t in truong if d.get(t) in (None, "")]
    if thieu:
        from app.chung.loi import khong_hop_le
        raise khong_hop_le("Thiếu " + ", ".join(thieu))


@router.get("/decor/goi")
def ds_goi(conn=Depends(ket_noi), _=Depends(XEM_BANG_GIA_DECOR)):
    return dvc.goi(conn)


@router.post("/decor/goi", status_code=201)
def them_goi(body: GoiDecor, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    d = body.model_dump(exclude_unset=True)
    _bat_buoc(d, "ma", "ten", "gia", "dat_truoc_toi_thieu_gio", "thoi_gian_chuan_bi_phut")
    return dvc.goi(conn, dvc.ghi_goi(conn, ng, None, d))[0]


@router.patch("/decor/goi/{id_}")
def sua_goi(id_: int, body: GoiDecor, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    return dvc.goi(conn, dvc.ghi_goi(conn, ng, id_, body.model_dump(exclude_unset=True)))[0]


@router.get("/decor/phu-kien")
def ds_phu_kien(conn=Depends(ket_noi), _=Depends(XEM_BANG_GIA_DECOR)):
    return dvc.phu_kien(conn)


@router.post("/decor/phu-kien", status_code=201)
def them_phu_kien(body: PhuKien, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    d = body.model_dump(exclude_unset=True)
    _bat_buoc(d, "ma", "ten", "gia")
    return dvc.phu_kien(conn, dvc.ghi_phu_kien(conn, ng, None, d))[0]


@router.patch("/decor/phu-kien/{id_}")
def sua_phu_kien(id_: int, body: PhuKien, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    return dvc.phu_kien(conn, dvc.ghi_phu_kien(conn, ng, id_, body.model_dump(exclude_unset=True)))[0]
