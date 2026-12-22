import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chips, Chu, Kpi, Nut, Tai, Trang, useLam } from "../shell";
import { ngay, sl, tien } from "../shell/tien";

export const meta = { screen: "F1.4.14", api: true };

export default function ScreenF1_4_14() {
  const [nl, setNl] = useState(null);
  const [tu, setTu] = useState("");
  const [den, setDen] = useState("");
  const ds = useApi(() => http.get("/kho/nguyen-lieu", { loai: "Tươi trong ngày", soDong: 200 }), []);
  const tuoi = ds.data ? ds.data.duLieu : [];
  const id = nl || (tuoi[0] && tuoi[0].id);
  const q = useApi(() => (id ? http.get("/kho/bao-cao-hang-tuoi", { nguyenLieuId: id, tuNgay: tu, denNgay: den }) : null), [id, tu, den]);
  const { lam, busy, tb } = useLam();
  return (
    <Trang tieuDe="Hủy hàng tươi và giờ hết tồn" tb={tb} ctx="Dùng để chỉnh lượng nhập hàng tươi theo ngày trong tuần; mặc định 7 ngày gần nhất" acts={<Nut loai="primary" icon="file-spreadsheet" disabled={busy || !id} onClick={() => lam(() => http.taiFile("/kho/bao-cao-hang-tuoi", { nguyenLieuId: id, tuNgay: tu, denNgay: den, dinhDang: "xlsx" }))}>Xuất Excel</Nut>}
      toolbar={<><Chu type="date" aria-label="Từ ngày" style={{ width: 160 }} gt={tu} onDoi={setTu} /><Chu type="date" aria-label="Đến ngày" style={{ width: 160 }} gt={den} onDoi={setDen} /><Chips gt={id} onDoi={setNl} ds={tuoi.map((x) => [x.id, x.ten])} /></>}>
      <Tai q={q}>{(d) => {
        const t = d.tomTat, dv = d.nguyenLieu.dvtKho;
        return (
          <>
            <Kpi ds={[["Số ngày hết tồn trước 22:00", `${t.soNgayHetTruoc22h} / ${t.soNgay}`, t.ngayHet.join(", ") || "Không ngày nào"], ["Hủy cuối ngày cả kỳ", `${sl(t.huyCuoiNgay)} ${dv}`, `${d.nguyenLieu.ten.toLowerCase()}, ${tien(t.giaTriHuy)}`], ["Gọi bị chặn sau giờ hết tồn", t.goiBiChanSauHetTon.soLan, `lần, ${t.goiBiChanSauHetTon.soNgay} ngày`, t.goiBiChanSauHetTon.soLan ? "danger-t" : ""], ["Lệch khi cân hủy", `${sl(t.lechKhiCan)} ${dv}`, "số cân so với sổ sách"]]} />
            <Bang khoa="ngayKd" ds={d.ngay} cot={[{ t: "Ngày", b: 1, r: (x) => `${x.thu} ${ngay(x.ngayKd).slice(0, 5)}` }, { t: "Nhập", num: 1, r: (x) => `${sl(x.nhap)} ${dv}` }, { t: "Xuất bán", num: 1, r: (x) => `${sl(x.xuatBan)} ${dv}` }, { t: "Hủy cuối ngày", num: 1, r: (x) => `${sl(x.huyCuoiNgay)} ${dv}` }, { t: "Giá trị hủy", num: 1, r: (x) => tien(x.giaTriHuy) }, { t: "Giờ hết tồn khả dụng", r: (x) => (x.gioHetTon ? <b className="danger-t">{x.cacGioHetTon.map((h, i) => h + ((x.cacGioCoLai || [])[i] ? ` (có lại ${x.cacGioCoLai[i]})` : "")).join(", ")}</b> : "Không hết") }, { t: "Lần gọi bị chặn", num: 1, r: (x) => x.lanGoiBiChan }]} />
          </>
        );
      }}</Tai>
    </Trang>
  );
}
