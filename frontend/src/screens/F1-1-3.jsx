import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Bang, CtxLine, Icon, Nhac, Nut, Seg, Tag, Tai, Trang, useLam, useScreen } from "../shell";
import { gio, tien } from "../shell/tien";

/* /man-hinh/F1-1-3?ban=B07 */
export const meta = { screen: "F1.1.3", api: true };

export default function ScreenF1_1_3() {
  const { role } = useScreen();
  const [qs] = useSearchParams();
  const [kieu, setKieu] = useState("chuyen");
  const [nguon, setNguon] = useState(qs.get("ban"));
  const [dich, setDich] = useState(null);
  const [cach, setCach] = useState(null); /* gộp bàn: khách dồn sang hay kê hai bàn sát nhau (QT-BG-05) */
  const q = useApi(async () => (await http.get("/ban")).duLieu, [], 15);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Chuyển và gộp bàn" tb={tb} ctx={<CtxLine extra={role === "quanly" ? "Quản lý ca chuyển, gộp mọi bàn và phòng" : "Bạn được chuyển, gộp bàn thường tầng 1 và sân"} />}>
      <div className="row between">
        <Seg gt={kieu} onDoi={(k) => { setKieu(k); setDich(null); }} ds={[["chuyen", "Chuyển bàn"], ["gop", "Gộp bàn"]]} />
        <span className="hint">Chuyển: bàn đích phải <b>Trống</b>. Gộp: bàn đích đang phục vụ. Chuyển giữa bàn thường và phòng VIP chỉ quản lý ca làm.</span>
      </div>
      <Tai q={q}>{(ban) => {
        const mo = ban.filter((b) => b.order && b.order.vaiBan !== "Bàn ghép");
        const n = mo.find((b) => b.ma === nguon) || null;
        const ds = !n ? [] : kieu === "chuyen" ? ban.filter((b) => b.trangThai === "Trống") : mo.filter((b) => b.ma !== n.ma && b.trangThai === "Đang phục vụ");
        const d = ds.find((b) => b.ma === dich);
        const tong = d && kieu === "gop" ? n.order.soKhach + d.order.soKhach : n ? n.order.soKhach : 0;
        const lienKe = !!(d && n.lienKe.includes(d.ma));
        const cachGop = kieu !== "gop" || !d ? null : !lienKe ? "Dồn sang" : cach;
        const choNgoi = d ? d.soCho + (cachGop === "Kê chung" ? n.soCho : 0) : 0;
        const viec = kieu === "chuyen" ? "Chuyển" : "Gộp", gioi = kieu === "chuyen" ? "sang" : "vào";
        return (
          <>
            <div className="grid" style={{ gridTemplateColumns: "1fr 60px 1fr", alignItems: "start" }}>
              <div className="card">
                <div className="card-h"><h3>Bàn nguồn</h3><span className="muted sm">Bàn đang có khách</span></div>
                <div className="card-b">
                  <div className="tables">{mo.map((b) => <OBan key={b.ma} b={b} chon={n && n.ma === b.ma} onChon={() => { setNguon(b.ma); setDich(null); }} />)}</div>
                  {!mo.length && <p className="muted">Không có bàn nào đang phục vụ.</p>}
                  {n && <Order key={n.order.id} n={n} />}
                </div>
              </div>
              <div style={{ display: "grid", placeItems: "center", height: 160 }}><Icon name="arrow-right" /></div>
              <div className="card">
                <div className="card-h"><h3>Bàn đích</h3><span className="muted sm">{kieu === "chuyen" ? "Bàn trống" : "Bàn đang phục vụ"}</span></div>
                <div className="card-b">
                  {!n ? <p className="muted">Chọn bàn nguồn trước.</p> : <div className="tables">{ds.map((b) => <OBan key={b.ma} b={b} chon={dich === b.ma} onChon={() => setDich(b.ma)} />)}</div>}
                  {n && !ds.length && <p className="muted">Không có bàn đích phù hợp.</p>}
                </div>
              </div>
            </div>
            {n && d && (
              <div className="card">
                <div className="card-b stack">
                  <h3>Sau khi {viec.toLowerCase()} {n.ma} {gioi} {d.ma}</h3>
                  {kieu === "gop" && (
                    <div className="row">
                      <b className="sm">Khách ngồi thế nào?</b>
                      <Seg gt={cachGop} onDoi={setCach} ds={lienKe ? [["Kê chung", "Kê chung hai bàn"], ["Dồn sang", `Dồn hết sang ${d.ma}`]] : [["Dồn sang", `Dồn hết sang ${d.ma}`]]} />
                      {!lienKe && <span className="hint">{n.ma} không liền kề {d.ma} nên không kê chung được.</span>}
                    </div>
                  )}
                  <ul className="sm" style={{ margin: 0, paddingLeft: 20, lineHeight: "26px" }}>
                    <li>{kieu === "chuyen" ? `Order của ${n.ma} chuyển sang ${d.ma}` : `Các dòng của ${n.ma} nhập vào order của ${d.ma}`}; phiếu bếp và bar đổi thành <b>{d.ma}</b>.</li>
                    <li>{cachGop === "Kê chung" ? `${n.ma} thành bàn ghép của ${d.ma}, vẫn Đang phục vụ; hai bàn có ${tong} khách.` : `${n.ma} chuyển Chờ dọn, ${d.ma} có ${tong} khách.`} Hóa đơn tạm đã in (nếu có) bị hủy, thu ngân lập lại.</li>
                  </ul>
                  {d.datTruoc && <Nhac loai="warning" icon="alarm-clock"><b>{d.ma} có khách đặt {d.datTruoc.tenKhach} lúc {gio(d.datTruoc.gioHen)}.</b> Chọn bàn khác, hoặc chuyển khách đặt sang bàn khác.</Nhac>}
                  {tong > choNgoi && <Nhac loai="warning" icon="alert-triangle"><b>{cachGop === "Kê chung" ? `${n.ma} và ${d.ma}` : d.ma} có {choNgoi} chỗ, sau khi {viec.toLowerCase()} là {tong} khách.</b> Kê thêm ghế hoặc chọn bàn đủ chỗ.</Nhac>}
                </div>
                <div className="card-f">
                  <Link className="btn btn-text" to={screenPath("F1.1.1")}>Về sơ đồ bàn</Link><span className="grow" />
                  <Nut loai="primary" icon="git-merge" disabled={busy || (kieu === "gop" && !cachGop)} onClick={async () => {
                    if (await lam(() => http.post(`/ban/${n.ma}/${kieu}`, { banDich: d.ma, ...(cachGop ? { cach: cachGop } : {}) }), `Đã ${viec.toLowerCase()} ${n.ma} ${gioi} ${d.ma}`)) { setNguon(d.ma); setDich(null); setCach(null); }
                  }}>{viec} {n.ma} {gioi} {d.ma}</Nut>
                </div>
              </div>
            )}
          </>
        );
      }}</Tai>
    </Trang>
  );
}

