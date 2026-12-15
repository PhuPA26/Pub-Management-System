import { useState } from "react";
import { Icon, useScreen } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-2-4.html.
   Màn chế biến theo trạm (BFD F1.2.4): máy bếp xem Bếp nóng, Bếp nướng; máy quầy bar xem Bar.
   Phiếu lấy từ order đã gửi; khi có backend, danh sách PHIEU đến từ API theo trạm. */
export const meta = { screen: "F1.2.4", time: "19:05" };

const BAY_GIO = 19 * 60 + 5.5; // 19:05:30, giờ mẫu của màn
const phut = (hhmm) => { const [h, m] = hhmm.split(":").map(Number); return h * 60 + m; };

const TRAM = {
  "bep-nong": "Bếp nóng",
  "bep-nuong": "Bếp nướng",
  bar: "Bar",
};
/* Trạm của từng máy (tài khoản) */
const TRAM_CUA_MAY = { bep: ["bep-nong", "bep-nuong"], bar: ["bar"] };

/* trangThai: cho = chờ làm, lam = đang làm. Hạn ra món = giờ gọi + thời gian chuẩn (QT-BG-09). */
const PHIEU = [
  { tram: "bep-nong", ban: "B05", goi: "18:45", han: "19:05", lam: true, mon: [[1, "Gà rang muối (nửa con)"]] },
  { tram: "bep-nong", ban: "B06", goi: "18:55", han: "19:07", lam: true, mon: [[1, "Lẩu thái hải sản"]], ghiChu: "Không hành" },
  { tram: "bep-nong", ban: "S03", goi: "18:58", han: "19:08", lam: true, mon: [[2, "Nem chua rán"]] },
  { tram: "bep-nong", ban: "B01", goi: "19:00", han: "19:08", lam: true, mon: [[1, "Ngô chiên bơ"]] },
  { tram: "bep-nong", ban: "P01", goi: "18:52", han: "19:12", lam: true, mon: [[2, "Gà rang muối (nửa con)"]] },
  { tram: "bep-nong", ban: "B12", goi: "19:04", han: "19:16", mon: [[1, "Lẩu thái hải sản"]], ghiChu: "Ít cay" },
  { tram: "bep-nong", ban: "B12", goi: "19:04", han: "19:14", mon: [[3, "Nem chua rán"]] },
  { tram: "bep-nong", ban: "B10", goi: "19:05", han: "19:13", mon: [[1, "Ngô chiên bơ"]] },
  { tram: "bep-nong", ban: "S07", goi: "19:05", han: "19:25", mon: [[1, "Gà rang muối (nửa con)"]] },
  /* Minh họa trạm bếp nướng và bar */
  { tram: "bep-nuong", ban: "B08", goi: "18:56", han: "19:10", lam: true, mon: [[1, "Ba chỉ nướng"]] },
  { tram: "bep-nuong", ban: "S01", goi: "19:02", han: "19:16", mon: [[2, "Ba chỉ nướng"]] },
  { tram: "bep-nuong", ban: "P04", goi: "19:03", han: "19:11", mon: [[2, "Mực nướng sa tế"]] },
  { tram: "bar", ban: "B05", goi: "19:03", han: "19:06", lam: true, mon: [[6, "Bia Hà Nội chai 450 ml"]] },
  { tram: "bar", ban: "S03", goi: "19:04", han: "19:07", mon: [[4, "Bia hơi"]] },
  { tram: "bar", ban: "P01", goi: "19:05", han: "19:08", mon: [[6, "Bia hơi"]] },
];

const HET_MON = {
  "bep-nong": [["Nem chua rán", false], ["Ngô chiên bơ", false], ["Gà rang muối", false], ["Lẩu thái hải sản", false], ["Rau muống xào tỏi", true]],
  "bep-nuong": [["Ba chỉ nướng", false], ["Mực nướng sa tế", false]],
  bar: [["Bia hơi", false], ["Bia Hà Nội chai 450 ml", false], ["Coca-Cola lon", false]],
};
const DA_XONG = {
  "bep-nong": [["B04 · Ngô chiên bơ × 1", "19:03"], ["B08 · Nem chua rán × 2", "19:01"]],
  "bep-nuong": [["S06 · Ba chỉ nướng × 1", "19:02"]],
  bar: [["B04 · Bia hơi × 2", "19:04"]],
};

/* Xếp phiếu vào cột: Quá hạn, Sắp trễ (đã qua 80% thời gian chuẩn), Đang làm, Chờ làm */
function cotCua(p) {
  const conLai = phut(p.han) - BAY_GIO;
  const tiLe = (BAY_GIO - phut(p.goi)) / (phut(p.han) - phut(p.goi));
  if (!p.lam) return "cho";
  if (conLai < 0) return "tre";
  return tiLe >= 0.8 ? "sap-tre" : "lam";
}
function nhanThoiGian(p) {
  const conLai = phut(p.han) - BAY_GIO;
  if (conLai < 0) {
    const giay = Math.round(-conLai * 60);
    /* Ghi thời lượng trễ cùng kiểu "Còn N phút" (VB-17) */
  }
  return `Còn ${Math.ceil(conLai)} phút`;
}

const COT = [
  ["tre", "Quá hạn", "k-late", "s-danger", "t-late"],
  ["sap-tre", "Sắp trễ", "k-warn", "s-warning", "t-warn"],
  ["lam", "Đang làm", "k-doing", "s-info", ""],
  ["cho", "Chờ làm", "", "s-neutral", ""],
];

