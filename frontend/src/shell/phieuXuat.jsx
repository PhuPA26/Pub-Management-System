/* Phiếu xuất dùng chung cho F1.4.5 (trả NCC), F1.4.6 (hủy hỏng), F1.4.7 (hủy hết hạn), F1.4.8 (hủy hàng tươi).
   Cả bốn cùng tài nguyên /kho/phieu-xuat, khác nhau ở loại, người lập, người xác nhận và cách chọn dòng. */
import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chon, Chu, Dai, DanhSach, Nhac, Nut, SoLuong, Tag, Tai, The, Trang, Truong, XacNhan, useForm, useLam } from "./bo";
import { ngay, ngayGio, sl, tien } from "./tien";

/* kieu: { loai, tieuDe, ctx, lap: có quyền lập, nutGui, coNcc, lyDoDong } */
export function ManPhieuXuat({ kieu }) {
  const [qs] = useSearchParams();
  const [chon, setChon] = useState(qs.get("moi") && kieu.lap ? "moi" : Number(qs.get("id")) || null);
  const q = useApi(async () => {
    const [p, ton, ncc] = await Promise.all([http.get("/kho/phieu-xuat", { loai: kieu.loai, soDong: 100 }),
      kieu.lap && !kieu.goiY ? http.get("/kho/ton-kho", { soDong: 200 }) : { duLieu: [] }, kieu.lap && kieu.coNcc ? http.get("/kho/nha-cung-cap", { soDong: 200 }) : { duLieu: [] }]);
    return { ds: p.duLieu, ton: ton.duLieu, ncc: ncc.duLieu.filter((x) => x.dangDung) };
  }, [kieu.loai, kieu.lap], 30);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe={kieu.tieuDe} ctx={kieu.ctx} tb={tb} acts={kieu.lap && <Nut loai="primary" icon="plus" onClick={() => setChon("moi")}>Lập phiếu</Nut>}>
      <Tai q={q}>{(d) => {
        const id = chon || (d.ds[0] && d.ds[0].id);
        return (
          <div className="split">
            <DanhSach chon={id} onChon={setChon} trong="Chưa có phiếu nào." ds={d.ds.map((p) => ({ k: p.id, t1: p.soPhieu, tag: <Tag>{p.trangThai}</Tag>, t2: `${ngayGio(p.thoiDiemLap)} · ${p.nguoiLap ? p.nguoiLap.hoTen : "Hệ thống"} · ${tien(p.tongGiaTri)}` }))} />
            {id === "moi" ? <Soan key="moi" p={{ dong: [], lyDo: "", nhaCungCap: null }} d={d} kieu={kieu} lam={lam} busy={busy} onXong={setChon} /> : id ? <Phieu key={id} id={id} d={d} kieu={kieu} lam={lam} busy={busy} /> : <div className="card"><div className="card-b muted">Chưa có phiếu nào.</div></div>}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

export const cotXuat = (kieu) => [
  { t: "Nguyên liệu", b: 1, r: (x) => x.ten }, kieu.coLo !== false && { t: "Lô · hạn", sm: 1, r: (x) => (x.maLo ? <>{x.maLo}<span className="sub">{ngay(x.hanSuDung)}{x.trangThaiLo && x.trangThaiLo !== "Bình thường" ? " · " + x.trangThaiLo : ""}</span></> : "—") },
  { t: "Số lượng", num: 1, b: 1, r: (x) => `${sl(x.soLuong)} ${x.dvtKho}` }, kieu.goiY === "tuoi" && { t: "Số cân", num: 1, r: (x) => (x.soCanThucTe == null ? "—" : sl(x.soCanThucTe)) }, kieu.goiY === "tuoi" && { t: "Lệch khi cân", num: 1, r: (x) => (x.lechKhiCan == null ? "—" : sl(x.lechKhiCan)) },
  kieu.lyDoDong && { t: "Lý do", sm: 1, r: (x) => x.lyDo }, { t: "Giá trị", num: 1, r: (x) => tien(x.giaTri) },
];

function Phieu({ id, d, kieu, lam, busy }) {
  const q = useApi(() => http.get(`/kho/phieu-xuat/${id}`), [id, d]);
  const [sua, setSua] = useState(false);
  const [hop, setHop] = useState(null);
  const gui = (viec, xong, lyDo) => lam(() => http.post(`/kho/phieu-xuat/${id}/${viec}`, lyDo ? { lyDo } : undefined), xong);
  return (
    <Tai q={q}>{(p) => {
      const duoc = (x) => p.thaoTacDuocPhep.includes(x);
      if (sua) return <Soan p={p} d={d} kieu={kieu} lam={lam} busy={busy} onXong={() => setSua(false)} onHuy={() => setSua(false)} />;
      const ds = cotXuat(kieu);
      return (
        <The tieuDe={p.soPhieu} phu={`${p.nguoiLap ? p.nguoiLap.hoTen : "Hệ thống"} lập ${ngayGio(p.thoiDiemLap)}${p.nhaCungCap ? " · " + p.nhaCungCap.ten : ""}${p.nguoiXacNhan ? ` · ${p.nguoiXacNhan.hoTen} xác nhận ${ngayGio(p.thoiDiemXacNhan)}` : ""}`} tag={<Tag>{p.trangThai}</Tag>}
          chan={p.thaoTacDuocPhep.length ? <>
            {duoc("huy") && <Nut loai="text" onClick={() => setHop("huy")}>Hủy phiếu</Nut>}{duoc("traLai") && <Nut loai="text" onClick={() => setHop("tra-lai")}>Trả lại để sửa</Nut>}
            <span className="grow">{duoc("rutLai") && !duoc("xacNhan") && <span className="sm muted">Đã gửi, chờ xác nhận.</span>}</span>
            {duoc("rutLai") && <Nut disabled={busy} onClick={() => gui("rut-lai", "Đã rút về nháp")}>Rút lại sửa</Nut>}{duoc("sua") && <Nut onClick={() => setSua(true)}>Sửa</Nut>}
            {duoc("gui") && <Nut loai="primary" icon="send" disabled={busy} onClick={() => gui("gui", "Đã gửi, chờ xác nhận")}>Gửi xác nhận</Nut>}
            {duoc("xacNhan") && <Nut loai="primary" icon="check" disabled={busy} onClick={() => setHop("xac-nhan")}>Xác nhận</Nut>}
          </> : p.trangThai === "Chờ xác nhận" ? <span className="sm muted">Chờ quản lý ca xác nhận.</span> : null}>
          {p.traLai.lyDo && p.trangThai === "Nháp" && <div style={{ marginBottom: 16 }}><Nhac loai="warning" icon="undo-2">{p.traLai.nguoi && p.traLai.nguoi.hoTen} trả lại: {p.traLai.lyDo}</Nhac></div>}
          <Bang ds={p.dong} cot={ds} chan={<tr><td colSpan={ds.filter(Boolean).length - 1}>Tổng giá trị</td><td className="num">{tien(p.tongGiaTri)}</td></tr>} />
          {p.lyDo && <p className="sm mt-3"><b>Lý do:</b> {p.lyDo}</p>}
          {hop === "xac-nhan" && <XacNhan tieuDe={"Xác nhận " + p.soPhieu} moTa={`Trừ kho ${p.dong.length} dòng, giá trị ${tien(p.tongGiaTri)}. Món hết nguyên liệu tự tạm ngưng.`} busy={busy} onDong={() => setHop(null)} onOk={() => gui("xac-nhan", (r) => `Đã xác nhận ${p.soPhieu}` + (r.monTamNgung && r.monTamNgung.length ? `. Tạm ngưng: ${r.monTamNgung.map((m) => m.ten || m).join(", ")}` : ""))} />}
          {hop === "huy" && <XacNhan tieuDe={"Hủy " + p.soPhieu} lyDo nut="Hủy phiếu" nguyHiem busy={busy} onDong={() => setHop(null)} onOk={(x) => gui("huy", "Đã hủy " + p.soPhieu, x)} />}
          {hop === "tra-lai" && <XacNhan tieuDe={"Trả lại " + p.soPhieu} lyDo nut="Trả lại" busy={busy} onDong={() => setHop(null)} onOk={(x) => gui("tra-lai", "Đã trả lại người lập", x)} />}
        </The>
      );
    }}</Tai>
  );
}

function Soan({ p, d, kieu, lam, busy, onXong, onHuy }) {
  const g = useApi(() => (kieu.goiY ? http.get("/kho/phieu-xuat/goi-y", { loai: kieu.loai }) : { duLieu: [] }), [kieu.loai]);
  const [f, dat] = useForm({ ncc: p.nhaCungCap ? p.nhaCungCap.id : null, lyDo: p.lyDo || "", dong: p.dong.map((x) => ({ nguyenLieuId: x.nguyenLieuId, maLo: x.maLo, soLuong: x.soLuong, lyDo: x.lyDo || "", soCan: x.soCanThucTe })) });
  const tuoi = kieu.goiY === "tuoi", het = kieu.goiY === "het-han";
  const goiY = g.data ? g.data.duLieu : [];
  const dong = tuoi ? goiY.filter((x) => x.huyTheoSoSach > 0).map((x) => ({ ...x, soCan: (f.dong.find((y) => y.nguyenLieuId === x.nguyenLieuId) || {}).soCan })) : f.dong;
  const n = (id) => d.ton.find((x) => x.nguyenLieuId === id) || {};
  const sua = (x, v) => dat("dong")(f.dong.some((y) => y.nguyenLieuId === x.nguyenLieuId && y.maLo === x.maLo) ? f.dong.map((y) => (y.nguyenLieuId === x.nguyenLieuId && y.maLo === x.maLo ? { ...y, ...v } : y)) : [...f.dong, { nguyenLieuId: x.nguyenLieuId, maLo: null, ...v }]);
  const toiDa = (x) => { const y = n(x.nguyenLieuId); const lo = (y.lo || []).find((l) => l.maLo === x.maLo); return Math.min(lo ? lo.tonLo : Infinity, (y.tonSoSach || 0) - (y.dangGiu || 0)); };
  const du = dong.length > 0 && (tuoi ? dong.every((x) => x.soCan != null) : f.dong.every((x) => x.soLuong > 0 && (!kieu.lyDoDong || x.lyDo.trim()))) && (!kieu.coNcc || f.ncc) && (!kieu.batLyDo || f.lyDo.trim());
  const luu = async (guiLuon) => {
    const b = { lyDo: f.lyDo.trim() || null, ...(kieu.coNcc ? { nhaCungCapId: f.ncc } : {}), dong: dong.map((x) => (tuoi ? { nguyenLieuId: x.nguyenLieuId, soCanThucTe: x.soCan } : { nguyenLieuId: x.nguyenLieuId, maLo: x.maLo || null, soLuong: x.soLuong, lyDo: (x.lyDo || "").trim() || null })) };
    const r = await (p.id ? http.put(`/kho/phieu-xuat/${p.id}`, b) : http.post("/kho/phieu-xuat", { ...b, loai: kieu.loai, gui: guiLuon }));
    const x = p.id && guiLuon ? await http.post(`/kho/phieu-xuat/${p.id}/gui`) : r;
    onXong(x.id);
    return x;
  };
  const luaChon = het ? goiY.filter((x) => !f.dong.some((y) => y.nguyenLieuId === x.nguyenLieuId && y.maLo === x.maLo)).map((x, i) => [i, `${x.ten} · lô ${x.maLo} · ${sl(x.soLuong ?? x.tonLo)} ${x.dvtKho || ""}`, x])
    : d.ton.flatMap((y) => (y.lo.length ? y.lo.map((l) => [y.nguyenLieuId + "|" + l.maLo, `${y.ten} · lô ${l.maLo} · còn ${sl(l.tonLo)} ${y.dvtKho}${l.trangThai !== "Bình thường" ? " · " + l.trangThai : ""}`, { nguyenLieuId: y.nguyenLieuId, maLo: l.maLo, ten: y.ten }]) : y.tonSoSach > 0 ? [[y.nguyenLieuId + "|", `${y.ten} · còn ${sl(y.tonSoSach)} ${y.dvtKho}`, { nguyenLieuId: y.nguyenLieuId, maLo: null, ten: y.ten }]] : []))
      .filter(([, , x]) => !f.dong.some((y) => y.nguyenLieuId === x.nguyenLieuId && (y.maLo || null) === x.maLo));
  const ten = (x) => x.ten || n(x.nguyenLieuId).ten || (goiY.find((y) => y.nguyenLieuId === x.nguyenLieuId) || {}).ten || (p.dong.find((y) => y.nguyenLieuId === x.nguyenLieuId) || {}).ten;
  return (
    <The tieuDe={p.soPhieu || "Phiếu mới"} tag={<Tag>Nháp</Tag>} chan={<>{onHuy && <Nut loai="text" onClick={onHuy}>Hủy sửa</Nut>}<span className="grow" /><Nut disabled={busy || !du} onClick={() => lam(() => luu(false), "Đã lưu nháp")}>Lưu nháp</Nut><Nut loai="primary" icon="send" disabled={busy || !du} onClick={() => lam(() => luu(true), (x) => (x.trangThai === "Đã xác nhận" ? "Đã ghi sổ " : "Đã gửi xác nhận ") + x.soPhieu)}>{kieu.nutGui || "Gửi quản lý ca xác nhận"}</Nut></>}>
      {kieu.coNcc && <Truong nhan="Nhà cung cấp" bb><Chon gt={f.ncc} onDoi={dat("ncc")} ds={d.ncc.map((x) => [x.id, x.ten])} /></Truong>}
      <div className={kieu.coNcc ? "mt-4" : undefined}>
        {tuoi ? <Tai q={g}>{() => <Bang khoa="nguyenLieuId" ds={dong} trong="Không còn hàng tươi nào phải hủy." cot={[
          { t: "Nguyên liệu tươi", b: 1, r: (x) => x.ten }, { t: "Tồn sổ sách", num: 1, r: (x) => `${sl(x.tonSoSach)} ${x.dvtKho}` }, { t: "Đang giữ", num: 1, r: (x) => sl(x.dangGiu) }, { t: "Hủy theo sổ sách", num: 1, b: 1, r: (x) => sl(x.huyTheoSoSach) },
          { t: "Số cân thực tế", num: 1, r: (x) => <SoLuong nho aria-label={"Số cân " + x.ten} gt={x.soCan} onDoi={(v) => sua(x, { soCan: v })} /> }, { t: "Lệch", num: 1, r: (x) => (x.soCan == null ? "" : sl(Math.round((x.soCan - x.huyTheoSoSach) * 1000) / 1000)) }, { t: "Giá trị hủy", num: 1, r: (x) => tien(x.giaTri) },
        ]} />}</Tai> : <>
          <Bang khoa={(x) => x.nguyenLieuId + "|" + x.maLo} ds={f.dong} trong={het ? "Chọn lô hết hạn ở dưới." : "Chọn nguyên liệu ở dưới."} cot={[
            { t: "Nguyên liệu", b: 1, r: ten }, { t: "Lô", sm: 1, r: (x) => x.maLo || "—" }, !het && { t: "Tối đa", num: 1, r: (x) => sl(toiDa(x)) },
            { t: "Số lượng", num: 1, r: (x) => (het ? sl(x.soLuong) : <SoLuong nho aria-label={"Số lượng " + ten(x)} gt={x.soLuong} onDoi={(v) => sua(x, { soLuong: v })} />) },
            kieu.lyDoDong && { t: "Lý do", r: (x) => <Chu nho aria-label={"Lý do " + ten(x)} gt={x.lyDo} onDoi={(v) => sua(x, { lyDo: v })} /> }, { t: "", r: (x) => <Nut nho loai="text" onClick={() => dat("dong")(f.dong.filter((y) => y !== x))}>Bỏ</Nut> },
          ]} />
          {f.dong.some((x) => !het && x.soLuong > toiDa(x)) && <p className="errmsg mt-2">Không xuất quá tồn lô và phần tồn chưa bị giữ cho order.</p>}
          <div className="mt-3"><Chon aria-label="Thêm dòng" style={{ maxWidth: 420 }} gt={null} trong={het ? (luaChon.length ? "+ Chọn lô hết hạn…" : "Không có lô nào hết hạn") : "+ Thêm hàng…"} onDoi={(v) => { const x = luaChon.find((y) => y[0] === v); if (x) dat("dong")([...f.dong, { nguyenLieuId: x[2].nguyenLieuId, maLo: x[2].maLo, ten: x[2].ten, soLuong: het ? x[2].soLuong ?? x[2].tonLo : null, lyDo: "" }]); }} ds={luaChon.map((x) => [x[0], x[1]])} /></div>
        </>}
      </div>
      <div className="mt-4"><Truong nhan={kieu.batLyDo ? "Lý do" : "Ghi chú"} bb={kieu.batLyDo}><Dai gt={f.lyDo} onDoi={dat("lyDo")} /></Truong></div>
    </The>
  );
}
