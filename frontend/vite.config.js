import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";

// Khi có máy chủ API (ví dụ http://localhost:8080), đặt VITE_API_PROXY trong .env.local
// để /api/* trong lúc phát triển được chuyển tới đó, tránh lỗi CORS.
export default defineConfig(({ mode }) => {
  const target = loadEnv(mode, process.cwd(), "").VITE_API_PROXY;
  return {
    plugins: [react()],
    server: {
      port: 5173,
      proxy: target ? { "/api": { target, changeOrigin: true } } : undefined,
    },
  };
});
