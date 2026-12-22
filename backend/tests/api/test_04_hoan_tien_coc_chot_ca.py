"""P0 – Hoàn tiền, cọc decor, chốt ca.

Căn cứ: QT-HD-05, 07, 09, 11; QT-BG-11; QT-BC-01, 04; QT-KQ-03; thiết kế backend 19.2–19.4.
Các ca cần chốt ca chạy ngày 15/11 vì dữ liệu mẫu đã có phiếu chốt của ngày 14/11.
"""
from __future__ import annotations

import pytest

from tests.api.tien_ich import (BIA, CHU_QUAN, GA, LAU, MAY_BAR, NAM, QLC_B, SDT_MAU, TN_BAN, TN_TT, ban_da_tra, chup, goi_mon, khong_doi,
                                lap_hd, loi, mo_ban, mot_gt, ok, qr_khach, tra)

HOAN = ("phieu_hoan_tien", "dong_hoan", "giao_dich_kho", "nguyen_lieu", "giao_dich_diem", "tai_khoan_khach")


@pytest.fixture
def ngay15(may):
    may.dat_gio("2026-11-15 17:00:00")
    may.vao_ca("2026-11-15")
    return may


def _hoan(may, h, dong, pt=1, ly_do="Tính nhầm", token=TN_TT, **kw):
    return may.post(token, f"/hoa-don/{h['id']}/hoan-tien", {"phuongThucTtId": pt, "lyDo": ly_do, "dong": dong, **kw})


def _d(h, i=0, sl=1, **kw):
    return {"dongHoaDonId": h["dong"][i]["id"], "soLuong": sl, **kw}


# =============================================================================================== hoàn tiền
@pytest.mark.parametrize("sua", [{"soLuong": 11}, {"soLuong": 0}, {"soLuong": -1}, {"soLuong": 1.5}, {"soTien": 180001}, {"soTien": 0}, {"soTien": -1000},
                                 {"soTien": 10 ** 15}, {"dongHoaDonId": 999999}],
                         ids=["11/10", "0", "am", "le", "tien-vuot-hoa-don", "tien-0", "tien-am", "tien-cuc-lon", "dong-khong-co"])
def test_lap_phieu_hoan_sai(ngay15, sua):
    h = ban_da_tra(ngay15)                                  # 10 bia, 180.000
    truoc = chup(ngay15, *HOAN)
    loi(_hoan(ngay15, h, [{**_d(h), **sua}]), (404, 409, 422))
    khong_doi(ngay15, truoc)


def test_tien_hoan_mot_dong_khong_vuot_phan_khach_da_tra_cua_dong(ngay15):
    """Hoàn 1 chai bia 18.000 nhưng thu ngân gõ 170.000: vượt phần khách đã trả cho món đó (thất thoát)."""
    h = ban_da_tra(ngay15)
    loi(_hoan(ngay15, h, [_d(h, 0, 1, soTien=170000)]), (409, 422))


@pytest.mark.parametrize("than", [{"lyDo": ""}, {"lyDo": "   "}, {"dong": []}, {"phuongThucTtId": 999}, {"phuongThucTtId": None}],
                         ids=["ly-do-rong", "ly-do-trang", "khong-dong", "pt-khong-co", "pt-null"])
def test_phieu_hoan_thieu_du_lieu(ngay15, than):
    h = ban_da_tra(ngay15)
    truoc = chup(ngay15, *HOAN)
    loi(ngay15.post(TN_TT, f"/hoa-don/{h['id']}/hoan-tien", {"phuongThucTtId": 1, "lyDo": "x", "dong": [_d(h)], **than}), 422)
    khong_doi(ngay15, truoc)


def test_hoan_cong_don_khong_vuot_so_da_mua(ngay15):
    """Hoàn 6 rồi 5 trên 10 chai; phiếu bị từ chối thì trả lại phần được hoàn."""
    h = ban_da_tra(ngay15)
    a = ok(_hoan(ngay15, h, [_d(h, 0, 6)]), 201)
    loi(_hoan(ngay15, h, [_d(h, 0, 5)]), 409)
    ok(ngay15.post(QLC_B, f"/hoan-tien/{a['id']}/duyet"))
    loi(_hoan(ngay15, h, [_d(h, 0, 5)]), 409)
    b = ok(_hoan(ngay15, h, [_d(h, 0, 4)]), 201)
    ok(ngay15.post(QLC_B, f"/hoan-tien/{b['id']}/tu-choi", {"lyDo": "Khách đổi ý"}))
    c = ok(_hoan(ngay15, h, [_d(h, 0, 4)]), 201)
    ok(ngay15.post(QLC_B, f"/hoan-tien/{c['id']}/duyet"))
    tong = mot_gt(ngay15, "SELECT sum(so_tien_hoan) FROM phieu_hoan_tien WHERE hoa_don_id = ? AND trang_thai = 'Đã duyệt'", (h["id"],))
    assert tong == h["tongCong"]


