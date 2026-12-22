import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Chu, CtxLine, DanhSach, Kv, Nhac, Nut, Seg, Tag, Tai, The, Trang, Truong, phutToi, useForm, useLam, useScreen } from "../shell";
import { ngayGio, tien } from "../shell/tien";

export const meta = { screen: "F1.5.7", api: true };

export default function ScreenF1_5_7() {
  useScreen(); /* vẽ lại khi đồng hồ máy chủ về và khi sang phút mới, để hạn cọc luôn đúng */
  const [chon, setChon] = useState(null);
  const q = useApi(async () => { const [ds, pt] = await Promise.all([http.get("/coc/cho-thu"), http.get("/phuong-thuc-tt")]); return { ds, pt }; }, [], 20);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Phiếu thu cọc decor" tb={tb} ctx={<CtxLine extra="Tiền cọc chưa tính doanh thu cho tới khi tiệc thanh toán" />}>
      <Tai q={q}>{({ ds, pt }) => {
        const y = ds.find((x) => x.id === chon) || ds[0];
        if (!y) return <div className="card"><div className="card-b muted">Không có yêu cầu decor nào chờ cọc.</div></div>;
        return (
          <div className="split">
            <DanhSach tieuDe="Chờ thu cọc" chon={y.id} onChon={setChon} ds={ds.map((x) => ({ k: x.id, t1: x.datBan.tenKhach, tag: <span>{tien(x.cocConThieu)}</span>, t2: `${x.datBan.soPhieu}, khách đến ${ngayGio(x.datBan.gioHen)}, hạn cọc ${ngayGio(x.hanCoc)}` }))} />
            <Thu key={y.id} y={y} pt={pt} lam={lam} busy={busy} />
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function Thu({ y, pt, lam, busy }) {
  const [f, dat] = useForm({ pt: pt[0] && pt[0].id, ma: "" });
  const p = pt.find((x) => x.id === f.pt) || {};
  const choDuyet = y.phuKien.some((k) => k.trangThaiDuyet === "Chờ duyệt");
  const con = phutToi(y.hanCoc);
  const quaHan = con != null && con < 0;
  const thuBu = y.cocDangGiu > 0;      /* đổi gói sau khi cọc: thu bù phần thiếu, không xét hạn cọc lần đầu */
  return (
    <The tieuDe={`Thu cọc ${y.soPhieu}, gói ${y.goi.ten}`} tag={<Tag>{y.trangThai}</Tag>}
      chan={<><span className="grow" /><Nut loai="primary" icon="check" disabled={busy || choDuyet || ((con == null || quaHan) && !thuBu) || !f.pt || (p.batBuocMaGd && !f.ma.trim())} onClick={() => lam(() => http.post(`/yeu-cau-decor/${y.id}/thu-coc`, { phuongThucTtId: f.pt, maGiaoDich: f.ma.trim() || null }), (r) => `Đã thu cọc ${tien(y.cocConThieu)}, phiếu ${r.phieuThuCoc ? r.phieuThuCoc.soPhieu : ""}`)}>{thuBu ? "Thu bù cọc" : "Thu cọc"} {tien(y.cocConThieu)}</Nut></>}>
      <Kv ds={[["Đặt phòng", `${y.datBan.soPhieu}, ${y.datBan.tenKhach}, ${y.datBan.sdtKhach}`], ["Khách đến", ngayGio(y.datBan.gioHen)], ["Phí decor", tien(y.phiDecor)], ["Tiền cọc", <b key="c">{tien(y.tienCoc)}</b>], ["Đã giữ cọc", thuBu && `${tien(y.cocDangGiu)}, còn thiếu ${tien(y.cocConThieu)}`], ["Hạn cọc", <span key="h" className={quaHan ? "danger-t" : undefined}>{ngayGio(y.hanCoc)}{con == null ? "" : quaHan ? ", đã quá hạn" : `, còn ${Math.floor(con / 60)} giờ ${con % 60} phút`}</span>]]} />
      {choDuyet && <div className="mt-4"><Nhac loai="warning" icon="hourglass">Còn phụ kiện ngoài bảng giá chờ chủ quán duyệt giá nên chưa thu cọc được.</Nhac></div>}
      <div className="form-grid mt-4">
        <Truong nhan="Phương thức" bb c={6}><Seg gt={f.pt} onDoi={dat("pt")} ds={pt.map((x) => [x.id, x.ten])} /></Truong>
        {p.batBuocMaGd && <Truong nhan="Mã giao dịch" bb c={6}><Chu gt={f.ma} onDoi={dat("ma")} /></Truong>}
      </div>
      <p className="hint mt-4">Thu cọc xong thì yêu cầu decor được xác nhận, việc decor hiện trên lịch để quản lý ca giao người. Số cọc cộng vào đúng phương thức khi chốt ca.</p>
    </The>
  );
}
