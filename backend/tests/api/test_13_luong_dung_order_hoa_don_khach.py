"""Luồng đúng và biên của F1.2 (gọi món), F1.5 (hóa đơn, danh mục giảm giá), F1.8 (khách), việc tự động.

Căn cứ: thiết kế mục 18, 19, 20; QT-BG-04…09; QT-HD-01…11; QT-KQ-01…09.
"""
from __future__ import annotations

import pytest

from tests.api.test_04_hoan_tien_coc_chot_ca import _chot, _dem
from tests.api.tien_ich import (BIA, CHU_QUAN, GA, MAY_BAR, MAY_BEP, NAM, QLC_B, SDT_MAU, TN_BAN, TN_TT, ban_da_tra, chup, goi_mon, hd, khach_moi,
                                khong_doi, lap_hd, loi, mat_khau_mau, mo_ban, mot_gt, ok, tra)


def _dong(may, bang, id_):
    return may.sql(f"SELECT * FROM {bang} WHERE id = ?", (id_,))[0]


# =============================================================================================== gọi món
def test_thuc_don_goi_mon(may):
    ds = ok(may.get(NAM, "/goi-mon/thuc-don"))
    mon = {m["id"]: m for n in ds for m in n["mon"]}
    assert mon[BIA]["gia"] == 18000 and mon[GA]["gia"] == 180000
    assert mon[5]["trangThai"] == "Tạm ngưng"                                       # hết mực lúc 20:31, vẫn hiện để phục vụ biết
    assert "giaVon" not in str(ds)
    ok(may.post(CHU_QUAN, "/thuc-don/mon/2/ngung-kinh-doanh", {"lyDo": "x"}))
    assert 2 not in {m["id"] for n in ok(may.get(NAM, "/goi-mon/thuc-don")) for m in n["mon"]}


@pytest.mark.parametrize("sl", [1, 2, 40, 80])
def test_goi_mon_so_luong_tu_bien_toi_giua(may, sl):
    """Tồn bia sổ sách 87: gọi tới 80 vẫn đủ. Giữ tồn đúng bằng số đã gọi (QT-KH-06)."""
    o = mo_ban(may)
    d = goi_mon(may, o, {BIA: sl})[BIA]
    r = _dong(may, "dong_order", d)
    assert (r["so_luong_goi"], r["gia_luc_goi"], r["trang_thai"], r["nguon"], r["nguoi_goi_id"]) == (sl, 18000, "Chờ làm", r["nguon"], 7)
    assert mot_gt(may, "SELECT strftime('%s', han_ra_mon) - strftime('%s', thoi_diem_goi) FROM dong_order WHERE id = ?", (d,)) == 180   # 3 phút chuẩn
    assert mot_gt(may, "SELECT luong_dang_giu FROM nguyen_lieu WHERE id = 1") == sl


@pytest.mark.parametrize("n", [0, 1, 199, 200, 201])
def test_ghi_chu_mon_o_bien_200(may, n):
    """Ghi chú món tối đa 200 ký tự, thống nhất với trang QR."""
    o = mo_ban(may)
    r = may.post(NAM, f"/order/{o}/gui-mon", {"dong": [{"monId": BIA, "soLuong": 1, "ghiChu": "a" * n}]})
    if n > 200:
        loi(r, 422)
        assert mot_gt(may, "SELECT count(*) FROM dong_order WHERE don_goi_mon_id = ?", (o,)) == 0
    else:
        ok(r)
        assert (mot_gt(may, "SELECT ghi_chu FROM dong_order WHERE don_goi_mon_id = ?", (o,)) or "") == "a" * n