def test_mot_phieu_lap_trung_dong_khong_vuot_so_luong(ngay15):
    h = ban_da_tra(ngay15)
    truoc = chup(ngay15, *HOAN)
    loi(_hoan(ngay15, h, [_d(h, 0, 6), _d(h, 0, 6)]), (409, 422))
    khong_doi(ngay15, truoc)


def test_khong_hoan_hoa_don_tam_hoac_dong_cua_hoa_don_khac(ngay15):
    h = ban_da_tra(ngay15)
    o = mo_ban(ngay15, "B06")
    goi_mon(ngay15, o, {GA: 1})
    tam = lap_hd(ngay15, o)
    loi(_hoan(ngay15, tam, [_d(tam)]), 409)
    loi(_hoan(ngay15, h, [_d(tam)]), (404, 409, 422))
    loi(_hoan(ngay15, {"id": 999999}, [_d(h)]), 404)


def test_duyet_hoan_tien_ghi_dung_kho_va_khong_duyet_lai(ngay15):
    """Bia chưa phục vụ: hoàn nhập kho đúng một lần dù bấm duyệt hai lần."""
    h = ban_da_tra(ngay15)
    ton = mot_gt(ngay15, "SELECT ton_so_sach FROM nguyen_lieu WHERE id = 1")
    p = ok(_hoan(ngay15, h, [_d(h, 0, 3)]), 201)
    assert (p["soTienHoan"], p["trangThai"]) == (54000, "Chờ duyệt")
    assert mot_gt(ngay15, "SELECT ton_so_sach FROM nguyen_lieu WHERE id = 1") == ton         # chưa duyệt thì chưa đổi kho
    ok(ngay15.post(QLC_B, f"/hoan-tien/{p['id']}/duyet"))
    assert mot_gt(ngay15, "SELECT ton_so_sach FROM nguyen_lieu WHERE id = 1") == ton + 3
    truoc = chup(ngay15, *HOAN)
    loi(ngay15.post(QLC_B, f"/hoan-tien/{p['id']}/duyet"), 409)
    loi(ngay15.post(QLC_B, f"/hoan-tien/{p['id']}/tu-choi", {"lyDo": "x"}), 409)
    loi(ngay15.post(QLC_B, "/hoan-tien/999999/duyet"), 404)
    khong_doi(ngay15, truoc)


def test_mon_da_phuc_vu_khong_duoc_hoan_nhap_kho(may):
    """Bia đã ra bàn nhưng client gửi daPhucVu=false: kho không được tăng số không có thật."""
    o = mo_ban(may)
    d = goi_mon(may, o, {BIA: 4})
    ok(may.post(MAY_BAR, f"/bep/dong/{d[BIA]}/xong"))
    ok(may.post(NAM, f"/order/dong/{d[BIA]}/da-phuc-vu"))
    h = ok(tra(may, lap_hd(may, o)))
    r = _hoan(may, h, [_d(h, 0, 2, daPhucVu=False)])
    if r.status_code == 201:
        assert r.json()["dong"][0]["daPhucVu"] is True and r.json()["dong"][0]["hoanNhapKho"] is False
    else:
        loi(r, (409, 422))


def test_mon_ra_ban_sau_khi_lap_phieu_hoan_thi_khong_nhap_kho(may):
    """Hóa đơn tách: phần bia đã trả tiền có phiếu hoàn chờ duyệt, bia mới được mang ra. Duyệt phiếu không được cộng kho."""
    o = mo_ban(may)
    d = goi_mon(may, o, {BIA: 4, GA: 1})
    h1, _ = ok(may.post(TN_TT, f"/order/{o}/hoa-don", {"tach": [[{"dongOrderId": d[BIA], "soLuong": 4}], [{"dongOrderId": d[GA], "soLuong": 1}]]}), 201)
    h = ok(tra(may, h1))
    assert h["dong"][0]["daPhucVu"] is False
    p = ok(_hoan(may, h, [_d(h, 0, 2)], pt=2, maGiaoDich="F2"), 201)
    assert p["dong"][0]["hoanNhapKho"] is True
    ok(may.post(MAY_BAR, f"/bep/dong/{d[BIA]}/xong"))
    ok(may.post(NAM, f"/order/dong/{d[BIA]}/da-phuc-vu"))
    ton = mot_gt(may, "SELECT ton_so_sach FROM nguyen_lieu WHERE id = 1")
    x = ok(may.post(QLC_B, f"/hoan-tien/{p['id']}/duyet"))["dong"][0]
    assert (x["daPhucVu"], x["hoanNhapKho"]) == (True, False)
    assert mot_gt(may, "SELECT ton_so_sach FROM nguyen_lieu WHERE id = 1") == ton


