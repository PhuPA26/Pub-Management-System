import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chon, Nut, Tai, The, Trang, useKy, useLam } from "../shell";
import { ngayGio, so } from "../shell/tien";

export const meta = { screen: "F1.7.4", api: true };
const am = (n) => (n < 0 ? "−" + so(-n) : so(n));
const ds2 = (ds) => ds.map((x) => [x.nguoi.id, x.nguoi.hoTen]);

export default function ScreenF1_7_4() {
  const ky = useKy();
  const [duyet, setDuyet] = useState(null);
  const [lamNv, setLamNv] = useState(null);
  const [chon, setChon] = useState("huy-mon");
  const th = { ...ky.q, nguoiDuyetId: duyet, nguoiThucHienId: lamNv };
  const q = useApi(() => (ky.q ? http.get("/bao-cao/that-thoat", th) : null), [ky.khoa, duyet, lamNv]);
  const nguoi = useApi(() => (ky.q ? http.get("/bao-cao/that-thoat", ky.q) : null), [ky.khoa]);
  const ct = useApi(() => (ky.q ? http.get("/bao-cao/that-thoat/chi-tiet", { ...th, khoan: chon }) : null), [ky.khoa, duyet, lamNv, chon]);
  const { lam, busy, tb } = useLam();
  return (
    <Trang tieuDe="Kiểm soát thất thoát" tb={tb} ctx="Mọi khoản giảm, hủy, hoàn và chênh lệch trong kỳ, theo người thực hiện và người duyệt" acts={<Nut icon="file-spreadsheet" disabled={busy || !ky.q} onClick={() => lam(() => http.taiFile("/bao-cao/that-thoat", { ...th, dinhDang: "xlsx" }))}>Xuất Excel</Nut>}
      toolbar={<>{ky.o}{nguoi.data && <><Chon aria-label="Người duyệt" style={{ width: 200 }} gt={duyet} trong="Người duyệt: tất cả" onDoi={setDuyet} ds={ds2(nguoi.data.theoNguoiDuyet)} /><Chon aria-label="Người thực hiện" style={{ width: 220 }} gt={lamNv} trong="Người thực hiện: tất cả" onDoi={setLamNv} ds={ds2(nguoi.data.theoNguoiThucHien)} /></>}</>}>
      <Tai q={q} nhac={ky.nhac}>{(d) => {
        const max = Math.max(1, ...d.theoNguoiDuyet.map((x) => x.soLan));
        return (
          <div className="split-r" style={{ gridTemplateColumns: "minmax(0,1fr) minmax(0,1.2fr)" }}>
            <div className="stack-lg">
              <Bang khoa="ma" chon={chon} onChon={(x) => setChon(x.ma)} ds={d.khoan} cot={[{ t: "Khoản", b: 1, r: (x) => x.ten }, { t: "Số lần", num: 1, r: (x) => x.soLan }, { t: "Giá trị (đ)", num: 1, r: (x) => am(x.giaTri) }]} />
              <The tieuDe="Theo người duyệt">{d.theoNguoiDuyet.map((x) => <div className="hbar" key={x.nguoi.id}><span>{x.nguoi.hoTen}</span><span className="tr"><i style={{ width: (x.soLan / max) * 100 + "%" }} /></span><span className="right b">{x.soLan} lần</span></div>)}{!d.theoNguoiDuyet.length && <p className="muted">Không có khoản nào.</p>}</The>
            </div>
            <The tieuDe={(d.khoan.find((x) => x.ma === chon) || {}).ten}><Tai q={ct}>{(c) => <Bang gon khoa={(x) => x.chungTu.id} ds={c.duLieu} trong="Không có chứng từ nào trong kỳ." cot={[{ t: "Lúc", r: (x) => ngayGio(x.thoiDiem) }, { t: "Chứng từ, chi tiết", sm: 1, r: (x) => <>{x.chungTu.loai !== "Hủy món" && <b>{x.chungTu.so} </b>}{x.chiTiet}</> }, { t: "Thực hiện", sm: 1, r: (x) => (x.nguoiThucHien ? x.nguoiThucHien.hoTen : "—") }, { t: "Duyệt", sm: 1, r: (x) => (x.nguoiDuyet ? x.nguoiDuyet.hoTen : "—") }, { t: "Giá trị", num: 1, r: (x) => am(x.giaTri) }]} />}</Tai></The>
          </div>
        );
      }}</Tai>
    </Trang>
  );
}
