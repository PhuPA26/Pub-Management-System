"""Lỗi API và cách đổi lỗi SQLite sang HTTP (thiết kế backend 4.5)."""
from __future__ import annotations

import logging
import re
import sqlite3

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

log = logging.getLogger("backend")


class LoiApi(Exception):
    def __init__(self, http: int, ma: str, message: str, quy_tac: str | None = None,
                 chi_tiet: list[dict] | None = None):
        super().__init__(message)
        self.http, self.ma, self.message, self.quy_tac, self.chi_tiet = http, ma, message, quy_tac, chi_tiet

    def noi_dung(self) -> dict:
        d = {"message": self.message, "ma": self.ma}
        if self.quy_tac:
            d["quyTac"] = self.quy_tac
        if self.chi_tiet:
            d["chiTiet"] = self.chi_tiet
        return d


def khong_tim_thay(ten: str) -> LoiApi:
    return LoiApi(404, "KHONG_TIM_THAY", f"Không tìm thấy {ten}")


def xung_dot(message: str, quy_tac: str | None = None) -> LoiApi:
    return LoiApi(409, "XUNG_DOT_TRANG_THAI", message, quy_tac)


def vi_pham(quy_tac: str | None, message: str, chi_tiet: list[dict] | None = None) -> LoiApi:
    return LoiApi(409, "VI_PHAM_QUY_TAC", message, quy_tac, chi_tiet)


def khong_hop_le(message: str, chi_tiet: list[dict] | None = None) -> LoiApi:
    return LoiApi(422, "KHONG_HOP_LE", message, None, chi_tiet)


def khong_du_quyen(message: str = "Bạn không có quyền thực hiện thao tác này") -> LoiApi:
    return LoiApi(403, "KHONG_DU_QUYEN", message)


def chua_dang_nhap(message: str = "Chưa đăng nhập hoặc phiên đã hết hạn") -> LoiApi:
    return LoiApi(401, "CHUA_DANG_NHAP", message)


_TIEN_TO_QUY_TAC = ("QT-", "YC-", "NFR-", "KT-", "F1.", "Mục ")
_MAU = re.compile(r"^([^:\n]{2,40}): (.+)$", re.S)


def _viet_hoa(s: str) -> str:
    return s[:1].upper() + s[1:]


def tu_loi_sqlite(e: sqlite3.Error) -> LoiApi:
    thong_diep = str(e)
    m = _MAU.match(thong_diep)
    if m and m.group(1).startswith(_TIEN_TO_QUY_TAC):
        return vi_pham(m.group(1), _viet_hoa(m.group(2)))
    if "UNIQUE constraint failed" in thong_diep:
        log.info("Trùng khóa: %s", thong_diep)
        return LoiApi(409, "TRUNG_LAP", "Dữ liệu bị trùng với bản ghi đã có")
    if any(k in thong_diep for k in ("CHECK constraint failed", "FOREIGN KEY constraint failed",
                                     "NOT NULL constraint failed")):
        log.warning("Vi phạm ràng buộc CSDL: %s", thong_diep)      # chi tiết kỹ thuật chỉ để ở nhật ký máy chủ
        return khong_hop_le("Dữ liệu không hợp lệ" + (": có mục được chọn không tồn tại" if "FOREIGN KEY" in thong_diep
                                                       else ": thiếu thông tin bắt buộc" if "NOT NULL" in thong_diep
                                                       else ". Kiểm tra lại các ô đã nhập"))
    if "database is locked" in thong_diep:
        return LoiApi(503, "CSDL_BAN", "Cơ sở dữ liệu đang bận, thử lại sau ít giây")
    log.exception("Lỗi SQLite chưa phân loại", exc_info=e)
    return LoiApi(500, "LOI_HE_THONG", "Lỗi hệ thống")


def _loi_truong(err: dict) -> str:
    """Câu báo tiếng Việt cho lỗi kiểm dữ liệu hay gặp của pydantic."""
    ctx = err.get("ctx") or {}
    loai = err["type"]
    if loai == "value_error":
        return err["msg"].removeprefix("Value error, ")
    if loai == "finite_number":
        return "Phải là số hữu hạn"
    if loai == "missing":
        return "Thiếu thông tin bắt buộc"
    if loai == "string_too_short":
        return "Không được để trống" if ctx.get("min_length") == 1 else f"Ít nhất {ctx.get('min_length')} ký tự"
    if loai == "string_too_long":
        return f"Nhiều nhất {ctx.get('max_length')} ký tự"
    for ma, khoa, cau in (("greater_than_equal", "ge", "Phải từ {} trở lên"), ("greater_than", "gt", "Phải lớn hơn {}"),
                          ("less_than_equal", "le", "Không được quá {}"), ("less_than", "lt", "Phải nhỏ hơn {}")):
        if loai == ma:
            return cau.format(ctx.get(khoa))
    return err["msg"]


def dang_ky(app: FastAPI) -> None:
    @app.exception_handler(LoiApi)
    async def _loi_api(_: Request, e: LoiApi):
        return JSONResponse(e.noi_dung(), status_code=e.http)

    @app.exception_handler(sqlite3.Error)
    async def _loi_sqlite(_: Request, e: sqlite3.Error):
        loi = tu_loi_sqlite(e)
        return JSONResponse(loi.noi_dung(), status_code=loi.http)

    @app.exception_handler(RequestValidationError)
    async def _loi_du_lieu(_: Request, e: RequestValidationError):
        chi_tiet = [{"truong": ".".join(str(x) for x in err["loc"] if x != "body"), "message": _loi_truong(err)}
                    for err in e.errors()]
        ro = next((c["message"] for c, err in zip(chi_tiet, e.errors()) if err["type"] == "value_error"), None)
        return JSONResponse({"message": "Dữ liệu gửi lên không hợp lệ" + (f": {ro}" if ro else ""), "ma": "KHONG_HOP_LE",
                             "chiTiet": chi_tiet}, status_code=422)

    @app.exception_handler(OverflowError)
    async def _loi_so_qua_lon(_: Request, e: OverflowError):
        return JSONResponse({"message": "Số gửi lên quá lớn", "ma": "KHONG_HOP_LE"}, status_code=422)

    @app.exception_handler(StarletteHTTPException)
    async def _loi_http(_: Request, e: StarletteHTTPException):
        ma = {401: "CHUA_DANG_NHAP", 403: "KHONG_DU_QUYEN", 404: "KHONG_TIM_THAY"}.get(e.status_code, "LOI_HTTP")
        return JSONResponse({"message": str(e.detail), "ma": ma}, status_code=e.status_code)

    @app.exception_handler(Exception)
    async def _loi_khac(_: Request, e: Exception):
        log.exception("Lỗi không xử lý", exc_info=e)
        return JSONResponse({"message": "Lỗi hệ thống", "ma": "LOI_HE_THONG"}, status_code=500)
