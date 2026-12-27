import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chips, Chon, Chu, Dai, DanhSach, Hop, Kv, Nhac, Nut, SoLuong, Tag, Tai, The, Tich, Trang, Truong, XacNhan, useForm, useLam } from "../shell";
import { gio, ngay, ngayGio, tien } from "../shell/tien";

/* /man-hinh/F1-1-5?id=<đặt bàn> */
export const meta = { screen: "F1.1.5", api: true };
const XONG = ["Đã hủy", "Bị từ chối", "Không đến", "Đã nhận bàn"];

export default function ScreenF1_1_5() {
  const [qs, setQs] = useSearchParams();
  const [loc, setLoc] = useState("sap");
  const [moi, setMoi] = useState(false);
  const q = useApi(async () => {
    const hom = (await http.get("/he-thong/dong-ho")).bayGio.slice(0, 10);
    const tuNgay = loc === "cu" ? hom.slice(0, 8) + "01" : hom;
    const [d, ban, goi, pk] = await Promise.all([http.get("/dat-ban", { tuNgay, loaiBan: "VIP", soDong: 200 }), http.get("/ban"), http.get("/decor/goi"), http.get("/decor/phu-kien")]);
    return { ds: d.duLieu, phong: ban.duLieu.filter((b) => b.khuVuc.loaiXep === "VIP"), goi: goi.filter((g) => g.dangDung), pk: pk.filter((p) => p.dangDung) };
  }, [loc]);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Đặt phòng VIP và yêu cầu decor" tb={tb} ctx="Quản lý ca lập, sửa đặt phòng và xác nhận yêu cầu phòng VIP gửi online" acts={<Nut loai="primary" icon="plus" onClick={() => setMoi(true)}>Lập đặt phòng mới</Nut>}
      toolbar={<Chips gt={loc} onDoi={setLoc} ds={[["sap", "Sắp tới"], ["cu", "Cả tháng này"]]} />}>
      <Tai q={q}>{(d) => {
        const ds = d.ds.filter((x) => loc === "cu" || !XONG.includes(x.trangThai));
        const p = ds.find((x) => x.id === Number(qs.get("id"))) || ds[0];
        return (
          <div className="split">
            <DanhSach tieuDe="Đặt phòng VIP" trong="Không có đặt phòng nào." chon={p && p.id} onChon={(id) => setQs({ id }, { replace: true })} ds={ds.map((x) => ({
              k: x.id, t1: `${x.ban || "Chưa chọn phòng"}, ${ngayGio(x.gioHen)}`, t2: [x.tenKhach, x.soKhach + " khách", x.yeuCauDecor && "decor " + x.yeuCauDecor.goi.ten].filter(Boolean).join(", "),
              tag: <Tag mau={x.trangThai === "Chờ đến" ? "s-info" : undefined}>{x.trangThai}</Tag>,
            }))} />
            {p ? <Phieu key={p.id + p.trangThai} p={p} d={d} lam={lam} busy={busy} /> : <div className="card"><div className="card-b muted">Chưa có đặt phòng nào sắp tới.</div></div>}
            {moi && <Lap d={d} lam={lam} busy={busy} onDong={() => setMoi(false)} onXong={(r) => setQs({ id: r.id }, { replace: true })} />}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function Phieu({ p, d, lam, busy }) {
  const [phong, setPhong] = useState(null);
  const [hop, setHop] = useState(null);
  const y = p.yeuCauDecor;
  const u = `/dat-ban/${p.id}`;
  const choXn = p.trangThai === "Chờ xác nhận", choDen = p.trangThai === "Chờ đến";
  const goiMm = d.goi.find((g) => g.id === p.goiDecorMongMuonId);
  return (
    <div className="stack-lg">
      <The tieuDe={`${p.ban ? "Phòng " + p.ban : "Yêu cầu phòng VIP gửi online"}, ${p.tenKhach}`} phu={`${p.soPhieu}, tiếp nhận ${ngayGio(p.thoiDiemGui)} qua ${p.kenh.toLowerCase()}`} tag={<Tag mau={choDen ? "s-info" : undefined}>{p.trangThai}</Tag>}
        chan={choXn ? <>
          <Nut loai="danger-o" onClick={() => setHop("tu-choi")}>Từ chối</Nut><span className="grow" />
          <Nut loai="primary" icon="check" disabled={busy || !phong} onClick={() => lam(() => http.post(u + "/xac-nhan", { banId: phong }), (r) => `Đã xác nhận ${r.ban}${r.yeuCauDecor ? `, chờ cọc ${tien(r.yeuCauDecor.tienCoc)}` : ""}`)}>Xác nhận và giữ phòng</Nut>
        </> : choDen ? <>
          <Nut loai="danger-o" onClick={() => setHop("huy")}>Ghi nhận hủy</Nut><Nut onClick={() => setHop("khong-den")}>Khách không đến</Nut><span className="grow" /><Nut loai="primary" onClick={() => setHop("sua")}>Sửa đặt phòng</Nut>
        </> : null}>
        <Kv ds={[["Số điện thoại", p.sdtKhach], ["Giờ hẹn", `${gio(p.gioHen)} ngày ${ngay(p.gioHen)}`], ["Số khách", p.soKhach], ["Ghi chú", p.ghiChu],
          ["Khung chặn đặt trùng", p.chanTu && `${gio(p.chanTu)} – ${gio(p.chanDen)}`], ["Decor mong muốn", !y && goiMm && `${goiMm.ten}, ${tien(goiMm.gia)}`], ["Lý do từ chối", p.lyDoTuChoi], ["Hủy", p.lyDoHuy && `${p.lyDoHuy}, ${p.benHuy}`]]} />
        {p.canhBao && p.canhBao.length > 0 && <div className="mt-3"><Nhac loai="warning" icon="alert-triangle">{p.canhBao.join(". ")}.</Nhac></div>}
        {choXn && <div className="mt-4"><Truong nhan="Chọn phòng" bb goi="Trùng khung chuẩn bị decor đến giờ hẹn + 2 giờ thì máy chủ chặn khi lưu."><Chon gt={phong} onDoi={setPhong} ds={d.phong.map((b) => [b.id, `${b.ma}, ${b.soCho} chỗ`])} /></Truong></div>}
      </The>
      {y && <Decor key={y.id + "-" + y.lichSuDoi.length + "-" + y.phuKien.length} y={y} d={d} p={p} lam={lam} busy={busy} />}
      {hop === "tu-choi" && <XacNhan tieuDe="Từ chối yêu cầu phòng VIP" lyDo nut="Từ chối" nguyHiem busy={busy} onDong={() => setHop(null)} onOk={(lyDo) => lam(() => http.post(u + "/tu-choi", { lyDo }), "Đã từ chối, khách được báo")} />}
      {hop === "huy" && <Huy u={u} y={y} lam={lam} busy={busy} onDong={() => setHop(null)} />}
      {hop === "khong-den" && <XacNhan tieuDe="Khách không đến" moTa={"Chỉ ghi được sau giờ hẹn quá thời gian giữ phòng và đã liên hệ khách." + (y ? " Cọc decor (nếu có) quán giữ." : "")} busy={busy} onDong={() => setHop(null)} onOk={() => lam(() => http.post(u + "/khong-den"), (r) => "Đã ghi khách không đến" + (r.xuLyCoc ? ". Cọc: " + r.xuLyCoc : ""))} />}
      {hop === "sua" && <Sua p={p} d={d} lam={lam} busy={busy} onDong={() => setHop(null)} />}
    </div>
  );
}

function Huy({ u, y, lam, busy, onDong }) {
  const [f, dat] = useForm({ benHuy: "Khách", lyDo: "" });
  return (
    <Hop tieuDe="Hủy đặt phòng" nut="Hủy đặt phòng" nguyHiem busy={busy} khoa={!f.lyDo.trim()} onDong={onDong} onOk={() => lam(() => http.post(u + "/huy", { benHuy: f.benHuy, lyDo: f.lyDo.trim() }), (r) => "Đã hủy đặt phòng" + (r.xuLyCoc ? ". Cọc: " + r.xuLyCoc : ""))}>
      <Truong nhan="Bên hủy"><Chon gt={f.benHuy} onDoi={dat("benHuy")} ds={[["Khách", "Khách báo hủy"], ["Nhân viên", "Quán hủy"]]} /></Truong>
      <Truong nhan="Lý do" bb><Dai gt={f.lyDo} onDoi={dat("lyDo")} /></Truong>
      {y && y.phieuThuCoc && <Nhac loai="warning" icon="alert-triangle">Đã thu cọc {tien(y.cocDangGiu || y.phieuThuCoc.soTien)}. {f.benHuy === "Khách" ? "Khách hủy đủ sớm thì lập phiếu hoàn cọc; muộn hơn thì quán giữ cọc (QT-BG-11)." : "Quán hủy thì hoàn đủ cọc cho khách, dù hủy lúc nào (QT-BG-11)."}</Nhac>}
    </Hop>
  );
}

function Sua({ p, d, lam, busy, onDong }) {
  const [f, dat] = useForm({ tenKhach: p.tenKhach, sdtKhach: p.sdtKhach, soKhach: p.soKhach, ngay: p.gioHen.slice(0, 10), gio: gio(p.gioHen), ban: p.ban, ghiChu: p.ghiChu || "" });
  const luu = () => {
    const b = {};
    ["tenKhach", "sdtKhach", "soKhach"].forEach((k) => { if (f[k] !== p[k]) b[k] = f[k]; });
    if (f.ghiChu !== (p.ghiChu || "")) b.ghiChu = f.ghiChu;
    if (f.ban !== p.ban) b.banId = d.phong.find((x) => x.ma === f.ban).id;
    if (`${f.ngay} ${f.gio}:00` !== p.gioHen) b.gioHen = `${f.ngay} ${f.gio}:00`;
    return lam(() => http.patch(`/dat-ban/${p.id}`, b), "Đã lưu đặt phòng");
  };
  return (
    <Hop rong={640} tieuDe={"Sửa " + p.soPhieu} busy={busy} onDong={onDong} onOk={luu} khoa={!f.tenKhach.trim() || !(f.soKhach > 0)}>
      <div className="form-grid">
        <Truong nhan="Khách" c={6}><Chu gt={f.tenKhach} onDoi={dat("tenKhach")} /></Truong><Truong nhan="Số điện thoại" c={6}><Chu gt={f.sdtKhach} onDoi={dat("sdtKhach")} /></Truong>
        <Truong nhan="Phòng" c={6}><Chon gt={f.ban} onDoi={dat("ban")} ds={d.phong.map((b) => [b.ma, `${b.ma}, ${b.soCho} chỗ`])} /></Truong><Truong nhan="Số khách" c={6}><SoLuong gt={f.soKhach} onDoi={dat("soKhach")} /></Truong>
        <Truong nhan="Ngày hẹn" c={6}><Chu type="date" gt={f.ngay} onDoi={dat("ngay")} /></Truong><Truong nhan="Giờ hẹn" c={6} goi={p.yeuCauDecor ? "Có decor: tính lại giờ chuẩn bị, giữ nguyên gói và cọc" : null}><Chu type="time" gt={f.gio} onDoi={dat("gio")} /></Truong>
        <Truong nhan="Ghi chú" c={12}><Dai gt={f.ghiChu} onDoi={dat("ghiChu")} /></Truong>
      </div>
    </Hop>
  );
}

function Decor({ y, d, p, lam, busy }) {
  const sua = p.trangThai === "Chờ đến" && !["Đang làm", "Hoàn tất", "Đã hủy"].includes(y.trangThai);
  const [f, dat] = useForm({ goiDecorId: y.goi.id, dip: y.dip || "", chuTheHien: y.chuTheHien || "", mauChuDao: y.mauChuDao || "", ghiChu: y.ghiChu || "" });
  const [them, setThem] = useState([]);
  const luu = () => {
    const b = {};
    Object.keys(f).forEach((k) => { if (k !== "goiDecorId" && f[k] !== (y[k] || "")) b[k] = f[k]; });
    if (f.goiDecorId !== y.goi.id) b.goiDecorId = f.goiDecorId;
    return lam(() => http.put(`/yeu-cau-decor/${y.id}`, { ...b, phuKienThem: them }), (r) => "Đã lưu yêu cầu decor" + (r.cocDangGiu && r.cocConThieu ? `. Thu thêm cọc ${tien(r.cocConThieu)}` : ""));
  };
  return (
    <The tieuDe={"Yêu cầu decor, gói " + y.goi.ten} phu={`${y.soPhieu}, chuẩn bị từ ${gio(y.gioBatDauChuanBi)}, xong trước ${gio(y.gioPhaiXong)}`} tag={<Tag>{y.trangThai}</Tag>}
      chan={sua ? <><span className="grow" /><Nut loai="primary" disabled={busy} onClick={luu}>Lưu yêu cầu decor</Nut></> : null}>
      <div className="form-grid">
        {sua && <Truong nhan="Gói decor" c={12} goi="Đổi gói thì tính lại phí và cọc 50%. Cọc chưa đủ thì thu bù; phần dư trừ vào hóa đơn, vẫn còn dư thì trả lại khách"><Chon aria-label="Gói decor" gt={f.goiDecorId} onDoi={(v) => v && dat("goiDecorId")(v)} ds={[...d.goi, ...(d.goi.some((g) => g.id === y.goi.id) ? [] : [y.goi])].map((g) => [g.id, g.gia == null ? g.ten : `${g.ten}, ${tien(g.gia)}, trước ${g.datTruocToiThieuGio} giờ`])} /></Truong>}
        <Truong nhan="Dịp" c={6}><Chu disabled={!sua} gt={f.dip} onDoi={dat("dip")} /></Truong><Truong nhan="Màu chủ đạo" c={6}><Chu disabled={!sua} gt={f.mauChuDao} onDoi={dat("mauChuDao")} /></Truong>
        <Truong nhan="Chữ thể hiện" c={12}><Chu disabled={!sua} gt={f.chuTheHien} onDoi={dat("chuTheHien")} /></Truong><Truong nhan="Ghi chú" c={12}><Dai disabled={!sua} gt={f.ghiChu} onDoi={dat("ghiChu")} /></Truong>
      </div>
      <h4 className="mt-4">Phụ kiện thêm</h4>
      <div className="mt-2"><Bang gon ds={y.phuKien} trong="Không có phụ kiện thêm." cot={[
        { t: "Phụ kiện", b: 1, r: (k) => k.ten }, { t: "SL", num: 1, r: (k) => k.soLuong }, { t: "Đơn giá", num: 1, r: (k) => (k.gia == null ? "Chờ chủ quán" : tien(k.gia)) },
        { t: "Nguồn giá", r: (k) => <><Tag mau={k.ngoaiBangGia ? undefined : "s-success"}>{k.ngoaiBangGia ? k.trangThaiDuyet : "Bảng giá"}</Tag>{k.lyDoTuChoi && <span className="sub">{k.lyDoTuChoi}</span>}</> },
        { t: "Thành tiền", num: 1, r: (k) => (k.gia == null ? "" : tien(k.gia * k.soLuong)) },
      ]} /></div>
      {sua && <PhuKien ds={them} onDoi={setThem} pk={d.pk} />}
      <div className="totals mt-4">
        <div className="ln sum"><span>Phí decor</span><span>{tien(y.phiDecor)}</span></div>
        <div className="ln"><span>Tiền cọc</span><b>{tien(y.tienCoc)}</b></div>
        {y.cocDangGiu > 0 && y.cocConThieu > 0 && <div className="ln"><span>Đang giữ {tien(y.cocDangGiu)}, còn thiếu</span><b className="danger-t">{tien(y.cocConThieu)}</b></div>}
        {(!y.phieuThuCoc || y.cocConThieu > 0) && y.hanCoc && <div className="ln"><span>Hạn cọc</span><span>{ngayGio(y.hanCoc)}</span></div>}
        {y.phieuThuCoc && <div className="ln"><span>Phiếu thu cọc {y.phieuThuCoc.soPhieu}</span><Tag mau="s-info">{y.phieuThuCoc.trangThai}</Tag></div>}
      </div>
      {y.lichSuDoi.length > 0 && <><h4 className="mt-4">Lịch sử thay đổi</h4><div className="history mt-3">{y.lichSuDoi.map((l, i) => <div className="ev" key={i}><div className="t">{ngayGio(l.thoiDiem)}, {l.nguoiSua && l.nguoiSua.hoTen}</div>{l.noiDung}{l.phiTruoc !== l.phiSau ? `, phí ${tien(l.phiTruoc)} → ${tien(l.phiSau)}` : ""}</div>)}</div></>}
    </The>
  );
}

/* Chọn phụ kiện trong bảng giá, hoặc ghi món ngoài bảng giá để chủ quán duyệt (F1.1.6) */
function PhuKien({ ds, onDoi, pk }) {
  const [f, dat, het] = useForm({ id: null, ten: "", sl: 1 });
  const them = () => { onDoi([...ds, f.id === "ngoai" ? { tenNgoaiBangGia: f.ten.trim(), soLuong: f.sl } : { phuKienDecorId: f.id, soLuong: f.sl }]); het({ id: null, ten: "", sl: 1 }); };
  return (
    <div className="stack mt-3">
      {ds.map((x, i) => <div className="row" key={i}><span className="grow">{x.tenNgoaiBangGia ? x.tenNgoaiBangGia + " (ngoài bảng giá)" : pk.find((k) => k.id === x.phuKienDecorId).ten} × {x.soLuong} <span className="muted sm">chưa lưu</span></span><Nut nho loai="text" onClick={() => onDoi(ds.filter((_, j) => j !== i))}>Bỏ</Nut></div>)}
      <div className="row wrap">
        <Chon nho style={{ width: 260 }} aria-label="Phụ kiện" gt={f.id} onDoi={dat("id")} trong="Thêm phụ kiện…" ds={[...pk.map((k) => [k.id, `${k.ten}, ${tien(k.gia)}`]), ["ngoai", "Ngoài bảng giá (chờ duyệt)"]]} />
        {f.id === "ngoai" && <Chu nho style={{ width: 220 }} placeholder="Mô tả phụ kiện" gt={f.ten} onDoi={dat("ten")} />}
        <SoLuong rong={70} gt={f.sl} onDoi={dat("sl")} aria-label="Số lượng" />
        <Nut nho icon="plus" disabled={!f.id || !(f.sl > 0) || (f.id === "ngoai" && !f.ten.trim())} onClick={them}>Thêm</Nut>
      </div>
    </div>
  );
}

function Lap({ d, lam, busy, onDong, onXong }) {
  const [f, dat] = useForm({ tenKhach: "", sdtKhach: "", kenh: "Điện thoại", banId: null, ngay: "", gio: "19:00", soKhach: 10, ghiChu: "", coDecor: false, goiDecorId: null, dip: "", mauChuDao: "", chuTheHien: "", phuKien: [] });
  const phong = d.phong.find((b) => b.id === f.banId);
  const goi = d.goi.find((g) => g.id === f.goiDecorId);
  const sdt = f.sdtKhach.replace(/\s/g, "");
  const gui = async () => {
    const dc = f.coDecor ? { goiDecorId: f.goiDecorId, dip: f.dip || null, mauChuDao: f.mauChuDao || null, chuTheHien: f.chuTheHien || null, phuKien: f.phuKien } : {};
    const r = await lam(() => http.post("/dat-phong", { tenKhach: f.tenKhach.trim(), sdtKhach: sdt, kenh: f.kenh, banId: f.banId, soKhach: f.soKhach, gioHen: `${f.ngay} ${f.gio}:00`, ghiChu: f.ghiChu.trim() || null, ...dc }),
      (x) => `Đã lập ${x.soPhieu}${x.yeuCauDecor ? `, chờ cọc ${tien(x.yeuCauDecor.tienCoc)}` : ""}`);
    if (r) onXong(r);
    return r;
  };
  return (
    <Hop rong={760} tieuDe="Lập đặt phòng VIP" nut="Lập đặt phòng" busy={busy} onDong={onDong} onOk={gui} khoa={!f.tenKhach.trim() || !/^0\d{9}$/.test(sdt) || !f.ngay || !phong || !(f.soKhach > 0 && f.soKhach <= phong.soCho) || (f.coDecor && !goi)}>
      <div className="form-grid">
        <Truong nhan="Khách" bb c={4}><Chu gt={f.tenKhach} onDoi={dat("tenKhach")} autoFocus /></Truong><Truong nhan="Số điện thoại" bb c={4}><Chu gt={f.sdtKhach} onDoi={dat("sdtKhach")} inputMode="tel" /></Truong>
        <Truong nhan="Nguồn" c={4}><Chon gt={f.kenh} onDoi={dat("kenh")} ds={["Điện thoại", "Zalo", "Tại quầy"].map((k) => [k, k])} /></Truong>
        <Truong nhan="Phòng" bb c={4}><Chon gt={f.banId} onDoi={dat("banId")} ds={d.phong.map((b) => [b.id, `${b.ma}, ${b.soCho} chỗ`])} /></Truong>
        <Truong nhan="Ngày hẹn" bb c={4}><Chu type="date" gt={f.ngay} onDoi={dat("ngay")} /></Truong><Truong nhan="Giờ hẹn" bb c={4}><Chu type="time" gt={f.gio} onDoi={dat("gio")} /></Truong>
        <Truong nhan="Số khách" bb c={4} goi={phong && f.soKhach > phong.soCho ? `${phong.ma} chỉ có ${phong.soCho} chỗ` : null}><SoLuong gt={f.soKhach} onDoi={dat("soKhach")} /></Truong>
        <Truong nhan="Ghi chú" c={8}><Chu gt={f.ghiChu} onDoi={dat("ghiChu")} /></Truong>
      </div>
      <Tich gt={f.coDecor} onDoi={dat("coDecor")}>Có decor phòng</Tich>
      {f.coDecor && <>
        <div className="row wrap">{d.goi.map((g) => <button type="button" key={g.id} className={"chip" + (f.goiDecorId === g.id ? " on" : "")} onClick={() => dat("goiDecorId")(g.id)}>{g.ten}, {tien(g.gia)}, trước {g.datTruocToiThieuGio} giờ</button>)}</div>
        {goi && <p className="hint">{goi.noiDung}</p>}
        <div className="form-grid"><Truong nhan="Dịp" c={6}><Chu gt={f.dip} onDoi={dat("dip")} /></Truong><Truong nhan="Màu chủ đạo" c={6}><Chu gt={f.mauChuDao} onDoi={dat("mauChuDao")} /></Truong><Truong nhan="Chữ thể hiện" c={12}><Chu gt={f.chuTheHien} onDoi={dat("chuTheHien")} /></Truong></div>
        <PhuKien ds={f.phuKien} onDoi={dat("phuKien")} pk={d.pk} />
      </>}
    </Hop>
  );
}
