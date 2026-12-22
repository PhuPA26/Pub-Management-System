import { useEffect, useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { banApi } from "../api/services";
import { useApi } from "../api/useApi";
import { Bao, CtxLine, Icon, useLam, useScreen } from "../shell";

/* Màn mẫu lấy dữ liệu qua API (src/api/services.js → banApi).
   Khi chưa có backend, dữ liệu đến từ src/api/mock/db.js. meta.api: màn đã nối máy chủ. */
export const meta = { screen: "F1.1.1", time: "18:40", api: true };

const TT = {
  trong: { card: "t-free", tag: "s-success", ten: "Trống" },
  dat: { card: "t-booked", tag: "s-info", ten: "Đã đặt" },
  "phuc-vu": { card: "t-serving", tag: "s-brand", ten: "Đang phục vụ" },
  "cho-tt": { card: "t-pay", tag: "s-warning", ten: "Chờ thanh toán" },
  "cho-don": { card: "t-clean", tag: "s-neutral", ten: "Chờ dọn" },
};
const TT_ORDER = ["trong", "dat", "phuc-vu", "cho-tt", "cho-don"];

function metaLine(t, tables = []) {
  if (t.trangThai === "phuc-vu" && t.ghepVoi) return { cls: "meta muted", text: `Ghép với ${t.ghepVoi}` };
  if (t.trangThai === "phuc-vu" && t.gioVao) return { cls: "meta muted", text: `Vào ${t.gioVao}${t.soKhach ? `, ${t.soKhach} khách` : ""}` };
  if (t.trangThai === "cho-tt" && t.gioVao) return { cls: "meta muted", text: `Vào ${t.gioVao}` };
  if (t.trangThai === "dat" && t.gioHen) return t.sapDen ? { cls: "meta info-t b", text: `Khách hẹn ${t.gioHen}` } : { cls: "meta muted", text: `Hẹn ${t.gioHen}` };
  if (t.trangThai === "trong" && t.gioHen) return { cls: "meta info-t b", text: `Có đặt ${t.gioHen}` };
  /* Chỉ ghi bàn liền kề đang Trống, vì bàn đang phục vụ không ghép được (UI-15) */
  const ghepDuoc = t.trangThai === "trong" ? t.lienKe.filter((m) => (tables.find((x) => x.ma === m) || {}).trangThai === "trong") : [];
  if (ghepDuoc.length) {
    return { cls: "meta muted", text: `Ghép được với ${ghepDuoc.join(", ")}` };
  }
  return null;
}

export default function ScreenF1_1_1() {
  const { time, role, who, dutyTitle } = useScreen();
  const [khu, setKhu] = useState("T1");
  const [soKhach, setSoKhach] = useState(4);
  const [chiBanHop, setChiBanHop] = useState(true);
  const [chon, setChon] = useState("B05");
  const [thongBao, setThongBao] = useState(null);

  /* Tự tải lại để thấy bàn do máy khác xếp, phục vụ yêu cầu thanh toán, dọn xong (QT-BG-07) */
  const kv = useApi(() => banApi.khuVuc(), [], 20);
  const ds = useApi(() => banApi.danhSach(khu), [khu], 20);
  const choBan = useApi(() => banApi.soNhomCho(), [], 20);
  const tables = ds.data || [];
  const sel = tables.find((t) => t.ma === chon) || null;
  const khuSel = (kv.data || []).find((k) => k.ma === khu);
  const laVip = khuSel && khuSel.loai === "vip";
  /* QT-BG-01: phòng VIP chỉ quản lý ca xếp; bàn thường chỉ thu ngân phụ trách bàn xếp.
     Ca B tách thu ngân phụ trách bàn với thu ngân thanh toán; ca A một thu ngân làm cả hai. */
  const tnThanhToan = role === "thungan" && dutyTitle === "Thu ngân thanh toán";
  const duocXepKhu = laVip ? role === "quanly" : role === "thungan" && !tnThanhToan;
  const lyDoKhoa = duocXepKhu ? null
    : laVip ? "Phòng VIP chỉ quản lý ca xếp."
    : tnThanhToan ? `${who} đang trực thu ngân thanh toán ca B nên không xếp bàn; bàn thường do thu ngân phụ trách bàn xếp.`
    : "Bàn thường do thu ngân phụ trách bàn xếp; quản lý ca chỉ xếp phòng VIP.";
  const { lam, busy, tb } = useLam();
  const [dungKhachDat, setDungKhachDat] = useState(false);
  /* Bấm đúp "Xếp khách": khóa từ lúc bấm (ref) tới khi sơ đồ tải lại trạng thái mới của bàn (daXep) */
  const dangXep = useRef(false);
  const [daXep, setDaXep] = useState(null);
  const [ghep, setGhep] = useState([]);
  /* QT-BG-02: bàn Trống có khách đặt trong 60 phút tới. Xếp khách vãng lai vẫn được nhưng phải xác nhận cảnh báo */
  const [khachDat, setKhachDat] = useState("vang-lai");
  const [daBaoKhach, setDaBaoKhach] = useState(false);
  const phut = (hm) => { const [h, m] = hm.split(":").map(Number); return h * 60 + m; };
  const conPhut = sel && sel.trangThai === "trong" && sel.gioHen ? phut(sel.gioHen) - phut(time) : null;
  const canhBaoDat = conPhut != null && conPhut >= 0 && conPhut <= 60 && khachDat === "vang-lai";
  /* Bàn Đã đặt chỉ xếp cho đúng khách đã đặt (QT-BG-01) */
  const xepDuoc = sel && duocXepKhu && daXep !== sel.ma && ((sel.trangThai === "trong" && (!canhBaoDat || daBaoKhach)) || (sel.trangThai === "dat" && dungKhachDat));
  const soChoGhep = sel ? sel.soCho + ghep.reduce((s, ma) => s + ((tables.find((x) => x.ma === ma) || {}).soCho || 0), 0) : 0;

  useEffect(() => { setThongBao(null); setDungKhachDat(false); setGhep([]); setKhachDat("vang-lai"); setDaBaoKhach(false); }, [khu, chon]);

  useEffect(() => { setDaXep(null); }, [khu, chon, sel && sel.trangThai]);

  const dem = useMemo(() => Object.fromEntries(TT_ORDER.map((k) => [k, tables.filter((t) => t.trangThai === k).length])), [tables]);
  const tongBan = (kv.data || []).reduce((s, k) => s + k.soBan, 0);
  const tongTrong = (kv.data || []).reduce((s, k) => s + k.soBanTrong, 0);
  const sapDen = tables.find((t) => t.sapDen);

  const chuyenVip = () => lam(() => banApi.chuyenYeuCauVip(soKhach, laVip && sel ? sel.ma : undefined),
    (r) => `Đã chuyển yêu cầu phòng VIP ${soKhach} khách${laVip && sel ? ", phòng " + sel.ma : ""} cho quản lý ca ${r.quanLyCa.join(", ")}.`);

  const xep = async () => {
    if (dangXep.current) return;
    dangXep.current = true;
    try {
      const nhanDat = sel.trangThai === "dat" || khachDat === "dat";
      const kq = await banApi.xepBan(sel.ma, soKhach, nhanDat, ghep);
      const ai = nhanDat && sel.datTruoc ? ` (khách đặt trước: ${sel.datTruoc.ten})` : "";
      const gh = ghep.length ? ` ghép ${ghep.join(", ")}` : "";
      const chuyen = kq && kq.datCanChuyen ? ` Đặt trước ${kq.datCanChuyen.gioHen} của ${kq.datCanChuyen.ten} cần chuyển sang bàn khác ở Danh sách chờ.` : "";
      setThongBao({ ok: true, text: `Đã xếp ${soKhach} khách vào ${sel.ma}${gh}${ai} và báo phục vụ khu vực.${chuyen}` });
      setGhep([]);
      setDaXep(sel.ma);
      ds.reload();
      kv.reload();
    } catch (e) {
      setThongBao({ ok: false, text: e.message });
    } finally {
      dangXep.current = false;
    }
  };

  return (
    <>
      <header className="ph">
        <div>
          <h1>Sơ đồ bàn và xếp bàn</h1>
          <p className="ctx">
            <CtxLine extra={kv.data ? `Còn ${tongTrong}/${tongBan} bàn trống` : ""} />
          </p>
        </div>
        <div className="acts">
          <Link className="btn btn-secondary" to="/man-hinh/F1-1-2">
            <Icon name="list-checks" />
            Danh sách chờ{choBan.data == null ? "" : ` (${choBan.data})`}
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
            <button type="button" key={k.ma} aria-pressed={k.ma === khu} className={"chip" + (k.ma === khu ? " on" : "")} onClick={() => { setKhu(k.ma); setChon(null); }}>
              {k.ten} <span className="n">({k.soBanTrong} trống)</span>
            </button>
          ))}
        </div>
        <span className="grow" /> <span className="lbl sm">Số khách</span>{" "}
        <span className="stepper sm">
          <button type="button" aria-label="Bớt 1 khách" onClick={() => setSoKhach((n) => Math.max(1, n - 1))}>−</button>
          <b>{soKhach}</b>
          <button type="button" aria-label="Thêm 1 khách" onClick={() => setSoKhach((n) => n + 1)}>+</button>
        </span>{" "}
        <button type="button" aria-pressed={chiBanHop} className={"chip" + (chiBanHop ? " on" : "")} onClick={() => setChiBanHop((v) => !v)}>
          <Icon name="filter" />
          Chỉ bàn hợp {soKhach} khách
        </button>
      </div>
      <div className="content">
        <div className="split-r">
          <div className="stack">
            <div className="row wrap">
              {TT_ORDER.map((k) => (
                <span key={k} className={"tag " + TT[k].tag}>{TT[k].ten} {dem[k]}</span>
              ))}
              {khuSel && Object.keys(khuSel.trongTheoSoCho).length > 0 && (
                <span className="muted sm">Còn trống: {Object.entries(khuSel.trongTheoSoCho).map(([cho, n]) => `${n} bàn ${cho} chỗ`).join(", ")}</span>
              )}
            </div>
            {ds.error && <div className="banner b-danger"><Icon name="alert-triangle" /><div className="grow">Không tải được sơ đồ bàn: {ds.error.message}</div><button className="btn btn-secondary btn-sm" onClick={() => { ds.reload(); kv.reload(); }}>Thử lại</button></div>}
            <div className="tables" style={ds.loading && !ds.data ? { opacity: 0.5 } : undefined}>
              {tables.map((t) => {
                const s = TT[t.trangThai];
                const m = metaLine(t, tables);
                const dim = chiBanHop && t.soCho < soKhach;
                return (
                  <div key={t.ma} className={["tcard", s.card, dim && "dim", t.ma === chon && "sel"].filter(Boolean).join(" ")} onClick={() => { setChon(t.ma); if (t.trangThai === "dat" && t.datTruoc && t.datTruoc.soKhach) setSoKhach(t.datTruoc.soKhach); }} style={{ cursor: "pointer" }}>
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
                  <b>{sapDen.ma} có khách đặt lúc {sapDen.gioHen}.</b> Xếp khách vãng lai vào {sapDen.ma} sẽ bị cảnh báo vì chỉ còn dưới 60 phút; khách đặt đến thì chọn tên khách ở ô Khách đặt trước.
                </div>
              </div>
            )}
            {role !== "quanly" && (
              <div className="banner">
                <Icon name="crown" />
                <div className="grow">
                  Phòng VIP P01–P04 chỉ quản lý ca xếp. Khách tại quầy muốn phòng VIP thì chuyển yêu cầu ({soKhach} khách{laVip && sel ? `, phòng ${sel.ma}` : ""}) cho quản lý ca đang trực.
                </div>
                {!tnThanhToan && <button type="button" className="btn btn-secondary btn-sm" disabled={busy} onClick={chuyenVip}>Chuyển yêu cầu VIP</button>}
              </div>
            )}
          </div>

          {sel ? (
            <div className="card">
              <div className="card-h">
                <div>
                  <h2>{sel.ma}</h2>
                  <div className="muted sm">{khuSel ? khuSel.ten : ""}, {sel.soCho} chỗ tiêu chuẩn</div>
                </div>
                <span className={"tag " + TT[sel.trangThai].tag}>{TT[sel.trangThai].ten}</span>
              </div>
              <div className="card-b stack">
                {sel.trangThai === "trong" ? (
                  <>
                    <div className="field">
                      <label>Số khách <span className="req">*</span></label>
                      <span className="stepper">
                        <button type="button" aria-label="Bớt 1 khách" onClick={() => setSoKhach((n) => Math.max(1, n - 1))}>−</button>
                        <b>{soKhach}</b>
                        <button type="button" aria-label="Thêm 1 khách" onClick={() => setSoKhach((n) => n + 1)}>+</button>
                      </span>
                    </div>
                    <div className="field">
                      <label htmlFor="khach-dat">Khách đặt trước <span className="opt">(không bắt buộc)</span></label>
                      {sel.datTruoc ? (
                        <select id="khach-dat" className="input" value={khachDat} onChange={(e) => {
                          setKhachDat(e.target.value);
                          setDaBaoKhach(false);
                          if (e.target.value === "dat" && sel.datTruoc.soKhach) setSoKhach(sel.datTruoc.soKhach);
                        }}>
                          <option value="vang-lai">Khách vãng lai</option>
                          <option value="dat">{sel.datTruoc.ten}, hẹn {sel.gioHen}{sel.datTruoc.soKhach ? `, ${sel.datTruoc.soKhach} khách` : ""}</option>
                        </select>
                      ) : (
                        <div className="sm muted">Khách vãng lai, bàn không có đặt trước</div>
                      )}
                    </div>
                    {canhBaoDat && (
                      <div className="banner b-warning">
                        <Icon name="alarm-clock" />
                        <div className="grow">
                          <b>{sel.ma} có khách đặt lúc {sel.gioHen}, chỉ còn {conPhut} phút.</b> Xếp khách vãng lai thì phải báo khách trả bàn trước giờ hẹn,
                          hoặc chuyển khách đặt sang bàn khác.
                          <label className="row sm mt-2" style={{ gap: "8px", cursor: "pointer" }}>
                            <input type="checkbox" checked={daBaoKhach} onChange={(e) => setDaBaoKhach(e.target.checked)} />
                            Đã báo khách, vẫn xếp khách vãng lai
                          </label>
                        </div>
                      </div>
                    )}
                    <div className="field">
                      <label>Ghép bàn liền kề <span className="opt">(khi nhóm đông hơn số chỗ)</span></label>
                      <div className="opt-row">
                        {sel.lienKe.length ? sel.lienKe.map((ma) => {
                          const lk = tables.find((x) => x.ma === ma);
                          const ok = lk && lk.trangThai === "trong";
                          return (
                            <label key={ma} className="row sm" style={{ gap: "6px", cursor: ok ? "pointer" : "default", opacity: ok ? 1 : 0.6 }}>
                              <input type="checkbox" disabled={!ok} checked={ghep.includes(ma)}
                                onChange={(e) => setGhep((g) => (e.target.checked ? [...g, ma] : g.filter((x) => x !== ma)))} />
                              {ma} ({lk ? lk.soCho : "?"} chỗ{ok ? "" : `, ${lk ? TT[lk.trangThai].ten.toLowerCase() : "không rõ"} – không ghép được`})
                            </label>
                          );
                        }) : <span className="muted sm">Không có bàn liền kề</span>}
                      </div>
                      <span className="hint">Chỉ ghép bàn đang Trống và có trong danh sách liền kề ở danh mục Khu vực và bàn.</span>
                      {soKhach > soChoGhep && (
                        <span className="errmsg"><Icon name="alert-circle" />{soKhach} khách nhiều hơn {soChoGhep} chỗ{ghep.length ? " sau khi ghép" : ""}; ghép thêm bàn liền kề hoặc chọn bàn khác.</span>
                      )}
                    </div>
                  </>
                ) : sel.trangThai === "dat" ? (
                  <>
                    <div className="field">
                      <label>Số khách <span className="req">*</span></label>
                      <span className="stepper">
                        <button type="button" aria-label="Bớt 1 khách" onClick={() => setSoKhach((n) => Math.max(1, n - 1))}>−</button>
                        <b>{soKhach}</b>
                        <button type="button" aria-label="Thêm 1 khách" onClick={() => setSoKhach((n) => n + 1)}>+</button>
                      </span>
                    </div>
                    <div className="field">
                      <label>Khách đặt trước</label>
                      <div className="sm">
                        <b>{sel.datTruoc ? sel.datTruoc.ten : "Khách đặt trước"}</b> {sel.gioHen ? `, hẹn ${sel.gioHen}` : ""}
                        {sel.datTruoc && sel.datTruoc.soKhach ? `, ${sel.datTruoc.soKhach} khách` : ""}
                      </div>
                      <label className="row sm mt-2" style={{ gap: "8px", cursor: "pointer" }}>
                        <input type="checkbox" checked={dungKhachDat} onChange={(e) => setDungKhachDat(e.target.checked)} />
                        Đúng khách đã đặt bàn này đã đến
                      </label>
                      <span className="hint">Bàn Đã đặt chỉ xếp cho đúng khách đã đặt; khách vãng lai xếp vào bàn Trống khác.</span>
                    </div>
                  </>
                ) : (
                  <p className="muted sm">Bàn không ở trạng thái Trống nên không xếp khách mới được.</p>
                )}
                <dl className="kv">
                  {sel.phucVu.length > 0 && <dt>Phục vụ</dt>}
                  {sel.phucVu.length > 0 && <dd>{sel.phucVu.map((n, i) => <span key={n}>{i > 0 && <br />}{n}</span>)}</dd>}
                  <dt>Đặt trước</dt>
                  <dd>{sel.gioHen ? `Khách hẹn ${sel.gioHen}` : "Không có trong 60 phút"}</dd>
                </dl>
                {lyDoKhoa && <div className="banner b-warning"><Icon name={laVip ? "crown" : "lock"} /><div className="grow">{lyDoKhoa}</div></div>}
                {thongBao && (
                  <div className={"banner " + (thongBao.ok ? "b-success" : "b-danger")}>
                    <Icon name={thongBao.ok ? "check-circle-2" : "alert-triangle"} />
                    <div className="grow">{thongBao.text}</div>
                  </div>
                )}
              </div>
              <div className="card-f">
                <button className="btn btn-text" onClick={() => setChon(null)}>Bỏ chọn</button>
                <button className="btn btn-primary" disabled={!xepDuoc} onClick={xep}>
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
      <Bao tb={tb} />
    </>
  );
}