def test_tu_choi_huy_mon(may):
    """Từ chối: dòng giữ nguyên, không ghi hao hụt, còn tính tiền (18, F1.2.3)."""
    o = mo_ban(may)
    d = goi_mon(may, o, {GA: 1})[GA]
    ok(may.post(MAY_BEP, f"/bep/dong/{d}/bat-dau"))
    ok(may.post(NAM, f"/order/dong/{d}/de-nghi-huy", {"soLuong": 1, "lyDo": "Khách đổi ý"}), 201)
    h = mot_gt(may, "SELECT max(id) FROM huy_mon")
    assert [x["id"] for x in _ds(ok(may.get(QLC_B, "/huy-mon/cho-duyet")))] == [h]
    loi(may.post(QLC_B, f"/huy-mon/{h}/tu-choi", {"lyDo": " "}), 422)
    ok(may.post(QLC_B, f"/huy-mon/{h}/tu-choi", {"lyDo": "Món đã xong"}))
    r = _dong(may, "huy_mon", h)
    assert (r["trang_thai"], r["nguoi_duyet_id"], r["ly_do_tu_choi"]) == ("Từ chối", 2, "Món đã xong")
    assert _dong(may, "dong_order", d)["so_luong_huy"] == 0
    loi(may.post(QLC_B, f"/huy-mon/{h}/tu-choi", {"lyDo": "x"}), 409)
    loi(may.post(QLC_B, f"/huy-mon/{h}/duyet"), 409)
    assert lap_hd(may, o)["tongPhaiTra"] == 180000


@pytest.mark.parametrize("muc,token,cap", [(1, QLC_B, "Quản lý ca"), (20, QLC_B, "Quản lý ca"), (21, CHU_QUAN, "Chủ quán"), (100, CHU_QUAN, "Chủ quán")])
def test_tu_choi_de_nghi_giam_gia(may, muc, token, cap):
    """QT-HD-02: tới 20% quản lý ca quyết, trên 20% chủ quán. Từ chối thì hóa đơn giữ nguyên giá, có lý do."""
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    g = ok(may.post(TN_TT, f"/order/{o}/de-nghi-giam-gia", {"loaiGiam": "%", "mucGiam": muc, "nhomLyDo": "Phục vụ chậm", "lyDoChiTiet": "Ra trễ"}), 201)["id"]
    assert _dong(may, "de_nghi_giam_gia", g)["cap_duyet"] == cap
    if cap == "Chủ quán":
        loi(may.post(QLC_B, f"/giam-gia/{g}/tu-choi", {"lyDo": "x"}), (403, 409))
    loi(may.post(token, f"/giam-gia/{g}/tu-choi", {"lyDo": "  "}), 422)
    ok(may.post(token, f"/giam-gia/{g}/tu-choi", {"lyDo": "Không đủ căn cứ"}))
    r = _dong(may, "de_nghi_giam_gia", g)
    assert (r["trang_thai"], r["ly_do_tu_choi"], r["nguoi_duyet_id"]) == ("Từ chối", "Không đủ căn cứ", 1 if token == CHU_QUAN else 2)
    loi(may.post(token, f"/giam-gia/{g}/duyet"), 409)
    assert lap_hd(may, o)["tongPhaiTra"] == 180000


def _ds(r):
    return r["duLieu"] if isinstance(r, dict) else r


def test_bep_bar_tu_bat_dau_toi_phuc_vu(may):
    o = mo_ban(may)
    d = goi_mon(may, o, {BIA: 3})[BIA]
    loi(may.post(NAM, f"/order/dong/{d}/da-phuc-vu"), 409)                            # chưa ra món
    ok(may.post(MAY_BAR, f"/bep/dong/{d}/bat-dau"))
    ok(may.post(MAY_BAR, f"/bep/dong/{d}/xong"))
    ok(may.post(NAM, f"/order/dong/{d}/da-phuc-vu"))
    r = _dong(may, "dong_order", d)
    assert (r["trang_thai"], r["nguoi_phuc_vu_id"]) == ("Đã phục vụ", 7) and r["thoi_diem_phuc_vu"]
    # trả lại chai chưa mở: 1 rồi 2 là vừa hết, thêm 1 nữa thì vượt
    ok(may.post(NAM, f"/order/dong/{d}/tra-lai", {"soLuong": 1}))
    ok(may.post(NAM, f"/order/dong/{d}/tra-lai", {"soLuong": 2}))
    loi(may.post(NAM, f"/order/dong/{d}/tra-lai", {"soLuong": 1}), (409, 422))
    assert _dong(may, "dong_order", d)["so_luong_tra_lai"] == 3
    assert mot_gt(may, "SELECT luong_dang_giu FROM nguyen_lieu WHERE id = 1") == 0


