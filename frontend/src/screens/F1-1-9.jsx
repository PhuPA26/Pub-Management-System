import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-1-9.html */
export const meta = { screen: "F1.1.9", time: "11:00" };

export default function ScreenF1_1_9() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Gói decor và danh mục vật tư</h1>
          <p className="ctx">Giá gói dùng để tính phí decor và cọc 50% trên phiếu đặt phòng VIP</p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="plus" />
            Thêm gói
          </button>
        </div>
      </header>
      <div className="content">
        <div className="split">
          <div className="list">
            <div className="li">
              <div className="t1">
                Cơ bản <span>300.000 đ</span>
              </div>
              <div className="t2">Đặt trước 4 giờ · chuẩn bị 30 phút</div>
            </div>
            <div className="li on">
              <div className="t1">
                Sinh nhật <span>800.000 đ</span>
              </div>
              <div className="t2">Đặt trước 24 giờ · chuẩn bị 60 phút</div>
            </div>
            <div className="li">
              <div className="t1">
                Sự kiện <span>1.500.000 đ</span>
              </div>
              <div className="t2">Đặt trước 48 giờ · chuẩn bị 120 phút</div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <h2>Gói Sinh nhật</h2>
              <span className="tag s-success">Đang dùng</span>
            </div>
            <div className="card-b">
              <div className="form-grid">
                <div className="field c3">
                  <label>
                    Tên gói <span className="req">*</span>
                  </label>
                  <input className="input" defaultValue="Sinh nhật" />
                </div>
                <div className="field c3">
                  <label>
                    Giá gói <span className="req">*</span>
                  </label>
                  <input className="input num" defaultValue="800.000 đ" />
                </div>
                <div className="field c3">
                  <label>
                    Đặt trước tối thiểu <span className="req">*</span>
                  </label>
                  <div className="row">
                    <input className="input num" defaultValue="24" />
                    <span className="sm muted">giờ</span>
                  </div>
                </div>
                <div className="field c3">
                  <label>
                    Thời gian chuẩn bị <span className="req">*</span>
                  </label>
                  <div className="row">
                    <input className="input num" defaultValue="60" />
                    <span className="sm muted">phút</span>
                  </div>
                </div>
                <div className="field c12">
                  <label>Nội dung gói (hiện cho khách)</label>
                  <textarea className="textarea" defaultValue="Gói cơ bản, cổng bóng, bộ chữ dán tên theo yêu cầu; bánh kem khách mang tới được bảo quản và mang ra theo giờ hẹn." />
                </div>
              </div>
              <div className="grid g2 mt-6">
                <div>
                  <div className="row between">
                    <div className="fs" style={{ margin: "0" }}>
                      <div className="fs-t">Hạng mục cho việc decor</div>
                    </div>
                    <button className="btn btn-text btn-sm">+ Thêm</button>
                  </div>
                  <div className="tbl-wrap mt-2">
                    <table className="tbl compact">
                      <tbody>
                        <tr>
                          <td>1</td>
                          <td>Khăn trải bàn, nến bàn</td>
                        </tr>
                        <tr>
                          <td>2</td>
                          <td>Bóng bay theo màu chủ đạo</td>
                        </tr>
                        <tr>
                          <td>3</td>
                          <td>Cổng bóng ở cửa phòng</td>
                        </tr>
                        <tr>
                          <td>4</td>
                          <td>Bộ chữ dán theo yêu cầu</td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                  <p className="hint mt-2">Phụ kiện thêm (ví dụ bóng số) tự thêm thành hạng mục riêng.</p>
                </div>
                <div>
                  <div className="row between">
                    <div className="fs" style={{ margin: "0" }}>
                      <div className="fs-t">Vật tư tiêu hao mỗi lần dùng</div>
                    </div>
                    <button className="btn btn-text btn-sm">+ Thêm</button>
                  </div>
                  <div className="tbl-wrap mt-2">
                    <table className="tbl compact">
                      <thead>
                        <tr>
                          <th>Vật tư kho</th>
                          <th className="num">Lượng</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr>
                          <td>Bóng bay theo màu chủ đạo (mã Bóng bay xanh dương, Bóng bay trắng…)</td>
                          <td className="num">50 cái</td>
                        </tr>
                        <tr>
                          <td>Nến bàn</td>
                          <td className="num">6 cái</td>
                        </tr>
                        <tr>
                          <td>Băng dính hai mặt</td>
                          <td className="num">1 cuộn</td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                  <p className="hint mt-2">
                    Bộ chữ dán, cổng bóng khung và khăn trải bàn là đồ dùng lại, không xuất kho.
                  </p>
                </div>
              </div>
            </div>
            <div className="card-f">
              <button className="btn btn-text">Ngừng dùng gói</button>
              <span className="grow" />
              <button className="btn btn-text">Hủy thay đổi</button>
              <button className="btn btn-primary">Lưu gói decor</button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
