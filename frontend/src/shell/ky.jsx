import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Chips, Chu } from "./bo";

/* Ngày kinh doanh hiện tại của máy chủ ("2026-11-14"), null khi chưa lấy được */
export function useNgayKd() {
  const q = useApi(() => http.get("/he-thong/dong-ho"), []);
  return q.data ? q.data.ngayKd : null;
}

/* Kỳ của các báo cáo F1.7. ky.q là tham số gửi máy chủ, null khi chưa đủ ngày;
   ky.nhac nói vì sao chưa đủ, đưa vào <Tai nhac>; ky.o là phần chọn kỳ đặt ở toolbar */
export function useKy() {
  const homNay = useNgayKd();
  const [loai, setLoai] = useState("ngay");
  const [neo, setNeo] = useState("");
  const [tu, setTu] = useState("");
  const [den, setDen] = useState("");
  const ngay = neo || homNay;
  const q = loai === "tuy-chon" ? (tu && den && tu <= den ? { ky: loai, tuNgay: tu, denNgay: den } : null) : ngay ? { ky: loai, ngay } : null;
  const nhac = loai !== "tuy-chon" || q ? null : tu && den ? "Khoảng ngày không hợp lệ: từ ngày đang sau đến ngày. Chọn lại để xem báo cáo." : "Chọn từ ngày và đến ngày để xem báo cáo.";
  const o = (
    <>
      <Chips gt={loai} onDoi={setLoai} ds={[["ngay", "Ngày"], ["tuan", "Tuần"], ["thang", "Tháng"], ["tuy-chon", "Tùy chọn"]]} />
      {loai === "tuy-chon"
        ? <><Chu type="date" aria-label="Từ ngày" style={{ width: 160 }} gt={tu} onDoi={setTu} /><Chu type="date" aria-label="Đến ngày" style={{ width: 160 }} gt={den} onDoi={setDen} /></>
        : <Chu type="date" aria-label="Ngày trong kỳ" style={{ width: 160 }} gt={ngay} onDoi={setNeo} />}
    </>
  );
  return { q, o, nhac, khoa: JSON.stringify(q) };
}
