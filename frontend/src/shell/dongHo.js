import { useEffect, useState } from "react";
import { heThongApi } from "../api/services";

/* Đồng hồ hệ thống của máy chủ (có thể là giờ giả lập khi demo). Lấy mốc một lần khi mở màn rồi tự chạy theo
   đồng hồ của trình duyệt. Trả null khi chưa lấy được; live = false thì không gọi máy chủ. */
const THU = ["Chủ nhật", "Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy"];
const hai = (n) => String(n).padStart(2, "0");
const ngayViet = (d) => `${hai(d.getDate())}/${hai(d.getMonth() + 1)}/${d.getFullYear()}`;

let lech = null; /* giờ máy chủ − giờ trình duyệt (ms) */

function docGio() {
  if (lech == null) return null;
  const d = new Date(Date.now() + lech);
  /* Ngày kinh doanh kéo dài đến 06:00 hôm sau */
  const kd = new Date(d.getTime() - 6 * 3600 * 1000);
  return {
    ngay: `${THU[d.getDay()]} ${ngayViet(d)}${kd.getDate() !== d.getDate() ? ", Ngày kinh doanh " + ngayViet(kd) : ""}`,
    gio: `${hai(d.getHours())}:${hai(d.getMinutes())}`,
  };
}

/* Số phút đã qua từ thoiDiem ("YYYY-MM-DD HH:MM:SS") theo giờ máy chủ; phutToi là số phút còn lại. Chưa có giờ máy chủ thì
   trả null: màn không được đoán "còn hạn" hay "quá hạn". Màn dùng hai hàm này gọi thêm useScreen() để vẽ lại khi đồng hồ về
   và khi sang phút mới. */
export const phutToi = (thoiDiem) => { const p = phutTu(thoiDiem); return p == null ? null : -p; };
export const phutTu = (thoiDiem) => lech == null ? null : Math.floor((Date.now() + lech - new Date(thoiDiem.replace(" ", "T")).getTime()) / 60000);

export function useDongHo(live) {
  const [gio, setGio] = useState(docGio);
  useEffect(() => {
    if (!live) return;
    let con = true;
    const ve = () => con && setGio((cu) => { const moi = docGio(); return cu && moi && cu.gio === moi.gio && cu.ngay === moi.ngay ? cu : moi; });
    const lay = () => heThongApi.dongHo().then((r) => { lech = new Date(r.bayGio.replace(" ", "T")).getTime() - Date.now(); ve(); }, () => {});
    lay();
    const t = setInterval(() => { if (lech == null) lay(); else ve(); }, 5000); /* lần đầu mất mạng thì hỏi lại */
    return () => { con = false; clearInterval(t); };
  }, [live]);
  return live ? gio : null;
}
