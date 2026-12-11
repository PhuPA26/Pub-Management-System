import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { banApi } from "../api/services";
import { useApi } from "../api/useApi";
import { CtxLine, Icon, useScreen } from "../shell";

/* Màn mẫu lấy dữ liệu qua API (src/api/services.js → banApi).
   Khi chưa có backend, dữ liệu đến từ src/api/mock/db.js. */
export const meta = { screen: "F1.1.1", time: "18:40" };

const TT = {
  trong: { card: "t-free", tag: "s-success", ten: "Trống" },
  dat: { card: "t-booked", tag: "s-info", ten: "Đã đặt" },
  "phuc-vu": { card: "t-serving", tag: "s-brand", ten: "Đang phục vụ" },
  "cho-tt": { card: "t-pay", tag: "s-warning", ten: "Chờ thanh toán" },
  "cho-don": { card: "t-clean", tag: "s-neutral", ten: "Chờ dọn" },
};
const TT_ORDER = ["trong", "dat", "phuc-vu", "cho-tt", "cho-don"];

function metaLine(t) {
  if (t.trangThai === "phuc-vu" && t.gioVao) return { cls: "meta muted", text: `Vào ${t.gioVao}${t.soKhach ? ` · ${t.soKhach} khách` : ""}` };
  if (t.trangThai === "cho-tt" && t.gioVao) return { cls: "meta muted", text: `Vào ${t.gioVao}` };
  if (t.trangThai === "dat") return t.sapDen ? { cls: "meta info-t b", text: `Khách hẹn ${t.gioHen}` } : { cls: "meta muted", text: `Hẹn ${t.gioHen}` };
  if (t.trangThai === "trong" && t.lienKe.length) {
    return { cls: "meta muted", text: `Ghép được với ${t.lienKe.join(", ")}` };
  }
  return null;
}

