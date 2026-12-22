/* Bộ thành phần của các màn nối thẳng máy chủ: khung trang, bảng, ô nhập, hộp thoại.
   Mẫu dùng:
     const q = useApi(() => http.get("/kho/nha-cung-cap"), []);
     const { lam, busy, tb } = useLam(q.reload);
     <Trang tieuDe="…" tb={tb} acts={…}><Tai q={q}>{(d) => <Bang cot={…} ds={d.duLieu} />}</Tai></Trang>  */
import { useEffect, useRef, useState } from "react";
import { Icon } from "./Icon";
import { CtxLine } from "./common";
import { docSo, so } from "./tien";

/* Chạy thao tác ghi: khóa nút khi đang gửi, báo kết quả góc màn, tải lại sau khi xong.
   lam(fn, "Đã lưu") trả kết quả của fn, hoặc undefined nếu máy chủ báo lỗi. */
export function useLam(taiLai) {
  const [busy, setBusy] = useState(false);
  const [tb, setTb] = useState(null);
  useEffect(() => {
    if (!tb) return;
    const t = setTimeout(() => setTb(null), tb.ok ? 5000 : 12000);
    return () => clearTimeout(t);
  }, [tb]);
  const dang = useRef(false); /* bấm đúp: lần bấm thứ hai đến trước khi nút kịp khóa */
  const lam = async (fn, xong) => {
    if (dang.current) return undefined;
    dang.current = true;
    setBusy(true);
    setTb(null);
    try {
      const r = await fn();
      if (xong) setTb({ ok: true, text: typeof xong === "function" ? xong(r) : xong });
      if (taiLai) taiLai();
      return r === undefined || r === null ? true : r;
    } catch (e) {
      setTb({ ok: false, text: thongDiepLoi(e) });
      return undefined;
    } finally {
      dang.current = false;
      setBusy(false);
    }
  };
  return { lam, busy, tb, setTb };
}
export const thongDiepLoi = (e) => {
  const ct = e.data && e.data.chiTiet && e.data.chiTiet.map((x) => x.message).filter((m) => m && m !== e.message);
  return e.message + (ct && ct.length ? " " + [...new Set(ct)].slice(0, 3).join(", ") : "");
};

export function Trang({ tieuDe, ctx, crumb, acts, toolbar, tb, children, trong = "content stack-lg" }) {
  return (
    <>
      <header className="ph">
        <div>
          {crumb && <div className="breadcrumb">{crumb}</div>}
          <h1 className={crumb ? "mt-2" : undefined}>{tieuDe}</h1>
          <p className="ctx">{ctx || <CtxLine />}</p>
        </div>
        {acts && <div className="acts">{acts}</div>}
      </header>
      {toolbar && <div className="toolbar">{toolbar}</div>}
      <div className={trong}>{children}</div>
      <Bao tb={tb} />
    </>
  );
}

/* Kết quả thao tác: nổi ở góc dưới để thấy được khi đang cuộn giữa trang */
export function Bao({ tb }) {
  if (!tb) return null;
  return (
    <div className={"banner bao " + (tb.ok ? "b-success" : "b-danger")} role={tb.ok ? "status" : "alert"}>
      <Icon name={tb.ok ? "check-circle-2" : "alert-triangle"} />
      <div className="grow">{tb.text}</div>
    </div>
  );
}

/* Chờ và báo lỗi của useApi; giữ dữ liệu cũ khi đang tải lại. nhac: vì sao chưa tải được (ví dụ chọn sai kỳ), hiện thay cho nội dung */
export function Tai({ q, nhac, children }) {
  if (nhac) return <Nhac loai="warning" icon="alert-triangle">{nhac}</Nhac>;
  if (q.error) {
    return (
      <div className="banner b-danger">
        <Icon name="alert-triangle" />
        <div className="grow">{thongDiepLoi(q.error)}</div>
        <button type="button" className="btn btn-secondary btn-sm" onClick={q.reload}>Thử lại</button>
      </div>
    );
  }
  if (!q.data) return <p className="muted">Đang tải…</p>;
  return children(q.data);
}

