import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";

// /api/* trong lúc phát triển được chuyển tới backend ở cổng 8080, tránh lỗi CORS.
// Backend ở máy hoặc cổng khác thì đặt VITE_API_PROXY trong .env.local.
export default defineConfig(({ mode }) => {
  const target = loadEnv(mode, process.cwd(), "").VITE_API_PROXY || "http://localhost:8080";
  return {
    plugins: [react()],
    server: {
      port: 5173,
      proxy: { "/api": { target, changeOrigin: true } },
    },
  };
});