export default function ScreenF1_1_1() {
  const { time } = useScreen();
  const [khu, setKhu] = useState("T1");
  const [soKhach, setSoKhach] = useState(4);
  const [chiBanHop, setChiBanHop] = useState(true);
  const [chon, setChon] = useState("B05");
  const [thongBao, setThongBao] = useState(null);

  const kv = useApi(() => banApi.khuVuc(), []);
  const ds = useApi(() => banApi.danhSach(khu), [khu]);
  const tables = ds.data || [];
  const sel = tables.find((t) => t.ma === chon) || null;
  const khuSel = (kv.data || []).find((k) => k.ma === khu);
  const laVip = khuSel && khuSel.loai === "vip";

  useEffect(() => { setThongBao(null); }, [khu, chon]);

  const dem = useMemo(() => Object.fromEntries(TT_ORDER.map((k) => [k, tables.filter((t) => t.trangThai === k).length])), [tables]);
  const tongBan = (kv.data || []).reduce((s, k) => s + k.soBan, 0);
  const tongTrong = (kv.data || []).reduce((s, k) => s + k.soBanTrong, 0);
  const sapDen = tables.find((t) => t.sapDen);

  const xep = async () => {
    try {
      await banApi.xepBan(sel.ma, soKhach);
      setThongBao({ ok: true, text: `Đã xếp ${soKhach} khách vào ${sel.ma} và báo phục vụ khu vực.` });
      ds.reload();
      kv.reload();
    } catch (e) {
      setThongBao({ ok: false, text: e.message });
    }
  };

  return (
    <>
      <header className="ph">
        <div>
          <h1>Sơ đồ bàn</h1>
          <p className="ctx">
            <CtxLine extra={kv.data ? `Còn ${tongTrong}/${tongBan} bàn trống` : ""} />
          </p>
        </div>
        <div className="acts">
          <Link className="btn btn-secondary" to="/man-hinh/F1-1-2">
            <Icon name="list-checks" />
            Danh sách chờ (2)
          </Link>
          <Link className="btn btn-secondary" to="/man-hinh/F1-1-3">
            <Icon name="git-merge" />
            Chuyển, gộp bàn
          </Link>
        </div>
      </header>
      <div className="toolbar">
        <div className="chips">
          {(kv.data || []).map((k) => (
            <span key={k.ma} className={"chip" + (k.ma === khu ? " on" : "")} onClick={() => { setKhu(k.ma); setChon(null); }}>
              {k.ten} <span className="n">· {k.soBanTrong} trống</span>
            </span>
          ))}
        </div>
        <span className="grow" /> <span className="lbl sm">Số khách</span>{" "}
        <span className="stepper sm">
          <span onClick={() => setSoKhach((n) => Math.max(1, n - 1))}>−</span>
          <b>{soKhach}</b>
          <span onClick={() => setSoKhach((n) => n + 1)}>+</span>
        </span>{" "}
        <span className={"chip" + (chiBanHop ? " on" : "")} onClick={() => setChiBanHop((v) => !v)}>
          <Icon name="filter" />
          Chỉ bàn hợp {soKhach} khách
        </span>
      </div>
      <div className="content">
        <div className="split-r">
          <div className="stack">
            <div className="row wrap">
              {TT_ORDER.map((k) => (
                <span key={k} className={"tag " + TT[k].tag}>{TT[k].ten} {dem[k]}</span>
              ))}
            </div>
            {ds.error && <div className="banner b-danger"><Icon name="alert-triangle" /><div className="grow">Không tải được sơ đồ bàn: {ds.error.message}</div></div>}
            <div className="tables" style={ds.loading && !ds.data ? { opacity: 0.5 } : undefined}>
              {tables.map((t) => {
                const s = TT[t.trangThai];
                const m = metaLine(t);
                const dim = chiBanHop && t.soCho < soKhach;
                return (
                  <div key={t.ma} className={["tcard", s.card, dim && "dim", t.ma === chon && "sel"].filter(Boolean).join(" ")} onClick={() => setChon(t.ma)} style={{ cursor: "pointer" }}>
                    {t.sapDen && <Icon name="alarm-clock" className="soon" />}
                    <div className="code">{t.ma}</div>
                    <div className="seat">{t.soCho} chỗ</div>
                    <span className={"tag " + s.tag}>{s.ten}</span>
                    {m && <div className={m.cls}>{m.text}</div>}
                  </div>
                );
              })}
            </div>
            {sapDen && (
              <div className="banner b-info">
                <Icon name="alarm-clock" />
                <div className="grow">
                  <b>{sapDen.ma} có khách đặt lúc {sapDen.gioHen}.</b> Xếp khách vãng lai vào {sapDen.ma} sẽ bị cảnh báo vì chỉ còn dưới 60 phút.
                </div>
              </div>
            )}
            <div className="banner">
              <Icon name="crown" />
              <div className="grow">
                Phòng VIP P01–P04 chỉ quản lý ca xếp. Yêu cầu phòng VIP từ quầy được chuyển cho <b>Đỗ Minh Tuấn</b>.
              </div>
              <button className="btn btn-secondary btn-sm">Chuyển yêu cầu VIP</button>
            </div>
          </div>

          {sel ? (
            <div className="card">
              <div className="card-h">
                <div>
                  <h2>{sel.ma}</h2>
                  <div className="muted sm">{khuSel ? khuSel.ten : ""} · {sel.soCho} chỗ tiêu chuẩn</div>
                </div>
                <span className={"tag " + TT[sel.trangThai].tag}>{TT[sel.trangThai].ten}</span>
              </div>
              <div className="card-b stack">
                {sel.trangThai === "trong" ? (
                  <>
                    <div className="field">
                      <label>Số khách <span className="req">*</span></label>
                      <span className="stepper">
                        <span onClick={() => setSoKhach((n) => Math.max(1, n - 1))}>−</span>
                        <b>{soKhach}</b>
                        <span onClick={() => setSoKhach((n) => n + 1)}>+</span>
                      </span>
                    </div>
                    <div className="field">
                      <label>Khách đặt trước <span className="opt">(không bắt buộc)</span></label>
                      <div className="select"><span className="ph-t">Khách vãng lai</span></div>
                    </div>
                    <div className="field">
                      <label>Ghép bàn liền kề <span className="opt">(khi nhóm đông hơn số chỗ)</span></label>
                      <div className="opt-row">
                        {sel.lienKe.length ? sel.lienKe.map((ma) => {
                          const lk = tables.find((x) => x.ma === ma);
                          const ok = lk && lk.trangThai === "trong";
                          return <span key={ma} className="check">{ma} ({lk ? lk.soCho : "?"} chỗ{ok ? "" : `, ${TT[lk.trangThai].ten.toLowerCase()} – không ghép được`})</span>;
                        }) : <span className="muted sm">Không có bàn liền kề</span>}
                      </div>
                      <span className="hint">Chỉ ghép bàn đang Trống và có trong danh sách liền kề ở danh mục Khu vực và bàn.</span>
                    </div>
                  </>
                ) : (
                  <p className="muted sm">Bàn không ở trạng thái Trống nên không xếp khách mới được.</p>
                )}
                <dl className="kv">
                  <dt>Phục vụ</dt>
                  <dd>{sel.phucVu.map((n, i) => <span key={n}>{i > 0 && <br />}{n}</span>)}</dd>
                  <dt>Đặt trước</dt>
                  <dd>{sel.gioHen ? `Khách hẹn ${sel.gioHen}` : "Không có trong 60 phút"}</dd>
                </dl>
                {laVip && <div className="banner b-warning"><Icon name="crown" /><div className="grow">Phòng VIP chỉ quản lý ca xếp.</div></div>}
                {thongBao && (
                  <div className={"banner " + (thongBao.ok ? "b-success" : "b-danger")}>
                    <Icon name={thongBao.ok ? "check-circle-2" : "alert-triangle"} />
                    <div className="grow">{thongBao.text}</div>
                  </div>
                )}
              </div>
              <div className="card-f">
                <button className="btn btn-text" onClick={() => setChon(null)}>Bỏ chọn</button>
                <button className="btn btn-primary" disabled={sel.trangThai !== "trong" || laVip} onClick={xep}>
                  <Icon name="check" />
                  Xếp khách, mở order
                </button>
              </div>
            </div>
          ) : (
            <div className="card">
              <div className="card-b">
                <p className="muted">Chọn một bàn trên sơ đồ để xem và xếp khách. Giờ hiện tại {time}.</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </>
  );
}
