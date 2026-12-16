import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chon, Chu, Dai, DanhSach, Nut, Tag, Tai, The, Tim, Trang, Truong, useCham, useForm, useLam } from "../shell";
import { ngayGio, tien } from "../shell/tien";

export const meta = { screen: "F1.4.2", api: true };
const MOI = { id: "moi", ma: "", ten: "", sdt: "", diaChi: "", nguoiLienHe: "", ghiChu: "", dangDung: true, matHang: [], phieuGanNhat: [] };

export default function ScreenF1_4_2() {
  const [tim, setTim] = useState("");
  const [chon, setChon] = useState(null);
  const tk = useCham(tim);
  const q = useApi(async () => { const [n, nl] = await Promise.all([http.get("/kho/nha-cung-cap", { tuKhoa: tk.trim(), soDong: 200 }), http.get("/kho/nguyen-lieu", { soDong: 200 })]); return { ds: n.duLieu, nl: nl.duLieu }; }, [tk]);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Nhà cung cấp" tb={tb} ctx="Nhà cung cấp đang giao hàng cho quán và điều kiện giao nhận" acts={<Nut icon="plus" onClick={() => setChon("moi")}>Thêm nhà cung cấp</Nut>} toolbar={<Tim gt={tim} onDoi={setTim} goiY="Tìm tên, số điện thoại, mặt hàng" />}>
      <Tai q={q}>{(d) => {
        const id = chon || (d.ds[0] && d.ds[0].id);
        return (
          <div className="split">
            <DanhSach chon={id} onChon={setChon} trong="Không tìm thấy." ds={d.ds.map((n) => ({ k: n.id, t1: n.ten, tag: !n.dangDung && <Tag>Ngừng giao dịch</Tag>, t2: n.matHang.map((m) => m.ten).join(", ") || "Chưa khai mặt hàng" }))} />
            {id === "moi" ? <Sua key="moi" n={MOI} nl={d.nl} lam={lam} busy={busy} onXong={setChon} /> : id ? <ChiTiet key={id} id={id} d={d} lam={lam} busy={busy} /> : <div className="card"><div className="card-b muted">Chọn một nhà cung cấp.</div></div>}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function ChiTiet({ id, d, ...r }) {
  const q = useApi(() => http.get(`/kho/nha-cung-cap/${id}`), [id, d]);
  return <Tai q={q}>{(n) => <Sua key={String(n.dangDung)} n={n} nl={d.nl} {...r} />}</Tai>;
}

function Sua({ n, nl, lam, busy, onXong }) {
  const moi = n.id === "moi";
  const [f, dat] = useForm({ ma: n.ma, ten: n.ten, sdt: n.sdt || "", diaChi: n.diaChi || "", nguoiLienHe: n.nguoiLienHe || "", ghiChu: n.ghiChu || "", matHang: n.matHang.map((m) => m.nguyenLieuId) });
  const ten = (id) => { const x = nl.find((y) => y.id === id) || n.matHang.find((y) => y.nguyenLieuId === id); return x ? x.ten : ""; };
  const luu = async () => {
    const b = { ten: f.ten.trim(), sdt: f.sdt.trim() || null, diaChi: f.diaChi.trim() || null, nguoiLienHe: f.nguoiLienHe.trim() || null, ghiChu: f.ghiChu.trim() || null, matHang: f.matHang };
    const r = await lam(() => (moi ? http.post("/kho/nha-cung-cap", { ...b, ma: f.ma.trim() }) : http.patch(`/kho/nha-cung-cap/${n.id}`, b)), "Đã lưu " + b.ten);
    if (r && moi) onXong(r.id);
  };
  return (
    <The tieuDe={moi ? "Nhà cung cấp mới" : n.ten} phu={!moi && n.ma} tag={!moi && <Tag>{n.dangDung ? "Đang giao dịch" : "Ngừng giao dịch"}</Tag>}
      chan={<>{!moi && <Nut loai="text" disabled={busy} onClick={() => lam(() => http.post(`/kho/nha-cung-cap/${n.id}/${n.dangDung ? "ngung-giao-dich" : "giao-dich-lai"}`), n.dangDung ? "Đã ngừng giao dịch" : "Đã giao dịch lại")}>{n.dangDung ? "Ngừng giao dịch" : "Giao dịch lại"}</Nut>}<span className="grow" /><Nut loai="primary" disabled={busy || !f.ten.trim() || (moi && !f.ma.trim())} onClick={luu}>Lưu nhà cung cấp</Nut></>}>
      <div className="form-grid">
        {moi && <Truong nhan="Mã" bb c={3}><Chu gt={f.ma} onDoi={(v) => dat("ma")(v.toUpperCase())} placeholder="NCC05" /></Truong>}
        <Truong nhan="Tên nhà cung cấp" bb c={moi ? 9 : 6}><Chu gt={f.ten} onDoi={dat("ten")} /></Truong><Truong nhan="Người liên hệ" c={6}><Chu gt={f.nguoiLienHe} onDoi={dat("nguoiLienHe")} /></Truong>
        <Truong nhan="Số điện thoại" c={4}><Chu gt={f.sdt} onDoi={dat("sdt")} inputMode="tel" /></Truong><Truong nhan="Địa chỉ" c={8}><Chu gt={f.diaChi} onDoi={dat("diaChi")} /></Truong>
        <Truong nhan="Mặt hàng cung cấp" c={12}>
          <div className="chips">{f.matHang.map((id) => <button type="button" key={id} className="chip on" title="Bỏ mặt hàng" onClick={() => dat("matHang")(f.matHang.filter((x) => x !== id))}>{ten(id)} ✕</button>)}</div>
          <Chon aria-label="Thêm mặt hàng" style={{ maxWidth: 320 }} gt={null} trong="+ Thêm mặt hàng…" onDoi={(v) => v && dat("matHang")([...f.matHang, v])} ds={nl.filter((x) => !f.matHang.includes(x.id)).map((x) => [x.id, x.ten])} />
        </Truong>
        <Truong nhan="Ghi chú" c={12}><Dai gt={f.ghiChu} onDoi={dat("ghiChu")} /></Truong>
      </div>
      {!moi && <><h3 className="mt-6">Phiếu gần nhất</h3><div className="mt-2"><Bang gon khoa="soPhieu" ds={n.phieuGanNhat} trong="Chưa có phiếu nào." cot={[{ t: "Số phiếu", r: (x) => x.soPhieu }, { t: "Ngày", r: (x) => ngayGio(x.ngay) }, { t: "Loại", r: (x) => x.loai }, { t: "Giá trị", num: 1, r: (x) => tien(x.giaTri) }]} /></div></>}
    </The>
  );
}
