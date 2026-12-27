import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { goiMonApi, thongBaoApi } from "../api/services";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Icon, phutTu, useScreen } from "../shell";
import HopThoai, { ThongBao, useThaoTac } from "../shell/HopThoai";
import { gio, tien } from "../shell/tien";

export const meta = { screen: "F1.2.1", time: "19:06", api: true };

const TT = {
  trong: ["t-free", "s-success", "Trống"],
  dat: ["t-booked", "s-info", "Đã đặt"],
  "phuc-vu": ["t-serving", "s-brand", "Đang phục vụ"],
  "cho-tt": ["t-pay", "s-warning", "Chờ thanh toán"],
  "cho-don": ["t-clean", "s-neutral", "Chờ dọn"],
};
const thoiLuong = (t) => { const qua = phutTu(t); if (qua == null) return ""; const p = Math.max(0, qua); return p < 60 ? `, ${p} phút` : `, ${Math.floor(p / 60)} giờ ${p % 60} phút`; };
const coViec = (b) => b.trangThai === "cho-don" || (!b.ghepVoi && (b.choBung || b.choXacNhanQr || (b.khachGoiTT && b.trangThai === "phuc-vu")));
const duongOrder = (ma) => screenPath("F1.2.2") + "?ban=" + encodeURIComponent(ma);

function ghiChu(b) {
  if (b.ghepVoi) return ["muted", `Ghép với ${b.ghepVoi}`];
  if (b.choBung) return ["success-t b", `${b.choBung} món đã xong`];
  if (b.choXacNhanQr) return ["warning-t b", `${b.choXacNhanQr} dòng QR chờ`];
  if (b.khachGoiTT && b.trangThai === "phuc-vu") return ["warning-t b", "Khách gọi thanh toán"];
  if (b.gioHen) return ["info-t b", `Có đặt ${b.gioHen}`];
  return null;
}

