import { useState } from "react";
import { bepApi } from "../api/services";
import { useApi } from "../api/useApi";
import { Icon, phutTu, useScreen } from "../shell";
import { ThongBao, useThaoTac } from "../shell/HopThoai";
import { gio } from "../shell/tien";

/* Màn chế biến theo trạm (BFD F1.2.4): máy bếp xem Bếp nóng, Bếp nướng; máy quầy bar xem Bar.
   Máy chủ chọn trạm theo loại máy; mỗi phiếu là một dòng order. Tự tải lại mỗi 2 giây để phiếu mới lên màn trong 3 giây (QT-BG-09). */
export const meta = { screen: "F1.2.4", time: "19:05", api: true };

/* Nơi chế biến của món (CSDL) → tên trạm trên màn */
const TRAM = { "Bếp": "Bếp nóng", "Bếp nướng": "Bếp nướng", Bar: "Bar" };
const TRAM_CUA_MAY = { bep: ["Bếp", "Bếp nướng"], bar: ["Bar"] };

/* Màu do máy chủ tính (QT-BG-09): Vàng khi đã qua 80% thời gian chuẩn, Đỏ khi quá hạn */
const cotCua = (p) => (p.trangThai === "Chờ làm" ? "cho" : p.mau === "Đỏ" ? "tre" : p.mau === "Vàng" ? "sap-tre" : "lam");
const COT = [["tre", "Quá hạn"], ["sap-tre", "Sắp trễ"], ["lam", "Đang làm"], ["cho", "Chờ làm"]];
const MAU = {
  "Đỏ": ["k-late", "s-danger", "t-late"],
  "Vàng": ["k-warn", "s-warning", "t-warn"],
};

function nhanThoiGian(p) {
  const tre = phutTu(p.hanRaMon);
  if (tre == null) return p.mau === "Đỏ" ? "Quá hạn" : "…";
  if (p.mau === "Đỏ") return tre < 1 ? "Vừa quá hạn" : `Trễ ${tre} phút`;
  return `Còn ${Math.max(1, -tre)} phút`;
}
const tiLe = (p) => {
  const daQua = phutTu(p.thoiDiemGoi);
  return Math.round(Math.min(1, Math.max(0, daQua / Math.max(1, daQua - phutTu(p.hanRaMon)))) * 100);
};

