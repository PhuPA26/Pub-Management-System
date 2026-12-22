"""F1.8 Khách hàng thân thiết – đường dẫn API (thiết kế backend 20).

`/app-khach/...`: app của khách (token loại `kh` hoặc không đăng nhập). `/khach-hang/...`: màn của nhân viên.
"""
from __future__ import annotations

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Header, Query
from pydantic import Field

from app.chung import dong_ho, mat_khau
from app.chung.ket_noi import ket_noi, mot
from app.chung.kieu import ChuoiCo, MatKhau, MoHinh, Ngay, NgayGio, NgaySinh, SoDong, Trang, che_sdt, danh_sach, kiem_khoang_ngay
from app.chung.loi import chua_dang_nhap, khong_hop_le
from app.chung.xac_thuc import NguoiGoi, doc_token, yeu_cau_quyen
from app.khach_hang import dich_vu as dv

router = APIRouter(tags=["F1.8 Khách hàng thân thiết"])
CHU_QUAN = yeu_cau_quyen("CHU_QUAN")
XEM_KHACH = yeu_cau_quyen("CHU_QUAN", "QUAN_LY_CA")
THU_NGAN = yeu_cau_quyen("THU_NGAN", "QUAN_LY_CA", "DONG_QUAN:Thanh toán bàn cuối")


def khach_goi(authorization: str | None = Header(default=None), conn=Depends(ket_noi)) -> int:
    d = doc_token(authorization, "kh")
    k = mot(conn, "SELECT id, mat_khau_bam, trang_thai FROM tai_khoan_khach WHERE id = ?", (d["tk"],))
    if k is None or k["trang_thai"] != "Hoạt động" or mat_khau.dau_van_tay(k["mat_khau_bam"]) != d["v"]:
        raise chua_dang_nhap()
    return k["id"]


def khach_tuy_chon(authorization: str | None = Header(default=None), conn=Depends(ket_noi)) -> int | None:
    """Đặt bàn online, gọi món QR không bắt buộc đăng nhập; có token khách thì gắn tài khoản."""
    if not authorization:
        return None
    return khach_goi(authorization, conn)


# --------------------------------------------------------------------------- F1.8.1
class GuiOtp(MoHinh):
    sdt: str
    muc_dich: Literal["Đăng ký", "Quên mật khẩu", "Hủy đặt bàn", "Tra cứu đặt bàn"] = "Đăng ký"
    dat_ban_id: int | None = None


class DangKy(MoHinh):
    sdt: str
    ma_otp: str = Field(min_length=6, max_length=6)
    mat_khau: str
    ho_ten: str = Field(min_length=1, max_length=100)
    ngay_sinh: NgaySinh | None = None
    dong_y_dieu_khoan: bool


class DangNhap(MoHinh):
    sdt: str
    mat_khau: str


class QuenMatKhau(MoHinh):
    sdt: str
    ma_otp: str = Field(min_length=6, max_length=6)
    mat_khau_moi: str


@router.post("/app-khach/otp")
def gui_otp(body: GuiOtp, conn=Depends(ket_noi)):
    return dv.gui_otp(conn, body.sdt, body.muc_dich, body.dat_ban_id)


@router.post("/app-khach/dang-ky", status_code=201)
def dang_ky(body: DangKy, conn=Depends(ket_noi)):
    token, kid = dv.dang_ky(conn, body.model_dump())
    return {"token": token, "taiKhoan": dv.ho_so(conn, kid, False, kem_ma_qr=True)}


@router.post("/app-khach/dang-nhap")
def dang_nhap(body: DangNhap, conn=Depends(ket_noi)):
    token, kid = dv.dang_nhap(conn, body.sdt, body.mat_khau)
    return {"token": token, "taiKhoan": dv.ho_so(conn, kid, False, kem_ma_qr=True)}


@router.post("/app-khach/quen-mat-khau")
def quen_mat_khau(body: QuenMatKhau, conn=Depends(ket_noi)):
    token, kid = dv.dat_lai_mat_khau(conn, body.sdt, body.ma_otp, body.mat_khau_moi)
    return {"token": token, "taiKhoan": dv.ho_so(conn, kid, False, kem_ma_qr=True)}


class XoaTaiKhoan(MoHinh):
    mat_khau: MatKhau


