"""P1, P2 – Nhân viên (hồ sơ, lịch, đổi ca, chấm công, đóng quán), thực đơn, quản trị.

Căn cứ: QT-NV-01…10, QT-TD-01…07, NFR-01…03, thiết kế backend 8, 10, 16.
"""
from __future__ import annotations

import pytest

from tests.api.tien_ich import (BEP_TRUONG, CHU_QUAN, MAY_CHAM_CONG, NAM, PHUC_VU, QLC_B, chup, dang_nhap, dong_thoi, hd, khong_doi, loi, mot_gt, ok,
                                pin_mau)

LONG, MAI, NV7 = "nv009", "nv010", "nv007"
HS = {"hoTen": "Đinh Thu Hà", "viTriId": 4, "hinhThuc": "Bán thời gian", "ngayVaoLam": "2026-11-14", "sdt": "0912999888", "soCccd": "001203004789",
      "ngaySinh": "2003-05-01"}


# =============================================================================================== hồ sơ
@pytest.mark.parametrize("sua", [{"hoTen": ""}, {"hoTen": "   "}, {"viTriId": 999}, {"hinhThuc": "Thời vụ"}, {"ngayVaoLam": "2026-02-30"}, {"sdt": "123"},
                                 {"soCccd": "12345678901"}, {"soCccd": "00120300478a"}, {"ngaySinh": "2030-01-01"}, {"ngaySinh": "2020-01-01"}],
                         ids=["ten-rong", "ten-trang", "vi-tri-khong-co", "hinh-thuc-la", "ngay-khong-co", "sdt-sai", "cccd-11-so", "cccd-chu",
                              "sinh-tuong-lai", "6-tuoi"])
def test_ho_so_input_sai(may, sua):
    truoc = chup(may, "nhan_vien")
    loi(may.post(CHU_QUAN, "/nhan-vien/ho-so", {**HS, **sua}), (404, 409, 422))
    khong_doi(may, truoc)


def test_ho_so_trung_cccd_va_sdt(may):
    ok(may.post(CHU_QUAN, "/nhan-vien/ho-so", HS), 201)
    truoc = chup(may, "nhan_vien")
    loi(may.post(CHU_QUAN, "/nhan-vien/ho-so", {**HS, "hoTen": "Người khác", "sdt": "0912999777"}), 409, "TRUNG_LAP")
    loi(may.patch(CHU_QUAN, "/nhan-vien/ho-so/8", {"soCccd": HS["soCccd"]}), 409, "TRUNG_LAP")
    khong_doi(may, truoc)
    loi(may.patch(CHU_QUAN, "/nhan-vien/ho-so/999", {"diaChi": "x"}), 404)
    loi(may.patch(CHU_QUAN, "/nhan-vien/ho-so/8", {"ngayNghiViec": "2000-01-01"}), (409, 422))      # nghỉ trước ngày vào làm


# =============================================================================================== lịch ca, điều chuyển
def _lich(may, tuan="2026-11-16"):
    return ok(may.post(QLC_B, "/nhan-vien/lich-ca", {"tuanBatDau": tuan}), 201)["id"]


@pytest.mark.parametrize("tuan", ["2026-11-17", "2026-11-09", "abc"], ids=["thu-ba", "da-co", "khong-phai-ngay"])
def test_lap_lich_sai_tuan(may, tuan):
    truoc = chup(may, "lich_ca_tuan")
    loi(may.post(QLC_B, "/nhan-vien/lich-ca", {"tuanBatDau": tuan}), (409, 422))
    khong_doi(may, truoc)


@pytest.mark.parametrize("sua", [{"nhanVienId": 999}, {"ngay": "2026-11-30"}, {"caLamViecId": 99}, {"khuVucId": 99}, {"viTriId": 99},
                                 {"vaiThuNgan": "Thanh toán"}],
                         ids=["nv-khong-co", "ngoai-tuan", "ca-khong-co", "khu-khong-co", "vi-tri-khong-co", "vai-thu-ngan-cho-phuc-vu"])
