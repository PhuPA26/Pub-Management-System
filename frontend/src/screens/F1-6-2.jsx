import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Chips, Chon, Hop, Nhac, Nut, Seg, Tag, Tai, Tich, Tim, Trang, Truong, XacNhan, useLam, useNgayKd } from "../shell";
import { congNgay, gio, ngay, ngayGio, thuHai, thuNgan } from "../shell/tien";

export const meta = { screen: "F1.6.2", api: true };
const THIEU = (c, vt) => `ca ${c.ca} ${thuNgan(c.ngay)} ${ngay(c.ngay).slice(0, 5)} thiếu ${c.can - c.co} ${vt[c.viTri] || c.viTri} (${c.co}/${c.can})`;

export default function ScreenF1_6_2() {
  const homNay = useNgayKd();
  const [tuanChon, setTuan] = useState(null);
  const tuan = tuanChon || (homNay && congNgay(thuHai(homNay), 7));
  const [vt, setVt] = useState("PHUC_VU");
  const [o, setO] = useState(null);
  const [hop, setHop] = useState(null);
  const [tim, setTim] = useState("");
  const [locCa, setLocCa] = useState("");
  const dm = useApi(async () => { const [viTri, ca, khu] = await Promise.all([http.get("/nhan-vien/vi-tri"), http.get("/nhan-vien/ca-lam-viec"), http.get("/khu-vuc")]); return { viTri, ca, khu }; }, []);
  const q = useApi(() => (tuan ? http.get("/nhan-vien/lich-ca", { tuan }) : null), [tuan]);
  const { lam, busy, tb } = useLam(q.reload);
  const l = q.data, d = dm.data;
  const duoc = (t) => l && l.thaoTacDuocPhep.includes(t);
  const ten = d ? Object.fromEntries(d.viTri.map((v) => [v.ma, v.ten.toLowerCase()])) : {};
  const doi = (h, xong) => lam(() => http.post(`/nhan-vien/lich-ca/${l.id}/${h}`), xong);
  return (
    <Trang tieuDe={tuan ? `Lịch ca tuần ${ngay(tuan).slice(0, 5)} – ${ngay(congNgay(tuan, 6))}` : "Lịch ca tuần"} tb={tb}
      ctx={l && l.nguoiLap ? `${l.nguoiLap.hoTen} lập ${ngayGio(l.thoiDiemLap)}${l.nguoiDuyet ? `, ${l.nguoiDuyet.hoTen} duyệt ${ngayGio(l.thoiDiemDuyet)}` : ""}` : "Quản lý ca lập, chủ quán duyệt và công bố"}
      acts={l && <><Tag>{l.trangThai || "Chưa lập"}</Tag>
        {duoc("rutLai") && <Nut disabled={busy} onClick={() => doi("rut-lai", "Đã rút lịch về để sửa")}>Rút lại để sửa</Nut>}
        {duoc("trinhDuyet") && <Nut loai="primary" icon="send" disabled={busy} onClick={() => doi("trinh-duyet", "Đã gửi chủ quán duyệt")}>Gửi chủ quán duyệt</Nut>}
        {duoc("traLai") && <Nut loai="danger-o" onClick={() => setHop("tra-lai")}>Trả lại sửa</Nut>}
        {duoc("duyet") && <Nut loai="primary" icon="check" disabled={busy} onClick={() => doi("duyet", (r) => ["Đã duyệt và công bố lịch", ...(r.canhBaoDuyet || [])].join(". "))}>Duyệt và công bố</Nut>}</>}
      toolbar={tuan && <><Nut nho icon="chevron-left" onClick={() => setTuan(congNgay(tuan, -7))}>Tuần trước</Nut><Nut nho onClick={() => setTuan(thuHai(homNay))}>Tuần này</Nut><Nut nho icon="chevron-right" onClick={() => setTuan(congNgay(tuan, 7))}>Tuần sau</Nut>
        {d && <Chips gt={vt} onDoi={setVt} ds={d.viTri.filter((v) => v.ma !== "CHU_QUAN").map((v) => [v.ma, v.ten])} />}
        {d && <><Tim gt={tim} onDoi={setTim} goiY="Tìm tên nhân viên" /><Chips gt={locCa} onDoi={setLocCa} ds={[["", "Mọi ca"], ...d.ca.map((c) => [c.ma, c.ten])]} /></>}</>}>
      <Tai q={dm}>{(dmd) => <Tai q={q}>{(x) => {
        const nv = x.nhanVien.filter((n) => n.viTri === vt && n.hoTen.toLowerCase().includes(tim.trim().toLowerCase()) && (!locCa || n.o.some((y) => y.ca === locCa)));
        const khacVt = x.canhBao.filter((c) => c.noiDung);
        const db = x.dinhBien.filter((y) => y.viTri === vt);
        const ca = [...new Set(db.map((y) => y.ca))];
        const thieu = x.canhBao.filter((c) => c.can);
        const sua = x.thaoTacDuocPhep.includes("sua");
        return (
          <>
            {x.traLai && x.traLai.lyDo && x.trangThai === "Nháp" && <Nhac loai="danger" icon="alert-triangle"><b>Chủ quán trả lại {ngayGio(x.traLai.thoiDiem)}:</b> {x.traLai.lyDo}</Nhac>}
            {thieu.length > 0 && <Nhac loai="warning" icon="alert-triangle"><b>{thieu.length} chỗ thiếu người:</b> {thieu.slice(0, 5).map((c) => THIEU(c, ten)).join(", ")}{thieu.length > 5 ? " …" : ""}</Nhac>}
            {khacVt.length > 0 && <Nhac loai="warning" icon="alert-triangle">{khacVt.map((c) => `${thuNgan(c.ngay)} ${ngay(c.ngay).slice(0, 5)} ca ${c.ca}: ${c.noiDung}`).join(", ")}</Nhac>}
            {!x.id && <Nhac icon="calendar-plus">Tuần này chưa có lịch. {x.thaoTacDuocPhep.includes("lap") && <span className="row wrap mt-2"><Nut nho loai="primary" disabled={busy} onClick={() => lam(() => http.post("/nhan-vien/lich-ca", { tuanBatDau: tuan, chepTuTuan: congNgay(tuan, -7) }), "Đã lập lịch, chép từ tuần trước")}>Lập, chép từ tuần trước</Nut><Nut nho disabled={busy} onClick={() => lam(() => http.post("/nhan-vien/lich-ca", { tuanBatDau: tuan }), "Đã lập lịch trống")}>Lập lịch trống</Nut></span>}</Nhac>}
            <div className="cal" style={{ gridTemplateColumns: "200px repeat(7,1fr)" }}>
              <div className="ch">Nhân viên</div>{x.ngay.map((n) => <div className="ch" key={n}>{thuNgan(n)} {ngay(n).slice(0, 5)}</div>)}
              {nv.map((n) => [
                <div className="b" key={n.id}>{n.hoTen}{n.hinhThuc !== "Chính thức" && <span className="cap muted" style={{ display: "block" }}>{n.hinhThuc.toLowerCase()}</span>}</div>,
                ...x.ngay.map((g) => {
                  const cac = n.o.filter((y) => y.ngay === g), dk = n.dangKyChuaXep.filter((y) => y.ngay === g);
                  const mo = (cu) => (sua ? () => setO({ n, ngay: g, cu, con: cac.filter((y) => y !== cu), dk }) : undefined);
                  const P = sua ? "button" : "span";
                  const kieu = { border: 0, font: "inherit", cursor: sua ? "pointer" : "default" };
                  return <div key={n.id + g}>
                    {cac.map((y) => <P key={y.phanCaId} type={sua ? "button" : undefined} className={"cell-pill" + (y.ca === "A" ? " a" : "")} style={kieu} onClick={mo(y)}>{y.ca}{y.khuVuc ? ", " + y.khuVuc.ten : y.vaiThuNgan ? ", " + y.vaiThuNgan : ""}</P>)}
                    {cac.flatMap((y) => y.dieuChuyen).map((y) => <span key={y.thoiDiem + y.sang} className="cap muted" style={{ display: "block" }} title={y.lyDo}>chuyển {y.sang} từ {gio(y.thoiDiem)}</span>)}
                    {!cac.length && (sua ? <button type="button" className="cell-pill off" style={kieu} aria-label={`Xếp ca ${n.hoTen} ${ngay(g)}`} onClick={mo(undefined)}>{dk.length ? "Xếp" : "Nghỉ"}</button> : x.id ? <span className="cell-pill off">Nghỉ</span> : null)}
                    {dk.map((y) => <span className="cell-pill chg" key={y.ca} title={y.ghiChu || ""}>Đăng ký {y.ca}</span>)}
                  </div>;
                }),
              ])}
              {ca.map((c) => [<div className="b" key={"ca" + c}>Ca {c}: có / cần</div>, ...x.ngay.map((g) => { const y = db.find((z) => z.ngay === g && z.ca === c); return <div key={c + g} className={"b" + (y && x.id && y.co < y.can ? " danger-t" : "")}>{y ? `${y.co} / ${y.can}` : ""}</div>; })])}
            </div>
            <div className="legend"><span>Ca B và các ca khác</span><span className="prev">Nghỉ</span><span className="a">Ca A</span><span className="chg">Nhân viên đăng ký, chưa xếp</span></div>
            {sua && <p className="hint">Bấm một ô để xếp ca. Mỗi lần xếp được lưu ngay vào bản nháp.</p>}
            {o && <XepO key={o.n.id + o.ngay + (o.cu ? o.cu.phanCaId : "")} o={o} d={dmd} vt={vt} lichId={x.id} lam={lam} busy={busy} onDong={() => setO(null)} />}
          </>
        );
      }}</Tai>}</Tai>
      {hop && <XacNhan tieuDe="Trả lại lịch ca" lyDo nut="Trả lại" busy={busy} onDong={() => setHop(null)} onOk={(lyDo) => lam(() => http.post(`/nhan-vien/lich-ca/${l.id}/tra-lai`, { lyDo }), "Đã trả lại quản lý ca")} />}
    </Trang>
  );
}

