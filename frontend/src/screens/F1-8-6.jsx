import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chips, DanhSach, Nhac, Nut, Tag, Tai, The, Tim, Trang, XacNhan, useCham, useLam, useScreen } from "../shell";
import { moTaVoucher } from "../shell/khach";
import { ngay, so, tien } from "../shell/tien";

export const meta = { screen: "F1.8.6", api: true };

export default function ScreenF1_8_6() {
  const { role } = useScreen();
  const [tim, setTim] = useState("");
  const [hang, setHang] = useState("");
  const [tt, setTt] = useState("");
  const [chon, setChon] = useState(null);
  const tk = useCham(tim).trim();
  const h = useApi(() => http.get("/hang-thanh-vien"), []);
  const q = useApi(() => http.get("/khach-hang", { tuKhoa: tk, hangId: typeof hang === "number" ? hang : "", lauChuaQuayLaiNgay: hang === "lau" ? 60 : "", trangThai: tt, soDong: 200 }), [tk, hang, tt]);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Hồ sơ khách hàng" tb={tb} ctx="Chủ quán thao tác; quản lý ca chỉ xem"
      toolbar={<><Tim gt={tim} onDoi={setTim} goiY="Tìm số điện thoại, tên, mã thành viên" /><Chips gt={hang} onDoi={setHang} ds={[["", "Mọi hạng"], ...(h.data || []).map((x) => [x.id, x.ten]), ["lau", "Từ 60 ngày chưa ghé"]]} /><Chips gt={tt} onDoi={setTt} ds={[["", "Mọi trạng thái"], ["Hoạt động", "Hoạt động"], ["Chưa kích hoạt", "Chưa kích hoạt"], ["Đã khóa", "Đã khóa"]]} /></>}>
      <Tai q={q}>{(d) => {
        const k = d.duLieu.find((x) => x.id === chon) || d.duLieu[0];
        return <div className="split"><DanhSach tieuDe={`${d.tongSo} khách`} chon={k && k.id} onChon={setChon} trong="Không có khách nào." ds={d.duLieu.map((x) => ({ k: x.id, t1: x.hoTen || x.sdt, tag: x.trangThai === "Hoạt động" ? <Tag mau={x.hang.laKhachQuen ? "s-brand" : "s-neutral"}>{x.hang.ten}</Tag> : <Tag>{x.trangThai}</Tag>, t2: `${x.sdt}, ${x.lanGheGanNhat ? "ghé " + ngay(x.lanGheGanNhat) : "chưa ghé lần nào"}` }))} />
          {k ? <HoSo key={k.id + k.trangThai} id={k.id} cq={role === "chuquan"} lam={lam} busy={busy} /> : <div className="card"><div className="card-b muted">Không có khách nào.</div></div>}</div>;
      }}</Tai>
    </Trang>
  );
}

function HoSo({ id, cq, lam, busy }) {
  const q = useApi(() => http.get("/khach-hang/" + id), [id]);
  const [hop, setHop] = useState(false);
  return (
    <Tai q={q}>{(k) => {
      const khoa = k.trangThai === "Đã khóa";
      const M = ([a, b, c]) => <div className="kpi" style={{ padding: 0 }} key={a}><div className="k">{a}</div><div className="v">{b}</div><div className="d muted">{c}</div></div>;
      return (
        <div className="stack-lg">
          <div className="card"><div className="card-h"><div><h2>{k.hoTen || "Chưa có tên"}</h2><div className="sm muted">{k.sdt}, {k.maThanhVien}{k.ngaySinh ? ", sinh " + ngay(k.ngaySinh) : ""}, {k.kenhTao.toLowerCase()} {ngay(k.ngayDangKy)}</div></div>
            <div className="row"><Tag>{k.trangThai}</Tag>{cq && (khoa ? <Nut nho icon="lock-open" disabled={busy} onClick={() => lam(() => http.post(`/khach-hang/${id}/mo-khoa`), "Đã mở khóa tài khoản")}>Mở khóa</Nut> : <Nut nho loai="danger-o" icon="lock" onClick={() => setHop(true)}>Khóa tài khoản</Nut>)}</div></div>
            <div className="card-b grid g4">{[["Hạng", k.hang.ten, k.hang.laKhachQuen ? "Khách quen" : ""], ["Chi tiêu 12 tháng", so(k.chiTieu12Thang), k.lenHang ? `Còn ${so(k.lenHang.conThieu)} để lên ${k.lenHang.hang}` : ""], ["Điểm", so(k.diemHienCo), ""], ["Hóa đơn", k.hoaDon.length, k.lanGheGanNhat ? "Gần nhất " + ngay(k.lanGheGanNhat) : ""]].map(M)}</div></div>
          {k.trangThai === "Chưa kích hoạt" && <Nhac loai="warning">Tài khoản do thu ngân tạo nhanh. Khách đăng ký trên web bằng số này thì dùng được điểm và voucher.</Nhac>}
          <div className="grid g2">
            <The tieuDe="Sổ điểm"><Bang gon khoa={(x, i) => i} ds={k.soDiem} trong="Chưa có giao dịch điểm." cot={[{ t: "Ngày", r: (x) => ngay(x.thoiDiem) }, { t: "Nội dung", r: (x) => x.loai }, { t: "Điểm", num: 1, r: (x) => <span className={x.soDiem > 0 ? "success-t" : "danger-t"}>{x.soDiem > 0 ? "+" : "−"}{so(Math.abs(x.soDiem))}</span> }]} /></The>
            <The tieuDe="Voucher"><Bang gon ds={k.voucher} trong="Chưa có voucher." cot={[{ t: "Voucher", r: (v) => <>{moTaVoucher(v)}<span className="sub">{v.ma}</span></> }, { t: "Nguồn", r: (v) => v.nguon }, { t: "Hạn", r: (v) => ngay(v.hanDung) }, { t: "Trạng thái", r: (v) => <Tag>{v.trangThai}</Tag> }]} /></The>
          </div>
          <The tieuDe="Hóa đơn"><Bang gon khoa="soHoaDon" ds={k.hoaDon} trong="Chưa có hóa đơn gắn tài khoản." cot={[{ t: "Ngày", r: (x) => ngay(x.ngayKd) }, { t: "Số hóa đơn", b: 1, r: (x) => x.soHoaDon }, { t: "Thanh toán", num: 1, r: (x) => tien(x.tongPhaiTra) }, { t: "Điểm", num: 1, r: (x) => "+" + so(x.diemCong) }]} /></The>
          {hop && <XacNhan tieuDe={"Khóa tài khoản " + (k.hoTen || k.sdt)} moTa="Tài khoản bị khóa không tích, không dùng được điểm và voucher." lyDo nut="Khóa" nguyHiem busy={busy} onDong={() => setHop(false)} onOk={(lyDo) => lam(() => http.post(`/khach-hang/${id}/khoa`, { lyDo }), "Đã khóa tài khoản")} />}
        </div>
      );
    }}</Tai>
  );
}
