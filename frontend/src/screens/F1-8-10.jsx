import { Link } from "react-router-dom";
import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-8-10.html */
export const meta = { screen: "F1.8.10", day: "Chủ nhật 15/11/2026", time: "10:40" };

export default function ScreenF1_8_10() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Báo cáo khách hàng thân thiết</h1>
          <p className="ctx">Hiệu quả chương trình điểm, hạng và voucher</p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="file-spreadsheet" />
            Xuất Excel
          </button>
        </div>
      </header>
      <div className="toolbar">
        <div className="select">Tháng 11/2026 (01/11 – 14/11)</div>
        <div className="select">So với: tháng 10/2026</div>
      </div>
      <div className="content stack-lg">
        <div className="grid g4">
          <div className="card kpi">
            <div className="k">Thành viên đã kích hoạt</div>
            <div className="v">1.448</div>
            <div className="d success-t">▲ 96 trong tháng</div>
          </div>
          <div className="card kpi">
            <div className="k">Doanh thu từ thành viên</div>
            <div className="v">142.600.000</div>
            <div className="d muted">31% doanh thu thuần kỳ</div>
          </div>
          <div className="card kpi">
            <div className="k">Giá trị giảm do voucher</div>
            <div className="v">6.850.000</div>
            <div className="d muted">118 voucher đã dùng</div>
          </div>
          <div className="card kpi">
            <div className="k">Lâu chưa quay lại</div>
            <div className="v warning-t">37</div>
            <div className="d muted">
              trên 30 ngày · <Link to="/man-hinh/F1-8-9">lập đợt phát</Link>
            </div>
          </div>
        </div>
        <div className="grid g3">
          <div className="card">
            <div className="card-h">
              <h3>Thành viên theo hạng</h3>
            </div>
            <div className="card-b">
              <div className="hbar" style={{ gridTemplateColumns: "90px 1fr 60px" }}>
                <span>Thành viên</span>
                <span className="tr">
                  <i style={{ width: "86%" }} />
                </span>
                <span className="right b">1.240</span>
              </div>
              <div className="hbar" style={{ gridTemplateColumns: "90px 1fr 60px" }}>
                <span>Bạc</span>
                <span className="tr">
                  <i style={{ width: "13%" }} />
                </span>
                <span className="right b">186</span>
              </div>
              <div className="hbar" style={{ gridTemplateColumns: "90px 1fr 60px" }}>
                <span>Vàng</span>
                <span className="tr">
                  <i style={{ width: "2%" }} />
                </span>
                <span className="right b">22</span>
              </div>
              <p className="hint mt-2">Chưa kích hoạt (thu ngân tạo nhanh): 63</p>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <h3>Điểm</h3>
            </div>
            <div className="card-b">
              <dl className="kv">
                <dt>Điểm phát</dt>
                <dd>14.260</dd>
                <dt>Điểm tiêu (đổi voucher)</dt>
                <dd>5.400</dd>
                <dt>Điểm trừ do hoàn tiền</dt>
                <dd>15</dd>
                <dt>Điểm hết hạn</dt>
                <dd>820</dd>
              </dl>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <h3>Voucher theo nguồn</h3>
            </div>
            <div className="card-b">
              <div className="tbl-wrap">
                <table className="tbl compact">
                  <thead>
                    <tr>
                      <th>Nguồn</th>
                      <th className="num">Phát</th>
                      <th className="num">Dùng</th>
                      <th className="num">Giảm (đ)</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td>Đổi điểm</td>
                      <td className="num">54</td>
                      <td className="num">41</td>
                      <td className="num">2.050.000</td>
                    </tr>
                    <tr>
                      <td>Sinh nhật</td>
                      <td className="num">96</td>
                      <td className="num">29</td>
                      <td className="num">2.320.000</td>
                    </tr>
                    <tr>
                      <td>Lên hạng</td>
                      <td className="num">18</td>
                      <td className="num">9</td>
                      <td className="num">585.000</td>
                    </tr>
                    <tr>
                      <td>Đợt phát</td>
                      <td className="num">148</td>
                      <td className="num">39</td>
                      <td className="num">1.895.000</td>
                    </tr>
                  </tbody>
                  <tfoot>
                    <tr>
                      <td>Cộng</td>
                      <td className="num">316</td>
                      <td className="num">118</td>
                      <td className="num">6.850.000</td>
                    </tr>
                  </tfoot>
                </table>
              </div>
            </div>
          </div>
        </div>
        <div className="card">
          <div className="card-h">
            <h3>Khách quen lâu chưa quay lại</h3>
            <Link className="btn btn-text btn-sm" to="/man-hinh/F1-8-6">
              Mở hồ sơ
            </Link>
          </div>
          <div className="card-b">
            <div className="tbl-wrap">
              <table className="tbl compact">
                <thead>
                  <tr>
                    <th>Khách</th>
                    <th>Hạng</th>
                    <th className="num">Chi tiêu 12 tháng</th>
                    <th>Lần ghé gần nhất</th>
                    <th className="num">Số ngày</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td className="b">Đỗ Thị Hạnh</td>
                    <td>Bạc</td>
                    <td className="num">6.120.000</td>
                    <td>28/09/2026</td>
                    <td className="num">47</td>
                  </tr>
                  <tr>
                    <td className="b">Lê Hoàng Phúc</td>
                    <td>Vàng</td>
                    <td className="num">21.400.000</td>
                    <td>02/10/2026</td>
                    <td className="num">43</td>
                  </tr>
                  <tr>
                    <td className="b">Vũ Đức Anh</td>
                    <td>Bạc</td>
                    <td className="num">5.380.000</td>
                    <td>11/10/2026</td>
                    <td className="num">34</td>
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
