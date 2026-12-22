"""F1.3 Thực đơn – xử lý ghi (thiết kế backend 8). Mỗi hàm chạy trọn trong một giao dịch."""
from __future__ import annotations

import re
import secrets
from pathlib import Path

from app.chung import cau_hinh, dong_ho, nhat_ky, so_chung_tu, thong_bao
from app.chung.ket_noi import gia_tri, giao_dich, mot, nhieu, sua, them
from app.chung.loi import khong_du_quyen, khong_hop_le, khong_tim_thay, vi_pham, xung_dot
from app.chung.tep_anh import kiem_anh
from app.chung.xac_thuc import NguoiGoi, co_mot_quyen
from app.kho import ton_kho


def _lay(conn, bang: str, id_: int, ten: str) -> dict:
    r = mot(conn, f"SELECT * FROM {bang} WHERE id = ?", (id_,))
    if r is None:
        raise khong_tim_thay(ten)
    return r


# --------------------------------------------------------------------------- 8.1 nhóm món
def _kiem_ten_nhom(conn, ten: str, tru_id: int | None = None) -> None:
    if any(r["ten"].strip().casefold() == ten.strip().casefold() for r in nhieu(
            conn, "SELECT ten FROM nhom_mon WHERE id IS NOT ?", (tru_id,))):
        raise xung_dot(f"Đã có nhóm món tên {ten}", "F1.3.1")


def them_nhom(conn, nguoi: NguoiGoi, d: dict) -> int:
    with giao_dich(conn):
        _kiem_ten_nhom(conn, d["ten"])
        thu_tu = d.get("thu_tu") or (gia_tri(conn, "SELECT coalesce(max(thu_tu), 0) + 1 FROM nhom_mon"))
        id_ = them(conn, "nhom_mon", {"ma": d["ma"], "ten": d["ten"], "loai": d["loai"], "thu_tu": thu_tu,
                                      "hien_tren_app": int(d.get("hien_tren_app", True)),
                                      "tao_boi": nguoi.nhan_vien_id, "tao_luc": dong_ho.bay_gio(conn)})
        nhat_ky.ghi(conn, nguoi, "nhom_mon", id_, "Thêm", moi=d)
    return id_


def sua_nhom(conn, nguoi: NguoiGoi, nhom_id: int, d: dict) -> None:
    with giao_dich(conn):
        cu = _lay(conn, "nhom_mon", nhom_id, "nhóm món")
        if d.get("ten") is not None and d["ten"] != cu["ten"]:
            _kiem_ten_nhom(conn, d["ten"], nhom_id)
        if d.get("dang_dung") is False and gia_tri(
                conn, "SELECT count(*) FROM mon WHERE nhom_mon_id = ? AND trang_thai <> 'Ngừng kinh doanh'", (nhom_id,)):
            raise vi_pham("F1.3.1", "Chuyển các món sang nhóm khác hoặc ngừng kinh doanh trước khi ngừng dùng nhóm")
        moi = {k: (int(v) if isinstance(v, bool) else v) for k, v in d.items()}
        sua(conn, "nhom_mon", {**moi, "sua_boi": nguoi.nhan_vien_id, "sua_luc": dong_ho.bay_gio(conn)}, "id = ?", (nhom_id,))
        nhat_ky.ghi(conn, nguoi, "nhom_mon", nhom_id, "Sửa", {k: cu[k] for k in moi}, moi)


def doi_thu_tu(conn, nguoi: NguoiGoi, thu_tu: list[dict]) -> None:
    with giao_dich(conn):
        dang_dung = {r["id"] for r in nhieu(conn, "SELECT id FROM nhom_mon WHERE dang_dung = 1")}
        gui = {t["id"] for t in thu_tu}
        if not dang_dung <= gui:
            raise khong_hop_le("Danh sách thứ tự phải gồm mọi nhóm đang dùng")
        for t in thu_tu:
            conn.execute("UPDATE nhom_mon SET thu_tu = ?, sua_boi = ?, sua_luc = ? WHERE id = ?",
                         (t["thu_tu"], nguoi.nhan_vien_id, dong_ho.bay_gio(conn), t["id"]))
        nhat_ky.ghi(conn, nguoi, "nhom_mon", 0, "Sửa", moi={"thuTu": thu_tu}, ly_do="Đổi thứ tự hiện trên app")