export default function ScreenF1_2_1() {
  const navigate = useNavigate();
  useScreen(); /* vẽ lại khi đồng hồ đổi phút để cập nhật thời gian ngồi */
  const [chiCoViec, setChiCoViec] = useState(false);
  const [chon, setChon] = useState(null);
  const [khachDi, setKhachDi] = useState(null);
  const { data, error, reload } = useApi(() => goiMonApi.banCuaToi(), [], 10);
  const { busy, tb, chay } = useThaoTac();
  const ban = data ? data.ban : [];
  const sel = ban.find((b) => b.ma === chon);
  const order = useApi(() => (sel && sel.orderId ? goiMonApi.order(sel.orderId) : Promise.resolve(null)), [sel && sel.orderId, data]);
  const o = order.data && sel && order.data.id === sel.orderId ? order.data : null;

  const lam = async (fn, xong) => { await chay(fn, xong); reload(); };
  const yeuCauTT = (ma) => lam(() => goiMonApi.yeuCauThanhToan(ma), (r) => [`Đã báo thu ngân: ${ma} chờ thanh toán.`, ...((r && r.canhBao) || [])].join(" "));
  const viec = ban.filter(coViec);
  /* Thông báo bàn mới: mở order của bàn và đánh dấu đã đọc */
  const banMoi = (data ? data.thongBao : []).filter((t) => t.loai === "Bàn mới")
    .map((t) => ({ ...t, ban: ban.find((b) => b.orderId === t.banGhiLienQuanId && !b.ghepVoi) })).filter((t) => t.ban);
  const moOrder = (b, tbId) => { if (tbId) thongBaoApi.daDoc(tbId).catch(() => {}); navigate(duongOrder(b.ghepVoi || b.ma)); };

  return (
    <div className="tab-body">
      {error && <ThongBao tb={{ ok: false, text: "Không tải được bàn: " + error.message }} onThuLai={reload} />}
      <div className="grid pv-grid" style={{ gridTemplateColumns: "1fr 380px", alignItems: "start" }}>
        <div>
          <div className="row between">
            <h1>Bàn trong khu vực</h1>
            <div className="chips">
              <button type="button" className={"chip" + (chiCoViec ? "" : " on")} onClick={() => setChiCoViec(false)}>
                {data ? data.tenKhu : "…"} <span className="n">{ban.length}</span>
              </button>
              <button type="button" className={"chip" + (chiCoViec ? " on" : "")} onClick={() => setChiCoViec(true)}>
                Chỉ bàn có việc <span className="n">{viec.length}</span>
              </button>
            </div>
          </div>
          <p className="sm muted mt-2">Chỉ hiện bàn thuộc khu được giao trong ca theo lịch ca.</p>
          <div className="tables mt-4">
            {(chiCoViec ? viec : ban).map((b) => {
              const [card, tag, ten] = TT[b.trangThai];
              const g = ghiChu(b);
              return (
                <div key={b.ma} className={`tcard ${card}${chon === b.ma ? " sel" : ""}`} style={{ cursor: "pointer" }} onClick={() => setChon(b.ma)}>
                  <div className="code">{b.ma}</div>
                  <div className="seat">{b.soKhach && !b.ghepVoi ? `${b.soKhach} khách${thoiLuong(b.vaoLuc)}` : `${b.soCho} chỗ`}</div>
                  <span className={"tag " + tag}>{ten}</span>
                  {g && <div className={"meta " + g[0]}>{g[1]}</div>}
                </div>
              );
            })}
          </div>
          {sel && (
            <div className="card mt-4">
              <div className="card-b row between">
                <div>
                  <h3>{sel.ma}{sel.soKhach ? `, ${sel.soKhach} khách` : `, ${sel.soCho} chỗ`}</h3>
                  {sel.orderId ? (
                    <>
                      <div className="sm muted">Vào {sel.gioVao}</div>
                      {o && <div className="sm muted">Order {o.soOrder}, {o.dong.length} dòng, tạm tính {tien(o.tamTinh)}</div>}
                    </>
                  ) : <div className="sm muted">{TT[sel.trangThai][2]}</div>}
                </div>
                <div className="row">
                  {sel.trangThai === "phuc-vu" && (
                    <button className="btn btn-secondary" disabled={busy} onClick={() => yeuCauTT(sel.ma)}>
                      <Icon name="receipt" />
                      Yêu cầu thanh toán
                    </button>
                  )}
                  {o && !sel.ghepVoi && (
                    <button className="btn btn-text" disabled={busy} onClick={() => setKhachDi({ ma: sel.ma, no: o.tamTinh })}>
                      <Icon name="log-out" />
                      Khách đi, không trả tiền
                    </button>
                  )}
                  {sel.trangThai === "cho-don" && (
                    <button className="btn btn-primary" disabled={busy} onClick={() => lam(() => goiMonApi.donXong(sel.ma), `${sel.ma} đã dọn xong, về Trống.`)}>
                      <Icon name="sparkles" />
                      Dọn xong
                    </button>
                  )}
                  {sel.orderId && (
                    <Link className="btn btn-primary btn-lg" to={duongOrder(sel.ghepVoi || sel.ma)}>
                      <Icon name="clipboard-list" />
                      Mở order {sel.ghepVoi || sel.ma}
                    </Link>
                  )}
                </div>
              </div>
            </div>
          )}
          {tb && <div className="mt-4"><ThongBao tb={tb} /></div>}
          {khachDi && (
            <HopThoai tieuDe={khachDi.no ? `Báo khách bàn ${khachDi.ma} bỏ về` : `Khách bàn ${khachDi.ma} đi, chưa gọi món`}
              moTa={khachDi.no ? `Bàn còn ${tien(khachDi.no)} chưa trả. Quản lý ca duyệt thì bàn mới đóng.` : "Order đóng ngay, bàn chuyển Chờ dọn."}
              nut={khachDi.no ? "Báo quản lý ca" : "Đóng bàn"} onDong={() => setKhachDi(null)}
              onOk={async (_, ly) => { await (khachDi.no ? goiMonApi.khachBoVe : goiMonApi.khachDi)(khachDi.ma, ly); reload(); }} />
          )}
        </div>
        <div className="card">
          <div className="card-h">
            <h3>Việc cần làm</h3>
            <span className="badge">{viec.length + banMoi.length}</span>
          </div>
          <div className="card-b" style={{ paddingTop: "8px" }}>
            <div className="checklist">
              {banMoi.map((t) => (
                <div className="ci" key={t.id}>
                  <Icon name="user-plus" className="info-t" />
                  <div className="grow">
                    <b>{t.noiDung}</b>
                    <div className="cap muted">{gio(t.thoiDiem)}, bàn mới</div>
                  </div>
                  <button className="btn btn-secondary btn-sm" onClick={() => moOrder(t.ban, t.id)}>Mở order</button>
                </div>
              ))}
              {viec.map((b) => (
                <div className="ci" key={b.ma}>
                  <Icon name={b.trangThai === "cho-don" ? "sparkles" : b.choBung ? "chef-hat" : b.choXacNhanQr ? "qr-code" : "hand"} className={b.choBung ? "success-t" : "warning-t"} />
                  <div className="grow">
                    <b>{b.ma}, {b.trangThai === "cho-don" ? "khách đã về" : ghiChu(b)[1]}</b>
                    {b.trangThai === "cho-don" && <div className="cap muted">Bàn Chờ dọn</div>}
                  </div>
                  {b.trangThai === "cho-don" ? (
                    <button className="btn btn-secondary btn-sm" disabled={busy} onClick={() => lam(() => goiMonApi.donXong(b.ma), `${b.ma} đã dọn xong, về Trống.`)}>Dọn xong</button>
                  ) : !b.choBung && !b.choXacNhanQr ? (
                    <button className="btn btn-secondary btn-sm" disabled={busy} onClick={() => yeuCauTT(b.ma)}>Báo thu ngân</button>
                  ) : (
                    <button className="btn btn-secondary btn-sm" onClick={() => moOrder(b)}>{b.choBung ? "Bưng ra" : "Xem"}</button>
                  )}
                </div>
              ))}
              {data && !viec.length && !banMoi.length && <p className="sm muted">Không có việc nào đang chờ.</p>}
            </div>
            <p className="hint mt-2">
              "Yêu cầu thanh toán" chuyển bàn sang Chờ thanh toán. "Dọn xong" đưa bàn về Trống; nếu danh sách chờ còn
              khách, thu ngân phụ trách bàn được báo ngay.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