def test_thu_ngan_ghi_da_phuc_vu_thi_khong_nhap_kho(ngay15):
    """Phục vụ quên bấm "Đã phục vụ": thu ngân ghi đã ra bàn thì theo thu ngân, kho không đổi."""
    h = ban_da_tra(ngay15)
    p = ok(_hoan(ngay15, h, [_d(h, 0, 2, daPhucVu=True)]), 201)
    ton = mot_gt(ngay15, "SELECT ton_so_sach FROM nguyen_lieu WHERE id = 1")
    ok(ngay15.post(QLC_B, f"/hoan-tien/{p['id']}/duyet"))
    assert mot_gt(ngay15, "SELECT ton_so_sach FROM nguyen_lieu WHERE id = 1") == ton


def test_tu_choi_hoan_tien_phai_co_ly_do(ngay15):
    """QT-HD-05: phiếu bị từ chối lưu lại lý do."""
    h = ban_da_tra(ngay15)
    p = ok(_hoan(ngay15, h, [_d(h)]), 201)
    loi(ngay15.post(QLC_B, f"/hoan-tien/{p['id']}/tu-choi"), 422)
    assert mot_gt(ngay15, "SELECT trang_thai FROM phieu_hoan_tien WHERE id = ?", (p["id"],)) == "Chờ duyệt"


def test_hoan_chuyen_khoan_can_ma_giao_dich_truoc_khi_duyet(ngay15):
    h = ban_da_tra(ngay15)
    p = ok(_hoan(ngay15, h, [_d(h)], pt=2), 201)
    for than in (None, {"maGiaoDich": ""}, {"maGiaoDich": "  "}):
        loi(ngay15.post(QLC_B, f"/hoan-tien/{p['id']}/duyet", than), (409, 422))
    ok(ngay15.post(QLC_B, f"/hoan-tien/{p['id']}/duyet", {"maGiaoDich": "FT-H"}))


def test_hoan_qua_ngay_kinh_doanh_do_chu_quan_duyet(ngay15):
    """QT-HD-05: hóa đơn ngày 14/11 hoàn ngày 15/11 thì quản lý ca không duyệt được."""
    h = ok(ngay15.get(TN_TT, "/hoa-don/1001"))
    p = ok(_hoan(ngay15, h, [_d(h)]), 201)
    assert p["capDuyet"] == "Chủ quán" and p["ngayKd"] == "2026-11-15"
    loi(ngay15.post(QLC_B, f"/hoan-tien/{p['id']}/duyet"), 403)
    truoc = chup(ngay15, "bao_cao_ngay")
    ok(ngay15.post(CHU_QUAN, f"/hoan-tien/{p['id']}/duyet"))
    khong_doi(ngay15, truoc)                                # QT-BC-04: báo cáo 14/11 đã chốt không đổi số
    assert mot_gt(ngay15, "SELECT count(*) FROM ghi_chu_bao_cao WHERE ngay_kd = '2026-11-14' AND so_chung_tu = ?", (p["soPhieu"],)) == 1


def test_hoan_tien_tru_diem_theo_so_hoan(ngay15):
    """QT-KQ-03: 180.000 tích 18 điểm; hoàn 90.000 trừ 9 điểm."""
    dau = mot_gt(ngay15, "SELECT diem_hien_co FROM tai_khoan_khach WHERE id = 1")
    h = ban_da_tra(ngay15, than={"sdt": SDT_MAU})
    assert h["diemCong"] == 18
    p = ok(_hoan(ngay15, h, [_d(h, 0, 5)]), 201)
    ok(ngay15.post(QLC_B, f"/hoan-tien/{p['id']}/duyet"))
    assert mot_gt(ngay15, "SELECT diem_hien_co FROM tai_khoan_khach WHERE id = 1") == dau + 18 - 9
    assert mot_gt(ngay15, "SELECT sum(so_diem) FROM giao_dich_diem WHERE tai_khoan_khach_id = 1") == dau + 9


def test_hoan_tien_sau_khi_khach_da_tieu_het_diem(ngay15):
    """QT-KQ-03: điểm không đủ thì về 0, phiếu hoàn vẫn duyệt được dù khách đổi điểm giữa lúc lập và lúc duyệt."""
    from tests.api.tien_ich import khach_moi
    k = khach_moi(ngay15, "0911000111")
    h = ban_da_tra(ngay15, mon={BIA: 60}, than={"sdt": "0911000111"})      # 1.080.000 → 108 điểm
    p = ok(_hoan(ngay15, h, [_d(h, 0, 60)]), 201)
    ok(ngay15.post(k["token"], "/app-khach/doi-diem/1"), 201)              # tiêu 100, còn 8
    r = ngay15.post(QLC_B, f"/hoan-tien/{p['id']}/duyet")
    assert ok(r)["diemTru"] == 8                                           # sổ điểm và phiếu cùng một số
    assert mot_gt(ngay15, "SELECT diem_hien_co FROM tai_khoan_khach WHERE id = ?", (k["taiKhoan"]["id"],)) == 0
    assert mot_gt(ngay15, "SELECT sum(diem_con_lai) FROM giao_dich_diem WHERE tai_khoan_khach_id = ? AND loai = 'Tích'", (k["taiKhoan"]["id"],)) == 0


