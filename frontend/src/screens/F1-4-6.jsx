import { Icon, useScreen } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-4-6.html */
export const meta = { screen: "F1.4.6", day: "Thứ Hai 16/11/2026", time: "11:05" };

export default function ScreenF1_4_6() {
  const { role } = useScreen();
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Phiếu xuất hủy › <b>HU-20261116-01</b>
          </div>
          <h1 className="mt-2">Phiếu xuất hủy hàng hỏng</h1>
          <p className="ctx">Hàng hỏng, đổ vỡ phát sinh trong ngày · thủ kho lập, quản lý ca xác nhận</p>
        </div>
        <div className="acts">
          <span className="tag s-warning">Chờ xác nhận</span>
        </div>
      </header>
      <div className="content">
        <div className="split-r">
          <div className="card">
            <div className="doc-meta">
              <div>
                <div className="k">Số phiếu</div>
                <div className="v">HU-20261116-01</div>
              </div>
              <div>
                <div className="k">Lập lúc</div>
                <div className="v">16/11/2026 10:55</div>
              </div>
              <div>
                <div className="k">Người lập</div>
                <div className="v">Vũ Văn Hải</div>
              </div>
              <div>
                <div className="k">Người xác nhận</div>
                <div className="v muted">Quản lý ca A</div>
              </div>
            </div>
            <div className="card-b" style={{ paddingTop: "0" }}>
              <div className="tbl-wrap">
                <table className="tbl">
                  <thead>
                    <tr>
                      <th>Nguyên liệu</th>
                      <th>Lô</th>
                      <th className="num">Tồn sổ sách</th>
                      <th className="num">Đang giữ</th>
                      <th className="num">SL hủy</th>
                      <th>Lý do</th>
                      <th className="num">Giá trị (giá vốn)</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td className="b">Bia Hà Nội chai 450 ml</td>
                      <td>BHN-260926</td>
                      <td className="num">52</td>
                      <td className="num">0</td>
                      <td className="num edit b">3</td>
                      <td>Rơi két khi chuyển ra quầy bar</td>
                      <td className="num">36.666 đ</td>
                    </tr>
                    <tr className="bad">
                      <td className="b">Coca-Cola lon</td>
                      <td>COC-261114</td>
                      <td className="num">48</td>
                      <td className="num">46</td>
                      <td className="num">
                        <input className="input sm num err" defaultValue="4" />
                      </td>
                      <td>Móp lon</td>
                      <td className="num">36.668 đ</td>
                    </tr>
                  </tbody>
                  <tfoot>
                    <tr>
                      <td colSpan="6">Tổng giá trị hủy</td>
                      <td className="num">73.334 đ</td>
                    </tr>
                  </tfoot>
                </table>
              </div>
              <p className="errmsg mt-2">
                <Icon name="alert-circle" />
                Coca-Cola lon chỉ hủy được tối đa 2 lon: tồn sổ sách 48 − đang giữ 46. Chờ các bàn thanh toán hoặc giảm
                số lượng.
              </p>
            </div>
            <div className="card-f">
              {role === "quanly" ? (
                <>
                  <button className="btn btn-text">Trả lại thủ kho sửa</button>
                  <button className="btn btn-primary">
                    <Icon name="check" />
                    Xác nhận hủy
                  </button>
                </>
              ) : (
                <span className="sm muted">
                  <Icon name="hourglass" /> Đã gửi, chờ quản lý ca xác nhận. Người lập không tự xác nhận phiếu của mình.
                </span>
              )}
            </div>
          </div>
          <div className="card">
            <div className="card-b">
              <h3>Ảnh hưởng khi xác nhận</h3>
              <ul className="sm mt-2" style={{ paddingLeft: "18px", lineHeight: "24px", margin: "8px 0 0" }}>
                <li>Trừ tồn sổ sách theo lô đã chọn.</li>
                <li>Món dùng nguyên liệu này tự tạm ngưng nếu số phần còn bán về 0.</li>
                <li>Báo thủ kho khi tồn dưới mức tối thiểu.</li>
                <li>Ghi vào báo cáo kiểm soát thất thoát.</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