export default function ScreenF1_2_4() {
  const { role } = useScreen();
  const cacTram = TRAM_CUA_MAY[role] || Object.keys(TRAM);
  const [chon, setTram] = useState(cacTram[0]);
  const tram = cacTram.includes(chon) ? chon : cacTram[0];
  const { data, error, reload } = useApi(() => bepApi.phieu(), [role], 2);
  const { busy, tb, chay } = useThaoTac();
  const lam = async (fn, xong) => { await chay(fn, xong); reload(); };

  const cuaTram = (data ? data.phieu : []).filter((p) => p.noiCheBien === tram);
  const phieu = cuaTram.filter((p) => p.trangThai !== "Đã xong");
  const daXong = cuaTram.filter((p) => p.trangThai === "Đã xong").reverse();
  const vuaHuy = (data && data.vuaHuy) || [];
  const mon = (data ? data.mon : []).filter((m) => m.noiCheBien === tram);
  const theoCot = Object.fromEntries(COT.map(([k]) => [k, phieu.filter((p) => cotCua(p) === k)]));

  return (
    <div className="kds">
      <div className="kds-top">
        <span className="st">{TRAM[tram].toUpperCase()}</span>
        <span>{phieu.length} phiếu</span>
        {theoCot.tre.length > 0 && <span className="tag s-danger">{theoCot.tre.length} quá hạn</span>}
        {theoCot["sap-tre"].length > 0 && <span className="tag s-warning">{theoCot["sap-tre"].length} sắp trễ</span>}
        <span className="grow" />
        {cacTram.length > 1 && (
          <div className="chips">
            {cacTram.map((k) => (
              <button key={k} type="button" className={"chip" + (k === tram ? " on" : "")} onClick={() => setTram(k)}>
                {TRAM[k]} <span className="n">{(data ? data.phieu : []).filter((p) => p.noiCheBien === k && p.trangThai !== "Đã xong").length}</span>
              </button>
            ))}
          </div>
        )}
      </div>
      {error && <div style={{ padding: "16px 20px 0" }}><ThongBao tb={{ ok: false, text: "Không tải được phiếu: " + error.message }} onThuLai={reload} /></div>}
      {tb && <div style={{ padding: "16px 20px 0" }}><ThongBao tb={tb} /></div>}
      <div className="grid" style={{ gridTemplateColumns: "minmax(0,1fr) 280px", gap: "0" }}>
        <div className="kds-cols">
          {COT.map(([k, ten]) => (
            <div className="kds-col" key={k}>
              <h4>
                <span>{ten}</span>
                <span>{theoCot[k].length}</span>
              </h4>
              {theoCot[k].map((p) => {
                const [cls, tag, timer] = MAU[p.mau] || [k === "lam" ? "k-doing" : "", k === "lam" ? "s-info" : "s-neutral", ""];
                return (
                  <div className={"ticket " + cls} key={p.id}>
                    <div className="tk-h">
                      <span className="tk-table">{p.ban}</span>
                      <span className={"tag " + tag}>{nhanThoiGian(p)}</span>
                    </div>
                    <div className="tk-time">Gọi {gio(p.thoiDiemGoi)}, Hạn {gio(p.hanRaMon)}</div>
                    <ul className="tk-items">
                      <li>
                        <span className="q">{p.soLuong}×</span>
                        <span>{p.mon}</span>
                      </li>
                    </ul>
                    {p.ghiChu && (
                      <div className="tk-note">
                        <Icon name="alert-triangle" />
                        {p.ghiChu}
                      </div>
                    )}
                    {p.huyChoDuyet > 0 && (
                      <div className="tk-note">
                        <Icon name="hand" />
                        <b>Khách xin hủy {p.huyChoDuyet}, tạm dừng.</b> Chờ quản lý ca duyệt.
                      </div>
                    )}
                    {p.trangThai === "Đang làm" && (
                      <div className={"timer " + timer}>
                        <div className="bar"><i style={{ width: tiLe(p) + "%" }} /></div>
                      </div>
                    )}
                    {p.trangThai === "Đang làm" ? (
                      <button className="btn btn-primary btn-block" disabled={busy} onClick={() => lam(() => bepApi.xong(p.id))}>
                        <Icon name="check" />
                        Đã xong
                      </button>
                    ) : (
                      <button className="btn btn-secondary btn-block" disabled={busy} onClick={() => lam(() => bepApi.batDau(p.id))}>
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
          {vuaHuy.length > 0 && (
            <>
              <h3>Vừa hủy, dừng làm</h3>
              <div className="checklist mt-2 mb-4 sm">
                {vuaHuy.map((h) => (
                  <div className="ci" key={h.id}>
                    <span className="grow"><b className="danger-t">{h.ban}, {h.mon} × {h.soLuong}</b><br />{h.lyDo}</span>
                    <span className="muted">{gio(h.thoiDiem)}</span>
                  </div>
                ))}
              </div>
            </>
          )}
          <h3>Đã xong, chờ bưng</h3>
          <div className="checklist mt-2 sm">
            {daXong.map((p) => (
              <div className="ci" key={p.id}>
                <span className="grow">{p.ban}, {p.mon} × {p.soLuong}</span>
                <span className="muted">{gio(p.thoiDiemXong)}</span>
              </div>
            ))}
            {!daXong.length && <p className="sm muted">Chưa có món nào.</p>}
          </div>
          <h3 className="mt-6">Báo hết món</h3>
          <p className="sm muted mt-2">Chạm một lần để báo hết hoặc mở bán lại món do {TRAM[tram].toLowerCase()} đã báo hết.</p>
          <div className="checklist mt-3" style={{ maxHeight: "50vh", overflowY: "auto" }}>
            {mon.map((m) => {
              const het = m.trangThai !== "Đang bán";
              /* Món hết tồn do hệ thống tạm ngưng: bếp không tự mở bán lại được (QT-TD-03) */
              const khoa = het && m.lyDoTamNgung !== "Bếp báo hết";
              return (
                <button type="button" className="ci" key={m.id} aria-pressed={het} disabled={busy || khoa}
                  onClick={() => lam(() => (het ? bepApi.moBanLai(m.id) : bepApi.baoHet(m.id)), het ? `Đã mở bán lại ${m.ten}.` : (r) => `Đã báo hết ${m.ten}, phục vụ và quản lý ca được báo.` + (r.banDangCho.length ? ` Bàn đang chờ món này: ${r.banDangCho.map((b) => `${b.ban} × ${b.soLuong}`).join(", ")}; đợi phục vụ hỏi khách.` : ""))}
                  style={{ width: "100%", textAlign: "left", background: "none", border: 0, borderBottom: "1px solid var(--border)", font: "inherit", color: "inherit", cursor: khoa ? "default" : "pointer" }}>
                  <span className="grow b">{m.ten}</span>
                  {het ? <span className="tag s-danger nodot">{khoa ? m.lyDoTamNgung : "Đã báo hết"}</span> : <span className="tag s-success nodot">Đang bán</span>}
                </button>
              );
            })}
          </div>
          <p className="hint mt-3">
            Màn chế biến không hiện giá bán. Bấm Đã xong thì phục vụ khu vực được báo mang món ra.
          </p>
        </div>
      </div>
    </div>
  );
}
