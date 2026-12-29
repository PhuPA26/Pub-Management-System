"""Dò phụ thuộc hàm có thể vi phạm BCNF trên mọi bảng của một CSDL (thiết kế CSDL, mục 12.1).

Khóa lấy từ định nghĩa: khóa chính và UNIQUE không điều kiện. Ba dạng dò, đều chỉ xét các dòng vế trái khác NULL:
  A. X → Y, X là một cột không phải khóa (dạng 3)
  B. khóa ngoại X trỏ tới bảng T, mà cột Y cùng dòng luôn bằng một cột của T (dạng 2)
  C. hai cột X, Y cùng kiểu cùng dòng luôn bằng nhau (dạng 1)
Dữ liệu ít thì phụ thuộc có thể do trùng hợp, nên đây là danh sách ứng viên để đối chiếu quy tắc nghiệp vụ, không phải kết luận.

Cách chạy (chỉ đọc): python -I do_bcnf.py <CSDL> [--bang ten1,ten2] [--so-gia-tri 2]
"""
import argparse
import sqlite3
import sys

sys.stdout.reconfigure(encoding="utf-8")
ts = argparse.ArgumentParser()
ts.add_argument("csdl")
ts.add_argument("--bang", default="")
ts.add_argument("--so-gia-tri", type=int, default=2, help="dạng A: X phải có ít nhất chừng này giá trị lặp lại")
a = ts.parse_args()

conn = sqlite3.connect("file:" + a.csdl.replace("\\", "/").replace(" ", "%20") + "?mode=ro", uri=True)
bang = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
if a.bang:
    bang = [b for b in bang if b in a.bang.split(",")]


def mot(sql):
    return conn.execute(sql).fetchone()[0]


def khoa_cua(b):
    """Các khóa ứng viên khai báo của bảng; chỉ mục một phần (có WHERE) không phải khóa."""
    pk = [r[1] for r in sorted((r for r in conn.execute(f"PRAGMA table_info({b})") if r[5]), key=lambda r: r[5])]
    kq = [tuple(pk)] if pk else []
    for _, ten, duy_nhat, _, mot_phan in conn.execute(f"PRAGMA index_list({b})").fetchall():
        if duy_nhat and not mot_phan:
            kq.append(tuple(r[2] for r in conn.execute(f"PRAGMA index_info({ten})")))
    return list(dict.fromkeys(kq))


khong_khoa, tong = [], {"A": 0, "B": 0, "C": 0}
for b in bang:
    cot = {r[1]: r[2] for r in conn.execute(f"PRAGMA table_info({b})")}
    khoa = khoa_cua(b)
    if not khoa:
        khong_khoa.append(b)
    khoa_don = {k[0] for k in khoa if len(k) == 1}
    ngoai = [c for c in cot if c not in khoa_don]
    ra = []
    for x in ngoai:                                                    # A
        lap = mot(f"SELECT count(*) FROM (SELECT 1 FROM {b} WHERE {x} IS NOT NULL GROUP BY {x} HAVING count(*) > 1)")
        if lap < a.so_gia_tri:
            continue
        for y in cot:
            if y == x or mot(f"SELECT count(DISTINCT coalesce({y}, char(0))) FROM {b} WHERE {x} IS NOT NULL") < 2:
                continue                                               # Y chỉ có một giá trị: không nói lên điều gì
            if not mot(f"SELECT EXISTS (SELECT 1 FROM {b} WHERE {x} IS NOT NULL GROUP BY {x}"
                       f" HAVING count(DISTINCT coalesce({y}, char(0))) > 1)"):
                ra.append(("A", f"{x} → {y}  ({lap} giá trị {x} lặp lại)"))
    fk = {}
    for r in conn.execute(f"PRAGMA foreign_key_list({b})"):
        fk.setdefault(r[0], []).append(r)
    for ds in fk.values():                                             # B
        if len(ds) != 1 or ds[0][3] in khoa_don:
            continue
        t, x, dich = ds[0][2], ds[0][3], ds[0][4] or "id"
        cot_t = {r[1]: r[2] for r in conn.execute(f"PRAGMA table_info({t})")}
        for y in ngoai:
            if y == x:
                continue
            for c in cot_t:
                if c == dich or cot_t[c] != cot[y]:
                    continue
                n, khac, gia = conn.execute(
                    f"SELECT count(*), coalesce(sum(m.{y} IS NOT t.{c}), 0), count(DISTINCT m.{y}) FROM {b} m"
                    f" JOIN {t} t ON t.{dich} = m.{x} WHERE m.{y} IS NOT NULL").fetchone()
                if n and not khac and (y.endswith("_id") or gia > 1):
                    ra.append(("B", f"{x} → {y}  (= {t}.{c}, {n} dòng)"))
    ds = [c for c in ngoai]
    for i, x in enumerate(ds):                                         # C
        for y in ds[i + 1:]:
            if cot[x] != cot[y]:
                continue
            n, khac, gia = conn.execute(f"SELECT count(*), coalesce(sum({x} <> {y}), 0), count(DISTINCT {x}) FROM {b}"
                                        f" WHERE {x} IS NOT NULL AND {y} IS NOT NULL").fetchone()
            if n > 1 and gia > 1 and not khac:
                ra.append(("C", f"{x} = {y}  ({n} dòng)"))
    if ra:
        print(f"\n{b}  [khóa: {'; '.join(', '.join(k) for k in khoa)}]")
        for loai, dong in ra:
            tong[loai] += 1
            print(f"  {loai}  {dong}")
print(f"\n{len(bang)} bảng; ứng viên: A {tong['A']}, B {tong['B']}, C {tong['C']}; bảng không có khóa: {khong_khoa or 'không'}")
