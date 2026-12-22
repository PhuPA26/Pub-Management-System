import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chon, Chu, Cong, Hop, Nut, Seg, SoLuong, Tag, Tai, The, Tien, Trang, Truong, XacNhan, useForm, useLam } from "../shell";
import { ngay, sl, tien } from "../shell/tien";

export const meta = { screen: "F1.5.11", api: true };
const muc = (p) => (p.cachTinh === "%" ? sl(p.giaTri) + "%" : tien(p.giaTri));

export default function ScreenF1_5_11() {
  const [hop, setHop] = useState(null);
  const q = useApi(async () => { const [d, khu, dh] = await Promise.all([http.get("/phu-thu"), http.get("/khu-vuc"), http.get("/he-thong/dong-ho")]); return { ...d, khu, nay: dh.bayGio.slice(0, 10) }; }, []);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Phụ thu và ngày lễ" tb={tb} ctx="Giảm giá tính trước, phụ thu tính trên số sau giảm; phí decor không tính phụ thu" acts={<Nut icon="plus" onClick={() => setHop({ kieu: "pt", p: {} })}>Thêm phụ thu</Nut>}>
      <Tai q={q}>{(d) => (
        <div className="grid stack-1200" style={{ gridTemplateColumns: "minmax(0,1fr) minmax(0,1.2fr)", alignItems: "start" }}>
          <The tieuDe="Mức phụ thu">
            <Bang ds={d.phuThu} lop={(p) => (p.dangDung ? "" : "off")} cot={[
              { t: "Phụ thu", b: 1, r: (p) => <>{p.ten}<span className="sub">{p.loai}{p.khuVuc.length ? ", " + p.khuVuc.map((k) => k.ten).join(", ") : ""}</span></> }, { t: "Mức", num: 1, r: muc },
              { t: "Áp dụng", r: (p) => <Cong nhan={"Áp dụng " + p.ten} disabled={busy} gt={p.dangDung} onDoi={(v) => lam(() => http.patch(`/phu-thu/${p.id}`, { dangDung: v }), `${v ? "Đã bật" : "Đã tắt"} ${p.ten}`)} /> },
              { t: "", r: (p) => <Nut nho loai="text" onClick={() => setHop({ kieu: "pt", p })}>Sửa</Nut> },
            ]} />
          </The>
          <The tieuDe="Ngày lễ" tag={<Nut nho icon="plus" onClick={() => setHop({ kieu: "le", x: {} })}>Thêm ngày lễ</Nut>}>
            <Bang khoa="ngay" ds={d.ngayLe} trong="Chưa khai ngày lễ nào." lop={(x) => (x.ngay < d.nay ? "off" : "")} cot={[
              { t: "Ngày", b: 1, r: (x) => ngay(x.ngay) }, { t: "Tên", r: (x) => x.ten }, { t: "Phụ thu", num: 1, r: (x) => { const p = d.phuThu.find((k) => k.id === x.phuThuId); return p ? muc(p) : ""; } },
              { t: "", r: (x) => (x.ngay < d.nay ? <Tag mau="s-neutral">Đã qua</Tag> : <><Nut nho loai="text" onClick={() => setHop({ kieu: "le", x })}>Sửa</Nut><Nut nho loai="text" onClick={() => setHop({ kieu: "xoa", x })}>Xóa</Nut></>) },
            ]} />
            <p className="hint mt-2">Phòng VIP vào ngày lễ chịu cả hai phụ thu.</p>
          </The>
          {hop && hop.kieu === "pt" && <SuaPt p={hop.p} khu={d.khu} lam={lam} busy={busy} onDong={() => setHop(null)} />}
          {hop && hop.kieu === "le" && <SuaLe x={hop.x} pt={d.phuThu.filter((p) => p.loai === "Ngày lễ")} lam={lam} busy={busy} onDong={() => setHop(null)} />}
          {hop && hop.kieu === "xoa" && <XacNhan tieuDe={"Xóa ngày lễ " + hop.x.ten} moTa={`Ngày ${ngay(hop.x.ngay)} không còn tính phụ thu ngày lễ.`} nut="Xóa" nguyHiem busy={busy} onDong={() => setHop(null)} onOk={() => lam(() => http.del(`/ngay-le/${hop.x.ngay}`), "Đã xóa ngày lễ")} />}
        </div>
      )}</Tai>
    </Trang>
  );
}

