"""Ma trận dữ liệu vào: từng trường của từng endpoint, từ biên tới trung tâm.

Mỗi ca lấy thân hợp lệ trong hop_le.THAN và chỉ đổi MỘT trường. Căn cứ:
  - thiết kế 4.5: thiếu trường, sai kiểu, sai miền giá trị trả 422 KHONG_HOP_LE, kèm `chiTiet[].truong` chỉ đúng ô sai;
  - yêu cầu bị từ chối thì CSDL không đổi;
  - không đầu vào nào được gây 500.
"""
from __future__ import annotations

import json

import pytest

from tests.api.hop_le import BO, KHACH, THAN, cac_truong, duong_dan, endpoint_co_than, sua, ten_truong, than_bat_buoc
from tests.api.tien_ich import NAM, QLC_B, SDT_MAU, chup, khong_doi, loi, mat_khau_mau

ID = [f"{m} {p}" for m, p, _, _ in THAN]


def _token(may, tk):
    if tk != KHACH:
        return tk
    r = may.client.post("/api/app-khach/dang-nhap", json={"sdt": SDT_MAU, "matKhau": mat_khau_mau()})
    return r.json()["token"]


def _gui(may, m, p, tk, than=None, **kw):
    """json.dumps để gửi được cả NaN, Infinity."""
    h = {"Content-Type": "application/json"}
    if tk:
        h["Authorization"] = f"Bearer {tk}"
    nd = kw.pop("content", None)
    if nd is None:
        nd = json.dumps(than, ensure_ascii=True)
    return may.client.request(m, "/api" + p, headers={**h, **kw.pop("headers", {})}, content=nd)


def _sai_kieu(g: dict) -> list:
    """Giá trị sai kiểu, hoặc ngay ngoài biên khuôn công bố, của một trường."""
    t = g.get("type")
    if "enum" in g or "const" in g:
        return ["", "Giá trị lạ", 1, []]
    if t == "integer":
        return ["abc", "", 1.5, [], {}]
    if t == "number":
        return ["abc", "", [], {}]
    if t == "boolean":
        return ["có", "", 2, []]
    if t == "string":
        return [1, True, [], {}]
    if t == "array":
        return ["abc", 1, {}]
    return ["abc", 1, []]


def _ngoai_bien(g: dict) -> list:
    ra = []
    if "minimum" in g:
        ra += [g["minimum"] - 1, -10 ** 9]
    if "exclusiveMinimum" in g:
        ra += [0 if g["exclusiveMinimum"] == 0 else g["exclusiveMinimum"], -1]
    if "maximum" in g:
        ra += [g["maximum"] + 1, 10 ** 9]
    if g.get("minLength"):
        ra += ["", "   ", "a" * (g["minLength"] - 1)]
    if "maxLength" in g:
        ra += ["a" * (g["maxLength"] + 1)]
    if g.get("minItems"):
        ra += [[]]
    return [int(x) if isinstance(x, float) and x.is_integer() else x for x in ra]


def test_bang_than_hop_le_phu_moi_endpoint():
    """Thêm endpoint mới thì phải khai báo thân hợp lệ, nếu không ma trận bên dưới bỏ sót nó."""
    co = {(m, p) for m, p, _, _ in THAN}
    assert endpoint_co_than() - co == set(), "endpoint chưa có trong hop_le.THAN"
    assert co - endpoint_co_than() == set(), "hop_le.THAN có endpoint không còn tồn tại"


def test_than_mau_dung_khuon():
    """Thân mẫu phải gồm đủ mọi trường công bố: thiếu trường nào thì ma trận không chạm tới trường đó."""
    thieu = []
    for m, p, _, than in THAN:
        for duong, _, _ in cac_truong(m, p):
            x = than
            try:
                for k in duong:
                    x = x[k]
            except (KeyError, IndexError, TypeError):
                thieu.append((m, p, ten_truong(duong)))
    # các trường chỉ có ở lần sửa phiếu đã lưu, hoặc loại trừ nhau với trường khác
    cho_phep = {"dong.0.id"}
    assert [t for t in thieu if t[2] not in cho_phep] == []


