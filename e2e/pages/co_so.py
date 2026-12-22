"""Lớp cơ sở của page object: các thành phần dùng chung trong frontend/src/shell.

Giao diện không có data-testid và phần lớn nhãn không gắn với ô nhập (thiếu htmlFor), nên ô nhập được tìm theo khối
`.field` chứa nhãn. Phần tử còn lại tìm theo vai trò và chữ người dùng nhìn thấy.
"""
from __future__ import annotations

import re

from playwright.sync_api import Locator, Page, expect


def so(n: int | float) -> str:
    """1018000 → '1.018.000' như giao diện."""
    return f"{n:,.0f}".replace(",", ".")


def tien(n: int) -> str:
    return so(n) + " đ"


class Man:
    ma: str = ""                # "F1.1.1"
    tieu_de: str | None = None

    def __init__(self, page: Page):
        self.page = page

    # ------------------------------------------------------------------ mở màn
    @property
    def duong_dan(self) -> str:
        return "/man-hinh/" + self.ma.replace(".", "-")

    def mo(self, tham_so: str = ""):
        self.page.goto(self.duong_dan + tham_so)
        if self.tieu_de:
            expect(self.page.get_by_role("heading", name=self.tieu_de).first).to_be_visible()
        return self

    # ------------------------------------------------------------------ tìm phần tử
    def nut(self, ten: str | re.Pattern, trong: Locator | None = None, exact: bool = True) -> Locator:
        return (trong or self.page).get_by_role("button", name=ten, exact=exact if isinstance(ten, str) else None)

    def truong(self, nhan: str, trong: Locator | None = None) -> Locator:
        """Khối .field có nhãn này (bỏ dấu * bắt buộc)."""
        mau = re.compile(r"^\s*" + re.escape(nhan) + r"\s*(\*|\(.*\))?\s*$")
        return (trong or self.page).locator(".field").filter(has=self.page.locator("label").filter(has_text=mau)).first

    def o(self, nhan: str, trong: Locator | None = None) -> Locator:
        return self.truong(nhan, trong).locator("input, select, textarea").first

    def dien(self, nhan: str, gia_tri, trong: Locator | None = None) -> None:
        o = self.o(nhan, trong)
        if o.evaluate("e => e.tagName") == "SELECT":
            o.select_option(label=gia_tri) if isinstance(gia_tri, str) else o.select_option(gia_tri)
        else:
            o.fill(str(gia_tri))

    def chon(self, o: Locator, dau: str) -> None:
        """Chọn mục có chữ bắt đầu bằng `dau` khi danh sách đã tải xong."""
        muc = o.locator("option").filter(has_text=re.compile("^" + re.escape(dau))).first
        expect(muc).to_be_attached()
        o.select_option(label=muc.inner_text())

    def dong(self, *chu: str, trong: Locator | None = None) -> Locator:
        """Dòng của bảng có đủ các chữ."""
        r = (trong or self.page).locator("tbody tr")
        for c in chu:
            r = r.filter(has_text=c)
        return r

    def muc(self, chu: str) -> Locator:
        """Mục của danh sách bên trái."""
        return self.page.locator(".list .li").filter(has_text=chu)

    def the(self, tieu_de: str) -> Locator:
        return self.page.locator(".card").filter(has=self.page.get_by_role("heading", name=tieu_de))

    def hop(self) -> Locator:
        return self.page.get_by_role("dialog")

    # ------------------------------------------------------------------ kết quả
    def bao(self, chu: str | re.Pattern) -> None:
        """Có dải báo thành công chứa chữ này."""
        expect(self.page.locator(".banner.b-success").filter(has_text=chu).first).to_be_visible()

    def bao_loi(self, chu: str | re.Pattern) -> None:
        expect(self.page.locator(".banner.b-danger, .errmsg").filter(has_text=chu).first).to_be_visible()

    def xac_nhan(self, nut: str, ly_do: str | None = None) -> None:
        h = self.hop()
        if ly_do is not None:
            h.locator("textarea").fill(ly_do)
        h.get_by_role("button", name=nut, exact=True).click()


def chon_ngay(o: Locator, ngay: str) -> None:
    o.fill(ngay)
