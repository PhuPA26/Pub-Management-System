/* Phiên làm việc lưu ở localStorage, như bản HTML:
   sq-role          tài khoản nhân viên đang dùng (khóa trong ROLES)
   sq-duty-<role>   người trực của máy dùng chung
   sq-member        tên thành viên đang đăng nhập trên trang khách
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