# =============================================================================================== chốt ca, danh mục
def test_phuong_thuc_thanh_toan(may):
    ds = ok(may.get(TN_TT, "/phuong-thuc-tt"))
    assert [p["ma"] for p in ds] == ["TM", "CK", "THE", "VI"] and [p["batBuocMaGd"] for p in ds][:3] == [False, True, True]
    ok(may.patch(CHU_QUAN, "/quan-tri/phuong-thuc-tt/4", {"dangDung": False}))
    assert "VI" not in [p["ma"] for p in ok(may.get(TN_TT, "/phuong-thuc-tt")) if p["dangDung"]]


def test_xem_phieu_chot_ca(may):
    """Số liệu mẫu 04: tổng ngày 19.200.000 tiền mặt, 26.950.000 chuyển khoản, 2.500.000 thẻ; ca B thiếu 20.000."""
    ds = ok(may.get(QLC_B, "/chot-ca", params={"ngayKd": "2026-11-14"}))
    ds = _ds(ds)
    thu = {}
    for c in ds:
        for d in c["dong"]:
            thu[d["ma"]] = thu.get(d["ma"], 0) + d["thuHoaDon"] - d["hoanTien"]       # doanh thu đã trừ hoàn tiền
    assert (thu["TM"], thu["CK"], thu["THE"]) == (19200000, 26950000, 2500000)
    ca_b = next(c for c in ds if c["thuNgan"]["id"] == 6)
    assert ca_b["chenhLech"] == -20000 and ca_b["lyDoChenhLech"]
    assert ok(may.get(QLC_B, f"/chot-ca/{ca_b['id']}")) == ca_b
    assert _ds(ok(may.get(QLC_B, "/chot-ca", params={"ngayKd": "2026-11-20"}))) == []


@pytest.mark.parametrize("dau", [0, 1000, 2000000])
def test_chot_ca_tien_dau_ca_o_bien(may, dau):
    may.dat_gio("2026-11-15 17:00:00")
    may.vao_ca("2026-11-15")
    h = ban_da_tra(may, "B05", {BIA: 10})
    r = ok(_chot(may, 0, None, dau=dau), 201)
    tm = next(d for d in r["dong"] if d["ma"] == "TM")
    assert tm["soHeThong"] == dau + h["tongPhaiTra"] and r["chenhLech"] == 0 and r["trangThai"] == "Chờ nhận"
    assert _dem  # số hệ thống lấy từ xem-truoc


KM = {"ma": "KM-T1", "ten": "Bia giờ vàng", "loaiGiam": "%", "mucGiam": 10, "hoaDonToiThieu": 0, "phamVi": "Theo món", "gioTu": "19:00", "gioDen": "21:00",
      "thuApDung": "7", "hieuLucTu": "2026-11-14 00:00:00", "hieuLucDen": "2026-11-30 23:59:59", "monIds": [BIA]}


@pytest.mark.parametrize("muc", [0.5, 1, 50, 99, 100])
def test_chuong_trinh_phan_tram_o_bien(may, muc):
    """Thứ Bảy 14/11 (thuApDung 7), 20:00: 10 bia 180.000 × mức, làm tròn 1.000."""
    c = ok(may.post(CHU_QUAN, "/chuong-trinh-giam-gia", {**KM, "mucGiam": muc}), 201)["id"]
    r = _dong(may, "chuong_trinh_giam_gia", c)
    assert (r["ma"], r["muc_giam"], r["pham_vi"], r["thu_ap_dung"], r["dang_dung"]) == ("KM-T1", muc, "Theo món", "7", 1)
    assert [x["mon_id"] for x in may.sql("SELECT mon_id FROM ctgg_mon WHERE chuong_trinh_giam_gia_id = ?", (c,))] == [BIA]
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    assert lap_hd(may, o)["tongPhaiTra"] == 180000 - round(180000 * muc / 100 / 1000) * 1000