# --------------------------------------------------------------------------- 8.2 món
def them_mon(conn, nguoi: NguoiGoi, d: dict) -> int:
    if not re.fullmatch(r"[A-Za-z0-9-]+", d["ma"]):
        raise khong_hop_le("Mã món chỉ gồm chữ không dấu, số và dấu gạch ngang, ví dụ M021",
                           [{"truong": "ma", "message": "Chỉ gồm chữ không dấu, số và dấu gạch ngang"}])
    with giao_dich(conn):
        _lay(conn, "nhom_mon", d["nhom_mon_id"], "nhóm món")
        id_ = them(conn, "mon", {**d, "co_dinh_muc": int(d.get("co_dinh_muc", True)), "trang_thai": "Đang bán",
                                 "tao_boi": nguoi.nhan_vien_id, "tao_luc": dong_ho.bay_gio(conn)})
        nhat_ky.ghi(conn, nguoi, "mon", id_, "Thêm", moi=d)
        ton_kho.sau_khi_doi_ton(conn, [], "Định mức mới", nguoi, mon_ids=[id_])    # chưa có định mức thì chưa bán được
    return id_


def sua_mon(conn, nguoi: NguoiGoi, mon_id: int, d: dict) -> None:
    if "an_khoi_ban_chay" in d and not co_mot_quyen(conn, nguoi, "CHU_QUAN"):
        raise khong_du_quyen("Chỉ chủ quán ẩn món khỏi danh sách bán chạy (QT-BC-06)")
    with giao_dich(conn):
        cu = _lay(conn, "mon", mon_id, "món")
        if "nhom_mon_id" in d:
            _lay(conn, "nhom_mon", d["nhom_mon_id"], "nhóm món")
        moi = {k: (int(v) if isinstance(v, bool) else v) for k, v in d.items()}
        sua(conn, "mon", {**moi, "sua_boi": nguoi.nhan_vien_id, "sua_luc": dong_ho.bay_gio(conn)}, "id = ?", (mon_id,))
        nhat_ky.ghi(conn, nguoi, "mon", mon_id, "Sửa", {k: cu[k] for k in moi}, moi)
        if "co_dinh_muc" in moi and moi["co_dinh_muc"] != cu["co_dinh_muc"]:
            ton_kho.sau_khi_doi_ton(conn, [], "Định mức mới", nguoi, mon_ids=[mon_id])


def luu_anh(conn, nguoi: NguoiGoi, mon_id: int, ten_tep: str, noi_dung: bytes, kieu: str) -> str:
    duoi = kiem_anh(noi_dung, kieu, 2)
    with giao_dich(conn):
        m = _lay(conn, "mon", mon_id, "món")
        thu_muc = cau_hinh.lay().thu_muc_anh
        thu_muc.mkdir(parents=True, exist_ok=True)
        ten = f"mon-{mon_id}-{secrets.token_hex(3)}{duoi}"     # không dùng mã món: mã do người dùng gõ
        (Path(thu_muc) / ten).write_bytes(noi_dung)
        duong_dan = f"/api/tep/anh/{ten}"
        conn.execute("UPDATE mon SET hinh_anh = ?, sua_boi = ?, sua_luc = ? WHERE id = ?",
                     (duong_dan, nguoi.nhan_vien_id, dong_ho.bay_gio(conn), mon_id))
        nhat_ky.ghi(conn, nguoi, "mon", mon_id, "Sửa", {"hinh_anh": m["hinh_anh"]}, {"hinh_anh": duong_dan})
    return duong_dan


