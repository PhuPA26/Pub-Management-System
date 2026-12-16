"""Kết nối SQLite và giao dịch (thiết kế backend 6.1)."""
from __future__ import annotations

import sqlite3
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


def ket_noi() -> Iterator[sqlite3.Connection]:
    """Dependency FastAPI: mỗi request một kết nối."""
    conn = mo_ket_noi()
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def giao_dich(conn: sqlite3.Connection):
    """Giao dịch ghi. BEGIN IMMEDIATE lấy khóa ghi ngay để các request ghi xếp hàng."""
    if conn.in_transaction:
        raise RuntimeError("Không lồng giao dịch: hàm dùng chung nhận conn đang ở trong giao dịch")
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield conn
        conn.execute("COMMIT")
    except BaseException:
        conn.execute("ROLLBACK")
        raise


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
