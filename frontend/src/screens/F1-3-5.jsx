import { useState } from "react";
import { Icon, CtxLine, useScreen } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-3-5.html */
export const meta = { screen: "F1.3.5", time: "20:45" };

/* Món trong ca; "Tự động" = tạm ngưng do hết tồn, không mở bán tay */
const MON = [
  { ten: "Mực nướng sa tế", tram: "Bếp nướng", con: 0, ngung: "Hết tồn · tự mở bán khi nhập thêm mực", luc: "20:31", tu: "Tự động" },
  { ten: "Rau muống xào tỏi", tram: "Bếp nóng", con: 9, ngung: "Bếp báo hết · rau dập", luc: "19:40" },
  { ten: "Lẩu riêu cua", tram: "Bếp nóng", con: 6, ngung: "Quản lý ca tạm ngưng · hỏng 1 bếp lẩu", luc: "20:05" },
  { ten: "Gà rang muối (nửa con)", tram: "Bếp nóng", con: 3, ngung: "" },
  { ten: "Lẩu thái hải sản", tram: "Bếp nóng", con: 4, ngung: "" },
];
export default function ScreenF1_3_5() {
  const { time, role } = useScreen();
  const [mon, setMon] = useState(MON);
  const doi = (ten, x) => setMon((ds) => ds.map((m) => (m.ten === ten ? { ...m, ...x } : m)));
  /* Hộp thoại tạm ngưng: đóng khi vào màn, mở bằng nút Tạm ngưng của từng món */
  const [hoi, setHoi] = useState(null);
  const [lyDo, setLyDo] = useState("");
  /* Chip lọc (CN-54): bảng chỉ liệt kê món cần chú ý (tạm ngưng hoặc còn ≤ 5 phần) */
  const [loc, setLoc] = useState("tat-ca");
  const soNgung = mon.filter((m) => m.ngung).length;
  const sapHet = (m) => !m.ngung && m.con <= 5;
  const hien = mon.filter((m) => (loc === "ngung" ? m.ngung : loc === "sap-het" ? sapHet(m) : true));
  const chip = (k, ten, n) => (
    <button type="button" aria-pressed={loc === k} className={"chip" + (loc === k ? " on" : "")} onClick={() => setLoc(k)}>
      {ten} <span className="n">{n}</span>
    </button>
  );
  return (
    <>
      <header className="ph">
        <div>
          <h1>Tình trạng bán của món</h1>
          <p className="ctx">
            <CtxLine extra={`${110 - soNgung} đang bán · ${soNgung} tạm ngưng (110 món đang kinh doanh)`} />
          </p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="printer" />
            In thực đơn đang bán
          </button>
        </div>
      </header>
      <div className="toolbar">
        <div className="search">
          <Icon name="search" />
          <input className="input" placeholder="Tìm món" />
        </div>
        <div className="chips">
          {chip("tat-ca", "Cần chú ý", mon.length)}
          {chip("ngung", "Tạm ngưng", soNgung)}
          {chip("sap-het", "Sắp hết (≤ 5 phần)", mon.filter(sapHet).length)}
        </div>
      </div>
      <div className="content has-overlay" style={{ minHeight: "720px" }}>
        <div className="tbl-wrap">
          <table className="tbl">
            <thead>
              <tr>
                <th>Món</th>
                <th>Trạm</th>
                <th className="num">Số phần còn bán</th>
                <th>Tình trạng</th>
                <th>Lý do tạm ngưng</th>
                <th>Từ</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {hien.map((m) => (
                <tr key={m.ten} className={m.tu === "Tự động" ? "bad" : undefined}>
                  <td className="b">{m.ten}</td>
                  <td>{m.tram}</td>
                  <td className={"num" + (m.con <= 5 && !m.ngung ? " warning-t b" : "")}>{m.con}</td>
                  <td>
                    {m.ngung ? <span className="tag s-danger">Tạm ngưng</span> : <span className="tag s-success nodot">Đang bán</span>}
                  </td>
                  <td className={m.ngung ? undefined : "muted"}>{m.ngung || "—"}</td>
                  <td>{m.ngung ? m.luc : ""}</td>
                  <td className="num">
                    {m.tu === "Tự động" ? (
                      <span className="sm muted">Tự động</span>
                    ) : m.ngung ? (
                      <button className="btn btn-secondary btn-sm" onClick={() => doi(m.ten, { ngung: "", luc: "" })}>Mở bán lại</button>
                    ) : (
                      <button className="btn btn-text btn-sm" onClick={() => { setHoi(m.ten); setLyDo(""); }}>Tạm ngưng</button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="hint mt-3">
          Số phần còn bán = tồn khả dụng ÷ định mức. Món tạm ngưng do hết tồn hoặc lô hết hạn không mở bán tay được.
        </p>
        {hoi && (<div className="overlay" role="dialog" aria-modal="true" aria-labelledby="hoi-ngung">
          <div className="modal">
            <div className="modal-h">
              <h3 id="hoi-ngung">Tạm ngưng {hoi} trong ca?</h3>
              <button className="btn-icon" aria-label="Đóng" onClick={() => setHoi(null)}><Icon name="x" /></button>
            </div>
            <div className="modal-b stack">
              <p className="sm">Phục vụ và khách sẽ thấy nhãn HẾT ngay. Các dòng đã gửi vẫn được làm tiếp.</p>
              <div className="field">
                <label>
                  Lý do <span className="req">*</span>
                </label>
                <textarea className={"textarea" + (lyDo.trim() ? "" : " err")} placeholder="Ví dụ: bếp quá tải giờ cao điểm" value={lyDo} onChange={(e) => setLyDo(e.target.value)} />
                {!lyDo.trim() && (<span className="errmsg">
                  <Icon name="alert-circle" />
                  Nhập lý do để phục vụ báo khách.
                </span>)}
              </div>
            </div>
            <div className="modal-f">
              <button className="btn btn-text" onClick={() => setHoi(null)}>Giữ bán</button>
              <button className="btn btn-danger" disabled={!lyDo.trim()} onClick={() => { doi(hoi, { ngung: (role === "beptruong" ? "Bếp trưởng" : "Quản lý ca") + " tạm ngưng · " + lyDo.trim(), luc: time }); setHoi(null); }}>Tạm ngưng món</button>
            </div>
          </div>
        </div>)}
      </div>
    </>
  );
}
