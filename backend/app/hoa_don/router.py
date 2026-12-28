"""F1.5 Hóa đơn và thanh toán – đường dẫn API (thiết kế backend 19)."""
from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, Query
from pydantic import Field

from app.chung import dong_ho
from app.chung.ket_noi import ket_noi
from app.chung.kieu import ChuoiCo, MoHinh, Ngay, NgayGio, SoDong, Trang, danh_sach, dem_theo
from app.chung.loi import khong_hop_le
from app.chung.xac_thuc import NguoiGoi, yeu_cau_quyen
from app.hoa_don import danh_muc as dm, dich_vu as dv, tinh_tien

router = APIRouter(tags=["F1.5 Hóa đơn và thanh toán"])
THU_NGAN_TT = yeu_cau_quyen("THU_NGAN_TT", "DONG_QUAN:Thanh toán bàn cuối")
THU_NGAN = yeu_cau_quyen("THU_NGAN", "QUAN_LY_CA", "CHU_QUAN", "DONG_QUAN:Thanh toán bàn cuối")
DUYET = yeu_cau_quyen("QUAN_LY_CA", "CHU_QUAN")
# Sau nửa đêm quản lý ca hết ca nhưng có tên trong danh sách đóng quán vẫn nhận chốt ca để chốt báo cáo (QT-NV-04)
XEM_CHOT_CA = yeu_cau_quyen("THU_NGAN", "CHOT_CA_TRE", "QUAN_LY_CA", "CHU_QUAN", "DONG_QUAN:Chốt ca", "DONG_QUAN:Duyệt và chốt báo cáo")
NHAN_CHOT_CA = yeu_cau_quyen("QUAN_LY_CA", "CHU_QUAN", "DONG_QUAN:Duyệt và chốt báo cáo")
CHOT_CA = yeu_cau_quyen("THU_NGAN", "CHOT_CA_TRE", "DONG_QUAN:Chốt ca")        # hết ca còn 30 phút để chốt (QT-HD-07)
CHU_QUAN = yeu_cau_quyen("CHU_QUAN")
DA_DANG_NHAP = yeu_cau_quyen("DA_DANG_NHAP")


class DongTach(MoHinh):
    dong_order_id: int
    so_luong: int = Field(gt=0)


class LapHoaDon(MoHinh):
    ma_thanh_vien: str | None = Field(None, description="Quét QR thành viên (dùng được voucher)")
    sdt: str | None = Field(None, description="Gắn bằng số điện thoại (chỉ tích điểm)")
    voucher_id: int | None = None
    tach: list[list[DongTach]] | None = Field(None, min_length=1, description="F1.5.2: mỗi phần tử là một hóa đơn tách")
    hoa_don_id: int | None = Field(None, description="Chỉ gắn khách vào hóa đơn tạm này (hóa đơn tách), không lập lại")
    khach_cua_hoa_don_id: int | None = Field(None, description="Lập lại và giữ khách đã gắn ở hóa đơn này")


class LyDo(MoHinh):
    ly_do: str = Field(min_length=1)


class Khoan(MoHinh):
    phuong_thuc_tt_id: int | None = None
    ma: str | None = None
    so_tien: int = Field(gt=0)
    tien_khach_dua: int | None = None
    ma_giao_dich: str | None = None


class ThanhToan(MoHinh):
    phien_ban: int
    khoan: list[Khoan] = Field(description="Rỗng khi tổng phải trả bằng 0")


class DeNghiGiam(MoHinh):
    loai_giam: Literal["%", "Số tiền"]
    muc_giam: float = Field(gt=0)
    nhom_ly_do: Literal["Món lỗi", "Phục vụ chậm", "Sự cố", "Khác"]
    ly_do_chi_tiet: str = Field(min_length=1)


# --------------------------------------------------------------------------- F1.5.1, F1.5.2, F1.5.3
@router.get("/thu-ngan/ban-cho-thanh-toan")
def ban_cho_thanh_toan(conn=Depends(ket_noi), _=Depends(THU_NGAN)):
    return dv.ban_cho_thanh_toan(conn)


