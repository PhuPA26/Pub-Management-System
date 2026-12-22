import { useState } from "react";
import { Link } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Bang, Chon, Chu, Dai, DanhSach, Nhac, Nut, Tag, Tai, The, Tich, Tien, Trang, Truong, XacNhan, useForm, useLam, useNgayKd } from "../shell";
import { moTaVoucher } from "../shell/khach";
import { congNgay, ngay, ngayGio, so } from "../shell/tien";

export const meta = { screen: "F1.8.9", api: true };

export default function ScreenF1_8_9() {
  const [chon, setChon] = useState(null);
  const q = useApi(async () => { const [ds, mau, hang] = await Promise.all([http.get("/dot-phat"), http.get("/mau-voucher"), http.get("/hang-thanh-vien")]); return { ds, mau, hang }; }, []);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Đợt phát voucher" tb={tb} ctx="Lọc khách theo điều kiện, bỏ bớt hoặc thêm đích danh từng khách, rồi phát" acts={<Nut loai="primary" icon="plus" onClick={() => setChon("moi")}>Lập đợt phát</Nut>}>
      <Tai q={q}>{(d) => {
        const p = chon === "moi" ? null : d.ds.find((x) => x.id === chon) || d.ds[0];
        return (
          <div className="split">
            <DanhSach chon={p && p.id} onChon={setChon} trong="Chưa có đợt phát nào." ds={d.ds.map((x) => ({ k: x.id, t1: x.soDot, tag: <Tag>{x.trangThai}</Tag>, t2: `${x.mauVoucher.ten}, ${x.trangThai === "Nháp" ? x.khachDuKien.length + " khách thỏa điều kiện" : x.soKhachNhan + " khách đã nhận"}` }))} />
            {p && p.trangThai !== "Nháp" ? <DaPhat p={p} /> : <Soan key={p ? "n" + p.id : "moi"} p={p} d={d} lam={lam} busy={busy} onXong={setChon} />}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function DaPhat({ p }) {
  return (
    <The tieuDe={p.soDot} phu={`${p.mauVoucher.ten}, phát ${ngayGio(p.thoiDiemPhat)}, hạn dùng ${ngay(p.hanDung)}`} tag={<Tag>{p.trangThai}</Tag>}>
      {p.loiNhan && <p className="sm mb-4">Lời nhắn: {p.loiNhan}</p>}
      <Bang gon ds={p.khachNhan} cot={[{ t: "Khách", b: 1, r: (k) => k.hoTen || "Đã xóa tài khoản" }, { t: "Mã voucher", r: (k) => k.maVoucher }]} />
    </The>
  );
}

function Soan({ p, d, lam, busy, onXong }) {
  const homNay = useNgayKd();
  const mau = d.mau.filter((m) => m.nguon === "Đợt phát" && m.dangDung);
  const [f, dat] = useForm(p ? { mau: p.mauVoucher.id, han: p.hanDung, loi: p.loiNhan || "", hang: p.dkHangTuId, chi: p.dkChiTieuTu, ghe: p.dkKhongGheTu ? p.dkKhongGheTu.slice(0, 10) : "" } : { mau: mau[0] ? mau[0].id : null, han: "", loi: "", hang: null, chi: null, ghe: "" });
  const [bo, setBo] = useState([]);
  const [them, setThem] = useState([]);
  const [hop, setHop] = useState(false);
  const han = f.han || (homNay && congNgay(homNay, 30));
  const gui = { mauVoucherId: f.mau, hanDung: han, loiNhan: f.loi.trim() || null, dkHangTuId: f.hang, dkChiTieuTu: f.chi || null, dkKhongGheTu: f.ghe || null };
  const cu = p && { mauVoucherId: p.mauVoucher.id, hanDung: p.hanDung, loiNhan: p.loiNhan, dkHangTuId: p.dkHangTuId, dkChiTieuTu: p.dkChiTieuTu, dkKhongGheTu: p.dkKhongGheTu };
  const doi = !p || JSON.stringify(gui) !== JSON.stringify(cu);
  const loc = p ? p.khachDuKien : [];
  const ds = [...them.filter((k) => !loc.some((x) => x.id === k.id)).map((k) => ({ ...k, dich: true })), ...loc];
  const nhan = ds.filter((k) => !bo.includes(k.id));
  const m = mau.find((x) => x.id === f.mau);
  const luu = async () => { const r = await lam(() => (p ? http.patch("/dot-phat/" + p.id, gui) : http.post("/dot-phat", gui)), (x) => `Đã lưu ${x.soDot}, ${x.khachDuKien.length} khách thỏa điều kiện`); if (r) onXong(r.id); };
  if (!mau.length) return <div className="card"><div className="card-b"><Nhac loai="warning" icon="ticket">Chưa có mẫu voucher nguồn "Đợt phát". <Link to={screenPath("F1.8.8")}>Tạo mẫu voucher</Link> trước.</Nhac></div></div>;
  return (
    <div className="stack-lg">
      <The tieuDe={p ? p.soDot : "Đợt phát mới"} tag={<Tag>Nháp</Tag>} chan={<><span className="grow" /><Nut loai={doi ? "primary" : "secondary"} icon="filter" disabled={busy || !f.mau || !han || !doi} onClick={luu}>{p ? "Lưu và lọc lại" : "Lưu nháp và lọc khách"}</Nut></>}>
        <div className="form-grid">
          <Truong nhan="Mẫu voucher" bb c={5} goi={m && moTaVoucher(m)}><Chon aria-label="Mẫu voucher" gt={f.mau} onDoi={dat("mau")} ds={mau.map((x) => [x.id, `${x.ma}, ${x.ten}`])} /></Truong>
          <Truong nhan="Hạn dùng" bb c={3}><Chu type="date" aria-label="Hạn dùng" min={homNay} gt={han} onDoi={dat("han")} /></Truong>
          <Truong nhan="Lời nhắn cho khách" c={12}><Dai aria-label="Lời nhắn" gt={f.loi} onDoi={dat("loi")} placeholder="Ví dụ: Lâu rồi chưa gặp, quán tặng bạn 10% cho lần ghé tới" /></Truong>
        </div>
        <div className="fs mt-4"><div className="fs-t">Điều kiện lọc khách (bỏ trống là không xét)</div><div className="form-grid">
          <Truong nhan="Hạng từ" c={4}><Chon aria-label="Hạng từ" gt={f.hang} trong="Mọi hạng" onDoi={dat("hang")} ds={d.hang.map((h) => [h.id, h.ten + " trở lên"])} /></Truong>
          <Truong nhan="Chi tiêu 12 tháng từ (đ)" c={4}><Tien aria-label="Chi tiêu từ" gt={f.chi} onDoi={dat("chi")} /></Truong>
          <Truong nhan="Chưa ghé lại từ ngày" c={4}><Chu type="date" aria-label="Chưa ghé lại từ ngày" max={homNay} gt={f.ghe} onDoi={dat("ghe")} /></Truong>
        </div></div>
      </The>
      {p && <The tieuDe={`Khách nhận voucher: ${nhan.length}`} phu="Chỉ tài khoản đã kích hoạt, không bị khóa" chan={<>
        {doi ? <span className="sm warning-t">Điều kiện đã đổi: bấm Lưu và lọc lại trước khi phát.</span> : <span className="sm muted">Danh sách bỏ, thêm đích danh chỉ giữ đến khi rời màn này.</span>}<span className="grow" />
        <Nut loai="primary" icon="send" disabled={busy || doi || !nhan.length} onClick={() => setHop(true)}>Phát cho {nhan.length} khách</Nut></>}>
        <TimKhach onThem={(k) => { setThem((x) => (x.some((y) => y.id === k.id) ? x : [...x, k])); setBo((x) => x.filter((y) => y !== k.id)); }} />
        <div className="row mt-3 mb-4"><Nut nho loai="text" onClick={() => setBo([])}>Chọn tất cả</Nut><Nut nho loai="text" onClick={() => setBo(ds.map((k) => k.id))}>Bỏ chọn tất cả</Nut></div>
        <Bang gon ds={ds} trong="Không có khách nào thỏa điều kiện. Thêm đích danh bằng ô tìm ở trên." lop={(k) => (bo.includes(k.id) ? "off" : "")} cot={[
          { t: "Nhận", r: (k) => <Tich gt={!bo.includes(k.id)} onDoi={(v) => setBo(v ? bo.filter((x) => x !== k.id) : [...bo, k.id])}><span className="sr-only">{k.hoTen}</span></Tich> },
          { t: "Khách", b: 1, r: (k) => <>{k.hoTen}{k.dich && <> <Tag mau="s-info nodot">Thêm đích danh</Tag></>}</> }, { t: "Số điện thoại", r: (k) => k.sdt }, { t: "Hạng", r: (k) => k.hang }, { t: "Chi tiêu 12 tháng", num: 1, r: (k) => so(k.chiTieu12Thang) }, { t: "Ghé gần nhất", r: (k) => ngay(k.lanGheGanNhat) || "Chưa ghé" },
        ]} />
      </The>}
      {hop && <XacNhan tieuDe={"Phát voucher " + p.soDot} moTa={`Phát "${m ? m.ten : ""}" cho ${nhan.length} khách, hạn dùng ${ngay(han)}. Phát rồi không thu lại được.`} nut="Phát voucher" busy={busy} onDong={() => setHop(false)} onOk={() => lam(() => http.post(`/dot-phat/${p.id}/phat`, { khachIds: nhan.map((k) => k.id) }), (r) => `Đã phát voucher cho ${r.soKhachNhan} khách${r.boQua.length ? `. Bỏ qua ${r.boQua.length} khách: ${r.boQua.join("; ")}` : ""}`)} />}
    </div>
  );
}

function TimKhach({ onThem }) {
  const [tk, setTk] = useState("");
  const [kq, setKq] = useState(null);
  const { lam, busy } = useLam();
  const tim = async (e) => { e.preventDefault(); const r = await lam(() => http.get("/khach-hang", { tuKhoa: tk.trim().replace(/^(\d[\d ]+)$/, (s) => s.replace(/ /g, "")), soDong: 10 })); setKq(r ? r.duLieu : []); };
  return (
    <div>
      <form className="row" onSubmit={tim}><Chu className="input grow" aria-label="Tìm khách để thêm" placeholder="Thêm đích danh: nhập số điện thoại, tên hoặc mã thành viên" gt={tk} onDoi={setTk} /><button type="submit" className="btn btn-secondary" disabled={busy || tk.trim().length < 3}>Tìm khách</button></form>
      {kq && <div className="list mt-2">{kq.map((k) => <div className="li" key={k.id}><div className="t1">{k.hoTen || k.sdt}{k.trangThai === "Hoạt động" ? <Nut nho loai="text" icon="plus" onClick={() => { onThem({ ...k, hang: k.hang.ten }); setKq(null); setTk(""); }}>Thêm vào đợt</Nut> : <Tag>{k.trangThai}</Tag>}</div><div className="t2">{k.sdt}, {k.hang.ten}</div></div>)}{!kq.length && <div className="li muted sm">Không tìm thấy khách. Khách cần đăng ký thành viên trước.</div>}</div>}
    </div>
  );
}
