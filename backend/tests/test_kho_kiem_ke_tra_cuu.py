"""Ca thử F1.4.10–F1.4.15 và việc tự động của kho (thiết kế backend 9.11–9.16, 6.8)."""
import pytest

from tests.conftest import CHU_QUAN, MAY_BAR, MAY_KHO, QLC_B

GIO_CA_B = "2026-11-14 23:00:00"


def _ton(may, nl):
    return may.sql("SELECT ton_so_sach, gia_von_binh_quan FROM nguyen_lieu WHERE id = ?", (nl,))[0]


def test_kiem_ke_duyet_va_vuot_nguong(may):
    may.dat_gio(GIO_CA_B)
    # dữ liệu mẫu đã có KK-20261114-01: mỗi ngày một biên bản cuối ngày, nên đếm lại bằng biên bản Toàn bộ
    assert may.post(MAY_BAR, "/kho/kiem-ke", {"loai": "Cuối ngày"}).status_code == 409
    r = may.post(MAY_BAR, "/kho/kiem-ke", {"loai": "Toàn bộ"})
    assert r.status_code == 201, r.text
    bb = r.json()
    assert bb["soBienBan"] == "KK-20261114-02"
    assert {d["ten"] for d in bb["danhSachCanDem"]} >= {"Bia Hà Nội chai 450 ml", "Coca-Cola lon", "Tôm sú đông lạnh",
                                                        "Mực ống tươi", "Thịt ba chỉ"}
    # ảnh chụp tồn lúc 23:00 theo sổ cái (trg_dong_kiem_ke_anh_chup_them): bia 195, coca 78, tôm 1,6
    ton = {d["ten"]: d["tonSoSach"] for d in bb["danhSachCanDem"]}
    assert ton["Bia Hà Nội chai 450 ml"] == 195 and ton["Coca-Cola lon"] == 78 and ton["Tôm sú đông lạnh"] == 1.6
    r = may.put(MAY_BAR, f"/kho/kiem-ke/{bb['id']}/dong", {"dong": [{"nguyenLieuId": 1, "soThucTe": 193}]})
    assert r.status_code == 409                                   # lệch phải có lý do
    r = may.put(MAY_BAR, f"/kho/kiem-ke/{bb['id']}/dong", {"dong": [
        {"nguyenLieuId": 1, "soThucTe": 193, "lyDo": "Vỡ 2 chai khi bê két"}, {"nguyenLieuId": 2, "soThucTe": 78}]})
    assert r.status_code == 200, r.text
    r = may.put(QLC_B, f"/kho/kiem-ke/{bb['id']}/dong", {"dong": [
        {"nguyenLieuId": 3, "soThucTe": 1.0, "lyDo": "Nghi ghi thiếu định mức"}]})
    assert r.status_code == 200, r.text
    r = r.json()
    dong = {d["ten"]: d for d in r["dong"]}
    assert dong["Bia Hà Nội chai 450 ml"]["chenhLech"] == -2 and dong["Bia Hà Nội chai 450 ml"]["giaTriChenhLech"] == -24444
    assert dong["Bia Hà Nội chai 450 ml"]["vuotNguong"] is False and dong["Coca-Cola lon"]["trangThai"] is None
    tom = dong["Tôm sú đông lạnh"]
    assert tom["vuotNguong"] and tom["canChuQuanDuyet"] and tom["giaTriChenhLech"] == -228000
    assert r["tomTat"]["choToiDuyet"] == 1                         # quản lý ca chỉ duyệt được dòng bia
    # duyệt bia → phiếu điều chỉnh, sổ cái theo lô hết hạn trước
    r = may.post(QLC_B, f"/kho/kiem-ke/dong/{dong['Bia Hà Nội chai 450 ml']['id']}/duyet")
    assert r.status_code == 200, r.text
    assert r.json()["phieuDieuChinh"]["soPhieu"] == "ĐC-20261114-02"
    # tồn hiện tại (cache) gồm cả chứng từ mẫu ngày 15/11: 87 − 2; lô 260926 đã hết nên trừ lô 261114
    assert _ton(may, 1)["ton_so_sach"] == 85
    assert may.sql("SELECT ma_lo, so_luong FROM giao_dich_kho ORDER BY id DESC LIMIT 1")[0] == {"ma_lo": "BHN-261114",
                                                                                                "so_luong": -2.0}
    # tôm: quản lý ca tự đếm và vượt ngưỡng → chỉ chủ quán duyệt
    assert may.post(QLC_B, f"/kho/kiem-ke/dong/{tom['id']}/duyet").status_code == 409
    r = may.post(CHU_QUAN, f"/kho/kiem-ke/dong/{tom['id']}/duyet")
    assert r.status_code == 200, r.text
    assert _ton(may, 3)["ton_so_sach"] == 0.4
    lo = may.sql("SELECT ma_lo, ton_lo FROM lo_hang WHERE nguyen_lieu_id = 3 ORDER BY han_su_dung")
    assert lo == [{"ma_lo": "TOM-261110", "ton_lo": 0.0}, {"ma_lo": "TOM-261114", "ton_lo": 0.4}]
    # rà soát khi hết dòng chờ
    assert may.post(QLC_B, f"/kho/kiem-ke/{bb['id']}/ra-soat").status_code == 200


