/* Phiên làm việc lưu ở localStorage, như bản HTML:
   sq-role          tài khoản nhân viên đang dùng (khóa trong ROLES)
   sq-duty-<role>   người trực của máy dùng chung
   sq-member        tên thành viên đang đăng nhập trên trang khách
   sq-khoa, sq-thao-tac  màn hình đang khóa; lần thao tác cuối (mili giây)
   Bỏ tích "Ghi nhớ đăng nhập" thì các khóa của phiên nhân viên (CUA_PHIEN) nằm ở sessionStorage: chỉ dùng trong tab đó,
   đóng tab hoặc trình duyệt là hết. sq-tam ở sessionStorage đánh dấu tab đang dùng kiểu này.
   Khi có API đăng nhập thật, thay phần đọc/ghi ở đây bằng token trả về từ máy chủ. */
import { useSyncExternalStore } from "react";

const listeners = new Set();
let version = 0;
const emit = () => { version++; listeners.forEach((l) => l()); };

const CUA_PHIEN = ["sq-token", "sq-phien", "sq-role", "sq-khoa", "sq-thao-tac"];
const TAM = "sq-tam";
const kho = (k) => (CUA_PHIEN.includes(k) && sessionStorage.getItem(TAM) ? sessionStorage : localStorage);

export const store = {
  get(k) { try { return kho(k).getItem(k); } catch { return null; } },
  set(k, v) { try { kho(k).setItem(k, v); } catch { /* bỏ qua */ } emit(); },
  del(k) { try { kho(k).removeItem(k); } catch { /* bỏ qua */ } emit(); },
};

/* Gọi khi đăng nhập xong, trước khi ghi token. Đổi nơi lưu thì mang theo những gì đang có, nhất là cờ khóa màn:
   mở máy ở bước mật khẩu, chưa nhập PIN, không được làm mất khóa (QT-NV-07) */
export function datGhiNho(nho) {
  try {
    if (!!nho === !sessionStorage.getItem(TAM)) return;
    const cu = CUA_PHIEN.map((k) => [k, kho(k).getItem(k)]);
    CUA_PHIEN.forEach((k) => { localStorage.removeItem(k); sessionStorage.removeItem(k); });
    if (nho) sessionStorage.removeItem(TAM); else sessionStorage.setItem(TAM, "1");
    cu.forEach(([k, v]) => { if (v != null) kho(k).setItem(k, v); });
  } catch { /* bỏ qua */ }
}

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

/* Khóa màn hình khi không thao tác (NFR-02, QT-NV-07). Lưu cùng chỗ với phiên để tải lại trang, mở tab khác hay
   bấm nút quay lại của trình duyệt không lọt qua màn khóa. Chỉ nhập đúng PIN, đăng nhập lại hoặc đăng xuất mới gỡ khóa. */
const KHOA = "sq-khoa";
const THAO_TAC = "sq-thao-tac";
export const khoaMan = {
  dangKhoa: () => store.get(KHOA) === "1",
  khoa: () => store.set(KHOA, "1"),
  mo() { khoaMan.thaoTac(); store.del(KHOA); },
  xoa() { store.del(THAO_TAC); store.del(KHOA); },
  /* Ghi thẳng, không báo vẽ lại: hàm này chạy ở mỗi lần di chuột */
  thaoTac() { try { kho(THAO_TAC).setItem(THAO_TAC, String(Date.now())); } catch { /* bỏ qua */ } },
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
