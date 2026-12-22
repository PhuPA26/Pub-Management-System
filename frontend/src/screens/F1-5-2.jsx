import { useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { hoaDonApi, khachCuaHoaDon } from "../api/services";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Icon } from "../shell";
import { ThongBao, useThaoTac } from "../shell/HopThoai";
import { so, tien } from "../shell/tien";

/* /man-hinh/F1-5-2?order=<id>. Chia lại toàn bộ phần chưa thanh toán, lấy từ các hóa đơn tạm hiện có. */
export const meta = { screen: "F1.5.2", time: "21:48", api: true };

export default function ScreenF1_5_2() {
  const navigate = useNavigate();
  const [qs] = useSearchParams();
  const orderId = Number(qs.get("order"));
  const ve = screenPath("F1.5.1") + (orderId ? "?order=" + orderId : "");
  const { data, error, reload } = useApi(async () => {
    const b = (await hoaDonApi.banCho()).find((x) => x.orderId === orderId);
    if (!b || !b.hoaDonTam.length) return { ban: b, hd: [] };
    return { ban: b, hd: await Promise.all(b.hoaDonTam.map((t) => hoaDonApi.xem(t.id))) };
  }, [orderId]);
  const { busy, tb, chay } = useThaoTac();
  const [soHd, setSoHd] = useState(2);
  /* chia[dongOrderId] = số lượng ở hóa đơn 2, 3…; phần còn lại thuộc hóa đơn 1 nên tổng luôn khớp (QT-HD-10) */
  const [chia, setChia] = useState({});

  const dong = {};
  (data ? data.hd : []).flatMap((h) => h.dong).forEach((d) => {
    const x = (dong[d.dongOrderId] = dong[d.dongOrderId] || { id: d.dongOrderId, ten: d.ten, donGia: d.donGia, sl: 0 });
    x.sl += d.soLuong;
  });
  const ds = Object.values(dong);
  const cot = (d) => { const c = chia[d.id] || []; const sau = Array.from({ length: soHd - 1 }, (_, i) => c[i] || 0); return [d.sl - sau.reduce((s, n) => s + n, 0), ...sau]; };
  const doi = (d, i, them) => {
    const c = cot(d);
    if (them > 0 ? c[0] < 1 : c[i] < 1) return;
    setChia((m) => ({ ...m, [d.id]: c.slice(1).map((n, k) => (k === i - 1 ? n + them : n)) }));
  };
  const tong = Array.from({ length: soHd }, (_, i) => ds.reduce((s, d) => s + cot(d)[i] * d.donGia, 0));
  const du = ds.length > 0 && tong.every((t) => t > 0);
  const khach = data ? data.hd.find((h) => h.khach) : null;

  const tach = async () => {
    const t = tong.map((_, i) => ds.filter((d) => cot(d)[i] > 0).map((d) => ({ dongOrderId: d.id, soLuong: cot(d)[i] })));
    const voucherId = khach && khach.voucher ? { voucherId: khach.voucher.id } : {};
    if (await chay(() => hoaDonApi.lap(orderId, { ...khachCuaHoaDon(khach), ...voucherId, tach: t }))) navigate(ve);
  };

  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">Hóa đơn {data && data.ban ? data.ban.ban : ""} › <b>Tách hóa đơn</b></div>
          <h1 className="mt-2">Tách hóa đơn {data && data.ban ? "bàn " + data.ban.ban : ""}</h1>
          <p className="ctx">Món chưa chia nằm ở hóa đơn 1; bấm + ở hóa đơn khác để chuyển sang. Khách muốn trả chung nhiều bàn thì gộp bàn ở sơ đồ bàn trước khi lập hóa đơn.</p>
        </div>
        <div className="acts">
          {soHd > 2 && <button className="btn btn-text btn-sm" onClick={() => setSoHd((n) => n - 1)}>Bớt hóa đơn</button>}
          <button className="btn btn-secondary btn-sm" onClick={() => setSoHd((n) => Math.min(6, n + 1))}>
            <Icon name="plus" />
            Thêm hóa đơn
          </button>
        </div>
      </header>
      <div className="content stack-lg">
        {error && <ThongBao tb={{ ok: false, text: error.message }} onThuLai={reload} />}
        <ThongBao tb={tb} />
        {data && !ds.length && (
          <div className="banner b-warning">
            <Icon name="info" />
            <div className="grow">{orderId ? "Chưa có hóa đơn tạm để tách. Lập hóa đơn tạm ở màn Hóa đơn bàn trước." : "Chọn bàn ở màn Hóa đơn bàn rồi bấm Tách hóa đơn."}</div>
            <Link className="btn btn-secondary btn-sm" to={ve}>Về hóa đơn bàn</Link>
          </div>
        )}
        {ds.length > 0 && (
          <>
            <div className="tbl-wrap">
              <table className="tbl">
                <thead>
                  <tr>
                    <th>Món</th>
                    <th className="num">SL tính tiền</th>
                    <th className="num">Thành tiền</th>
                    {tong.map((_, i) => <th className="num" key={i}>Hóa đơn {i + 1}</th>)}
                  </tr>
                </thead>
                <tbody>
                  {ds.map((d) => (
                    <tr key={d.id}>
                      <td className="b">{d.ten}</td>
                      <td className="num">{d.sl}</td>
                      <td className="num">{so(d.sl * d.donGia)}</td>
                      {cot(d).map((n, i) => (
                        <td className="num" key={i}>
                          {i === 0 ? <b>{n}</b> : (
                            <span className="stepper sm">
                              <button type="button" aria-label={`Bớt ${d.ten} ở hóa đơn ${i + 1}`} onClick={() => doi(d, i, -1)}>−</button>
                              <b>{n}</b>
                              <button type="button" aria-label={`Thêm ${d.ten} vào hóa đơn ${i + 1}`} onClick={() => doi(d, i, 1)}>+</button>
                            </span>
                          )}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="grid g2">
              {tong.map((t, i) => (
                <div className="card" key={i}>
                  <div className="card-h"><h3>Hóa đơn {i + 1}</h3></div>
                  <div className="card-b totals">
                    <div className="ln sum"><span>Tiền món</span><span>{tien(t)}</span></div>
                  </div>
                </div>
              ))}
            </div>
            <p className="hint">
              Ưu đãi, phụ thu tính lại cho từng hóa đơn khi bấm Tách; điều kiện chương trình vẫn xét trên cả order. Khách đã gắn, phí decor và trừ cọc vào hóa đơn 1; khách của các hóa đơn khác gắn ở màn Hóa đơn bàn sau khi tách.
              Order chỉ đóng khi mọi hóa đơn đã thanh toán.
            </p>
            <div className="row" style={{ justifyContent: "flex-end" }}>
              <Link className="btn btn-text" to={ve}>Hủy tách</Link>
              <button className="btn btn-primary" disabled={busy || !du} title={du ? undefined : "Mỗi hóa đơn cần ít nhất một món"} onClick={tach}>
                <Icon name="split" />
                Tách thành {soHd} hóa đơn
              </button>
            </div>
          </>
        )}
      </div>
    </>
  );
}