def test_phan_ca_sai(may, sua):
    lid = _lich(may)
    truoc = chup(may, "phan_ca")
    loi(may.put(QLC_B, f"/nhan-vien/lich-ca/{lid}/phan-ca", {"thayDoi": [{"nhanVienId": 7, "ngay": "2026-11-16", "caLamViecId": 2, "khuVucId": 1, **sua}]}),
        (404, 409, 422))
    khong_doi(may, truoc)


def test_quan_ly_ca_khong_tu_duyet_lich(may):
    """QT-NV-01: chủ quán duyệt lịch."""
    lid = _lich(may)
    loi(may.post(QLC_B, f"/nhan-vien/lich-ca/{lid}/duyet"), 403)
    loi(may.post(CHU_QUAN, f"/nhan-vien/lich-ca/{lid}/tra-lai", {"lyDo": "x"}), 409)       # chưa trình
    loi(may.post(CHU_QUAN, "/nhan-vien/lich-ca/999/duyet"), 404)


def test_dieu_chuyen_sai(may):
    truoc = chup(may, "phan_ca", "dieu_chuyen_trong_ca")
    for than, ma in (({"phanCaId": 999, "khuVucMoiId": 2, "lyDo": "x"}, (404, 409, 422)), ({"phanCaId": 8, "lyDo": "x"}, (409, 422)),
                     ({"phanCaId": 8, "khuVucMoiId": 2, "lyDo": ""}, 422), ({"phanCaId": 8, "khuVucMoiId": 1, "lyDo": "x"}, (409, 422)),
                     ({"phanCaId": 22, "khuVucMoiId": 2, "lyDo": "x"}, (409, 422)), ({"phanCaId": 8, "khuVucMoiId": 99, "lyDo": "x"}, (404, 409, 422))):
        loi(may.post(QLC_B, "/nhan-vien/dieu-chuyen", than), ma)
    khong_doi(may, truoc)


@pytest.mark.parametrize("vai", ["Phụ trách bàn", "Cả hai"])
def test_dieu_chuyen_trung_nguoi_phu_trach_ban(may, vai):
    """QT-BG-01: mỗi ca một người phụ trách bàn; câu báo phải nói ai đang giữ vai."""
    truoc = chup(may, "phan_ca", "dieu_chuyen_trong_ca")
    pc = may.sql("SELECT id FROM phan_ca WHERE nhan_vien_id = 6 AND ngay = '2026-11-14'")[0]["id"]
    r = loi(may.post(QLC_B, "/nhan-vien/dieu-chuyen", {"phanCaId": pc, "vaiMoi": vai, "lyDo": "x"}), 409, "VI_PHAM_QUY_TAC")
    assert r["quyTac"] == "QT-BG-01" and "Đặng Thu Hằng phụ trách bàn" in r["message"]
    khong_doi(may, truoc)

def test_dieu_chuyen_doi_quyen_ngay(may):
    """QT-NV-06: đổi khu vực của Nam sang khu khác thì Nam hết quyền gọi món cho bàn B05."""
    from tests.api.tien_ich import BIA, goi_mon, mo_ban
    o = mo_ban(may)
    goi_mon(may, o, {BIA: 1})
    ok(may.post(QLC_B, "/nhan-vien/dieu-chuyen", {"phanCaId": 8, "khuVucMoiId": 2, "lyDo": "Sân đông khách"}))
    loi(may.post(NAM, f"/order/{o}/gui-mon", {"dong": [{"monId": BIA, "soLuong": 1}]}), 403)


# =============================================================================================== đổi ca
def _doi(may, token=NV7, **kw):
    return may.post(token, "/nhan-vien/doi-ca", {"phanCaXinId": 22, "nguoiNhanId": 9, "lyDo": "Việc gia đình", **kw})


@pytest.mark.parametrize("sua", [{"lyDo": ""}, {"lyDo": "  "}, {"nguoiNhanId": 7}, {"nguoiNhanId": 10}, {"nguoiNhanId": 5}, {"nguoiNhanId": 999}, {"phanCaXinId": 999},
                                 {"phanCaXinId": 20}, {"phanCaXinId": 8}],
                         ids=["ly-do-rong", "ly-do-trang", "doi-voi-minh", "nguoi-trung-ca", "khac-vi-tri", "nguoi-khong-co", "ca-khong-co", "ca-cua-nguoi-khac",
                              "ca-da-bat-dau"])
