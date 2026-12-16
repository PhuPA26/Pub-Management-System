import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chon, Chu, DanhSach, Hop, Nhac, Nut, SoLuong, Tai, The, Tich, Trang, Truong, useForm, useLam } from "../shell";

export const meta = { screen: "F1.0.4", api: true };
const gioHien = (c) => `${c.gioBatDau}–${c.gioKetThuc === "00:00" ? "24:00" : c.gioKetThuc}`;

export default function ScreenF1_0_4() {
  const [chon, setChon] = useState(null);
  const [them, setThem] = useState(false);
  const q = useApi(async () => { const [ca, viTri] = await Promise.all([http.get("/quan-tri/ca-lam-viec"), http.get("/nhan-vien/vi-tri")]); return { ca, viTri }; }, []);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Ca làm việc và định biên" tb={tb} ctx="Ca dùng cho lịch ca tuần, chấm công và kiểm tra quyền thao tác theo ca" acts={<Nut icon="plus" onClick={() => setThem(true)}>Thêm ca</Nut>}>
      <Tai q={q}>{(d) => {
        const c = d.ca.find((x) => x.id === chon) || d.ca.find((x) => x.ma === "B") || d.ca[0];
        return (
          <div className="split">
            <DanhSach tieuDe="Ca làm việc" chon={c.id} onChon={setChon} ds={d.ca.map((x) => ({ k: x.id, t1: x.ten, tag: <span className="muted sm">{gioHien(x)}</span>, t2: x.viTri ? "Riêng cho " + x.viTri.ten.toLowerCase() : x.coDsDongQuan ? "Ca đóng quán" : "Ca chung" }))} />
            <Ca key={c.id} c={c} viTri={d.viTri} lam={lam} busy={busy} />
            {them && <ThemCa viTri={d.viTri} lam={lam} busy={busy} onDong={() => setThem(false)} onXong={setChon} />}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function Ca({ c, viTri, lam, busy }) {
  const [f, dat] = useForm({ ten: c.ten, gioBatDau: c.gioBatDau, gioKetThuc: c.gioKetThuc, coDsDongQuan: c.coDsDongQuan });
  const [db, setDb] = useState(() => Object.fromEntries(c.dinhBien.map((x) => [x.viTriId + x.loaiNgay, x.soToiThieu])));
  const cu = Object.fromEntries(c.dinhBien.map((x) => [x.viTriId + x.loaiNgay, x.soToiThieu]));
  const dongVt = viTri.filter((v) => (c.viTri ? v.id === c.viTri.id : v.ma !== "CHU_QUAN"));
  const luu = () => lam(async () => {
    const d = {};
    ["ten", "gioBatDau", "gioKetThuc", "coDsDongQuan"].forEach((k) => { if (f[k] !== c[k]) d[k] = f[k]; });
    if (Object.keys(d).length) await http.patch(`/quan-tri/ca-lam-viec/${c.id}`, d);
    const dong = dongVt.flatMap((v) => ["Thường", "Cuối tuần"].filter((l) => db[v.id + l] != null && db[v.id + l] !== cu[v.id + l]).map((l) => ({ caLamViecId: c.id, viTriId: v.id, loaiNgay: l, soToiThieu: db[v.id + l] })));
    if (dong.length) await http.put("/quan-tri/dinh-bien", { dong });
    return true;
  }, "Đã lưu " + c.ten);
  const o = (l) => ({ t: l === "Thường" ? "Thứ Hai – Thứ Năm" : "Thứ Sáu – Chủ nhật", num: 1, r: (v) => <SoLuong nho rong={70} aria-label={`${v.ten}, ${l}`} gt={db[v.id + l]} onDoi={(n) => setDb((s) => ({ ...s, [v.id + l]: n }))} /> });
  return (
    <The tieuDe={c.ten} phu={gioHien(c)} chan={<><span className="grow" /><Nut loai="primary" disabled={busy || !f.ten.trim()} onClick={luu}>Lưu ca</Nut></>}>
      <div className="form-grid">
        <Truong nhan="Tên ca" bb c={4}><Chu gt={f.ten} onDoi={dat("ten")} /></Truong>
        <Truong nhan="Giờ bắt đầu" bb c={4}><Chu type="time" gt={f.gioBatDau} onDoi={dat("gioBatDau")} /></Truong>
        <Truong nhan="Giờ kết thúc" bb c={4} goi="00:00 là nửa đêm"><Chu type="time" gt={f.gioKetThuc} onDoi={dat("gioKetThuc")} /></Truong>
      </div>
      {c.daCoLich && <div className="mt-3"><Nhac>Ca đã có trong lịch. Đổi giờ ca chỉ áp dụng cho lịch lập sau; máy chủ từ chối nếu ảnh hưởng lịch đã công bố.</Nhac></div>}
      <div className="fs mt-6"><div className="fs-t">Định biên tối thiểu theo vị trí</div></div>
      <Bang ds={dongVt} cot={[{ t: "Vị trí", b: 1, r: (v) => v.ten }, o("Thường"), o("Cuối tuần")]} />
      <div className="mt-4"><Tich gt={f.coDsDongQuan} onDoi={dat("coDsDongQuan")}>Ca có danh sách đóng quán do quản lý ca lập</Tich></div>
    </The>
  );
}

function ThemCa({ viTri, lam, busy, onDong, onXong }) {
  const [f, dat] = useForm({ ma: "", ten: "", gioBatDau: "10:00", gioKetThuc: "16:00", viTriId: null, coDsDongQuan: false });
  return (
    <Hop tieuDe="Thêm ca" busy={busy} onDong={onDong} khoa={!f.ma.trim() || !f.ten.trim()} onOk={async () => { const r = await lam(() => http.post("/quan-tri/ca-lam-viec", f), "Đã thêm ca"); if (r) onXong(r.id); return r; }}>
      <div className="form-grid">
        <Truong nhan="Mã ca" bb c={6}><Chu gt={f.ma} onDoi={(v) => dat("ma")(v.toUpperCase())} placeholder="C" /></Truong>
        <Truong nhan="Tên ca" bb c={6}><Chu gt={f.ten} onDoi={dat("ten")} placeholder="Ca C" /></Truong>
        <Truong nhan="Giờ bắt đầu" bb c={6}><Chu type="time" gt={f.gioBatDau} onDoi={dat("gioBatDau")} /></Truong>
        <Truong nhan="Giờ kết thúc" bb c={6}><Chu type="time" gt={f.gioKetThuc} onDoi={dat("gioKetThuc")} /></Truong>
      </div>
      <Truong nhan="Riêng cho vị trí" goi="Bỏ trống nếu là ca chung"><Chon gt={f.viTriId} onDoi={dat("viTriId")} trong="Ca chung" ds={viTri.map((v) => [v.id, v.ten])} /></Truong>
      <Tich gt={f.coDsDongQuan} onDoi={dat("coDsDongQuan")}>Có danh sách đóng quán</Tich>
    </Hop>
  );
}