function OBan({ b, chon, onChon }) {
  return (
    <button type="button" className={`tcard ${b.order ? "t-serving" : "t-free"}${chon ? " sel" : ""}`} style={{ cursor: "pointer", font: "inherit", textAlign: "left" }} onClick={onChon}>
      <div className="code">{b.ma}</div><div className="seat">{b.soCho} chỗ{b.order ? `, ${b.order.soKhach} khách` : ""}</div>
      {!b.order && b.datTruoc && <div className="meta info-t b">Có đặt {gio(b.datTruoc.gioHen)}</div>}
      <Tag mau={b.trangThai === "Trống" ? "s-success" : b.trangThai === "Đang phục vụ" ? "s-brand" : undefined}>{b.trangThai}</Tag>
    </button>
  );
}

function Order({ n }) {
  const o = useApi(() => http.get(`/order/${n.order.id}`), [n.order.id]);
  return (
    <div className="mt-4"><Tai q={o}>{(x) => <>
      <p className="sm muted">Order {x.soOrder}, vào {gio(x.thoiDiemMo)}, tạm tính {tien(x.tamTinh)}</p>
      <div className="mt-2"><Bang gon ds={x.dong.filter((d) => d.soLuongTinh > 0)} trong="Chưa gọi món." cot={[{ t: "Món", r: (d) => d.ten }, { t: "SL", num: 1, r: (d) => d.soLuongTinh }, { t: "", r: (d) => <Tag>{d.trangThai}</Tag> }]} /></div>
      <Link className="btn btn-text btn-sm mt-2" to={screenPath("F1.1.4") + "?ban=" + n.ma}><Icon name="split" />Tách bàn này</Link>
    </>}</Tai></div>
  );
}