@router.post("/order/{order_id}/hoa-don", status_code=201)
def lap_hoa_don(order_id: int, body: LapHoaDon | None = None, conn=Depends(ket_noi), ng: NguoiGoi = Depends(THU_NGAN_TT)):
    body = body or LapHoaDon()
    if body.hoa_don_id is not None:
        return [tinh_tien.chi_tiet(conn, dv.gan_khach(conn, ng, order_id, body.hoa_don_id, body.ma_thanh_vien, body.sdt))]
    tach = [[x.model_dump() for x in hd] for hd in body.tach] if body.tach else None
    ids = dv.lap(conn, ng, order_id, tach, body.ma_thanh_vien, body.sdt, body.voucher_id, body.khach_cua_hoa_don_id)
    kq = [tinh_tien.chi_tiet(conn, i) for i in ids]
    if body.voucher_id:
        kq[0]["lyDoKhongApVoucher"] = tinh_tien.ly_do_khong_ap_voucher(conn, ids[0], body.voucher_id)
    return kq


@router.get("/hoa-don")
def tra_cuu(so: str | None = None, ban: str | None = None, ngay_kd: Ngay | None = Query(None, alias="ngayKd"),
            phan_ca_id: int | None = Query(None, alias="phanCaId"), ca: str | None = None, trang_thai: str | None = Query(None, alias="trangThai"),
            trang: Trang = 1, so_dong: SoDong = 50, conn=Depends(ket_noi), _=Depends(THU_NGAN)):
    ds = dv.tra_cuu(conn, so, ban, ngay_kd, phan_ca_id, trang_thai, ca)
    return danh_sach(ds, trang, so_dong, demTheo=dem_theo(ds, "trangThai"))


@router.get("/hoa-don/{h_id}")
def xem_hoa_don(h_id: int, conn=Depends(ket_noi), _=Depends(THU_NGAN)):
    return tinh_tien.chi_tiet(conn, h_id)


@router.get("/hoa-don/{h_id}/uu-dai")
def uu_dai(h_id: int, conn=Depends(ket_noi), _=Depends(THU_NGAN)):
    return dv.uu_dai(conn, h_id)


@router.post("/hoa-don/{h_id}/in")
def in_hoa_don(h_id: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(THU_NGAN)):
    return dv.in_hoa_don(conn, ng, h_id)


@router.post("/hoa-don/{h_id}/huy")
def huy_hoa_don(h_id: int, body: LyDo, conn=Depends(ket_noi), ng: NguoiGoi = Depends(THU_NGAN_TT)):
    dv.huy(conn, ng, h_id, body.ly_do)
    return tinh_tien.chi_tiet(conn, h_id)


@router.post("/hoa-don/{h_id}/thanh-toan")
def thanh_toan(h_id: int, body: ThanhToan, conn=Depends(ket_noi), ng: NguoiGoi = Depends(THU_NGAN_TT)):
    return dv.thanh_toan(conn, ng, h_id, body.phien_ban, [k.model_dump() for k in body.khoan])


@router.get("/phuong-thuc-tt")
def phuong_thuc(conn=Depends(ket_noi), _=Depends(yeu_cau_quyen(
        "NHAN_VIEN", "THU_NGAN", "DONG_QUAN:Thanh toán bàn cuối", "DONG_QUAN:Chốt ca"))):
    from app.quan_tri.dich_vu_danh_muc import phuong_thuc as ds
    return [p for p in ds(conn, chi_dang_dung=True) if p["hienTrenManTt"]]


# --------------------------------------------------------------------------- F1.5.4 giảm giá ngoài chương trình
@router.post("/order/{order_id}/de-nghi-giam-gia", status_code=201)
def de_nghi_giam(order_id: int, body: DeNghiGiam, conn=Depends(ket_noi), ng: NguoiGoi = Depends(THU_NGAN_TT)):
    id_ = dv.de_nghi_giam_gia(conn, ng, order_id, body.model_dump())
    return next(g for g in dv.giam_gia(conn, None) if g["id"] == id_)


@router.get("/giam-gia")
def ds_giam_gia(trang_thai: str | None = Query("Chờ duyệt", alias="trangThai"), conn=Depends(ket_noi), _=Depends(DUYET)):
    return dv.giam_gia(conn, trang_thai or None)


@router.post("/giam-gia/{id_}/duyet")
def duyet_giam(id_: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(DUYET)):
    dv.duyet_giam_gia(conn, ng, id_, True, None)
    return next(g for g in dv.giam_gia(conn, None) if g["id"] == id_)


@router.post("/giam-gia/{id_}/tu-choi")
def tu_choi_giam(id_: int, body: LyDo, conn=Depends(ket_noi), ng: NguoiGoi = Depends(DUYET)):
    dv.duyet_giam_gia(conn, ng, id_, False, body.ly_do)
    return next(g for g in dv.giam_gia(conn, None) if g["id"] == id_)