@pytest.mark.parametrize("tran,giam", [(1000, 1000), (89000, 89000), (90000, 90000), (91000, 90000)])
def test_tran_giam_toi_da(may, tran, giam):
    ok(may.post(CHU_QUAN, "/chuong-trinh-giam-gia", {**KM, "mucGiam": 50, "giamToiDa": tran}), 201)
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    assert lap_hd(may, o)["tongPhaiTra"] == 180000 - giam


@pytest.mark.parametrize("nguong,co", [(179000, True), (180000, True), (181000, False)])
def test_hoa_don_toi_thieu_o_bien(may, nguong, co):
    ok(may.post(CHU_QUAN, "/chuong-trinh-giam-gia", {**KM, "hoaDonToiThieu": nguong}), 201)
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    assert lap_hd(may, o)["tongPhaiTra"] == (162000 if co else 180000)


def test_sua_chuong_trinh(may):
    c = ok(may.post(CHU_QUAN, "/chuong-trinh-giam-gia", KM), 201)["id"]
    loi(may.post(CHU_QUAN, "/chuong-trinh-giam-gia", KM), 409, "TRUNG_LAP")
    ok(may.patch(CHU_QUAN, f"/chuong-trinh-giam-gia/{c}", {"mucGiam": 20, "ten": "Bia đêm"}))
    r = next(x for x in ok(may.get(CHU_QUAN, "/chuong-trinh-giam-gia")) if x["id"] == c)
    assert (r["mucGiam"], r["ten"], r["monIds"], r["gioTu"]) == (20, "Bia đêm", [BIA], "19:00")
    ok(may.patch(CHU_QUAN, f"/chuong-trinh-giam-gia/{c}", {"dangDung": False}))
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    assert lap_hd(may, o)["tongPhaiTra"] == 180000
    # 19.5: chương trình đã áp vào hóa đơn không đổi phạm vi
    loi(may.patch(CHU_QUAN, "/chuong-trinh-giam-gia/1", {"phamVi": "Toàn hóa đơn"}), 409)


def test_phu_thu_them_sua_va_ngay_le(may):
    p = ok(may.post(CHU_QUAN, "/phu-thu", {"ma": "PT09", "ten": "Lễ lớn", "loai": "Ngày lễ", "cachTinh": "%", "giaTri": 15}), 201)
    pid = p["id"] if "id" in p else mot_gt(may, "SELECT id FROM phu_thu WHERE ma = 'PT09'")
    assert (_dong(may, "phu_thu", pid)["gia_tri"], _dong(may, "phu_thu", pid)["loai"]) == (15, "Ngày lễ")
    loi(may.post(CHU_QUAN, "/phu-thu", {"ma": "PT09", "ten": "x", "loai": "Ngày lễ", "cachTinh": "%", "giaTri": 1}), 409, "TRUNG_LAP")
    ok(may.put(CHU_QUAN, "/ngay-le", {"ngay": "2026-11-14", "ten": "Hội làng", "phuThuId": pid}))
    ds = ok(may.get(CHU_QUAN, "/phu-thu"))
    assert {"ngay": "2026-11-14", "ten": "Hội làng", "phuThuId": pid} in ds["ngayLe"]
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    assert lap_hd(may, o)["tongPhaiTra"] == 207000                                   # 180.000 + 15%
    ok(may.delete(CHU_QUAN, "/ngay-le/2026-11-14"))
    assert mot_gt(may, "SELECT count(*) FROM ngay_le WHERE ngay = '2026-11-14'") == 0
    assert lap_hd(may, o)["tongPhaiTra"] == 180000
    loi(may.delete(CHU_QUAN, "/ngay-le/2026-11-14"), 404)


