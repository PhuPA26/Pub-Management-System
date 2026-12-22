"""F1.7 Báo cáo – đường dẫn API (thiết kế backend 11)."""
from __future__ import annotations

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Path, Query

from app.bao_cao import dich_vu as dv
from app.chung import xuat_excel
from app.chung.ket_noi import ket_noi
from app.chung.kieu import MoHinh, Ngay, khop
from app.chung.loi import khong_hop_le
from app.chung.xac_thuc import NguoiGoi, co_mot_quyen, yeu_cau_quyen

router = APIRouter(tags=["F1.7 Báo cáo"])
QLC_CQ = yeu_cau_quyen("QUAN_LY_CA", "CHU_QUAN")
CQ = yeu_cau_quyen("CHU_QUAN")
KyLoai = Literal["ngay", "tuan", "thang", "tuy-chon"]


def _ky(conn, ky, ngay, tu_ngay, den_ngay):
    return dv.ky_bao_cao(conn, ky, ngay, tu_ngay, den_ngay)


def _excel(ten: str, tieu_de: str, cot: list, dong: list, phan_them: list = ()):
    return xuat_excel.tao(ten, tieu_de, cot, dong, phan_them)


@router.get("/bao-cao/doanh-thu")
def doanh_thu(ky: KyLoai = "ngay", ngay: Ngay | None = Query(None), tu_ngay: Ngay | None = Query(None, alias="tuNgay"),
              den_ngay: Ngay | None = Query(None, alias="denNgay"), so_sanh: bool = Query(True, alias="soSanh"),
              khu_vuc_id: int | None = Query(None, alias="khuVucId"), dinh_dang: str | None = Query(None, alias="dinhDang"),
              conn=Depends(ket_noi), _=Depends(QLC_CQ)):
    k, ss = _ky(conn, ky, ngay, tu_ngay, den_ngay)
    kq = dv.doanh_thu(conn, k, ss if so_sanh else None, khu_vuc_id)
    if dinh_dang == "xlsx":
        return _excel(f"doanh-thu_{k['tuNgay']}_{k['denNgay']}.xlsx", f"Doanh thu {k['nhan']}",
                      [("ca", "Ca"), ("soHoaDon", "Số hóa đơn"), ("tamTinh", "Tạm tính"), ("giamGia", "Giảm giá"),
                       ("phuThuPhongRieng", "Phụ thu phòng riêng"), ("phiDecor", "Phí decor"), ("hoanTien", "Hoàn tiền"),
                       ("doanhThuThuan", "Doanh thu thuần")], kq["theoCa"])
    return kq


@router.get("/bao-cao/mon-ban-chay")
def mon_ban_chay(ky: KyLoai = "ngay", ngay: Ngay | None = Query(None), tu_ngay: Ngay | None = Query(None, alias="tuNgay"),
                 den_ngay: Ngay | None = Query(None, alias="denNgay"),
                 sap_xep: Literal["so-luong", "doanh-thu"] = Query("so-luong", alias="sapXep"),
                 loai_nhom: Literal["Món ăn", "Đồ uống", "Khác"] | None = Query(None, alias="loaiNhom"), nhom_mon_id: int | None = Query(None, alias="nhomMonId"),
                 dinh_dang: str | None = Query(None, alias="dinhDang"), conn=Depends(ket_noi), _=Depends(QLC_CQ)):
    k, _ss = _ky(conn, ky, ngay, tu_ngay, den_ngay)
    kq = dv.mon_ban_chay(conn, k, sap_xep, loai_nhom, nhom_mon_id)
    if dinh_dang == "xlsx":
        return _excel(f"mon-ban-chay_{k['tuNgay']}_{k['denNgay']}.xlsx", f"Món bán chạy {k['nhan']}",
                      [("hang", "Hạng"), ("ten", "Món"), ("nhom", "Nhóm"), ("soLuong", "Số lượng"), ("doanhThu", "Doanh thu"),
                       ("trangThaiBanChay", "Danh sách bán chạy")],
                      [{**d, "trangThaiBanChay": d["banChay"]["trangThai"]} for d in kq["duLieu"]])
    return kq


