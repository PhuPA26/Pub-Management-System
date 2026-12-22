import { useState } from "react";
import { Link } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Chips, Chon, Chu, DanhSach, Nhac, Nut, Seg, Tag, Tai, The, Tim, Trang, Truong, initials, useCham, useForm, useLam, useNgayKd } from "../shell";

export const meta = { screen: "F1.6.1", api: true };
const TRUONG = ["hoTen", "ngaySinh", "sdt", "soCccd", "diaChi", "viTriId", "hinhThuc", "ngayNghiViec"];

export default function ScreenF1_6_1() {
  const [loc, setLoc] = useState("");
  const [tim, setTim] = useState("");
  const [chon, setChon] = useState(null);
  const tk = useCham(tim);
  const nghi = loc === "nghi";
  const vt = useApi(() => http.get("/nhan-vien/vi-tri"), []);
  const q = useApi(() => http.get("/nhan-vien/ho-so", { trangThai: nghi ? "Đã nghỉ" : "Đang làm", viTriId: nghi ? "" : loc, tuKhoa: tk.trim(), soDong: 200 }), [loc, tk]);
  const { lam, busy, tb } = useLam(q.reload);
  const dem = (q.data && q.data.demTheo) || {};
  const viTri = vt.data || [];
  return (
    <Trang tieuDe="Hồ sơ nhân viên" tb={tb} ctx="Số CCCD chỉ chủ quán xem, mỗi lần xem đều ghi nhật ký" acts={<Nut icon="user-plus" onClick={() => setChon("moi")}>Thêm nhân viên</Nut>}
      toolbar={<><Tim gt={tim} onDoi={setTim} goiY="Tìm tên, số điện thoại" /><Chips gt={loc} onDoi={(v) => { setLoc(v); setChon(null); }} ds={[["", "Đang làm"], ...viTri.map((v) => [v.id, v.ten, dem[v.ten]]), ["nghi", "Đã nghỉ", dem["Đã nghỉ"]]]} /></>}>
      <Tai q={q}>{(d) => {
        const n = chon === "moi" ? null : d.duLieu.find((x) => x.id === chon) || d.duLieu[0];
        return (
          <div className="split">
            <DanhSach chon={chon === "moi" ? null : n && n.id} onChon={setChon} trong="Không có nhân viên nào." ds={d.duLieu.map((x) => ({ k: x.id, t1: x.hoTen, t2: `${x.ma}, ${x.viTri.ten}` }))} />
            {chon === "moi" || n ? <HoSo key={chon === "moi" ? "moi" : n.id + n.trangThai} n={n} viTri={viTri} lam={lam} busy={busy} onXong={setChon} /> : <div className="card"><div className="card-b muted">Không có nhân viên nào.</div></div>}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function HoSo({ n, viTri, lam, busy, onXong }) {
  const homNay = useNgayKd();
  const dau = n ? { ...n, viTriId: n.viTri.id } : { ma: "", hoTen: "", ngaySinh: null, sdt: "", soCccd: "", diaChi: "", viTriId: null, hinhThuc: "Chính thức", ngayVaoLam: "" };
  const [f, dat, het] = useForm(dau);
  const [hien, setHien] = useState(false);
  const vao = f.ngayVaoLam || homNay;
  const luu = async () => {
    if (n) {
      const doi = Object.fromEntries(TRUONG.filter((k) => f[k] !== dau[k] && !(k === "soCccd" && hien && f.soCccd === hien)).map((k) => [k, f[k] || null]));
      if (!Object.keys(doi).length) return;
      const r = await lam(() => http.patch(`/nhan-vien/ho-so/${n.id}`, doi), "Đã lưu hồ sơ");
      if (r && doi.ngayNghiViec) onXong(null);
    } else {
      const r = await lam(() => http.post("/nhan-vien/ho-so", { ma: f.ma.trim() || null, hoTen: f.hoTen.trim(), ngaySinh: f.ngaySinh || null, sdt: f.sdt.trim() || null, soCccd: f.soCccd.trim() || null, diaChi: f.diaChi.trim() || null, viTriId: f.viTriId, hinhThuc: f.hinhThuc, ngayVaoLam: vao }), (x) => `Đã thêm ${x.ma} ${x.hoTen}`);
      if (r) onXong(r.id);
    }
  };
  const xemCccd = async () => { const r = await lam(() => http.get(`/nhan-vien/ho-so/${n.id}/cccd`)); if (r) { setHien(r.soCccd); dat("soCccd")(r.soCccd); } };
  return (
    <The tieuDe={<span className="row">{n && <span className="avatar">{initials(n.hoTen)}</span>}{n ? n.hoTen : "Nhân viên mới"}</span>} phu={n && `${n.ma}, ${n.taiKhoan ? "tài khoản " + n.taiKhoan.tenDangNhap : "chưa có tài khoản"}`} tag={n && <Tag>{n.trangThai}</Tag>}
      chan={<>{n && <Link className="btn btn-text" to={screenPath("F1.0.2")}>Tài khoản và phân quyền</Link>}<span className="grow" /><Nut loai="text" onClick={() => { het(dau); setHien(false); if (!n) onXong(null); }}>Hủy thay đổi</Nut><Nut loai="primary" disabled={busy || !f.hoTen.trim() || !f.viTriId || !vao} onClick={luu}>Lưu hồ sơ</Nut></>}>
      <div className="fs"><div className="fs-t">Công việc</div><div className="form-grid">
        {!n && <Truong nhan="Mã nhân viên" c={4} goi="Để trống thì hệ thống tự cấp"><Chu gt={f.ma} onDoi={dat("ma")} /></Truong>}
        <Truong nhan="Vị trí" bb c={4}><Chon gt={f.viTriId} onDoi={dat("viTriId")} ds={viTri.map((v) => [v.id, v.ten])} /></Truong>
        <Truong nhan="Ngày vào làm" bb c={4}><Chu type="date" disabled={!!n} gt={vao} onDoi={dat("ngayVaoLam")} /></Truong>
        {n && <Truong nhan="Ngày nghỉ việc" c={4} goi="Khóa tài khoản từ ngày này; không được còn ca từ ngày này trở đi"><Chu type="date" gt={f.ngayNghiViec} onDoi={dat("ngayNghiViec")} /></Truong>}
        <Truong nhan="Hình thức" c={4}><Seg gt={f.hinhThuc} onDoi={dat("hinhThuc")} ds={[["Chính thức", "Chính thức"], ["Bán thời gian", "Bán thời gian"]]} /></Truong>
      </div></div>
      <div className="fs mt-6"><div className="fs-t">Liên hệ</div><div className="form-grid">
        <Truong nhan="Họ tên" bb c={4}><Chu gt={f.hoTen} onDoi={dat("hoTen")} /></Truong>
        <Truong nhan="Ngày sinh" c={4}><Chu type="date" gt={f.ngaySinh} onDoi={dat("ngaySinh")} /></Truong>
        <Truong nhan="Số điện thoại" c={4}><Chu inputMode="tel" gt={f.sdt} onDoi={dat("sdt")} /></Truong>
        <Truong nhan="Số CCCD" c={4}><div className="row"><Chu className="input grow" aria-label="Số CCCD" gt={f.soCccd} disabled={!!n && !!n.soCccd && !hien} onDoi={dat("soCccd")} />{n && n.soCccd && !hien && <Nut nho icon="eye" disabled={busy} onClick={xemCccd}>Hiện</Nut>}</div></Truong>
        <Truong nhan="Địa chỉ" c={8}><Chu gt={f.diaChi} onDoi={dat("diaChi")} /></Truong>
      </div></div>
      {n && !n.taiKhoan && <div className="mt-4"><Nhac loai="warning" icon="key-round">Nhân viên chưa có tài khoản nên chưa chấm công được. Tạo ở màn Tài khoản và phân quyền.</Nhac></div>}
    </The>
  );
}
