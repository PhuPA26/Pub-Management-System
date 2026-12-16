from tests.conftest import CHU_QUAN


def test_dong_ho_dong_bang(may):
    r = may.get(None, "/he-thong/dong-ho").json()
    assert r["ngayKd"] == "2026-11-14" and r["gioGiaLap"] and r["bayGio"].startswith("2026-11-14 20:0")
    # view trong CSDL cũng theo giờ giả lập (S1)
    lo = may.sql("SELECT so_ngay_con_lai FROM v_lo_hang_con_han WHERE ma_lo = 'COC-261020'")
    assert lo[0]["so_ngay_con_lai"] == 21


def test_chua_dang_nhap(may):
    r = may.get(None, "/he-thong/viec-tu-dong")
    assert r.status_code == 401 and r.json()["ma"] == "CHUA_DANG_NHAP"


def test_khong_du_quyen(may):
    r = may.get("nv007", "/he-thong/viec-tu-dong")
    assert r.status_code == 403 and "message" in r.json()


def test_thong_bao_rong(may):
    r = may.get(CHU_QUAN, "/thong-bao")
    assert r.status_code == 200 and r.json()["tongSo"] == 0