function SuaPt({ p, khu, lam, busy, onDong }) {
  const moi = !p.id;
  const [f, dat] = useForm({ ma: "", ten: p.ten || "", loai: p.loai || "Ngày lễ", cachTinh: p.cachTinh || "%", giaTri: p.giaTri ?? null, khuVucIds: (p.khuVuc || []).map((k) => k.id) });
  const luu = () => {
    const b = { ten: f.ten.trim(), cachTinh: f.cachTinh, giaTri: f.giaTri, khuVucIds: f.loai === "Phòng riêng" ? f.khuVucIds : [] };
    return lam(() => (moi ? http.post("/phu-thu", { ...b, ma: f.ma.trim(), loai: f.loai }) : http.patch(`/phu-thu/${p.id}`, b)), "Đã lưu " + b.ten);
  };
  return (
    <Hop tieuDe={moi ? "Thêm phụ thu" : "Sửa " + p.ten} busy={busy} onDong={onDong} onOk={luu} khoa={!f.ten.trim() || f.giaTri == null || f.giaTri < 0 || (moi && !f.ma.trim()) || (f.loai === "Phòng riêng" && !f.khuVucIds.length)}>
      <div className="form-grid">
        {moi && <Truong nhan="Mã" bb c={4}><Chu gt={f.ma} onDoi={(v) => dat("ma")(v.toUpperCase())} placeholder="PT03" /></Truong>}
        <Truong nhan="Tên" bb c={moi ? 8 : 12}><Chu gt={f.ten} onDoi={dat("ten")} /></Truong>
        {moi && <Truong nhan="Loại" c={12}><Seg gt={f.loai} onDoi={dat("loai")} ds={[["Ngày lễ", "Ngày lễ"], ["Phòng riêng", "Phòng riêng"]]} /></Truong>}
        <Truong nhan="Cách tính" c={6}><Seg gt={f.cachTinh} onDoi={dat("cachTinh")} ds={[["%", "Phần trăm"], ["Số tiền", "Số tiền"]]} /></Truong>
        <Truong nhan="Mức" bb c={6}>{f.cachTinh === "%" ? <span className="row"><SoLuong gt={f.giaTri} onDoi={dat("giaTri")} /><span className="sm muted">% tổng sau giảm</span></span> : <Tien gt={f.giaTri} onDoi={dat("giaTri")} />}</Truong>
      </div>
      {f.loai === "Phòng riêng" && <Truong nhan="Áp dụng cho khu" bb><div className="chips">{khu.map((k) => <button type="button" key={k.id} className={"chip" + (f.khuVucIds.includes(k.id) ? " on" : "")} onClick={() => dat("khuVucIds")(f.khuVucIds.includes(k.id) ? f.khuVucIds.filter((x) => x !== k.id) : [...f.khuVucIds, k.id])}>{k.ten}</button>)}</div></Truong>}
    </Hop>
  );
}

function SuaLe({ x, pt, lam, busy, onDong }) {
  const [f, dat] = useForm({ ngay: x.ngay || "", ten: x.ten || "", pt: x.phuThuId || (pt[0] && pt[0].id) || null });
  return (
    <Hop tieuDe={x.ngay ? "Sửa ngày lễ" : "Thêm ngày lễ"} busy={busy} onDong={onDong} khoa={!f.ngay || !f.ten.trim() || !f.pt} onOk={() => lam(() => http.put("/ngay-le", { ngay: f.ngay, ten: f.ten.trim(), phuThuId: f.pt, ghiDe: f.ngay === x.ngay }), "Đã lưu ngày lễ " + f.ten)}>
      <div className="form-grid"><Truong nhan="Ngày" bb c={5}><Chu type="date" disabled={!!x.ngay} gt={f.ngay} onDoi={dat("ngay")} /></Truong><Truong nhan="Tên ngày lễ" bb c={7}><Chu gt={f.ten} onDoi={dat("ten")} /></Truong></div>
      <Truong nhan="Mức phụ thu" bb goi={pt.length ? null : "Thêm phụ thu loại Ngày lễ trước"}><Chon gt={f.pt} onDoi={dat("pt")} ds={pt.map((p) => [p.id, `${p.ten}, ${muc(p)}`])} /></Truong>
    </Hop>
  );
}
