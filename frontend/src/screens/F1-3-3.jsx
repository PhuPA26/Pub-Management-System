import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chon, Chu, DanhSach, Nut, Tag, Tai, The, Tien, Trang, Truong, XacNhan, useForm, useLam, useScreen } from "../shell";
import { congNgay, gio, ngay, ngayGio, sl, tien } from "../shell/tien";

/* /man-hinh/F1-3-3?mon=<id>: mở phiếu mới có sẵn món */
export const meta = { screen: "F1.3.3", api: true };

export default function ScreenF1_3_3() {
  const { role } = useScreen();
  const chu = role === "chuquan";
  const [qs] = useSearchParams();
  const [chon, setChon] = useState(qs.get("mon") && chu ? "moi" : null);
  const q = useApi(async () => {
    const [p, mon, dh] = await Promise.all([http.get("/thuc-don/phieu-ban-hanh-gia"), http.get("/thuc-don/mon", { soDong: 200 }), http.get("/he-thong/dong-ho")]);
    return { ds: p.duLieu, mon: mon.duLieu, nay: dh.bayGio };
  }, []);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Phiếu ban hành giá bán" tb={tb} ctx="Giá cũ không bị sửa; mỗi lần đổi giá là một phiếu mới có giờ hiệu lực" acts={chu && <Nut loai="primary" icon="plus" onClick={() => setChon("moi")}>Lập phiếu mới</Nut>}>
      <Tai q={q}>{(d) => {
        const id = chon === "moi" ? "moi" : chon || (d.ds[0] && d.ds[0].id);
        return (
          <div className="split">
            <DanhSach chon={id} onChon={setChon} trong="Chưa có phiếu nào." ds={d.ds.map((p) => ({ k: p.id, t1: p.soPhieu, tag: <Tag mau={p.trangThai === "Đã ban hành" && p.hieuLucTu > d.nay ? "s-info" : undefined}>{p.trangThai === "Đã ban hành" && p.hieuLucTu > d.nay ? "Sắp hiệu lực" : p.trangThai}</Tag>, t2: `Hiệu lực ${gio(p.hieuLucTu)} ${ngay(p.hieuLucTu)} · ${p.soMon} món` }))} />
            {id === "moi" ? <Soan d={d} p={{ soPhieu: "Phiếu mới", hieuLucTu: congNgay(d.nay, 1) + " 06:00:00", dong: d.mon.filter((m) => m.id === Number(qs.get("mon"))).map((m) => ({ monId: m.id, giaMoi: null })) }} lam={lam} busy={busy} onXong={setChon} /> : id ? <Phieu key={id} id={id} d={d} chu={chu} lam={lam} busy={busy} onXong={setChon} /> : <div className="card"><div className="card-b muted">Chưa có phiếu ban hành giá.</div></div>}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

const chenh = (cu, moi) => (cu && moi ? (moi > cu ? "+" : "") + sl(Math.round(((moi - cu) * 1000) / cu) / 10) + "%" : "—");

function Phieu({ id, d, chu, ...r }) {
  const q = useApi(() => http.get(`/thuc-don/phieu-ban-hanh-gia/${id}`), [id, d]);
  return (
    <Tai q={q}>{(p) => (p.trangThai === "Nháp" && chu ? <Soan p={p} d={d} {...r} /> : (
      <The tieuDe={p.soPhieu} phu={`${p.nguoiLap.hoTen} lập ${ngayGio(p.taoLuc)} · hiệu lực từ ${gio(p.hieuLucTu)} ${ngay(p.hieuLucTu)}`} tag={<Tag>{p.trangThai}</Tag>}>
        {p.lyDo && <p className="sm"><b>Lý do:</b> {p.lyDo}</p>}
        <div className="mt-3"><Bang ds={p.dong} cot={[{ t: "Món", b: 1, r: (x) => `${x.ma} ${x.ten}` }, { t: "Đơn vị", r: (x) => x.donViBan }, { t: "Giá trong phiếu", num: 1, b: 1, r: (x) => tien(x.giaMoi) }, { t: "Giá hiện hành", num: 1, r: (x) => (x.giaHienHanh == null ? "—" : tien(x.giaHienHanh)) }]} /></div>
        <p className="hint mt-3">Phiếu đã ban hành không sửa được. Hóa đơn lấy giá của phiếu có hiệu lực tại giờ gọi món.</p>
      </The>
    ))}</Tai>
  );
}

function Soan({ p, d, lam, busy, onXong }) {
  const [f, dat] = useForm({ ngay: p.hieuLucTu.slice(0, 10), gio: gio(p.hieuLucTu), lyDo: p.lyDo || "", dong: p.dong.map((x) => ({ monId: x.monId, gia: x.giaMoi })) });
  const [hop, setHop] = useState(null);
  const u = "/thuc-don/phieu-ban-hanh-gia";
  const luu = async () => {
    const b = { hieuLucTu: `${f.ngay} ${f.gio}:00`, lyDo: f.lyDo.trim() || null, dong: f.dong };
    const r = await (p.id ? http.put(`${u}/${p.id}`, b) : http.post(u, b));
    onXong(r.id);
    return r;
  };
  const du = f.dong.length > 0 && f.dong.every((x) => x.gia > 0);
  const mon = (id) => d.mon.find((m) => m.id === id) || {};
  return (
    <The tieuDe={p.soPhieu} tag={<Tag>Nháp</Tag>} chan={<>{p.id && <Nut loai="text" onClick={() => setHop("xoa")}>Xóa nháp</Nut>}<span className="grow" /><Nut disabled={busy || !du} onClick={() => lam(luu, "Đã lưu nháp")}>Lưu nháp</Nut><Nut loai="primary" icon="stamp" disabled={busy || !du || !f.lyDo.trim()} onClick={() => setHop("bh")}>Ban hành phiếu</Nut></>}>
      <div className="form-grid">
        <Truong nhan="Hiệu lực từ ngày" bb c={4}><Chu type="date" gt={f.ngay} onDoi={dat("ngay")} /></Truong><Truong nhan="Giờ" bb c={2}><Chu type="time" gt={f.gio} onDoi={dat("gio")} /></Truong>
        <Truong nhan="Lý do" bb c={6}><Chu gt={f.lyDo} onDoi={dat("lyDo")} placeholder="Ví dụ: giá nhập mực tăng" /></Truong>
      </div>
      <h3 className="mt-4">Các món đổi giá</h3>
      <div className="mt-2"><Bang khoa="monId" ds={f.dong} trong="Chọn món ở dưới để thêm vào phiếu." cot={[
        { t: "Món", b: 1, r: (x) => `${mon(x.monId).ma || ""} ${mon(x.monId).ten || ""}` }, { t: "Đơn vị", r: (x) => mon(x.monId).donViBan }, { t: "Giá hiện hành", num: 1, r: (x) => (mon(x.monId).giaHienHanh == null ? "Chưa có" : tien(mon(x.monId).giaHienHanh)) },
        { t: "Giá mới", num: 1, r: (x) => <Tien nho rong={120} aria-label={"Giá mới " + mon(x.monId).ten} gt={x.gia} onDoi={(v) => dat("dong")(f.dong.map((y) => (y.monId === x.monId ? { ...y, gia: v } : y)))} /> },
        { t: "Chênh lệch", num: 1, r: (x) => chenh(mon(x.monId).giaHienHanh, x.gia) }, { t: "", r: (x) => <Nut nho loai="text" onClick={() => dat("dong")(f.dong.filter((y) => y.monId !== x.monId))}>Bỏ</Nut> },
      ]} /></div>
      <div className="mt-3" style={{ maxWidth: 340 }}><Chon aria-label="Thêm món" gt={null} trong="+ Thêm món vào phiếu…" onDoi={(v) => v && dat("dong")([...f.dong, { monId: v, gia: null }])} ds={d.mon.filter((m) => !f.dong.some((x) => x.monId === m.id)).map((m) => [m.id, `${m.ma} ${m.ten}${m.giaHienHanh == null ? " (chưa có giá)" : ""}`])} /></div>
      {hop === "xoa" && <XacNhan tieuDe={"Xóa nháp " + p.soPhieu} nut="Xóa" nguyHiem busy={busy} onDong={() => setHop(null)} onOk={async () => { const r = await lam(() => http.del(`${u}/${p.id}`), "Đã xóa nháp"); if (r) onXong(null); return r; }} />}
      {hop === "bh" && <XacNhan tieuDe="Ban hành phiếu giá" moTa={`${f.dong.length} món đổi giá từ ${f.gio} ngày ${ngay(f.ngay)}. Ban hành xong không sửa được.`} nut="Ban hành" busy={busy} onDong={() => setHop(null)} onOk={() => lam(async () => { const r = await luu(); return http.post(`${u}/${r.id}/ban-hanh`, { lyDo: f.lyDo.trim() }); }, (r) => "Đã ban hành " + r.soPhieu)} />}
    </The>
  );
}