export default function ScreenF1_2_4() {
  const { role, dutyTitle } = useScreen();
  const cacTram = TRAM_CUA_MAY[role] || Object.keys(TRAM);
  const macDinh = role === "bep" && dutyTitle === "Bếp nướng" ? "bep-nuong" : cacTram[0];
  const [chon, setTram] = useState(macDinh);
  /* Báo hết món: chạm một lần để báo hết, chạm lại để mở bán (CN-59) */
  const [het, setHet] = useState(() => Object.fromEntries(Object.values(HET_MON).flat()));
  const doiHet = (n) => setHet((m) => ({ ...m, [n]: !m[n] }));
  /* Trạm luôn thuộc máy đang dùng, kể cả khi phiên vừa đổi tài khoản */
  const tram = cacTram.includes(chon) ? chon : macDinh;

  /* Mỗi cột xếp theo giờ gọi, món gọi trước làm trước (QT-BG-09) */
  const phieu = PHIEU.filter((p) => p.tram === tram).sort((a, b) => phut(a.goi) - phut(b.goi));
  const theoCot = Object.fromEntries(COT.map(([k]) => [k, phieu.filter((p) => cotCua(p) === k)]));

  return (
    <>
      <div className="kds">
        <div className="kds-top">
          <span className="st">{TRAM[tram].toUpperCase()}</span>
          <span>{phieu.length} phiếu</span>
          {theoCot.tre.length > 0 && <span className="tag s-danger">{theoCot.tre.length} quá hạn</span>}
          {theoCot["sap-tre"].length > 0 && <span className="tag s-warning">{theoCot["sap-tre"].length} sắp trễ</span>}{" "}
          <span className="grow" />
          {cacTram.length > 1 && (
            <div className="chips">
              {cacTram.map((k) => (
                <button key={k} type="button" className={"chip" + (k === tram ? " on" : "")} onClick={() => setTram(k)}>{TRAM[k]}</button>
              ))}
            </div>
          )}
        </div>
        <div className="grid" style={{ gridTemplateColumns: "minmax(0,1fr) 280px", gap: "0" }}>
          <div className="kds-cols">
            {COT.map(([k, ten, cls, tag, timer]) => (
              <div className="kds-col" key={k}>
                <h4>
                  <span>{ten}</span>
                  <span>{theoCot[k].length}</span>
                </h4>
                {theoCot[k].map((p, i) => {
                  const tiLe = Math.min(1, Math.max(0, (BAY_GIO - phut(p.goi)) / (phut(p.han) - phut(p.goi))));
                  return (
                    <div className={"ticket " + cls} key={p.ban + p.goi + i}>
                      <div className="tk-h">
                        <span className="tk-table">{p.ban}</span>
                        <span className={"tag " + tag}>{nhanThoiGian(p)}</span>
                      </div>
                      <div className="tk-time">Gọi {p.goi} · Hạn {p.han}</div>
                      <ul className="tk-items">
                        {p.mon.map(([q, n]) => (
                          <li key={n}>
                            <span className="q">{q}×</span>
                            <span>{n}</span>
                          </li>
                        ))}
                      </ul>
                      {p.ghiChu && (
                        <div className="tk-note">
                          <Icon name="alert-triangle" />
                          {p.ghiChu}
                        </div>
                      )}
                      {p.lam && (
                        <div className={"timer " + timer}>
                          <div className="bar">
                            <i style={k === "tre" ? undefined : { width: Math.round(tiLe * 100) + "%" }} />
                          </div>
                        </div>
                      )}
                      {p.lam ? (
                        <button className="btn btn-primary btn-block">
                          <Icon name="check" />
                          Đã xong
                        </button>
                      ) : (
                        <button className="btn btn-secondary btn-block">
                          <Icon name="play" />
                          Bắt đầu làm
                        </button>
                      )}
                    </div>
                  );
                })}
              </div>
            ))}
          </div>
          <div className="kds-side">
            <h3>Báo hết món</h3>
            <p className="sm muted mt-2">Chạm một lần để báo hết hoặc mở bán lại món do {TRAM[tram].toLowerCase()} đã báo hết.</p>
            <div className="checklist mt-3">
              {HET_MON[tram].map(([n]) => (
                <button type="button" className="ci" key={n} aria-pressed={het[n]} onClick={() => doiHet(n)} style={{ width: "100%", textAlign: "left", background: "none", border: 0, borderBottom: "1px solid var(--border)", font: "inherit", color: "inherit", cursor: "pointer" }}>
                  <span className="grow b">{n}</span>
                  {het[n] ? <span className="tag s-danger nodot">Đã báo hết · chạm để mở bán</span> : <span className="tag s-success nodot">Đang bán</span>}
                </button>
              ))}
            </div>
            <h3 className="mt-6">Đã xong 5 phút qua</h3>
            <div className="checklist mt-2 sm">
              {DA_XONG[tram].map(([n, g]) => (
                <div className="ci" key={n}>
                  <span className="grow">{n}</span>
                  <span className="muted">{g}</span>
                </div>
              ))}
            </div>
            <p className="hint mt-3">
              Màn chế biến không hiện giá bán. Bấm Đã xong thì phục vụ khu vực được báo mang món ra.
            </p>
          </div>
        </div>
      </div>
    </>
  );
}
