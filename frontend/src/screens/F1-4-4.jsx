import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chips, Chon, Chu, Dai, DanhSach, Nhac, Nut, SoLuong, Tag, Tai, The, Tien, Trang, Truong, XacNhan, useForm, useLam, useScreen } from "../shell";
import { screenPath } from "../data/bfd";
import { ngay, ngayGio, sl, so, tien } from "../shell/tien";

/* ?deNghi=<id>: lập phiếu nhập từ đề nghị; ?id=<phiếu> */
export const meta = { screen: "F1.4.4", api: true };

export default function ScreenF1_4_4() {
  const { role } = useScreen();
  const kho = role === "kho";
  const [qs] = useSearchParams();
  const dnId = kho ? Number(qs.get("deNghi")) : 0;
  const [chon, setChon] = useState(dnId ? "moi" : Number(qs.get("id")) || null);
  const [cho, setCho] = useState(!kho);
  const q = useApi(async () => {
    const [p, ncc, nl, dn] = await Promise.all([http.get("/kho/phieu-nhap", { choNhanHang: cho || null, soDong: 100 }), kho ? http.get("/kho/nha-cung-cap", { soDong: 200 }) : { duLieu: [] }, http.get("/kho/nguyen-lieu", { soDong: 200 }), dnId ? http.get(`/kho/de-nghi-nhap/${dnId}`) : null]);
    return { ds: p.duLieu, ncc: ncc.duLieu.filter((x) => x.dangDung), nl: nl.duLieu, dn };
  }, [cho, dnId], 30);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Phiếu nhập kho" tb={tb} ctx="Hàng không đạt trả ngay khi giao, không nhập" acts={kho && <Nut loai="primary" icon="plus" onClick={() => setChon("moi")}>Lập phiếu nhập</Nut>}
      toolbar={<Chips gt={cho} onDoi={(v) => { setCho(v); setChon(null); }} ds={[[false, "Tất cả phiếu"], [true, "Chờ bếp, bar nhận"]]} />}>
      <Tai q={q}>{(d) => {
        const id = chon || (d.ds[0] && d.ds[0].id);
        const moi = { nhaCungCap: null, dong: d.dn ? d.dn.dong.map((x) => ({ nguyenLieuId: x.nguyenLieuId, dvtNhap: x.dvtKho, soLuongGiao: x.soLuong, soLuongTraLai: 0, donGia: null })) : [], phieuDeNghiNhap: d.dn && { id: d.dn.id, soPhieu: d.dn.soPhieu }, kiemTra: [] };
        return (
          <div className="stack-lg">
            <div className="split">
              <DanhSach chon={id} onChon={setChon} trong={cho ? "Không có phiếu nào chờ nhận hàng." : "Chưa có phiếu nhập."} ds={d.ds.map((p) => ({ k: p.id, t1: p.soPhieu, tag: <Tag>{p.trangThai}</Tag>, t2: `${p.nhaCungCap.ten}, ${tien(p.tongTien)}, ${ngayGio(p.thoiDiem)}` }))} />
              {id === "moi" ? <Soan p={moi} d={d} lam={lam} busy={busy} onXong={setChon} /> : id ? <Phieu key={id} id={id} d={d} kho={kho} lam={lam} busy={busy} onXong={setChon} /> : <div className="card"><div className="card-b muted">Chọn một phiếu.</div></div>}
            </div>
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function Phieu({ id, d, kho, lam, busy, onXong }) {
  const q = useApi(() => http.get(`/kho/phieu-nhap/${id}`), [id, d]);
  const [ghiChu, setGhiChu] = useState("");
  const nhan = (ketQua) => lam(() => http.post(`/kho/phieu-nhap/${id}/xac-nhan-nhan`, { ketQua, ghiChu: ghiChu.trim() || null }), ketQua === "Đủ" ? "Đã xác nhận nhận đủ hàng" : "Đã báo thủ kho");
  return (
    <Tai q={q}>{(p) => {
      if (p.trangThai === "Nháp" && kho) return <Soan key={p.dong.length + "-" + p.tongTien + "-" + p.kiemTra.length} p={p} d={d} lam={lam} busy={busy} onXong={onXong} />;
      return (
        <The tieuDe={p.soPhieu} phu={`${p.nhaCungCap.ten}, ${p.nguoiLap.hoTen} lập ${ngayGio(p.thoiDiem)}${p.phieuDeNghiNhap ? ", từ " + p.phieuDeNghiNhap.soPhieu : ""}`} tag={<Tag>{p.trangThai}</Tag>}>
          <Bang ds={p.dong} cot={[
            { t: "Nguyên liệu", b: 1, r: (x) => <>{x.ten}{x.ghiChu && <span className="sub">{x.ghiChu}</span>}</> }, { t: "SL giao", num: 1, r: (x) => `${sl(x.soLuongGiao)} ${x.dvtNhap}` }, { t: "Trả lại", num: 1, r: (x) => sl(x.soLuongTraLai) }, { t: "Nhập kho", num: 1, b: 1, r: (x) => `${sl(x.soLuongKho)} ${x.dvtKho}` },
            { t: "Lô, hạn", sm: 1, r: (x) => (x.maLo ? `${x.maLo}, ${ngay(x.hanSuDung)}` : "—") }, kho && { t: "Đơn giá", num: 1, r: (x) => so(x.donGia) }, kho && { t: "Thành tiền", num: 1, r: (x) => so(x.thanhTien) },
          ]} chan={kho ? <tr><td colSpan="6">Tổng giá trị nhập</td><td className="num">{so(p.tongTien)}</td></tr> : null} />
          {kho && p.giaVonSauNhap.length > 0 && <p className="sm mt-4"><b>Giá vốn bình quân sau nhập:</b> {p.giaVonSauNhap.map((g) => { const x = p.dong.find((y) => y.nguyenLieuId === g.nguyenLieuId); return `${x ? x.ten : ""} ${so(Math.round(g.giaVonSau))} đ/${g.dvtKho}`; }).join("; ")}.</p>}
          {p.phieuDieuChinh.length > 0 && <p className="sm mt-4"><b>Phiếu điều chỉnh:</b> {p.phieuDieuChinh.map((x) => `${x.soPhieu} (${x.trangThai.toLowerCase()}): ${x.lyDo}`).join("; ")}</p>}
          <h4 className="mt-4">Bếp, bar nhận hàng <Tag>{p.nhanHang.trangThai}</Tag></h4>
          {p.dong.some((x) => x.soLuongTraLai > 0) && <p className="sm mt-2"><b>Lý do trả lại:</b> {p.dong.filter((x) => x.soLuongTraLai > 0).map((x) => `${x.ten}: ${x.lyDoTraLai || "chưa ghi"}`).join("; ")}</p>}
          {p.nhanHang.lan.map((l, i) => <p className="sm mt-2" key={i}>{l.nguoi.hoTen}, {ngayGio(l.thoiDiem)}, {l.ketQua}{l.ghiChu ? ": " + l.ghiChu : ""}</p>)}
          {p.nhanHang.trangThai === "Báo thiếu/hỏng" && <Nhac loai="warning" icon="alert-circle">Ghi sai số lượng: lập <Link to={screenPath("F1.4.15")}>phiếu điều chỉnh F1.4.15</Link>. Hàng hỏng: lập <Link to={screenPath("F1.4.5")}>phiếu trả nhà cung cấp F1.4.5</Link>.</Nhac>}
          {p.thaoTacDuocPhep.includes("xacNhanNhan") && <div className="stack mt-3"><p className="sm">Kiểm số lượng tại trạm rồi xác nhận. Thiếu hoặc hỏng thì ghi rõ để thủ kho xử lý.</p><Dai gt={ghiChu} onDoi={setGhiChu} aria-label="Ghi chú nhận hàng" placeholder="Ví dụ: thiếu 2 lon Coca-Cola" /><div className="row"><Nut loai="danger-o" disabled={busy || !ghiChu.trim()} onClick={() => nhan("Thiếu hoặc hỏng")}>Báo thiếu hoặc hỏng</Nut><Nut loai="primary" icon="check" disabled={busy} onClick={() => nhan("Đủ")}>Đã nhận đủ</Nut></div></div>}
        </The>
      );
    }}</Tai>
  );
}

function Soan({ p, d, lam, busy, onXong }) {
  const [f, dat] = useForm({ ncc: p.nhaCungCap ? p.nhaCungCap.id : null, soPhieuGiao: p.soPhieuGiao || "", ghiChu: p.ghiChu || "", dong: p.dong.map((x, i) => ({ k: i, id: x.id, nguyenLieuId: x.nguyenLieuId, dvtNhap: x.dvtNhap, soLuongGiao: x.soLuongGiao, soLuongTraLai: x.soLuongTraLai, lyDoTraLai: x.lyDoTraLai || "", donGia: x.donGia, maLo: x.maLo || "", hanSuDung: x.hanSuDung || "" })) });
  const [xoa, setXoa] = useState(false);
  const n = (id) => d.nl.find((x) => x.id === id) || { quyDoi: [] };
  const sua = (x, v) => dat("dong")(f.dong.map((y) => (y === x ? { ...y, ...v } : y)));
  const heSo = (x) => { const y = n(x.nguyenLieuId).quyDoi.find((z) => z.dvtNhap === x.dvtNhap); return y ? y.heSo : 1; };
  const han = (x) => n(x.nguyenLieuId).loai === "Có hạn sử dụng";
  const nhap = (x) => (x.soLuongGiao || 0) - (x.soLuongTraLai || 0);
  const tong = f.dong.reduce((s, x) => s + Math.round(nhap(x) * (x.donGia || 0)), 0);
  const du = f.ncc && f.dong.length > 0 && f.dong.every((x) => x.soLuongGiao > 0 && x.donGia != null);
  const thieuLo = f.dong.filter((x) => nhap(x) > 0 && han(x) && (!x.maLo.trim() || !x.hanSuDung));
  const thieuLyDo = f.dong.filter((x) => x.soLuongTraLai > 0 && !x.lyDoTraLai.trim());
  const luu = async () => {
    const b = { nhaCungCapId: f.ncc, phieuDeNghiNhapId: p.phieuDeNghiNhap ? p.phieuDeNghiNhap.id : null, soPhieuGiao: f.soPhieuGiao.trim() || null, ghiChu: f.ghiChu.trim() || null,
      dong: f.dong.map((x) => ({ ...(x.id ? { id: x.id } : {}), nguyenLieuId: x.nguyenLieuId, dvtNhap: x.dvtNhap, soLuongGiao: x.soLuongGiao, soLuongTraLai: x.soLuongTraLai || 0, lyDoTraLai: x.lyDoTraLai.trim() || null, donGia: x.donGia, maLo: nhap(x) > 0 && han(x) && x.maLo.trim() ? x.maLo : null, hanSuDung: nhap(x) > 0 && han(x) && x.hanSuDung ? x.hanSuDung : null })) };
    const r = await (p.id ? http.put(`/kho/phieu-nhap/${p.id}`, b) : http.post("/kho/phieu-nhap", b));
    onXong(r.id);
    return r;
  };
  return (
    <The tieuDe={p.soPhieu || "Phiếu nhập mới"} phu={p.phieuDeNghiNhap && "Từ đề nghị " + p.phieuDeNghiNhap.soPhieu} tag={<Tag>Nháp</Tag>}
      chan={<>{p.id && <Nut loai="text" onClick={() => setXoa(true)}>Xóa nháp</Nut>}<span className="grow" /><Nut disabled={busy || !du} onClick={() => lam(luu, "Đã lưu nháp")}>Lưu nháp</Nut><Nut loai="primary" icon="save" disabled={busy || !du || thieuLo.length > 0 || thieuLyDo.length > 0} onClick={() => lam(async () => { const r = await luu(); return http.post(`/kho/phieu-nhap/${r.id}/nhap-kho`); }, (r) => `Đã nhập kho ${r.soPhieu}` + (r.monMoBan && r.monMoBan.length ? `. Mở bán lại: ${r.monMoBan.map((m) => m.ten).join(", ")}` : ""))}>Nhập kho</Nut></>}>
      <div className="form-grid"><Truong nhan="Nhà cung cấp" bb c={6}><Chon gt={f.ncc} onDoi={dat("ncc")} ds={d.ncc.map((x) => [x.id, x.ten])} /></Truong><Truong nhan="Số phiếu giao của nhà cung cấp" c={6}><Chu gt={f.soPhieuGiao} onDoi={dat("soPhieuGiao")} /></Truong></div>
      <div className="stack mt-4">
        {f.dong.map((x) => {
          const y = n(x.nguyenLieuId);
          return (
            <div className="card" key={x.k}><div className="card-b">
              <div className="row between"><b>{y.ten}</b><span className="row sm"><span className="muted">nhập {sl(nhap(x) * heSo(x))} {y.dvtKho}</span><b>{tien(Math.round(nhap(x) * (x.donGia || 0)))}</b><Nut nho loai="text" onClick={() => dat("dong")(f.dong.filter((z) => z !== x))}>Bỏ</Nut></span></div>
              <div className="form-grid mt-2">
                <Truong nhan="Đơn vị nhập" c={2}><Chon nho gt={x.dvtNhap} onDoi={(v) => sua(x, { dvtNhap: v })} ds={[y.dvtKho, ...y.quyDoi.map((z) => z.dvtNhap)].filter(Boolean).map((z) => [z, z])} /></Truong>
                <Truong nhan="SL giao" bb c={2}><SoLuong rong="100%" gt={x.soLuongGiao} onDoi={(v) => sua(x, { soLuongGiao: v })} /></Truong>
                <Truong nhan="SL trả lại" c={2}><SoLuong rong="100%" gt={x.soLuongTraLai} onDoi={(v) => sua(x, { soLuongTraLai: v })} /></Truong>
                {x.soLuongTraLai > 0 && <Truong nhan="Lý do trả lại" bb c={4}><Chu gt={x.lyDoTraLai} onDoi={(v) => sua(x, { lyDoTraLai: v })} /></Truong>}
                <Truong nhan={"Đơn giá / " + x.dvtNhap} bb c={2}><Tien gt={x.donGia} onDoi={(v) => sua(x, { donGia: v })} /></Truong>
                {han(x) && <Truong nhan="Mã lô" bb c={2}><Chu gt={x.maLo} onDoi={(v) => sua(x, { maLo: v.toUpperCase() })} /></Truong>}
                {han(x) && <Truong nhan="Hạn sử dụng" bb c={2}><Chu type="date" gt={x.hanSuDung} onDoi={(v) => sua(x, { hanSuDung: v })} /></Truong>}
              </div>
            </div></div>
          );
        })}
        <Chon aria-label="Thêm dòng nhập" style={{ maxWidth: 320 }} gt={null} trong="+ Thêm dòng nhập…" onDoi={(v) => v && dat("dong")([...f.dong, { k: Math.max(0, ...f.dong.map((z) => z.k)) + 1, nguyenLieuId: v, dvtNhap: (n(v).quyDoi[0] || {}).dvtNhap || n(v).dvtKho, soLuongGiao: null, soLuongTraLai: 0, lyDoTraLai: "", donGia: null, maLo: "", hanSuDung: "" }])} ds={d.nl.map((x) => [x.id, x.ten])} />
      </div>
      {thieuLo.length > 0 && <div className="mt-4"><Nhac loai="warning" icon="alert-circle">Hàng có hạn sử dụng phải có mã lô và hạn dùng mới nhập kho được: {thieuLo.map((x) => n(x.nguyenLieuId).ten).join(", ")}.</Nhac></div>}
      {thieuLyDo.length > 0 && <Nhac loai="warning" icon="alert-circle">Nhập lý do cho dòng bị trả trước khi nhập kho: {thieuLyDo.map((x) => n(x.nguyenLieuId).ten).join(", ")}.</Nhac>}
      {p.kiemTra.map((x, i) => <p className="errmsg mt-2" key={i}>{x.message}</p>)}
      <div className="totals mt-4"><div className="ln sum"><span>Tổng giá trị nhập</span><span>{tien(tong)}</span></div></div>
      <div className="mt-3"><Truong nhan="Ghi chú"><Dai gt={f.ghiChu} onDoi={dat("ghiChu")} /></Truong></div>
      {xoa && <XacNhan tieuDe={"Xóa nháp " + p.soPhieu} nut="Xóa" nguyHiem busy={busy} onDong={() => setXoa(false)} onOk={async () => { const r = await lam(() => http.del(`/kho/phieu-nhap/${p.id}`), "Đã xóa nháp"); if (r) onXong(null); return r; }} />}
    </The>
  );
}