@pytest.mark.parametrize("gt,tong", [(0, 180000), (1, 182000), (50, 270000), (100, 360000)])
def test_phu_thu_ngay_le_phan_tram_o_bien(may, gt, tong):
    """1% của 180.000 là 1.800, làm tròn 1.000 thành 2.000."""
    ok(may.patch(CHU_QUAN, "/phu-thu/2", {"giaTri": gt}))
    ok(may.put(CHU_QUAN, "/ngay-le", {"ngay": "2026-11-14", "ten": "Lễ thử", "phuThuId": 2}))
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 10})
    assert lap_hd(may, o)["tongPhaiTra"] == tong


@pytest.mark.parametrize("than,ma", [({"phuThuId": 1}, (409, 422)), ({"phuThuId": 999}, (404, 409, 422)), ({"ngay": "2026-09-02"}, 409)],
                         ids=["phu-thu-phong-rieng", "phu-thu-khong-co", "ngay-da-co-khong-ghi-de"])
def test_ngay_le_sai(may, than, ma):
    truoc = chup(may, "ngay_le")
    loi(may.put(CHU_QUAN, "/ngay-le", {"ngay": "2027-04-30", "ten": "x", "phuThuId": 2, **than}), ma)
    khong_doi(may, truoc)


# =============================================================================================== khách
def _tk(may, sdt=SDT_MAU):
    return ok(may.client.post("/api/app-khach/dang-nhap", json={"sdt": sdt, "matKhau": mat_khau_mau()}))["token"]


def test_vi_voucher_cua_khach(may):
    d = ok(may.client.get("/api/app-khach/voucher", headers=hd(_tk(may))))
    assert [v["id"] for v in d["voucher"]] == [1] and d["voucher"][0]["trangThai"] == "Còn hiệu lực"
    assert [m["ma"] for m in d["doiDiem"]] == ["MV01"] and d["doiDiem"][0]["soDiemDoi"] == 100
    moi = khach_moi(may, "0911222444")
    assert ok(may.client.get("/api/app-khach/voucher", headers=hd(moi["token"])))["voucher"] == []


def test_khu_vuc_va_goi_decor_cho_khach(may):
    d = ok(may.client.get("/api/app-khach/khu-vuc"))
    assert [k["id"] for k in d["khuVuc"]] == [1, 2, 3] and [g["gia"] for g in d["goiDecor"]] == [300000, 800000, 1500000]
    ok(may.patch(CHU_QUAN, "/decor/goi/3", {"dangDung": False}))
    assert [g["id"] for g in ok(may.client.get("/api/app-khach/khu-vuc"))["goiDecor"]] == [1, 2]


def test_khoa_mo_khoa_khach(may):
    t = _tk(may)
    loi(may.post(CHU_QUAN, "/khach-hang/1/khoa", {"lyDo": " "}), 422)
    loi(may.post(CHU_QUAN, "/khach-hang/1/mo-khoa"), 409)                            # đang hoạt động
    ok(may.post(CHU_QUAN, "/khach-hang/1/khoa", {"lyDo": "Gian lận"}))
    r = _dong(may, "tai_khoan_khach", 1)
    assert (r["trang_thai"], r["ly_do_khoa"], r["nguoi_khoa_id"], r["diem_hien_co"]) == ("Đã khóa", "Gian lận", 1, 63)
    loi(may.client.get("/api/app-khach/toi", headers=hd(t)), 401)
    loi(may.post(CHU_QUAN, "/khach-hang/1/khoa", {"lyDo": "x"}), 409)
    ok(may.post(CHU_QUAN, "/khach-hang/1/mo-khoa"))
    assert _dong(may, "tai_khoan_khach", 1)["trang_thai"] == "Hoạt động"
    assert ok(may.client.get("/api/app-khach/toi", headers=hd(_tk(may))))["diemHienCo"] == 63


def test_hang_thanh_vien(may):
    ds = ok(may.get(CHU_QUAN, "/hang-thanh-vien"))
    assert [(h["ten"], h["laKhachQuen"]) for h in ds] == [("Thành viên", False), ("Bạc", True), ("Vàng", True)]      # khách quen từ Bạc


