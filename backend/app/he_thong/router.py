"""Đồng hồ, việc tự động, thông báo (thiết kế backend 12)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.chung import dong_ho, viec_tu_dong
from app.chung.ket_noi import giao_dich, ket_noi, mot, nhieu
from app.chung.kieu import MoHinh, danh_sach
from app.chung.loi import khong_du_quyen, khong_tim_thay
from app.chung.xac_thuc import NguoiGoi, yeu_cau_quyen

router = APIRouter(tags=["Hệ thống"])
CHU_QUAN = yeu_cau_quyen("CHU_QUAN")
DA_DANG_NHAP = yeu_cau_quyen("DA_DANG_NHAP")


@router.get("/he-thong/dong-ho")
def xem_dong_ho(conn=Depends(ket_noi)):
    return dong_ho.thong_tin(conn)


@router.get("/he-thong/viec-tu-dong")
def ds_viec(conn=Depends(ket_noi), _: NguoiGoi = Depends(CHU_QUAN)):
    return viec_tu_dong.tong_quan(conn)


@router.get("/he-thong/viec-tu-dong/{ma}/lan-chay")
def ds_lan_chay(ma: str, conn=Depends(ket_noi), _: NguoiGoi = Depends(CHU_QUAN)):
    if ma not in viec_tu_dong.DANH_SACH:
        raise khong_tim_thay(f"việc tự động {ma}")
    return viec_tu_dong.cac_lan_chay(conn, ma)


class ChayViec(MoHinh):
    ky: str | None = None
    chay_lai: bool = False


@router.post("/he-thong/viec-tu-dong/{ma}/chay")
def chay_ngay(ma: str, body: ChayViec | None = None, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(CHU_QUAN)):
    body = body or ChayViec()
    if ma in viec_tu_dong.QUET:
        return {"maViec": ma, "kichHoat": "Bấm tay", "trangThai": "Xong",
                "ketQua": viec_tu_dong.quet(conn, ma, nguoi)[ma]}
    return viec_tu_dong.chay(conn, ma, "Bấm tay", nguoi, body.ky, body.chay_lai)


def _thong_bao(r: dict) -> dict:
    return {"id": r["id"], "loai": r["loai"], "noiDung": r["noi_dung"], "bangLienQuan": r["bang_lien_quan"],
            "banGhiLienQuanId": r["ban_ghi_lien_quan_id"], "thoiDiem": r["thoi_diem"], "daDoc": bool(r["da_doc"])}


@router.get("/thong-bao")
def ds_thong_bao(chua_doc: bool = Query(False, alias="chuaDoc"), trang: int = 1, so_dong: int = Query(50, alias="soDong"),
                 conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(DA_DANG_NHAP)):
    if nguoi.nhan_vien_id is None:
        return danh_sach([], trang, so_dong, demChuaDoc=0)
    dong = nhieu(conn, "SELECT * FROM thong_bao WHERE nhan_vien_id = ? AND da_huy = 0"
                       + (" AND da_doc = 0" if chua_doc else "") + " ORDER BY thoi_diem DESC, id DESC",
                 (nguoi.nhan_vien_id,))
    chua = sum(1 for r in dong if not r["da_doc"]) if not chua_doc else len(dong)
    return danh_sach([_thong_bao(r) for r in dong], trang, so_dong, demChuaDoc=chua)


@router.post("/thong-bao/{id_}/da-doc")
def danh_dau_da_doc(id_: int, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(DA_DANG_NHAP)):
    r = mot(conn, "SELECT * FROM thong_bao WHERE id = ?", (id_,))
    if r is None:
        raise khong_tim_thay("thông báo")
    if r["nhan_vien_id"] != nguoi.nhan_vien_id:
        raise khong_du_quyen()
    with giao_dich(conn):
        conn.execute("UPDATE thong_bao SET da_doc = 1 WHERE id = ?", (id_,))
    return _thong_bao({**r, "da_doc": 1})


@router.post("/thong-bao/da-doc-het")
def danh_dau_het(conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(DA_DANG_NHAP)):
    with giao_dich(conn):
        so = conn.execute("UPDATE thong_bao SET da_doc = 1 WHERE nhan_vien_id = ? AND da_doc = 0",
                          (nguoi.nhan_vien_id,)).rowcount
    return {"soDaDanhDau": so}