def test_xin_doi_ca_sai(may, sua):
    truoc = chup(may, "phieu_doi_ca", "phan_ca")
    loi(_doi(may, **sua), (403, 404, 409, 422))
    khong_doi(may, truoc)


def test_doi_ca_sai_thu_tu(may):
    """QT-NV-02: người nhận đồng ý trước rồi quản lý ca mới duyệt."""
    p = ok(_doi(may), 201)["id"]
    u = f"/nhan-vien/doi-ca/{p}"
    loi(may.post(QLC_B, f"{u}/duyet"), 409)
    loi(may.post(NV7, f"{u}/dong-y"), 403)
    loi(may.post(NV7, f"{u}/duyet"), 403)
    loi(_doi(may), 409)                                     # một ca một phiếu đang chờ
    ok(may.post(LONG, f"{u}/dong-y"))
    loi(may.post(LONG, f"{u}/dong-y"), 409)
    ok(may.post(QLC_B, f"{u}/duyet"))
    truoc = chup(may, "phieu_doi_ca", "phan_ca")
    loi(may.post(QLC_B, f"{u}/duyet"), 409)
    loi(may.post(QLC_B, f"{u}/tu-choi", {"lyDo": "x"}), 409)
    loi(may.post(NV7, f"{u}/rut-lai"), 409)
    khong_doi(may, truoc)
    loi(may.post(QLC_B, "/nhan-vien/doi-ca/999/duyet"), 404)


def test_dong_thoi_duyet_doi_ca(may):
    p = ok(_doi(may), 201)["id"]
    ok(may.post(LONG, f"/nhan-vien/doi-ca/{p}/dong-y"))
    rs = dong_thoi(*[lambda: may.post(QLC_B, f"/nhan-vien/doi-ca/{p}/duyet")] * 6)
    assert [r.status_code for r in rs].count(200) == 1 and all(r.status_code in (200, 409, 503) for r in rs), [r.status_code for r in rs]
    assert mot_gt(may, "SELECT count(*) FROM phan_ca WHERE nhan_vien_id = 9 AND ngay = '2026-11-15' AND trang_thai = 'Hiệu lực'") == 1


# =============================================================================================== chấm công
def _cc(may, kieu, ten=MAI, pin=None):
    return may.post(MAY_CHAM_CONG, "/nhan-vien/cham-cong", {"tenDangNhap": ten, "maPin": pin or pin_mau(), "kieu": kieu})


def test_cham_cong_sai_thu_tu(may):
    may.dat_gio("2026-11-15 16:00:00")
    loi(_cc(may, "ra"), 409)                                # chưa vào
    loi(_cc(may, "vao", pin="000000"), 401)
    loi(_cc(may, "vao", ten="khong-co"), 401)
    ok(_cc(may, "vao"))
    loi(_cc(may, "vao"), 409)
    may.dat_gio("2026-11-15 23:00:00")
    ok(_cc(may, "ra"))
    truoc = chup(may, "cham_cong")
    loi(_cc(may, "ra"), 409)
    khong_doi(may, truoc)


@pytest.mark.parametrize("gio,muon", [("15:59:00", 0), ("16:00:00", 0), ("16:10:00", 0), ("16:11:00", 11), ("16:30:00", 30)])
def test_di_muon_o_bien(may, gio, muon):
    """QT-NV-03: vào sau giờ bắt đầu quá 10 phút mới ghi Đi muộn."""
    may.dat_gio(f"2026-11-15 {gio}")
    assert ok(_cc(may, "vao"))["diMuonPhut"] == muon


def test_khong_co_ca_thi_khong_cham(may):
    may.dat_gio("2026-11-15 16:00:00")
    loi(_cc(may, "vao", ten="nv009"), 409)                  # Long không có ca B ngày 15/11


