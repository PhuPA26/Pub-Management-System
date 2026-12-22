import { useState } from "react";
import { useLocation } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chips, Chu, Dai, Nut, Seg, SoLuong, Tag, Tai, The, Trang, Truong, useLam, useNgayKd } from "../shell";
import { gio, gioPhut, ngay } from "../shell/tien";

export const meta = { screen: "F1.6.7", api: true };
const oGio = (t) => (t ? t.slice(0, 16).replace(" ", "T") : "");
const maGio = (t) => (t ? t.replace("T", " ") + ":00" : null);

const hopLoc = (x, k) => !k || (k === "can" ? x.canXuLy.length > 0 : x.canXuLy.some((c) => (k === "quen" ? c.startsWith("Thiếu") : c.startsWith("Làm thêm"))));

export default function ScreenF1_6_7() {
  const homNay = useNgayKd();
  const { hash } = useLocation();
  const [chonNgay, setNgay] = useState(/^#\d{4}-\d{2}-\d{2}$/.test(hash) ? hash.slice(1) : "");      /* mở từ bảng công */
  const kd = chonNgay || homNay;
  const [loc, setLoc] = useState("can");
  const [chon, setChon] = useState(null);
  const q = useApi(() => (kd ? http.get("/nhan-vien/cham-cong", { ngayKd: kd }) : null), [kd]);
  const { lam, busy, tb } = useLam(q.reload);
  const dem = (k) => q.data.duLieu.filter((x) => hopLoc(x, k)).length;
  return (
    <Trang tieuDe="Bổ sung chấm công và xác nhận làm thêm" tb={tb} ctx="Mọi sửa đổi ghi lý do và người sửa; giờ máy ghi lúc chấm được giữ nguyên"
      toolbar={<><Chu type="date" aria-label="Ngày kinh doanh" style={{ width: 170 }} gt={kd} onDoi={(v) => { setNgay(v); setChon(null); }} />{q.data && <Chips gt={loc} onDoi={setLoc} ds={[["can", "Cần xử lý", q.data.demTheo["Cần xử lý"]], ["quen", "Quên chấm công", dem("quen")], ["them", "Chờ xác nhận làm thêm", dem("them")], ["", "Tất cả", q.data.demTheo["Tất cả"]]]} />}</>}>
      <Tai q={q}>{(d) => {
        const ds = d.duLieu.filter((x) => hopLoc(x, loc));
        const x = d.duLieu.find((y) => y.phanCaId === chon) || ds[0];
        return (
          <div className="split-r">
            <Bang khoa="phanCaId" chon={x && x.phanCaId} onChon={(y) => setChon(y.phanCaId)} ds={ds} trong="Không có dòng nào cần xử lý." lop={(y) => (y.canXuLy.length ? "warn" : "")} cot={[
              { t: "Nhân viên", b: 1, r: (y) => y.nhanVien.hoTen }, { t: "Ca", r: (y) => y.ca }, { t: "Vào", r: (y) => gio(y.gioVao) || <span className="danger-t b">—</span> }, { t: "Ra", r: (y) => gio(y.gioRa) || "—" }, { t: "Giờ công tính", r: (y) => gioPhut(y.gioCongPhut) || <span className="muted">Chưa tính</span> },
              { t: "Cần xử lý", r: (y) => <>{y.canXuLy.map((c) => <Tag key={c} mau={/Thiếu/.test(c) ? "s-danger" : "s-warning"}>{c}</Tag>)}{!y.canXuLy.length && <span className="sm muted">{y.lamThemDaXacNhan && y.lamThemPhut ? `Làm thêm ${y.lamThemDuocTinhPhut} phút` : y.laBoSung ? "Đã bổ sung" : "—"}</span>}</> },
            ]} />
            {x ? <Sua key={x.phanCaId + (x.gioVao || "") + (x.gioRa || "") + x.lamThemDaXacNhan} x={x} lam={lam} busy={busy} /> : <div className="card"><div className="card-b muted">Không có dòng nào.</div></div>}
          </div>
        );
      }}</Tai>
    </Trang>
  );
}

function Sua({ x, lam, busy }) {
  const thieuVao = !x.gioVao, thieuRa = x.canXuLy.includes("Thiếu giờ ra");
  const [vao, setVao] = useState(oGio(x.gioVao || x.gioBatDauCa));
  const [ra, setRa] = useState(oGio(x.gioRa || (thieuRa ? x.gioKetThucCa : "")));
  const [lyDo, setLyDo] = useState("");
  const [tinh, setTinh] = useState(x.lamThemDaXacNhan);
  const [phut, setPhut] = useState(x.lamThemDaXacNhan ? x.lamThemDuocTinhPhut : x.lamThemPhut);
  const [ghi, setGhi] = useState(x.ghiChu || "");
  const gui = { ...(maGio(vao) && maGio(vao) !== (x.gioVao && x.gioVao.slice(0, 16) + ":00") ? { gioVao: maGio(vao) } : {}), ...(ra && maGio(ra) !== (x.gioRa && x.gioRa.slice(0, 16) + ":00") ? { gioRa: maGio(ra) } : {}) };
  return (
    <div className="stack-lg">
      <The tieuDe={`Bổ sung giờ chấm, ${x.nhanVien.hoTen}`} phu={`Ca ${x.ca} ${ngay(x.ngay)}, ${gio(x.gioBatDauCa)}–${gio(x.gioKetThucCa)}`} lop="card-b stack" chan={<Nut loai="primary" disabled={busy || !lyDo.trim() || !Object.keys(gui).length} onClick={() => lam(() => http.post(`/nhan-vien/cham-cong/${x.phanCaId}/bo-sung`, { ...gui, lyDo: lyDo.trim() }), "Đã lưu bổ sung")}>Lưu bổ sung</Nut>}>
        <Truong nhan="Giờ vào" bb={thieuVao}><Chu type="datetime-local" gt={vao} onDoi={setVao} /></Truong>
        <Truong nhan="Giờ ra" bb={thieuRa}><Chu type="datetime-local" gt={ra} onDoi={setRa} /></Truong>
        <Truong nhan="Lý do" bb><Dai gt={lyDo} onDoi={setLyDo} placeholder="Ví dụ: có mặt từ đầu ca, quên chấm" /></Truong>
        {x.lyDoBoSung && <p className="hint">Lần bổ sung trước: {x.lyDoBoSung}</p>}
      </The>
      {x.lamThemPhut > 0 && <The tieuDe="Làm thêm" lop="card-b stack" chan={<Nut disabled={busy || (tinh && !(phut > 0))} onClick={() => lam(() => http.post(`/nhan-vien/cham-cong/${x.phanCaId}/lam-them`, { xacNhan: tinh, ...(tinh ? { soPhut: Math.round(phut) } : {}), ghiChu: ghi.trim() || null }), "Đã lưu quyết định")}>Lưu quyết định</Nut>}>
        <p className="sm">Chấm ra {gio(x.gioRa)}, sau giờ kết thúc ca {x.lamThemPhut} phút.</p>
        <Seg gt={tinh} onDoi={setTinh} ds={[[false, "Không tính làm thêm"], [true, "Xác nhận làm thêm"]]} />
        {tinh && <Truong nhan="Số phút được tính" goi={`Tối đa ${x.lamThemPhut} phút`}><SoLuong gt={phut} onDoi={setPhut} /></Truong>}
        <Truong nhan="Ghi chú"><Chu gt={ghi} onDoi={setGhi} placeholder="Ví dụ: ở lại dọn bàn theo yêu cầu" /></Truong>
      </The>}
    </div>
  );
}