/* cot: [{ t: tiêu đề, r: (dòng, i) => nội dung, num, b, sm, w }]. chon: khóa dòng đang chọn */
export function Bang({ cot, ds, khoa = "id", chon, onChon, trong = "Chưa có dữ liệu.", gon, chan, lop }) {
  const c = cot.filter(Boolean);
  return (
    <div className="tbl-wrap">
      <table className={"tbl" + (gon ? " compact" : "")}>
        <thead><tr>{c.map((x, i) => <th key={i} className={x.num ? "num" : undefined} style={x.w ? { width: x.w } : undefined}>{x.t}</th>)}</tr></thead>
        <tbody>
          {ds.map((d, i) => {
            const k = typeof khoa === "function" ? khoa(d, i) : d[khoa] ?? i;
            return (
              <tr key={k} className={[chon !== undefined && chon === k ? "sel" : "", lop ? lop(d) : ""].join(" ").trim() || undefined}
                style={onChon ? { cursor: "pointer" } : undefined} onClick={onChon ? () => onChon(d) : undefined}>
                {c.map((x, j) => <td key={j} className={[x.num && "num", x.b && "b", x.sm && "sm"].filter(Boolean).join(" ") || undefined}>{x.r(d, i)}</td>)}
              </tr>
            );
          })}
          {!ds.length && <tr><td colSpan={c.length} className="muted center">{trong}</td></tr>}
        </tbody>
        {chan && <tfoot>{chan}</tfoot>}
      </table>
    </div>
  );
}

/* Danh sách bên trái của màn danh mục: ds [{ k, t1, t2, tag }] */
export function DanhSach({ tieuDe, ds, chon, onChon, trong = "Chưa có dữ liệu." }) {
  return (
    <div className="list">
      {tieuDe && <div className="list-h">{tieuDe}</div>}
      {ds.map((x) => (
        <button type="button" key={x.k} className={"li" + (x.k === chon ? " on" : "")} aria-current={x.k === chon || undefined} onClick={() => onChon(x.k)}>
          <span className="t1">{x.t1}{x.tag}</span>
          {x.t2 && <span className="t2">{x.t2}</span>}
        </button>
      ))}
      {!ds.length && <div className="li muted sm">{trong}</div>}
    </div>
  );
}

export function The({ tieuDe, phu, tag, chan, children, lop = "card-b" }) {
  return (
    <div className="card">
      {(tieuDe || tag) && <div className="card-h"><div><h3>{tieuDe}</h3>{phu && <div className="muted sm">{phu}</div>}</div>{tag}</div>}
      <div className={lop}>{children}</div>
      {chan && <div className="card-f">{chan}</div>}
    </div>
  );
}

const MAU_TAG = {
  "s-success": ["Hoạt động", "Đang dùng", "Đang làm", "Đang bán", "Đã nhập kho", "Đã ghi sổ", "Đã duyệt", "Đã xác nhận", "Hoàn tất", "Đã thanh toán", "Đã công bố", "Còn hàng", "Đã hoàn", "Đã nhận", "Còn hiệu lực", "Đã ban hành", "Đang áp dụng", "Đang hiệu lực", "Đã đặt hàng", "Đã phát", "Đã chốt", "Đủ", "Đang giao dịch", "Đã nhận bàn", "Đã đến", "Đã thu", "Đã xuất"],
  "s-warning": ["Chờ duyệt", "Chờ xác nhận", "Tạm ngưng", "Tạm", "Đã gửi", "Chờ nhận", "Chờ đến", "Sắp hết", "Cận hạn", "Đang rà soát", "Chờ hoàn", "Chờ quản lý ca", "Chờ chủ quán", "Chờ thanh toán", "Chờ thu cọc", "Chờ hoàn cọc", "Chờ làm", "Chờ phân công", "Chờ đồng nghiệp"],
  "s-danger": ["Đã khóa", "Từ chối", "Đã từ chối", "Đã hủy", "Hết hàng", "Hết hạn", "Hết tồn", "Vắng", "Không đến", "Trả lại", "Ngừng kinh doanh", "Lỗi", "Quá hạn", "Giữ cọc"],
  "s-info": ["Đang kiểm kê", "Đã đặt", "Đang kiểm", "Sắp hiệu lực", "Đang chuẩn bị", "Đang dùng voucher", "Nháp chờ"],
};
const TRA_MAU = Object.fromEntries(Object.entries(MAU_TAG).flatMap(([m, ds]) => ds.map((t) => [t, m])));
export function Tag({ children, mau }) {
  return children ? <span className={"tag " + (mau || TRA_MAU[children] || "s-neutral")}>{children}</span> : null;
}

/* ds: [[khóa, tên, số đếm?]] */
export function Chips({ ds, gt, onDoi }) {
  return (
    <div className="chips">
      {ds.map(([k, t, n]) => <button type="button" key={String(k)} className={"chip" + (gt === k ? " on" : "")} onClick={() => onDoi(k)}>{t}{n != null && <> <span className="n">{n}</span></>}</button>)}
    </div>
  );
}
export function Seg({ ds, gt, onDoi }) {
  return <div className="seg">{ds.map(([k, t]) => <button type="button" key={String(k)} className={gt === k ? "on" : undefined} onClick={() => onDoi(k)}>{t}</button>)}</div>;
}
export function Tabs({ ds, gt, onDoi }) {
  return <div className="tabs" style={{ border: 0 }}>{ds.map(([k, t, n]) => <button type="button" key={k} className={"tab" + (gt === k ? " on" : "")} onClick={() => onDoi(k)}>{t}{n != null && <> <span className="n">{n}</span></>}</button>)}</div>;
}
export function Tim({ gt, onDoi, goiY = "Tìm" }) {
  return <div className="search"><Icon name="search" /><input className="input" placeholder={goiY} aria-label={goiY} value={gt} onChange={(e) => onDoi(e.target.value)} /></div>;
}

