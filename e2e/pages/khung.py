"""Đăng nhập (F1.0.1) và khung trang nội bộ (shell/AppFrame.jsx)."""
from __future__ import annotations

import re

from playwright.sync_api import Locator, Page, expect

from .co_so import Man


class DangNhap(Man):
    ma = "F1.0.1"

    def __init__(self, page: Page):
        super().__init__(page)
        self.loi = page.locator(".lg-panel .errmsg")
        self.loi_mk = page.locator(".pw-panel .errmsg")

    def ca_nhan(self, ten: str, mat_khau: str) -> None:
        self.page.locator("#u").fill(ten)
        self.page.locator("#p").fill(mat_khau)
        self.nut("Đăng nhập").click()

    def chon_may(self, vai: str) -> None:
        self.nut("Máy của quán").click()
        self.page.locator("#st").select_option(vai)

    def mo_may(self, vai: str, thiet_bi: str, mat_khau: str) -> None:
        self.chon_may(vai)
        self.page.locator("#sp").fill(mat_khau)
        self.page.locator("#tbi").fill(thiet_bi)
        self.nut("Mở máy" if vai == "chamcong" else "Tiếp tục").click()

    def nhan_may(self, ten_dang_nhap: str, pin: str) -> None:
        self.page.locator("#sd").select_option(ten_dang_nhap)
        self.page.locator("#spin").fill(pin)
        self.nut("Nhận máy").click()

    def doi_mat_khau(self, cu: str, moi: str, lai: str | None = None) -> Locator:
        self.page.locator("#pw-cu").fill(cu)
        self.page.locator("#pw-moi").fill(moi)
        self.page.locator("#pw-lai").fill(moi if lai is None else lai)
        return self.nut("Lưu mật khẩu mới")


class Khung(Man):
    """Thanh đầu, menu, đổi người trực, khóa màn hình."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.nguoi = page.locator(".tb-who b")
        self.ca = page.locator(".tb-ctx")
        self.man_khoa = page.get_by_role("dialog", name="Màn hình đã khóa")

    def mo_menu_nguoi(self) -> None:
        self.page.locator(".tb-user").click()

    def chon_nguoi_truc(self, ten: str) -> None:
        self.mo_menu_nguoi()
        self.page.locator(".tb-pop.show a.pop-i").filter(has_text=ten).click()

    def nhap_pin_nhan(self, pin: str) -> None:
        self.page.locator("#pin-nhan").fill(pin)
        self.nut("Nhận máy").click()

    def dang_xuat(self) -> None:
        self.mo_menu_nguoi()
        self.page.locator(".tb-pop.show a.pop-i").filter(has_text="Đăng xuất").or_(
            self.page.locator(".tb-pop.show a.pop-i").filter(has_text="Khóa máy và đăng xuất")).first.click()
        expect(self.page).to_have_url(re.compile(r"/man-hinh/F1-0-1$"))

    def mo_khoa(self, pin: str) -> None:
        self.page.locator("#khoa-ma").fill(pin)
        self.nut("Mở khóa").click()