def test_hoan_tien_khi_khach_khong_con_diem_nao(ngay15):
    """QT-KQ-03: tiêu hết đúng 100 điểm thì phiếu hoàn vẫn duyệt được và không ghi dòng trừ 0 điểm."""
    from tests.api.tien_ich import khach_moi
    k = khach_moi(ngay15, "0911000111")
    h = ban_da_tra(ngay15, mon={BIA: 55, 44: 1}, than={"sdt": "0911000111"})   # 1.002.000 → 100 điểm
    p = ok(_hoan(ngay15, h, [_d(h, 0, 55)]), 201)
    ok(ngay15.post(k["token"], "/app-khach/doi-diem/1"), 201)
    assert ok(ngay15.post(QLC_B, f"/hoan-tien/{p['id']}/duyet"))["diemTru"] == 0
    assert mot_gt(ngay15, "SELECT count(*) FROM giao_dich_diem WHERE phieu_hoan_tien_id = ?", (p["id"],)) == 0


def test_hoan_tien_khong_tra_lai_voucher(ngay15):
    """QT-KQ-06: hoàn tiền không trả lại voucher."""
    h = ban_da_tra(ngay15, mon={BIA: 20}, than={"maThanhVien": qr_khach(ngay15), "voucherId": 1})
    assert h["loaiUuDai"] == "Voucher" and h["tongPhaiTra"] == 310000
    p = ok(_hoan(ngay15, h, [_d(h, 0, 20)]), 201)
    assert p["soTienHoan"] == 310000
    ok(ngay15.post(QLC_B, f"/hoan-tien/{p['id']}/duyet"))
    assert mot_gt(ngay15, "SELECT trang_thai FROM voucher WHERE id = 1") == "Đã dùng"


# =============================================================================================== chốt ca (QT-HD-07)
def _dem(may, token=TN_TT, dau=2000000):
    return {d["ma"]: d["soHeThong"] for d in ok(may.get(token, "/chot-ca/xem-truoc", params={"tienDauCa": dau}))["dong"]}


def _chot(may, them=0, ly_do="Thối nhầm", token=TN_TT, dau=2000000):
    dem = _dem(may, token, dau)
    return may.post(token, "/chot-ca", {"tienDauCa": dau, "soThucTe": {**dem, "TM": dem["TM"] + them}, "lyDoChenhLech": ly_do})


@pytest.mark.parametrize("lech,bao", [(-50000, False), (50000, False), (-50001, True), (50001, True), (0, False)])
def test_nguong_bao_chu_quan_50000(ngay15, lech, bao):
    c = ok(_chot(ngay15, lech), 201)
    assert c["chenhLech"] == lech and c["daBaoChuQuan"] is bao
    n = mot_gt(ngay15, "SELECT count(*) FROM thong_bao WHERE nhan_vien_id = 1 AND bang_lien_quan = 'phieu_chot_ca' AND ban_ghi_lien_quan_id = ?", (c["id"],))
    assert (n > 0) is bao


@pytest.mark.parametrize("ly_do", [None, "", "   "])
def test_chenh_lech_phai_co_ly_do(ngay15, ly_do):
    truoc = chup(ngay15, "phieu_chot_ca", "dong_chot_ca")
    loi(_chot(ngay15, -1000, ly_do), (409, 422))
    khong_doi(ngay15, truoc)


def test_chot_ca_input_sai(ngay15):
    dem = _dem(ngay15)
    truoc = chup(ngay15, "phieu_chot_ca", "dong_chot_ca")
    truong_hop = {
        "tien-dau-am": {"tienDauCa": -1, "soThucTe": dem},
        "thieu-tien-mat": {"tienDauCa": 2000000, "soThucTe": {k: v for k, v in dem.items() if k != "TM"}},
        "phuong-thuc-la": {"tienDauCa": 2000000, "soThucTe": {**dem, "XYZ": 1000}, "lyDoChenhLech": "x"},
        "so-am": {"tienDauCa": 2000000, "soThucTe": {**dem, "TM": -5000}, "lyDoChenhLech": "x"},
        "thieu-so-thuc-te": {"tienDauCa": 2000000},
        "so-le": {"tienDauCa": 2000000, "soThucTe": {**dem, "TM": 1.5}, "lyDoChenhLech": "x"},
    }
    sai = {}
    for ten, than in truong_hop.items():
        r = ngay15.post(TN_TT, "/chot-ca", than)
        if r.status_code not in (409, 422):
            sai[ten] = (r.status_code, r.text[:200])
            break                                           # ca đã bị chốt sai, các trường hợp sau không còn ý nghĩa
    assert not sai
    khong_doi(ngay15, truoc)


