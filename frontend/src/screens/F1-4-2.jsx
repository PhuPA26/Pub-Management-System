import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-4-2.html */
export const meta = { screen: "F1.4.2", time: "09:20" };

export default function ScreenF1_4_2() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Nhà cung cấp</h1>
          <p className="ctx">Nhà cung cấp đang giao hàng cho quán và điều kiện giao nhận</p>
        </div>
        <div className="acts">
          <button className="btn btn-secondary">
            <Icon name="plus" />
            Thêm nhà cung cấp
          </button>
        </div>
      </header>
      <div className="toolbar">
        <div className="search">
          <Icon name="search" />
          <input className="input" placeholder="Tìm tên, số điện thoại, mặt hàng" />
        </div>
      </div>
      <div className="content">
        <div className="split">
          <div className="list">
            <div className="li">
              <div className="t1">Mối hàng tươi chợ Long Biên</div>
              <div className="t2">Mực, thịt, nghêu, rau · giao 07:00–07:45</div>
            </div>
            <div className="li on">
              <div className="t1">Đại lý bia Minh Phát</div>
              <div className="t2">Bia Hà Nội, Coca-Cola · giao 08:00</div>
            </div>
            <div className="li">
              <div className="t1">Kho đông lạnh Hải Hà</div>
              <div className="t2">Tôm sú, ngô ngọt · giao theo đơn</div>
            </div>
            <div className="li">
              <div className="t1">Cửa hàng đồ tiệc An Vui</div>
              <div className="t2">Bóng bay, nến, băng dính</div>
            </div>
            <div className="li">
              <div className="t1 muted">
                Đại lý nước đá Hòa Bình <span className="tag s-neutral">Ngừng giao dịch</span>
              </div>
              <div className="t2">Đá viên</div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <h2>Đại lý bia Minh Phát</h2>
              <span className="tag s-success">Đang giao dịch</span>
            </div>
            <div className="card-b">
              <div className="form-grid">
                <div className="field c6">
                  <label>
                    Tên nhà cung cấp <span className="req">*</span>
                  </label>
                  <input className="input" defaultValue="Đại lý bia Minh Phát" />
                </div>
                <div className="field c6">
                  <label>Người liên hệ</label>
                  <input className="input" defaultValue="Anh Phát" />
                </div>
                <div className="field c4">
                  <label>
                    Số điện thoại <span className="req">*</span>
                  </label>
                  <input className="input" defaultValue="09xx xxx 118" />
                </div>
                <div className="field c8">
                  <label>Địa chỉ</label>
                  <input className="input" defaultValue="Đường Nguyễn Văn Cừ, Long Biên, Hà Nội" />
                </div>
                <div className="field c12">
                  <label>Mặt hàng cung cấp</label>
                  <div className="chips">
                    <span className="chip on">Bia Hà Nội chai 450 ml ✕</span>
                    <span className="chip on">Coca-Cola lon ✕</span>
                    <span className="chip">+ Thêm nguyên liệu</span>
                  </div>
                </div>
                <div className="field c12">
                  <label>Ghi chú</label>
                  <textarea className="textarea" defaultValue="Đặt trước 17:00 giao sáng hôm sau. Đổi hàng cận hạn trong 7 ngày." />
                </div>
              </div>
              <h3 className="mt-6">Phiếu gần nhất</h3>
              <div className="tbl-wrap mt-2">
                <table className="tbl compact">
                  <thead>
                    <tr>
                      <th>Số phiếu</th>
                      <th>Ngày</th>
                      <th>Loại</th>
                      <th className="num">Giá trị</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td>PN-20261114-02</td>
                      <td>14/11/2026 08:10</td>
                      <td>Phiếu nhập</td>
                      <td className="num">1.940.000 đ</td>
                    </tr>
                    <tr>
                      <td>PN-20261107-02</td>
                      <td>07/11/2026 08:05</td>
                      <td>Phiếu nhập</td>
                      <td className="num">3.120.000 đ</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
            <div className="card-f">
              <button className="btn btn-text">Ngừng giao dịch</button>
              <span className="grow" />
              <button className="btn btn-primary">Lưu nhà cung cấp</button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