def ngung_kinh_doanh(conn, nguoi: NguoiGoi, mon_id: int, ly_do: str) -> None:
    with giao_dich(conn):
        m = _lay(conn, "mon", mon_id, "món")
        if m["trang_thai"] == "Ngừng kinh doanh":
            raise xung_dot("Món đã ngừng kinh doanh")
        if gia_tri(conn, "SELECT count(*) FROM dong_order WHERE mon_id = ? AND trang_thai IN"
                         " ('Chờ xác nhận', 'Chờ làm', 'Đang làm')", (mon_id,)):
            raise vi_pham("QT-TD-03", "Món còn dòng đang chờ hoặc đang chế biến")
        ton_kho.doi_trang_thai_mon(conn, mon_id, "Ngừng kinh doanh", None, "Chủ quán ngừng kinh doanh", ly_do, nguoi)
        nhat_ky.ghi(conn, nguoi, "mon", mon_id, "Đổi trạng thái", {"trang_thai": m["trang_thai"]},
                    {"trang_thai": "Ngừng kinh doanh"}, ly_do)


def kinh_doanh_lai(conn, nguoi: NguoiGoi, mon_id: int) -> dict:
    with giao_dich(conn):
        m = _lay(conn, "mon", mon_id, "món")
        if m["trang_thai"] != "Ngừng kinh doanh":
            raise xung_dot("Món đang kinh doanh")
        ton_kho.doi_trang_thai_mon(conn, mon_id, "Đang bán", None, "Mở bán lại", "Kinh doanh lại", nguoi)
        nhat_ky.ghi(conn, nguoi, "mon", mon_id, "Đổi trạng thái", {"trang_thai": "Ngừng kinh doanh"},
                    {"trang_thai": "Đang bán"})
        return ton_kho.sau_khi_doi_ton(conn, [], "Định mức mới", nguoi, mon_ids=[mon_id])


def de_xuat_thoi_gian(conn, nguoi: NguoiGoi, mon_id: int, phut: int, ly_do: str) -> int:
    with giao_dich(conn):
        m = _lay(conn, "mon", mon_id, "món")
        if gia_tri(conn, "SELECT 1 FROM de_xuat_thoi_gian_chuan WHERE mon_id = ? AND trang_thai = 'Chờ duyệt'", (mon_id,)):
            raise xung_dot("Món đã có đề xuất đang chờ duyệt", "F1.3.2")
        if phut == m["thoi_gian_chuan_phut"]:
            raise khong_hop_le("Số phút đề xuất phải khác thời gian chuẩn hiện tại")
        id_ = them(conn, "de_xuat_thoi_gian_chuan", {
            "mon_id": mon_id, "phut_hien_tai": m["thoi_gian_chuan_phut"], "phut_de_xuat": phut, "ly_do": ly_do,
            "nguoi_de_xuat_id": nguoi.nhan_vien_id, "thoi_diem_de_xuat": dong_ho.bay_gio(conn)})
        thong_bao.gui(conn, thong_bao.nguoi_co_vai_tro(conn, "CHU_QUAN"), "Chờ duyệt",
                      f"Bếp trưởng đề xuất {m['ten']}: {m['thoi_gian_chuan_phut']} → {phut} phút",
                      "de_xuat_thoi_gian_chuan", id_)
        nhat_ky.ghi(conn, nguoi, "de_xuat_thoi_gian_chuan", id_, "Thêm", moi={"phut_de_xuat": phut, "ly_do": ly_do})
    return id_


