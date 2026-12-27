"""F1.2 Gọi món, bếp và bar – đường dẫn API (thiết kế backend 18)."""
from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, Query
from pydantic import Field

from app.chung.ket_noi import ket_noi
from app.chung.kieu import MoHinh
from app.chung.xac_thuc import NguoiGoi, yeu_cau_quyen
from app.goi_mon import dich_vu as dv

router = APIRouter(tags=["F1.2 Gọi món, bếp và bar"])
PHUC_VU = yeu_cau_quyen("PHUC_VU", "QUAN_LY_CA")
XEM_ORDER = yeu_cau_quyen("PHUC_VU", "THU_NGAN", "QUAN_LY_CA", "CHU_QUAN")
QLC = yeu_cau_quyen("QUAN_LY_CA")
BEP = yeu_cau_quyen("BEP_BAR", "MAY_BEP", "MAY_BAR")


class DongGui(MoHinh):
    mon_id: int
    so_luong: int = Field(gt=0, le=200)
    ghi_chu: str | None = Field(None, max_length=200)


class GuiMon(MoHinh):
    dong: list[DongGui] = Field(min_length=1)


class SoLuongLyDo(MoHinh):
    so_luong: int = Field(gt=0)
    ly_do: str = Field(min_length=1)


class KhachTraMon(SoLuongLyDo):
    cach_xu_ly: Literal["Làm lại", "Bỏ khỏi hóa đơn"]


class SoLuong(MoHinh):
    so_luong: int = Field(gt=0)


class LyDo(MoHinh):
    ly_do: str = Field(min_length=1)


class LyDoTuyChon(MoHinh):
    ly_do: str | None = None


@router.get("/phuc-vu/ban-cua-toi")
def ban_cua_toi(conn=Depends(ket_noi), ng: NguoiGoi = Depends(PHUC_VU)):
    return dv.ban_cua_toi(conn, ng)


@router.get("/goi-mon/thuc-don")
def thuc_don(conn=Depends(ket_noi), _=Depends(yeu_cau_quyen("PHUC_VU", "QUAN_LY_CA", "CHU_QUAN"))):
    return dv.thuc_don(conn)


@router.get("/ban/{ma}/order")
def order_cua_ban(ma: str, conn=Depends(ket_noi), _=Depends(XEM_ORDER)):
    return dv.order_cua_ban(conn, ma)


@router.get("/order/{order_id}")
def xem_order(order_id: int, conn=Depends(ket_noi), _=Depends(XEM_ORDER)):
    return dv.chi_tiet_order(conn, order_id)


@router.post("/order/{order_id}/gui-mon")
def gui_mon(order_id: int, body: GuiMon, conn=Depends(ket_noi), ng: NguoiGoi = Depends(PHUC_VU)):
    kq = dv.gui_mon(conn, ng, order_id, [d.model_dump() for d in body.dong])
    return {**kq, "order": dv.chi_tiet_order(conn, order_id)}


def _order_cua_dong(conn, dong_id: int) -> int:
    from app.chung.ket_noi import gia_tri
    return gia_tri(conn, "SELECT don_goi_mon_id FROM dong_order WHERE id = ?", (dong_id,))


@router.post("/order/dong/{dong_id}/huy")
def huy_dong(dong_id: int, body: SoLuongLyDo, conn=Depends(ket_noi), ng: NguoiGoi = Depends(PHUC_VU)):
    dv.huy_truoc_che_bien(conn, ng, dong_id, body.so_luong, body.ly_do)
    return dv.chi_tiet_order(conn, _order_cua_dong(conn, dong_id))


@router.post("/order/dong/{dong_id}/de-nghi-huy", status_code=201)
def de_nghi_huy(dong_id: int, body: SoLuongLyDo, conn=Depends(ket_noi), ng: NguoiGoi = Depends(PHUC_VU)):
    return {"huyMonId": dv.de_nghi_huy(conn, ng, dong_id, body.so_luong, body.ly_do),
            "order": dv.chi_tiet_order(conn, _order_cua_dong(conn, dong_id))}