def test_kiem_ke_dem_lai(may):
    may.dat_gio(GIO_CA_B)
    bb = may.post(MAY_BAR, "/kho/kiem-ke", {"loai": "Giữa ca"}).json()
    r = may.put(MAY_BAR, f"/kho/kiem-ke/{bb['id']}/dong", {"dong": [
        {"nguyenLieuId": 2, "soThucTe": 100, "lyDo": "Chưa rõ"}]})
    assert r.status_code == 200, r.text
    r = r.json()
    d = r["dong"][0]
    r = may.post(QLC_B, f"/kho/kiem-ke/dong/{d['id']}/tu-choi", {"lyDo": "Đếm lại thùng trong kho lạnh"})
    assert r.json()["trangThai"] == "Đếm lại"
    may.dat_gio("2026-11-14 23:10:00")
    # đếm lại lúc 23:10: sổ cái còn 76 lon (bán thêm 2), chụp lại cùng giờ đếm mới
    r = may.put(MAY_BAR, f"/kho/kiem-ke/{bb['id']}/dong", {"dong": [{"nguyenLieuId": 2, "soThucTe": 76}]}).json()
    assert r["dong"][0]["trangThai"] == "Chờ duyệt" and r["dong"][0]["chenhLech"] == 0
    r = may.post(QLC_B, f"/kho/kiem-ke/dong/{d['id']}/duyet")
    assert r.json()["trangThai"] == "Đã duyệt" and r.json()["phieuDieuChinh"] is None


def test_dieu_chinh_so_luong_va_don_gia(may):
    bia = _ton(may, 1)
    r = may.post(MAY_KHO, "/kho/phieu-dieu-chinh", {"loai": "Sửa phiếu nhập", "phieuNhapId": 2, "lyDo": "Thực nhận 4 két",
                                                   "dong": [{"dongNhapId": 3, "soLuongSau": 96}]})
    assert r.status_code == 201, r.text
    p = r.json()
    assert p["dong"][0]["thayDoiTon"] == -24 and p["dong"][0]["maLo"] == "BHN-261114" and p["dong"][0]["giaTriChenh"] == -300000
    # hai phiếu cùng sửa một dòng: phiếu sau bị chặn khi ghi sổ
    p2 = may.post(MAY_KHO, "/kho/phieu-dieu-chinh", {"loai": "Sửa phiếu nhập", "phieuNhapId": 2, "lyDo": "x",
                                                    "dong": [{"dongNhapId": 3, "soLuongSau": 100}]}).json()
    r = may.post(MAY_KHO, f"/kho/phieu-dieu-chinh/{p['id']}/ghi-so")
    assert r.status_code == 200, r.text
    moi = _ton(may, 1)
    assert moi["ton_so_sach"] == bia["ton_so_sach"] - 24
    assert moi["gia_von_binh_quan"] == pytest.approx(
        (bia["ton_so_sach"] * bia["gia_von_binh_quan"] - 24 * 12500) / (bia["ton_so_sach"] - 24), abs=0.01)
    assert may.post(MAY_KHO, f"/kho/phieu-dieu-chinh/{p2['id']}/ghi-so").status_code == 409
    assert may.delete(MAY_KHO, f"/kho/phieu-dieu-chinh/{p2['id']}").status_code == 204
    # sửa đơn giá tôm 380.000 → 370.000 đ/kg × 3,0 kg
    tom = _ton(may, 3)
    p = may.post(MAY_KHO, "/kho/phieu-dieu-chinh", {"loai": "Sửa phiếu nhập", "phieuNhapId": 3, "lyDo": "Tính sai giá",
                                                   "dong": [{"dongNhapId": 5, "donGiaSau": 370000}]}).json()
    assert p["dong"][0]["giaTriChenh"] == -30000
    assert may.post(MAY_KHO, f"/kho/phieu-dieu-chinh/{p['id']}/ghi-so").status_code == 200
    assert _ton(may, 3)["gia_von_binh_quan"] == pytest.approx((tom["ton_so_sach"] * 380000 - 30000) / tom["ton_so_sach"], abs=0.01)
    gd = may.sql("SELECT loai, so_luong, gia_tri_dieu_chinh FROM giao_dich_kho ORDER BY id DESC LIMIT 1")[0]
    assert gd == {"loai": "Điều chỉnh giá", "so_luong": 0.0, "gia_tri_dieu_chinh": -30000}
    # phiếu xuất decor không sửa qua phiếu điều chỉnh
    r = may.post(MAY_KHO, "/kho/phieu-dieu-chinh", {"loai": "Sửa phiếu xuất", "phieuXuatId": 3, "lyDo": "x",
                                                   "dong": [{"dongXuatId": 3, "soLuongSau": 25}]})
    assert r.status_code == 409