@router.get("/bao-cao/ton-kho")
def ton_kho(ky: KyLoai = "ngay", ngay: Ngay | None = Query(None), tu_ngay: Ngay | None = Query(None, alias="tuNgay"),
            den_ngay: Ngay | None = Query(None, alias="denNgay"), loai: str | None = None,
            canh_bao: str | None = Query(None, alias="canhBao"), tu_khoa: str | None = Query(None, alias="tuKhoa"),
            dinh_dang: str | None = Query(None, alias="dinhDang"), conn=Depends(ket_noi),
            _=Depends(yeu_cau_quyen("CHU_QUAN", "MAY_KHO"))):
    k, _ss = _ky(conn, ky, ngay, tu_ngay, den_ngay)
    kq = dv.ton_kho_tong_hop(conn, k)
    loc = {"duoi-toi-thieu": lambda r: "Dưới tối thiểu" in r["canhBao"], "can-han": lambda r: "Cận hạn" in r["canhBao"],
           "cho-duyet": lambda r: r["chenhLechChoDuyet"] is not None}.get(canh_bao, lambda r: True)
    kq["duLieu"] = [r for r in kq["duLieu"] if loc(r) and khop(tu_khoa, r["ten"]) and (not loai or r["loai"] == loai)]
    kq["tomTat"] |= dv.tom_tat_ton(kq["duLieu"])
    if dinh_dang == "xlsx":
        return _excel(f"ton-kho-tong-hop_{k['tuNgay']}_{k['denNgay']}.xlsx", f"Tồn kho tổng hợp {k['nhan']}",
                      [("ten", "Nguyên liệu"), ("dvtKho", "ĐVT"), ("tonDau", "Tồn đầu"), ("nhap", "Nhập"), ("xuatBan", "Xuất bán"),
                       ("xuatHuy", "Xuất hủy"), ("dieuChinhDaDuyet", "Điều chỉnh"), ("tonCuoi", "Tồn cuối"), ("giaTri", "Giá trị")],
                      kq["duLieu"])
    return kq


@router.get("/bao-cao/that-thoat")
def that_thoat(ky: KyLoai = "ngay", ngay: Ngay | None = Query(None), tu_ngay: Ngay | None = Query(None, alias="tuNgay"),
               den_ngay: Ngay | None = Query(None, alias="denNgay"), nguoi_duyet_id: int | None = Query(None, alias="nguoiDuyetId"),
               nguoi_thuc_hien_id: int | None = Query(None, alias="nguoiThucHienId"),
               dinh_dang: str | None = Query(None, alias="dinhDang"), conn=Depends(ket_noi), _=Depends(CQ)):
    k, _ss = _ky(conn, ky, ngay, tu_ngay, den_ngay)
    kq = dv.that_thoat(conn, k, nguoi_duyet_id, nguoi_thuc_hien_id)
    if dinh_dang == "xlsx":
        return _excel(f"that-thoat_{k['tuNgay']}_{k['denNgay']}.xlsx", f"Kiểm soát thất thoát {k['nhan']}",
                      [("ten", "Khoản"), ("soLan", "Số lần"), ("giaTri", "Giá trị")], kq["khoan"],
                      [("Chi tiết chứng từ", [("khoan", "Khoản"), ("thoiDiem", "Thời điểm"), ("so", "Chứng từ"), ("chiTiet", "Lý do, nội dung"),
                                              ("lam", "Người thực hiện"), ("duyet", "Người duyệt"), ("giaTri", "Giá trị")],
                        [{"khoan": m["ten"], "thoiDiem": x["thoiDiem"], "so": x["chungTu"]["so"], "chiTiet": x["chiTiet"],
                          "lam": (x["nguoiThucHien"] or {}).get("hoTen"), "duyet": (x["nguoiDuyet"] or {}).get("hoTen"),
                          "giaTri": x["giaTri"]} for m in kq["khoan"] if m["soLan"]
                         for x in dv.that_thoat(conn, k, nguoi_duyet_id, nguoi_thuc_hien_id, m["ma"])["duLieu"]])])
    return kq


@router.get("/bao-cao/that-thoat/chi-tiet")
def that_thoat_chi_tiet(khoan: str, ky: KyLoai = "ngay", ngay: Ngay | None = Query(None),
                        tu_ngay: Ngay | None = Query(None, alias="tuNgay"), den_ngay: Ngay | None = Query(None, alias="denNgay"),
                        nguoi_duyet_id: int | None = Query(None, alias="nguoiDuyetId"),
                        nguoi_thuc_hien_id: int | None = Query(None, alias="nguoiThucHienId"),
                        conn=Depends(ket_noi), _=Depends(CQ)):
    k, _ss = _ky(conn, ky, ngay, tu_ngay, den_ngay)
    return dv.that_thoat(conn, k, nguoi_duyet_id, nguoi_thuc_hien_id, khoan)


