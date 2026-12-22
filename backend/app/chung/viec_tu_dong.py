"""Đăng ký và chạy việc tự động theo đồng hồ giả lập (thiết kế backend 6.8)."""
from __future__ import annotations

import json
import logging
import threading
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Callable

from . import cau_hinh, dong_ho
from .ket_noi import giao_dich, gia_tri, mo_ket_noi, mot, nhieu
from .loi import khong_hop_le, khong_tim_thay, vi_pham, xung_dot

log = logging.getLogger("backend.viec_tu_dong")


@dataclass(frozen=True)
class Viec:
    ma: str
    ten: str
    luc: str            # 'HH:MM'
    ky: str             # 'ngay' (hằng ngày lúc `luc`) | 'thang' (ngày 1 hằng tháng lúc `luc`)
    ham: Callable
    module: str


DANH_SACH: dict[str, Viec] = {}
# Việc quét: chạy ở mọi vòng của bộ chạy (mỗi CHU_KY_VIEC_GIAY giây), không ghi lan_chay_viec vì chạy liên tục.
# Dùng cho các xử lý "mỗi phút" của thiết kế CSDL mục 8 (nhả đặt bàn quá giờ, báo món trễ...). Hàm phải chạy
# lại được nhiều lần (idempotent): chỉ đổi dữ liệu đã đến hạn, thông báo dùng mot_lan_moi_ngay.
QUET: dict[str, Viec] = {}


def viec_dinh_ky(ma: str, ten: str, luc: str, ky: str = "ngay") -> Callable:
    def _dang_ky(ham: Callable) -> Callable:
        DANH_SACH[ma] = Viec(ma, ten, luc, ky, ham, ham.__module__)
        return ham
    return _dang_ky


def viec_quet(ma: str, ten: str) -> Callable:
    def _dang_ky(ham: Callable) -> Callable:
        QUET[ma] = Viec(ma, ten, "", "quét", ham, ham.__module__)
        return ham
    return _dang_ky


def quet(conn, ma: str | None = None, nguoi=None) -> dict:
    """Chạy một việc quét (hoặc tất cả), mỗi việc một giao dịch. Trả {mã: kết quả}."""
    if ma is not None and ma not in QUET:
        raise khong_tim_thay(f"việc quét {ma}")
    kq = {}
    for v in ([QUET[ma]] if ma else list(QUET.values())):
        with giao_dich(conn):
            kq[v.ma] = v.ham(conn, dong_ho.bay_gio(conn), nguoi) or {}
    return kq


def ky_den_han(viec: Viec, bay_gio: str) -> str:
    """Kỳ đến hạn gần nhất: ngày (lịch) của lần `luc` gần nhất ≤ bây giờ; với kỳ tháng là 'YYYY-MM'."""
    t = dong_ho.doc(bay_gio)
    hom_nay = t.date()
    da_qua_gio = t.strftime("%H:%M") >= viec.luc
    if viec.ky == "thang":
        dau_thang = hom_nay.replace(day=1)
        if hom_nay == dau_thang and not da_qua_gio:
            dau_thang = (dau_thang - timedelta(days=1)).replace(day=1)
        return dau_thang.strftime("%Y-%m")
    return (hom_nay if da_qua_gio else hom_nay - timedelta(days=1)).isoformat()


def _kiem_ky(viec: Viec, ky: str, bay_gio: str) -> str:
    """Kỳ nhập tay phải đúng định dạng và không ở tương lai: chạy trước kỳ sẽ xử lý dữ liệu chưa đến hạn."""
    thang = viec.ky == "thang"
    try:
        if len(ky) != (7 if thang else 10):
            raise ValueError
        date.fromisoformat(ky + "-01" if thang else ky)
    except ValueError:
        raise khong_hop_le("Kỳ phải có dạng " + ("YYYY-MM" if thang else "YYYY-MM-DD"),
                           [{"truong": "ky", "message": "Sai định dạng"}]) from None
    if ky > bay_gio[:len(ky)]:
        raise vi_pham(None, f"Kỳ {ky} sau ngày hiện tại {bay_gio[:10]}, chưa chạy được")
    return ky


def _so_lan(conn, ma: str, ky: str, trang_thai: str) -> int:
    return gia_tri(conn, "SELECT count(*) FROM lan_chay_viec WHERE ma_viec = ? AND ky = ? AND trang_thai = ?",
                   (ma, ky, trang_thai))


