"""Bán hàng: F1.1.1 sơ đồ bàn, F1.2.1 bàn trong khu vực, F1.2.2 order, F1.2.4 bếp và bar."""
from __future__ import annotations

import re

from playwright.sync_api import Locator, Page, expect

from .co_so import Man

KHU = {"B": "Tầng 1", "S": "Sân trước", "P": "Tầng 2"}


class SoDoBan(Man):
    ma, tieu_de = "F1.1.1", "Sơ đồ bàn và xếp bàn"

    def __init__(self, page: Page):
        super().__init__(page)
        self.the_ban = page.locator(".split-r > .card")
        self.nut_xep = page.get_by_role("button", name="Xếp khách, mở order")

    def ban(self, ma: str) -> Locator:
        return self.page.locator(".tcard").filter(has=self.page.locator(".code", has_text=re.compile(f"^{ma}$")))

    def khu(self, ma: str) -> None:
        self.page.locator(".toolbar .chip").filter(has_text=KHU[ma[0]]).click()

    def chon(self, ma: str, so_khach: int | None = None) -> "SoDoBan":
        if ma[0] != "B":
            self.khu(ma)
        self.ban(ma).click()
        expect(self.the_ban.get_by_role("heading", name=ma, exact=True)).to_be_visible()
        if so_khach is not None:
            self.dat_so_khach(so_khach)
        return self

    def dat_so_khach(self, n: int) -> None:
        so = self.the_ban.locator(".stepper b")
        hien = int(so.inner_text())
        for _ in range(abs(n - hien)):
            self.the_ban.get_by_role("button", name="Thêm 1 khách" if n > hien else "Bớt 1 khách").click()
        expect(so).to_have_text(str(n))

    def xep(self) -> None:
        self.nut_xep.click()

    def trang_thai(self, ma: str) -> Locator:
        return self.ban(ma).locator(".tag")


class BanKhuVuc(Man):
    ma, tieu_de = "F1.2.1", "Bàn trong khu vực"

    def ban(self, ma: str) -> Locator:
        return self.page.locator(".tcard").filter(has=self.page.locator(".code", has_text=re.compile(f"^{ma}$")))

    def viec(self, chu: str) -> Locator:
        return self.page.locator(".checklist .ci").filter(has_text=chu)


class OrderBan(Man):
    ma = "F1.2.2"

    def __init__(self, page: Page):
        super().__init__(page)
        self.nut_gui = page.get_by_role("button", name=re.compile(r"^Gửi bếp.bar \("))
        self.cot = page.locator(".pv-grid > div").nth(1)
        self.thong_bao = page.locator(".pv-gui .banner")

    def mo_ban(self, ma: str) -> "OrderBan":
        self.page.goto(f"{self.duong_dan}?ban={ma}")
        return self

    def the_mon(self, ten: str) -> Locator:
        return self.page.locator(".dish").filter(has=self.page.get_by_role("button", name="Thêm " + ten, exact=True))

    def nut_them(self, ten: str) -> Locator:
        return self.page.get_by_role("button", name="Thêm " + ten, exact=True)

    def them(self, ten: str, so_luong: int = 1, ghi_chu: str | None = None) -> None:
        for _ in range(so_luong):
            self.nut_them(ten).click()
        if ghi_chu:
            self.page.get_by_label("Ghi chú món " + ten).fill(ghi_chu)

    def chua_gui(self, ten: str) -> Locator:
        return self.cot.locator(".ci").filter(has=self.page.get_by_label("Ghi chú món " + ten))

    def dong(self, ten: str) -> Locator:
        """Dòng đã gửi hoặc dòng khách gọi qua QR."""
        return self.cot.locator(".ci").filter(has=self.page.locator("b", has_text=re.compile(re.escape(ten) + r" × \d+")))

    def gui(self) -> None:
        self.nut_gui.click()

    def hop_huy(self, ly_do: str | None, nut: str, so_luong: int | None = None) -> Locator:
        h = self.hop()
        if so_luong is not None:
            so = h.locator(".stepper b")
            for _ in range(int(so.inner_text()) - so_luong):
                h.get_by_role("button", name="Bớt 1", exact=True).click()
            expect(so).to_have_text(str(so_luong))
        if ly_do is not None:
            h.locator("#ht-lydo").fill(ly_do)
        return h.get_by_role("button", name=nut, exact=True)


class ManBep(Man):
    ma = "F1.2.4"

    def mo(self, tham_so: str = ""):
        super().mo(tham_so)
        expect(self.page.locator(".kds-col")).to_have_count(4)
        return self

    def cot(self, ten: str) -> Locator:
        return self.page.locator(".kds-col").filter(has=self.page.locator("h4 span", has_text=re.compile(f"^{ten}$")))

    def phieu(self, *chu: str) -> Locator:
        r = self.page.locator(".ticket")
        for c in chu:
            r = r.filter(has_text=c)
        return r

    def bat_dau(self, *chu: str) -> None:
        self.phieu(*chu).get_by_role("button", name="Bắt đầu làm").click()

    def xong(self, *chu: str) -> None:
        self.phieu(*chu).get_by_role("button", name="Đã xong").click()

    def cho_bung(self, chu: str) -> Locator:
        return self.page.locator(".kds-side h3:text('Đã xong, chờ bưng') + .checklist .ci").filter(has_text=chu)

    def vua_huy(self, chu: str) -> Locator:
        return self.page.locator(".kds-side h3:text('Vừa hủy, dừng làm') + .checklist .ci").filter(has_text=chu)

    def mon(self, ten: str) -> Locator:
        return self.page.locator(".kds-side button.ci").filter(has=self.page.get_by_text(ten, exact=True))
