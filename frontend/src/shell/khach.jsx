/* Phần dùng chung của các trang dành cho khách: ảnh món, thẻ voucher, cột trái trang tài khoản */
import { Link } from "react-router-dom";
import { anh } from "../api/client";
import { ANH_MAU } from "../data/anhMon";
import { screenPath } from "../data/bfd";
import { Icon } from "./Icon";
import { ngay, so, tien } from "./tien";

/* Ảnh quán tải lên (F1.3.2) nằm trên; chưa có hoặc file không còn thì lớp ảnh mẫu bên dưới hiện ra */
export const nenMon = (m, nho) => { const mau = ANH_MAU[m.ten] && ANH_MAU[m.ten].tep; const ds = [m.anh && anh(m.anh), mau && (nho ? mau.replace("/mon/", "/mon/nho/") : mau)].filter(Boolean); return ds.length ? { backgroundImage: ds.map((x) => `url("${x}")`).join(", ") } : {}; };

/* Nội dung chi tiết một món, dùng ở trang /thuc-don/:id và hộp xem món khi gọi qua QR.
   m: món từ GET /app-khach/thuc-don; doUong: nhóm không phải món ăn; children: nút hành động */
export function ChiTietMon({ m, doUong, Ten = "h1", children }) {
  const nguon = !m.anh && ANH_MAU[m.ten]; /* giấy phép mở yêu cầu ghi tác giả */
  return (
    <article className="mon-ct">
      <div className="photo" style={nenMon(m)}>{!nenMon(m).backgroundImage && <Icon name={doUong ? "beer" : "utensils"} />}</div>
      <div className="mon-ct-b">
        <Ten id="mon-ct-ten">{m.ten}</Ten>
        <div className="row wrap" style={{ gap: 10 }}><span className="price">{tien(m.gia)}</span><span className="muted">/ {m.donViBan}</span>{!m.conBan ? <span className="tag s-danger nodot">Hết món</span> : m.banChay && <span className="tag s-warning nodot">{m.banChay}</span>}</div>
        <div className="mon-ct-tg"><Icon name="clock-3" /><div>
          <b>{doUong ? "Mang ra" : "Chế biến"} trong khoảng {m.thoiGianPhut} phút</b>
          <span className="sm muted">{m.laTrungBinh ? "Trung bình 30 ngày gần đây, tính từ lúc món được chuyển xuống " : "Thời gian dự kiến, tính từ lúc món được chuyển xuống "}{doUong ? "quầy" : "bếp"}. Giờ đông khách có thể lâu hơn.</span>
        </div></div>
        <p className="mon-ct-mt">{m.moTa || "Quán chưa có mô tả cho món này. Bạn hỏi phục vụ để biết thêm nhé."}</p>
        {children}
        {nguon && <p className="cap muted">Ảnh minh họa: <a href={nguon.trang} target="_blank" rel="noreferrer">{nguon.tacGia}</a>, {nguon.giayPhep}, đã cắt</p>}
      </div>
    </article>
  );
}

export const mucGiam = (v) => (v.loaiGiam === "%" ? `${so(v.mucGiam)}%` : tien(v.mucGiam));
export const moTaVoucher = (v) => [`Giảm ${mucGiam(v)}`, v.giamToiDa && `tối đa ${tien(v.giamToiDa)}`].filter(Boolean).join(", ");
export function TheVoucher({ v }) {
  return (
    <div className={"voucher" + (v.trangThai === "Còn hiệu lực" ? "" : " used")}>
      <div className="val"><span>{v.loaiGiam === "%" ? mucGiam(v) : so(v.mucGiam)}<small>{v.nguon.toLowerCase()}</small></span></div>
      <div className="bd"><div className="b">{moTaVoucher(v)}</div>
        <div className="cap muted">{v.hoaDonToiThieu ? `Hóa đơn từ ${tien(v.hoaDonToiThieu)}, ` : ""}{v.phamVi !== "Tất cả" ? `chỉ ${v.phamVi.toLowerCase()}, ` : ""}hạn {ngay(v.hanDung)}</div>
        <div className="cap mt-2">{v.ten}, {v.ma}{v.trangThai !== "Còn hiệu lực" ? `, ${v.trangThai.toLowerCase()}` : ""}{v.tienGiamThucTe ? `, giảm ${tien(v.tienGiamThucTe)}` : ""}</div></div>
    </div>
  );
}

export function CotTaiKhoan({ dang, the, children }) {
  return (
    <aside className="acc-side">
      <div className="member">{the}</div>
      <nav className="acc-nav">
        {[["F1.8.2", "id-card", "Tài khoản của tôi"], ["F1.8.3", "ticket", "Ví voucher và đổi điểm"], ["F1.8.4", "calendar-check", "Đặt bàn của tôi"]].map(([c, i, n]) => <Link key={c} className={dang === c ? "on" : undefined} to={screenPath(c)}><Icon name={i} />{n}</Link>)}
        {children}
      </nav>
    </aside>
  );
}
