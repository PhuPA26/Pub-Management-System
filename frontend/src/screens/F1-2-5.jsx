import { Link } from "react-router-dom";
import { http } from "../api/client";
import { useApi } from "../api/useApi";
import { screenPath } from "../data/bfd";
import { Bang, CtxLine, Kpi, Nut, Tag, Tai, The, Trang, phutToi, useScreen } from "../shell";
import { gio } from "../shell/tien";

export const meta = { screen: "F1.2.5", api: true };

export default function ScreenF1_2_5() {
  useScreen(); /* vẽ lại khi đồng hồ máy chủ về */
  const q = useApi(() => http.get("/ra-mon/theo-doi"), [], 10);
  return (
    <Trang tieuDe="Theo dõi ra món trong ca" ctx={<CtxLine extra="Tự cập nhật mỗi 10 giây" />} acts={<Nut icon="refresh-cw" onClick={q.reload}>Làm mới</Nut>}>
      <Tai q={q}>{(d) => (
        <>
          <Kpi ds={[
            ["Dòng quá hạn", d.demTheoMau["Đỏ"], "đã qua hạn ra món", d.demTheoMau["Đỏ"] ? "danger-t" : ""],
            ["Dòng sắp trễ", d.demTheoMau["Vàng"], "đã dùng phần lớn thời gian chuẩn", d.demTheoMau["Vàng"] ? "warning-t" : ""],
            ["QR chờ xác nhận lâu", d.qrChoLau.length, "quá thời gian chờ cho phép"],
            ["Món đang bị chặn", d.monBiChan.length, "do hết tồn hoặc lô hết hạn"],
          ]} />
          <div className="grid" style={{ gridTemplateColumns: "minmax(0,1.6fr) minmax(0,1fr)", alignItems: "start" }}>
            <div>
              <h3>Dòng đỏ và vàng của mọi bàn</h3>
              <div className="mt-2"><Bang ds={d.dongTre} trong="Không có dòng nào trễ hay sắp trễ." lop={(x) => (x.mau === "Đỏ" ? "bad" : "warn")} cot={[
                { t: "Bàn", b: 1, r: (x) => x.ban }, { t: "Món", r: (x) => `${x.mon} × ${x.soLuong}` }, { t: "Trạm", r: (x) => x.noiCheBien }, { t: "Hạn ra món", r: (x) => gio(x.hanRaMon) },
                { t: "Trạng thái dòng", r: (x) => <><Tag mau={x.trangThai === "Đang làm" ? "s-info" : "s-neutral"}>{x.trangThai}</Tag> <Tag mau={x.mau === "Đỏ" ? "s-danger" : "s-warning"}>{x.mau === "Đỏ" ? "Quá hạn" : "Sắp trễ"}</Tag></> },
                { t: "Còn / trễ", num: 1, b: 1, r: (x) => (x.mau === "Đỏ" ? <span className="danger-t">Trễ {x.treHanPhut} phút</span> : phutToi(x.hanRaMon) == null ? "…" : `${Math.max(0, phutToi(x.hanRaMon))} phút`) },
              ]} /></div>
            </div>
            <div className="stack-lg">
              <The tieuDe="Dòng QR chờ xác nhận lâu">
                {!d.qrChoLau.length && <p className="sm muted">Không có.</p>}
                <div className="checklist">{d.qrChoLau.map((x) => <div className="ci" key={x.id}><div className="grow"><b>{x.ban}, {x.mon} × {x.soLuong}</b><div className="cap muted">Khách gửi {gio(x.thoiDiemGoi)}, chờ {x.choPhut} phút</div></div><Tag>Chờ xác nhận</Tag></div>)}</div>
              </The>
              <The tieuDe="Món đang bị chặn">
                {!d.monBiChan.length && <p className="sm muted">Không có.</p>}
                <div className="checklist">{d.monBiChan.map((x) => <div className="ci" key={x.monId}><div className="grow"><b>{x.ten}</b><div className="cap muted">{x.lyDo}, {x.soLanBiChan} lần gọi bị chặn hôm nay{x.lanGanNhat ? `, gần nhất ${gio(x.lanGanNhat)}` : ""}</div></div><Tag>Tạm ngưng</Tag></div>)}</div>
                <p className="hint mt-2">Báo phục vụ để nói với khách ngay khi gọi. <Link to={screenPath("F1.3.5")}>Xem tình trạng bán của món</Link>.</p>
              </The>
            </div>
          </div>
        </>
      )}</Tai>
    </Trang>
  );
}
