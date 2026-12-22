import { useState } from "react";
import { Link } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Bang, Chips, Chu, Nut, Tag, Tai, The, Trang, useLam, useNgayKd } from "../shell";
import { gio, gioPhut, ngay } from "../shell/tien";

export const meta = { screen: "F1.6.9", api: true };

export default function ScreenF1_6_9() {
  const homNay = useNgayKd();
  const [chonThang, setThang] = useState("");
  const thang = chonThang || (homNay && homNay.slice(0, 7));
  const [vt, setVt] = useState("");
  const [chon, setChon] = useState(null);
  const viTri = useApi(() => http.get("/nhan-vien/vi-tri"), []);
  const q = useApi(() => (thang ? http.get("/nhan-vien/bang-cong", { thang, viTriId: vt }) : null), [thang, vt]);
  const { lam, busy, tb } = useLam();
  return (
    <Trang tieuDe="Bảng công tháng" tb={tb} ctx={q.data && q.data.tinhDen ? `Tính đến ${ngay(q.data.tinhDen)}, căn cứ để chủ quán tính lương, tính lương nằm ngoài hệ thống` : "Căn cứ để chủ quán tính lương; tính lương nằm ngoài hệ thống"}
      acts={<Nut loai="primary" icon="file-spreadsheet" disabled={busy || !thang} onClick={() => lam(() => http.taiFile("/nhan-vien/bang-cong", { thang, viTriId: vt, dinhDang: "xlsx" }))}>Xuất Excel</Nut>}
      toolbar={<><Chu type="month" aria-label="Tháng" style={{ width: 180 }} gt={thang} onDoi={(v) => v && setThang(v)} /><Chips gt={vt} onDoi={setVt} ds={[["", "Tất cả"], ...(viTri.data || []).filter((v) => v.ma !== "CHU_QUAN").map((v) => [v.id, v.ten])]} /></>}>
      <Tai q={q}>{(d) => {
        const x = d.duLieu.find((y) => y.nhanVien.id === chon) || d.duLieu[0];
        const tong = (k) => d.duLieu.reduce((s, y) => s + y[k], 0);
        return (
          <>
            <Bang khoa={(y) => y.nhanVien.id} chon={x && x.nhanVien.id} onChon={(y) => setChon(y.nhanVien.id)} ds={d.duLieu} trong="Không có ca nào trong tháng."
              chan={d.duLieu.length > 0 && <tr className="b"><td>Tổng</td><td className="num">{tong("soCa")}</td><td className="num">{gioPhut(tong("tongGioCongPhut"))}</td><td className="num">{tong("diMuon")}</td><td className="num">{tong("veSom")}</td><td className="num">{tong("boSung")}</td><td className="num">{tong("lamThemPhut") ? gioPhut(tong("lamThemPhut")) : 0}</td></tr>} cot={[
              { t: "Nhân viên", b: 1, r: (y) => <>{y.nhanVien.hoTen}<span className="sub">{y.viTri}</span></> }, { t: "Số ca", num: 1, r: (y) => y.soCa }, { t: "Tổng giờ công", num: 1, r: (y) => gioPhut(y.tongGioCongPhut) }, { t: "Đi muộn", num: 1, r: (y) => <span className={y.diMuon ? "warning-t b" : undefined}>{y.diMuon}</span> }, { t: "Về sớm", num: 1, r: (y) => y.veSom }, { t: "Bổ sung chấm công", num: 1, r: (y) => y.boSung }, { t: "Làm thêm", num: 1, r: (y) => (y.lamThemPhut ? gioPhut(y.lamThemPhut) : 0) },
            ]} />
            {x && <ChiTiet id={x.nhanVien.id} ten={x.nhanVien.hoTen} thang={thang} />}
          </>
        );
      }}</Tai>
    </Trang>
  );
}

function ChiTiet({ id, ten, thang }) {
  const q = useApi(() => http.get(`/nhan-vien/bang-cong/${id}`, { thang }), [id, thang]);
  return (
    <The tieuDe={"Chi tiết theo ngày, " + ten}><Tai q={q}>{(d) => <Bang gon khoa={(x, i) => i} ds={d.duLieu} lop={(x) => (x.diMuonPhut ? "warn" : "")} cot={[
      { t: "Ngày", r: (x) => ngay(x.ngay).slice(0, 5) }, { t: "Ca", r: (x) => x.ca }, { t: "Vào", r: (x) => gio(x.gioVao) || "—" }, { t: "Ra", r: (x) => gio(x.gioRa) || (x.thieuGioRa ? <><Tag mau="s-danger">Thiếu giờ ra</Tag> <Link to={screenPath("F1.6.7") + "#" + x.ngay}>Bổ sung</Link></> : "—") }, { t: "Giờ công tính", num: 1, r: (x) => gioPhut(x.gioCongPhut) || "—" }, { t: "Đi muộn", r: (x) => (x.diMuonPhut ? x.diMuonPhut + " phút" : "—") }, { t: "Về sớm", r: (x) => (x.veSomPhut ? x.veSomPhut + " phút" : "—") }, { t: "Làm thêm", r: (x) => (x.lamThemPhut ? `${x.lamThemPhut} phút${x.lamThemDaXacNhan ? "" : " (chưa xác nhận)"}` : "—") }, { t: "Bổ sung", r: (x) => (x.boSung ? "Có" : "—") }, { t: "Ghi chú", sm: 1, r: (x) => x.ghiChu },
    ]} />}</Tai></The>
  );
}