def xu_ly_de_xuat(conn, nguoi: NguoiGoi, de_xuat_id: int, hanh_dong: str, ly_do: str | None = None) -> None:
    """hanh_dong: 'rut-lai' | 'duyet' | 'tu-choi'."""
    with giao_dich(conn):
        dx = _lay(conn, "de_xuat_thoi_gian_chuan", de_xuat_id, "đề xuất thời gian chuẩn")
        if dx["trang_thai"] != "Chờ duyệt":
            raise xung_dot("Đề xuất đã được xử lý", "F1.3.2")
        bay_gio = dong_ho.bay_gio(conn)
        if hanh_dong == "rut-lai":
            if dx["nguoi_de_xuat_id"] != nguoi.nhan_vien_id:
                raise khong_du_quyen("Chỉ người đề xuất rút lại được")
            conn.execute("UPDATE de_xuat_thoi_gian_chuan SET trang_thai = 'Đã rút' WHERE id = ?", (de_xuat_id,))
            moi = "Đã rút"
        else:
            if dx["nguoi_de_xuat_id"] == nguoi.nhan_vien_id:
                raise vi_pham("F1.3.2", "Người duyệt phải khác người đề xuất")
            moi = "Đã duyệt" if hanh_dong == "duyet" else "Từ chối"
            conn.execute("UPDATE de_xuat_thoi_gian_chuan SET trang_thai = ?, nguoi_duyet_id = ?, thoi_diem_duyet = ?,"
                         " ly_do_tu_choi = ? WHERE id = ?",
                         (moi, nguoi.nhan_vien_id, bay_gio, ly_do if moi == "Từ chối" else None, de_xuat_id))
            ten = gia_tri(conn, "SELECT ten FROM mon WHERE id = ?", (dx["mon_id"],))
            thong_bao.gui(conn, [dx["nguoi_de_xuat_id"]], "Chờ duyệt",
                          f"Đề xuất thời gian chuẩn {ten} {dx['phut_de_xuat']} phút: {moi.lower()}",
                          "de_xuat_thoi_gian_chuan", de_xuat_id)
        nhat_ky.ghi(conn, nguoi, "de_xuat_thoi_gian_chuan", de_xuat_id, "Đổi trạng thái",
                    {"trang_thai": "Chờ duyệt"}, {"trang_thai": moi}, ly_do)


# --------------------------------------------------------------------------- 8.3 phiếu ban hành giá
def _kiem_tra_phieu_gia(conn, d: dict, phieu_id: int | None) -> None:
    loi = []
    if d["hieu_luc_tu"] <= dong_ho.bay_gio(conn):
        loi.append({"truong": "hieuLucTu", "message": "Ngày giờ hiệu lực phải sau bây giờ"})
    trung = gia_tri(conn, "SELECT so_phieu FROM phieu_ban_hanh_gia WHERE hieu_luc_tu = ? AND id IS NOT ?",
                    (d["hieu_luc_tu"], phieu_id))
    if trung:
        loi.append({"truong": "hieuLucTu", "message": f"Đã có phiếu {trung} cùng mốc hiệu lực"})
    don_vi = int(float(gia_tri(conn, "SELECT gia_tri FROM tham_so WHERE ma = 'DON_VI_LAM_TRON'") or 1))
    thay = set()
    for i, dong in enumerate(d["dong"]):
        m = mot(conn, "SELECT ten, trang_thai FROM mon WHERE id = ?", (dong["mon_id"],))
        if m is None:
            loi.append({"truong": f"dong[{i}].monId", "message": "Không có món"})
            continue
        if m["trang_thai"] == "Ngừng kinh doanh":
            loi.append({"truong": f"dong[{i}].monId", "message": f"{m['ten']} đã ngừng kinh doanh"})
        if dong["mon_id"] in thay:
            loi.append({"truong": f"dong[{i}].monId", "message": f"{m['ten']} có hai dòng"})
        thay.add(dong["mon_id"])
        if dong["gia"] % don_vi:
            loi.append({"truong": f"dong[{i}].gia", "message": f"Giá phải là bội số của {don_vi:,} đồng".replace(",", ".")})
    if not d["dong"]:
        loi.append({"truong": "dong", "message": "Phiếu phải có ít nhất một món"})
    if loi:
        raise vi_pham("QT-TD-01", "Phiếu ban hành giá chưa hợp lệ", loi)


def _ghi_dong_gia(conn, phieu_id: int, dong: list[dict]) -> None:
    cu = {r["mon_id"]: r["id"] for r in nhieu(conn, "SELECT id, mon_id FROM gia_ban WHERE phieu_ban_hanh_gia_id = ?",
                                              (phieu_id,))}
    moi = {d["mon_id"]: d["gia"] for d in dong}
    for mon_id, gia_id in cu.items():
        if mon_id not in moi:
            conn.execute("DELETE FROM gia_ban WHERE id = ?", (gia_id,))
    for mon_id, gia in moi.items():
        if mon_id in cu:
            conn.execute("UPDATE gia_ban SET gia = ? WHERE id = ?", (gia, cu[mon_id]))
        else:
            them(conn, "gia_ban", {"phieu_ban_hanh_gia_id": phieu_id, "mon_id": mon_id, "gia": gia})


