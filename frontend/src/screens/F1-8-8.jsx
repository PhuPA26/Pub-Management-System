import { useState } from "react";
import { Link } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Bang, Chips, Chon, Chu, Icon, Nhac, Nut, Seg, SoLuong, Tag, Tai, The, Tien, Trang, Truong, useForm, useLam } from "../shell";
import { moTaVoucher, mucGiam } from "../shell/khach";
import { so, tien } from "../shell/tien";

export const meta = { screen: "F1.8.8", api: true };
const NGUON = [["Đợt phát", "Đợt phát"], ["Đổi điểm", "Đổi điểm"], ["Sinh nhật", "Sinh nhật"], ["Lên hạng", "Lên hạng"]];
const GIAI = { "Đợt phát": "Chủ quán phát cho khách lọc theo điều kiện hoặc chọn đích danh, ở màn Đợt phát voucher.", "Đổi điểm": "Khách tự đổi trên trang Ví voucher.", "Sinh nhật": "Hệ thống tự phát đầu tháng sinh của khách.", "Lên hạng": "Gắn vào hạng ở màn Chính sách điểm, hệ thống phát khi khách lên hạng." };

export default function ScreenF1_8_8() {
  const [loc, setLoc] = useState("");
  const [chon, setChon] = useState(null);
  const q = useApi(() => http.get("/mau-voucher"), []);
  const nhom = useApi(() => http.get("/thuc-don/nhom-mon", { soDong: 200 }), []);
  const { lam, busy, tb } = useLam(q.reload);
  return (
    <Trang tieuDe="Mẫu voucher" tb={tb} ctx="Mọi voucher đều phát từ một mẫu ở đây" acts={<><Link className="btn btn-secondary" to={screenPath("F1.8.9")}><Icon name="send" />Phát voucher</Link><Nut loai="primary" icon="plus" onClick={() => setChon("moi")}>Thêm mẫu</Nut></>}
      toolbar={<Chips gt={loc} onDoi={setLoc} ds={[["", "Tất cả", q.data && q.data.length], ...NGUON.map(([k, t]) => [k, t, q.data && q.data.filter((m) => m.nguon === k).length])]} />}>
      <Tai q={q}>{(ds) => {
        const m = ds.find((x) => x.id === chon) || (chon === "moi" ? null : ds[0]);
        return (
          <div className="split-r">
            <Bang chon={m && m.id} onChon={(x) => setChon(x.id)} ds={ds.filter((x) => !loc || x.nguon === loc)} trong="Chưa có mẫu nào." lop={(x) => (x.dangDung ? "" : "off")} cot={[
              { t: "Mã", r: (x) => x.ma }, { t: "Tên", b: 1, r: (x) => x.ten }, { t: "Nguồn phát", r: (x) => x.nguon + (x.soDiemDoi ? `, ${so(x.soDiemDoi)} điểm` : "") }, { t: "Giảm", r: (x) => mucGiam(x) + (x.giamToiDa ? `, tối đa ${so(x.giamToiDa)}` : "") }, { t: "Hóa đơn từ", num: 1, r: (x) => (x.hoaDonToiThieu ? so(x.hoaDonToiThieu) : "—") }, { t: "Hiệu lực", num: 1, r: (x) => x.soNgayHieuLuc + " ngày" }, { t: "Đã phát", num: 1, r: (x) => so(x.daPhat) }, { t: "Trạng thái", r: (x) => <Tag>{x.dangDung ? "Đang dùng" : "Ngừng dùng"}</Tag> },
            ]} />
            <Sua nhom={((nhom.data && nhom.data.duLieu) || []).map((n) => n.ten)} key={m ? m.id + String(m.dangDung) : "moi"} m={m} ma={"MV" + String(ds.length + 1).padStart(2, "0")} lam={lam} busy={busy} onXong={setChon} />
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function Sua({ m, ma, nhom, lam, busy, onXong }) {
  const [f, dat] = useForm(m || { ma, ten: "", loaiGiam: "Số tiền", mucGiam: null, giamToiDa: null, hoaDonToiThieu: null, phamVi: "Tất cả", soNgayHieuLuc: 30, nguon: "Đợt phát", soDiemDoi: null });
  const khoa = !!m && m.daPhat > 0;
  const pt = f.loaiGiam === "%";
  const du = f.ma.trim() && f.ten.trim() && f.mucGiam > 0 && (!pt || f.mucGiam <= 100) && f.soNgayHieuLuc > 0 && (f.nguon !== "Đổi điểm" || f.soDiemDoi > 0);
  const gui = { ...(m ? {} : { ma: f.ma.trim() }), ten: f.ten.trim(), loaiGiam: f.loaiGiam, mucGiam: f.mucGiam, giamToiDa: pt ? f.giamToiDa || null : null, hoaDonToiThieu: f.hoaDonToiThieu || 0, phamVi: f.phamVi, soNgayHieuLuc: Math.round(f.soNgayHieuLuc || 0), nguon: f.nguon, soDiemDoi: f.nguon === "Đổi điểm" ? Math.round(f.soDiemDoi || 0) : null };
  return (
    <The tieuDe={m ? `${m.ma}, ${m.ten}` : "Mẫu voucher mới"} lop="card-b stack" chan={<>{m && <Nut loai="text" disabled={busy} onClick={() => lam(() => http.patch("/mau-voucher/" + m.id, { dangDung: !m.dangDung }), m.dangDung ? "Đã ngừng dùng mẫu" : "Đã dùng lại mẫu")}>{m.dangDung ? "Ngừng dùng" : "Dùng lại"}</Nut>}<span className="grow" /><Nut loai="primary" disabled={busy || !du} onClick={async () => { const r = await lam(() => (m ? http.patch("/mau-voucher/" + m.id, gui) : http.post("/mau-voucher", gui)), "Đã lưu mẫu voucher"); if (r) onXong(r.id); }}>{m ? "Lưu" : "Tạo mẫu"}</Nut></>}>
      <div className="grid" style={{ gridTemplateColumns: "110px 1fr" }}><Truong nhan="Mã" bb><Chu aria-label="Mã mẫu" disabled={!!m} gt={f.ma} onDoi={dat("ma")} /></Truong><Truong nhan="Tên" bb><Chu aria-label="Tên mẫu" placeholder="Ví dụ: Tri ân khách quen" gt={f.ten} onDoi={dat("ten")} /></Truong></div>
      <Truong nhan="Nguồn phát" bb goi={GIAI[f.nguon]}><Chon aria-label="Nguồn phát" gt={f.nguon} disabled={khoa} onDoi={(v) => v && dat("nguon")(v)} ds={NGUON} /></Truong>
      {f.nguon === "Đổi điểm" && <Truong nhan="Số điểm cần đổi" bb><SoLuong aria-label="Số điểm cần đổi" gt={f.soDiemDoi} onDoi={dat("soDiemDoi")} /></Truong>}
      <Truong nhan="Loại giảm" bb><Seg gt={f.loaiGiam} onDoi={(v) => { dat("loaiGiam")(v); dat("mucGiam")(null); }} ds={[["Số tiền", "Số tiền"], ["%", "Theo %"]]} /></Truong>
      <div className="grid g2">
        <Truong nhan="Mức giảm" bb>{pt ? <SoLuong aria-label="Mức giảm" gt={f.mucGiam} onDoi={dat("mucGiam")} /> : <Tien aria-label="Mức giảm" gt={f.mucGiam} onDoi={dat("mucGiam")} />}</Truong>
        {pt && <Truong nhan="Giảm tối đa (đ)"><Tien aria-label="Giảm tối đa" gt={f.giamToiDa} onDoi={dat("giamToiDa")} /></Truong>}
        <Truong nhan="Hóa đơn tối thiểu (đ)"><Tien aria-label="Hóa đơn tối thiểu" gt={f.hoaDonToiThieu} onDoi={dat("hoaDonToiThieu")} /></Truong>
        <Truong nhan="Số ngày hiệu lực" bb goi={f.nguon === "Đợt phát" ? "Đợt phát dùng hạn ghi ở đợt" : undefined}><SoLuong aria-label="Số ngày hiệu lực" gt={f.soNgayHieuLuc} onDoi={dat("soNgayHieuLuc")} /></Truong>
      </div>
      <Truong nhan="Phạm vi"><Chon aria-label="Phạm vi" gt={f.phamVi} onDoi={(v) => v && dat("phamVi")(v)} ds={[["Tất cả", "Mọi món, trừ phí decor"], ["Món ăn", "Chỉ món ăn"], ["Đồ uống", "Chỉ đồ uống"], ...[...new Set([...nhom, f.phamVi])].filter((t) => !["Tất cả", "Món ăn", "Đồ uống"].includes(t)).map((t) => [t, `Chỉ nhóm ${t}`])]} /></Truong>
      {du && <Nhac icon="ticket">Khách thấy: <b>{moTaVoucher(f)}</b>{f.hoaDonToiThieu ? `, hóa đơn từ ${tien(f.hoaDonToiThieu)}` : ""}.</Nhac>}
      <p className="hint">{khoa ? `Đã phát ${so(m.daPhat)} voucher; sửa mẫu chỉ áp cho voucher phát sau. ` : ""}Mỗi hóa đơn áp một ưu đãi: voucher hoặc chương trình giảm giá, lấy mức lợi hơn cho khách.</p>
    </The>
  );
}
