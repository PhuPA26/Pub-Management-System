import { createContext, useContext, useEffect } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { USE_MOCK } from "../api/client";
import { Icon } from "./Icon";

/* Ngữ cảnh của màn đang mở: ngày, giờ, ca của người dùng, tài khoản đang dùng (khóa trong ROLES)
   và tên người dùng (do khung trang điền). Màn dùng role để hiện đúng phần của từng tài khoản. */
export const ScreenContext = createContext({ day: "", time: "", shift: "", role: "", who: "" });
export const useScreen = () => useContext(ScreenContext);

/* Dòng ngữ cảnh dưới tiêu đề: ngày, ca, giờ, nội dung riêng; mỗi mục một ô, cách nhau bằng khoảng trắng */
export function CtxLine({ extra }) {
  const { day, time, shift } = useScreen();
  return (
    <span className="ctx-line">
      {[day, shift, time, extra].filter(Boolean).map((x, i) => <span key={i}>{x}</span>)}
    </span>
  );
}

/* Quay lại: về trang trước nếu vừa đi từ một trang trong ứng dụng, nếu không thì về đường dẫn `to` */
export function BackLink({ to, onClick, ...rest }) {
  const navigate = useNavigate();
  const loc = useLocation();
  return (
    <Link
      to={to}
      onClick={(e) => {
        onClick && onClick(e);
        if (loc.key !== "default" && window.history.length > 1) { e.preventDefault(); navigate(-1); }
      }}
      {...rest}
    />
  );
}

/* Thêm class vào <body> trong lúc khung trang đang hiển thị */
export function useBodyClass(...names) {
  const key = names.filter(Boolean).join(" ");
  useEffect(() => {
    const list = key ? key.split(" ") : [];
    list.forEach((n) => document.body.classList.add(n));
    return () => list.forEach((n) => document.body.classList.remove(n));
  }, [key]);
}

/* Đóng mọi ô bật lên (.tb-pop) khi bấm ra ngoài */
export function useClickAway(active, close) {
  useEffect(() => {
    if (!active) return;
    const h = () => close();
    document.addEventListener("click", h);
    return () => document.removeEventListener("click", h);
  }, [active, close]);
}

export const initials = (n) => {
  const p = n.replace(/\(.*?\)/g, "").trim().split(/\s+/);
  /* Chữ đầu của họ và tên (Trần Văn Nam → TN), giống thẻ hồ sơ và máy chấm công (UI-08) */
  return (p.length > 1 ? p[0][0] + p[p.length - 1][0] : p[0].slice(0, 2)).toUpperCase();
};

/* Màn chưa khai báo meta.api vẫn hiện số liệu viết sẵn trong JSX: ghi rõ khi đang chạy với máy chủ thật */
export function NhanSoLieuMau({ meta }) {
  if (USE_MOCK || meta.api) return null;
  return <span className="tb-mau" title="Màn này chưa nối máy chủ: số liệu là mẫu, thao tác không được lưu.">Số liệu mẫu</span>;
}

export function Logo() {
  return (
    <>
      <span className="logo-mark"><Icon name="beer" /></span>
      <span className="logo-word">Sông Quê</span>
    </>
  );
}