def lap_phieu_gia(conn, nguoi: NguoiGoi, d: dict) -> int:
    with giao_dich(conn):
        _kiem_tra_phieu_gia(conn, d, None)
        id_ = them(conn, "phieu_ban_hanh_gia", {
            "so_phieu": so_chung_tu.cap_so(conn, "BHG", dong_ho.ngay_kd(conn), "phieu_ban_hanh_gia"),
            "hieu_luc_tu": d["hieu_luc_tu"], "nguoi_lap_id": nguoi.nhan_vien_id, "trang_thai": "Nháp",
            "ly_do": d.get("ly_do"), "ghi_chu": d.get("ghi_chu")})
        _ghi_dong_gia(conn, id_, d["dong"])
        nhat_ky.ghi(conn, nguoi, "phieu_ban_hanh_gia", id_, "Thêm", moi=d)
    return id_


def _phieu_gia_nhap(conn, phieu_id: int) -> dict:
    p = _lay(conn, "phieu_ban_hanh_gia", phieu_id, "phiếu ban hành giá")
    if p["trang_thai"] != "Nháp":
        raise xung_dot("Phiếu đã ban hành, không sửa được; lập phiếu mới", "QT-TD-01")
    return p


def sua_phieu_gia(conn, nguoi: NguoiGoi, phieu_id: int, d: dict) -> None:
    with giao_dich(conn):
        _phieu_gia_nhap(conn, phieu_id)
        _kiem_tra_phieu_gia(conn, d, phieu_id)
        conn.execute("UPDATE phieu_ban_hanh_gia SET hieu_luc_tu = ?, ly_do = ?, ghi_chu = ? WHERE id = ?",
                     (d["hieu_luc_tu"], d.get("ly_do"), d.get("ghi_chu"), phieu_id))
        _ghi_dong_gia(conn, phieu_id, d["dong"])
        nhat_ky.ghi(conn, nguoi, "phieu_ban_hanh_gia", phieu_id, "Sửa", moi=d)


def xoa_phieu_gia(conn, nguoi: NguoiGoi, phieu_id: int) -> None:
    with giao_dich(conn):
        p = _phieu_gia_nhap(conn, phieu_id)
        dong = nhieu(conn, "SELECT mon_id, gia FROM gia_ban WHERE phieu_ban_hanh_gia_id = ?", (phieu_id,))
        conn.execute("DELETE FROM gia_ban WHERE phieu_ban_hanh_gia_id = ?", (phieu_id,))
        conn.execute("DELETE FROM phieu_ban_hanh_gia WHERE id = ?", (phieu_id,))
        nhat_ky.ghi(conn, nguoi, "phieu_ban_hanh_gia", phieu_id, "Xóa nháp", cu={**p, "dong": dong})


def ban_hanh_gia(conn, nguoi: NguoiGoi, phieu_id: int, ly_do: str) -> None:
    with giao_dich(conn):
        p = _phieu_gia_nhap(conn, phieu_id)
        if not gia_tri(conn, "SELECT count(*) FROM gia_ban WHERE phieu_ban_hanh_gia_id = ?", (phieu_id,)):
            raise vi_pham("QT-TD-01", "Phiếu chưa có món nào")
        if p["hieu_luc_tu"] <= dong_ho.bay_gio(conn):
            raise vi_pham("QT-TD-01", "Mốc hiệu lực đã qua; sửa ngày giờ hiệu lực trước khi ban hành")
        conn.execute("UPDATE phieu_ban_hanh_gia SET trang_thai = 'Đã ban hành', ly_do = ? WHERE id = ?", (ly_do, phieu_id))
        nhat_ky.ghi(conn, nguoi, "phieu_ban_hanh_gia", phieu_id, "Đổi trạng thái", {"trang_thai": "Nháp"},
                    {"trang_thai": "Đã ban hành"}, ly_do)