# --------------------------------------------------------------------------- F1.5.6 hoàn tiền
class DongHoan(MoHinh):
    dong_hoa_don_id: int
    so_luong: int = Field(gt=0)
    so_tien: int | None = Field(None, gt=0)
    da_phuc_vu: bool | None = None


class HoanTien(MoHinh):
    phuong_thuc_tt_id: int
    ly_do: str = Field(min_length=1)
    ma_giao_dich: str | None = Field(None, description="Có thể để trống, nhập lúc chi")
    dong: list[DongHoan] = Field(min_length=1)


@router.post("/hoa-don/{h_id}/hoan-tien", status_code=201)
def lap_hoan_tien(h_id: int, body: HoanTien, conn=Depends(ket_noi), ng: NguoiGoi = Depends(THU_NGAN_TT)):
    d = body.model_dump()
    return dv.chi_tiet_hoan_tien(conn, dv.lap_hoan_tien(conn, ng, h_id, d))


@router.get("/hoan-tien")
def ds_hoan_tien(trang_thai: str | None = Query(None, alias="trangThai"), conn=Depends(ket_noi), _=Depends(THU_NGAN)):
    return dv.hoan_tien(conn, trang_thai)


@router.post("/hoan-tien/{id_}/duyet")
def duyet_hoan(id_: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(DUYET)):
    dv.duyet_hoan_tien(conn, ng, id_, True)
    return dv.chi_tiet_hoan_tien(conn, id_)


class ChiHoan(MoHinh):
    ma_giao_dich: str | None = Field(None, description="Bắt buộc nếu hoàn bằng chuyển khoản, thẻ")


@router.post("/hoan-tien/{id_}/chi")
def chi_hoan(id_: int, body: ChiHoan | None = None, conn=Depends(ket_noi), ng: NguoiGoi = Depends(THU_NGAN_TT)):
    dv.chi_hoan_tien(conn, ng, id_, body.ma_giao_dich if body else None)
    return dv.chi_tiet_hoan_tien(conn, id_)


@router.post("/hoan-tien/{id_}/tu-choi")
def tu_choi_hoan(id_: int, body: LyDo, conn=Depends(ket_noi), ng: NguoiGoi = Depends(DUYET)):
    dv.duyet_hoan_tien(conn, ng, id_, False, body.ly_do)
    return dv.chi_tiet_hoan_tien(conn, id_)


# --------------------------------------------------------------------------- F1.5.7, F1.5.8 cọc decor
class ThuCoc(MoHinh):
    phuong_thuc_tt_id: int
    ma_giao_dich: str | None = None


@router.get("/coc/cho-thu")
def coc_cho_thu(conn=Depends(ket_noi), _=Depends(THU_NGAN)):
    return dv.coc_cho_thu(conn)


@router.post("/yeu-cau-decor/{y_id}/thu-coc", status_code=201)
def thu_coc(y_id: int, body: ThuCoc, conn=Depends(ket_noi), ng: NguoiGoi = Depends(THU_NGAN_TT)):
    dv.thu_coc(conn, ng, y_id, body.phuong_thuc_tt_id, body.ma_giao_dich)
    from app.ban.dich_vu_dat_ban import yeu_cau_decor
    return yeu_cau_decor(conn, y_id)


@router.post("/phieu-thu-coc/{t_id}/hoan-coc", status_code=201)
def lap_hoan_coc(t_id: int, body: ThuCoc, conn=Depends(ket_noi), ng: NguoiGoi = Depends(THU_NGAN_TT)):
    return {"id": dv.lap_hoan_coc(conn, ng, t_id, body.phuong_thuc_tt_id, body.ma_giao_dich)}


@router.get("/hoan-coc")
def ds_hoan_coc(conn=Depends(ket_noi), _=Depends(THU_NGAN)):
    """F1.5.8: cọc của đặt phòng đã hủy đủ sớm nhưng chưa lập phiếu hoàn, và các phiếu hoàn cọc."""
    return dv.ds_hoan_coc(conn)


class XuLyHoanCoc(MoHinh):
    ma_giao_dich: str | None = None          # khi chi tiền
    ly_do: str | None = Field(None, max_length=200)      # bắt buộc khi từ chối (QT-HD-11)


