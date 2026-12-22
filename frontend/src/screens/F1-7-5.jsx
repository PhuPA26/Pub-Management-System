import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chips, Nut, Tai, The, Trang, useKy, useLam, useScreen } from "../shell";

export const meta = { screen: "F1.7.5", api: true };
const pt = (n) => (n == null ? "—" : n.toLocaleString("vi-VN") + "%");
const tg = (s) => (s == null ? "—" : `${Math.floor(s / 60)} phút ${String(s % 60).padStart(2, "0")} giây`);

export default function ScreenF1_7_5() {
  const { role } = useScreen();
  const laKho = role === "kho";
  const ky = useKy();
  const [noi, setNoi] = useState("");
  const q = useApi(() => (ky.q ? http.get("/bao-cao/ra-mon", { ...ky.q, noiCheBien: noi }) : null), [ky.khoa, noi]);
  const { lam, busy, tb } = useLam();
  return (
    <Trang tieuDe="Thời gian ra món và món bị chặn" tb={tb} ctx="Tính từ lúc gửi (hoặc phục vụ xác nhận dòng QR) đến lúc bếp, bar báo xong" acts={!laKho && <Nut icon="file-spreadsheet" disabled={busy || !ky.q} onClick={() => lam(() => http.taiFile("/bao-cao/ra-mon", { ...ky.q, noiCheBien: noi, dinhDang: "xlsx" }))}>Xuất Excel</Nut>}
      toolbar={<>{ky.o}{!laKho && <Chips gt={noi} onDoi={setNoi} ds={[["", "Tất cả trạm"], ["Bếp", "Bếp"], ["Bếp nướng", "Bếp nướng"], ["Bar", "Bar"]]} />}</>}>
      <Tai q={q} nhac={ky.nhac}>{(d) => {
        const khung = d.treTheoKhungGio ? [...new Set(d.treTheoKhungGio.map((x) => x.khung))].map((k) => [k, d.treTheoKhungGio.filter((x) => x.khung === k).reduce((s, x) => s + x.soTre, 0)]) : [];
        const max = Math.max(1, ...khung.map((x) => x[1]));
        return (
          <>
            {d.theoTram && <Bang khoa="noiCheBien" ds={d.theoTram} trong="Chưa có món nào làm xong trong kỳ." lop={(x) => (x.tyLeTre > 5 ? "warn" : "")} cot={[{ t: "Nơi làm", b: 1, r: (x) => x.noiCheBien }, { t: "Số món", num: 1, r: (x) => x.soMon }, { t: "Thời gian trung bình", num: 1, r: (x) => tg(x.trungBinhGiay) }, { t: "Trễ hạn", num: 1, b: 1, r: (x) => x.treHan }, { t: "Tỷ lệ trễ", num: 1, r: (x) => pt(x.tyLeTre) }, { t: "Trễ nhiều nhất", r: (x) => (x.treNhieuNhat ? `${x.treNhieuNhat.mon}${x.treNhieuNhat.khung ? ", " + x.treNhieuNhat.khung : ""} (${x.treNhieuNhat.soLan} lần)` : "—") }]}
              chan={d.caQuan.soMon > 0 && <tr><td>Cả quán</td><td className="num">{d.caQuan.soMon}</td><td className="num">{tg(d.caQuan.trungBinhGiay)}</td><td className="num">{d.caQuan.treHan}</td><td className="num">{pt(d.caQuan.tyLeTre)}</td><td /></tr>} />}
            <div className={laKho ? undefined : "grid g2"}>
              {khung.length > 0 && <The tieuDe={"Dòng trễ hạn theo khung giờ" + (noi ? ", " + noi : "")}><div className="bars" style={{ height: 140 }}>{khung.map(([k, n]) => <div key={k} className={"b" + (n === max ? " hi" : "")} style={{ height: (n / max) * 100 + "%" }} title={`${k}: ${n} dòng`}>{n > 0 && <span className="bars-v">{n}</span>}</div>)}</div><div className="bars-x">{khung.map(([k]) => <span key={k}>{k}</span>)}</div></The>}
              <The tieuDe="Món bị chặn do hết tồn"><Bang gon khoa="monId" ds={d.monBiChan} trong="Không có lượt gọi nào bị chặn." cot={[{ t: "Món", b: 1, r: (x) => x.ten }, { t: "Lần bị chặn", num: 1, r: (x) => x.soLan }, { t: "Từ lúc", r: (x) => x.tuLuc }, { t: "Nguyên liệu thiếu", r: (x) => x.nguyenLieuThieu.join(", ") }, { t: "Nguồn", sm: 1, r: (x) => `Phục vụ ${x.nguon["Phục vụ"]}, QR ${x.nguon.QR}` }]} /></The>
            </div>
            {d.theoMon && d.theoMon.length > 0 && <The tieuDe="Theo món"><Bang gon khoa={(x) => x.ma + x.noiCheBien} ds={[...d.theoMon].sort((a, b) => b.treHan - a.treHan || b.soMon - a.soMon)} cot={[{ t: "Món", b: 1, r: (x) => x.ten }, { t: "Nơi làm", r: (x) => x.noiCheBien }, { t: "Số món", num: 1, r: (x) => x.soMon }, { t: "Trung bình", num: 1, r: (x) => tg(x.trungBinhGiay) }, { t: "Trễ hạn", num: 1, r: (x) => x.treHan }, { t: "Trễ trung bình", num: 1, r: (x) => (x.phutTreTrungBinh == null ? "—" : x.phutTreTrungBinh.toLocaleString("vi-VN") + " phút") }, { t: "Tỷ lệ trễ", num: 1, r: (x) => pt(x.tyLeTre) }]} /></The>}
          </>
        );
      }}</Tai>
    </Trang>
  );
}
