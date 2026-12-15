import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-1-4.html */
export const meta = { screen: "F1.1.4", time: "20:05" };

export default function ScreenF1_1_4() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Tách bàn B06</h1>
          <p className="ctx">Order OD-20261114-039 · 5 khách · 2 khách chuyển sang bàn khác và tính riêng</p>
        </div>
      </header>
      <div className="content">
        <div className="split-r">
          <div className="card">
            <div className="card-h">
              <h3>Chọn dòng hoặc một phần số lượng để chuyển</h3>
            </div>
            <div className="card-b">
              <div className="tbl-wrap">
                <table className="tbl">
                  <thead>
                    <tr>
                      <th>Món</th>
                      <th>Trạng thái</th>
                      <th className="num">SL ở B06</th>
                      <th className="num">Chuyển sang B12</th>
                      <th className="num">Còn lại ở B06</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr className="sel">
                      <td className="b">Bia Hà Nội chai</td>
                      <td>
                        <span className="tag s-neutral">Đã phục vụ</span>
                      </td>
                      <td className="num">12</td>
                      <td className="num">
                        <span className="stepper sm">
                          <span>−</span>
                          <b>4</b>
                          <span>+</span>
                        </span>
                      </td>
                      <td className="num">8</td>
                    </tr>
                    <tr className="sel">
                      <td className="b">Lẩu thái hải sản</td>
                      <td>
                        <span className="tag s-neutral">Đã phục vụ</span>
                      </td>
                      <td className="num">1</td>
                      <td className="num">
                        <span className="stepper sm">
                          <span>−</span>
                          <b>1</b>
                          <span>+</span>
                        </span>
                      </td>
                      <td className="num">0</td>
                    </tr>
                    <tr>
                      <td className="b">Gà rang muối (nửa con)</td>
                      <td>
                        <span className="tag s-info">Đang làm</span>
                      </td>
                      <td className="num">1</td>
                      <td className="num">
                        <span className="stepper sm">
                          <span>−</span>
                          <b>0</b>
                          <span>+</span>
                        </span>
                      </td>
                      <td className="num">1</td>
                    </tr>
                    <tr>
                      <td className="b">Ngô chiên bơ</td>
                      <td>
                        <span className="tag s-success">Đã xong</span>
                      </td>
                      <td className="num">2</td>
                      <td className="num">
                        <span className="stepper sm">
                          <span>−</span>
                          <b>0</b>
                          <span>+</span>
                        </span>
                      </td>
                      <td className="num">2</td>
                    </tr>
                    <tr className="sel">
                      <td className="b">Khăn lạnh</td>
                      <td>
                        <span className="tag s-neutral">Đã phục vụ</span>
                      </td>
                      <td className="num">5</td>
                      <td className="num">
                        <span className="stepper sm">
                          <span>−</span>
                          <b>2</b>
                          <span>+</span>
                        </span>
                      </td>
                      <td className="num">3</td>
                    </tr>
                  </tbody>
                </table>
              </div>
              <div className="banner b-success mt-3">
                <Icon name="check-circle-2" />
                <div className="grow">
                  Order nguồn B06 còn 4 dòng. Không chuyển hết được mọi dòng: phải còn ít nhất một dòng ở bàn nguồn.
                </div>
              </div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <h3>Bàn đích</h3>
            </div>
            <div className="card-b stack">
              <div className="field">
                <label>
                  Bàn Trống <span className="req">*</span>
                </label>
                <div className="select">B12 · 4 chỗ · Tầng 1</div>
                <span className="hint">Chỉ hiện bàn Trống mà bạn có quyền xếp.</span>
              </div>
              <div className="field">
                <label>
                  Số khách ở bàn đích <span className="req">*</span>
                </label>
                <span className="stepper">
                  <span>−</span>
                  <b>2</b>
                  <span>+</span>
                </span>
              </div>
              <div className="divider" />
              <dl className="kv">
                <dt>Chuyển</dt>
                <dd>3 dòng · 7 phần</dd>
                <dt>Tạm tính B12</dt>
                <dd>358.000 đ</dd>
                <dt>Tạm tính còn ở B06</dt>
                <dd>584.000 đ</dd>
              </dl>
              <p className="hint">
                Phiếu bếp của dòng đã chuyển đổi số bàn thành B12. Hóa đơn tạm đã in của B06 bị hủy.
              </p>
            </div>
            <div className="card-f">
              <button className="btn btn-text">Hủy</button>
              <button className="btn btn-primary">
                <Icon name="split" />
                Tách sang B12
              </button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
