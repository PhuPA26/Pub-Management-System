import { useState } from "react";
import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-1-10.html */
export const meta = { screen: "F1.1.10", time: "11:10" };

export default function ScreenF1_1_10() {
  /* Chip lọc theo trạng thái (CN-53) */
  const [loc, setLoc] = useState("dung");
  const chip = (k, ten, n) => (
    <button type="button" aria-pressed={loc === k} className={"chip" + (loc === k ? " on" : "")} onClick={() => setLoc(k)}>
      {ten} <span className="n">{n}</span>
    </button>
  );
  return (
    <>
      <header className="ph">
        <div>
          <h1>Bảng giá phụ kiện decor</h1>
          <p className="ctx">Phụ kiện có trong bảng giá được thêm thẳng vào yêu cầu decor, không cần duyệt</p>
        </div>
        <div className="acts">
          <button className="btn btn-primary">
            <Icon name="plus" />
            Thêm phụ kiện
          </button>
        </div>
      </header>
      <div className="toolbar">
        <div className="search">
          <Icon name="search" />
          <input className="input" placeholder="Tìm phụ kiện" />
        </div>
        <div className="chips">
          {chip("tat-ca", "Tất cả", 7)}
          {chip("dung", "Đang dùng", 6)}
          {chip("ngung", "Ngừng dùng", 1)}
        </div>
      </div>
      <div className="content">
        <div className="tbl-wrap">
          <table className="tbl">
            <thead>
              <tr data-tt="dung">
                <th>Phụ kiện</th>
                <th>Đơn vị</th>
                <th className="num">Đơn giá</th>
                <th>Vật tư kho tương ứng</th>
                <th className="num">Lượng xuất / đơn vị</th>
                <th>Trạng thái</th>
                <th />
              </tr>
            </thead>
            <tbody className={"loc-" + loc}>
              <tr data-tt="dung">
                <td className="b">Bóng số cỡ lớn</td>
                <td>Cái</td>
                <td className="num">100.000 đ</td>
                <td>Bóng số kim loại 80 cm</td>
                <td className="num">1 cái</td>
                <td>
                  <span className="tag s-success">Đang dùng</span>
                </td>
                <td className="num dots">⋯</td>
              </tr>
              <tr data-tt="dung">
                <td className="b">Hoa tươi để bàn thêm</td>
                <td>Lọ</td>
                <td className="num">150.000 đ</td>
                <td className="muted">Mua theo đơn, không xuất kho</td>
                <td className="num">—</td>
                <td>
                  <span className="tag s-success">Đang dùng</span>
                </td>
                <td className="num dots">⋯</td>
              </tr>
              <tr data-tt="dung">
                <td className="b">Chữ dán thêm</td>
                <td>Bộ</td>
                <td className="num">80.000 đ</td>
                <td className="muted">Đồ dùng lại</td>
                <td className="num">—</td>
                <td>
                  <span className="tag s-success">Đang dùng</span>
                </td>
                <td className="num dots">⋯</td>
              </tr>
              <tr data-tt="dung">
                <td className="b">Bóng bay thêm</td>
                <td>Túi 20 cái</td>
                <td className="num">60.000 đ</td>
                <td>Bóng bay</td>
                <td className="num">20 cái</td>
                <td>
                  <span className="tag s-success">Đang dùng</span>
                </td>
                <td className="num dots">⋯</td>
              </tr>
              <tr className="sel" data-tt="dung">
                <td className="b">
                  <input className="input sm" defaultValue="Nến số" />
                </td>
                <td>
                  <div className="select sm">Cái</div>
                </td>
                <td className="num">
                  <input className="input sm num" defaultValue="25.000 đ" />
                </td>
                <td>
                  <div className="select sm">Nến số sinh nhật</div>
                </td>
                <td className="num">
                  <input className="input sm num" defaultValue="1 cái" />
                </td>
                <td>
                  <span className="tag s-warning">Đang sửa</span>
                </td>
                <td className="num">
                  <button className="btn btn-secondary btn-sm">Lưu dòng</button>
                </td>
              </tr>
              <tr data-tt="dung">
                <td className="b">Loa kéo và micro</td>
                <td>Bộ</td>
                <td className="num">200.000 đ</td>
                <td className="muted">Đồ dùng lại</td>
                <td className="num">—</td>
                <td>
                  <span className="tag s-success">Đang dùng</span>
                </td>
                <td className="num dots">⋯</td>
              </tr>
              <tr className="off" data-tt="ngung">
                <td className="b">Pháo giấy cầm tay</td>
                <td>Cái</td>
                <td className="num">35.000 đ</td>
                <td className="muted">—</td>
                <td className="num">—</td>
                <td>
                  <span className="tag s-neutral">Ngừng dùng</span>
                </td>
                <td className="num dots">⋯</td>
              </tr>
            </tbody>
          </table>
        </div>
        <p className="hint mt-3">
          Sửa giá chỉ áp dụng cho yêu cầu decor lập sau thời điểm lưu; yêu cầu đã báo giá giữ nguyên.
        </p>
      </div>
    </>
  );
}
