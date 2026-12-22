import { useState } from "react";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { Bang, Chips, Nhac, Nut, Seg, Tag, Tai, Trang, useKy, useLam } from "../shell";
import { ngay, sl, so } from "../shell/tien";

export const meta = { screen: "F1.7.2", api: true };

export default function ScreenF1_7_2() {
  const ky = useKy();
  const [xep, setXep] = useState("so-luong");
  const [loai, setLoai] = useState("Món ăn");
  const th = { ...ky.q, sapXep: xep, loaiNhom: loai };
  const q = useApi(() => (ky.q ? http.get("/bao-cao/mon-ban-chay", th) : null), [ky.khoa, xep, loai]);
  const { lam, busy, tb } = useLam();
  return (
    <Trang tieuDe="Món bán chạy" tb={tb} ctx="Tính trên dòng hóa đơn đã thanh toán; không tính món hủy và đồ uống trả lại" acts={<Nut icon="file-spreadsheet" disabled={busy || !ky.q} onClick={() => lam(() => http.taiFile("/bao-cao/mon-ban-chay", { ...th, dinhDang: "xlsx" }))}>Xuất Excel</Nut>}
      toolbar={<>{ky.o}<Seg gt={xep} onDoi={setXep} ds={[["so-luong", "Theo số lượng"], ["doanh-thu", "Theo doanh thu"]]} /><Chips gt={loai} onDoi={setLoai} ds={[["Món ăn", "Món ăn"], ["Đồ uống", "Đồ uống"], ["", "Tất cả"]]} /></>}>
      <Tai q={q} nhac={ky.nhac}>{(d) => { const b = d.danhSachBanChay; return (
        <>
          <Nhac icon="sparkles">{b ? <>Danh sách <b>Bán chạy</b> khách và phục vụ đang thấy lập sau khi chốt ngày {ngay(b.ngayLap)}, từ {b.soNgayChot} ngày đã chốt ({ngay(b.kyTu).slice(0, 5)} – {ngay(b.kyDen)}), {so(b.soOrder)} order.</> : <>Chưa có danh sách <b>Bán chạy</b> cho khách xem: cần ít nhất 7 ngày đã chốt báo cáo.</>} Chủ quán chỉ được ẩn món, không thêm tay.</Nhac>
          <Bang khoa="monId" ds={d.duLieu} trong="Chưa bán món nào trong kỳ." lop={(x) => (x.banChay.trangThai === "Không vào danh sách" ? "off" : "")} cot={[
            { t: "Hạng", num: 1, r: (x) => x.hang }, { t: "Món", b: 1, r: (x) => x.ten }, { t: "Nhóm", r: (x) => x.nhom }, { t: "Số lượng", num: 1, r: (x) => `${sl(x.soLuong)} ${x.donViBan}` }, { t: "Doanh thu (đ)", num: 1, r: (x) => <>{so(x.doanhThu)}{x.ghiChuDoanhThu && <span className="sub">{x.ghiChuDoanhThu}</span>}</> },
            { t: "Danh sách Bán chạy", r: (x) => <Tag mau={x.banChay.trangThai === "Đang hiện" ? "s-success" : /hết món/.test(x.banChay.trangThai) ? "s-warning" : "s-neutral"}>{x.banChay.trangThai}</Tag> }, { t: "Dòng lý do trên ứng dụng khách", sm: 1, r: (x) => x.banChay.lyDoHienThi || x.banChay.lyDo },
          ]} />
        </>
      ); }}</Tai>
    </Trang>
  );
}
