import { useState } from "react";
import { Link } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Bang, Chips, Icon, Tag, Tai, The, Trang, useScreen } from "../shell";
import { ngay, ngayGio, sl } from "../shell/tien";

export const meta = { screen: "F1.4.13", api: true };

export default function ScreenF1_4_13() {
  const { role } = useScreen();
  const [loc, setLoc] = useState("");
  const q = useApi(() => http.get("/kho/lo-hang/can-han"), [], 60);
  const d = q.data;
  return (
    <Trang tieuDe="Lô cận hạn và hết hạn" ctx={d ? "Cập nhật lúc " + ngayGio(d.capNhatLuc) : ""} acts={role === "kho" && <Link className="btn btn-primary" to={screenPath("F1.4.7") + "?moi=1"}><Icon name="trash-2" />Lập phiếu hủy lô hết hạn</Link>}
      toolbar={d && <Chips gt={loc} onDoi={setLoc} ds={[["", "Tất cả", d.demTheo["Hết hạn"] + d.demTheo["Cận hạn"]], ["Hết hạn", "Hết hạn", d.demTheo["Hết hạn"]], ["Cận hạn", "Cận hạn", d.demTheo["Cận hạn"]]]} />}>
      <Tai q={q}>{(x) => {
        const sap = x.duLieu.filter((l) => !["Hết hạn", "Cận hạn"].includes(l.trangThai));
        return (
          <>
            <Bang khoa={(l) => l.nguyenLieuId + l.maLo} ds={x.duLieu.filter((l) => !sap.includes(l) && (!loc || l.trangThai === loc))} trong="Không có lô nào cận hạn hay hết hạn." lop={(l) => (l.trangThai === "Hết hạn" ? "bad" : "warn")} cot={[
              { t: "Nguyên liệu", b: 1, r: (l) => l.ten }, { t: "Mã lô", r: (l) => l.maLo }, { t: "Hạn sử dụng", r: (l) => ngay(l.hanSuDung) }, { t: "Còn lại", num: 1, b: 1, r: (l) => (l.soNgayConLai < 0 ? `Quá ${-l.soNgayConLai} ngày` : l.soNgayConLai + " ngày") },
              { t: "Ngưỡng cảnh báo", num: 1, r: (l) => l.nguongCanHanNgay + " ngày" }, { t: "Lượng còn", num: 1, r: (l) => `${sl(l.tonLo)} ${l.dvtKho}` }, { t: "Trạng thái", r: (l) => <Tag>{l.trangThai}</Tag> }, { t: "Việc cần làm", sm: 1, r: (l) => l.viecCanLam },
            ]} />
            {sap.length > 0 && <The tieuDe="Lô bình thường sắp vào ngưỡng"><Bang gon khoa={(l) => l.nguyenLieuId + l.maLo} ds={sap} cot={[{ t: "Nguyên liệu", r: (l) => l.ten }, { t: "Mã lô", r: (l) => l.maLo }, { t: "Hạn sử dụng", r: (l) => ngay(l.hanSuDung) }, { t: "Còn lại", num: 1, r: (l) => l.soNgayConLai + " ngày" }, { t: "Ngưỡng", num: 1, r: (l) => l.nguongCanHanNgay + " ngày" }]} /></The>}
          </>
        );
      }}</Tai>
    </Trang>
  );
}
