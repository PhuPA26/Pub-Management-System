import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-4-10.html */
export const meta = { screen: "F1.4.10", day: "15/11/2026 (ngày kinh doanh 14/11)", time: "00:55" };

export default function ScreenF1_4_10() {
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Biên bản kiểm kê › <b>KK-20261114-01</b>
          </div>
          <h1 className="mt-2">Biên bản kiểm kê cuối ngày 14/11/2026</h1>
          <p className="ctx">Phạm vi: đồ uống, đồ đông lạnh, đồ khô, hàng tươi · đếm lúc 00:50</p>
        </div>
        <div className="acts">
          <span className="tag s-warning">Còn 1 dòng chờ duyệt</span>
        </div>
      </header>
      <div className="toolbar">
        <div className="chips">
          <span className="chip">
            Tất cả <span className="n">7</span>
          </span>
          <span className="chip">
            Có chênh lệch <span className="n">2</span>
          </span>
          <span className="chip on">
            Chờ tôi duyệt <span className="n">0</span>
          </span>
          <span className="chip">
            Chờ chủ quán <span className="n">1</span>
          </span>
        </div>
        <span className="grow" />
        <span className="hint">Ngưỡng: 2% hoặc 200.000 đ giá vốn</span>
      </div>
      <div className="content">
        <div className="tbl-wrap">
          <table className="tbl">
            <thead>
              <tr>
                <th>Nguyên liệu · lô</th>
                <th className="num">Tồn sổ sách</th>
                <th className="num">Đang giữ đã ra món</th>
                <th className="num">Thực tế</th>
                <th className="num">Chênh lệch</th>
                <th className="num">Giá trị lệch</th>
                <th>Lý do</th>
                <th>Người đếm</th>
                <th>Duyệt</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="b">
                  Bia Hà Nội chai
                  <span className="sub">BHN-260926 · BHN-261114</span>
                </td>
                <td className="num">174</td>
                <td className="num">0</td>
                <td className="num">172</td>
                <td className="num danger-t b">−2</td>
                <td className="num">−24.444 đ</td>
                <td className="sm">Vỡ 2 chai khi bê két 21:10</td>
                <td className="sm">Ngô Thị Lan</td>
                <td>
                  <span className="tag s-success">Đã duyệt</span>
                  <span className="sub">Đỗ Minh Tuấn · ĐC-20261114-01</span>
                </td>
              </tr>
              <tr>
                <td className="b">
                  Coca-Cola lon
                  <span className="sub">COC-261020 · COC-261114</span>
                </td>
                <td className="num">67</td>
                <td className="num">0</td>
                <td className="num">67</td>
                <td className="num">0</td>
                <td className="num">0</td>
                <td />
                <td className="sm">Ngô Thị Lan</td>
                <td className="muted sm">Không lệch</td>
              </tr>
              <tr className="warn">
                <td className="b">
                  Tôm sú đông lạnh
                  <span className="sub">TOM-261114</span>
                </td>
                <td className="num">1,4 kg</td>
                <td className="num">0</td>
                <td className="num">0,8 kg</td>
                <td className="num danger-t b">−0,6 kg</td>
                <td className="num">−228.000 đ</td>
                <td className="sm">Chưa rõ, nghi ghi thiếu định mức tôm trong lẩu thái</td>
                <td className="sm">Đỗ Minh Tuấn</td>
                <td>
                  <span className="tag s-warning">Chờ duyệt</span>
                  <span className="sub">Vượt ngưỡng → chủ quán. Bạn đã đếm dòng này nên không duyệt được.</span>
                </td>
              </tr>
              <tr>
                <td className="b">
                  Ngô ngọt hạt đông lạnh
                  <span className="sub">NGO-261030</span>
                </td>
                <td className="num">0,8 kg</td>
                <td className="num">0</td>
                <td className="num">0,8 kg</td>
                <td className="num">0</td>
                <td className="num">0</td>
                <td />
                <td className="sm">Đỗ Minh Tuấn</td>
                <td className="muted sm">Không lệch</td>
              </tr>
              <tr>
                <td className="b">
                  Đậu phộng rang túi 500 g<span className="sub">DP-261101</span>
                </td>
                <td className="num">6</td>
                <td className="num">0</td>
                <td className="num">6</td>
                <td className="num">0</td>
                <td className="num">0</td>
                <td />
                <td className="sm">Đỗ Minh Tuấn</td>
                <td className="muted sm">Không lệch</td>
              </tr>
              <tr>
                <td className="b">Mực ống tươi</td>
                <td className="num">0</td>
                <td className="num">0</td>
                <td className="num">0</td>
                <td className="num">0</td>
                <td className="num">0</td>
                <td />
                <td className="sm">Đỗ Minh Tuấn</td>
                <td className="muted sm">Không lệch</td>
              </tr>
              <tr>
                <td className="b">Thịt ba chỉ</td>
                <td className="num">0</td>
                <td className="num">0</td>
                <td className="num">0</td>
                <td className="num">0</td>
                <td className="num">0</td>
                <td className="sm muted">Đã hủy 0,4 kg theo HC-20261114-01</td>
                <td className="sm">Đỗ Minh Tuấn</td>
                <td className="muted sm">Không lệch</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div className="grid g2 mt-4">
          <div className="empty card">
            <Icon name="check-check" />
            <p className="mt-2">Không còn dòng nào chờ bạn duyệt.</p>
          </div>
          <div className="card">
            <div className="card-b">
              <p className="sm">
                Tồn sổ sách chỉ hiện sau khi đã nhập số thực tế, để người đếm không bị dẫn số. Duyệt một dòng thì hệ
                thống lập phiếu điều chỉnh tồn; tồn sổ sách không bị sửa đè.
              </p>
            </div>
            <div className="card-f">
              <button className="btn btn-secondary">In biên bản</button>
              <button className="btn btn-primary">
                <Icon name="save" />
                Lưu biên bản
              </button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