# --------------------------------------------------------------------------- 8.4 định mức
def _dau_ngay_kd_sau(conn) -> str:
    from datetime import date, timedelta
    return f"{date.fromisoformat(dong_ho.ngay_kd(conn)) + timedelta(days=1)} 06:00:00"


def _dong_ban_moi(conn, mon_id: int) -> list[dict]:
    return nhieu(conn, "SELECT * FROM dinh_muc WHERE mon_id = ? AND trang_thai IN ('Nháp', 'Chờ duyệt')", (mon_id,))


def luu_ban_moi(conn, nguoi: NguoiGoi, mon_id: int, d: dict) -> None:
    with giao_dich(conn):
        m = _lay(conn, "mon", mon_id, "món")
        if not m["co_dinh_muc"]:
            raise vi_pham("QT-TD-02", "Món không dùng định mức")
        cu = _dong_ban_moi(conn, mon_id)
        if any(r["trang_thai"] == "Chờ duyệt" for r in cu):
            raise xung_dot("Bản mới đang chờ chủ quán duyệt; rút lại để sửa", "QT-TD-02")
        hieu_luc = d.get("hieu_luc_tu") or (cu[0]["hieu_luc_tu"] if cu else _dau_ngay_kd_sau(conn))
        # Bản bị từ chối vẫn giữ mốc hiệu lực của nó (không sửa được), nên bản lập lại lùi một giây để không trùng khóa
        while gia_tri(conn, "SELECT 1 FROM dinh_muc WHERE mon_id = ? AND trang_thai = 'Từ chối' AND hieu_luc_tu = ?",
                      (mon_id, hieu_luc)):
            hieu_luc = gia_tri(conn, "SELECT datetime(?, '+1 seconds')", (hieu_luc,))
        gan_nhat = gia_tri(conn, "SELECT max(hieu_luc_tu) FROM dinh_muc WHERE mon_id = ? AND trang_thai = 'Đã duyệt'",
                           (mon_id,))
        if gan_nhat and hieu_luc <= gan_nhat:
            raise khong_hop_le("Ngày hiệu lực của bản mới phải sau bản đã duyệt gần nhất")
        loi, thay = [], set()
        for i, dong in enumerate(d["dong"]):
            nl = mot(conn, "SELECT ten, loai FROM nguyen_lieu WHERE id = ?", (dong["nguyen_lieu_id"],))
            if nl is None:
                loi.append({"truong": f"dong[{i}].nguyenLieuId", "message": "Không có nguyên liệu"})
            elif nl["loai"] == "Vật tư":
                loi.append({"truong": f"dong[{i}].nguyenLieuId", "message": f"{nl['ten']} là vật tư, không vào định mức"})
            if dong["nguyen_lieu_id"] in thay:
                loi.append({"truong": f"dong[{i}].nguyenLieuId", "message": "Mỗi nguyên liệu một dòng"})
            thay.add(dong["nguyen_lieu_id"])
        if not d["dong"]:
            loi.append({"truong": "dong", "message": "Định mức phải có ít nhất một nguyên liệu"})
        if loi:
            raise vi_pham("QT-TD-02", "Định mức chưa hợp lệ", loi)
        theo_nl = {r["nguyen_lieu_id"]: r for r in cu}
        moi = {x["nguyen_lieu_id"]: x["luong_dung"] for x in d["dong"]}
        for nl_id, r in theo_nl.items():
            if nl_id not in moi:
                conn.execute("DELETE FROM dinh_muc WHERE id = ?", (r["id"],))
        for nl_id, luong in moi.items():
            if nl_id in theo_nl:
                conn.execute("UPDATE dinh_muc SET luong_dung = ?, hieu_luc_tu = ? WHERE id = ?",
                             (luong, hieu_luc, theo_nl[nl_id]["id"]))
            else:
                them(conn, "dinh_muc", {"mon_id": mon_id, "nguyen_lieu_id": nl_id, "luong_dung": luong,
                                        "hieu_luc_tu": hieu_luc, "nguoi_lap_id": nguoi.nhan_vien_id, "trang_thai": "Nháp"})
        nhat_ky.ghi(conn, nguoi, "mon", mon_id, "Sửa", moi={"hieuLucTu": hieu_luc, "dong": d["dong"]},
                    ly_do="Lập bản định mức mới")
        if d.get("duyet_ngay"):
            if not co_mot_quyen(conn, nguoi, "CHU_QUAN"):
                raise khong_du_quyen("Chỉ chủ quán duyệt định mức")
            conn.execute("UPDATE dinh_muc SET trang_thai = 'Chờ duyệt' WHERE mon_id = ? AND trang_thai = 'Nháp'", (mon_id,))
            _duyet_ban_moi(conn, nguoi, mon_id)


