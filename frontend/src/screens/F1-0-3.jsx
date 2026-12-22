import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chu, Cong, DanhSach, Hop, Nut, Seg, SoLuong, Tag, Tai, The, Tich, Trang, Truong, XacNhan, useForm, useLam } from "../shell";
import { MaQr, diaChiQrBan, inQrBan } from "../shell/qr";

export const meta = { screen: "F1.0.3", api: true };
const LOAI = [["Thường", "Bàn thường"], ["VIP", "Phòng VIP"]];

export default function ScreenF1_0_3() {
  const [chon, setChon] = useState(null);
  const [hop, setHop] = useState(null);
  const q = useApi(async () => { const [khu, ban] = await Promise.all([http.get("/quan-tri/khu-vuc"), http.get("/quan-tri/ban")]); return { khu, ban }; }, []);
  const { lam, busy, tb } = useLam(q.reload);
  const khu = q.data && (q.data.khu.find((k) => k.id === chon) || q.data.khu[0]);
  const banKhu = khu ? q.data.ban.filter((b) => b.khuVuc.id === khu.id) : [];
  return (
    <Trang tieuDe="Khu vực và bàn" tb={tb} ctx={q.data && `${q.data.khu.length} khu vực, ${q.data.ban.filter((b) => b.dangDung).length} bàn, mỗi bàn có một mã QR cố định cho khách gọi món`}
      acts={<>
        <Nut icon="printer" disabled={!banKhu.length} onClick={() => inQrBan(banKhu.filter((b) => b.dangDung))}>In mã QR khu đang chọn</Nut>
        <Nut icon="plus" onClick={() => setHop({ loai: "khu" })}>Thêm khu vực</Nut>
      </>}>
      <Tai q={q}>{(d) => (
        <div className="split">
          <DanhSach tieuDe="Khu vực" chon={khu.id} onChon={setChon} ds={d.khu.map((k) => {
            const b = d.ban.filter((x) => x.khuVuc.id === k.id && x.dangDung);
            return { k: k.id, t1: k.ten, tag: k.dangDung ? <span className="muted sm">{k.soBan} {k.loaiXep === "VIP" ? "phòng" : "bàn"}</span> : <Tag>Ngừng dùng</Tag>,
              t2: b.length ? `${b[0].ma}–${b[b.length - 1].ma}, ${Math.min(...b.map((x) => x.soCho))}–${Math.max(...b.map((x) => x.soCho))} chỗ` : "Chưa có bàn" };
          })} />
          <div className="stack-lg">
            <Khu key={khu.id} k={khu} lam={lam} busy={busy} />
            <The tieuDe="Các bàn trong khu" tag={<Nut icon="plus" nho onClick={() => setHop({ loai: "ban" })}>Thêm bàn</Nut>}>
              <Bang ds={banKhu} cot={[
                { t: "Mã bàn", b: 1, r: (b) => b.ma },
                { t: "Số chỗ", num: 1, r: (b) => b.soCho },
                { t: "Bàn liền kề ghép được", r: (b) => b.lienKe.join(", ") || <span className="muted">Không</span> },
                { t: "Mã QR gọi món", sm: 1, r: (b) => <button type="button" className="btn btn-text btn-sm" onClick={() => setHop({ loai: "qr", b })}>{b.maQr}</button> },
                { t: "Trạng thái", r: (b) => (b.dangDung ? <Tag mau={b.trangThai === "Trống" ? "s-success" : "s-info"}>{b.trangThai}</Tag> : <Tag>Ngừng dùng</Tag>) },
                { t: "", r: (b) => <Nut nho loai="text" onClick={() => setHop({ loai: "sua", b })}>Sửa</Nut> },
              ]} />
            </The>
          </div>
        </div>
      )}</Tai>
      {hop && hop.loai === "khu" && <ThemKhu lam={lam} busy={busy} onDong={() => setHop(null)} onXong={setChon} />}
      {hop && hop.loai === "ban" && <SuaBan khu={khu} ds={banKhu} lam={lam} busy={busy} onDong={() => setHop(null)} />}
      {hop && hop.loai === "sua" && <SuaBan b={hop.b} khu={khu} ds={banKhu} lam={lam} busy={busy} onDong={() => setHop(null)} />}
      {hop && hop.loai === "qr" && <XemQr b={banKhu.find((x) => x.id === hop.b.id) || hop.b} lam={lam} busy={busy} onDong={() => setHop(null)} />}
    </Trang>
  );
}

function Khu({ k, lam, busy }) {
  const [f, dat] = useForm({ ten: k.ten, loaiXep: k.loaiXep, laPhongRieng: k.laPhongRieng });
  return (
    <The tieuDe={k.ten} tag={<span className="row"><span className="lbl sm">Đang dùng</span><Cong nhan="Đang dùng" gt={k.dangDung} disabled={busy} onDoi={(v) => lam(() => http.patch(`/quan-tri/khu-vuc/${k.id}`, { dangDung: v }), v ? "Đã mở lại khu" : "Đã ngừng dùng khu")} /></span>}
      chan={<><span className="grow" /><Nut loai="primary" disabled={busy || !f.ten.trim()} onClick={() => lam(() => http.patch(`/quan-tri/khu-vuc/${k.id}`, f), "Đã lưu khu vực")}>Lưu khu vực</Nut></>}>
      <div className="form-grid">
        <Truong nhan="Tên khu vực" bb c={4}><Chu gt={f.ten} onDoi={dat("ten")} /></Truong>
        <Truong nhan="Tiền tố mã bàn" c={3}><Chu gt={k.tienToMaBan} onDoi={() => {}} disabled /></Truong>
        <Truong nhan="Loại khu" c={5} goi="Phòng VIP chỉ quản lý ca xếp."><Seg ds={LOAI} gt={f.loaiXep} onDoi={dat("loaiXep")} /></Truong>
        <Truong c={12}><Tich gt={f.laPhongRieng} onDoi={dat("laPhongRieng")}>Là phòng riêng (áp phụ thu phòng riêng)</Tich></Truong>
      </div>
    </The>
  );
}

