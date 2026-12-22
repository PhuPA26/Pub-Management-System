import { useRef, useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bao, Icon, Kv, Nhac, Nut, Tag, Tai, phutToi, useLam, useScreen } from "../shell";
import { AnhPhong } from "../shell/anh";
import { gio, ngayGio } from "../shell/tien";

export const meta = { screen: "F1.1.8", api: true };

export default function ScreenF1_1_8() {
  const { who } = useScreen();
  const [chon, setChon] = useState(null);
  const tep = useRef(null);
  const q = useApi(() => http.get("/decor/viec-cua-toi"), [who], 20);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <div className="tab-body">
      <div className="row between"><h1>Việc decor của tôi</h1><span className="muted sm">{who}</span></div>
      <div className="mt-4"><Tai q={q}>{(ds) => {
        const v = ds.find((x) => x.id === chon) || ds[0];
        if (!v) return <div className="card"><div className="card-b muted">Không có việc decor nào được giao cho {who}.</div></div>;
        const u = `/decor/viec/${v.id}`, lamDo = !!v.thoiDiemBatDau && !v.thoiDiemBaoXong;
        const con = phutToi(v.gioPhaiXong);
        return (
          <div className="grid" style={{ gridTemplateColumns: "1fr 1.25fr", alignItems: "start" }}>
            <div className="stack">
              {ds.map((x) => (
                <div key={x.id} className={"card" + (x.id === v.id ? " sel" : "")} style={{ cursor: "pointer" }} onClick={() => setChon(x.id)}>
                  <div className="card-b">
                    <div className="row between"><span style={{ fontSize: 32, fontWeight: 800, color: "var(--brand-700)" }}>{x.ban}</span><Tag>{x.thoiDiemBaoXong ? "Chờ xác nhận" : x.thoiDiemBatDau ? "Đang làm" : "Chưa bắt đầu"}</Tag></div>
                    <p className="b mt-2">Gói {x.yeuCauDecor.goi}, {x.soKhach} khách</p>
                    {x.id === v.id ? <div className="mt-3"><Kv ds={[["Khách đến", ngayGio(x.gioHen)], ["Phải xong", `${gio(x.gioPhaiXong)}${con == null ? "" : con <= 0 ? ", đã quá hạn" : con < 600 ? `, còn ${con} phút` : ""}`], ["Bắt đầu chuẩn bị", gio(x.gioBatDauChuanBi)], ["Màu chủ đạo", x.yeuCauDecor.mauChuDao], ["Chữ", x.yeuCauDecor.chuTheHien], ["Làm cùng", x.phanCong.filter((p) => p.hoTen !== who).map((p) => p.hoTen).join(", ")]]} /></div> : <p className="sm muted">Phải xong {ngayGio(x.gioPhaiXong)}</p>}
                  </div>
                </div>
              ))}
            </div>
            <div className="card"><div className="card-b">
              <div className="row between"><h3>Hạng mục {v.ban}</h3><span className="sm muted">{v.tienDo.xong} / {v.tienDo.tong} xong</span></div>
              <div className="progress mt-2"><i style={{ width: (v.tienDo.tong ? (100 * v.tienDo.xong) / v.tienDo.tong : 0) + "%" }} /></div>
              {v.traLai && <div className="mt-3"><Nhac loai="warning" icon="alert-triangle">Quản lý ca trả lại {gio(v.traLai.thoiDiem)}: {v.traLai.lyDo}</Nhac></div>}
              {!v.thoiDiemBatDau && <button type="button" className="btn btn-primary btn-block btn-lg mt-4" disabled={busy} onClick={() => lam(() => http.post(u + "/bat-dau"), "Đã bắt đầu. Phiếu xuất vật tư chờ quản lý ca xác nhận.")}><Icon name="play" />Bắt đầu làm</button>}
              <div className="checklist mt-2">{v.hangMuc.map((h) => (
                <div className="ci" key={h.id}><span className={"check" + (h.daXong ? " on" : "")} /><span className="grow b">{h.noiDung}</span>
                  {h.daXong ? <><Tag mau="s-success">{gio(h.gioXong)}</Tag>{lamDo && <Nut nho loai="text" disabled={busy} onClick={() => lam(() => http.post(`/decor/hang-muc/${h.id}`, { daXong: false }))}>Bỏ</Nut>}</> : lamDo && <Nut nho disabled={busy} onClick={() => lam(() => http.post(`/decor/hang-muc/${h.id}`, { daXong: true }))}>Đánh dấu xong</Nut>}
                </div>
              ))}</div>
              <h3 className="mt-4">Ảnh phòng</h3>
              <AnhPhong ds={v.anh} />
              {lamDo && <>
                <input ref={tep} type="file" accept="image/jpeg,image/png" capture="environment" hidden onChange={(e) => { const f = e.target.files[0]; e.target.value = ""; if (f) lam(() => http.guiTep(u + "/anh", f), "Đã tải ảnh"); }} />
                <button type="button" className="btn btn-secondary btn-block mt-3" disabled={busy} onClick={() => tep.current.click()}><Icon name="camera" />Chụp hoặc chọn ảnh phòng</button>
                <button type="button" className="btn btn-primary btn-block btn-lg mt-4" disabled={busy || v.tienDo.xong < v.tienDo.tong || !v.anh.length} onClick={() => lam(() => http.post(u + "/bao-xong"), "Đã báo quản lý ca kiểm tra")}><Icon name="send" />Báo quản lý ca kiểm tra</button>
                <p className="hint center mt-2">Bật khi đủ {v.tienDo.tong} hạng mục và có ít nhất 1 ảnh.</p>
              </>}
              {v.thoiDiemBaoXong && <div className="mt-4"><Nhac loai="success" icon="check-circle-2">Đã báo xong {gio(v.thoiDiemBaoXong)}, chờ quản lý ca xác nhận.</Nhac></div>}
            </div></div>
          </div>
        );
      }}</Tai></div>
      <Bao tb={tb} />
    </div>
  );
}
