"""F1.4.11–F1.4.14 – đường dẫn API (thiết kế backend 9.12–9.15)."""
from __future__ import annotations

from datetime import date, timedelta

from fastapi import APIRouter, Depends, Query

from app.chung import dong_ho, xuat_excel
from app.chung.ket_noi import ket_noi
from app.chung.kieu import Ngay, danh_sach, khop, kiem_khoang_ngay
from app.chung.loi import khong_hop_le, khong_tim_thay
from app.chung.xac_thuc import yeu_cau_quyen
from app.kho import tra_cuu

router = APIRouter(tags=["F1.4 Kho"])
XEM_TON = yeu_cau_quyen("MAY_KHO", "QUAN_LY_CA", "CHU_QUAN")
THE_KHO = yeu_cau_quyen("MAY_KHO", "CHU_QUAN")
XEM_LO = yeu_cau_quyen("MAY_KHO", "MAY_BAR", "QUAN_LY_CA", "CHU_QUAN")
CANH_BAO = {"duoi-toi-thieu": "Dưới tối thiểu", "can-han": "Cận hạn", "thieu-cho-tiec": "Thiếu cho tiệc"}


@router.get("/kho/ton-kho")
def ton_kho(loai: str | None = None, canh_bao: str | None = Query(None, alias="canhBao"),
            tu_khoa: str | None = Query(None, alias="tuKhoa"), dinh_dang: str | None = Query(None, alias="dinhDang"),
            trang: int = 1, so_dong: int = Query(200, alias="soDong"), conn=Depends(ket_noi), _=Depends(XEM_TON)):
    ds, thieu = tra_cuu.ton_kho(conn)
    ds = [r for r in ds if khop(tu_khoa, r["ma"], r["ten"]) and (not loai or r["loai"] == loai)]
    dem = {nhan: sum(1 for r in ds if any(c.startswith(nhan) for c in r["canhBao"])) for nhan in CANH_BAO.values()}
    if canh_bao:
        if canh_bao not in CANH_BAO:
            raise khong_hop_le("Bộ lọc cảnh báo không có: " + canh_bao)
        nhan = CANH_BAO[canh_bao]
        ds = [r for r in ds if any(c.startswith(nhan) for c in r["canhBao"])]
    if dinh_dang == "xlsx":
        return xuat_excel.tao(f"ton-kho_{dong_ho.ngay_kd(conn)}.xlsx", "Tồn kho hiện tại",
                              [("ma", "Mã"), ("ten", "Nguyên liệu"), ("dvtKho", "ĐVT"), ("tonSoSach", "Tồn sổ sách"),
                               ("dangGiu", "Đang giữ"), ("tonKhaDung", "Tồn khả dụng"), ("tonToiThieu", "Tối thiểu"),
                               ("canhBaoChu", "Cảnh báo")], [{**r, "canhBaoChu": ", ".join(r["canhBao"])} for r in ds])
    return {**danh_sach(ds, trang, so_dong, demTheo=dem), "thieuChoTiec": thieu}


@router.get("/kho/the-kho")
def the_kho(nguyen_lieu_id: int = Query(alias="nguyenLieuId"), tu_ngay: Ngay | None = Query(None, alias="tuNgay"),
            den_ngay: Ngay | None = Query(None, alias="denNgay"), ma_lo: str | None = Query(None, alias="maLo"),
            dinh_dang: str | None = Query(None, alias="dinhDang"), conn=Depends(ket_noi), _=Depends(THE_KHO)):
    if not conn.execute("SELECT 1 FROM nguyen_lieu WHERE id = ?", (nguyen_lieu_id,)).fetchone():
        raise khong_tim_thay("nguyên liệu")
    ngay = dong_ho.ngay_kd(conn)
    tu, den = tu_ngay or ngay, den_ngay or ngay
    if tu > den:
        raise khong_hop_le("Từ ngày phải trước đến ngày")
    kq = tra_cuu.the_kho(conn, nguyen_lieu_id, tu, den, ma_lo)
    if dinh_dang == "xlsx":
        return xuat_excel.tao(f"the-kho_{nguyen_lieu_id}_{tu}_{den}.xlsx", f"Thẻ kho {kq['nguyenLieu']['ten']}",
                              [("thoiDiem", "Thời điểm"), ("so", "Chứng từ"), ("dienGiai", "Diễn giải"), ("maLo", "Lô"),
                               ("soLuong", "Số lượng"), ("tonSau", "Tồn")],
                              [{**d, "so": d["chungTu"]["so"] if d["chungTu"] else None} for d in kq["dong"]])
    return kq


@router.get("/kho/lo-hang/can-han")
def lo_can_han(trang_thai: str | None = Query(None, alias="trangThai"), bao_truoc_ngay: int | None = Query(None, alias="baoTruocNgay", ge=0),
               conn=Depends(ket_noi), _=Depends(XEM_LO)):
    kq = tra_cuu.lo_can_han(conn, bao_truoc_ngay)
    dem = {"Hết hạn": sum(r["trangThai"] == "Hết hạn" for r in kq["duLieu"]),
           "Cận hạn": sum(r["trangThai"] == "Cận hạn" for r in kq["duLieu"])}
    if trang_thai:
        kq["duLieu"] = [r for r in kq["duLieu"] if r["trangThai"] == trang_thai]
    return {**kq, "tongSo": len(kq["duLieu"]), "demTheo": dem}


@router.get("/kho/bao-cao-hang-tuoi")
def bao_cao_hang_tuoi(nguyen_lieu_id: int = Query(alias="nguyenLieuId"), tu_ngay: Ngay | None = Query(None, alias="tuNgay"),
                      den_ngay: Ngay | None = Query(None, alias="denNgay"), dinh_dang: str | None = Query(None, alias="dinhDang"),
                      conn=Depends(ket_noi), _=Depends(XEM_TON)):
    if conn.execute("SELECT loai FROM nguyen_lieu WHERE id = ?", (nguyen_lieu_id,)).fetchone() is None:
        raise khong_tim_thay("nguyên liệu")
    den = den_ngay or dong_ho.ngay_kd(conn)
    tu = tu_ngay or (date.fromisoformat(den) - timedelta(days=6)).isoformat()
    kiem_khoang_ngay(tu, den)
    kq = tra_cuu.bao_cao_hang_tuoi(conn, nguyen_lieu_id, tu, den)
    if kq["nguyenLieu"]["loai"] != "Tươi trong ngày":
        raise khong_hop_le("Báo cáo này chỉ dành cho hàng tươi trong ngày")
    if dinh_dang == "xlsx":
        return xuat_excel.tao(f"hang-tuoi_{nguyen_lieu_id}_{tu}_{den}.xlsx", f"Hủy hàng tươi {kq['nguyenLieu']['ten']}",
                              [("ngayKd", "Ngày"), ("nhap", "Nhập"), ("xuatBan", "Xuất bán"), ("huyCuoiNgay", "Hủy cuối ngày"),
                               ("giaTriHuy", "Giá trị hủy"), ("gioHetTonChu", "Giờ hết tồn"), ("lanGoiBiChan", "Lần gọi bị chặn")],
                              [{**d, "gioHetTonChu": ", ".join(d["cacGioHetTon"])} for d in kq["ngay"]])
    return kq
