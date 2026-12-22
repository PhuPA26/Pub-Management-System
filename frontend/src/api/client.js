/* =========================================================
   Lớp gọi API của ứng dụng
   - Mặc định gọi backend thật ở VITE_API_URL ("/api", Vite chuyển tiếp sang cổng 8080).
   - VITE_USE_MOCK=true: dùng dữ liệu giả lập trong ./mock. Chỉ vài màn bán hàng đầu tiên có dữ liệu giả lập,
     các màn khác cần backend.
   Màn hình không gọi fetch trực tiếp mà gọi http ở đây, các hàm trong ./services, hoặc khach (token của khách).
   ========================================================= */
import { ApiError } from "./errors";
import { mockRequest } from "./mock";
import { khoaMan, store } from "../shell/session";

export { ApiError };
const BASE = import.meta.env.VITE_API_URL || "/api";
export const USE_MOCK = import.meta.env.VITE_USE_MOCK === "true";
const TOKEN_KEY = "sq-token";

export const token = {
  get: () => { try { return localStorage.getItem(TOKEN_KEY); } catch { return null; } },
  set: (t) => { try { t ? localStorage.setItem(TOKEN_KEY, t) : localStorage.removeItem(TOKEN_KEY); } catch { /* bỏ qua */ } },
};

/* Chạy với máy chủ thật mà không có token (ví dụ phiên cũ của chế độ giả lập) thì coi như chưa đăng nhập */
if (!USE_MOCK && (!token.get() || token.get().startsWith("mock-"))) ketThucPhien();

export function ketThucPhien() {
  token.set(null);
  store.del("sq-phien");
  store.del("sq-role");
  khoaMan.xoa();
}

/* Phiên của khách trên trang web: token riêng, tách khỏi token nhân viên để dùng cùng lúc trên một máy */
const TOKEN_KHACH = "sq-token-khach";
export const phienKhach = {
  token: () => store.get(TOKEN_KHACH),
  ghi(t, ten) { store.set(TOKEN_KHACH, t); store.set("sq-member", ten || "Thành viên"); },
  xoa() { store.del(TOKEN_KHACH); store.del("sq-member"); },
};
if (!USE_MOCK && !phienKhach.token()) store.del("sq-member");

export async function request(method, path, body, laKhach) {
  if (USE_MOCK) return mockRequest(method, path, body);
  const headers = { Accept: "application/json" };
  if (body !== undefined && !(body instanceof FormData)) headers["Content-Type"] = "application/json";
  const t = laKhach ? phienKhach.token() : token.get();
  if (t) headers.Authorization = "Bearer " + t;
  let res;
  try {
    res = await fetch(BASE + path, { method, headers, body: body === undefined || body instanceof FormData ? body : JSON.stringify(body) });
  } catch {
    throw new ApiError(0, "Không kết nối được máy chủ.");
  }
  const data = res.status === 204 ? null : await res.json().catch(() => null);
  if (!res.ok) {
    /* 401 ở /auth/* hoặc có mã SAI_DANG_NHAP (máy chấm công) là gõ sai mật khẩu, PIN; ở nơi khác là phiên hết hạn */
    if (laKhach) { if (res.status === 401 && path !== "/app-khach/dang-nhap") phienKhach.xoa(); }
    else if (res.status === 401 && !(data && data.ma === "SAI_DANG_NHAP") && (path === "/auth/toi" || !path.startsWith("/auth/"))) ketThucPhien();
    /* Vite proxy trả 5xx không có nội dung JSON khi backend chưa chạy */
    const loi = (data && data.message) || (res.status >= 500 ? "Không kết nối được máy chủ." : res.statusText);
    throw new ApiError(res.status, loi, data);
  }
  return data;
}

/* Đường dẫn ảnh do máy chủ trả (ví dụ "/tep/anh/x.jpg") → địa chỉ cho thẻ img */
export const anh = (p) => (p ? (p.startsWith(BASE) || /^https?:/.test(p) ? p : BASE + p) : null);

export const http = {
  get: (path, query) => request("GET", path + toQuery(query)),
  post: (path, body) => request("POST", path, body),
  put: (path, body) => request("PUT", path, body),
  patch: (path, body) => request("PATCH", path, body),
  del: (path) => request("DELETE", path),
  guiTep: (path, tep) => { const f = new FormData(); f.append("tep", tep); return request("POST", path, f); },
  /* Tải file (Xuất Excel): máy chủ trả file kèm tên trong Content-Disposition */
  async taiFile(path, query) {
    const res = await fetch(BASE + path + toQuery(query), { headers: { Authorization: "Bearer " + token.get() } });
    if (!res.ok) { const d = await res.json().catch(() => null); throw new ApiError(res.status, (d && d.message) || "Không tải được file.", d); }
    const ten = /filename\*=UTF-8''([^;]+)/i.exec(res.headers.get("Content-Disposition") || "");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(await res.blob());
    a.download = ten ? decodeURIComponent(ten[1]) : "xuat.xlsx";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  },
};

/* Gọi API với tư cách khách (trang web, gọi món QR); không đăng nhập vẫn gọi được các đường dẫn công khai */
export const khach = {
  get: (path, query) => request("GET", path + toQuery(query), undefined, true),
  post: (path, body) => request("POST", path, body, true),
  del: (path, body) => request("DELETE", path, body, true),
};

function toQuery(q) {
  if (!q) return "";
  const s = new URLSearchParams(Object.entries(q).filter(([, v]) => v != null && v !== "")).toString();
  return s ? "?" + s : "";
}
