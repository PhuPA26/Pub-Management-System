import { useState } from "react";
import { useLocation } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Chips, Chon, Chu, Dai, DanhSach, Icon, Nut, Tag, Tai, The, Trang, Truong, XacNhan, useForm, useLam, useNgayKd, useScreen } from "../shell";
import { congNgay, ngay, ngayGio, thuHai, thuNgan } from "../shell/tien";

export const meta = { screen: "F1.6.5", api: true };
const tenCa = (c) => `Ca ${c.ca}, ${thuNgan(c.ngay)} ${ngay(c.ngay).slice(0, 5)}${c.khuVuc ? ", " + c.khuVuc : ""}${c.vaiThuNgan || c.vai ? ", " + (c.vaiThuNgan || c.vai) : ""}`;

export default function ScreenF1_6_5() {
  const { role } = useScreen();
  const { hash } = useLocation();
  const ql = role === "quanly" || role === "chuquan";
  const [loc, setLoc] = useState(ql ? "Chờ duyệt" : "");
  const [chon, setChon] = useState(hash === "#lap" ? "moi" : null);
  const q = useApi(() => http.get("/nhan-vien/doi-ca"), [], 30);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Phiếu đổi ca" tb={tb} ctx="Người nhận phải cùng vị trí và đồng ý trước, rồi quản lý ca duyệt" acts={<>{ql && <Nut icon="user-x" onClick={() => setChon("thay")}>Xếp người thay</Nut>}{role !== "chuquan" && <Nut loai="primary" icon="plus" onClick={() => setChon("moi")}>Xin đổi ca</Nut>}</>}
      toolbar={<Chips gt={loc} onDoi={setLoc} ds={[["", "Tất cả"], ["Chờ người nhận", "Chờ người nhận"], ["Chờ duyệt", "Chờ duyệt"], ["Đã duyệt", "Đã duyệt"], ["Từ chối", "Từ chối"], ["Đã rút", "Đã rút"]].map(([k, t]) => [k, t, q.data ? q.data.duLieu.filter((p) => !k || p.trangThai === k).length : null])} />}>
      <Tai q={q}>{(d) => {
        const ds = d.duLieu.filter((p) => !loc || p.trangThai === loc);
        const p = d.duLieu.find((x) => x.id === chon) || ds[0];
        return (
          <div className="split">
            <DanhSach chon={chon === "moi" || chon === "thay" ? null : p && p.id} onChon={setChon} trong="Không có phiếu nào." ds={ds.map((x) => ({ k: x.id, t1: x.caXin.nhanVien.hoTen, tag: <Tag mau={x.trangThai.startsWith("Chờ") ? "s-warning" : undefined}>{x.trangThai}</Tag>, t2: `${tenCa(x.caXin)} → ${x.nguoiNhan.hoTen}` }))} />
            {chon === "moi" || chon === "thay" ? (chon === "moi" ? <Lap lam={lam} busy={busy} onXong={(id) => { setLoc(""); setChon(id); }} /> : <Thay lam={lam} busy={busy} onXong={(id) => { setLoc(""); setChon(id); }} />) : p ? <Phieu key={p.id} p={p} lam={lam} busy={busy} /> : <div className="card"><div className="card-b muted">Không có phiếu nào.</div></div>}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function Phieu({ p, lam, busy }) {
  const [hop, setHop] = useState(null);
  const duoc = (t) => p.thaoTacDuocPhep.includes(t);
  const goi = (h, xong, body) => lam(() => http.post(`/nhan-vien/doi-ca/${p.id}/${h}`, body), xong);
  const Muc = ({ ok, children }) => <div className="ci"><Icon name={ok ? "check-circle-2" : "alert-triangle"} className={ok ? "success-t" : "danger-t"} /><span className="grow">{children}</span></div>;
  return (
    <The tieuDe={p.soPhieu} phu={"Lập " + ngayGio(p.thoiDiemLap)} tag={<Tag mau={p.trangThai.startsWith("Chờ") ? "s-warning" : undefined}>{p.trangThai}</Tag>}
      chan={p.thaoTacDuocPhep.length ? <>
        {duoc("tuChoi") && <Nut loai="danger-o" onClick={() => setHop("tu-choi")}>Từ chối</Nut>}{duoc("tuChoiNhan") && <Nut loai="danger-o" onClick={() => setHop("tu-choi-nhan")}>Không nhận</Nut>}{duoc("rutLai") && <Nut loai="text" disabled={busy} onClick={() => goi("rut-lai", "Đã rút phiếu")}>Rút lại phiếu</Nut>}<span className="grow" />
        {duoc("gui") && <Nut loai="primary" icon="send" disabled={busy} onClick={() => goi("gui", "Đã gửi người nhận")}>Gửi đề nghị</Nut>}{duoc("dongY") && <Nut loai="primary" icon="check" disabled={busy} onClick={() => goi("dong-y", "Đã đồng ý, chờ quản lý ca duyệt")}>Đồng ý nhận ca</Nut>}{duoc("duyet") && <Nut loai="primary" icon="check" disabled={busy} onClick={() => goi("duyet", "Đã duyệt, lịch ca được cập nhật")}>Duyệt đổi ca</Nut>}</> : null}>
      <div className="grid" style={{ gridTemplateColumns: "1fr 40px 1fr", alignItems: "center" }}>
        {[[p.caXin.nhanVien, "NGƯỜI XIN ĐỔI", p.caXin, p.caNhanLai], null, [p.nguoiNhan, "NGƯỜI NHẬN", p.caNhanLai, p.caXin]].map((x, i) => !x ? <div className="center" key={i}><Icon name="arrow-left-right" /></div> : (
          <div className="card" key={i}><div className="card-b"><div className="cap muted b">{x[1]}</div><h3 className="mt-2">{x[0].hoTen}</h3>
            {x[2] && <p className="mt-3"><Tag mau="s-neutral nodot">Bỏ: {tenCa(x[2])}</Tag></p>}{x[3] && <p className="mt-2"><Tag mau="s-info nodot">Nhận: {tenCa(x[3])}</Tag></p>}</div></div>))}
      </div>
      <p className="mt-4"><b>Lý do:</b> {p.lyDo}</p>
      {p.lyDoTuChoi && <p className="mt-2 danger-t"><b>Lý do từ chối:</b> {p.lyDoTuChoi}</p>}
      <div className="checklist sm mt-4">
        {p.trangThai !== "Đã duyệt" && <><Muc ok={p.kiemTra.cungViTri}>{p.kiemTra.cungViTri ? "Cùng vị trí" : "Khác vị trí"}</Muc><Muc ok={!p.kiemTra.trungCa}>{p.kiemTra.trungCa ? "Sau khi đổi sẽ trùng ca" : "Không trùng ca"}</Muc></>}
        {p.quanLyXep ? <Muc ok>{p.caXin.nhanVien.hoTen} báo nghỉ, {p.quanLyXep.hoTen} xếp người thay {ngayGio(p.thoiDiemDuyet)}</Muc> : <><Muc ok={!!p.thoiDiemDongY}>{p.thoiDiemDongY ? `Người nhận đồng ý ${ngayGio(p.thoiDiemDongY)}` : "Người nhận chưa đồng ý"}</Muc>
        {p.nguoiDuyet && <Muc ok={p.trangThai === "Đã duyệt"}>{p.nguoiDuyet.hoTen} {p.trangThai === "Đã duyệt" ? "duyệt" : "từ chối"} {ngayGio(p.thoiDiemDuyet)}</Muc>}</>}
      </div>
      {hop && <XacNhan tieuDe="Từ chối đổi ca" lyDo nut="Từ chối" busy={busy} onDong={() => setHop(null)} onOk={(lyDo) => goi(hop, "Đã từ chối", { lyDo })} />}
    </The>
  );
}

/* QT-NV-05: nhân viên báo nghỉ đột xuất, quản lý ca gọi được người thay thì đổi lịch ngay, kể cả khi ca đã bắt đầu */
function Thay({ lam, busy, onXong }) {
  const homNay = useNgayKd();
  const [f, dat] = useForm({ ngay: "", ca: null, thay: null, lyDo: "" });
  const kd = f.ngay || homNay;
  const q = useApi(() => (kd ? http.get("/nhan-vien/thay-ca", { ngay: kd }) : null), [kd]);
  const x = q.data && q.data.find((c) => c.ca.phanCaId === f.ca);
  return (
    <The tieuDe="Xếp người thay khi báo nghỉ" lop="card-b stack" chan={<><span className="grow" /><Nut loai="primary" icon="check" disabled={busy || !x || !f.thay || !f.lyDo.trim()} onClick={async () => { const r = await lam(() => http.post("/nhan-vien/thay-ca", { phanCaId: f.ca, nguoiThayId: f.thay, lyDo: f.lyDo.trim() }), (p) => `Đã đổi lịch: ${p.nguoiNhan.hoTen} làm thay ${p.caXin.nhanVien.hoTen}`); if (r) onXong(r.id); }}>Lưu và đổi lịch</Nut></>}>
      <Truong nhan="Ngày" bb><Chu type="date" aria-label="Ngày nghỉ" gt={kd} onDoi={(v) => { dat("ngay")(v); dat("ca")(null); dat("thay")(null); }} /></Truong>
      <Tai q={q}>{(d) => <>
        <Truong nhan="Người báo nghỉ" bb goi={d.length ? "Chỉ hiện ca chưa hết giờ mà người làm chưa chấm công vào." : "Ngày này không còn ca nào báo nghỉ được."}><Chon aria-label="Người báo nghỉ" gt={f.ca} onDoi={(v) => { dat("ca")(v); dat("thay")(null); }} ds={d.map((c) => [c.ca.phanCaId, `${c.ca.nhanVien.hoTen}, ${c.ca.viTri.toLowerCase()}, ${tenCa(c.ca)}`])} /></Truong>
        <Truong nhan="Người vào thay" bb goi={x && !x.nguoiRanh.length ? "Không có người cùng vị trí nào rảnh ca này." : "Gọi hỏi trước, người đó nhận lời rồi mới ghi."}><Chon aria-label="Người vào thay" gt={f.thay} onDoi={dat("thay")} ds={(x ? x.nguoiRanh : []).map((n) => [n.id, n.hoTen])} /></Truong>
        <Truong nhan="Lý do nghỉ" bb><Dai gt={f.lyDo} onDoi={dat("lyDo")} /></Truong>
        <p className="hint">Lịch đổi ngay, người thay giữ đúng vai và khu vực của người nghỉ. Cả hai nhận thông báo.</p>
      </>}</Tai>
    </The>
  );
}

function Lap({ lam, busy, onXong }) {
  const homNay = useNgayKd();
  const [f, dat] = useForm({ ca: null, nhan: null, lai: null, lyDo: "" });
  const ca = useApi(async () => {
    if (!homNay) return null;
    const t = thuHai(homNay);
    const [a, b] = await Promise.all([t, congNgay(t, 7)].map((tuan) => http.get("/nhan-vien/cua-toi/lich-ca", { tuan })));
    const dh = await http.get("/he-thong/dong-ho");
    return [...a.duLieu, ...b.duLieu].flatMap((n) => n.ca.map((c) => ({ ...c, ngay: n.ngay }))).filter((c) => `${c.ngay} ${c.gioBatDau}` > dh.bayGio);
  }, [homNay]);
  const chon = useApi(() => (f.ca ? http.get("/nhan-vien/doi-ca/lua-chon", { phanCaXinId: f.ca }) : { nguoiNhan: [] }), [f.ca]);
  const nhan = chon.data && chon.data.nguoiNhan.find((x) => x.nhanVien.id === f.nhan);
  return (
    <The tieuDe="Xin đổi ca" lop="card-b stack" chan={<><span className="grow" /><Nut loai="primary" icon="send" disabled={busy || !f.ca || !nhan || !f.lyDo.trim()} onClick={async () => { const r = await lam(() => http.post("/nhan-vien/doi-ca", { phanCaXinId: f.ca, ...(f.lai ? { phanCaNhanId: f.lai } : { nguoiNhanId: f.nhan }), lyDo: f.lyDo.trim() }), (p) => `Đã gửi ${p.soPhieu}, chờ ${p.nguoiNhan.hoTen} đồng ý`); if (r) onXong(r.id); }}>Gửi đề nghị</Nut></>}>
      <Tai q={ca}>{(d) => <>
        <Truong nhan="Ca xin đổi" bb goi={d.length ? "Chỉ hiện ca chưa bắt đầu trong lịch đã công bố." : "Bạn không có ca nào sắp tới trong lịch đã công bố."}><Chon aria-label="Ca xin đổi" gt={f.ca} onDoi={(v) => { dat("ca")(v); dat("nhan")(null); dat("lai")(null); }} ds={d.map((c) => [c.phanCaId, tenCa(c)])} /></Truong>
        <Truong nhan="Người nhận ca" bb goi={f.ca && chon.data && !chon.data.nguoiNhan.length ? "Không có người cùng vị trí nào rảnh ca này." : undefined}><Chon aria-label="Người nhận ca" gt={f.nhan} onDoi={(v) => { dat("nhan")(v); dat("lai")(null); }} ds={(chon.data ? chon.data.nguoiNhan : []).map((x) => [x.nhanVien.id, x.nhanVien.hoTen])} /></Truong>
        <Truong nhan="Ca nhận lại của người đó"><Chon gt={f.lai} trong="Không nhận lại ca nào" onDoi={dat("lai")} ds={(nhan ? nhan.caCoTheNhanLai : []).map((c) => [c.phanCaId, tenCa(c)])} /></Truong>
        <Truong nhan="Lý do" bb><Dai gt={f.lyDo} onDoi={dat("lyDo")} /></Truong>
        <p className="hint">Lịch ca chỉ đổi sau khi quản lý ca duyệt. Trong lúc chờ bạn vẫn làm ca của mình.</p>
      </>}</Tai>
    </The>
  );
}
