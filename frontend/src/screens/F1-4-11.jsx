import { useState } from "react";
import { Link } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Bang, Chips, CtxLine, Icon, Nut, Tag, Tai, Tim, Trang, useCham, useLam, useScreen } from "../shell";
import { ngay, sl } from "../shell/tien";

export const meta = { screen: "F1.4.11", api: true };

export default function ScreenF1_4_11() {
  const { role } = useScreen();
  const [loc, setLoc] = useState("");
  const [tim, setTim] = useState("");
  const tk = useCham(tim);
  const th = { tuKhoa: tk.trim(), ...(loc.includes("-") ? { canhBao: loc } : { loai: loc }) };
  const q = useApi(() => http.get("/kho/ton-kho", { ...th, soDong: 200 }), [loc, tk], 30);
  const { lam, busy, tb } = useLam();
  const dem = (q.data && q.data.demTheo) || {};
  const deNghi = (ids) => screenPath("F1.4.3") + "?nl=" + ids.join(",");
  return (
    <Trang tieuDe="Tồn kho hiện tại" tb={tb} ctx={<CtxLine extra="Tồn khả dụng = tồn sổ sách − lượng đang giữ cho order chưa thanh toán" />} acts={<Nut icon="file-spreadsheet" disabled={busy} onClick={() => lam(() => http.taiFile("/kho/ton-kho", { ...th, dinhDang: "xlsx" }))}>Xuất Excel</Nut>}
      toolbar={<><Tim gt={tim} onDoi={setTim} goiY="Tìm nguyên liệu" /><Chips gt={loc} onDoi={setLoc} ds={[["", "Tất cả"], ["duoi-toi-thieu", "Dưới tối thiểu", dem["Dưới tối thiểu"]], ["can-han", "Cận hạn", dem["Cận hạn"]], ["Tươi trong ngày", "Hàng tươi"], ["Có hạn sử dụng", "Có hạn sử dụng"], ["Vật tư", "Vật tư"]]} /></>}>
      <Tai q={q}>{(d) => {
        const duoi = d.duLieu.filter((x) => x.canhBao.includes("Dưới tối thiểu"));
        return (
          <>
            {d.thieuChoTiec.map((x, i) => <div className="banner b-warning" key={i}><Icon name="party-popper" /><div className="grow"><b>Thiếu vật tư cho tiệc đã xác nhận:</b> {x.phong} ngày {ngay(x.ngayTiec)} cần {sl(x.can)} {x.ten}, tồn khả dụng {sl(x.tonKhaDung)}, thiếu {sl(x.thieu)}.</div>{role === "kho" && <Link className="btn btn-secondary btn-sm" to={deNghi([x.nguyenLieuId])}>Lập đề nghị nhập</Link>}</div>)}
            {role === "kho" && duoi.length > 0 && <div className="banner b-info"><Icon name="package-search" /><div className="grow">{duoi.length} mặt hàng dưới mức tối thiểu.</div><Link className="btn btn-secondary btn-sm" to={deNghi(duoi.map((x) => x.nguyenLieuId))}>Lập đề nghị nhập</Link></div>}
            <Bang khoa="nguyenLieuId" ds={d.duLieu} trong="Không có mặt hàng nào." lop={(x) => (x.canhBao.length ? "warn" : "")} cot={[
              { t: "Nguyên liệu", b: 1, r: (x) => x.ten }, { t: "Lô · hạn dùng · tồn", sm: 1, r: (x) => (x.lo.length ? x.lo.map((l) => <div key={l.maLo}>{l.maLo} · {ngay(l.hanSuDung)} · {sl(l.tonLo)}</div>) : <span className="muted">{x.loai === "Vật tư" ? "Vật tư" : "Hàng tươi"}</span>) },
              { t: "Tồn sổ sách", num: 1, r: (x) => `${sl(x.tonSoSach)} ${x.dvtKho}` }, { t: "Đang giữ", num: 1, r: (x) => sl(x.dangGiu) }, { t: "Tồn khả dụng", num: 1, b: 1, r: (x) => `${sl(x.tonKhaDung)} ${x.dvtKho}` }, { t: "Tối thiểu", num: 1, r: (x) => (x.loai === "Tươi trong ngày" || x.tonToiThieu == null ? "—" : sl(x.tonToiThieu)) },
              { t: "Cảnh báo", r: (x) => x.canhBao.map((c) => <Tag key={c} mau={/hết hạn|Thiếu/.test(c) ? "s-danger" : "s-warning"}>{c}</Tag>) },
            ]} />
          </>
        );
      }}</Tai>
    </Trang>
  );
}
