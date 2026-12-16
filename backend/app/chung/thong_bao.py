"""Gửi thong_bao cho nhân viên (thiết kế backend 6.4)."""
from __future__ import annotations

from typing import Iterable

from . import dong_ho
from .ket_noi import gia_tri, nhieu


def gui(conn, nhan_vien_ids: Iterable[int], loai: str, noi_dung: str, bang: str | None = None,
        ban_ghi_id: int | None = None, mot_lan_moi_ngay: bool = False) -> int:
    bay_gio = dong_ho.bay_gio(conn)
    tu, den = dong_ho.khoang_ngay_kd(dong_ho.ngay_kd_cua(bay_gio))
    so = 0
    for nv in sorted(set(i for i in nhan_vien_ids if i)):
        if mot_lan_moi_ngay and gia_tri(
                conn, "SELECT 1 FROM thong_bao WHERE nhan_vien_id = ? AND loai = ? AND bang_lien_quan IS ?"
                " AND ban_ghi_lien_quan_id IS ? AND thoi_diem BETWEEN ? AND ?",
                (nv, loai, bang, ban_ghi_id, tu, den)):
            continue
        conn.execute(
            "INSERT INTO thong_bao (nhan_vien_id, loai, noi_dung, bang_lien_quan, ban_ghi_lien_quan_id, thoi_diem)"
            " VALUES (?, ?, ?, ?, ?, ?)", (nv, loai, noi_dung, bang, ban_ghi_id, bay_gio))
        so += 1
    return so


def nguoi_theo_vi_tri(conn, *ma_vi_tri: str, chi_trong_ca: bool = False) -> list[int]:
    dau_hoi = ",".join("?" for _ in ma_vi_tri)
    if not chi_trong_ca:
        return [r["id"] for r in nhieu(
            conn, f"SELECT nv.id FROM nhan_vien nv JOIN vi_tri v ON v.id = nv.vi_tri_id"
                  f" WHERE v.ma IN ({dau_hoi}) AND nv.trang_thai = 'Đang làm'", ma_vi_tri)]
    bay_gio = dong_ho.bay_gio(conn)
    return [r["nhan_vien_id"] for r in nhieu(
        conn, f"SELECT DISTINCT k.nhan_vien_id FROM v_phan_ca_khung_gio k JOIN vi_tri v ON v.id = k.vi_tri_id"
              f" WHERE v.ma IN ({dau_hoi}) AND ? >= k.bat_dau AND ? < k.ket_thuc",
        (*ma_vi_tri, bay_gio, bay_gio))]


def nguoi_co_vai_tro(conn, *ma_vai_tro: str) -> list[int]:
    dau_hoi = ",".join("?" for _ in ma_vai_tro)
    return [r["nhan_vien_id"] for r in nhieu(
        conn, f"SELECT DISTINCT nhan_vien_id FROM v_nhan_vien_vai_tro WHERE vai_tro IN ({dau_hoi})", ma_vai_tro)]