def _dung_canh(may, m, p, tk, than):
    """Bản ghi và người gọi đúng cảnh, cho endpoint mà bản ghi số 1 của dữ liệu mẫu không hợp: (đường dẫn, token, thân)."""
    from tests.api.test_08_nhan_vien_thuc_don_quan_tri import LONG, _doi
    from tests.api.test_12_luong_dung_ban_decor import _viec
    from tests.api.tien_ich import mo_ban, mot_gt, ok
    u = duong_dan(p)
    if p == "/quan-tri/tai-khoan-may/{id_}":
        u = duong_dan(p, id_=101)
    elif p == "/dat-ban/{id_}":
        u = duong_dan(p, id_=2)
    elif p == "/nhan-vien/cham-cong/{phan_ca_id}/bo-sung":
        u = duong_dan(p, phan_ca_id=9)
    elif p == "/tien-dau-ca/{phan_ca_id}/xac-nhan":       # ca chưa chốt của chính thu ngân đang gọi, quản lý ca đã giao tiền
        ok(may.put(QLC_B, "/tien-dau-ca/18", than))
        u = duong_dan(p, phan_ca_id=18)
    elif p == "/order/{order_id}/gui-mon":
        u = duong_dan(p, order_id=mo_ban(may))
    elif p == "/app-khach/toi":
        than = {"matKhau": mat_khau_mau()}
    elif p.startswith("/nhan-vien/doi-ca/{pid}"):
        u = duong_dan(p, pid=ok(_doi(may, gui=not p.endswith("/gui")), 201)["id"])
        tk = LONG if p.endswith(("dong-y", "tu-choi-nhan")) else tk
    elif p in ("/decor/hang-muc/{id_}", "/kho/phieu-xuat/{phieu_id}/dong"):
        _, _, v = _viec(may)
        ok(may.put(QLC_B, f"/decor/viec/{v}/phan-cong", {"nhanVienIds": [7]}))
        ok(may.post(NAM, f"/decor/viec/{v}/bat-dau"))
        if "hang-muc" in p:
            u = duong_dan(p, id_=mot_gt(may, "SELECT min(id) FROM hang_muc_decor WHERE viec_decor_id = ?", (v,)))
        else:
            px = mot_gt(may, "SELECT id FROM phieu_xuat WHERE viec_decor_id = ?", (v,))
            u = duong_dan(p, phieu_id=px)
            than = {"dong": [{**than["dong"][0], "id": mot_gt(may, "SELECT min(id) FROM dong_xuat WHERE phieu_xuat_id = ?", (px,))}]}
    return u, _token(may, tk), than


@pytest.mark.parametrize("m,p,tk,than", THAN, ids=ID)
def test_than_mau_qua_buoc_kiem_du_lieu(may, m, p, tk, than):
    """Thân mẫu phải thật sự hợp lệ: nếu bản thân nó đã 422 thì các ca đổi một trường bên dưới không chứng minh được gì."""
    u, tk, than = _dung_canh(may, m, p, tk, than)
    r = _gui(may, m, u, tk, than)
    assert r.status_code not in (400, 403, 422, 500), f"{r.status_code} {r.text[:300]}"


@pytest.mark.parametrize("m,p,tk,than", THAN, ids=ID)
def test_tung_truong_sai_bi_tu_choi(may_chung, m, p, tk, than):
    """Bỏ trường bắt buộc, null, sai kiểu, ngay ngoài biên: 422, chỉ đúng tên trường, CSDL không đổi."""
    tk = _token(may_chung, tk)
    truoc = chup(may_chung)
    sai = []
    for duong, g, bat_buoc in cac_truong(m, p):
        if duong == ("dong", 0, "id"):
            continue
        thu = [(v, "sai kiểu/ngoài biên") for v in _sai_kieu(g) + _ngoai_bien(g)]
        if duong[-1].startswith("matKhau"):
            thu = [x for x in thu if x[0] != "   "]            # khoảng trắng là ký tự mật khẩu bình thường
        if bat_buoc:
            thu += [(BO, "thiếu")] + ([] if g.get("_null") else [(None, "null")])
        for v, loai in thu:
            r = _gui(may_chung, m, duong_dan(p), tk, sua(than, duong, v))
            ten = ten_truong(duong)
            if r.status_code != 422 or r.json().get("ma") != "KHONG_HOP_LE":
                sai.append(f"{ten} {loai} = {'(bỏ)' if v is BO else repr(v)[:40]} → {r.status_code} {r.text[:90]}")
            elif not any(c["truong"].startswith(ten) for c in r.json().get("chiTiet", [])):
                sai.append(f"{ten} = {v!r}: 422 nhưng không chỉ ra trường sai: {r.text[:120]}")
    assert not sai, "\n".join(sai)
    khong_doi(may_chung, truoc)


@pytest.mark.parametrize("m,p,tk,than", THAN, ids=ID)
def test_than_sai_cau_truc(may_chung, m, p, tk, than):
    """JSON hỏng, thân là danh sách, chuỗi, số; trường lạ; thiếu cả thân khi bắt buộc."""
    tk, u = _token(may_chung, tk), duong_dan(p)
    truoc = chup(may_chung)
    thu = {"JSON hỏng": b'{"a": ', "danh sách": b"[]", "chuỗi": b'"abc"', "số": b"5", "UTF-8 hỏng": b'{"a": "\xff"}',
           "trường lạ": json.dumps({**than, "truongLa": 1}).encode()}
    if than_bat_buoc(m, p):
        thu |= {"rỗng": b"", "null": b"null"}
    sai = []
    for ten, nd in thu.items():
        r = _gui(may_chung, m, u, tk, content=nd)
        if r.status_code not in (400, 422) or not r.json().get("message"):
            sai.append(f"{ten} → {r.status_code} {r.text[:100]}")
    assert not sai, "\n".join(sai)
    khong_doi(may_chung, truoc)