@router.delete("/app-khach/toi", status_code=204)
def xoa_tai_khoan(body: XoaTaiKhoan | None = None, conn=Depends(ket_noi), kid: int = Depends(khach_goi)):
    dv.xoa_tai_khoan(conn, kid, body.mat_khau if body else None)


# --------------------------------------------------------------------------- F1.8.2, F1.8.3
@router.get("/app-khach/toi")
def toi(conn=Depends(ket_noi), kid: int = Depends(khach_goi)):
    return dv.ho_so(conn, kid, kem_ma_qr=True)


@router.get("/app-khach/thong-bao")
def thong_bao_khach(conn=Depends(ket_noi), kid: int = Depends(khach_goi)):
    from app.chung.ket_noi import nhieu
    return [{"id": r["id"], "loai": r["loai"], "noiDung": r["noi_dung"], "thoiDiem": r["thoi_diem"], "daDoc": bool(r["da_doc"])}
            for r in nhieu(conn, "SELECT * FROM thong_bao WHERE tai_khoan_khach_id = ? ORDER BY id DESC LIMIT 50", (kid,))]


@router.get("/app-khach/voucher")
def vi_voucher(conn=Depends(ket_noi), kid: int = Depends(khach_goi)):
    return {"voucher": dv.vi_voucher(conn, kid), "doiDiem": dv.mau_doi_diem(conn)}


@router.post("/app-khach/doi-diem/{mau_id}", status_code=201)
def doi_diem(mau_id: int, conn=Depends(ket_noi), kid: int = Depends(khach_goi)):
    v = dv.doi_diem(conn, kid, mau_id)
    return next(x for x in dv.vi_voucher(conn, kid) if x["id"] == v)


# --------------------------------------------------------------------------- F1.8.4 đặt bàn online
class DatBanOnline(MoHinh):
    gio_hen: NgayGio
    so_khach: int = Field(gt=0, le=60)
    khu_vuc_mong_muon_id: int | None = None
    loai_ban: Literal["Thường", "VIP"] | None = None
    goi_decor_id: int | None = None
    ten_khach: str | None = Field(None, max_length=100)
    sdt_khach: str | None = None
    ghi_chu: str | None = Field(None, max_length=300)


class HuyOnline(MoHinh):
    sdt: str | None = None
    ma_otp: str | None = None


@router.get("/app-khach/khu-vuc")
def khu_vuc_app(conn=Depends(ket_noi)):
    from app.chung.ket_noi import nhieu
    from app.ban.dich_vu_decor import goi
    return {"khuVuc": [{"id": r["id"], "ten": r["ten"], "loaiXep": r["loai_xep"]}
                       for r in nhieu(conn, "SELECT * FROM khu_vuc WHERE dang_dung = 1 ORDER BY id")],
            "goiDecor": [{k: g[k] for k in ("id", "ten", "noiDung", "gia", "datTruocToiThieuGio")} for g in goi(conn) if g["dangDung"]]}


@router.post("/app-khach/dat-ban", status_code=201)
def dat_ban(body: DatBanOnline, conn=Depends(ket_noi), kid: int | None = Depends(khach_tuy_chon)):
    from app.ban.dich_vu_dat_ban import chi_tiet
    return chi_tiet(conn, dv.dat_ban_online(conn, kid, body.model_dump()))


class TraCuuDatBan(MoHinh):
    sdt: str
    ma_otp: str = Field(min_length=6, max_length=6)


@router.post("/app-khach/dat-ban/tra-cuu")
def tra_cuu_dat_ban(body: TraCuuDatBan, conn=Depends(ket_noi)):
    """Khách không có tài khoản tra cứu bằng số điện thoại và mã OTP mục đích "Tra cứu đặt bàn" (QT-KQ-07, NFR-10);
    không trả tên, ghi chú."""
    return dv.tra_cuu_dat_ban(conn, body.sdt, body.ma_otp)


@router.get("/app-khach/dat-ban")
def dat_ban_cua_toi(conn=Depends(ket_noi), kid: int = Depends(khach_goi)):
    return dv.dat_ban_cua_toi(conn, kid)