@pytest.mark.parametrize("than", [{"lyDo": "x"}, {"gioVao": "2026-11-14 16:00:00", "lyDo": ""}, {"gioVao": "2026-11-14 19:00:00", "gioRa": "2026-11-14 18:00:00", "lyDo": "x"},
                                  {"gioVao": "2026-10-01 16:00:00", "lyDo": "x"}, {"gioRa": "2026-11-14 23:00:00", "lyDo": "x"}],
                         ids=["khong-gio", "ly-do-rong", "ra-truoc-vao", "thang-truoc", "tuong-lai"])
def test_bo_sung_cong_sai(may, than):
    truoc = chup(may, "cham_cong")
    loi(may.post(QLC_B, "/nhan-vien/cham-cong/8/bo-sung", than), (409, 422))
    khong_doi(may, truoc)
    loi(may.post(QLC_B, "/nhan-vien/cham-cong/99999/bo-sung", {"gioVao": "2026-11-14 16:00:00", "lyDo": "x"}), 404)


def test_lam_them_khong_vuot_so_phut_thuc(may):
    """QT-NV-03: Nam ở lại 14 phút; xác nhận 600 phút là khống công."""
    truoc = mot_gt(may, "SELECT gio_cong_phut FROM cham_cong WHERE phan_ca_id = 8")
    loi(may.post(QLC_B, "/nhan-vien/cham-cong/8/lam-them", {"xacNhan": True, "soPhut": 600}), (409, 422))
    assert mot_gt(may, "SELECT gio_cong_phut FROM cham_cong WHERE phan_ca_id = 8") == truoc


@pytest.mark.parametrize("thang", ["2026-13", "11-2026", "", "0000-00"])
def test_thang_khong_hop_le(may_chung, thang):
    loi(may_chung.get(CHU_QUAN, "/nhan-vien/bang-cong", params={"thang": thang}), 422)
    loi(may_chung.get(NV7, "/nhan-vien/cua-toi/cham-cong", params={"thang": thang}), 422)


def test_dang_ky_ca_sai(may):
    u = "/nhan-vien/dang-ky-ca/cua-toi"
    truoc = chup(may, "phieu_dang_ky_ca", "dong_dang_ky_ca")
    for dong in ([{"ngay": "2026-12-23", "caLamViecId": 2}], [{"ngay": "2026-11-23", "caLamViecId": 99}],
                 [{"ngay": "2026-11-23", "caLamViecId": 2}] * 2):
        loi(may.put(NV7, u, {"tuanBatDau": "2026-11-23", "dong": dong}), (404, 409, 422))
    loi(may.put(NV7, u, {"tuanBatDau": "2026-11-24", "dong": []}), (409, 422))
    loi(may.put(NV7, u, {"tuanBatDau": "2026-11-02", "dong": [{"ngay": "2026-11-02", "caLamViecId": 2}]}), (409, 422))      # tuần đã qua
    khong_doi(may, truoc)


# =============================================================================================== thực đơn
MON = {"ma": "M900", "ten": "Món thử", "nhomMonId": 1, "donViBan": "đĩa", "noiCheBien": "Bếp", "thoiGianChuanPhut": 10}


@pytest.mark.parametrize("sua", [{"ma": ""}, {"ten": " "}, {"nhomMonId": 999}, {"noiCheBien": "Sân"}, {"thoiGianChuanPhut": 0}, {"thoiGianChuanPhut": -1},
                                 {"gia": 1000}, {"ma": "M021"}],
                         ids=["ma-rong", "ten-trang", "nhom-khong-co", "tram-la", "0-phut", "am", "tu-dat-gia", "trung-ma"])
def test_mon_input_sai(may, sua):
    truoc = chup(may, "mon")
    loi(may.post(CHU_QUAN, "/thuc-don/mon", {**MON, **sua}), (404, 409, 422))
    khong_doi(may, truoc)


