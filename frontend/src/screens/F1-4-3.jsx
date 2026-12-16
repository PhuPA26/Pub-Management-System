import { useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Bang, Chon, Chu, Dai, DanhSach, Nut, SoLuong, Tag, Tai, The, Trang, Truong, XacNhan, useForm, useLam } from "../shell";
import { congNgay, ngay, ngayGio, sl } from "../shell/tien";

/* ?nl=1,5: mở phiếu mới có sẵn nguyên liệu (từ Tồn kho hiện tại) */
export const meta = { screen: "F1.4.3", api: true };
const NHAN = { "Mới": ["Chờ thủ kho", "s-warning"], "Đã đặt hàng": ["Đã đặt hàng", "s-info"], "Đã nhận": ["Đã nhập", "s-success"], "Hủy": ["Đã hủy", "s-neutral"] };
const The_ = ({ tt }) => <Tag mau={NHAN[tt][1]}>{NHAN[tt][0]}</Tag>;

export default function ScreenF1_4_3() {
  const [qs] = useSearchParams();
  const nlSan = (qs.get("nl") || "").split(",").map(Number).filter(Boolean);
  const [chon, setChon] = useState(nlSan.length ? "moi" : null);
  const q = useApi(async () => { const [d, nl, dh] = await Promise.all([http.get("/kho/de-nghi-nhap"), http.get("/kho/nguyen-lieu", { soDong: 200 }), http.get("/he-thong/dong-ho")]); return { ds: d.duLieu, nl: nl.duLieu, nay: dh.bayGio }; }, []);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Phiếu đề nghị nhập hàng" tb={tb} ctx="Căn cứ để thủ kho đặt hàng nhà cung cấp; không làm thay đổi tồn" acts={<Nut loai="primary" icon="plus" onClick={() => setChon("moi")}>Lập đề nghị</Nut>}>
      <Tai q={q}>{(d) => {
        const id = chon || (d.ds[0] && d.ds[0].id);
        return (
          <div className="split">
            <DanhSach chon={id} onChon={setChon} trong="Chưa có đề nghị nào." ds={d.ds.map((x) => ({ k: x.id, t1: x.soPhieu, tag: <The_ tt={x.trangThai} />, t2: `${x.nguoiLap.hoTen} · cần ${ngay(x.ngayCanHang)}` }))} />
            {id === "moi" ? <Soan p={{ ngayCanHang: congNgay(d.nay, 1), ghiChu: "", dong: nlSan.map((n) => ({ nguyenLieuId: n, soLuong: null, ghiChu: "" })) }} nl={d.nl} lam={lam} busy={busy} onXong={setChon} /> : id ? <Phieu key={id} id={id} d={d} lam={lam} busy={busy} /> : <div className="card"><div className="card-b muted">Chưa có đề nghị nào. Bấm Lập đề nghị để bắt đầu.</div></div>}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function Phieu({ id, d, lam, busy }) {
  const navigate = useNavigate();
  const q = useApi(() => http.get(`/kho/de-nghi-nhap/${id}`), [id, d]);
  const [sua, setSua] = useState(false);
  const [huy, setHuy] = useState(false);
  const u = `/kho/de-nghi-nhap/${id}`;
  return (
    <Tai q={q}>{(p) => {
      const duoc = (x) => p.thaoTacDuocPhep.includes(x);
      if (sua) return <Soan p={p} nl={d.nl} lam={lam} busy={busy} onXong={() => setSua(false)} onHuy={() => setSua(false)} />;
      return (
        <The tieuDe={p.soPhieu} phu={`${p.nguoiLap.hoTen} lập ${ngayGio(p.thoiDiemLap)} · cần hàng ${ngay(p.ngayCanHang)}`} tag={<The_ tt={p.trangThai} />}
          chan={p.thaoTacDuocPhep.length ? <>
            {duoc("rutLai") && <Nut loai="text" disabled={busy} onClick={() => lam(() => http.post(u + "/rut-lai"), "Đã rút lại đề nghị")}>Rút lại đề nghị</Nut>}
            {duoc("huy") && <Nut loai="danger-o" onClick={() => setHuy(true)}>Hủy đề nghị</Nut>}<span className="grow" />
            {duoc("sua") && <Nut onClick={() => setSua(true)}>Sửa</Nut>}
            {duoc("daDatHang") && <Nut disabled={busy} onClick={() => lam(() => http.post(u + "/da-dat-hang"), "Đã ghi là đã đặt hàng")}>Đã đặt hàng</Nut>}
            {duoc("lapPhieuNhap") && <Nut loai="primary" icon="package-plus" onClick={() => navigate(screenPath("F1.4.4") + "?deNghi=" + id)}>Lập phiếu nhập từ đề nghị</Nut>}
          </> : null}>
          <Bang khoa="nguyenLieuId" ds={p.dong} cot={[{ t: "Nguyên liệu", b: 1, r: (x) => x.ten }, { t: "Loại", r: (x) => x.loai }, { t: "Tồn khả dụng", num: 1, r: (x) => `${sl(x.tonKhaDung)} ${x.dvtKho}` }, { t: "Lượng cần", num: 1, b: 1, r: (x) => `${sl(x.soLuong)} ${x.dvtKho}` }, { t: "Ghi chú", sm: 1, r: (x) => <>{x.ghiChu}{x.goiY && x.goiY !== x.ghiChu && <span className="sub">{x.goiY}</span>}</> }]} />
          {p.ghiChu && <p className="mt-3 sm"><b>Ghi chú:</b> {p.ghiChu}</p>}
          {p.phieuNhap.length > 0 && <p className="mt-3 sm">Phiếu nhập: {p.phieuNhap.map((x) => x.soPhieu).join(", ")}</p>}
          {huy && <XacNhan tieuDe={"Hủy " + p.soPhieu} lyDo nut="Hủy đề nghị" nguyHiem busy={busy} onDong={() => setHuy(false)} onOk={(lyDo) => lam(() => http.post(u + "/huy", { lyDo }), "Đã hủy đề nghị")} />}
        </The>
      );
    }}</Tai>
  );
}

function Soan({ p, nl, lam, busy, onXong, onHuy }) {
  const [f, dat] = useForm({ ngayCanHang: p.ngayCanHang, ghiChu: p.ghiChu || "", dong: p.dong.map((x) => ({ nguyenLieuId: x.nguyenLieuId, soLuong: x.soLuong, ghiChu: x.ghiChu || "" })) });
  const n = (id) => nl.find((x) => x.id === id) || {};
  const sua = (x, v) => dat("dong")(f.dong.map((y) => (y === x ? { ...y, ...v } : y)));
  const gui = async () => {
    const b = { ngayCanHang: f.ngayCanHang, ghiChu: f.ghiChu.trim() || null, dong: f.dong.map((x) => ({ ...x, ghiChu: x.ghiChu.trim() || null })) };
    const r = await lam(() => (p.id ? http.put(`/kho/de-nghi-nhap/${p.id}`, b) : http.post("/kho/de-nghi-nhap", b)), (x) => "Đã gửi thủ kho " + x.soPhieu);
    if (r) onXong(r.id);
  };
  return (
    <The tieuDe={p.soPhieu || "Đề nghị nhập mới"} chan={<>{onHuy && <Nut loai="text" onClick={onHuy}>Hủy sửa</Nut>}<span className="grow" /><Nut loai="primary" icon="send" disabled={busy || !f.ngayCanHang || !f.dong.length || f.dong.some((x) => !(x.soLuong > 0))} onClick={gui}>{p.id ? "Lưu đề nghị" : "Gửi thủ kho"}</Nut></>}>
      <Truong nhan="Ngày cần hàng" bb><Chu type="date" gt={f.ngayCanHang} onDoi={dat("ngayCanHang")} style={{ width: 180 }} /></Truong>
      <div className="mt-4"><Bang khoa="nguyenLieuId" ds={f.dong} trong="Chọn nguyên liệu ở dưới." cot={[
        { t: "Nguyên liệu", b: 1, r: (x) => n(x.nguyenLieuId).ten }, { t: "Tồn sổ sách", num: 1, r: (x) => `${sl(n(x.nguyenLieuId).tonSoSach)} ${n(x.nguyenLieuId).dvtKho || ""}` },
        { t: "Lượng cần", num: 1, r: (x) => <span className="row" style={{ justifyContent: "flex-end" }}><SoLuong nho aria-label={"Lượng " + n(x.nguyenLieuId).ten} gt={x.soLuong} onDoi={(v) => sua(x, { soLuong: v })} />{n(x.nguyenLieuId).dvtKho}</span> },
        { t: "Ghi chú", r: (x) => <Chu nho aria-label="Ghi chú dòng" gt={x.ghiChu} onDoi={(v) => sua(x, { ghiChu: v })} /> }, { t: "", r: (x) => <Nut nho loai="text" onClick={() => dat("dong")(f.dong.filter((y) => y !== x))}>Bỏ</Nut> },
      ]} /></div>
      <div className="mt-3"><Chon aria-label="Thêm nguyên liệu" style={{ maxWidth: 320 }} gt={null} trong="+ Thêm nguyên liệu…" onDoi={(v) => v && dat("dong")([...f.dong, { nguyenLieuId: v, soLuong: null, ghiChu: "" }])} ds={nl.filter((x) => !f.dong.some((y) => y.nguyenLieuId === x.id)).map((x) => [x.id, `${x.ten} (${x.dvtKho})`])} /></div>
      <div className="mt-4"><Truong nhan="Ghi chú chung"><Dai gt={f.ghiChu} onDoi={dat("ghiChu")} /></Truong></div>
    </The>
  );
}