def test_tien_mat_thuc_te_am_bi_chan(ngay15):
    """Đếm két không thể ra số âm."""
    dem = _dem(ngay15)
    loi(ngay15.post(TN_TT, "/chot-ca", {"tienDauCa": 2000000, "soThucTe": {**dem, "TM": -5000}, "lyDoChenhLech": "x"}), (409, 422))


def test_so_he_thong_cong_du_thu_hoan_coc(ngay15):
    """Tiền mặt hệ thống = đầu ca + thu hóa đơn + cọc tiền mặt − hoàn tiền mặt đã duyệt."""
    goc = _dem(ngay15)
    h = ban_da_tra(ngay15)                                                              # +180.000 TM
    p = ok(_hoan(ngay15, h, [_d(h, 0, 2)]), 201)
    assert _dem(ngay15)["TM"] == goc["TM"] + 180000                                    # chưa duyệt thì chưa trừ
    ok(ngay15.post(QLC_B, f"/hoan-tien/{p['id']}/duyet"))
    y = ok(ngay15.post(QLC_B, "/dat-phong", {"kenh": "Điện thoại", "tenKhach": "Chị Hương", "sdtKhach": "0988777666", "soKhach": 8,
                                             "gioHen": "2026-11-18 19:00:00", "banId": 29, "goiDecorId": 1}), 201)["yeuCauDecor"]
    ok(ngay15.post(TN_TT, f"/yeu-cau-decor/{y['id']}/thu-coc", {"phuongThucTtId": 1}), 201)
    ban_da_tra(ngay15, "B06", {BIA: 5}, None, [{"ma": "CK", "soTien": 90000, "maGiaoDich": "F1"}])
    sau = _dem(ngay15)
    assert sau["TM"] == goc["TM"] + 180000 - 36000 + 150000
    assert sau["CK"] == goc.get("CK", 0) + 90000


def test_chot_ca_hai_lan_va_thu_chi_sau_chot(ngay15):
    """Thiết kế 19.2: ca đã chốt thì không thu, chi được nữa."""
    h = ban_da_tra(ngay15)
    o = mo_ban(ngay15, "B06")
    goi_mon(ngay15, o, {BIA: 5})
    cho = ok(_hoan(ngay15, h, [_d(h, 0, 2)]), 201)                                     # phiếu hoàn tiền mặt lập trước khi chốt
    ok(_chot(ngay15), 201)
    tam = lap_hd(ngay15, o)
    truoc = chup(ngay15, "khoan_thanh_toan", "phieu_chot_ca", "dong_chot_ca", "phieu_thu_coc", "giao_dich_kho")
    loi(_chot(ngay15), 409)
    loi(tra(ngay15, tam), 409)
    loi(ngay15.post(QLC_B, f"/hoan-tien/{cho['id']}/duyet"), 409)
    r = _hoan(ngay15, h, [_d(h, 0, 1)])                                                # lập phiếu xin hoàn thì được, chi tiền thì không
    if r.status_code == 201:
        loi(ngay15.post(QLC_B, f"/hoan-tien/{r.json()['id']}/duyet"), 409)
    khong_doi(ngay15, truoc)
    assert mot_gt(ngay15, "SELECT count(*) FROM phieu_hoan_tien WHERE hoa_don_id = ? AND trang_thai = 'Đã duyệt'", (h["id"],)) == 0


def test_hoan_chuyen_khoan_sau_khi_chot_ca(ngay15):
    """QT-HD-07 và thiết kế F1.5.6 chỉ cấm hoàn bằng tiền mặt của ca đã chốt. Dù cho hoàn chuyển khoản, phiếu chốt không được đổi số."""
    h = ban_da_tra(ngay15, khoan=[{"ma": "CK", "soTien": 180000, "maGiaoDich": "F1"}])
    ok(_chot(ngay15), 201)
    truoc = chup(ngay15, "phieu_chot_ca", "dong_chot_ca")
    r = _hoan(ngay15, h, [_d(h, 0, 2)], pt=2, maGiaoDich="F2")
    if r.status_code == 201:
        r = ngay15.post(QLC_B, f"/hoan-tien/{r.json()['id']}/duyet")
    assert r.status_code in (200, 409), r.text[:300]
    khong_doi(ngay15, truoc)