def test_mon_moi_chua_gia_chua_dinh_muc_khong_goi_duoc(may):
    """QT-TD-01: món chưa có giá và định mức hiệu lực thì không bán."""
    from tests.api.tien_ich import mo_ban
    m = ok(may.post(CHU_QUAN, "/thuc-don/mon", MON), 201)
    r = may.post(NAM, f"/order/{mo_ban(may)}/gui-mon", {"dong": [{"monId": m["id"], "soLuong": 1}]})
    assert r.status_code in (404, 409, 422) or not r.json()["daGui"], r.text[:300]


@pytest.mark.parametrize("thu_tu", [[{"id": 999, "thuTu": 1}], [{"id": 1, "thuTu": 2}, {"id": 1, "thuTu": 3}], [{"id": 1, "thuTu": -5}], [{"id": 1, "thuTu": 2}]],
                         ids=["nhom-khong-co", "trung-nhom", "am", "trung-vi-tri"])
def test_doi_thu_tu_nhom_sai(may, thu_tu):
    truoc = chup(may, "nhom_mon")
    loi(may.put(CHU_QUAN, "/thuc-don/nhom-mon/thu-tu", {"thuTu": thu_tu}), (404, 409, 422))
    khong_doi(may, truoc)


@pytest.mark.parametrize("gia", [0, -1000, 999, 165500, 1.5, 10 ** 30], ids=["0", "am", "999", "khong-tron-nghin", "le", "tran-so"])
def test_gia_sai(may, gia):
    truoc = chup(may, "phieu_ban_hanh_gia")
    loi(may.post(CHU_QUAN, "/thuc-don/phieu-ban-hanh-gia", {"hieuLucTu": "2026-11-20 06:00:00", "dong": [{"monId": 5, "gia": gia}]}), (409, 422))
    khong_doi(may, truoc)


def test_phieu_gia_trung_va_ban_hanh_hai_lan(may):
    than = {"hieuLucTu": "2026-11-20 06:00:00", "dong": [{"monId": 5, "gia": 160000}]}
    loi(may.post(CHU_QUAN, "/thuc-don/phieu-ban-hanh-gia", {**than, "dong": than["dong"] * 2}), (409, 422))
    loi(may.post(CHU_QUAN, "/thuc-don/phieu-ban-hanh-gia", {**than, "dong": []}), (409, 422))
    loi(may.post(CHU_QUAN, "/thuc-don/phieu-ban-hanh-gia", {**than, "dong": [{"monId": 999, "gia": 1000}]}), (404, 409, 422))
    p = ok(may.post(CHU_QUAN, "/thuc-don/phieu-ban-hanh-gia", than), 201)["id"]
    loi(may.post(CHU_QUAN, "/thuc-don/phieu-ban-hanh-gia", than), 409)              # trùng mốc hiệu lực
    ok(may.post(CHU_QUAN, f"/thuc-don/phieu-ban-hanh-gia/{p}/ban-hanh", {"lyDo": "Giá nhập tăng"}))
    truoc = chup(may, "phieu_ban_hanh_gia")
    loi(may.post(CHU_QUAN, f"/thuc-don/phieu-ban-hanh-gia/{p}/ban-hanh", {"lyDo": "x"}), 409)
    loi(may.put(CHU_QUAN, f"/thuc-don/phieu-ban-hanh-gia/{p}", than), 409)
    khong_doi(may, truoc)


def test_gia_doi_khong_anh_huong_order_da_goi(may):
    """QT-TD-02: dòng order giữ giá lúc gọi, bán qua mốc 06:00 không áp dụng ở đây nên thử bằng mốc trong đêm."""
    from tests.api.tien_ich import GA, goi_mon, lap_hd, mo_ban
    p = ok(may.post(CHU_QUAN, "/thuc-don/phieu-ban-hanh-gia", {"hieuLucTu": "2026-11-14 21:00:00", "dong": [{"monId": GA, "gia": 200000}]}), 201)["id"]
    ok(may.post(CHU_QUAN, f"/thuc-don/phieu-ban-hanh-gia/{p}/ban-hanh", {"lyDo": "x"}))
    o = mo_ban(may)
    goi_mon(may, o, {GA: 1})
    may.dat_gio("2026-11-14 21:05:00")
    goi_mon(may, o, {GA: 1})
    assert lap_hd(may, o)["tamTinh"] == 180000 + 200000


