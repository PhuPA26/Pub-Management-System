import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Chon, DanhSach, Kv, Nut, SoLuong, Tag, Tai, The, Tien, Trang, Truong, XacNhan, useForm, useLam } from "../shell";
import { ngayGio, tien } from "../shell/tien";

export const meta = { screen: "F1.1.6", api: true };

export default function ScreenF1_1_6() {
  const [chon, setChon] = useState(null);
  const q = useApi(() => http.get("/decor/phu-kien-cho-duyet"), [], 30);
  const nl = useApi(() => http.get("/kho/nguyen-lieu", { soDong: 200 }), []);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Duyệt phụ kiện decor ngoài bảng giá" tb={tb} ctx={q.data ? `${q.data.length} dòng chờ duyệt · yêu cầu decor chỉ xác nhận được khi không còn dòng chờ` : ""}>
      <Tai q={q}>{(ds) => {
        const x = ds.find((p) => p.id === chon) || ds[0];
        if (!x) return <div className="card"><div className="card-b muted">Không có phụ kiện nào chờ duyệt.</div></div>;
        return (
          <div className="split">
            <DanhSach chon={x.id} onChon={setChon} ds={ds.map((p) => ({ k: p.id, t1: p.ten, t2: `${p.yeuCauDecor.soPhieu} · ${p.datBan.tenKhach} · ${ngayGio(p.datBan.gioHen)} · ${p.soLuong} cái`, tag: <Tag>Chờ duyệt</Tag> }))} />
            <Duyet key={x.id} x={x} nl={(nl.data ? nl.data.duLieu : []).filter((n) => n.loai === "Vật tư")} lam={lam} busy={busy} />
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function Duyet({ x, nl, lam, busy }) {
  const [f, dat] = useForm({ gia: null, nguyenLieuId: null, soLuongVatTu: 1 });
  const [tuChoi, setTuChoi] = useState(false);
  const u = `/decor/phu-kien-cho-duyet/${x.id}`;
  return (
    <The tieuDe={x.ten} tag={<Tag>Chờ duyệt</Tag>} chan={<>
      <Nut loai="danger-o" onClick={() => setTuChoi(true)}>Từ chối</Nut><span className="grow" />
      <Nut loai="primary" icon="check" disabled={busy || f.gia == null} onClick={() => lam(() => http.post(u + "/duyet", { gia: f.gia, nguyenLieuId: f.nguyenLieuId, soLuongVatTu: f.nguyenLieuId ? f.soLuongVatTu : null }), `Đã duyệt ${x.ten} giá ${tien(f.gia)}`)}>Duyệt giá{f.gia != null ? " " + tien(f.gia) : ""}</Nut>
    </>}>
      <Kv ds={[["Yêu cầu decor", x.yeuCauDecor.soPhieu], ["Đặt phòng", `${x.datBan.soPhieu} · ${x.datBan.tenKhach}`], ["Giờ khách đến", ngayGio(x.datBan.gioHen)], ["Số lượng", x.soLuong]]} />
      <div className="form-grid mt-6">
        <Truong nhan="Đơn giá duyệt" bb c={4}><Tien gt={f.gia} onDoi={dat("gia")} /></Truong>
        <Truong nhan="Thành tiền" c={3}><div className="b" style={{ paddingTop: 10 }}>{tien((f.gia || 0) * x.soLuong)}</div></Truong>
        <Truong nhan="Vật tư kho tương ứng" c={5} goi="Không bắt buộc"><Chon gt={f.nguyenLieuId} onDoi={dat("nguyenLieuId")} trong="Không xuất kho" ds={nl.map((n) => [n.id, `${n.ten} (${n.dvtKho})`])} /></Truong>
        {f.nguyenLieuId && <Truong nhan="Lượng xuất cho 1 phụ kiện" bb c={4}><SoLuong gt={f.soLuongVatTu} onDoi={dat("soLuongVatTu")} /></Truong>}
      </div>
      <p className="hint mt-2">Sau khi duyệt, phí decor và tiền cọc của {x.yeuCauDecor.soPhieu} được tính lại.</p>
      {tuChoi && <XacNhan tieuDe={"Từ chối " + x.ten} lyDo nut="Từ chối" nguyHiem busy={busy} onDong={() => setTuChoi(false)} onOk={(lyDo) => lam(() => http.post(u + "/tu-choi", { lyDo }), "Đã từ chối " + x.ten)} />}
    </The>
  );
}