def test_hoan_tien_sau_khi_chot_bao_cao_ngay(ngay15):
    """QT-BC-04: phát sinh sau khi chốt báo cáo phải có ghi chú tham chiếu; số đã chốt không đổi.

    Chấp nhận hai cách: chặn (409), hoặc cho hoàn và để lại ghi chú. Không được để khoản hoàn biến mất khỏi mọi báo cáo.
    """
    h = ban_da_tra(ngay15, khoan=[{"ma": "CK", "soTien": 180000, "maGiaoDich": "F1"}])
    ngay15.sql("INSERT INTO bao_cao_ngay (ngay_kd) SELECT '2026-11-15' WHERE NOT EXISTS (SELECT 1 FROM bao_cao_ngay WHERE ngay_kd = '2026-11-15')")
    ngay15.sql("UPDATE bao_cao_ngay SET trang_thai = 'Đã chốt', so_hoa_don = 1, luot_khach = 4, tam_tinh = 180000, giam_gia = 0, phu_thu = 0,"
               " phi_decor = 0, hoan_tien = 0, coc_bi_giu = 0, gia_tri_huy_mon = 0, gia_tri_huy_kho = 0, gia_tri_chenh_kiem_ke = 0,"
               " chenh_lech_chot_ca = 0, thoi_diem_chot = '2026-11-15 16:59:00', nguoi_chot_id = 2 WHERE ngay_kd = '2026-11-15'")
    assert mot_gt(ngay15, "SELECT trang_thai FROM bao_cao_ngay WHERE ngay_kd = '2026-11-15'") == "Đã chốt"
    truoc = chup(ngay15, "bao_cao_ngay")
    r = _hoan(ngay15, h, [_d(h, 0, 2)], pt=2, maGiaoDich="F2")
    p = r.json()
    if r.status_code == 201:
        r = ngay15.post(QLC_B, f"/hoan-tien/{p['id']}/duyet")
    khong_doi(ngay15, truoc)
    if r.status_code == 409:
        return
    ok(r)
    assert mot_gt(ngay15, "SELECT count(*) FROM ghi_chu_bao_cao WHERE so_chung_tu = ?", (p["soPhieu"],)) == 1, \
        "khoản hoàn 36.000 đã chi nhưng báo cáo ngày đã chốt vẫn ghi hoàn tiền 0 và không có ghi chú"


def test_phieu_hoan_lap_truoc_khi_chot_bao_cao(may):
    """QT-BC-04: phiếu lập ngày 14/11, báo cáo 14/11 chốt rồi mới duyệt. Không duyệt được vì số đã khóa; từ chối được, rồi lập phiếu
    mới ngày 15/11 cho đúng phần đó: chủ quán duyệt, báo cáo 14/11 giữ số và có ghi chú."""
    h = ban_da_tra(may, khoan=[{"ma": "CK", "soTien": 180000, "maGiaoDich": "F1"}])
    p = ok(_hoan(may, h, [_d(h, 0, 10)], pt=2, maGiaoDich="F2"), 201)
    may.dat_gio("2026-11-15 17:00:00")
    may.vao_ca("2026-11-15")
    assert mot_gt(may, "SELECT trang_thai FROM bao_cao_ngay WHERE ngay_kd = '2026-11-14'") == "Đã chốt"
    truoc = chup(may, "bao_cao_ngay", *HOAN)
    assert loi(may.post(QLC_B, f"/hoan-tien/{p['id']}/duyet"), 409)["quyTac"] == "QT-BC-04"
    khong_doi(may, truoc)
    ok(may.post(QLC_B, f"/hoan-tien/{p['id']}/tu-choi", {"lyDo": "Lập lại ngày 15/11"}))
    m = ok(_hoan(may, h, [_d(h, 0, 10)], pt=2, maGiaoDich="F3"), 201)
    assert (m["ngayKd"], m["capDuyet"], m["soTienHoan"]) == ("2026-11-15", "Chủ quán", 180000)
    truoc = chup(may, "bao_cao_ngay")
    ok(may.post(CHU_QUAN, f"/hoan-tien/{m['id']}/duyet"))
    khong_doi(may, truoc)
    assert mot_gt(may, "SELECT count(*) FROM ghi_chu_bao_cao WHERE ngay_kd = '2026-11-14' AND so_chung_tu = ?", (m["soPhieu"],)) == 1


def test_vong_doi_phieu_chot_ca(ngay15):
    c = ok(_chot(ngay15, -20000), 201)
    u = f"/chot-ca/{c['id']}"
    loi(ngay15.post(QLC_B, f"{u}/tra-lai"), 422)
    loi(ngay15.post(QLC_B, f"{u}/tra-lai", {"lyDo": " "}), 422)
    loi(ngay15.put(TN_TT, u, {"soThucTe": _so(c)}), 409)                              # chưa bị trả lại thì không sửa
    ok(ngay15.post(QLC_B, f"{u}/tra-lai", {"lyDo": "Đếm lại"}))
    loi(ngay15.post(QLC_B, f"{u}/nhan"), 409)
    loi(ngay15.put(TN_BAN, u, {"soThucTe": _so(c)}), (403, 409))                       # thu ngân khác không sửa phiếu của mình
    ok(ngay15.put(TN_TT, u, {"soThucTe": _so(c), "lyDoChenhLech": "Thối nhầm"}))
    ok(ngay15.post(QLC_B, f"{u}/nhan"))
    truoc = chup(ngay15, "phieu_chot_ca", "dong_chot_ca")
    loi(ngay15.post(QLC_B, f"{u}/nhan"), 409)
    loi(ngay15.post(QLC_B, f"{u}/tra-lai", {"lyDo": "x"}), 409)
    loi(ngay15.put(TN_TT, u, {"soThucTe": _so(c)}), 409)
    khong_doi(ngay15, truoc)
    loi(ngay15.get(QLC_B, "/chot-ca/999999"), 404)
    loi(ngay15.post(QLC_B, "/chot-ca/999999/nhan"), 404)


