import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chips, Kpi, Nut, Tag, Tai, The, Tim, Trang, useCham, useKy, useLam } from "../shell";
import { ngay, sl, so } from "../shell/tien";

export const meta = { screen: "F1.7.3", api: true };
const am = (n, f) => (n < 0 ? "−" + f(-n) : f(n));

export default function ScreenF1_7_3() {
  const ky = useKy();
  const [loc, setLoc] = useState("");
  const [tim, setTim] = useState("");
  const tk = useCham(tim).trim();
  const th = { ...ky.q, canhBao: loc, tuKhoa: tk };
  const q = useApi(() => (ky.q ? http.get("/bao-cao/ton-kho", th) : null), [ky.khoa, loc, tk]);
  const { lam, busy, tb } = useLam();
  const t = q.data && q.data.tomTat;
  return (
    <Trang tieuDe="Tồn kho tổng hợp và giá trị tồn" tb={tb} ctx="Giá trị theo giá vốn bình quân; chênh lệch chờ duyệt hiện riêng, chưa trừ vào tồn" acts={<Nut icon="file-spreadsheet" disabled={busy || !ky.q} onClick={() => lam(() => http.taiFile("/bao-cao/ton-kho", { ...th, dinhDang: "xlsx" }))}>Xuất Excel</Nut>}
      toolbar={<>{ky.o}<Chips gt={loc} onDoi={setLoc} ds={[["", "Tất cả", t && t.soNguyenLieu], ["duoi-toi-thieu", "Dưới tối thiểu", t && t.duoiToiThieu], ["can-han", "Có lô cận hạn"], ["cho-duyet", "Chờ duyệt chênh lệch"]]} /><Tim gt={tim} onDoi={setTim} goiY="Tìm nguyên liệu" /></>}>
      <Tai q={q} nhac={ky.nhac}>{(d) => (
        <>
          <Kpi ds={[["Giá trị tồn cuối", so(d.tomTat.giaTriTonCuoi), d.tomTat.soNguyenLieu + " nguyên liệu"], ["Dưới mức tối thiểu", d.tomTat.duoiToiThieu, "Không xét hàng tươi", d.tomTat.duoiToiThieu ? "warning-t" : ""], ["Lô cận hạn", d.tomTat.loCanHan.soLo, d.tomTat.loCanHan.moTa, d.tomTat.loCanHan.soLo ? "warning-t" : ""], ["Chênh lệch chờ duyệt", am(d.tomTat.chenhLechChoDuyet.giaTri || 0, so), d.tomTat.chenhLechChoDuyet.moTa || "Không có"]]} />
          <Bang khoa="nguyenLieuId" ds={d.duLieu} trong="Không có nguyên liệu nào." lop={(x) => (x.chenhLechChoDuyet ? "bad" : x.canhBao.length ? "warn" : "")} cot={[
            { t: "Nguyên liệu", b: 1, r: (x) => <>{x.ten}{x.loai === "Tươi trong ngày" && <> <Tag mau="s-info nodot">Hàng tươi</Tag></>}</> }, { t: "Tồn đầu", num: 1, r: (x) => sl(x.tonDau) }, { t: "Nhập", num: 1, r: (x) => sl(x.nhap) }, { t: "Xuất bán", num: 1, r: (x) => sl(x.xuatBan) }, { t: "Xuất hủy", num: 1, r: (x) => sl(x.xuatHuy) },
            { t: "Điều chỉnh", num: 1, r: (x) => <>{am(x.dieuChinhDaDuyet, sl)}{x.chenhLechChoDuyet && <span className="sub">Chờ duyệt {am(x.chenhLechChoDuyet.soLuong, sl)}</span>}</> }, { t: "Khác", num: 1, r: (x) => am(x.khac, sl) }, { t: "Tồn cuối", num: 1, b: 1, r: (x) => `${sl(x.tonCuoi)} ${x.dvtKho}` }, { t: "Giá trị (đ)", num: 1, r: (x) => so(x.giaTri) },
            { t: "Cảnh báo", sm: 1, r: (x) => <>{x.canhBao.map((c) => <Tag key={c} mau="s-warning">{c}</Tag>)}{x.ghiChu}</> },
          ]} />
          <p className="hint">Khác: hàng trả nhà cung cấp, xuất vật tư decor, hoàn nhập.</p>
          <The tieuDe="Lô cận hạn và hết hạn"><Bang gon khoa={(x) => x.ten + x.maLo} ds={d.lo} trong="Không có lô nào." cot={[{ t: "Lô", r: (x) => x.maLo }, { t: "Nguyên liệu", r: (x) => x.ten }, { t: "Còn", num: 1, r: (x) => sl(x.tonLo) }, { t: "Hạn dùng", r: (x) => ngay(x.hanSuDung) }, { t: "Trạng thái", r: (x) => <Tag>{x.trangThai}</Tag> }]} /></The>
        </>
      )}</Tai>
    </Trang>
  );
}
