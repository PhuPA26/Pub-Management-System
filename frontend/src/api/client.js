/* =========================================================
   Lớp gọi API của ứng dụng
   - Có backend: đặt VITE_API_URL (mặc định "/api") và VITE_USE_MOCK=false trong .env.local.
   - Chưa có backend: mặc định dùng dữ liệu giả lập trong ./mock (lưu trong bộ nhớ trình duyệt).
   Màn hình không gọi fetch trực tiếp mà gọi các hàm trong ./services, nên đổi từ giả lập
   sang máy chủ thật chỉ cần đổi biến môi trường, không sửa màn.
   ========================================================= */
import { ApiError } from "./errors";
import { mockRequest } from "./mock";

export { ApiError };
const BASE = import.meta.env.VITE_API_URL || "/api";
export const USE_MOCK = import.meta.env.VITE_USE_MOCK !== "false";
const TOKEN_KEY = "sq-token";

export const token = {
  get: () => { try { return localStorage.getItem(TOKEN_KEY); } catch { return null; } },
  set: (t) => { try { t ? localStorage.setItem(TOKEN_KEY, t) : localStorage.removeItem(TOKEN_KEY); } catch { /* bỏ qua */ } },
};

export async function request(method, path, body) {
  if (USE_MOCK) return mockRequest(method, path, body);
  const headers = { Accept: "application/json" };
  if (body !== undefined) headers["Content-Type"] = "application/json";
  const t = token.get();
  if (t) headers.Authorization = "Bearer " + t;
  const res = await fetch(BASE + path, { method, headers, body: body !== undefined ? JSON.stringify(body) : undefined });
  const data = res.status === 204 ? null : await res.json().catch(() => null);
  if (!res.ok) throw new ApiError(res.status, (data && data.message) || res.statusText, data);
  return data;
}

export const http = {
  get: (path, query) => request("GET", path + toQuery(query)),
  post: (path, body) => request("POST", path, body),
  put: (path, body) => request("PUT", path, body),
  patch: (path, body) => request("PATCH", path, body),
  del: (path) => request("DELETE", path),
};

function toQuery(q) {
  if (!q) return "";
  const s = new URLSearchParams(Object.entries(q).filter(([, v]) => v != null && v !== "")).toString();
  return s ? "?" + s : "";
}