def _so(c):
    return {d["ma"]: d["soThucTe"] for d in c["dong"]}


# =============================================================================================== cọc decor (QT-BG-11, QT-HD-09, QT-HD-11)
def _dat_phong(may, gio="2026-11-18 19:00:00", goi=1, **kw):
    return ok(may.post(QLC_B, "/dat-phong", {"kenh": "Điện thoại", "tenKhach": "Chị Hương", "sdtKhach": "0988777666", "soKhach": 8,
                                             "gioHen": gio, "banId": 29, "goiDecorId": goi, **kw}), 201)


def _thu_coc(may, d, pt=1, gd=None):
    return may.post(TN_TT, f"/yeu-cau-decor/{d['yeuCauDecor']['id']}/thu-coc", {"phuongThucTtId": pt, **({"maGiaoDich": gd} if gd else {})})


def _phieu_coc(may):
    return may.sql("SELECT * FROM phieu_thu_coc ORDER BY id DESC LIMIT 1")[0]


def test_thu_coc_hai_lan_va_input_sai(may):
    d = _dat_phong(may)
    loi(_thu_coc(may, d, 2), (409, 422))                    # chuyển khoản thiếu mã giao dịch
    loi(_thu_coc(may, d, 999), (404, 409, 422))
    ok(_thu_coc(may, d), 201)
    truoc = chup(may, "phieu_thu_coc", "yeu_cau_decor")
    loi(_thu_coc(may, d), 409)
    khong_doi(may, truoc)
    assert _phieu_coc(may)["so_tien"] == 150000             # 50% của 300.000
    loi(may.post(TN_TT, "/yeu-cau-decor/999999/thu-coc", {"phuongThucTtId": 1}), 404)


def test_khong_thu_coc_khi_qua_han_hoac_da_huy_hoac_con_cho_duyet(may):
    d = _dat_phong(may)
    may.dat_gio("2026-11-15 20:00:30")                      # hạn cọc 24 giờ
    may.vao_ca("2026-11-15")
    loi(_thu_coc(may, d), 409)
    may.dat_gio("2026-11-14 20:10:00")
    ok(may.post(QLC_B, f"/dat-ban/{d['id']}/huy", {"lyDo": "Khách bận"}))
    loi(_thu_coc(may, d), 409)
    d2 = _dat_phong(may, phuKien=[{"tenNgoaiBangGia": "Pháo giấy", "soLuong": 1}])
    loi(_thu_coc(may, d2), 409)
    assert mot_gt(may, "SELECT count(*) FROM phieu_thu_coc WHERE id > 2") == 0


@pytest.mark.parametrize("gio_huy,duoc_hoan", [("2026-11-17 18:59:00", True), ("2026-11-17 19:01:00", False)], ids=["24h01", "23h59"])
def test_moc_24_gio_hoan_coc(may, gio_huy, duoc_hoan):
    d = _dat_phong(may)
    ok(_thu_coc(may, d), 201)
    may.dat_gio(gio_huy)
    r = may.post(CHU_QUAN, f"/dat-ban/{d['id']}/huy", {"lyDo": "Khách bận", "benHuy": "Khách"})
    if r.status_code == 403:                                # chủ quán không có quyền xếp bàn: ghi thẳng lịch cho quản lý ca B
        may.sql("INSERT INTO lich_ca_tuan (tuan_bat_dau, nguoi_lap_id, thoi_diem_lap) VALUES ('2026-11-16', 2, '2026-11-14 20:00:00')")
        may.sql("INSERT INTO phan_ca (nhan_vien_id, ngay, ca_lam_viec_id, vi_tri_id) SELECT 2, '2026-11-17', 2, vi_tri_id FROM nhan_vien WHERE id = 2")
        may.vao_ca("2026-11-17")
        r = may.post(QLC_B, f"/dat-ban/{d['id']}/huy", {"lyDo": "Khách bận", "benHuy": "Khách"})
    ok(r)
    assert _phieu_coc(may)["trang_thai"] == ("Đang giữ" if duoc_hoan else "Đã chuyển doanh thu")


