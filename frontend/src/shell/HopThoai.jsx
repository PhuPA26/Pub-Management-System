import { useRef, useState } from "react";
import { Icon } from "./Icon";

/* Hộp thoại nhập số lượng và lý do (hủy món, đề nghị hủy, trả lại). toiDa > 1 thì cho chọn số lượng.
   cach = { nhan, ds: [giá trị...] }: chọn thêm một cách xử lý.
   onOk(soLuong, lyDo, cach) trả Promise; lỗi của máy chủ hiện ngay trong hộp thoại. */
export default function HopThoai({ tieuDe, moTa, toiDa = 1, canLyDo = true, cach, nut, onOk, onDong }) {
  const [sl, setSl] = useState(toiDa);
  const [lyDo, setLyDo] = useState("");
  const [chon, setChon] = useState(cach ? cach.ds[0] : undefined);
  const [loi, setLoi] = useState("");
  const [busy, setBusy] = useState(false);
  const dang = useRef(false);
  const gui = async (e) => {
    e.preventDefault();
    if (dang.current) return;
    dang.current = true;
    setBusy(true);
    try { await onOk(sl, lyDo.trim(), chon); onDong(); } catch (ex) { setLoi(ex.message); setBusy(false); dang.current = false; }
  };
  return (
    <div className="overlay" role="dialog" aria-modal="true" aria-labelledby="ht-h">
      <form className="modal" onSubmit={gui}>
        <div className="modal-h"><h3 id="ht-h">{tieuDe}</h3></div>
        <div className="modal-b stack">
          {moTa && <p className="sm muted">{moTa}</p>}
          {toiDa > 1 && (
            <div className="field">
              <label>Số lượng</label>
              <span className="stepper">
                <button type="button" aria-label="Bớt 1" onClick={() => setSl((n) => Math.max(1, n - 1))}>−</button>
                <b>{sl}</b>
                <button type="button" aria-label="Thêm 1" onClick={() => setSl((n) => Math.min(toiDa, n + 1))}>+</button>
              </span>
            </div>
          )}
          {cach && (
            <div className="field">
              <label>{cach.nhan}</label>
              <div className="chips">
                {cach.ds.map((k) => <button type="button" key={k} className={"chip" + (chon === k ? " on" : "")} aria-pressed={chon === k} onClick={() => setChon(k)}>{k}</button>)}
              </div>
            </div>
          )}
          {canLyDo && (
            <div className="field">
              <label htmlFor="ht-lydo">Lý do <span className="req">*</span></label>
              <textarea id="ht-lydo" className="textarea" rows={2} autoFocus value={lyDo} onChange={(e) => setLyDo(e.target.value)} />
            </div>
          )}
          {loi && <div className="errmsg"><Icon name="alert-circle" /><span>{loi}</span></div>}
        </div>
        <div className="modal-f">
          <button type="button" className="btn btn-text" onClick={onDong}>Đóng</button>
          <button type="submit" className="btn btn-primary" disabled={busy || (canLyDo && !lyDo.trim())}>{nut}</button>
        </div>
      </form>
    </div>
  );
}

/* Dải báo lỗi hoặc kết quả của thao tác vừa làm: tb = { ok, text } */
export function ThongBao({ tb, onThuLai }) {
  if (!tb) return null;
  return (
    <div className={"banner " + (tb.ok ? "b-success" : "b-danger")} role="status">
      <Icon name={tb.ok ? "check-circle-2" : "alert-triangle"} />
      <div className="grow">{tb.text}</div>
      {onThuLai && <button className="btn btn-secondary btn-sm" onClick={onThuLai}>Thử lại</button>}
    </div>
  );
}

/* Chạy một thao tác gọi API, khóa nút trong lúc chờ, báo lỗi qua ThongBao.
   const { busy, tb, chay } = useThaoTac(); chay(() => api(), "Đã xong") */
export function useThaoTac() {
  const [busy, setBusy] = useState(false);
  const [tb, setTb] = useState(null);
  const dang = useRef(false); /* bấm đúp: lần bấm thứ hai đến trước khi nút kịp khóa */
  const chay = async (fn, thanhCong) => {
    if (dang.current) return undefined;
    dang.current = true;
    setBusy(true);
    setTb(null);
    try {
      const r = await fn();
      if (thanhCong) setTb({ ok: true, text: typeof thanhCong === "function" ? thanhCong(r) : thanhCong });
      return r;
    } catch (e) {
      setTb({ ok: false, text: e.message });
      return undefined;
    } finally {
      dang.current = false;
      setBusy(false);
    }
  };
  return { busy, tb, setTb, chay };
}
