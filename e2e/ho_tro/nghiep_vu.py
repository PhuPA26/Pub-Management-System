"""Dựng tiền điều kiện qua API: người dùng, bàn, order, hóa đơn, khách. Phần được kiểm luôn làm trên giao diện."""
from __future__ import annotations

from dataclasses import dataclass

from .may_chu import MAT_KHAU, PIN, MayChu

# Món trong dữ liệu mẫu: (id, tên, giá)
NEM, NGO, GA, LAU, BIA, COCA, DA = 2, 3, 4, 7, 8, 10, 11
TEN = {2: "Nem chua rán", 3: "Ngô chiên bơ", 4: "Gà rang muối (nửa con)", 7: "Lẩu thái hải sản", 8: "Bia Hà Nội chai 450 ml",
       10: "Coca-Cola lon", 11: "Đá viên", 5: "Mực nướng sa tế", 6: "Ba chỉ nướng"}
GIA_BIA, GIA_GA, GIA_LAU = 18000, 180000, 280000


@dataclass(frozen=True)
class NguoiDung:
    """vai: khóa trong ROLES của giao diện; ten: tên đăng nhập hoặc tên máy; thiet_bi, truc: chỉ có ở tài khoản máy."""
    vai: str
    ten: str
    thiet_bi: str | None = None
    truc: str | None = None


CHU_QUAN = NguoiDung("chuquan", "nv001")
QUAN_LY_B = NguoiDung("quanly", "nv002")
QUAN_LY_A = NguoiDung("quanly", "nv003")
BEP_TRUONG = NguoiDung("beptruong", "nv011")
NHAN_VIEN = NguoiDung("nhanvien", "nv007")
THU_NGAN_BAN = NguoiDung("thungan", "may-thu-ngan", "DEV-POS-01", "nv005")
THU_NGAN_TT = NguoiDung("thungan", "may-thu-ngan", "DEV-POS-02", "nv006")
PHUC_VU_T1 = NguoiDung("phucvu", "may-phuc-vu", "DEV-TAB-T1", "nv007")
PHUC_VU_SAN = NguoiDung("phucvu", "may-phuc-vu", "DEV-TAB-SAN", "nv010")
PHUC_VU_T2 = NguoiDung("phucvu", "may-phuc-vu", "DEV-TAB-T2", "nv008")
BEP = NguoiDung("bep", "may-bep", "DEV-KDS-BEP", "nv011")
BAR = NguoiDung("bar", "may-quay-bar", "DEV-KDS-BAR", "nv012")
KHO = NguoiDung("kho", "may-kho", "DEV-PC-KHO", "nv013")
CHAM_CONG = NguoiDung("chamcong", "may-cham-cong", "DEV-CHAMCONG")

SDT_MAU = "0900000001"