def xu_ly_ban_moi(conn, nguoi: NguoiGoi, mon_id: int, hanh_dong: str, ly_do: str | None = None) -> dict | None:
    """hanh_dong: 'gui' | 'rut-lai' | 'duyet' | 'tu-choi' | 'xoa'."""
    with giao_dich(conn):
        _lay(conn, "mon", mon_id, "món")
        dong = _dong_ban_moi(conn, mon_id)
        if not dong:
            raise xung_dot("Món không còn bản định mức nào chờ xử lý; bản này có thể vừa được người khác xử lý", "QT-TD-02")
        tt = dong[0]["trang_thai"]
        can = {"gui": "Nháp", "rut-lai": "Chờ duyệt", "duyet": "Chờ duyệt", "tu-choi": "Chờ duyệt", "xoa": "Nháp"}[hanh_dong]
        if tt != can:
            raise xung_dot(f"Bản định mức đang {tt}", "QT-TD-02")
        ket_qua = None
        if hanh_dong == "gui":
            conn.execute("UPDATE dinh_muc SET trang_thai = 'Chờ duyệt' WHERE mon_id = ? AND trang_thai = 'Nháp'", (mon_id,))
            ten = gia_tri(conn, "SELECT ten FROM mon WHERE id = ?", (mon_id,))
            thong_bao.gui(conn, thong_bao.nguoi_co_vai_tro(conn, "CHU_QUAN"), "Chờ duyệt",
                          f"Định mức mới của {ten} chờ duyệt", "mon", mon_id)
        elif hanh_dong == "rut-lai":
            conn.execute("UPDATE dinh_muc SET trang_thai = 'Nháp' WHERE mon_id = ? AND trang_thai = 'Chờ duyệt'", (mon_id,))
        elif hanh_dong == "tu-choi":
            conn.execute("UPDATE dinh_muc SET trang_thai = 'Từ chối', nguoi_duyet_id = ?, thoi_diem_duyet = ?,"
                         " ly_do_tu_choi = ? WHERE mon_id = ? AND trang_thai = 'Chờ duyệt'",
                         (nguoi.nhan_vien_id, dong_ho.bay_gio(conn), ly_do, mon_id))
            thong_bao.gui(conn, {r["nguoi_lap_id"] for r in dong}, "Chờ duyệt", "Định mức mới bị từ chối: " + (ly_do or ""),
                          "mon", mon_id)
        elif hanh_dong == "duyet":
            ket_qua = _duyet_ban_moi(conn, nguoi, mon_id)
        else:
            conn.execute("DELETE FROM dinh_muc WHERE mon_id = ? AND trang_thai = 'Nháp'", (mon_id,))
        nhat_ky.ghi(conn, nguoi, "mon", mon_id, "Xóa nháp" if hanh_dong == "xoa" else "Đổi trạng thái",
                    {"trang_thai": tt}, {"hanhDong": hanh_dong}, ly_do)
        return ket_qua