def chay(conn, ma: str, kich_hoat: str = "Tự động", nguoi=None, ky: str | None = None,
         chay_lai: bool = False) -> dict:
    """Chạy một việc: ghi lan_chay_viec 'Đang chạy', chạy trong giao dịch riêng, ghi kết quả."""
    viec = DANH_SACH.get(ma)
    if viec is None:
        raise khong_tim_thay(f"việc tự động {ma}")
    ky = _kiem_ky(viec, ky, dong_ho.bay_gio(conn)) if ky else ky_den_han(viec, dong_ho.bay_gio(conn))
    if _so_lan(conn, ma, ky, "Xong") and not chay_lai:
        raise xung_dot("Việc đã chạy cho kỳ này")
    with giao_dich(conn):
        lan_id = conn.execute(
            "INSERT INTO lan_chay_viec (ma_viec, ky, kich_hoat, nhan_vien_id, bat_dau, trang_thai)"
            " VALUES (?, ?, ?, ?, ?, 'Đang chạy')",
            (ma, ky, kich_hoat, getattr(nguoi, "nhan_vien_id", None) if kich_hoat == "Bấm tay" else None,
             dong_ho.bay_gio(conn))).lastrowid
    try:
        with giao_dich(conn):
            ket_qua = viec.ham(conn, ky, nguoi) or {}
        with giao_dich(conn):
            conn.execute("UPDATE lan_chay_viec SET trang_thai = 'Xong', ket_thuc = ?, so_ban_ghi = ?, ket_qua = ?"
                         " WHERE id = ?", (dong_ho.bay_gio(conn), ket_qua.get("soBanGhi", 0),
                                           json.dumps(ket_qua, ensure_ascii=False), lan_id))
    except Exception as e:  # ghi lỗi rồi báo tiếp cho người gọi
        with giao_dich(conn):
            conn.execute("UPDATE lan_chay_viec SET trang_thai = 'Lỗi', ket_thuc = ?, loi = ? WHERE id = ?",
                         (dong_ho.bay_gio(conn), str(e) or type(e).__name__, lan_id))
        raise
    return lan_chay(conn, lan_id)


def lan_chay(conn, lan_id: int) -> dict:
    r = mot(conn, "SELECT * FROM lan_chay_viec WHERE id = ?", (lan_id,))
    return {"id": r["id"], "maViec": r["ma_viec"], "ky": r["ky"], "kichHoat": r["kich_hoat"],
            "batDau": r["bat_dau"], "ketThuc": r["ket_thuc"], "trangThai": r["trang_thai"],
            "soBanGhi": r["so_ban_ghi"], "ketQua": json.loads(r["ket_qua"]) if r["ket_qua"] else None,
            "loi": r["loi"]}


def tong_quan(conn) -> list[dict]:
    bay_gio = dong_ho.bay_gio(conn)
    kq = []
    for v in sorted(DANH_SACH.values(), key=lambda v: (v.luc, v.ma)):
        ky = ky_den_han(v, bay_gio)
        gan = mot(conn, "SELECT id FROM lan_chay_viec WHERE ma_viec = ? ORDER BY id DESC LIMIT 1", (v.ma,))
        kq.append({"ma": v.ma, "ten": v.ten, "luc": v.luc, "ky": v.ky, "module": v.module,
                   "kyDenHan": ky, "daChayKyNay": bool(_so_lan(conn, v.ma, ky, "Xong")),
                   "lanGanNhat": lan_chay(conn, gan["id"]) if gan else None})
    for v in sorted(QUET.values(), key=lambda v: v.ma):
        kq.append({"ma": v.ma, "ten": v.ten, "luc": None, "ky": "quét", "module": v.module, "kyDenHan": None,
                   "daChayKyNay": None, "lanGanNhat": None})
    return kq


def cac_lan_chay(conn, ma: str) -> list[dict]:
    return [lan_chay(conn, r["id"]) for r in
            nhieu(conn, "SELECT id FROM lan_chay_viec WHERE ma_viec = ? ORDER BY id DESC LIMIT 50", (ma,))]


def mot_vong(conn) -> None:
    """Một lần kiểm tra: chạy các việc đến hạn mà kỳ đó chưa Xong và chưa lỗi quá 3 lần."""
    bay_gio = dong_ho.bay_gio(conn)
    for v in DANH_SACH.values():
        ky = ky_den_han(v, bay_gio)
        if _so_lan(conn, v.ma, ky, "Xong") or _so_lan(conn, v.ma, ky, "Lỗi") >= 3:
            continue
        try:
            chay(conn, v.ma, "Tự động", None, ky)
            log.info("Đã chạy %s kỳ %s", v.ma, ky)
        except Exception:
            log.exception("Việc %s kỳ %s lỗi", v.ma, ky)
    for ma in QUET:
        try:
            quet(conn, ma)
        except Exception:
            log.exception("Việc quét %s lỗi", ma)


class BoChay:
    """Luồng nền chạy việc tự động mỗi CHU_KY_VIEC_GIAY giây."""

    def __init__(self) -> None:
        self._dung = threading.Event()
        self._luong: threading.Thread | None = None

    def bat_dau(self) -> None:
        self._luong = threading.Thread(target=self._vong_lap, name="viec-tu-dong", daemon=True)
        self._luong.start()

    def dung(self) -> None:
        self._dung.set()
        if self._luong:
            self._luong.join(timeout=5)

    def _vong_lap(self) -> None:
        chu_ky = cau_hinh.lay().chu_ky_viec_giay
        while not self._dung.is_set():
            conn = None
            try:
                conn = mo_ket_noi()
                mot_vong(conn)
                dong_ho.ghi_moc(conn)
            except Exception:
                log.exception("Vòng chạy việc tự động lỗi")
            finally:
                if conn:
                    conn.close()
            self._dung.wait(chu_ky)