def test_hoan_coc_dung_trinh_tu(may):
    """Chưa hủy thì không hoàn; hoàn đúng phương thức đã cọc; chưa duyệt không chi; không duyệt, chi hai lần."""
    d = _dat_phong(may)
    ok(_thu_coc(may, d, 2, "FT-COC"), 201)
    t = _phieu_coc(may)["id"]
    lap = f"/phieu-thu-coc/{t}/hoan-coc"
    loi(may.post(TN_TT, lap, {"phuongThucTtId": 2}), 409)
    ok(may.post(QLC_B, f"/dat-ban/{d['id']}/huy", {"lyDo": "Khách bận"}))
    loi(may.post(TN_TT, lap, {"phuongThucTtId": 1}), (409, 422))
    h = ok(may.post(TN_TT, lap, {"phuongThucTtId": 2}), 201)["id"]
    loi(may.post(TN_TT, f"/hoan-coc/{h}/chi", {"maGiaoDich": "F"}), 409)
    loi(may.post(TN_TT, f"/hoan-coc/{h}/duyet"), 403)
    ok(may.post(QLC_B, f"/hoan-coc/{h}/duyet"))
    loi(may.post(QLC_B, f"/hoan-coc/{h}/duyet"), 409)
    loi(may.post(QLC_B, f"/hoan-coc/{h}/chi", {"maGiaoDich": "F"}), 403)
    loi(may.post(TN_TT, f"/hoan-coc/{h}/chi"), (409, 422))
    ok(may.post(TN_TT, f"/hoan-coc/{h}/chi", {"maGiaoDich": "FT-H"}))
    truoc = chup(may, "phieu_hoan_coc", "phieu_thu_coc")
    loi(may.post(TN_TT, f"/hoan-coc/{h}/chi", {"maGiaoDich": "FT-H2"}), 409)
    loi(may.post(TN_TT, lap, {"phuongThucTtId": 2}), 409)
    khong_doi(may, truoc)
    assert _phieu_coc(may)["trang_thai"] == "Đã hoàn"
    loi(may.post(QLC_B, "/hoan-coc/999999/duyet"), 404)
    loi(may.post(QLC_B, f"/hoan-coc/{h}/xoa"), (404, 422))


def test_tu_choi_hoan_coc_phai_co_ly_do(may):
    """QT-HD-11: quản lý ca từ chối thì phiếu trả về thu ngân kèm lý do."""
    d = _dat_phong(may)
    ok(_thu_coc(may, d), 201)
    ok(may.post(QLC_B, f"/dat-ban/{d['id']}/huy", {"lyDo": "Khách bận"}))
    h = ok(may.post(TN_TT, f"/phieu-thu-coc/{_phieu_coc(may)['id']}/hoan-coc", {"phuongThucTtId": 1}), 201)["id"]
    for than in (None, {}, {"lyDo": None}, {"lyDo": "   "}):
        loi(may.post(QLC_B, f"/hoan-coc/{h}/tu-choi", than), (409, 422))
    assert mot_gt(may, "SELECT trang_thai FROM phieu_hoan_coc WHERE id = ?", (h,)) == "Chờ duyệt"


def test_duyet_gia_phu_kien_sau_khi_da_huy_dat_phong(may):
    """Đặt phòng đã hủy: duyệt phụ kiện không được làm phí và cọc của yêu cầu đã hủy thay đổi."""
    d = _dat_phong(may, phuKien=[{"tenNgoaiBangGia": "Pháo giấy", "soLuong": 2}])
    pk = ok(may.get(CHU_QUAN, "/decor/phu-kien-cho-duyet"))[0]["id"]
    ok(may.post(QLC_B, f"/dat-ban/{d['id']}/huy", {"lyDo": "Khách bận"}))
    truoc = chup(may, "yeu_cau_decor", "yc_decor_phu_kien")
    loi(may.post(CHU_QUAN, f"/decor/phu-kien-cho-duyet/{pk}/duyet", {"gia": 25000}), (404, 409))
    loi(may.post(CHU_QUAN, f"/decor/phu-kien-cho-duyet/{pk}/tu-choi", {"lyDo": "x"}), (404, 409))
    khong_doi(may, truoc)


@pytest.mark.parametrize("gia", [-1, None, "abc", 10 ** 30])
def test_gia_phu_kien_sai(may, gia):
    _dat_phong(may, phuKien=[{"tenNgoaiBangGia": "Pháo giấy", "soLuong": 2}])
    pk = ok(may.get(CHU_QUAN, "/decor/phu-kien-cho-duyet"))[0]["id"]
    loi(may.post(CHU_QUAN, f"/decor/phu-kien-cho-duyet/{pk}/duyet", {"gia": gia}), (409, 422))


def test_phu_kien_duyet_hai_lan(may):
    _dat_phong(may, phuKien=[{"tenNgoaiBangGia": "Pháo giấy", "soLuong": 2}])
    pk = ok(may.get(CHU_QUAN, "/decor/phu-kien-cho-duyet"))[0]["id"]
    ok(may.post(CHU_QUAN, f"/decor/phu-kien-cho-duyet/{pk}/duyet", {"gia": 25000}))
    truoc = chup(may, "yeu_cau_decor", "yc_decor_phu_kien")
    loi(may.post(CHU_QUAN, f"/decor/phu-kien-cho-duyet/{pk}/duyet", {"gia": 99000}), 409)
    loi(may.post(CHU_QUAN, f"/decor/phu-kien-cho-duyet/{pk}/tu-choi", {"lyDo": "x"}), 409)
    khong_doi(may, truoc)