function XepO({ o, d, vt, lichId, lam, busy, onDong }) {
  const viTri = d.viTri.find((v) => v.ma === vt);
  const [ca, setCa] = useState(o.cu ? o.cu.caLamViecId : null);
  const [vai, setVai] = useState((o.cu && o.cu.vaiThuNgan) || "");
  const [khu, setKhu] = useState(o.cu && o.cu.khuVuc ? o.cu.khuVuc.id : null);
  const [them, setThem] = useState(false);
  const ds = d.ca.filter((c) => c.viTriId == null || c.viTriId === viTri.id);
  const oCu = (y) => ({ nhanVienId: o.n.id, ngay: o.ngay, caLamViecId: y.caLamViecId, ...(y.vaiThuNgan ? { vaiThuNgan: y.vaiThuNgan } : {}), ...(y.khuVuc ? { khuVucId: y.khuVuc.id } : {}) });
  const doiCa = o.cu && ca && ca !== o.cu.caLamViecId;
  /* Máy chủ coi các ô cùng người, cùng ngày là toàn bộ ca của ngày đó, nên phải gửi kèm những ca giữ lại */
  const giu = [...(o.con || []), ...(doiCa && them ? [o.cu] : [])].map(oCu);
  return (
    <Hop tieuDe={`${o.n.hoTen}, ${thuNgan(o.ngay)} ${ngay(o.ngay)}`} nut="Lưu ô lịch" busy={busy} khoa={ca && vt === "PHUC_VU" && !khu} onDong={onDong}
      onOk={() => lam(() => http.put(`/nhan-vien/lich-ca/${lichId}/phan-ca`, { thayDoi: [{ nhanVienId: o.n.id, ngay: o.ngay, caLamViecId: ca, ...(ca && vt === "THU_NGAN" && vai ? { vaiThuNgan: vai } : {}), ...(ca && vt === "PHUC_VU" ? { khuVucId: khu } : {}) }, ...giu] }), "Đã lưu ô lịch")}>
      {o.dk.length > 0 && <p className="sm">Nhân viên đăng ký ca {o.dk.map((x) => x.ca + (x.ghiChu ? ` (${x.ghiChu})` : "")).join(", ")}.</p>}
      <Truong nhan="Ca"><Seg gt={ca} onDoi={setCa} ds={[[null, "Nghỉ"], ...ds.map((c) => [c.id, `${c.ma}, ${c.gioBatDau}–${c.gioKetThuc}`])]} /></Truong>
      {doiCa && <Tich gt={them} onDoi={setThem}>Giữ ca {o.cu.ca} đang có, xếp thêm ca này trong ngày (nếu không chọn thì thay ca {o.cu.ca})</Tich>}
      {o.con && o.con.length > 0 && <p className="hint">Trong ngày còn ca {o.con.map((y) => y.ca).join(", ")}, được giữ nguyên.</p>}
      {ca && vt === "PHUC_VU" && <Truong nhan="Khu vực" bb><Chon gt={khu} onDoi={setKhu} ds={d.khu.map((k) => [k.id, k.ten])} /></Truong>}
      {ca && vt === "THU_NGAN" && <Truong nhan="Vai trong ca" goi="Mỗi ca chỉ một người phụ trách bàn"><Chon gt={vai} trong="Tự gán theo chỗ còn trống" onDoi={(v) => setVai(v || "")} ds={["Phụ trách bàn", "Thanh toán", "Cả hai"].map((x) => [x, x])} /></Truong>}
    </Hop>
  );
}
