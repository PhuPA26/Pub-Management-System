import { useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Chips, Chon, Chu, Cong, Dai, DanhSach, Icon, Kv, Nhac, Nut, SoLuong, Tag, Tai, The, Tim, Trang, Trangs, Truong, XacNhan, useCham, useForm, useLam, useScreen } from "../shell";
import { Anh } from "../shell/anh";
import { ngayGio, sl, tien } from "../shell/tien";

/* /man-hinh/F1-3-2?id=<món> */
export const meta = { screen: "F1.3.2", api: true };
const TRAM = [["Bếp", "Bếp nóng"], ["Bếp nướng", "Bếp nướng"], ["Bar", "Quầy bar"]];
const MOI = { id: "moi", ma: "", ten: "", nhomMon: {}, donViBan: "đĩa", noiCheBien: "Bếp", thoiGianChuanPhut: 15, coDinhMuc: true, moTa: "", deXuat: [], thaoTacDuocPhep: ["sua"] };

export default function ScreenF1_3_2() {
  const { role } = useScreen();
  const bt = role === "beptruong";
  const [qs, setQs] = useSearchParams();
  const [tim, setTim] = useState("");
  const [loc, setLoc] = useState("");
  const [trang, setTrang] = useState(1);
  const [moi, setMoi] = useState(false);
  const tk = useCham(tim);
  const q = useApi(async () => {
    const th = loc === "dx" ? { coDeXuatCho: true } : loc === "ngung" ? { trangThai: "Ngừng kinh doanh" } : loc ? { nhomMonId: loc } : {};
    const [d, nhom] = await Promise.all([http.get("/thuc-don/mon", { ...th, tuKhoa: tk.trim(), trang, soDong: 40 }), http.get("/thuc-don/nhom-mon")]);
    return { ...d, nhom: nhom.duLieu };
  }, [tk, loc, trang]);
  const { lam, busy, tb } = useLam(q.reload);
  const chon = (id) => { setMoi(false); setQs({ id }, { replace: true }); };
  const dem = (q.data && q.data.demTheo) || {};
  return (
    <Trang tieuDe="Món" tb={tb} ctx={bt ? "Xem món của bếp và đề xuất thời gian chế biến chuẩn; chủ quán duyệt" : "Giá bán sửa qua phiếu ban hành giá; thời gian chuẩn sửa qua đề xuất của bếp trưởng"}
      acts={!bt && <Nut icon="plus" onClick={() => setMoi(true)}>Thêm món</Nut>}
      toolbar={<><Tim gt={tim} onDoi={(v) => { setTim(v); setTrang(1); }} goiY="Tìm tên hoặc mã món" /><Chips gt={loc} onDoi={(v) => { setLoc(v); setTrang(1); }} ds={[["", "Tất cả"], ["dx", "Đề xuất thời gian", dem["Đề xuất đang chờ"] || 0], ...(q.data ? q.data.nhom.filter((n) => n.dangDung).map((n) => [n.id, n.ten]) : []), ["ngung", "Ngừng kinh doanh", dem["Ngừng kinh doanh"] || 0]]} /></>}>
      <Tai q={q}>{(d) => {
        const id = Number(qs.get("id")) || (d.duLieu[0] && d.duLieu[0].id);
        return (
          <div className="split">
            <div>
              <DanhSach chon={moi ? null : id} onChon={chon} trong="Không có món nào." ds={d.duLieu.map((m) => ({ k: m.id, t1: `${m.ma} ${m.ten}`, tag: m.deXuatDangCho ? <Tag>Chờ duyệt</Tag> : !bt && <span className="sm">{m.giaHienHanh == null ? "Chưa có giá" : tien(m.giaHienHanh)}</span>, t2: `${m.nhomMon.ten}, ${m.noiCheBien}, ${m.thoiGianChuanPhut} phút${m.trangThai !== "Đang bán" ? ", " + m.trangThai.toLowerCase() : ""}` }))} />
              <Trangs d={d} onDoi={setTrang} />
            </div>
            {moi ? <Mon m={MOI} nhom={d.nhom} lam={lam} busy={busy} onXong={chon} /> : id ? <ChiTiet key={id} id={id} dem={d} bt={bt} role={role} nhom={d.nhom} lam={lam} busy={busy} /> : <div className="card"><div className="card-b muted">Chọn một món.</div></div>}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function ChiTiet({ id, dem, ...r }) {
  const q = useApi(() => http.get(`/thuc-don/mon/${id}`), [id, dem]);
  return <Tai q={q}>{(m) => (r.bt ? <BepTruong key={m.deXuat.length + String(m.thoiGianChuanPhut)} m={m} {...r} /> : <Mon key={m.id + m.trangThai + m.thoiGianChuanPhut} m={m} {...r} />)}</Tai>;
}

function Mon({ m, nhom, role, lam, busy, onXong }) {
  const moi = m.id === "moi";
  const [f, dat] = useForm({ ma: m.ma, ten: m.ten, nhomMonId: m.nhomMon.id || null, donViBan: m.donViBan, noiCheBien: m.noiCheBien, thoiGianChuanPhut: m.thoiGianChuanPhut, coDinhMuc: m.coDinhMuc, moTa: m.moTa || "" });
  const [hop, setHop] = useState(null);
  const tep = useRef(null);
  const cho = m.deXuat.find((x) => x.trangThai === "Chờ duyệt");
  const ngung = m.trangThai === "Ngừng kinh doanh";
  const u = `/thuc-don/mon/${m.id}`;
  const luu = async () => {
    const { ma, thoiGianChuanPhut, ...b } = { ...f, ten: f.ten.trim(), donViBan: f.donViBan.trim(), moTa: f.moTa.trim() || null };
    const r = await lam(() => (moi ? http.post("/thuc-don/mon", { ...b, ma: ma.trim(), thoiGianChuanPhut }) : http.patch(u, b)), moi ? "Đã thêm món. Lập phiếu ban hành giá để bán được món này." : "Đã lưu " + b.ten);
    if (r && moi) onXong(r.id);
  };
  return (
    <The tieuDe={moi ? "Món mới" : m.ten} phu={!moi && `${m.ma}, tạo ${ngayGio(m.taoLuc)}`} tag={!moi && <Tag>{m.trangThai}</Tag>}
      chan={<>{!moi && role === "chuquan" && (ngung ? <Nut loai="text" disabled={busy} onClick={() => lam(() => http.post(u + "/kinh-doanh-lai"), "Đã kinh doanh lại " + m.ten)}>Kinh doanh lại</Nut> : <Nut loai="danger-o" onClick={() => setHop("ngung")}>Ngừng kinh doanh</Nut>)}<span className="grow" /><Nut loai="primary" disabled={busy || !f.ten.trim() || !f.nhomMonId || !f.donViBan.trim() || (moi && (!f.ma.trim() || !(f.thoiGianChuanPhut > 0)))} onClick={luu}>Lưu món</Nut></>}>
      {cho && <div className="banner b-info"><Icon name="chef-hat" /><div className="grow"><b>Bếp trưởng {cho.nguoiDeXuat.hoTen} đề xuất thời gian chuẩn {cho.phutDeXuat} phút (hiện {cho.phutHienTai} phút), gửi {ngayGio(cho.thoiDiemDeXuat)}.</b> Lý do: {cho.lyDo}{role !== "chuquan" && <div className="cap mt-2">Chỉ chủ quán duyệt hoặc từ chối đề xuất này.</div>}</div>
        {role === "chuquan" && <><Nut nho icon="check" disabled={busy} onClick={() => lam(() => http.post(`/thuc-don/de-xuat-thoi-gian/${cho.id}/duyet`), `Đã duyệt thời gian chuẩn ${cho.phutDeXuat} phút`)}>Duyệt {cho.phutDeXuat} phút</Nut><Nut nho loai="text" disabled={busy} onClick={() => setHop("tu-choi")}>Từ chối</Nut></>}</div>}
      <div className="form-grid mt-4">
        {moi && <Truong nhan="Mã món" bb c={3}><Chu gt={f.ma} onDoi={(v) => dat("ma")(v.toUpperCase())} placeholder="M050" /></Truong>}
        <Truong nhan="Tên món" bb c={6}><Chu gt={f.ten} onDoi={dat("ten")} /></Truong>
        <Truong nhan="Nhóm món" bb c={3}><Chon gt={f.nhomMonId} onDoi={dat("nhomMonId")} ds={nhom.map((n) => [n.id, n.ten])} /></Truong>
        <Truong nhan="Đơn vị bán" bb c={3}><Chu gt={f.donViBan} onDoi={dat("donViBan")} /></Truong>
        <Truong nhan="Trạm chế biến" bb c={3}><Chon gt={f.noiCheBien} onDoi={dat("noiCheBien")} ds={TRAM} /></Truong>
        <Truong nhan="Thời gian chuẩn" bb={moi} c={3} goi="Hạn ra món = giờ gọi + thời gian chuẩn">{moi ? <span className="row"><SoLuong gt={f.thoiGianChuanPhut} onDoi={dat("thoiGianChuanPhut")} /><span className="sm muted">phút</span></span> : <b>{m.thoiGianChuanPhut} phút</b>}</Truong>
        {!moi && <Truong nhan="Giá bán hiện hành" c={3}><b>{m.giaHienHanh == null ? "Chưa có giá" : tien(m.giaHienHanh)}</b><Link className="cap" to={screenPath("F1.3.3") + "?mon=" + m.id}>Đổi giá qua phiếu ban hành →</Link></Truong>}
        <Truong nhan="Mô tả cho khách" c={12}><Dai gt={f.moTa} onDoi={dat("moTa")} /></Truong>
        <Truong nhan="Trừ kho theo định mức" c={4}><Cong nhan="Trừ kho theo định mức" gt={f.coDinhMuc} onDoi={dat("coDinhMuc")} /></Truong>
        {!moi && <Truong nhan="Ẩn khỏi Bán chạy" c={4} goi={role === "chuquan" ? null : "Chỉ chủ quán đổi"}><Cong nhan="Ẩn khỏi Bán chạy" disabled={busy || role !== "chuquan"} gt={m.anKhoiBanChay} onDoi={(v) => lam(() => http.patch(u, { anKhoiBanChay: v }), v ? "Đã ẩn khỏi Bán chạy" : "Đã hiện lại ở Bán chạy")} /></Truong>}
        {!moi && <Truong nhan="Ảnh món" c={4}><span className="row"><Anh src={m.hinhAnh} alt={m.ten} style={{ width: 72, height: 54, objectFit: "cover", borderRadius: 8, display: "grid", placeItems: "center" }} /><Nut nho loai="text" disabled={busy} onClick={() => tep.current.click()}>{m.hinhAnh ? "Đổi ảnh" : "Thêm ảnh"}</Nut></span><input ref={tep} type="file" accept="image/jpeg,image/png" hidden onChange={(e) => { const t = e.target.files[0]; e.target.value = ""; if (t) lam(() => http.guiTep(u + "/anh", t), "Đã đổi ảnh"); }} /></Truong>}
      </div>
      {!moi && <p className="hint mt-3">{m.coDinhMuc ? `Định mức: ${m.dinhMucHienHanh ? m.dinhMucHienHanh.tomTat : "chưa có, món sẽ không bán được"}.` : "Món không trừ kho."} <Link to={screenPath("F1.3.4") + "?mon=" + m.id}>Xem định mức</Link></p>}
      {!moi && m.lichSuGia.length > 0 && <div className="history mt-4">{m.lichSuGia.map((x) => <div className="ev" key={x.soPhieu}><div className="t">Hiệu lực {ngayGio(x.hieuLucTu)}, {x.soPhieu}</div>{tien(x.gia)}</div>)}</div>}
      {hop === "ngung" && <XacNhan tieuDe={"Ngừng kinh doanh " + m.ten} moTa="Món ẩn khỏi thực đơn, không xóa dữ liệu cũ." lyDo nut="Ngừng kinh doanh" nguyHiem busy={busy} onDong={() => setHop(null)} onOk={(lyDo) => lam(() => http.post(u + "/ngung-kinh-doanh", { lyDo }), "Đã ngừng kinh doanh " + m.ten)} />}
      {hop === "tu-choi" && <XacNhan tieuDe={`Từ chối ${cho.phutDeXuat} phút`} lyDo nut="Từ chối" busy={busy} onDong={() => setHop(null)} onOk={(lyDo) => lam(() => http.post(`/thuc-don/de-xuat-thoi-gian/${cho.id}/tu-choi`, { lyDo }), "Đã từ chối đề xuất")} />}
    </The>
  );
}

function BepTruong({ m, lam, busy }) {
  const [f, dat] = useForm({ phut: m.thoiGianChuanPhut + 2, lyDo: "" });
  const cho = m.deXuat.find((x) => x.trangThai === "Chờ duyệt");
  const r = m.thoiGianRaMonHomNay, l = m.lanDoiThoiGianGanNhat;
  return (
    <The tieuDe={m.ten} phu={`${m.ma}, ${m.nhomMon.ten}, ${m.donViBan}, trạm ${m.noiCheBien.toLowerCase()}`} tag={<Tag>{m.trangThai}</Tag>}
      chan={!cho && <Nut loai="primary" icon="send" disabled={busy || !(f.phut > 0) || f.phut === m.thoiGianChuanPhut || !f.lyDo.trim()} onClick={() => lam(() => http.post(`/thuc-don/mon/${m.id}/de-xuat-thoi-gian`, { phutDeXuat: f.phut, lyDo: f.lyDo.trim() }), "Đã gửi chủ quán duyệt")}>Gửi chủ quán duyệt</Nut>}>
      <Kv ds={[["Thời gian chuẩn hiện hành", `${m.thoiGianChuanPhut} phút`], ["Thời gian ra món hôm nay", r && r.soDong ? `Trung bình ${sl(r.trungBinhPhut)} phút, trễ hạn ${r.soTreHan}/${r.soDong} dòng` : "Chưa có dòng nào"], ["Lần đổi gần nhất", l ? `${ngayGio(l.thoiDiem)}, ${l.tuPhut} → ${l.denPhut} phút` : "Chưa đổi lần nào"], ["Định mức", m.dinhMucHienHanh && m.dinhMucHienHanh.tomTat]]} />
      <h3 className="mt-6">Đề xuất thời gian chuẩn</h3>
      {cho ? <div className="mt-2"><Nhac loai="warning" icon="hourglass"><b>Chờ chủ quán duyệt: {cho.phutHienTai} → {cho.phutDeXuat} phút, gửi {ngayGio(cho.thoiDiemDeXuat)}.</b> Lý do: {cho.lyDo} <Nut nho loai="text" icon="undo-2" disabled={busy} onClick={() => lam(() => http.post(`/thuc-don/de-xuat-thoi-gian/${cho.id}/rut-lai`), "Đã rút đề xuất")}>Rút lại đề xuất</Nut></Nhac></div> : (
        <div className="form-grid mt-3">
          <Truong nhan="Số phút đề xuất" bb c={4} goi={`Hiện ${m.thoiGianChuanPhut} phút`}><SoLuong gt={f.phut} onDoi={dat("phut")} /></Truong>
          <Truong nhan="Lý do" bb c={8}><Dai gt={f.lyDo} onDoi={dat("lyDo")} placeholder="Căn cứ đề xuất, ví dụ số dòng trễ hạn" /></Truong>
        </div>
      )}
      {m.deXuat.filter((x) => x !== cho).length > 0 && <div className="history mt-4">{m.deXuat.filter((x) => x !== cho).map((x) => <div className="ev" key={x.id}><div className="t">{ngayGio(x.thoiDiemDeXuat)}, {x.trangThai}</div>{x.phutHienTai} → {x.phutDeXuat} phút{x.lyDoTuChoi ? ", " + x.lyDoTuChoi : ""}</div>)}</div>}
    </The>
  );
}