@pytest.mark.parametrize("dong", [[{"nguyenLieuId": 3, "luongDung": 0}], [{"nguyenLieuId": 3, "luongDung": -1}], [{"nguyenLieuId": 999, "luongDung": 1}],
                                  [{"nguyenLieuId": 3, "luongDung": 0.1}, {"nguyenLieuId": 3, "luongDung": 0.2}], [{"nguyenLieuId": 3, "luongDung": 0.00001}]],
                         ids=["0", "am", "nl-khong-co", "trung", "lam-tron-ve-0"])
def test_dinh_muc_sai(may, dong):
    truoc = chup(may, "dinh_muc")
    loi(may.put(BEP_TRUONG, "/thuc-don/mon/7/dinh-muc/ban-moi", {"dong": dong}), (404, 409, 422))
    khong_doi(may, truoc)


def test_dinh_muc_sai_thu_tu(may):
    u = "/thuc-don/mon/7/dinh-muc/ban-moi"
    loi(may.post(CHU_QUAN, f"{u}/duyet"), (404, 409))
    loi(may.post(BEP_TRUONG, f"{u}/gui"), (404, 409))
    ok(may.put(BEP_TRUONG, u, {"dong": [{"nguyenLieuId": 3, "luongDung": 0.12}]}))
    loi(may.post(CHU_QUAN, f"{u}/duyet"), 409)              # chưa gửi
    ok(may.post(BEP_TRUONG, f"{u}/gui"))
    loi(may.put(BEP_TRUONG, u, {"dong": [{"nguyenLieuId": 3, "luongDung": 0.5}]}), 409)
    ok(may.post(CHU_QUAN, f"{u}/duyet"))
    truoc = chup(may, "dinh_muc")
    loi(may.post(CHU_QUAN, f"{u}/duyet"), (404, 409))
    khong_doi(may, truoc)


def test_mo_ban_lai_mon_het_ton(may):
    """QT-TD-05: món 5 tạm ngưng vì hết mực thì không mở bán lại bằng tay khi chưa nhập hàng."""
    may.dat_gio("2026-11-14 20:40:00")
    loi(may.post(QLC_B, "/thuc-don/mon/5/mo-ban-lai"), 409)
    loi(may.post(QLC_B, "/thuc-don/mon/2/mo-ban-lai"), 409)                          # đang bán
    loi(may.post(QLC_B, "/thuc-don/mon/999/tam-ngung", {"lyDo": "x"}), 404)


# =============================================================================================== quản trị
def _nv_moi(may):
    return ok(may.post(CHU_QUAN, "/nhan-vien/ho-so", HS), 201)["id"]


TK_SAI = [({"matKhauTam": "123"}, "mk-ngan"), ({"vaiTro": []}, "khong-vai-tro"), ({"vaiTro": ["ADMIN"]}, "vai-tro-la"), ({"maPinTam": "12"}, "pin-2-so"),
          ({"maPinTam": "abcd"}, "pin-chu"), ({"nhanVienId": 999}, "nv-khong-co"), ({"nhanVienId": 7}, "nv-da-co-tk"), ({"tenDangNhap": "nv007"}, "trung-ten"),
          ({"tenDangNhap": "NV007"}, "trung-ten-hoa")]


@pytest.mark.parametrize("sua", [s for s, _ in TK_SAI], ids=[t for _, t in TK_SAI])
def test_tao_tai_khoan_sai(may, sua):
    nv = _nv_moi(may)
    truoc = chup(may, "tai_khoan", "phan_quyen")
    loi(may.post(CHU_QUAN, "/quan-tri/tai-khoan", {"nhanVienId": nv, "matKhauTam": "batdau2026", "maPinTam": "2468", "vaiTro": ["PHUC_VU"], **sua}), (404, 409, 422))
    khong_doi(may, truoc)