def test_dot_phat_lap_sua_xem(may):
    d = ok(may.post(CHU_QUAN, "/dot-phat", {"mauVoucherId": 5, "dkHangTuId": 1, "hanDung": "2026-12-31", "loiNhan": "Mời quay lại"}), 201)["id"]
    ok(may.patch(CHU_QUAN, f"/dot-phat/{d}", {"hanDung": "2027-01-15", "loiNhan": "Chúc mừng năm mới"}))
    r = _dong(may, "dot_phat_voucher", d)
    assert (r["han_dung"], r["loi_nhan"], r["trang_thai"], r["mau_voucher_id"]) == ("2027-01-15", "Chúc mừng năm mới", "Nháp", 5)
    ds = {x["id"]: x for x in ok(may.get(CHU_QUAN, "/dot-phat"))}
    assert set(ds) == {1, d} and ds[d]["trangThai"] == "Nháp" and ds[1]["soKhachNhan"] == 1
    loi(may.patch(CHU_QUAN, "/dot-phat/1", {"loiNhan": "x"}), 409)                    # đã phát


@pytest.mark.parametrize("sk", [1, 2, 30, 59, 60])
def test_dat_ban_online_so_khach_trong_bien(may, sk):
    r = ok(may.client.post("/api/app-khach/dat-ban", json={"gioHen": "2026-11-16 19:00:00", "soKhach": sk, "loaiBan": "Thường",
                                                           "tenKhach": "Khách Web", "sdtKhach": "0909123123"}), 201)
    d = may.sql("SELECT * FROM dat_ban ORDER BY id DESC LIMIT 1")[0]
    assert (d["so_khach"], d["kenh"], d["trang_thai"], d["ban_id"]) == (sk, "Web", "Chờ xác nhận", None) and r


@pytest.mark.parametrize("sl", [1, 2, 25, 49, 50])
def test_qr_so_luong_trong_bien(may, sl):
    o = mo_ban(may)
    ma = mot_gt(may, "SELECT ma_qr FROM ban WHERE ma = 'B05'")
    ok(may.client.post(f"/api/app-khach/ban/{ma}/goi-mon", json={"dong": [{"monId": BIA, "soLuong": sl}]}))
    r = may.sql("SELECT * FROM dong_order WHERE don_goi_mon_id = ?", (o,))
    assert [(x["so_luong_goi"], x["trang_thai"], x["nguon"]) for x in r] == [(sl, "Chờ xác nhận", "QR")]
    loi(may.post(TN_TT, f"/order/{o}/hoa-don"), 409)                                  # còn dòng QR chờ xác nhận
    ok(may.post(NAM, f"/order/dong/{r[0]['id']}/xac-nhan-qr"))
    assert _dong(may, "dong_order", r[0]["id"])["trang_thai"] == "Chờ làm"
    assert ok(tra(may, lap_hd(may, o)))["tongPhaiTra"] == sl * 18000


# =============================================================================================== việc tự động
def test_lich_su_chay_viec_tu_dong(may):
    u = "/he-thong/viec-tu-dong/khach_hang.het_han"
    assert ok(may.get(CHU_QUAN, f"{u}/lan-chay")) == []
    ok(may.post(CHU_QUAN, f"{u}/chay", {"ky": "2026-11-14"}))
    ds = ok(may.get(CHU_QUAN, f"{u}/lan-chay"))
    assert len(ds) == 1 and ds[0]["ky"] == "2026-11-14" and ds[0]["trangThai"] == "Xong"
    loi(may.post(CHU_QUAN, f"{u}/chay", {"ky": "2026-11-14"}), 409)                   # đã chạy kỳ này
    ok(may.post(CHU_QUAN, f"{u}/chay", {"ky": "2026-11-14", "chayLai": True}))
    loi(may.get(TN_BAN, f"{u}/lan-chay"), 403)