@router.get("/bao-cao/ra-mon")
def ra_mon(ky: KyLoai = "ngay", ngay: Ngay | None = Query(None), tu_ngay: Ngay | None = Query(None, alias="tuNgay"),
           den_ngay: Ngay | None = Query(None, alias="denNgay"), noi_che_bien: str | None = Query(None, alias="noiCheBien"),
           dinh_dang: str | None = Query(None, alias="dinhDang"), conn=Depends(ket_noi),
           nguoi: NguoiGoi = Depends(yeu_cau_quyen("QUAN_LY_CA", "CHU_QUAN", "BEP_TRUONG", "MAY_KHO"))):
    k, _ss = _ky(conn, ky, ngay, tu_ngay, den_ngay)
    chi_chan = not co_mot_quyen(conn, nguoi, "QUAN_LY_CA", "CHU_QUAN", "BEP_TRUONG")
    kq = dv.ra_mon(conn, k, noi_che_bien, chi_chan)
    if dinh_dang == "xlsx":
        if chi_chan:
            raise khong_hop_le("Chỉ xuất được phần món bị chặn")
        return _excel(f"ra-mon_{k['tuNgay']}_{k['denNgay']}.xlsx", f"Thời gian ra món {k['nhan']}",
                      [("noiCheBien", "Nơi làm"), ("soMon", "Số món"), ("trungBinhGiay", "Trung bình (giây)"),
                       ("treHan", "Trễ hạn"), ("tyLeTre", "Tỷ lệ trễ %")], kq["theoTram"],
                      [("Món bị chặn do hết tồn", [("ten", "Món"), ("soLan", "Lần bị chặn"), ("tuLuc", "Từ lúc"), ("thieu", "Nguyên liệu thiếu")],
                        [{**m, "thieu": ", ".join(m["nguyenLieuThieu"])} for m in kq["monBiChan"]])])
    return kq


class GhiChu(MoHinh):
    ghi_chu: str | None = None


QUYEN_CHOT = yeu_cau_quyen("QUAN_LY_CA", "DONG_QUAN:Duyệt và chốt báo cáo")


@router.get("/bao-cao/bao-cao-ngay/{ngay_kd}")
def xem_bao_cao_ngay(ngay_kd: Annotated[Ngay, Path()], dinh_dang: str | None = Query(None, alias="dinhDang"),
                     conn=Depends(ket_noi), _=Depends(yeu_cau_quyen("QUAN_LY_CA", "CHU_QUAN", "DONG_QUAN:Duyệt và chốt báo cáo"))):
    kq = dv.bao_cao_ngay(conn, ngay_kd)
    if dinh_dang == "xlsx":
        s = kq["soLieu"]
        dong = [{"chiTieu": n, "giaTri": s[k]} for k, n in (
            ("doanhThuThuan", "Doanh thu thuần"), ("soHoaDon", "Số hóa đơn"), ("luotKhach", "Lượt khách"),
            ("tamTinh", "Tạm tính"), ("giamGia", "Giảm giá"), ("phuThu", "Phụ thu"), ("phiDecor", "Phí decor"),
            ("hoanTien", "Hoàn tiền"), ("cocBiGiu", "Cọc bị giữ"), ("giaTriHuyMon", "Hủy món"), ("giaTriHuyKho", "Hủy kho"),
            ("giaTriChenhKiemKe", "Chênh lệch kiểm kê"), ("chenhLechChotCa", "Chênh lệch chốt ca"))]
        dong += [{"chiTieu": p["ten"], "giaTri": p["soTien"]} for p in s["theoPhuongThuc"]]
        if kq["ghiChuQuanLy"]:
            dong.append({"chiTieu": "Ghi chú", "giaTri": kq["ghiChuQuanLy"]})
        dong += [{"chiTieu": f"Phát sinh ngày {g['ngayKdPhatSinh']} · {g['soChungTu']}", "giaTri": g["noiDung"]}
                 for g in kq["ghiChuPhatSinh"]]
        return _excel(f"bao-cao-ngay_{ngay_kd}.xlsx", f"Báo cáo ngày {ngay_kd}", [("chiTieu", "Chỉ tiêu"), ("giaTri", "Giá trị")], dong)
    return kq


@router.put("/bao-cao/bao-cao-ngay/{ngay_kd}/ghi-chu")
def luu_ghi_chu(body: GhiChu, ngay_kd: Annotated[Ngay, Path()], conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(QUYEN_CHOT)):
    dv.luu_ghi_chu(conn, nguoi, ngay_kd, body.ghi_chu)
    return dv.bao_cao_ngay(conn, ngay_kd)


@router.post("/bao-cao/bao-cao-ngay/{ngay_kd}/chot")
def chot(ngay_kd: Annotated[Ngay, Path()], body: GhiChu | None = None, conn=Depends(ket_noi), nguoi: NguoiGoi = Depends(QUYEN_CHOT)):
    ds = dv.chot(conn, nguoi, ngay_kd, body.ghi_chu if body else None)
    return {**dv.bao_cao_ngay(conn, ngay_kd), "danhSachBanChay": ds}
