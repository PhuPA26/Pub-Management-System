"""Kết nối SQLite và giao dịch (thiết kế backend 6.1)."""
from __future__ import annotations

import sqlite3
import threading
from contextlib import contextmanager
from typing import Any, Iterator

from . import cau_hinh

NOI_DUNG_KET_NOI_SQL = (cau_hinh.THU_MUC_REPO / "db" / "ket-noi.sql").read_text(encoding="utf-8")


def mo_ket_noi(duong_dan=None) -> sqlite3.Connection:
    conn = sqlite3.connect(
        str(duong_dan or cau_hinh.lay().duong_dan_csdl),
        isolation_level=None,          # tự quản BEGIN/COMMIT
        check_same_thread=False,       # dependency và endpoint có thể chạy ở hai luồng
    )
    conn.row_factory = sqlite3.Row
    conn.executescript(NOI_DUNG_KET_NOI_SQL)
    return conn


class KhoKetNoi:
    """Giữ kết nối của request trước cho request sau (NFR-06). Mở một kết nối mất cỡ 10 ms vì SQLite đọc lại cả schema.

    Chỉ giữ khi máy chủ đang chạy: main._vong_doi gọi mo() lúc bật, dong() lúc tắt. Ngoài khoảng đó mỗi request mở rồi
    đóng như thường, nên chép đè file CSDL được khi máy chủ không chạy.
    """

    def __init__(self) -> None:
        self._khoa, self._ranh, self._duong_dan = threading.Lock(), [], None

    def mo(self, so_san: int) -> None:
        self.dong()
        self._duong_dan = cau_hinh.lay().duong_dan_csdl
        self._ranh = [mo_ket_noi(self._duong_dan) for _ in range(so_san)]

    def dong(self) -> None:
        with self._khoa:
            ranh, self._ranh, self._duong_dan = self._ranh, [], None
        for c in ranh:
            c.close()

    def lay(self) -> sqlite3.Connection:
        with self._khoa:
            if self._ranh:
                return self._ranh.pop()
        return mo_ket_noi()

    def tra(self, conn: sqlite3.Connection) -> None:
        with self._khoa:
            if self._duong_dan is not None and not conn.in_transaction:
                self._ranh.append(conn)
                return
        conn.close()


KHO_KET_NOI = KhoKetNoi()


def ket_noi() -> Iterator[sqlite3.Connection]:
    """Dependency FastAPI: mỗi request một kết nối, không request nào dùng chung cùng lúc."""
    conn = KHO_KET_NOI.lay()
    try:
        yield conn
    except BaseException:       # request lỗi: con trỏ đọc dở còn treo trong traceback, không dùng lại kết nối này
        conn.close()
        raise
    KHO_KET_NOI.tra(conn)


# Các luồng của máy chủ xếp hàng ở đây để được đánh thức ngay khi tới lượt. Chờ bằng busy_timeout thì SQLite ngủ từng nhịp
# tới 100 ms dù khóa đã rảnh. Khóa của CSDL vẫn là lớp bảo vệ chính, kể cả khi có tiến trình khác cùng ghi.
_XEP_HANG_GHI = threading.Lock()
CHO_GHI_TOI_DA = 5          # giây, bằng busy_timeout trong db/ket-noi.sql


@contextmanager
def giao_dich(conn: sqlite3.Connection):
    """Giao dịch ghi. BEGIN IMMEDIATE lấy khóa ghi ngay để các request ghi xếp hàng."""
    if conn.in_transaction:
        raise RuntimeError("Không lồng giao dịch: hàm dùng chung nhận conn đang ở trong giao dịch")
    toi_luot = _XEP_HANG_GHI.acquire(timeout=CHO_GHI_TOI_DA)      # quá hạn thì để khóa của CSDL quyết định như trước
    try:
        conn.execute("BEGIN IMMEDIATE")
        try:
            yield conn
            conn.execute("COMMIT")
        except BaseException:
            conn.execute("ROLLBACK")
            raise
    finally:
        if toi_luot:
            _XEP_HANG_GHI.release()


def mot(conn: sqlite3.Connection, sql: str, tham_so: Any = ()) -> dict | None:
    dong = conn.execute(sql, tham_so).fetchone()
    return dict(dong) if dong is not None else None


def nhieu(conn: sqlite3.Connection, sql: str, tham_so: Any = ()) -> list[dict]:
    return [dict(d) for d in conn.execute(sql, tham_so).fetchall()]


def gia_tri(conn: sqlite3.Connection, sql: str, tham_so: Any = ()):
    dong = conn.execute(sql, tham_so).fetchone()
    return dong[0] if dong is not None else None


def them(conn: sqlite3.Connection, bang: str, du_lieu: dict) -> int:
    cot = list(du_lieu)
    sql = f"INSERT INTO {bang} ({', '.join(cot)}) VALUES ({', '.join('?' for _ in cot)})"
    return conn.execute(sql, [du_lieu[c] for c in cot]).lastrowid


def sua(conn: sqlite3.Connection, bang: str, du_lieu: dict, dieu_kien: str, tham_so: Any = ()) -> int:
    if not du_lieu:
        return 0
    gan = ", ".join(f"{c} = ?" for c in du_lieu)
    return conn.execute(f"UPDATE {bang} SET {gan} WHERE {dieu_kien}",
                        [*du_lieu.values(), *tham_so]).rowcount
