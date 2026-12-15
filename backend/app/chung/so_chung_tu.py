"""Sinh số chứng từ <tiền tố>-<YYYYMMDD>-<NN> (thiết kế backend 6.5). Gọi trong giao dịch."""
from __future__ import annotations

from .ket_noi import nhieu


def cap_so(conn, tien_to: str, ngay_kd: str, bang: str, cot: str = "so_phieu") -> str:
    goc = f"{tien_to}-{ngay_kd.replace('-', '')}-"
    lon_nhat = 0
    for r in nhieu(conn, f"SELECT {cot} AS so FROM {bang} WHERE {cot} LIKE ?", (goc + "%",)):
        duoi = r["so"][len(goc):]
        if duoi.isdigit():
            lon_nhat = max(lon_nhat, int(duoi))
    return f"{goc}{lon_nhat + 1:02d}"