def test_khong_mat_chu_quan_cuoi_cung(may):
    """Chủ quán duy nhất không tự gỡ vai trò, tự khóa hay nghỉ việc; nếu không thì hệ thống không còn ai quản trị."""
    truoc = chup(may, "tai_khoan", "phan_quyen")
    loi(may.put(CHU_QUAN, "/quan-tri/tai-khoan/1/vai-tro", {"vaiTro": ["PHUC_VU"]}), 409)
    loi(may.post(CHU_QUAN, "/quan-tri/tai-khoan/1/khoa", {}), 409)
    loi(may.patch(CHU_QUAN, "/nhan-vien/ho-so/1", {"ngayNghiViec": "2026-11-14"}), 409)
    khong_doi(may, truoc)


def test_khoa_tai_khoan_cat_token_ngay(may_that):
    """NFR-01, NFR-02: khóa tài khoản hoặc đổi vai trò thì token đang dùng mất hiệu lực, và đăng nhập lại không được."""
    cq, nam = dang_nhap(may_that, "nv001"), dang_nhap(may_that, "nv007")
    c = may_that.client
    cq, nam = ok(cq)["token"], ok(nam)["token"]
    assert c.get("/api/auth/toi", headers=hd(nam)).status_code == 200
    tk = mot_gt(may_that, "SELECT id FROM tai_khoan WHERE nhan_vien_id = 7")
    assert c.post(f"/api/quan-tri/tai-khoan/{tk}/khoa", headers=hd(cq), json={"lyDo": "x"}).status_code == 200
    loi(c.get("/api/auth/toi", headers=hd(nam)), 401)


def test_danh_sach_tai_khoan_khong_lo_ma_bam(may_chung):
    for u in ("/quan-tri/tai-khoan", "/quan-tri/tai-khoan/7"):
        r = may_chung.get(CHU_QUAN, u)
        ok(r)
        for tu in ("matKhau\"", "mat_khau", "pbkdf2", "maPinBam", "ma_pin"):
            assert tu not in r.text, (u, tu)


@pytest.mark.parametrize("ma,gt", [("PHUT_GIU_DAT_BAN", "-1"), ("PHUT_GIU_DAT_BAN", "abc"), ("PHUT_GIU_DAT_BAN", "1e3"), ("PHUT_GIU_DAT_BAN", " "),
                                   ("DON_VI_LAM_TRON", "0"), ("DON_VI_LAM_TRON", "-1000")])
def test_tham_so_sai(may, ma, gt):
    truoc = chup(may, "tham_so")
    loi(may.put(CHU_QUAN, f"/quan-tri/tham-so/{ma}", {"giaTri": gt}), (409, 422))
    khong_doi(may, truoc)


def test_tham_so_khong_co_va_nhieu_dong_mot_dong_sai(may):
    loi(may.put(CHU_QUAN, "/quan-tri/tham-so/KHONG_CO", {"giaTri": "1"}), 404)
    truoc = chup(may, "tham_so")
    loi(may.put(CHU_QUAN, "/quan-tri/tham-so", {"dong": [{"ma": "PHUT_GIU_DAT_BAN", "giaTri": "20"}, {"ma": "DON_VI_LAM_TRON", "giaTri": "x"}]}), (409, 422))
    khong_doi(may, truoc)                                   # đúng một dòng cũng không ghi


@pytest.mark.parametrize("than", [{"khuVucId": 999, "soCho": 4}, {"khuVucId": 1, "soCho": 0}, {"khuVucId": 1, "soCho": 4, "ma": "B05"}, {"khuVucId": 1, "soCho": 4, "ma": "b05"}],
                         ids=["khu-khong-co", "0-cho", "trung-ma", "trung-ma-chu-thuong"])
def test_them_ban_sai(may, than):
    truoc = chup(may, "ban")
    loi(may.post(CHU_QUAN, "/quan-tri/ban", than), (404, 409, 422))
    khong_doi(may, truoc)


def test_khong_ngung_dung_ban_dang_co_khach(may):
    from tests.api.tien_ich import mo_ban
    mo_ban(may)
    loi(may.patch(CHU_QUAN, "/quan-tri/ban/5", {"dangDung": False}), 409)
    loi(may.patch(CHU_QUAN, "/quan-tri/ban/5", {"khuVucId": 3}), 409)
    loi(may.patch(CHU_QUAN, "/quan-tri/khu-vuc/1", {"dangDung": False}), 409)
    loi(may.patch(CHU_QUAN, "/quan-tri/ban/999", {"soCho": 4}), 404)


