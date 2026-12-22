import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Chu, CtxLine, Kv, Nhac, Nut, Tag, Tai, The, Trang, XacNhan, useLam } from "../shell";
import { AnhPhong } from "../shell/anh";
import { congNgay, gio, ngay, sl } from "../shell/tien";

export const meta = { screen: "F1.1.7", api: true };
const tinhTrang = (v) => (v.thoiDiemHoanTat ? "Hoàn tất" : v.baoDo ? "Quá hạn" : v.thoiDiemBaoXong ? "Chờ xác nhận" : v.thoiDiemBatDau ? "Đang làm" : v.phanCong.length ? "Đã giao" : "Chờ phân công");

export default function ScreenF1_1_7() {
  const [chonNgay, setNgay] = useState("");
  const [chon, setChon] = useState(null);
  const q = useApi(async () => {
    const n = chonNgay || (await http.get("/he-thong/dong-ho")).bayGio.slice(0, 10);
    const [viec, pv] = await Promise.all([http.get("/decor/lich", { ngay: n }), http.get("/decor/phuc-vu", { ngay: n })]);
    return { n, viec, pv };
  }, [chonNgay], 20);
  const { lam, busy, tb } = useLam(q.reload);
  const n = q.data && q.data.n;
  return (
    <Trang tieuDe="Lịch decor và giao việc decor" tb={tb} ctx={<CtxLine extra={q.data && `${q.data.viec.length} việc decor ngày ${ngay(n)}`} />}
      acts={n && <><Nut loai="text" onClick={() => setNgay(congNgay(n, -1))}>‹</Nut><Chu type="date" aria-label="Ngày" gt={n} onDoi={setNgay} style={{ width: 160 }} /><Nut loai="text" onClick={() => setNgay(congNgay(n, 1))}>›</Nut></>}>
      <Tai q={q}>{({ viec, pv }) => {
        const v = viec.find((x) => x.id === chon) || viec[0];
        if (!v) return <div className="card"><div className="card-b muted">Không có việc decor nào trong ngày này. Yêu cầu decor đã thu cọc thì hiện ở đây.</div></div>;
        return (
          <>
            {viec.filter((x) => x.baoDo).map((x) => <Nhac key={x.id} loai="danger" icon="alarm-clock"><b>{x.ban} chưa hoàn tất dù đã qua mốc {gio(x.gioPhaiXong)}</b> (khách đến {gio(x.gioHen)}). Điều thêm người hoặc báo khách.</Nhac>)}
            <div className="split-r">
              <div className="stack">{viec.map((x) => (
                <div key={x.id} className={"card click" + (x.id === v.id ? " sel" : "")} style={{ cursor: "pointer" }} onClick={() => setChon(x.id)}>
                  <div className="card-b">
                    <div className="row between"><h3>{x.ban}, {x.yeuCauDecor.goi}, {x.tenKhach}</h3><Tag>{tinhTrang(x)}</Tag></div>
                    <p className="sm mt-2">Chuẩn bị từ {gio(x.gioBatDauChuanBi)}, xong trước <b>{gio(x.gioPhaiXong)}</b>, khách đến {gio(x.gioHen)}</p>
                    <p className="sm muted">{x.phanCong.map((p) => p.hoTen + (p.coCa === false ? " (không có ca)" : "")).join(", ") || "Chưa giao ai"}, {x.tienDo.xong}/{x.tienDo.tong} hạng mục, {x.anh.length} ảnh</p>
                    <div className="progress mt-2"><i style={{ width: (x.tienDo.tong ? (100 * x.tienDo.xong) / x.tienDo.tong : 0) + "%" }} /></div>
                  </div>
                </div>
              ))}</div>
              <Viec key={v.id} v={v} pv={pv} lam={lam} busy={busy} />
            </div>
          </>
        );
      }}</Tai>
    </Trang>
  );
}

