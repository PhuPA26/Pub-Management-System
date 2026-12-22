import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Chu, DanhSach, Kv, Nhac, Nut, Tag, Tai, The, Trang, Truong, XacNhan, useLam, useScreen } from "../shell";
import { ngay, ngayGio, tien } from "../shell/tien";

export const meta = { screen: "F1.5.8", api: true };

export default function ScreenF1_5_8() {
  const { role } = useScreen();
  const [chon, setChon] = useState(null);
  const q = useApi(() => http.get("/hoan-coc"), [], 20);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Phiếu hoàn cọc decor" tb={tb} ctx="Khách hủy đủ sớm thì hoàn đủ cọc; hủy muộn hoặc không đến thì cọc chuyển doanh thu, không lập phiếu hoàn">
      <Tai q={q}>{(d) => {
        const ds = [...d.canHoan.map((x) => ({ ...x, k: "t" + x.phieuThuCoc.id })), ...d.phieu.map((x) => ({ ...x, k: "h" + x.id }))];
        const x = ds.find((p) => p.k === chon) || ds[0];
        if (!x) return <div className="card"><div className="card-b muted">Không có khoản cọc nào cần hoàn.</div></div>;
        return (
          <div className="split">
            <DanhSach chon={x.k} onChon={setChon} ds={ds.map((p) => ({ k: p.k, t1: p.soPhieu || p.phieuThuCoc.soPhieu, tag: <Tag mau={p.id ? undefined : "s-warning"}>{p.trangThai || "Chưa lập phiếu"}</Tag>, t2: `${p.datBan.tenKhach}, ${p.datBan.ban || ""}, ${tien(p.phieuThuCoc.soTien)}` }))} />
            <Phieu key={x.k + x.trangThai} x={x} role={role} lam={lam} busy={busy} />
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function Phieu({ x, role, lam, busy }) {
  const [ma, setMa] = useState("");
  const [hop, setHop] = useState(null);
  const t = x.phieuThuCoc;
  const canMa = t.phuongThuc.ten !== "Tiền mặt";
  const gui = (viec, xong, body) => () => lam(() => http.post(`/hoan-coc/${x.id}/${viec}`, body), xong);
  const chi = gui("chi", "Đã ghi chi tiền hoàn cọc", { maGiaoDich: ma.trim() || null });
  const tn = role === "thungan";
  const lap = () => lam(() => http.post(`/phieu-thu-coc/${t.id}/hoan-coc`, { phuongThucTtId: t.phuongThuc.id, maGiaoDich: ma.trim() || null }), "Đã gửi phiếu hoàn cọc, chờ quản lý ca duyệt");
  const chan = !x.id ? (tn ? <><span className="grow" /><Nut loai="primary" icon="send" disabled={busy} onClick={lap}>Lập phiếu hoàn {tien(t.soTien)}</Nut></> : <span className="sm muted">Thu ngân lập phiếu hoàn.</span>)
    : x.trangThai === "Từ chối" ? (tn ? <><span className="grow" /><Nut loai="primary" icon="send" disabled={busy} onClick={lap}>Gửi duyệt lại {tien(t.soTien)}</Nut></> : <span className="sm muted">Đã trả về, chờ thu ngân gửi lại.</span>)
    : x.trangThai === "Chờ duyệt" ? (tn ? <span className="sm muted">Đã gửi, chờ quản lý ca duyệt.</span> : <><Nut loai="danger-o" onClick={() => setHop("tu-choi")}>Từ chối</Nut><span className="grow" /><Nut loai="primary" icon="check" disabled={busy} onClick={gui("duyet", "Đã duyệt, thu ngân chi tiền cho khách")}>Duyệt hoàn {tien(x.soTien)}</Nut></>)
      : x.trangThai === "Đã duyệt" ? (tn ? <><span className="grow" /><Nut loai="primary" icon="banknote" disabled={busy || (canMa && !x.maGiaoDich && !ma.trim())} title={canMa && !x.maGiaoDich && !ma.trim() ? "Nhập mã giao dịch hoàn trước" : undefined} onClick={() => setHop("chi")}>Xác nhận đã chi {tien(x.soTien)}</Nut></> : <span className="sm muted">Chờ thu ngân chi tiền.</span>) : null;
  return (
    <The tieuDe={x.soPhieu || "Hoàn cọc " + t.soPhieu} tag={<Tag mau={x.id ? undefined : "s-warning"}>{x.trangThai || "Chưa lập phiếu"}</Tag>} chan={chan}>
      <Kv ds={[["Phiếu thu cọc", `${t.soPhieu}, ${tien(t.soTien)}, ${t.phuongThuc.ten.toLowerCase()}, ${t.trangThai.toLowerCase()}`], ["Đặt phòng", `${x.datBan.soPhieu}, ${x.datBan.ban || ""}, ${ngayGio(x.datBan.gioHen)}`], ["Khách", `${x.datBan.tenKhach}, ${x.datBan.sdtKhach}`], ["Giờ khách hủy", ngayGio(x.datBan.thoiDiemHuy)], ["Lý do hủy", x.datBan.lyDoHuy],
        ["Hoàn bằng", x.phuongThucHoan || t.phuongThuc.ten], ["Hạn hoàn", x.hanHoan && ngay(x.hanHoan)], ["Mã giao dịch", x.maGiaoDich], ["Người lập", x.nguoiLap], ["Người duyệt", x.nguoiDuyet && `${x.nguoiDuyet}, ${ngayGio(x.thoiDiemDuyet)}`], ["Lý do từ chối", x.lyDoTuChoi], ["Đã chi", ngayGio(x.thoiDiemChi)]]} />
      {tn && canMa && (!x.id || x.trangThai === "Từ chối" || (x.trangThai === "Đã duyệt" && !x.maGiaoDich)) && <div className="mt-4"><Truong nhan="Mã giao dịch hoàn" goi={x.trangThai === "Đã duyệt" ? "Bắt buộc khi xác nhận đã chi" : "Có thể để trống nếu chưa chuyển"}><Chu gt={ma} onDoi={setMa} /></Truong></div>}
      <div className="mt-4"><Nhac icon="info">Hoàn đúng phương thức khách đã cọc. Hoàn cọc không giảm doanh thu vì cọc chưa tính doanh thu.</Nhac></div>
      {hop === "tu-choi" && <XacNhan tieuDe="Từ chối hoàn cọc" moTa="Phiếu trả về thu ngân để sửa và gửi lại. Quán vẫn giữ cọc của khách, chưa chuyển doanh thu." lyDo nut="Từ chối" nguyHiem busy={busy} onDong={() => setHop(null)} onOk={(lyDo) => gui("tu-choi", "Đã từ chối hoàn cọc", { lyDo })()} />}
      {hop === "chi" && <XacNhan tieuDe={`Đã chi ${tien(x.soTien)} cho khách`} moTa="Khoản này trừ vào số của ca bạn khi chốt ca." busy={busy} onDong={() => setHop(null)} onOk={chi} />}
    </The>
  );
}