@router.post("/order/dong/{dong_id}/khach-tra-mon", status_code=201)
def khach_tra_mon(dong_id: int, body: KhachTraMon, conn=Depends(ket_noi), ng: NguoiGoi = Depends(PHUC_VU)):
    """QT-BG-14: món đã bưng ra bị lỗi, khách trả lại."""
    return {"huyMonId": dv.de_nghi_huy(conn, ng, dong_id, body.so_luong, body.ly_do, body.cach_xu_ly),
            "order": dv.chi_tiet_order(conn, _order_cua_dong(conn, dong_id))}


@router.post("/order/dong/{dong_id}/tra-lai")
def tra_lai(dong_id: int, body: SoLuong, conn=Depends(ket_noi), ng: NguoiGoi = Depends(PHUC_VU)):
    dv.tra_lai(conn, ng, dong_id, body.so_luong)
    return dv.chi_tiet_order(conn, _order_cua_dong(conn, dong_id))


@router.post("/order/dong/{dong_id}/xac-nhan-qr")
def xac_nhan_qr(dong_id: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(PHUC_VU)):
    dv.xac_nhan_qr(conn, ng, dong_id, True, None)
    return dv.chi_tiet_order(conn, _order_cua_dong(conn, dong_id))


@router.post("/order/dong/{dong_id}/tu-choi-qr")
def tu_choi_qr(dong_id: int, body: LyDoTuyChon | None = None, conn=Depends(ket_noi), ng: NguoiGoi = Depends(PHUC_VU)):
    dv.xac_nhan_qr(conn, ng, dong_id, False, (body or LyDoTuyChon()).ly_do)
    return dv.chi_tiet_order(conn, _order_cua_dong(conn, dong_id))


@router.post("/order/dong/{dong_id}/da-phuc-vu")
def da_phuc_vu(dong_id: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(PHUC_VU)):
    dv.da_phuc_vu(conn, ng, dong_id)
    return dv.chi_tiet_order(conn, _order_cua_dong(conn, dong_id))


# --------------------------------------------------------------------------- F1.2.3 duyệt hủy món
@router.get("/huy-mon/cho-duyet")
def huy_cho_duyet(conn=Depends(ket_noi), _=Depends(QLC)):
    return dv.huy_cho_duyet(conn)


@router.post("/huy-mon/{huy_id}/duyet")
def duyet_huy(huy_id: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(QLC)):
    return dv.duyet_huy(conn, ng, huy_id, True, None)


@router.post("/huy-mon/{huy_id}/tu-choi")
def tu_choi_huy(huy_id: int, body: LyDo, conn=Depends(ket_noi), ng: NguoiGoi = Depends(QLC)):
    return dv.duyet_huy(conn, ng, huy_id, False, body.ly_do)


# --------------------------------------------------------------------------- F1.2.4 bếp và bar, F1.2.5 theo dõi
@router.get("/bep/phieu")
def phieu_che_bien(tram: Literal["Bếp", "Bar"] | None = None, conn=Depends(ket_noi), ng: NguoiGoi = Depends(BEP)):
    t = dv.tram_cua(ng, tram)
    return {"tram": t, "phieu": dv.phieu_che_bien(conn, t), "vuaHuy": dv.vua_huy(conn, t), "mon": dv.mon_cua_tram(conn, t)}


@router.post("/bep/dong/{dong_id}/bat-dau")
def bat_dau(dong_id: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(BEP)):
    dv.doi_trang_thai_che_bien(conn, ng, dong_id, "Đang làm")
    return {"ok": True}


@router.post("/bep/dong/{dong_id}/xong")
def xong(dong_id: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(BEP)):
    dv.doi_trang_thai_che_bien(conn, ng, dong_id, "Đã xong")
    return {"ok": True}


@router.get("/ra-mon/theo-doi")
def theo_doi(conn=Depends(ket_noi), _=Depends(QLC)):
    return dv.theo_doi_ra_mon(conn)


class LyDoBaoHet(MoHinh):
    ly_do: str | None = None


@router.post("/bep/mon/{mon_id}/bao-het")
def bao_het(mon_id: int, body: LyDoBaoHet | None = None, conn=Depends(ket_noi), ng: NguoiGoi = Depends(BEP)):
    return dv.bao_het_mon(conn, ng, mon_id, True, (body or LyDoBaoHet()).ly_do)


@router.post("/bep/mon/{mon_id}/mo-ban-lai")
def mo_ban_lai(mon_id: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(BEP)):
    return dv.bao_het_mon(conn, ng, mon_id, False, None)