function Viec({ v, pv, lam, busy }) {
  const [giao, setGiao] = useState(v.phanCong.map((p) => p.id));
  const [tra, setTra] = useState(false);
  const doi = giao.slice().sort().join() !== v.phanCong.map((p) => p.id).sort().join();
  const xong = !!v.thoiDiemHoanTat;
  const matCa = v.phanCong.filter((p) => p.coCa === false);
  const chonDuoc = [...pv, ...v.phanCong.filter((p) => !pv.some((x) => x.id === p.id))]; /* người đã giao nhưng hết ca vẫn phải bỏ ra được */
  return (
    <The tieuDe={"Việc decor " + v.ban} phu={`${v.yeuCauDecor.soPhieu}, phải xong ${gio(v.gioPhaiXong)}`} tag={<Tag>{tinhTrang(v)}</Tag>}
      chan={!xong && v.thoiDiemBaoXong ? <><Nut loai="danger-o" onClick={() => setTra(true)}>Trả lại</Nut><span className="grow" /><Nut loai="primary" icon="badge-check" disabled={busy} onClick={() => lam(() => http.post(`/decor/viec/${v.id}/hoan-tat`), `Đã xác nhận ${v.ban} hoàn tất`)}>Xác nhận Hoàn tất</Nut></> : null}>
      <Kv ds={[["Dịp", v.yeuCauDecor.dip], ["Màu chủ đạo", v.yeuCauDecor.mauChuDao], ["Chữ", v.yeuCauDecor.chuTheHien], ["Phiếu xuất vật tư", v.phieuXuat && `${v.phieuXuat.soPhieu}, ${v.phieuXuat.trangThai}`]]} />
      {v.thieuVatTu.length > 0 && <div className="mt-3"><Nhac loai="warning" icon="package">Kho đang thiếu vật tư: {v.thieuVatTu.map((x) => `${x.ten} thiếu ${sl(x.thieu)} ${x.dvt}`).join(", ")}. Thủ kho đã được báo.</Nhac></div>}
      <h4 className="mt-4">Giao cho</h4>
      {!xong && matCa.length > 0 && <div className="mt-2"><Nhac loai="warning" icon="alert-triangle">{matCa.map((p) => p.hoTen).join(", ")} không còn ca ngày này, giao lại cho người khác.</Nhac></div>}
      <div className="row wrap mt-2">{chonDuoc.map((p) => <button type="button" key={p.id} disabled={xong} className={"chip" + (giao.includes(p.id) ? " on" : "")} onClick={() => setGiao((g) => (g.includes(p.id) ? g.filter((x) => x !== p.id) : [...g, p.id]))}>{p.hoTen}</button>)}</div>
      {!xong && doi && <Nut nho loai="primary" disabled={busy || !giao.length} style={{ marginTop: 12 }} onClick={() => lam(() => http.put(`/decor/viec/${v.id}/phan-cong`, { nhanVienIds: giao }), "Đã giao việc, người được giao nhận thông báo")}>Giao việc</Nut>}
      <h4 className="mt-4">Đối chiếu hạng mục</h4>
      <div className="checklist">{v.hangMuc.map((h) => <div className="ci" key={h.id}><span className={"check" + (h.daXong ? " on" : "")} /><span className="grow">{h.noiDung}</span><span className="muted cap">{h.gioXong ? gio(h.gioXong) : ""}</span></div>)}</div>
      <h4 className="mt-4">Ảnh phòng</h4>
      <AnhPhong ds={v.anh} />
      {v.traLai && !v.thoiDiemBaoXong && <p className="errmsg mt-3">Đã trả lại {gio(v.traLai.thoiDiem)}: {v.traLai.lyDo}</p>}
      {tra && <XacNhan tieuDe={"Trả lại việc decor " + v.ban} moTa="Người được giao nhận lý do và làm tiếp." lyDo nut="Trả lại" busy={busy} onDong={() => setTra(false)} onOk={(lyDo) => lam(() => http.post(`/decor/viec/${v.id}/tra-lai`, { lyDo }), "Đã trả lại để làm tiếp")} />}
    </The>
  );
}
