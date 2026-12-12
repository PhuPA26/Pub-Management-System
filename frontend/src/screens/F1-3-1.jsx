import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-3-1.html */
export const meta = { screen: "F1.3.1", time: "11:20" };

export default function ScreenF1_3_1() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Nhóm món</h1>
          <p className="ctx">Thứ tự nhóm là thứ tự nút lọc trên app gọi món của phục vụ và thực đơn của khách</p>
        </div>
        <div className="acts">
          <button className="btn btn-primary">
            <Icon name="plus" />
            Thêm nhóm món
          </button>
        </div>
      </header>
      <div className="content">
        <div className="tbl-wrap">
          <table className="tbl">
            <thead>
              <tr>
                <th style={{ width: "60px" }}>Thứ tự</th>
                <th>Nhóm món</th>
                <th>Loại</th>
                <th className="num">Số món đang bán</th>
                <th>Hiện trên app</th>
                <th>Trạng thái</th>
                <th />
              </tr>
            </thead>
            <tbody>
              <tr className="off">
                <td>
                  <Icon name="lock" className="ic-sm" />
                </td>
                <td className="b">
                  Bán chạy <span className="tag s-info nodot">Hệ thống</span>
                </td>
                <td>Tự lập</td>
                <td className="num">8</td>
                <td>
                  <span className="toggle on" />
                </td>
                <td>
                  <span className="tag s-success">Đang dùng</span>
                </td>
                <td className="sm muted">Lập sau khi chốt báo cáo ngày</td>
              </tr>
              <tr>
                <td>
                  <Icon name="grip-vertical" /> 1
                </td>
                <td className="b">Bia và đồ uống</td>
                <td>Đồ uống</td>
                <td className="num">30</td>
                <td>
                  <span className="toggle on" />
                </td>
                <td>
                  <span className="tag s-success">Đang dùng</span>
                </td>
                <td className="num dots">⋯</td>
              </tr>
              <tr>
                <td>
                  <Icon name="grip-vertical" /> 2
                </td>
                <td className="b">Mồi nhậu</td>
                <td>Món ăn</td>
                <td className="num">28</td>
                <td>
                  <span className="toggle on" />
                </td>
                <td>
                  <span className="tag s-success">Đang dùng</span>
                </td>
                <td className="num dots">⋯</td>
              </tr>
              <tr className="sel">
                <td>
                  <Icon name="grip-vertical" /> 3
                </td>
                <td>
                  <input className="input sm" defaultValue="Nướng" />
                </td>
                <td>
                  <div className="select sm">Món ăn</div>
                </td>
                <td className="num">18</td>
                <td>
                  <span className="toggle on" />
                </td>
                <td>
                  <span className="tag s-warning">Đang sửa</span>
                </td>
                <td className="num">
                  <button className="btn btn-secondary btn-sm">Lưu</button>
                </td>
              </tr>
              <tr>
                <td>
                  <Icon name="grip-vertical" /> 4
                </td>
                <td className="b">Lẩu</td>
                <td>Món ăn</td>
                <td className="num">10</td>
                <td>
                  <span className="toggle on" />
                </td>
                <td>
                  <span className="tag s-success">Đang dùng</span>
                </td>
                <td className="num dots">⋯</td>
              </tr>
              <tr>
                <td>
                  <Icon name="grip-vertical" /> 5
                </td>
                <td className="b">Hải sản</td>
                <td>Món ăn</td>
                <td className="num">14</td>
                <td>
                  <span className="toggle on" />
                </td>
                <td>
                  <span className="tag s-success">Đang dùng</span>
                </td>
                <td className="num dots">⋯</td>
              </tr>
              <tr>
                <td>
                  <Icon name="grip-vertical" /> 6
                </td>
                <td className="b">Rau – cơm</td>
                <td>Món ăn</td>
                <td className="num">10</td>
                <td>
                  <span className="toggle on" />
                </td>
                <td>
                  <span className="tag s-success">Đang dùng</span>
                </td>
                <td className="num dots">⋯</td>
              </tr>
              <tr>
                <td>
                  <Icon name="grip-vertical" /> 7
                </td>
                <td className="b">Khác</td>
                <td>Đồ dùng tại bàn</td>
                <td className="num">3</td>
                <td>
                  <span className="toggle" />
                </td>
                <td>
                  <span className="tag s-success">Đang dùng</span>
                </td>
                <td className="sm muted">Khăn lạnh, đá viên… chỉ phục vụ gọi</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div className="banner mt-4">
          <Icon name="shield-check" />
          <div className="grow">
            Quản lý ca được sửa thứ tự và tên nhóm theo quyết định của chủ quán; mỗi lần sửa ghi người sửa và giờ.
          </div>
        </div>
      </div>
    </>
  );
}