LA = {"integer": [10 ** 30, -10 ** 30, 2 ** 63, 2 ** 63 - 1, 0, -1], "number": [1e308, float("nan"), float("inf"), float("-inf"), 10 ** 30, 0.0001],
      "string": ["\x00", "a\x00b", "\ud800", "x" * 100000, "' OR 1=1 --", "<script>alert(1)</script>", "🍺" * 50, "../../../etc", "%s%n{0}"],
      "boolean": [None], "array": [[], [None], [[]] * 3], "object": [{}, {"\x00": 1}, {"x": {"y": 1}}, {"TM": float("inf")}]}


@pytest.mark.parametrize("m,p,tk,than", THAN, ids=ID)
def test_gia_tri_la_khong_gay_500(may, m, p, tk, than):
    """Số cực lớn, NaN, vô hạn, ký tự NUL, chuỗi rất dài, null cho trường không bắt buộc: mọi mã đều được, trừ 500."""
    tk, u = _token(may, tk), duong_dan(p)
    sai = []
    for duong, g, _ in cac_truong(m, p):
        if duong == ("dong", 0, "id"):
            continue
        for v in [None, *LA.get("string" if "enum" in g else g.get("type"), [])]:
            r = _gui(may, m, u, tk, sua(than, duong, v))
            if r.status_code >= 500:
                sai.append(f"{ten_truong(duong)} = {repr(v)[:30]} → {r.status_code}")
    assert not sai, "\n".join(sai)


# --------------------------------------------------------------------------------------------- phía trong biên
def _trong_bien(g: dict) -> list:
    """Ngay tại biên, sát trong biên và ở giữa miền."""
    if "enum" in g:
        return g["enum"]
    if g.get("type") not in ("integer", "number"):
        n = g.get("maxLength")
        return ["a", "a" * (n // 2), "a" * n] if n and g.get("minLength", 0) <= 1 else []
    d = g.get("minimum", g["exclusiveMinimum"] + 1 if "exclusiveMinimum" in g else None)
    if d is None:
        return []
    c = g.get("maximum", 1000)
    ra = [d, d + 1, (d + c) // 2, c - 1, c]
    if g["type"] == "number":
        ra += [0.001, 0.5]
    return [int(x) if float(x).is_integer() else x for x in ra]


CO_ID = [t for t in THAN if any(f"{{{x}}}" in t[1] for x in ("id_", "order_id", "dong_id", "huy_id", "mon_id", "nhom_id", "phieu_id", "nl_id",
                                                             "ncc_id", "dn_id", "bb_id", "pid", "h_id", "y_id", "t_id", "nv_id", "lich_id",
                                                             "phan_ca_id", "kid", "de_xuat_id"))]


@pytest.mark.parametrize("m,p,tk,than", CO_ID, ids=[f"{m} {p}" for m, p, _, _ in CO_ID])
def test_gia_tri_trong_bien_khong_bi_chan_nham(may_chung, m, p, tk, than):
    """Giá trị tại biên, sát biên và giữa miền phải qua bước kiểm dữ liệu.

    Gửi tới một id không có, nên giá trị hợp lệ thì tới được bước tìm bản ghi (404), không bị 422 vì trường đó.
    """
    import re
    u = re.sub(r"\{[^}]+\}", lambda x: "duyet" if x[0] == "{hanh_dong}" else "999999", p)
    truoc = chup(may_chung)
    sai = []
    for duong, g, _ in cac_truong(m, p):
        phan_tram = than.get("cachTinh", than.get("loaiGiam")) == "%" and duong[-1] in ("giaTri", "mucGiam")
        for v in [1, 2, 50, 99, 100, 0.5] if phan_tram else _trong_bien(g):          # tỷ lệ phần trăm có trần 100
            t = sua(than, duong, v)
            if duong == ("phamVi",) and "monIds" in than:                                    # phạm vi nào đi với danh sách đó
                t |= {"monIds": [1] if v == "Theo món" else [], "nhomMonIds": [1] if v == "Theo nhóm món" else []}
            r = _gui(may_chung, m, u, tk, t)
            ten = ten_truong(duong)
            if r.status_code == 422 and any(c["truong"] == ten for c in r.json().get("chiTiet", [])):
                sai.append(f"{ten} = {v!r} → {r.text[:150]}")
    assert not sai, "\n".join(sai)
    khong_doi(may_chung, truoc)


def test_loi_422_dung_dang(may_chung):
    """Thân lỗi 422 có message, ma, chiTiet[{truong, message}] (thiết kế 4.5)."""
    from tests.api.tien_ich import TN_BAN
    r = loi(may_chung.post(TN_BAN, "/ban/B05/xep", {"soKhach": 0}), 422, "KHONG_HOP_LE")
    assert [set(c) for c in r["chiTiet"]] == [{"truong", "message"}] and r["chiTiet"][0]["truong"] == "soKhach"
