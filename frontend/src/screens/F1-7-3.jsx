import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-7-3.html */
export const meta = { screen: "F1.7.3", day: "Chủ nhật 15/11/2026", time: "09:20" };

export default function ScreenF1_7_3() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Tồn kho tổng hợp và giá trị tồn</h1>
          <p className="ctx">Giá trị theo giá vốn bình quân; chênh lệch chờ duyệt hiện riêng, chưa trừ vào tồn</p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="file-spreadsheet" />
            Xuất Excel
          </button>
        </div>
      </header>
      <div className="toolbar">
        <div className="select">Ngày 14/11/2026</div>
        <div className="chips">
          <span className="chip on">
            Tất cả <span className="n">64</span>
          </span>
          <span className="chip">
            Dưới mức tối thiểu <span className="n">3</span>
          </span>
          <span className="chip">
            Có lô cận hạn <span className="n">1</span>
          </span>
          <span className="chip">
            Chờ duyệt chênh lệch <span className="n">1</span>
          </span>
        </div>
        <div className="search">
          <Icon name="search" />
          <input className="input" placeholder="Tìm nguyên liệu" />
        </div>
      </div>
      <div className="content stack-lg">
        <div className="grid g4">
          <div className="card kpi">
            <div className="k">Giá trị tồn cuối</div>
            <div className="v">38.412.000</div>
            <div className="d muted">64 nguyên liệu</div>
          </div>
          <div className="card kpi">
            <div className="k">Dưới mức tối thiểu</div>
            <div className="v warning-t">3</div>
            <div className="d muted">Không xét hàng tươi</div>
          </div>
          <div className="card kpi">
            <div className="k">Lô cận hạn</div>
            <div className="v warning-t">1</div>
            <div className="d muted">19 lon Coca-Cola</div>
          </div>
          <div className="card kpi">
            <div className="k">Chênh lệch chờ duyệt</div>
            <div className="v danger-t">−228.000</div>
            <div className="d muted">Tôm sú −0,6 kg</div>
          </div>
        </div>
        <div className="tbl-wrap">
          <table className="tbl">
            <thead>
              <tr>
                <th>Nguyên liệu</th>
                <th className="num">Tồn đầu</th>
                <th className="num">Nhập</th>
                <th className="num">Xuất bán</th>
                <th className="num">Xuất hủy</th>
                <th className="num">Điều chỉnh đã duyệt</th>
                <th className="num">Tồn cuối</th>
                <th className="num">Giá trị (đ)</th>
                <th>Cảnh báo</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="b">Bia Hà Nội chai</td>
                <td className="num">240</td>
                <td className="num">120</td>
                <td className="num">186</td>
                <td className="num">0</td>
                <td className="num">−2</td>
                <td className="num b">172 chai</td>
                <td className="num">2.102.184</td>
                <td />
              </tr>
              <tr className="warn">
                <td className="b">Coca-Cola lon</td>
                <td className="num">60</td>
                <td className="num">48</td>
                <td className="num">41</td>
                <td className="num">0</td>
                <td className="num">0</td>
                <td className="num b">67 lon</td>
                <td className="num">614.167</td>
                <td className="sm">
                  <span className="tag s-warning">Cận hạn</span> 19 lon lô COC-261020 hạn 05/12, bán trước
                </td>
              </tr>
              <tr>
                <td className="b">
                  Mực ống tươi <span className="tag s-info nodot">Hàng tươi</span>
                </td>
                <td className="num">0</td>
                <td className="num">2,1</td>
                <td className="num">2,1</td>
                <td className="num">0</td>
                <td className="num">0</td>
                <td className="num b">0 kg</td>
                <td className="num">0</td>
                <td className="sm muted">Hết tồn khả dụng 20:31; hàng tươi không xét tồn tối thiểu cuối ngày</td>
              </tr>
              <tr className="bad">
                <td className="b">Tôm sú đông lạnh</td>
                <td className="num">0,6</td>
                <td className="num">3,0</td>
                <td className="num">2,2</td>
                <td className="num">0</td>
                <td className="num">
                  0<span className="sub">Chờ duyệt −0,6</span>
                </td>
                <td className="num b">1,4 kg</td>
                <td className="num">532.000</td>
                <td className="sm">
                  <span className="tag s-danger">Chờ chủ quán duyệt</span> chưa trừ vào tồn ·{" "}
                  <span className="tag s-warning">Dưới tối thiểu</span> 1,4 kg &lt; 2 kg
                </td>
              </tr>
              <tr className="warn">
                <td className="b">Đậu phộng rang túi 500 g</td>
                <td className="num">12</td>
                <td className="num">0</td>
                <td className="num">4</td>
                <td className="num">2</td>
                <td className="num">0</td>
                <td className="num b">6 túi</td>
                <td className="num">210.000</td>
                <td className="sm">
                  <span className="tag s-warning">Dưới tối thiểu</span> 6 túi &lt; 12 túi · đã hủy 2 túi hết hạn (HH-20261114-01)
                </td>
              </tr>
              <tr>
                <td className="b">
                  Thịt ba chỉ <span className="tag s-info nodot">Hàng tươi</span>
                </td>
                <td className="num">0</td>
                <td className="num">5,0</td>
                <td className="num">4,6</td>
                <td className="num">0,4</td>
                <td className="num">0</td>
                <td className="num b">0 kg</td>
                <td className="num">0</td>
                <td className="sm muted">Hủy cuối ngày 0,4 kg (HC-20261114-01)</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div className="card">
          <div className="card-h">
            <h3>Lô cận hạn và hết hạn</h3>
            <span className="tag s-neutral">Hàng có hạn sử dụng</span>
          </div>
          <div className="card-b">
            <div className="tbl-wrap">
              <table className="tbl compact">
                <thead>
                  <tr>
                    <th>Lô</th>
                    <th>Nguyên liệu</th>
                    <th className="num">Còn</th>
                    <th>Hạn dùng</th>
                    <th>Trạng thái</th>
                  </tr>
                </thead>
                <tbody>
                  <tr className="warn">
                    <td>COC-261020</td>
                    <td>Coca-Cola lon</td>
                    <td className="num">19 lon</td>
                    <td>05/12/2026</td>
                    <td>
                      <span className="tag s-warning">Cận hạn · xuất trước</span>
                    </td>
                  </tr>
                  <tr className="off">
                    <td>DP-260813</td>
                    <td>Đậu phộng rang túi 500 g</td>
                    <td className="num">0 túi</td>
                    <td>13/11/2026</td>
                    <td>
                      <span className="tag s-neutral">Đã khóa, đã hủy 2 túi</span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