/* ----- Ô nhập ----- */
export function Truong({ nhan, bb, c, goi, loi, children }) {
  return (
    <div className={"field" + (c ? " c" + c : "")}>
      {nhan && <label>{nhan}{bb && <> <span className="req">*</span></>}</label>}
      {children}
      {loi && <span className="errmsg" role="alert"><Icon name="alert-circle" />{loi}</span>}
      {goi && <span className="hint">{goi}</span>}
    </div>
  );
}
export function Chu({ gt, onDoi, nho, ...r }) {
  return <input className={"input" + (nho ? " sm" : "")} value={gt ?? ""} onChange={(e) => onDoi(e.target.value)} {...r} />;
}
export function Dai({ gt, onDoi, ...r }) {
  return <textarea className="textarea" rows={2} value={gt ?? ""} onChange={(e) => onDoi(e.target.value)} {...r} />;
}
/* Tiền: hiện dấu chấm nghìn; giá trị là số nguyên hoặc null. Giữ dấu trừ người dùng gõ để máy chủ báo lỗi,
   không lặng lẽ đổi -5 thành 5 */
export function Tien({ gt, onDoi, nho, rong, ...r }) {
  const [tru, setTru] = useState(false);
  const doi = (v) => {
    const am = /^\s*[-−]/.test(v), co = /\d/.test(v);
    setTru(am && !co);
    onDoi(co ? (am ? -docSo(v) : docSo(v)) : null);
  };
  return <input className={"input num" + (nho ? " sm" : "")} inputMode="numeric" style={rong ? { width: rong } : undefined} value={gt == null || gt === "" ? (tru ? "-" : "") : so(gt)} onChange={(e) => doi(e.target.value)} {...r} />;
}
/* Số lượng có phần lẻ: nhận cả dấu phẩy và dấu chấm; giá trị là số hoặc null */
export function SoLuong({ gt, onDoi, nho, rong = 90, ...r }) {
  const [chuoi, setChuoi] = useState(gt == null ? "" : String(gt).replace(".", ","));
  useEffect(() => { if (doc(chuoi) !== (gt ?? null)) setChuoi(gt == null ? "" : String(gt).replace(".", ",")); /* eslint-disable-next-line react-hooks/exhaustive-deps */ }, [gt]);
  return (
    <input className={"input num" + (nho ? " sm" : "")} inputMode="decimal" style={{ width: rong, marginLeft: nho ? "auto" : undefined }} value={chuoi}
      onChange={(e) => { const v = e.target.value.replace(/[^\d.,-]/g, ""); setChuoi(v); onDoi(doc(v)); }} {...r} />
  );
}
const doc = (s) => { const n = parseFloat(String(s).replace(",", ".")); return Number.isFinite(n) ? n : null; };
/* ds: [[giá trị, tên]]; giá trị số giữ nguyên kiểu số */
export function Chon({ gt, onDoi, ds, trong, nho, ...r }) {
  return (
    <select className={"input" + (nho ? " sm" : "")} value={gt ?? ""} onChange={(e) => { const x = ds.find(([v]) => String(v) === e.target.value); onDoi(x ? x[0] : null); }} {...r}>
      {(trong !== undefined || gt == null || gt === "") && <option value="">{trong ?? "Chọn…"}</option>}
      {ds.map(([v, t]) => <option key={String(v)} value={v}>{t}</option>)}
    </select>
  );
}
export function Cong({ gt, onDoi, nhan, disabled }) {
  return <button type="button" role="switch" aria-checked={!!gt} aria-label={nhan} disabled={disabled} className={"toggle" + (gt ? " on" : "")} style={{ border: 0, padding: 0 }} onClick={(e) => { e.stopPropagation(); onDoi(!gt); }} />;
}
export function Tich({ gt, onDoi, children, disabled }) {
  return <label className="row" style={{ cursor: disabled ? "default" : "pointer", gap: 8, width: "fit-content" }}><input type="checkbox" checked={!!gt} disabled={disabled} onChange={(e) => onDoi(e.target.checked)} />{children && <span>{children}</span>}</label>;
}

