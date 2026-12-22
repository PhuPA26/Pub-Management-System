import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Chips, Chon, Chu, DanhSach, Nhac, Nut, Seg, SoLuong, Tag, Tai, The, Tien, Trang, Truong, useForm, useLam } from "../shell";
import { ngay, sl, tien } from "../shell/tien";

export const meta = { screen: "F1.5.10", api: true };
const THU = [["2", "T2"], ["3", "T3"], ["4", "T4"], ["5", "T5"], ["6", "T6"], ["7", "T7"], ["8", "CN"]];
const MOI = { id: "moi", ma: "", ten: "", loaiGiam: "%", mucGiam: null, giamToiDa: null, hoaDonToiThieu: 0, phamVi: "Toàn hóa đơn", gioTu: null, gioDen: null, thuApDung: null, hieuLucTu: null, hieuLucDen: null, dangDung: true, nhomMonIds: [], monIds: [] };
const mucGiam = (c) => (c.loaiGiam === "%" ? `${sl(c.mucGiam)}%` : tien(c.mucGiam));

/* Ngày trên màn là ngày kinh doanh (06:00 – 05:59): giờ trước 06:00 thuộc rạng sáng hôm sau */
const congNgay = (d, n) => { const x = new Date(d + "T12:00:00Z"); x.setUTCDate(x.getUTCDate() + n); return x.toISOString().slice(0, 10); };
const ngayKdCua = (t) => (t ? (t.slice(11, 16) < "06:00" ? congNgay(t.slice(0, 10), -1) : t.slice(0, 10)) : "");
const thoiDiem = (d, g) => `${g < "06:00" ? congNgay(d, 1) : d} ${g}:00`;

