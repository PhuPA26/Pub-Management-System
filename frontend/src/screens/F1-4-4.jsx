import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-4-4.html */
export const meta = { screen: "F1.4.4", time: "08:12" };

export default function ScreenF1_4_4() {
  return (
    <>
      <header className="ph">
        <div>
          <div className="breadcrumb">
            Phiếu nhập kho › <b>PN-20261114-02</b>
          </div>
          <h1 className="mt-2">Phiếu nhập kho · Đồ uống</h1>
          <p className="ctx">Hàng không đạt trả ngay khi giao, không nhập</p>
        </div>
        <div className="acts">
          <span className="tag s-warning">Nháp</span>
        </div>
      </header>
      <div className="content stack-lg">
        <div className="banner b-danger">
          <Icon name="alert-circle" />
          <div className="grow">
            <b>Còn 1 mục cần sửa:</b> dòng Coca-Cola lon thiếu hạn sử dụng. Hàng có hạn sử dụng phải có mã lô và hạn
            dùng.
          </div>
        </div>
        <div className="card">
          <div className="doc-meta">
            <div>
              <div className="k">Số phiếu</div>
              <div className="v">PN-20261114-02</div>
            </div>
            <div className="field">
              <label>
                Nhà cung cấp <span className="req">*</span>
              </label>
              <div className="select">Đại lý bia Minh Phát</div>
            </div>
            <div>
              <div className="k">Ngày giờ nhập</div>
              <div className="v">14/11/2026 08:10</div>
            </div>
            <div>
              <div className="k">Người lập</div>
              <div className="v">Vũ Văn Hải</div>
            </div>
            <div className="field">
              <label>Từ đề nghị</label>
              <div className="select">
                <span className="ph-t">Không</span>
              </div>
            </div>
          </div>
          <div className="card-b" style={{ paddingTop: "0" }}>
            <div className="tbl-wrap">
              <table className="tbl">
                <thead>
                  <tr>
                    <th>Nguyên liệu</th>
                    <th>Loại</th>
                    <th>ĐVT nhập</th>
                    <th className="num">SL giao</th>
                    <th className="num">SL trả lại</th>
                    <th className="num">SL nhập</th>
                    <th className="num">Theo ĐVT kho</th>
                    <th>Mã lô</th>
                    <th>Hạn sử dụng</th>
                    <th className="num">Đơn giá</th>
                    <th className="num">Thành tiền</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td className="b">Bia Hà Nội chai 450 ml</td>
                    <td>Có HSD</td>
                    <td>két</td>
                    <td className="num">5</td>
                    <td className="num">0</td>
                    <td className="num">5</td>
                    <td className="num">120 chai</td>
                    <td>BHN-261114</td>
                    <td>05/10/2027</td>
                    <td className="num">300.000 đ</td>
                    <td className="num">1.500.000 đ</td>
                  </tr>
                  <tr className="bad">
                    <td className="b">Coca-Cola lon</td>
                    <td>Có HSD</td>
                    <td>thùng</td>
                    <td className="num">2</td>
                    <td className="num">0</td>
                    <td className="num">2</td>
                    <td className="num">48 lon</td>
                    <td>
                      <div className="input sm">COC-261114</div>
                    </td>
                    <td>
                      <div className="input sm err">
                        <span className="ph-t">dd/MM/yyyy</span>
                      </div>
                      <span className="sub danger-t">Nhập hạn sử dụng</span>
                    </td>
                    <td className="num">220.000 đ</td>
                    <td className="num">440.000 đ</td>
                  </tr>
                  <tr className="new">
                    <td colSpan="11">
                      <button className="btn btn-text btn-sm">
                        <Icon name="plus" />
                        Thêm dòng nhập
                      </button>
                    </td>
                  </tr>
                </tbody>
                <tfoot>
                  <tr>
                    <td colSpan="10">Tổng giá trị nhập</td>
                    <td className="num">1.940.000 đ</td>
                  </tr>
                </tfoot>
              </table>
            </div>
            <div className="grid g2 mt-4">
              <div className="card">
                <div className="card-b">
                  <h4>Giá vốn bình quân sau nhập</h4>
                  <p className="sm mt-2">
                    Bia Hà Nội: (10 × 290.000 + 5 × 300.000) ÷ 15 = <b>293.333 đ / két</b> ≈ 12.222 đ / chai.
                  </p>
                </div>
              </div>
              <div className="card">
                <div className="card-b">
                  <h4>Bếp, bar xác nhận đã nhận hàng</h4>
                  <p className="sm mt-2">
                    <span className="tag s-warning">Chờ xác nhận</span> Pha chế ca A xác nhận trong ngày sau khi kiểm
                    hàng tại quầy bar.
                  </p>
                </div>
              </div>
            </div>
          </div>
          <div className="card-f">
            <button className="btn btn-text">Xóa nháp</button>
            <button className="btn btn-secondary">Lưu nháp</button>
            <button className="btn btn-primary">
              <Icon name="save" />
              Lưu phiếu nhập
            </button>
          </div>
        </div>
      </div>
    </>
  );
}