def test_ton_kho_va_excel(may):
    r = may.get(MAY_KHO, "/kho/ton-kho").json()
    coca = next(x for x in r["duLieu"] if x["ten"] == "Coca-Cola lon")
    assert "Cận hạn 1 lô" in coca["canhBao"] and r["demTheo"]["Cận hạn"] == 1
    assert may.get(MAY_BAR, "/kho/ton-kho").status_code == 403
    r = may.get(MAY_KHO, "/kho/ton-kho", params={"dinhDang": "xlsx"})
    assert r.status_code == 200 and r.headers["content-type"].startswith("application/vnd.openxmlformats")


def test_the_kho_bia(may):
    r = may.get(MAY_KHO, "/kho/the-kho", params={"nguyenLieuId": 1, "tuNgay": "2026-11-14", "denNgay": "2026-11-14"}).json()
    assert r["tonDau"] == 240 and r["nhap"] == 120 and r["xuat"]["dieuChinh"] == 2
    assert r["xuat"]["ban"] == 186                                # 186 chai bán theo kịch bản 14/11
    assert r["tonCuoi"] == r["tonDau"] + r["nhap"] - r["xuat"]["tong"] + r["hoanNhap"] == 172   # khớp số đếm 172
    den_nay = may.get(MAY_KHO, "/kho/the-kho", params={"nguyenLieuId": 1, "tuNgay": "2026-11-14", "denNgay": "2026-11-30"})
    assert den_nay.json()["tonCuoi"] == _ton(may, 1)["ton_so_sach"]
    assert r["dong"][0]["chungTu"]["so"] == "PN-20261114-02" and r["dong"][0]["tonSau"] == 360


def test_lo_can_han_va_viec_danh_dau_lo(may):
    r = may.get(MAY_KHO, "/kho/lo-hang/can-han").json()
    nhan = {x["maLo"]: (x["nhan"], x["soNgayConLai"]) for x in r["duLieu"]}
    assert nhan == {"COC-261020": ("Cận hạn", 21)}                # lô ngô 261030 đã dùng hết trong dữ liệu mẫu
    # 21/12: lô ngô cuối (NGO-261115, hạn 20/12) hết hạn → Ngô chiên bơ không còn lô dùng được
    may.dat_gio("2026-12-21 06:30:00")
    r = may.post(CHU_QUAN, "/he-thong/viec-tu-dong/kho.danh_dau_lo/chay")
    assert r.status_code == 200, r.text
    kq = r.json()["ketQua"]
    assert set(kq["loHetHan"]) == {"COC-261020", "TOM-261110", "NGO-261030", "NGO-261115"}
    assert [m["ten"] for m in kq["monTamNgung"]] == ["Ngô chiên bơ"]
    assert may.sql("SELECT ly_do_tam_ngung FROM mon WHERE id = 3")[0]["ly_do_tam_ngung"] == "Lô hết hạn"
    assert may.post(CHU_QUAN, "/he-thong/viec-tu-dong/kho.danh_dau_lo/chay").status_code == 409
    assert may.post(CHU_QUAN, "/he-thong/viec-tu-dong/kho.danh_dau_lo/chay", {"chayLai": True}).status_code == 200
    # lô hết hạn còn tồn hiện trong gợi ý phiếu hủy
    may.sql("INSERT INTO lich_ca_tuan (tuan_bat_dau, nguoi_lap_id, thoi_diem_lap) VALUES ('2026-12-21', 2, '2026-12-18 09:00:00')")
    may.sql("INSERT INTO phan_ca (nhan_vien_id, ngay, ca_lam_viec_id, vi_tri_id) VALUES (13, '2026-12-21', 3, 8)")
    may.dat_gio("2026-12-21 08:00:00")
    may.vao_ca("2026-12-21")
    goi_y = may.get(MAY_KHO, "/kho/phieu-xuat/goi-y", params={"loai": "Hủy hết hạn"}).json()["duLieu"]
    assert [g["maLo"] for g in goi_y] == ["COC-261020", "NGO-261115"]


def test_doi_chieu_cache(may):
    r = may.post(CHU_QUAN, "/he-thong/viec-tu-dong/kho.doi_chieu_cache/chay").json()
    assert r["trangThai"] == "Xong" and r["soBanGhi"] == 0


def test_bao_cao_hang_tuoi(may):
    r = may.get(MAY_KHO, "/kho/bao-cao-hang-tuoi", params={"nguyenLieuId": 7}).json()
    hom_nay = r["ngay"][-1]
    assert hom_nay["ngayKd"] == "2026-11-14" and hom_nay["gioHetTon"] == "20:31" and hom_nay["nhap"] == 2.1
    assert r["tomTat"]["soNgayHetTruoc22h"] == 1
    assert may.get(MAY_KHO, "/kho/bao-cao-hang-tuoi", params={"nguyenLieuId": 1}).status_code == 422