/* Trạng thái của một biểu mẫu: f.x là giá trị, dat("x") trả hàm ghi; datHet để nạp bản ghi khác */
export function useForm(dau) {
  const [f, datHet] = useState(dau);
  const dat = (k) => (v) => datHet((s) => ({ ...s, [k]: v }));
  return [f, dat, datHet];
}

/* Hộp thoại có biểu mẫu. onOk trả true (hoặc kết quả) thì đóng; lam() trả undefined khi lỗi nên hộp thoại ở lại */
export function Hop({ tieuDe, nut = "Lưu", onOk, onDong, children, busy, khoa, rong, nguyHiem }) {
  return (
    <div className="overlay" role="dialog" aria-modal="true" style={{ position: "fixed", zIndex: 60 }}>
      <form className="modal" style={{ maxHeight: "90vh", overflow: "auto", ...(rong ? { width: rong, maxWidth: "94vw" } : {}) }} onSubmit={async (e) => { e.preventDefault(); if (!onOk) return onDong(); if (await onOk()) onDong(); }}>
        <div className="modal-h"><h3>{tieuDe}</h3><button type="button" className="btn-icon" aria-label="Đóng" onClick={onDong}><Icon name="x" /></button></div>
        <div className="modal-b stack">{children}</div>
        <div className="modal-f">
          <button type="button" className="btn btn-text" onClick={onDong}>Đóng</button>
          {onOk && <button type="submit" className={"btn " + (nguyHiem ? "btn-danger" : "btn-primary")} disabled={busy || khoa}>{nut}</button>}
        </div>
      </form>
    </div>
  );
}
/* Hỏi lại trước khi làm, có thể bắt nhập lý do: <XacNhan tieuDe moTa lyDo onOk={(lyDo) => …} /> */
export function XacNhan({ tieuDe, moTa, lyDo, nut = "Xác nhận", onOk, onDong, busy, nguyHiem }) {
  const [x, setX] = useState("");
  return (
    <Hop tieuDe={tieuDe} nut={nut} busy={busy} khoa={lyDo && !x.trim()} nguyHiem={nguyHiem} onDong={onDong} onOk={() => onOk(x.trim())}>
      {moTa && <p className="sm">{moTa}</p>}
      {lyDo && <Truong nhan="Lý do" bb><Dai gt={x} onDoi={setX} autoFocus /></Truong>}
    </Hop>
  );
}

export function Nut({ icon, loai = "secondary", nho, children, ...r }) {
  return <button type="button" className={`btn btn-${loai}${nho ? " btn-sm" : ""}`} {...r}>{icon && <Icon name={icon} />}{children}</button>;
}
export function Nhac({ loai = "info", icon = "info", children }) {
  return <div className={"banner b-" + loai}><Icon name={icon} /><div className="grow">{children}</div></div>;
}
export function Kpi({ ds }) {
  return <div className={"grid g" + Math.min(4, ds.length)}>{ds.map(([k, v, d, mau]) => <div className="card kpi" key={k}><div className="k">{k}</div><div className={"v" + (mau ? " " + mau : "")}>{v}</div>{d && <div className="d muted">{d}</div>}</div>)}</div>;
}
/* Cặp nhãn – giá trị: ds [[nhãn, nội dung]], bỏ dòng có nội dung null */
export function Kv({ ds }) {
  return <dl className="kv">{ds.filter((x) => x && x[1] != null && x[1] !== "").map(([k, v]) => [<dt key={k}>{k}</dt>, <dd key={k + "v"}>{v}</dd>])}</dl>;
}
/* Phân trang theo { tongSo, trang, soDong } của máy chủ */
export function Trangs({ d, onDoi }) {
  const n = Math.ceil(d.tongSo / d.soDong);
  if (n <= 1) return <div className="pager"><span>{d.tongSo} dòng</span></div>;
  return (
    <div className="pager">
      <span>{(d.trang - 1) * d.soDong + 1}–{Math.min(d.tongSo, d.trang * d.soDong)} / {d.tongSo}</span>
      <span className="row"><Nut nho loai="text" disabled={d.trang <= 1} onClick={() => onDoi(d.trang - 1)}>Trước</Nut><Nut nho loai="text" disabled={d.trang >= n} onClick={() => onDoi(d.trang + 1)}>Sau</Nut></span>
    </div>
  );
}

/* Trì hoãn giá trị ô tìm kiếm để không gọi máy chủ ở mỗi phím */
export function useCham(gt, ms = 300) {
  const [v, setV] = useState(gt);
  useEffect(() => { const t = setTimeout(() => setV(gt), ms); return () => clearTimeout(t); }, [gt, ms]);
  return v;
}
