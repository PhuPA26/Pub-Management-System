import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-4-14.html */
export const meta = { screen: "F1.4.14", day: "Chủ nhật 15/11/2026", time: "08:00" };

export default function ScreenF1_4_14() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Hủy hàng tươi và giờ hết tồn</h1>
          <p className="ctx">Dùng để chỉnh lượng nhập hàng tươi theo ngày trong tuần</p>
        </div>
        <div className="acts">
          <button className="btn btn-primary">
            <Icon name="file-spreadsheet" />
            Xuất Excel
          </button>
        </div>
      </header>
      <div className="toolbar">
        <div className="select">08/11/2026 – 14/11/2026</div>
        <div className="chips">
          <span className="chip on">Mực ống tươi</span>
          <span className="chip">Thịt ba chỉ</span>
          <span className="chip">Nghêu</span>
          <span className="chip">Rau ăn lẩu</span>
        </div>
      </div>
      <div className="content stack-lg">
        <div className="grid g3">
          <div className="card kpi">
            <div className="k">Số ngày hết tồn trước 22:00</div>
            <div className="v">3 / 7</div>
            <div className="d muted">Thứ Sáu, Thứ Bảy, Chủ nhật</div>
          </div>
          <div className="card kpi">
            <div className="k">Hủy cuối ngày cả tuần</div>
            <div className="v">0,5 kg</div>
            <div className="d muted">mực ống tươi</div>
          </div>
          <div className="card kpi">
            <div className="k">Gọi bị chặn sau giờ hết tồn</div>
            <div className="v danger-t">17</div>
            <div className="d muted">lần, 3 ngày</div>
          </div>
        </div>
        <div className="tbl-wrap">
          <table className="tbl">
            <thead>
              <tr>
                <th>Ngày</th>
                <th className="num">Nhập</th>
                <th className="num">Xuất bán</th>
                <th className="num">Hủy cuối ngày</th>
                <th>Giờ hết tồn khả dụng</th>
                <th className="num">Lần gọi bị chặn</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>Chủ nhật 08/11</td>
                <td className="num">2,1 kg</td>
                <td className="num">2,1 kg</td>
                <td className="num">0</td>
                <td className="danger-t b">21:15</td>
                <td className="num">5</td>
              </tr>
              <tr>
                <td>Thứ Hai 09/11</td>
                <td className="num">1,5 kg</td>
                <td className="num">1,5 kg</td>
                <td className="num">0</td>
                <td>Không hết</td>
                <td className="num">0</td>
              </tr>
              <tr>
                <td>Thứ Ba 10/11</td>
                <td className="num">1,5 kg</td>
                <td className="num">1,2 kg</td>
                <td className="num">0,3 kg</td>
                <td>Không hết</td>
                <td className="num">0</td>
              </tr>
              <tr>
                <td>Thứ Tư 11/11</td>
                <td className="num">1,5 kg</td>
                <td className="num">1,5 kg</td>
                <td className="num">0</td>
                <td>Không hết</td>
                <td className="num">0</td>
              </tr>
              <tr>
                <td>Thứ Năm 12/11</td>
                <td className="num">1,5 kg</td>
                <td className="num">1,3 kg</td>
                <td className="num">0,2 kg</td>
                <td>Không hết</td>
                <td className="num">0</td>
              </tr>
              <tr>
                <td>Thứ Sáu 13/11</td>
                <td className="num">2,1 kg</td>
                <td className="num">2,1 kg</td>
                <td className="num">0</td>
                <td className="danger-t b">21:40</td>
                <td className="num">3</td>
              </tr>
              <tr className="warn">
                <td className="b">T7 14/11</td>
                <td className="num">2,1 kg</td>
                <td className="num">2,1 kg</td>
                <td className="num">0</td>
                <td className="danger-t b">20:31</td>
                <td className="num">9</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div className="banner">
          <Icon name="lightbulb" />
          <div className="grow">
            Ghi chú quản lý ca 14/11: tăng lượng nhập mực thứ Bảy lên 3,5 kg; giảm thịt ba chỉ thứ Bảy xuống 4,7 kg
            (thừa 0,4 kg phải hủy).
          </div>
        </div>
      </div>
    </>
  );
}
