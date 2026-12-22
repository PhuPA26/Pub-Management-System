/* Phiên làm việc lưu ở localStorage, như bản HTML:
   sq-role          tài khoản nhân viên đang dùng (khóa trong ROLES)
   sq-duty-<role>   người trực của máy dùng chung
   sq-member        tên thành viên đang đăng nhập trên trang khách
   sq-khoa, sq-thao-tac  màn hình đang khóa; lần thao tác cuối (mili giây)
   Khi có API đăng nhập thật, thay phần đọc/ghi ở đây bằng token trả về từ máy chủ. */
import { useSyncExternalStore } from "react";

const listeners = new Set();
let version = 0;
const emit = () => { version++; listeners.forEach((l) => l()); };

export const store = {
  get(k) { try { return localStorage.getItem(k); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch { /* bỏ qua */ } emit(); },
  del(k) { try { localStorage.removeItem(k); } catch { /* bỏ qua */ } emit(); },
};

/* Hook: vẽ lại khi phiên thay đổi (đổi người trực, đăng xuất, thành viên đăng nhập…) */
export function useSessionVersion() {
  return useSyncExternalStore(
    (cb) => { listeners.add(cb); return () => listeners.delete(cb); },
    () => version,
  );
}

/* Người thao tác và ca hiện tại do máy chủ trả khi đăng nhập (sq-phien): { hoTen, ca, chucDanh, phutTuKhoa } */
export const docPhien = () => { try { return JSON.parse(store.get("sq-phien")); } catch { return null; } };
export const ghiPhien = (p) => store.set("sq-phien", JSON.stringify(p));

/* Khóa màn hình khi không thao tác (NFR-02, QT-NV-07). Lưu ở localStorage để tải lại trang, mở tab khác hay
   bấm nút quay lại của trình duyệt không lọt qua màn khóa. Chỉ nhập đúng PIN, đăng nhập lại hoặc đăng xuất mới gỡ khóa. */
const KHOA = "sq-khoa";
const THAO_TAC = "sq-thao-tac";
export const khoaMan = {
  dangKhoa: () => store.get(KHOA) === "1",
  khoa: () => store.set(KHOA, "1"),
  mo() { khoaMan.thaoTac(); store.del(KHOA); },
  xoa() { store.del(THAO_TAC); store.del(KHOA); },
  /* Ghi thẳng, không báo vẽ lại: hàm này chạy ở mỗi lần di chuột */
  thaoTac() { try { localStorage.setItem(THAO_TAC, String(Date.now())); } catch { /* bỏ qua */ } },
  /* Số mili giây còn lại trước khi khóa, chung cho mọi tab. Chưa có mốc hoặc mốc ở tương lai (đồng hồ máy bị chỉnh lùi) thì đếm lại từ đầu */
  conLai(ms) {
    const truoc = Number(store.get(THAO_TAC));
    const qua = Date.now() - truoc;
    if (!truoc || qua < 0) { khoaMan.thaoTac(); return ms; }
    return ms - qua;
  },
};
/* Khóa hoặc mở khóa ở tab khác thì tab này vẽ lại theo */
window.addEventListener("storage", (e) => { if (e.key === KHOA) emit(); });
