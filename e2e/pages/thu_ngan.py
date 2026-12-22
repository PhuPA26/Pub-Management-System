"""Thu ngân: F1.5.1 đến F1.5.9 và F1.7.6 chốt báo cáo ngày."""
from __future__ import annotations

import re

from playwright.sync_api import Locator, Page, expect

from .co_so import Man, so, tien


class HoaDonBan(Man):
    ma = "F1.5.1"

    def __init__(self, page: Page):
        super().__init__(page)
        self.nut_lap = page.get_by_role("button", name="Lập hóa đơn tạm")
        self.nut_thanh_toan = page.get_by_role("button", name=re.compile(r"^Thanh toán [\d.]+ đ$"))
        self.o_khach = page.get_by_label("Số điện thoại hoặc mã thành viên")
        self.nut_gan = page.get_by_role("button", name="Gắn", exact=True)
        self.thong_bao = page.locator(".content > .banner")

    def mo_order(self, order_id: int) -> "HoaDonBan":
        self.page.goto(f"{self.duong_dan}?order={order_id}")
        expect(self.page.locator(".split-3")).to_be_visible()
        return self

    def lap(self) -> "HoaDonBan":
        self.nut_lap.click()
        expect(self.nut_thanh_toan).to_be_visible()
        return self

    def dong_tien(self, nhan: str) -> Locator:
        """Số tiền ở dòng tổng kết có nhãn này."""
        return self.page.locator(".totals .ln").filter(has=self.page.locator("span", has_text=re.compile("^" + nhan))).locator("span").last

    def mong_tong(self, n: int) -> None:
        expect(self.dong_tien("Tổng phải trả")).to_have_text(tien(n))
        expect(self.nut_thanh_toan).to_have_text("Thanh toán " + tien(n))

    def gan(self, ma: str) -> None:
        self.o_khach.fill(ma)
        self.nut_gan.click()

    def nut_dung(self, han: str = "14/12/2026") -> Locator:
        """Nút Dùng của voucher có hạn này. Voucher đổi điểm ngày 14/11 có hạn 30 ngày; ví mẫu còn một voucher khác hạn 04/12."""
        return self.page.locator(".ci").filter(has_text="hạn " + han).get_by_role("button", name="Dùng", exact=True)

    def de_nghi_giam(self, so_tien: int | str, ly_do: str, nhom: str | None = None) -> Locator:
        self.nut("Đề nghị giảm giá ngoài chương trình").click()
        self.page.locator("#dn-tien").fill(str(so_tien))
        if nhom:
            self.page.locator("#dn-nhom").select_option(nhom)
        self.page.locator("#dn-lydo").fill(ly_do)
        return self.nut("Gửi duyệt")


class TachHoaDon(Man):
    ma = "F1.5.2"

    def mo_order(self, order_id: int) -> "TachHoaDon":
        self.page.goto(f"{self.duong_dan}?order={order_id}")
        expect(self.page.locator("table.tbl")).to_be_visible()
        return self

    def chuyen(self, mon: str, n: int, hoa_don: int = 2) -> None:
        for _ in range(n):
            self.page.get_by_role("button", name=f"Thêm {mon} vào hóa đơn {hoa_don}", exact=True).click()

    def tach(self) -> None:
        self.page.get_by_role("button", name=re.compile(r"^Tách thành")).click()


class ThanhToan(Man):
    ma = "F1.5.3"

    def __init__(self, page: Page):
        super().__init__(page)
        self.nut_tra = page.get_by_role("button", name="Thanh toán và in hóa đơn 80 mm")
        self.khach_dua = page.get_by_label("Tiền khách đưa")
        self.da_tra = page.locator(".banner.b-success[role=status]")
        self.nhac = page.locator(".card .banner")

    def mo_hd(self, hd_id: int) -> "ThanhToan":
        self.page.goto(f"{self.duong_dan}?hd={hd_id}")
        expect(self.page.get_by_role("heading", name="Các khoản thanh toán")).to_be_visible()
        return self

    def them(self, phuong_thuc: str) -> None:
        self.page.get_by_role("button", name="+ " + phuong_thuc, exact=True).click()

    def bo(self, phuong_thuc: str) -> None:
        self.page.get_by_role("button", name="Bỏ khoản " + phuong_thuc, exact=True).first.click()

    def so_tien(self, phuong_thuc: str) -> Locator:
        return self.page.get_by_label("Số tiền " + phuong_thuc, exact=True)

    def ma_gd(self, phuong_thuc: str) -> Locator:
        return self.page.get_by_label("Mã giao dịch " + phuong_thuc, exact=True)

    def tra(self) -> None:
        self.nut_tra.click()

    def mong_da_tra(self, ban: str, tong: int) -> None:
        expect(self.page.locator(".banner.b-success").filter(has_text=f"Đã thanh toán {ban}, {tien(tong)}.")).to_be_visible()


