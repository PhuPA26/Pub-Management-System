import { useState } from "react";
import { goiMonApi } from "../api/services";
import { useApi } from "../api/useApi";
import { CtxLine, Icon } from "../shell";
import HopThoai, { ThongBao, useThaoTac } from "../shell/HopThoai";
import { gio, tien } from "../shell/tien";

export const meta = { screen: "F1.2.3", time: "20:21", api: true };
const TAG = { "Đã xong": "s-success", "Đang làm": "s-info" };

export default function ScreenF1_2_3() {
  const { data, error, reload } = useApi(() => goiMonApi.huyChoDuyet(), [], 10);
  const bv = useApi(() => goiMonApi.boVeChoDuyet(), [], 10);
  const [khongDuyet, setKhongDuyet] = useState(null);
  const { busy, tb, chay } = useThaoTac();
  const [chon, setChon] = useState(null);
  const [lyDo, setLyDo] = useState("");
  const ds = data || [];
  const h = ds.find((x) => x.id === chon) || ds[0];
  const xuLy = async (fn, xong) => { await chay(fn, xong); setLyDo(""); reload(); bv.reload(); };
  const boVe = bv.data || [];

  return (
    <>
      <header className="ph">
        <div>
          <h1>Duyệt hủy món sau chế biến</h1>
          <p className="ctx"><CtxLine extra={data ? `${ds.length} đề nghị chờ duyệt` : ""} /></p>
        </div>
      </header>
      <div className="content stack">
        {error && <ThongBao tb={{ ok: false, text: "Không tải được đề nghị: " + error.message }} onThuLai={reload} />}
        <ThongBao tb={tb} />
        {boVe.map((x) => (
          <div className="card" key={x.id}>
            <div className="card-h">
              <div>
                <h2>{x.ban}: khách bỏ về không trả tiền</h2>
                <div className="muted sm">Order {x.soOrder}, {x.soKhach} khách, vào {gio(x.gioVao)}</div>
              </div>
              <span className="tag s-danger">Chưa thu {tien(x.soTien)}</span>
            </div>
            <div className="card-b">
              <p>{x.nguoiBao.hoTen} báo lúc {gio(x.thoiDiem)}: {x.lyDo}</p>
              <p className="hint mt-2">Khi duyệt, món đã làm xuất hao hụt, món chưa làm trả lại tồn, số tiền chưa thu vào báo cáo thất thoát, bàn chuyển Chờ dọn.</p>
            </div>
            <div className="card-f">
              <button className="btn btn-danger-o" disabled={busy} onClick={() => setKhongDuyet(x)}>Không duyệt</button>
              <span className="grow" />
              <button className="btn btn-primary" disabled={busy} onClick={() => xuLy(() => goiMonApi.duyetBoVe(x.id), `Đã đóng bàn ${x.ban}, khách bỏ về không trả tiền.`)}><Icon name="check" />Duyệt, đóng bàn</button>
            </div>
          </div>
        ))}
        {khongDuyet && (
          <HopThoai tieuDe={`Không duyệt khách bỏ về bàn ${khongDuyet.ban}`} moTa="Order vẫn mở để tính tiền như bình thường." nut="Không duyệt"
            onOk={async (_, ly) => { await goiMonApi.tuChoiBoVe(khongDuyet.id, ly); bv.reload(); }} onDong={() => setKhongDuyet(null)} />
        )}
        {data && !ds.length && <div className="card"><div className="card-b"><p className="muted">Không có đề nghị hủy món nào chờ duyệt.</p></div></div>}
        {h && (
          <div className="split">
            <div className="list">
              {ds.map((x) => (
                <div className={"li" + (x.id === h.id ? " on" : "")} key={x.id} style={{ cursor: "pointer" }} onClick={() => { setChon(x.id); setLyDo(""); }}>
                  <div className="t1">
                    {x.ban}, {x.mon} × {x.soLuong} <span className={"tag " + (TAG[x.trangThaiDong] || "s-neutral")}>{x.trangThaiDong}</span>
                  </div>
                  <div className="t2">{x.nguoiDeNghi ? x.nguoiDeNghi.hoTen : ""}, {gio(x.thoiDiem)}, {x.lyDo}</div>
                </div>
              ))}
            </div>
            <div className="card">
              <div className="card-h">
                <div>
                  <h2>{h.ban}, {h.mon} × {h.soLuong}</h2>
                  <div className="muted sm">Order {h.soOrder}</div>
                </div>
                <span className={"tag " + (TAG[h.trangThaiDong] || "s-neutral")}>{h.trangThaiDong}</span>
              </div>
              <div className="card-b">
                <dl className="kv">
                  <dt>Người đề nghị</dt>
                  <dd>{h.nguoiDeNghi ? h.nguoiDeNghi.hoTen : "—"}, {gio(h.thoiDiem)}</dd>
                  <dt>Lý do</dt>
                  <dd>{h.lyDo}</dd>
                  {h.cachXuLy && <><dt>Khách trả món</dt><dd>{h.cachXuLy === "Làm lại" ? "Làm lại phần mới, giá như cũ" : "Bỏ khỏi hóa đơn"}</dd></>}
                  <dt>Giá bán</dt>
                  <dd>{tien(h.giaTriUocTinh)}, không tính vào hóa đơn nếu duyệt</dd>
                </dl>
                <p className="hint mt-4">
                  Khi duyệt, lượng nguyên liệu đang giữ theo định mức chuyển thành xuất hao hụt. Khoản này hiện trên báo cáo
                  kiểm soát thất thoát theo người đề nghị và người duyệt.
                </p>
                <div className="field mt-4">
                  <label htmlFor="tc">Lý do từ chối <span className="opt">(bắt buộc khi từ chối)</span></label>
                  <textarea id="tc" className="textarea" value={lyDo} onChange={(e) => setLyDo(e.target.value)} placeholder="Ví dụ: món còn nguyên, giữ lại tính tiền" />
                </div>
              </div>
              <div className="card-f">
                <button className="btn btn-danger-o" disabled={busy || !lyDo.trim()} onClick={() => xuLy(() => goiMonApi.tuChoiHuy(h.id, lyDo.trim()), `Đã từ chối hủy ${h.mon} bàn ${h.ban}.`)}>Từ chối</button>
                <span className="grow" />
                <button className="btn btn-primary" disabled={busy} onClick={() => xuLy(() => goiMonApi.duyetHuy(h.id), `Đã duyệt hủy ${h.mon} bàn ${h.ban}.`)}>
                  <Icon name="check" />
                  Duyệt hủy món
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </>
  );
}