class NghiepVu:
    def __init__(self, may: MayChu):
        self.may = may

    # ------------------------------------------------------------------ đăng nhập
    def token(self, nd: NguoiDung) -> str:
        if nd.thiet_bi:
            than = {"may": nd.ten, "maDinhDanh": nd.thiet_bi, "matKhau": MAT_KHAU}
            return self.may.dang_nhap((nd.ten, nd.thiet_bi), lambda: self.may.goi("POST", "/auth/may", than))["token"]
        than = {"tenDangNhap": nd.ten, "matKhau": MAT_KHAU}
        return self.may.dang_nhap((nd.ten,), lambda: self.may.goi("POST", "/auth/dang-nhap", than))["token"]

    def nhan_may(self, nd: NguoiDung, truc: str | None = None) -> None:
        self.may.goi("POST", "/auth/may/nhan-may", {"tenDangNhap": truc or nd.truc, "maPin": PIN}, self.token(nd))

    def goi(self, nd: NguoiDung | None, cach: str, duong_dan: str, than=None, ma: int | None = None):
        return self.may.goi(cach, duong_dan, than, self.token(nd) if nd else None, ma)

    # ------------------------------------------------------------------ bán hàng
    def mo_ban(self, ma: str = "B05", so_khach: int = 4, ghep: list[str] | None = None) -> int:
        nd = QUAN_LY_B if ma.startswith("P") else THU_NGAN_BAN
        return self.goi(nd, "POST", f"/ban/{ma}/xep", {"soKhach": so_khach, "ghep": ghep or []})["order"]["id"]

    @staticmethod
    def phuc_vu_cua(ma: str) -> NguoiDung:
        return {"B": PHUC_VU_T1, "S": PHUC_VU_SAN, "P": PHUC_VU_T2}[ma[0]]

    def goi_mon(self, order: int, mon: dict[int, int], ban: str = "B05") -> dict[int, int]:
        r = self.goi(self.phuc_vu_cua(ban), "POST", f"/order/{order}/gui-mon",
                     {"dong": [{"monId": m, "soLuong": s} for m, s in mon.items()]})
        assert not r["biChan"], r["biChan"]
        return {d["monId"]: d["id"] for d in r["order"]["dong"]}

    def ban_co_mon(self, ma: str = "B05", mon: dict[int, int] | None = None, so_khach: int = 4) -> int:
        o = self.mo_ban(ma, so_khach)
        self.goi_mon(o, mon or {BIA: 10}, ma)
        return o

    def lam_xong(self, dong_id: int, may: NguoiDung = BEP) -> None:
        self.goi(may, "POST", f"/bep/dong/{dong_id}/bat-dau")
        self.goi(may, "POST", f"/bep/dong/{dong_id}/xong")

    def cho_thanh_toan(self, ma: str = "B05", mon: dict[int, int] | None = None, so_khach: int = 4) -> int:
        o = self.ban_co_mon(ma, mon, so_khach)
        self.goi(self.phuc_vu_cua(ma), "POST", f"/ban/{ma}/yeu-cau-thanh-toan")
        return o

    def lap_hd(self, order: int, **than) -> dict:
        return self.goi(THU_NGAN_TT, "POST", f"/order/{order}/hoa-don", than)[0]

    def tra(self, h: dict, khoan: list[dict] | None = None) -> dict:
        return self.goi(THU_NGAN_TT, "POST", f"/hoa-don/{h['id']}/thanh-toan",
                        {"phienBan": h["phienBan"], "khoan": khoan or [{"phuongThucTtId": 1, "soTien": h["tongPhaiTra"], "tienKhachDua": h["tongPhaiTra"]}]})

    def ban_da_tra(self, ma: str = "B05", mon: dict[int, int] | None = None, khoan=None, **than) -> dict:
        return self.tra(self.lap_hd(self.cho_thanh_toan(ma, mon), **than), khoan)

    def nhan_dau_ca(self, so: int = 2_000_000) -> None:
        """Quản lý ca giao tiền đầu ca cho thu ngân thanh toán, thu ngân xác nhận (QT-HD-07)."""
        ca = self.goi(THU_NGAN_TT, "GET", "/chot-ca/xem-truoc")["phanCaId"]
        self.goi(QUAN_LY_B, "PUT", f"/tien-dau-ca/{ca}", {"soTien": so})
        self.goi(THU_NGAN_TT, "POST", f"/tien-dau-ca/{ca}/xac-nhan", {"soTien": so})

    # ------------------------------------------------------------------ phòng VIP, decor, cọc
    def dat_phong(self, ma: str = "P01", gio: str = "2026-11-16 19:00:00", goi: int | None = 1, **them) -> dict:
        """Quản lý ca nhận đặt phòng VIP. goi: 1 Cơ bản 300.000, 2 Sinh nhật 800.000, 3 Sự kiện 1.500.000."""
        than = {"kenh": "Điện thoại", "tenKhach": "Chị Lan E2E", "sdtKhach": "0977000111", "soKhach": 8, "gioHen": gio,
                "banId": self.ban_id(ma), "goiDecorId": goi, **them}
        return self.goi(QUAN_LY_B, "POST", "/dat-phong", than)

    def thu_coc(self, dat: dict, pt: int = 1, ma: str | None = None) -> dict:
        return self.goi(THU_NGAN_TT, "POST", f"/yeu-cau-decor/{self.yeu_cau(dat['id'])}/thu-coc", {"phuongThucTtId": pt, "maGiaoDich": ma})

    def yeu_cau(self, dat_id: int) -> int:
        return self.may.gt("SELECT id FROM yeu_cau_decor WHERE dat_ban_id = ?", (dat_id,))

    def ban_id(self, ma: str) -> int:
        return self.may.gt("SELECT id FROM ban WHERE ma = ?", (ma,))

    def voucher_khach_mau(self) -> int:
        """Khách mẫu ăn 6 con gà (cộng 102 điểm) rồi đổi 100 điểm lấy voucher 50.000 cho hóa đơn từ 300.000."""
        self.ban_da_tra("B03", {GA: 6}, sdt=SDT_MAU)
        self.may.goi("POST", "/app-khach/doi-diem/1", token=self.khach_mau()["token"])
        return self.may.gt("SELECT max(id) FROM voucher WHERE tai_khoan_khach_id = 1")

    # ------------------------------------------------------------------ khách
    def otp(self, sdt: str, muc_dich: str = "Đăng ký", **them) -> str:
        return self.may.goi("POST", "/app-khach/otp", {"sdt": sdt, "mucDich": muc_dich, **them})["maThu"]

    def khach_moi(self, sdt: str, ten: str = "Khách E2E", mk: str = "khach2026") -> dict:
        return self.may.goi("POST", "/app-khach/dang-ky", {"sdt": sdt, "maOtp": self.otp(sdt), "matKhau": mk, "hoTen": ten,
                                                           "dongYDieuKhoan": True})

    def khach_mau(self) -> dict:
        return self.may.dang_nhap(("khach", SDT_MAU), lambda: self.may.goi(
            "POST", "/app-khach/dang-nhap", {"sdt": SDT_MAU, "matKhau": MAT_KHAU}))

    # ------------------------------------------------------------------ tra CSDL để đối chiếu
    def trang_thai_ban(self, ma: str) -> str:
        return self.may.gt("SELECT trang_thai FROM ban WHERE ma = ?", (ma,))

    def ma_qr(self, ma: str) -> str:
        return self.may.gt("SELECT ma_qr FROM ban WHERE ma = ?", (ma,))

    def dem(self, bang: str, dieu_kien: str = "1 = 1", tham_so=()) -> int:
        return self.may.gt(f"SELECT count(*) FROM {bang} WHERE {dieu_kien}", tham_so)