@router.post("/app-khach/dat-ban/{dat_id}/huy")
def huy_dat_ban(dat_id: int, body: HuyOnline | None = None, conn=Depends(ket_noi), kid: int | None = Depends(khach_tuy_chon)):
    body = body or HuyOnline()
    kq = dv.huy_dat_ban_online(conn, kid, dat_id, body.sdt, body.ma_otp)
    from app.ban.dich_vu_dat_ban import chi_tiet
    return {**chi_tiet(conn, dat_id), "xuLyCoc": kq["coc"]}


@router.get("/app-khach/thuc-don")
def thuc_don_cong_khai(conn=Depends(ket_noi)):
    """Trang thực đơn công khai: món đang bán và tạm hết, danh sách bán chạy hiện hành."""
    return dv.thuc_don_khach(conn)


# --------------------------------------------------------------------------- F1.8.5 gọi món QR
class DongQr(MoHinh):
    mon_id: int
    so_luong: int = Field(gt=0, le=50)
    ghi_chu: str | None = Field(None, max_length=200)


class GoiQr(MoHinh):
    so_order: str | None = Field(None, description="Order lúc khách mở trang; khác order hiện tại thì trang đã cũ")
    dong: list[DongQr] = Field(min_length=1)


@router.get("/app-khach/ban/{ma_qr}")
def trang_ban(ma_qr: str, conn=Depends(ket_noi)):
    return dv.trang_ban_qr(conn, ma_qr)


@router.post("/app-khach/ban/{ma_qr}/goi-mon")
def goi_mon(ma_qr: str, body: GoiQr, conn=Depends(ket_noi), kid: int | None = Depends(khach_tuy_chon)):
    kq = dv.goi_mon_qr(conn, ma_qr, kid, [d.model_dump() for d in body.dong], body.so_order)
    return {**kq, "ban": dv.trang_ban_qr(conn, ma_qr)}


@router.post("/app-khach/ban/{ma_qr}/dong/{dong_id}/huy")
def huy_dong(ma_qr: str, dong_id: int, conn=Depends(ket_noi)):
    dv.huy_dong_qr(conn, ma_qr, dong_id)
    return dv.trang_ban_qr(conn, ma_qr)


@router.post("/app-khach/ban/{ma_qr}/goi-thanh-toan")
def goi_thanh_toan(ma_qr: str, conn=Depends(ket_noi)):
    dv.goi_thanh_toan(conn, ma_qr, True)
    return dv.trang_ban_qr(conn, ma_qr)


@router.post("/app-khach/ban/{ma_qr}/huy-goi-thanh-toan")
def huy_goi_thanh_toan(ma_qr: str, conn=Depends(ket_noi)):
    dv.goi_thanh_toan(conn, ma_qr, False)
    return dv.trang_ban_qr(conn, ma_qr)


# --------------------------------------------------------------------------- F1.5.1 tạo nhanh, F1.8.6 hồ sơ khách
class TaoNhanh(MoHinh):
    sdt: str


class LyDo(MoHinh):
    ly_do: str = Field(min_length=1)


@router.post("/khach-hang/tao-nhanh", status_code=201)
def tao_nhanh(body: TaoNhanh, conn=Depends(ket_noi), ng: NguoiGoi = Depends(THU_NGAN)):
    return _che_sdt(ng, dv.ho_so(conn, dv.tao_nhanh(conn, ng, body.sdt), False))


@router.get("/khach-hang/tra-cuu")
def tra_cuu_nhanh(ma_thanh_vien: str | None = Query(None, alias="maThanhVien"), sdt: str | None = None,
                  conn=Depends(ket_noi), ng: NguoiGoi = Depends(THU_NGAN)):
    """F1.5.1: thu ngân quét QR hoặc nhập số điện thoại để xem hạng, điểm, voucher dùng được."""
    from app.hoa_don.tinh_tien import tim_khach, voucher_dung_duoc
    kid, cach = tim_khach(conn, ma_thanh_vien, sdt) or (None, None)
    if kid is None:
        raise khong_hop_le("Nhập mã thành viên hoặc số điện thoại")
    hs = dv.ho_so(conn, kid, False)
    return {**_che_sdt(ng, hs), "cachGan": cach, "voucherDungDuoc": [{"id": v["id"], "ma": v["ma_voucher"], "mucGiam": v["muc_giam"],
                                                        "loaiGiam": v["loai_giam"], "hanDung": v["han_dung"]}
                                                       for v in voucher_dung_duoc(conn, kid, dong_ho.ngay_kd(conn))]
            if cach == "QR" else []}