export default function ScreenF1_5_10() {
  const [chon, setChon] = useState(null);
  const [loc, setLoc] = useState("");
  const q = useApi(async () => {
    const [ct, nhom, mon, dh] = await Promise.all([http.get("/chuong-trinh-giam-gia"), http.get("/thuc-don/nhom-mon"), http.get("/thuc-don/mon", { soDong: 200 }), http.get("/he-thong/dong-ho")]);
    return { ct, nhom: nhom.duLieu, mon: mon.duLieu, nay: dh.bayGio };
  }, []);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Chương trình giảm giá" tb={tb} ctx="Tự áp khi hóa đơn đủ điều kiện; mỗi hóa đơn tối đa một ưu đãi, chọn mức có lợi nhất cho khách" acts={<Nut icon="plus" onClick={() => setChon("moi")}>Thêm chương trình</Nut>}
      toolbar={<Chips gt={loc} onDoi={(v) => { setLoc(v); setChon(null); }} ds={[["", "Tất cả"], ["Đang chạy", "Đang hiệu lực"], ["Sắp chạy", "Sắp tới"], ["Đã kết thúc", "Đã hết"], ["Ngừng dùng", "Ngừng dùng"]]} />}>
      <Tai q={q}>{(d) => {
        const tt = (c) => (!c.dangDung ? "Ngừng dùng" : c.hieuLucDen && c.hieuLucDen < d.nay ? "Đã kết thúc" : c.hieuLucTu > d.nay ? "Sắp chạy" : "Đang chạy");
        const mau = { "Đang chạy": "s-success", "Sắp chạy": "s-info" };
        const ct = d.ct.filter((x) => !loc || tt(x) === loc);
        const c = chon === "moi" ? MOI : d.ct.find((x) => x.id === chon) || ct[0] || MOI;
        return (
          <div className="split">
            <DanhSach chon={c.id} onChon={setChon} trong="Không có chương trình nào." ds={ct.map((x) => ({ k: x.id, t1: `${x.ma}, ${x.ten}`, tag: <Tag mau={mau[tt(x)]}>{tt(x)}</Tag>, t2: `Giảm ${mucGiam(x)}, từ ${ngay(ngayKdCua(x.hieuLucTu))}${x.hieuLucDen ? " đến " + ngay(ngayKdCua(x.hieuLucDen)) : ""}` }))} />
            <Sua key={c.id + String(c.dangDung)} c={c} d={d} tt={c.id === "moi" ? null : <Tag mau={mau[tt(c)]}>{tt(c)}</Tag>} lam={lam} busy={busy} onXong={setChon} />
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function Sua({ c, d, tt, lam, busy, onXong }) {
  const moi = c.id === "moi";
  const [f, dat] = useForm({ ...c, tuN: ngayKdCua(c.hieuLucTu || d.nay), tuG: (c.hieuLucTu || "0000-00-00 06:00").slice(11, 16), denN: ngayKdCua(c.hieuLucDen), denG: c.hieuLucDen ? c.hieuLucDen.slice(11, 16) : "05:59" });
  const doi = (k, id) => dat(k)(f[k].includes(id) ? f[k].filter((x) => x !== id) : [...f[k], id]);
  const luu = async () => {
    const b = {
      ten: f.ten.trim(), loaiGiam: f.loaiGiam, mucGiam: f.mucGiam, giamToiDa: f.loaiGiam === "%" ? f.giamToiDa : null, hoaDonToiThieu: f.hoaDonToiThieu || 0, phamVi: f.phamVi,
      gioTu: f.gioTu || null, gioDen: f.gioDen || null, thuApDung: f.thuApDung || null, hieuLucTu: thoiDiem(f.tuN, f.tuG), hieuLucDen: f.denN ? thoiDiem(f.denN, f.denG) : null,
      nhomMonIds: f.phamVi === "Theo nhóm món" ? f.nhomMonIds : [], monIds: f.phamVi === "Theo món" ? f.monIds : [],
    };
    const r = await lam(() => (moi ? http.post("/chuong-trinh-giam-gia", { ...b, ma: f.ma.trim() }) : http.patch(`/chuong-trinh-giam-gia/${c.id}`, b)), "Đã lưu chương trình " + f.ma);
    if (r && moi) onXong(r.id);
  };
  const du = f.ma.trim() && f.ten.trim() && f.mucGiam > 0 && f.tuN && !!f.gioTu === !!f.gioDen && (f.phamVi !== "Theo nhóm món" || f.nhomMonIds.length) && (f.phamVi !== "Theo món" || f.monIds.length);
  return (
    <The tieuDe={moi ? "Chương trình mới" : `${c.ma}, ${c.ten}`} tag={tt}
      chan={<>{!moi && <Nut loai="text" disabled={busy} onClick={() => lam(() => http.patch(`/chuong-trinh-giam-gia/${c.id}`, { dangDung: !c.dangDung }), c.dangDung ? "Đã kết thúc sớm " + c.ma : "Đã chạy lại " + c.ma)}>{c.dangDung ? "Kết thúc sớm" : "Chạy lại"}</Nut>}<span className="grow" /><Nut loai="primary" disabled={busy || !du} onClick={luu}>Lưu chương trình</Nut></>}>
      {c.daApVaoHoaDon && <Nhac icon="info">Đã có hóa đơn dùng chương trình này. Sửa chỉ ảnh hưởng hóa đơn lập sau, hóa đơn cũ giữ nguyên.</Nhac>}
      <div className="form-grid mt-4">
        <Truong nhan="Mã" bb c={3}><Chu disabled={!moi} gt={f.ma} onDoi={(v) => dat("ma")(v.toUpperCase())} placeholder="KM-13" /></Truong><Truong nhan="Tên chương trình" bb c={9}><Chu gt={f.ten} onDoi={dat("ten")} /></Truong>
        <Truong nhan="Loại" bb c={4}><Seg gt={f.loaiGiam} onDoi={dat("loaiGiam")} ds={[["%", "Phần trăm"], ["Số tiền", "Số tiền"]]} /></Truong>
        <Truong nhan="Mức giảm" bb c={4}>{f.loaiGiam === "%" ? <span className="row"><SoLuong gt={f.mucGiam} onDoi={dat("mucGiam")} /><span className="sm muted">%</span></span> : <Tien gt={f.mucGiam} onDoi={dat("mucGiam")} />}</Truong>
        {f.loaiGiam === "%" && <Truong nhan="Giảm tối đa" c={4}><Tien gt={f.giamToiDa} onDoi={dat("giamToiDa")} placeholder="Không giới hạn" /></Truong>}
        <Truong nhan="Tạm tính tối thiểu" c={4} goi="Xét trên cả order, kể cả khi tách hóa đơn"><Tien gt={f.hoaDonToiThieu} onDoi={dat("hoaDonToiThieu")} /></Truong>
        <Truong nhan="Giờ từ" c={4} goi="Để trống: cả ngày"><Chu type="time" gt={f.gioTu} onDoi={dat("gioTu")} /></Truong><Truong nhan="Giờ đến" c={4}><Chu type="time" gt={f.gioDen} onDoi={dat("gioDen")} /></Truong>
      </div>
      <Truong nhan="Thứ áp dụng" goi="Không chọn thứ nào: mọi ngày"><div className="chips">{THU.map(([k, t]) => <button type="button" key={k} className={"chip" + ((f.thuApDung || "").includes(k) ? " on" : "")} onClick={() => dat("thuApDung")(THU.map((x) => x[0]).filter((x) => (x === k) !== (f.thuApDung || "").includes(x)).join(""))}>{t}</button>)}</div></Truong>
      <div className="mt-4"><Truong nhan="Phạm vi" bb><Chon gt={f.phamVi} onDoi={dat("phamVi")} ds={["Toàn hóa đơn", "Theo nhóm món", "Theo món"].map((x) => [x, x])} /></Truong></div>
      {f.phamVi === "Theo nhóm món" && <div className="chips mt-3">{d.nhom.map((n) => <button type="button" key={n.id} className={"chip" + (f.nhomMonIds.includes(n.id) ? " on" : "")} onClick={() => doi("nhomMonIds", n.id)}>{n.ten}</button>)}</div>}
      {f.phamVi === "Theo món" && <div className="chips mt-3">{d.mon.map((n) => <button type="button" key={n.id} className={"chip" + (f.monIds.includes(n.id) ? " on" : "")} onClick={() => doi("monIds", n.id)}>{n.ten}</button>)}</div>}
      <div className="form-grid mt-4">
        <Truong nhan="Hiệu lực từ ngày" bb c={4}><Chu type="date" gt={f.tuN} onDoi={dat("tuN")} /></Truong><Truong nhan="Giờ" c={2}><Chu type="time" gt={f.tuG} onDoi={dat("tuG")} /></Truong>
        <Truong nhan="Đến ngày" c={4} goi="Để trống: không kết thúc"><Chu type="date" gt={f.denN} onDoi={dat("denN")} /></Truong><Truong nhan="Giờ" c={2}><Chu type="time" gt={f.denG} onDoi={dat("denG")} /></Truong>
      </div>
      <p className="hint mt-3">Ngày tính theo ngày kinh doanh 06:00 – 05:59: giờ trước 06:00 là rạng sáng hôm sau, nên “đến ngày 30, 05:59” là hết ngày kinh doanh 30. Phí decor không áp giảm giá.</p>
    </The>
  );
}