@router.post("/hoan-coc/{id_}/{hanh_dong}")
def xu_ly_hoan_coc(id_: int, hanh_dong: Literal["duyet", "tu-choi", "chi"], body: XuLyHoanCoc | None = None, conn=Depends(ket_noi),
                   ng: NguoiGoi = Depends(yeu_cau_quyen("QUAN_LY_CA", "CHU_QUAN", "THU_NGAN_TT"))):
    dv.xu_ly_hoan_coc(conn, ng, id_, hanh_dong, body.ma_giao_dich if body else None, body.ly_do if body else None)
    from app.chung.ket_noi import mot
    r = mot(conn, "SELECT id, so_phieu, trang_thai FROM phieu_hoan_coc WHERE id = ?", (id_,))
    return {"id": r["id"], "soPhieu": r["so_phieu"], "trangThai": r["trang_thai"]}


# --------------------------------------------------------------------------- F1.5.9 chốt ca
class TienDauCa(MoHinh):
    so_tien: int = Field(ge=0, le=100_000_000)      # chặn gõ thừa số 0


@router.get("/tien-dau-ca")
def ds_tien_dau_ca(ngay_kd: Ngay | None = Query(None, alias="ngayKd"), conn=Depends(ket_noi), _=Depends(NHAN_CHOT_CA)):
    return dv.ds_tien_dau_ca(conn, ngay_kd or dong_ho.ngay_kd(conn))


@router.put("/tien-dau-ca/{phan_ca_id}")
def giao_tien_dau_ca(phan_ca_id: int, body: TienDauCa, conn=Depends(ket_noi), ng: NguoiGoi = Depends(NHAN_CHOT_CA)):
    dv.giao_tien_dau_ca(conn, ng, phan_ca_id, body.so_tien)
    return {"phanCaId": phan_ca_id, "soTien": body.so_tien}


@router.post("/tien-dau-ca/{phan_ca_id}/xac-nhan")
def xac_nhan_tien_dau_ca(phan_ca_id: int, body: TienDauCa, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHOT_CA)):
    dv.xac_nhan_tien_dau_ca(conn, ng, phan_ca_id, body.so_tien)
    return {"phanCaId": phan_ca_id, "soTien": body.so_tien}


class ChotCa(MoHinh):
    so_thuc_te: dict[str, int] = Field(description="Theo mã phương thức, ví dụ {\"TM\": 5230000}")
    ly_do_chenh_lech: str | None = None


class GuiLaiChotCa(MoHinh):
    so_thuc_te: dict[str, int]
    ly_do_chenh_lech: str | None = None


@router.get("/chot-ca/xem-truoc")
def xem_truoc(conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHOT_CA)):
    return dv.xem_truoc_chot_ca(conn, ng)


@router.post("/chot-ca", status_code=201)
def chot_ca(body: ChotCa, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHOT_CA)):
    return dv.chi_tiet_chot_ca(conn, dv.chot_ca(conn, ng, body.so_thuc_te, body.ly_do_chenh_lech))


@router.get("/chot-ca")
def ds_chot_ca(ngay_kd: Ngay | None = Query(None, alias="ngayKd"), conn=Depends(ket_noi), _=Depends(XEM_CHOT_CA)):
    from app.chung.ket_noi import nhieu
    return [dv.chi_tiet_chot_ca(conn, r["id"]) for r in nhieu(conn, "SELECT id FROM phieu_chot_ca WHERE ngay_kd = ? ORDER BY id",
                                                             (ngay_kd or dong_ho.ngay_kd(conn),))]


@router.get("/chot-ca/{id_}")
def xem_chot_ca(id_: int, conn=Depends(ket_noi), _=Depends(XEM_CHOT_CA)):
    return dv.chi_tiet_chot_ca(conn, id_)


@router.post("/chot-ca/{id_}/nhan")
def nhan_chot_ca(id_: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(NHAN_CHOT_CA)):
    dv.xu_ly_chot_ca(conn, ng, id_, "nhan")
    return dv.chi_tiet_chot_ca(conn, id_)


@router.post("/chot-ca/{id_}/tra-lai")
def tra_lai_chot_ca(id_: int, body: LyDo, conn=Depends(ket_noi), ng: NguoiGoi = Depends(NHAN_CHOT_CA)):
    dv.xu_ly_chot_ca(conn, ng, id_, "tra-lai", body.ly_do)
    return dv.chi_tiet_chot_ca(conn, id_)


@router.put("/chot-ca/{id_}")
def gui_lai_chot_ca(id_: int, body: GuiLaiChotCa, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHOT_CA)):
    dv.xu_ly_chot_ca(conn, ng, id_, "gui-lai", so_thuc_te=body.so_thuc_te, ly_do_chenh=body.ly_do_chenh_lech)
    return dv.chi_tiet_chot_ca(conn, id_)