def _che_sdt(ng: NguoiGoi, k: dict) -> dict:
    """NFR-10: trừ chủ quán, nhân viên chỉ thấy số điện thoại đã che một phần."""
    if "CHU_QUAN" in ng.vai_tro or not k.get("sdt"):
        return k
    return {**k, "sdt": che_sdt(k["sdt"])}


@router.get("/khach-hang")
def ds_khach(tu_khoa: str | None = Query(None, alias="tuKhoa"), hang_id: int | None = Query(None, alias="hangId"),
             lau_chua_quay_lai: int | None = Query(None, alias="lauChuaQuayLaiNgay", ge=0),
             trang_thai: Literal["Chưa kích hoạt", "Hoạt động", "Đã khóa"] | None = Query(None, alias="trangThai"), trang: Trang = 1,
             so_dong: SoDong = 50, conn=Depends(ket_noi), ng: NguoiGoi = Depends(XEM_KHACH)):
    return danh_sach([_che_sdt(ng, k) for k in dv.tim_khach(conn, tu_khoa, hang_id, lau_chua_quay_lai, trang_thai)], trang, so_dong)


@router.get("/khach-hang/bao-cao")
def bao_cao(tu_ngay: Annotated[Ngay, Query(alias="tuNgay")], den_ngay: Annotated[Ngay, Query(alias="denNgay")],
            khong_ghe_ngay: int = Query(60, alias="khongGheNgay"), conn=Depends(ket_noi), _=Depends(CHU_QUAN)):
    kiem_khoang_ngay(tu_ngay, den_ngay)
    return dv.bao_cao(conn, tu_ngay, den_ngay, khong_ghe_ngay)


@router.get("/khach-hang/{kid}")
def xem_khach(kid: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(XEM_KHACH)):
    return _che_sdt(ng, dv.ho_so(conn, kid))