def _duyet_ban_moi(conn, nguoi: NguoiGoi, mon_id: int) -> dict:
    """QT-TD-02: định mức có hiệu lực sau khi duyệt; bản cũ ghi hieu_luc_den."""
    bay_gio = dong_ho.bay_gio(conn)
    dong = _dong_ban_moi(conn, mon_id)
    hieu_luc = max(dong[0]["hieu_luc_tu"], bay_gio)
    if hieu_luc != dong[0]["hieu_luc_tu"]:
        conn.execute("UPDATE dinh_muc SET trang_thai = 'Nháp' WHERE mon_id = ? AND trang_thai = 'Chờ duyệt'", (mon_id,))
        conn.execute("UPDATE dinh_muc SET hieu_luc_tu = ? WHERE mon_id = ? AND trang_thai = 'Nháp'", (hieu_luc, mon_id))
        conn.execute("UPDATE dinh_muc SET trang_thai = 'Chờ duyệt' WHERE mon_id = ? AND trang_thai = 'Nháp'", (mon_id,))
    nl_cu = [r["nguyen_lieu_id"] for r in nhieu(
        conn, "SELECT nguyen_lieu_id FROM dinh_muc WHERE mon_id = ? AND trang_thai = 'Đã duyệt' AND hieu_luc_den IS NULL",
        (mon_id,))]
    conn.execute("UPDATE dinh_muc SET hieu_luc_den = ? WHERE mon_id = ? AND trang_thai = 'Đã duyệt'"
                 " AND hieu_luc_den IS NULL AND hieu_luc_tu < ?", (hieu_luc, mon_id, hieu_luc))
    conn.execute("UPDATE dinh_muc SET trang_thai = 'Đã duyệt', nguoi_duyet_id = ?, thoi_diem_duyet = ?"
                 " WHERE mon_id = ? AND trang_thai = 'Chờ duyệt'", (nguoi.nhan_vien_id, bay_gio, mon_id))
    nguoi_lap = {r["nguoi_lap_id"] for r in dong} - {nguoi.nhan_vien_id}
    if nguoi_lap:
        thong_bao.gui(conn, nguoi_lap, "Chờ duyệt", "Định mức mới đã được duyệt", "mon", mon_id)
    return ton_kho.sau_khi_doi_ton(conn, nl_cu + [r["nguyen_lieu_id"] for r in dong], "Định mức mới", nguoi,
                                   mon_ids=[mon_id])


# --------------------------------------------------------------------------- 8.5 tình trạng bán
def tam_ngung(conn, nguoi: NguoiGoi, mon_id: int, ly_do: str) -> None:
    with giao_dich(conn):
        m = _lay(conn, "mon", mon_id, "món")
        if m["trang_thai"] != "Đang bán":
            raise xung_dot(f"Món đang {m['trang_thai']}", "QT-TD-03")
        ly = "Quản lý ca tạm ngưng" if co_mot_quyen(conn, nguoi, "QUAN_LY_CA") else "Bếp báo hết"
        ton_kho.doi_trang_thai_mon(conn, mon_id, "Tạm ngưng", ly, ly, ly_do, nguoi)
        thong_bao.gui(conn, thong_bao.nguoi_theo_vi_tri(conn, "PHUC_VU", "QUAN_LY_CA", chi_trong_ca=True),
                      "Món tạm ngưng", f"Tạm ngưng {m['ten']}: {ly_do}", "mon", mon_id)


def mo_ban_lai(conn, nguoi: NguoiGoi, mon_id: int) -> None:
    with giao_dich(conn):
        m = _lay(conn, "mon", mon_id, "món")
        if m["trang_thai"] != "Tạm ngưng":
            raise xung_dot(f"Món đang {m['trang_thai']}", "QT-TD-03")
        if m["ly_do_tam_ngung"] in ("Hết tồn", "Lô hết hạn"):
            raise vi_pham("QT-TD-03", "Món tự mở bán lại khi có tồn")
        if m["ly_do_tam_ngung"] == "Quản lý ca tạm ngưng" and not co_mot_quyen(conn, nguoi, "QUAN_LY_CA"):
            raise khong_du_quyen("Món do quản lý ca tạm ngưng, chỉ quản lý ca mở bán lại (QT-TD-03)")
        if ton_kho.so_phan_con_ban(conn, mon_id) == 0:
            raise vi_pham("QT-KH-06", "Món chưa có số phần còn bán")
        ton_kho.doi_trang_thai_mon(conn, mon_id, "Đang bán", None, "Mở bán lại", None, nguoi)