# --------------------------------------------------------------------------- F1.5.10, F1.5.11 danh mục
class ChuongTrinh(MoHinh):
    ma: str | None = None
    ten: ChuoiCo | None = None
    loai_giam: Literal["%", "Số tiền"] | None = None
    muc_giam: float | None = Field(None, gt=0)
    giam_toi_da: int | None = Field(None, gt=0)
    hoa_don_toi_thieu: int | None = Field(None, ge=0)
    pham_vi: Literal["Toàn hóa đơn", "Theo nhóm món", "Theo món"] | None = None
    gio_tu: str | None = Field(None, pattern=r"^([01][0-9]|2[0-3]):[0-5][0-9]$")
    gio_den: str | None = Field(None, pattern=r"^([01][0-9]|2[0-3]):[0-5][0-9]$")
    thu_ap_dung: str | None = Field(None, pattern=r"^[2-8]{1,7}$")
    hieu_luc_tu: NgayGio | None = None
    hieu_luc_den: NgayGio | None = None
    dang_dung: bool | None = None
    nhom_mon_ids: list[int] | None = None
    mon_ids: list[int] | None = None


class PhuThu(MoHinh):
    ma: str | None = None
    ten: ChuoiCo | None = None
    loai: Literal["Phòng riêng", "Ngày lễ"] | None = None
    cach_tinh: Literal["%", "Số tiền"] | None = None
    gia_tri: float | None = Field(None, ge=0, description="0: ngày lễ, phòng riêng có khai nhưng không thu thêm")
    hieu_luc_tu: Ngay | None = None
    hieu_luc_den: Ngay | None = None
    dang_dung: bool | None = None
    khu_vuc_ids: list[int] | None = None


class NgayLe(MoHinh):
    ngay: Ngay
    ten: str = Field(min_length=1)
    phu_thu_id: int
    ghi_de: bool = Field(False, description="Sửa ngày lễ đã có; không đặt mà trùng ngày thì báo lỗi")

@router.get("/chuong-trinh-giam-gia")
def ds_chuong_trinh(conn=Depends(ket_noi), _=Depends(yeu_cau_quyen("CHU_QUAN", "QUAN_LY_CA"))):
    return dm.chuong_trinh(conn)


@router.post("/chuong-trinh-giam-gia", status_code=201)
def them_chuong_trinh(body: ChuongTrinh, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    d = body.model_dump(exclude_unset=True)
    thieu = [k for k in ("ma", "ten", "loai_giam", "muc_giam", "pham_vi", "hieu_luc_tu") if d.get(k) is None]
    if thieu:
        raise khong_hop_le("Thiếu " + ", ".join(thieu))
    return dm.chuong_trinh(conn, dm.ghi_chuong_trinh(conn, ng, None, d))[0]


@router.patch("/chuong-trinh-giam-gia/{id_}")
def sua_chuong_trinh(id_: int, body: ChuongTrinh, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    return dm.chuong_trinh(conn, dm.ghi_chuong_trinh(conn, ng, id_, body.model_dump(exclude_unset=True)))[0]


@router.get("/phu-thu")
def ds_phu_thu(conn=Depends(ket_noi), _=Depends(yeu_cau_quyen("CHU_QUAN", "QUAN_LY_CA"))):
    return dm.phu_thu(conn)


@router.post("/phu-thu", status_code=201)
def them_phu_thu(body: PhuThu, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    d = body.model_dump(exclude_unset=True)
    thieu = [k for k in ("ma", "ten", "loai", "cach_tinh", "gia_tri") if d.get(k) is None]
    if thieu:
        raise khong_hop_le("Thiếu " + ", ".join(thieu))
    dm.ghi_phu_thu(conn, ng, None, d)
    return dm.phu_thu(conn)


@router.patch("/phu-thu/{id_}")
def sua_phu_thu(id_: int, body: PhuThu, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dm.ghi_phu_thu(conn, ng, id_, body.model_dump(exclude_unset=True))
    return dm.phu_thu(conn)


@router.put("/ngay-le")
def ghi_ngay_le(body: NgayLe, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dm.ghi_ngay_le(conn, ng, body.ngay, body.ten, body.phu_thu_id, ghi_de=body.ghi_de)
    return dm.phu_thu(conn)


@router.delete("/ngay-le/{ngay}")
def xoa_ngay_le(ngay: Ngay, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dm.ghi_ngay_le(conn, ng, ngay, None, None, xoa=True)
    return dm.phu_thu(conn)