@router.post("/khach-hang/{kid}/khoa")
def khoa_khach(kid: int, body: LyDo, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dv.khoa_khach(conn, ng, kid, True, body.ly_do)
    return dv.ho_so(conn, kid, False)


@router.post("/khach-hang/{kid}/mo-khoa")
def mo_khoa_khach(kid: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dv.khoa_khach(conn, ng, kid, False, None)
    return dv.ho_so(conn, kid, False)


# --------------------------------------------------------------------------- F1.8.7, F1.8.8, F1.8.9
class Nguong(MoHinh):
    hang_id: int
    chi_tieu_toi_thieu: int = Field(ge=0)
    mau_voucher_len_hang_id: int | None = None
    hien_tren_hd_dat_ban: bool = True


class ChinhSach(MoHinh):
    so_tien_moi_diem: int | None = Field(None, gt=0)
    han_diem_thang: int | None = Field(None, gt=0)
    so_thang_xet_hang: int | None = Field(None, gt=0)
    ngay_xet_hang: int | None = Field(None, ge=1, le=28)
    hieu_luc_tu: Ngay | None = None
    nguong: list[Nguong] | None = None


class MauVoucher(MoHinh):
    ma: str | None = None
    ten: ChuoiCo | None = None
    loai_giam: Literal["%", "Số tiền"] | None = None
    muc_giam: float | None = Field(None, gt=0)
    giam_toi_da: int | None = Field(None, gt=0)
    hoa_don_toi_thieu: int | None = Field(None, ge=0)
    pham_vi: ChuoiCo | None = Field(None, description="Tất cả, Món ăn, Đồ uống, hoặc tên một nhóm món")
    so_ngay_hieu_luc: int | None = Field(None, gt=0)
    nguon: Literal["Đổi điểm", "Sinh nhật", "Lên hạng", "Đợt phát"] | None = None
    so_diem_doi: int | None = Field(None, gt=0)
    dang_dung: bool | None = None


class DotPhat(MoHinh):
    mau_voucher_id: int | None = None
    dk_hang_tu_id: int | None = None
    dk_chi_tieu_tu: int | None = Field(None, ge=0)
    dk_khong_ghe_tu: Ngay | None = None
    han_dung: Ngay | None = None
    loi_nhan: str | None = None


@router.get("/hang-thanh-vien")
def hang(conn=Depends(ket_noi), _=Depends(XEM_KHACH)):
    from app.chung.ket_noi import nhieu
    return [{"id": r["id"], "ma": r["ma"], "ten": r["ten"], "laKhachQuen": bool(r["la_khach_quen"]), "thuTu": r["thu_tu"]}
            for r in nhieu(conn, "SELECT * FROM hang_thanh_vien ORDER BY thu_tu")]


@router.get("/chinh-sach-diem")
def ds_chinh_sach(conn=Depends(ket_noi), _=Depends(CHU_QUAN)):
    return dv.chinh_sach(conn)


@router.post("/chinh-sach-diem", status_code=201)
def them_chinh_sach(body: ChinhSach, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    d = body.model_dump(exclude_unset=True)
    if d.get("nguong") is not None:
        d["nguong"] = [n.model_dump() for n in body.nguong]
    thieu = [k for k in ("so_tien_moi_diem", "han_diem_thang", "so_thang_xet_hang", "ngay_xet_hang") if d.get(k) is None]
    if thieu:
        raise khong_hop_le("Thiếu " + ", ".join(thieu))
    return dv.chinh_sach(conn, dv.ghi_chinh_sach(conn, ng, None, d))[0]


@router.patch("/chinh-sach-diem/{id_}")
def sua_chinh_sach(id_: int, body: ChinhSach, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    d = body.model_dump(exclude_unset=True)
    if d.get("nguong") is not None:
        d["nguong"] = [n.model_dump() for n in body.nguong]
    return dv.chinh_sach(conn, dv.ghi_chinh_sach(conn, ng, id_, d))[0]


@router.post("/chinh-sach-diem/{id_}/ban-hanh")
def ban_hanh(id_: int, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    dv.ban_hanh_chinh_sach(conn, ng, id_)
    return dv.chinh_sach(conn, id_)[0]


@router.get("/mau-voucher")
def ds_mau(conn=Depends(ket_noi), _=Depends(CHU_QUAN)):
    return dv.mau_voucher(conn)


@router.post("/mau-voucher", status_code=201)
def them_mau(body: MauVoucher, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    d = body.model_dump(exclude_unset=True)
    thieu = [k for k in ("ma", "ten", "loai_giam", "muc_giam", "pham_vi", "so_ngay_hieu_luc", "nguon") if d.get(k) is None]
    if thieu:
        raise khong_hop_le("Thiếu " + ", ".join(thieu))
    return dv.mau_voucher(conn, dv.ghi_mau_voucher(conn, ng, None, d))[0]


@router.patch("/mau-voucher/{id_}")
def sua_mau(id_: int, body: MauVoucher, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    return dv.mau_voucher(conn, dv.ghi_mau_voucher(conn, ng, id_, body.model_dump(exclude_unset=True)))[0]


@router.get("/dot-phat")
def ds_dot(conn=Depends(ket_noi), _=Depends(CHU_QUAN)):
    return dv.dot_phat(conn)


@router.post("/dot-phat", status_code=201)
def them_dot(body: DotPhat, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    d = body.model_dump(exclude_unset=True)
    if not d.get("mau_voucher_id") or not d.get("han_dung"):
        raise khong_hop_le("Chọn mẫu voucher và hạn dùng")
    return dv.dot_phat(conn, dv.ghi_dot_phat(conn, ng, None, d))[0]


@router.patch("/dot-phat/{id_}")
def sua_dot(id_: int, body: DotPhat, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    return dv.dot_phat(conn, dv.ghi_dot_phat(conn, ng, id_, body.model_dump(exclude_unset=True)))[0]


class PhatDot(MoHinh):
    khach_ids: list[int] | None = None


@router.post("/dot-phat/{id_}/phat")
def phat(id_: int, body: PhatDot | None = None, conn=Depends(ket_noi), ng: NguoiGoi = Depends(CHU_QUAN)):
    bo_qua = dv.phat_dot(conn, ng, id_, body.khach_ids if body else None)
    return {**dv.dot_phat(conn, id_)[0], "boQua": bo_qua}
