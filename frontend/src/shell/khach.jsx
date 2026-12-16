/* Phần dùng chung của các trang dành cho khách: ảnh món, thẻ voucher, cột trái trang tài khoản */
import { Link } from "react-router-dom";
import { anh } from "../api/client";
import { screenPath } from "../data/bfd";
import { Icon } from "./Icon";
import { ngay, so, tien } from "./tien";

const U = (id) => `https://images.unsplash.com/photo-${id}?w=600&q=70&auto=format&fit=crop`;
/* Ảnh minh họa của thực đơn mẫu, dùng khi quán chưa tải ảnh món lên (F1.3.2) */
const ANH_MAU = {
  "Nem chua rán": U("1626082927389-6cd097cdc6ec"), "Ngô chiên bơ": U("1562967914-608f82629710"), "Ba chỉ nướng": U("1558030006-450675393462"), "Lẩu thái hải sản": U("1559847844-5315695dadae"),
  "Gà rang muối (nửa con)": U("1569058242253-92a9c755a0ec"), "Mực nướng sa tế": U("1544025162-d76694265947"), "Bia hơi": U("1608270586620-248524c67de9"), "Bia Hà Nội chai 450 ml": U("1600788886242-5c96aabe3757"),
};
/* Ảnh của quán nằm trên; file không còn thì lớp ảnh mẫu bên dưới hiện ra */
export const nenMon = (m) => { const ds = [m.anh && anh(m.anh), ANH_MAU[m.ten]].filter(Boolean); return ds.length ? { backgroundImage: ds.map((x) => `url("${x}")`).join(", ") } : {}; };

export const mucGiam = (v) => (v.loaiGiam === "%" ? `${so(v.mucGiam)}%` : tien(v.mucGiam));
export const moTaVoucher = (v) => [`Giảm ${mucGiam(v)}`, v.giamToiDa && `tối đa ${tien(v.giamToiDa)}`].filter(Boolean).join(", ");
export function TheVoucher({ v }) {
  return (
    <div className={"voucher" + (v.trangThai === "Còn hiệu lực" ? "" : " used")}>
      <div className="val"><span>{v.loaiGiam === "%" ? mucGiam(v) : so(v.mucGiam)}<small>{v.nguon.toLowerCase()}</small></span></div>
      <div className="bd"><div className="b">{moTaVoucher(v)}</div>
        <div className="cap muted">{v.hoaDonToiThieu ? `Hóa đơn từ ${tien(v.hoaDonToiThieu)} · ` : ""}{v.phamVi !== "Tất cả" ? `chỉ ${v.phamVi.toLowerCase()} · ` : ""}hạn {ngay(v.hanDung)}</div>
        <div className="cap mt-2">{v.ten} · {v.ma}{v.trangThai !== "Còn hiệu lực" ? ` · ${v.trangThai.toLowerCase()}` : ""}{v.tienGiamThucTe ? `, giảm ${tien(v.tienGiamThucTe)}` : ""}</div></div>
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
