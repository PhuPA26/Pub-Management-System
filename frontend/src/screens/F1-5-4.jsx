import { useState } from "react";
import { goiMonApi, hoaDonApi } from "../api/services";
import { useApi } from "../api/useApi";
import { CtxLine, Icon, useScreen } from "../shell";
import { ThongBao, useThaoTac } from "../shell/HopThoai";
import { gio, tien } from "../shell/tien";

export const meta = { screen: "F1.5.4", time: "21:05", api: true };
const TAG = { "Chờ duyệt": "s-warning", "Đã duyệt": "s-success", "Từ chối": "s-danger" };

export default function ScreenF1_5_4() {
  const { role } = useScreen();
  const chu = role === "chuquan";
  const { data, error, reload } = useApi(() => hoaDonApi.giamGia(), [], 10);
  const { busy, tb, chay } = useThaoTac();
  const [loc, setLoc] = useState("toi");
  const [chon, setChon] = useState(null);
  const [lyDo, setLyDo] = useState("");
  /* Quản lý ca duyệt đến ngưỡng; trên ngưỡng máy chủ đặt cấp duyệt là Chủ quán (QT-HD-02) */
  const duocDuyet = (g) => g.trangThai === "Chờ duyệt" && (chu || g.capDuyet === "Quản lý ca");
  const LOC = [
    ["toi", "Chờ tôi duyệt", duocDuyet],
    ...(chu ? [] : [["chu", "Chờ chủ quán", (g) => g.trangThai === "Chờ duyệt" && g.capDuyet === "Chủ quán"]]),
    ["duyet", "Đã duyệt", (g) => g.trangThai === "Đã duyệt"],
    ["tu-choi", "Đã từ chối", (g) => g.trangThai === "Từ chối"],
  ];
  const tat = data || [];
  const ds = tat.filter(LOC.find(([k]) => k === loc)[2]);
  const g = ds.find((x) => x.id === chon) || ds[0];
  const tamTinh = useApi(() => (g ? goiMonApi.order(g.orderId).then((o) => ({ id: g.orderId, tien: o.tamTinh })) : Promise.resolve(null)), [g && g.orderId]);
  const tt = g && tamTinh.data && tamTinh.data.id === g.orderId ? tamTinh.data.tien : null;
  const xuLy = async (fn, xong) => { await chay(fn, xong); setLyDo(""); reload(); };

  return (
    <>
      <header className="ph">
        <div>
          <h1>Duyệt giảm giá ngoài chương trình</h1>
          <p className="ctx"><CtxLine extra={chu ? "Chủ quán duyệt mọi mức giảm" : "Bạn duyệt đến 20% tổng tạm tính; trên mức đó chuyển chủ quán"} /></p>
        </div>
      </header>
      <div className="toolbar">
        <div className="chips">
          {LOC.map(([k, ten, f]) => (
            <button type="button" key={k} className={"chip" + (loc === k ? " on" : "")} onClick={() => { setLoc(k); setChon(null); setLyDo(""); }}>
              {ten} <span className="n">{tat.filter(f).length}</span>
            </button>
          ))}
        </div>
      </div>
      <div className="content stack">
        {error && <ThongBao tb={{ ok: false, text: "Không tải được đề nghị: " + error.message }} onThuLai={reload} />}
        <ThongBao tb={tb} />
        {data && !ds.length && <div className="card"><div className="card-b"><p className="muted">Không có đề nghị nào.</p></div></div>}
        {g && (
          <div className="split">
            <div className="list">
              {ds.map((x) => (
                <div className={"li" + (x.id === g.id ? " on" : "")} key={x.id} style={{ cursor: "pointer" }} onClick={() => { setChon(x.id); setLyDo(""); }}>
                  <div className="t1">{x.ban} · −{tien(x.soTienGiam)} <span className={"tag " + (TAG[x.trangThai] || "s-neutral")}>{x.trangThai}</span></div>
                  <div className="t2">{x.tyLeTrenTamTinh.toLocaleString("vi-VN")}% · {x.lyDoChiTiet}</div>
                </div>
              ))}
            </div>
            <div className="card">
              <div className="card-h">
                <div>
                  <h2>Bàn {g.ban}</h2>
                  <div className="muted sm">Đề nghị bởi {g.nguoiDeNghi.hoTen} · {gio(g.thoiDiem)}</div>
                </div>
                <span className={"tag " + (TAG[g.trangThai] || "s-neutral")}>{g.trangThai}</span>
              </div>
              <div className="card-b">
                <div className="grid g3">
                  <div className="card kpi">
                    <div className="k">Tổng tạm tính</div>
                    <div className="v">{tt == null ? "…" : tien(tt)}</div>
                  </div>
                  <div className="card kpi">
                    <div className="k">Mức giảm đề nghị</div>
                    <div className="v">−{tien(g.soTienGiam)}</div>
                    <div className="d muted">{g.tyLeTrenTamTinh.toLocaleString("vi-VN")}% · cấp duyệt {g.capDuyet.toLowerCase()}</div>
                  </div>
                  <div className="card kpi">
                    <div className="k">Sau giảm</div>
                    <div className="v">{tt == null ? "…" : tien(tt - g.soTienGiam)}</div>
                    <div className="d muted">chưa kể chương trình và phụ thu</div>
                  </div>
                </div>
                <dl className="kv mt-4">
                  <dt>Nhóm lý do</dt>
                  <dd>{g.nhomLyDo}</dd>
                  <dt>Lý do</dt>
                  <dd>{g.lyDoChiTiet}</dd>
                  {g.lyDoTuChoi && <dt>Lý do từ chối</dt>}
                  {g.lyDoTuChoi && <dd>{g.lyDoTuChoi}</dd>}
                </dl>
                <div className="banner b-info mt-4">
                  <Icon name="info" />
                  <div className="grow">
                    Duyệt thì hóa đơn tạm bị hủy để thu ngân lập lại. Mức giảm này không dùng cùng voucher. Không nhận lý do
                    "khách quen" – khách quen dùng voucher.
                  </div>
                </div>
                {duocDuyet(g) && (
                  <div className="field mt-4">
                    <label htmlFor="tc">Lý do từ chối <span className="opt">(bắt buộc khi từ chối)</span></label>
                    <textarea id="tc" className="textarea" value={lyDo} onChange={(e) => setLyDo(e.target.value)} placeholder="Ví dụ: chỉ giảm món bị chậm" />
                  </div>
                )}
              </div>
              {duocDuyet(g) && (
                <div className="card-f">
                  <button className="btn btn-danger-o" disabled={busy || !lyDo.trim()} onClick={() => xuLy(() => hoaDonApi.tuChoiGiam(g.id, lyDo.trim()), `Đã từ chối giảm giá bàn ${g.ban}.`)}>Từ chối</button>
                  <span className="grow" />
                  <button className="btn btn-primary" disabled={busy} onClick={() => xuLy(() => hoaDonApi.duyetGiam(g.id), `Đã duyệt giảm ${tien(g.soTienGiam)} cho bàn ${g.ban}.`)}>
                    <Icon name="check" />
                    Duyệt giảm {tien(g.soTienGiam)}
                  </button>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </>
  );
}