def test_ban_ngung_dung_khong_xep_khach(may):
    ok(may.patch(CHU_QUAN, "/quan-tri/ban/5", {"dangDung": False}))
    from tests.api.tien_ich import TN_BAN
    loi(may.post(TN_BAN, "/ban/B05/xep", {"soKhach": 2}), (404, 409))
    loi(may.post(TN_BAN, "/ban/B06/xep", {"soKhach": 6, "ghep": ["B05"]}), (404, 409))


def test_ban_ngung_dung_khong_nhan_khach_chuyen_tach_dat_truoc(may):
    """F1.0.3: ngoài xếp và ghép, khách cũng không đến bàn ngừng dùng được qua chuyển, tách hay đặt trước."""
    from tests.api.tien_ich import BIA, TN_BAN, goi_mon, mo_ban
    dat = {"loai": "Đặt trước", "kenh": "Điện thoại", "tenKhach": "Anh Bình", "sdtKhach": "0911222333", "soKhach": 4, "gioHen": "2026-11-16 19:00:00"}
    phieu = ok(may.post(TN_BAN, "/dat-ban", {**dat, "banId": 6}), 201)["id"]
    d = goi_mon(may, mo_ban(may, "B07"), {BIA: 4})[BIA]
    ok(may.patch(CHU_QUAN, "/quan-tri/ban/5", {"dangDung": False}))
    truoc = chup(may, "ban", "don_goi_mon", "dong_order", "dat_ban")
    loi(may.post(TN_BAN, "/ban/B07/chuyen", {"banDich": "B05"}), 409)
    loi(may.post(TN_BAN, "/ban/B07/tach", {"banDich": "B05", "soKhach": 1, "dong": [{"dongOrderId": d, "soLuong": 1}]}), 409)
    loi(may.post(TN_BAN, "/dat-ban", {**dat, "banId": 5}), 409)
    loi(may.patch(TN_BAN, f"/dat-ban/{phieu}", {"banId": 5}), 409)
    khong_doi(may, truoc)


def test_ca_lam_viec_va_phuong_thuc_sai(may):
    truoc = chup(may, "ca_lam_viec", "phuong_thuc_tt")
    for than in ({"ma": "B", "ten": "x", "gioBatDau": "10:00", "gioKetThuc": "12:00"}, {"ma": "Z", "ten": "x", "gioBatDau": "25:00", "gioKetThuc": "12:00"},
                 {"ma": "Z", "ten": "x", "gioBatDau": "10:00", "gioKetThuc": "10:00"}):
        loi(may.post(CHU_QUAN, "/quan-tri/ca-lam-viec", than), (409, 422))
    loi(may.post(CHU_QUAN, "/quan-tri/phuong-thuc-tt", {"ma": "TM", "ten": "Tiền mặt 2"}), 409)
    loi(may.post(CHU_QUAN, "/quan-tri/phuong-thuc-tt", {}), (409, 422))
    loi(may.patch(CHU_QUAN, "/quan-tri/phuong-thuc-tt/0", {"dangDung": False}), 404)
    loi(may.patch(CHU_QUAN, "/quan-tri/phuong-thuc-tt/999", {"dangDung": False}), 404)
    khong_doi(may, truoc)


def test_phuc_vu_khong_leo_quyen_qua_quan_tri(may):
    """Nhân viên không tự cấp quyền, không đặt lại mật khẩu của chủ quán."""
    truoc = chup(may, "tai_khoan", "phan_quyen")
    loi(may.put(PHUC_VU, "/quan-tri/tai-khoan/7/vai-tro", {"vaiTro": ["CHU_QUAN"]}), 403)
    loi(may.post(QLC_B, "/quan-tri/tai-khoan/1/dat-lai", {"matKhauMoi": "matkhau2026"}), 403)
    khong_doi(may, truoc)
