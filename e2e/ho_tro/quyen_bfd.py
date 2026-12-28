"""Bảng "Tài khoản và form" của docs/survey/bfd-phan-ra-chuc-nang.md §3, chép tay để đối chiếu với giao diện."""
from __future__ import annotations

_SO_LA = {"F1.0": 6, "F1.1": 10, "F1.2": 5, "F1.3": 5, "F1.4": 15, "F1.5": 11, "F1.6": 10, "F1.7": 6, "F1.8": 10}
TAT_CA = [f"{n}.{i}" for n, so in _SO_LA.items() for i in range(1, so + 1)]
# Mở cho mọi người, không cần tài khoản nhân viên
CONG_KHAI = ["F1.0.1", "F1.8.1", "F1.8.2", "F1.8.3", "F1.8.4", "F1.8.5"]


def _mo(chu: str) -> set[str]:
    """'F1.4.1-7 F1.5.4' → các mã lá."""
    ra = set()
    for x in chu.split():
        nhanh, _, dai = x.rpartition(".")
        tu, _, den = dai.partition("-")
        ra |= {f"{nhanh}.{i}" for i in range(int(tu), int(den or tu) + 1)}
    return ra


_NHAN_VIEN = _mo("F1.6.5 F1.6.8 F1.6.10")
QUYEN = {
    "chuquan": _mo("F1.0.2-6 F1.1.6 F1.1.9 F1.1.10 F1.3.1-4 F1.4.10 F1.5.4 F1.5.6 F1.5.10 F1.5.11 F1.6.1 F1.6.2 F1.6.5 F1.6.9 F1.7.1-6 F1.8.6-10"),
    "quanly": _mo("F1.1.1 F1.1.3-5 F1.1.7 F1.2.3 F1.2.5 F1.3.1 F1.3.2 F1.3.5 F1.4.6-11 F1.4.13 F1.5.4 F1.5.5 F1.5.6 F1.5.8 F1.5.9"
                  " F1.6.2-5 F1.6.7-10 F1.7.1 F1.7.2 F1.7.5 F1.7.6 F1.8.6"),
    "beptruong": _mo("F1.3.2 F1.3.4 F1.3.5 F1.4.3 F1.4.8 F1.7.5") | _NHAN_VIEN,
    "nhanvien": _NHAN_VIEN,
    "thungan": _mo("F1.1.1-4 F1.5.1-3 F1.5.5-9"),
    "phucvu": _mo("F1.1.8 F1.2.1 F1.2.2"),
    "bep": _mo("F1.2.4 F1.4.3 F1.4.4"),
    "bar": _mo("F1.2.4 F1.4.3 F1.4.4 F1.4.10 F1.4.13"),
    "kho": _mo("F1.4.1-7 F1.4.10-15 F1.7.3 F1.7.5"),
    "chamcong": _mo("F1.6.6"),
}
assert len(TAT_CA) == 78