function ThemKhu({ lam, busy, onDong, onXong }) {
  const [f, dat] = useForm({ ma: "", ten: "", loaiXep: "Thường", laPhongRieng: false, tienToMaBan: "" });
  return (
    <Hop tieuDe="Thêm khu vực" busy={busy} onDong={onDong} khoa={!f.ma.trim() || !f.ten.trim() || !f.tienToMaBan.trim()}
      onOk={async () => { const r = await lam(() => http.post("/quan-tri/khu-vuc", f), "Đã thêm khu vực"); if (r) onXong(r.id); return r; }}>
      <Truong nhan="Tên khu vực" bb><Chu gt={f.ten} onDoi={dat("ten")} placeholder="Sân thượng" /></Truong>
      <div className="form-grid">
        <Truong nhan="Mã khu" bb c={6}><Chu gt={f.ma} onDoi={(v) => dat("ma")(v.toUpperCase())} placeholder="T3" /></Truong>
        <Truong nhan="Tiền tố mã bàn" bb c={6}><Chu gt={f.tienToMaBan} maxLength={3} onDoi={(v) => dat("tienToMaBan")(v.toUpperCase())} placeholder="T" /></Truong>
      </div>
      <Truong nhan="Loại khu"><Seg ds={LOAI} gt={f.loaiXep} onDoi={dat("loaiXep")} /></Truong>
      <Tich gt={f.laPhongRieng} onDoi={dat("laPhongRieng")}>Là phòng riêng</Tich>
    </Hop>
  );
}

function SuaBan({ b, khu, ds, lam, busy, onDong }) {
  const [f, dat] = useForm({ soCho: b ? b.soCho : 4, ma: "", lienKe: b ? b.lienKe : [], dangDung: b ? b.dangDung : true });
  const luu = () => lam(async () => {
    if (!b) return http.post("/quan-tri/ban", { khuVucId: khu.id, soCho: f.soCho, ma: f.ma.trim() || null });      /* trả kèm canhBao */
    const d = {};
    if (f.soCho !== b.soCho) d.soCho = f.soCho;
    if (f.dangDung !== b.dangDung) d.dangDung = f.dangDung;
    if (Object.keys(d).length) await http.patch(`/quan-tri/ban/${b.id}`, d);
    if (f.lienKe.slice().sort().join() !== b.lienKe.join()) await http.put(`/quan-tri/ban/${b.id}/lien-ke`, { banIds: ds.filter((x) => f.lienKe.includes(x.ma)).map((x) => x.id) });
    return true;
  }, b ? "Đã lưu bàn " + b.ma : (r) => ["Đã thêm bàn " + r.ma, ...(r.canhBao || [])].join(". "));
  return (
    <Hop tieuDe={b ? "Bàn " + b.ma : "Thêm bàn vào " + khu.ten} busy={busy} onDong={onDong} khoa={!(f.soCho > 0)} onOk={luu}>
      <div className="form-grid">
        {!b && <Truong nhan="Mã bàn" c={6} goi="Để trống thì tự đánh số tiếp theo"><Chu gt={f.ma} onDoi={(v) => dat("ma")(v.toUpperCase())} /></Truong>}
        <Truong nhan="Số chỗ tiêu chuẩn" bb c={6}><SoLuong gt={f.soCho} onDoi={dat("soCho")} /></Truong>
      </div>
      {b && khu.loaiXep !== "VIP" && (
        <Truong nhan="Bàn liền kề ghép được"><div className="row wrap">{ds.filter((x) => x.id !== b.id && x.dangDung).map((x) => {
          const on = f.lienKe.includes(x.ma);
          return <button type="button" key={x.id} className={"chip" + (on ? " on" : "")} onClick={() => dat("lienKe")(on ? f.lienKe.filter((m) => m !== x.ma) : [...f.lienKe, x.ma])}>{x.ma}</button>;
        })}</div></Truong>
      )}
      {b && <Tich gt={f.dangDung} onDoi={dat("dangDung")}>Đang dùng</Tich>}
    </Hop>
  );
}

function XemQr({ b, lam, busy, onDong }) {
  const [hoi, setHoi] = useState(false);
  return (
    <>
      <Hop tieuDe={"Mã QR bàn " + b.ma} onDong={onDong}>
        <div className="center"><MaQr noiDung={diaChiQrBan(b.maQr)} co={200} /><div className="b mt-2">{b.maQr}</div></div>
        <p className="hint">In một lần để dán tại bàn. Chỉ tạo lại khi mã bị lộ; mã cũ hết hiệu lực ngay.</p>
        <div className="row"><Nut icon="printer" onClick={() => inQrBan([b])}>In</Nut><Nut loai="danger-o" onClick={() => setHoi(true)}>Tạo lại mã</Nut></div>
      </Hop>
      {hoi && <XacNhan tieuDe={"Tạo lại mã QR bàn " + b.ma} moTa="Tem QR đang dán ở bàn sẽ không dùng được nữa, phải in và dán lại." nut="Tạo lại" nguyHiem busy={busy} onDong={() => setHoi(false)}
        onOk={() => lam(() => http.post(`/quan-tri/ban/${b.id}/doi-ma-qr`), "Đã tạo mã mới cho " + b.ma)} />}
    </>
  );
}