class DuyetGiam(Man):
    ma, tieu_de = "F1.5.4", "Duyệt giảm giá ngoài chương trình"

    def nut_duyet(self) -> Locator:
        return self.page.get_by_role("button", name=re.compile(r"^Duyệt giảm"))


class TraCuu(Man):
    ma, tieu_de = "F1.5.5", "Tra cứu và in lại hóa đơn"


class HoanTien(Man):
    ma, tieu_de = "F1.5.6", "Phiếu hoàn tiền"

    def lap_cho(self, hd_id: int) -> "HoanTien":
        self.page.goto(f"{self.duong_dan}?hoaDon={hd_id}")
        expect(self.nut_gui).to_be_visible()
        return self

    def mo_phieu(self, id_: int) -> "HoanTien":
        self.page.goto(f"{self.duong_dan}?id={id_}")
        return self

    @property
    def nut_gui(self) -> Locator:
        return self.page.get_by_role("button", name=re.compile(r"^Gửi duyệt hoàn"))

    @property
    def nut_duyet(self) -> Locator:
        return self.page.get_by_role("button", name=re.compile(r"^Duyệt hoàn"))

    def hoan(self, mon: str, n: int, da_phuc_vu: bool = True) -> None:
        for _ in range(n):
            self.page.get_by_role("button", name="Thêm " + mon, exact=True).click()
        if not da_phuc_vu:
            self.dong(mon).get_by_role("checkbox").uncheck()


class ThuCoc(Man):
    ma, tieu_de = "F1.5.7", "Phiếu thu cọc decor"

    @property
    def nut_thu(self) -> Locator:
        return self.page.get_by_role("button", name=re.compile(r"^Thu (bù )?cọc"))


class HoanCoc(Man):
    ma, tieu_de = "F1.5.8", "Phiếu hoàn cọc decor"


class ChotCa(Man):
    ma, tieu_de = "F1.5.9", "Phiếu chốt ca thu ngân"

    def __init__(self, page: Page):
        super().__init__(page)
        self.nut_gui = page.get_by_role("button", name="Gửi phiếu chốt ca")

    def thuc_te(self, ten: str) -> Locator:
        return self.page.get_by_label("Thực tế " + ten)

    def dau_ca(self, n: int) -> None:
        """Nhập tiền đầu ca và chờ máy chủ tính lại số tiền mặt phải có."""
        with self.page.expect_response(re.compile(rf"/chot-ca/xem-truoc\?tienDauCa={n}$")):
            self.dien("Tiền đầu ca", n)

    def he_thong(self, chu: str) -> Locator:
        return self.dong(chu).locator("td").nth(1)

    def lech(self, chu: str) -> Locator:
        return self.dong(chu).locator("td").nth(3)


class ChotNgay(Man):
    ma, tieu_de = "F1.7.6", "Chốt báo cáo ngày"

    @property
    def nut_chot(self) -> Locator:
        return self.page.locator(".acts").get_by_role("button", name="Chốt và khóa")

    def kpi(self, nhan: str) -> Locator:
        return self.page.locator(".kpi").filter(has=self.page.get_by_text(nhan, exact=True)).locator(".v")


__all__ = ["HoaDonBan", "TachHoaDon", "ThanhToan", "DuyetGiam", "TraCuu", "HoanTien", "ThuCoc", "HoanCoc", "ChotCa", "ChotNgay", "so", "tien"]
