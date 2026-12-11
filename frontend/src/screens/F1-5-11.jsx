import { Icon } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-5-11.html */
export const meta = { screen: "F1.5.11", time: "11:50" };

export default function ScreenF1_5_11() {
  return (
    <>
      <header className="ph">
        <div>
          <h1>Phụ thu và ngày lễ</h1>
          <p className="ctx">Giảm giá tính trước, phụ thu tính trên số sau giảm; phí decor không tính phụ thu</p>
        </div>
        <div className="acts">
          <button className="btn btn-primary">Lưu phụ thu</button>
        </div>
      </header>
      <div className="content">
        <div
          className="grid stack-1200"
          style={{ gridTemplateColumns: "minmax(0,1fr) minmax(0,1.35fr)", alignItems: "start" }}
        >
          <div className="card">
            <div className="card-h">
              <h3>Phụ thu phòng riêng</h3>
              <span className="toggle on" />
            </div>
            <div className="card-b">
              <div className="form-grid">
                <div className="field c6">
                  <label>
                    Áp dụng cho khu <span className="req">*</span>
                  </label>
                  <div className="select">Phòng VIP P01–P04</div>
                </div>
                <div className="field c6">
                  <label>
                    Mức phụ thu <span className="req">*</span>
                  </label>
                  <div className="row">
                    <div className="input num">10</div>
                    <span className="sm muted">% tổng sau giảm</span>
                  </div>
                </div>
              </div>
              <div className="banner mt-4">
                <Icon name="calculator" />
                <div className="grow">Áp thử phòng P02 ngày 15/11: 10% × (4.200.000 − 130.000) = 407.000 đ.</div>
              </div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <h3>Ngày lễ</h3>
              <button className="btn btn-secondary btn-sm">
                <Icon name="plus" />
                Thêm ngày lễ
              </button>
            </div>
            <div className="card-b">
              <div className="tbl-wrap">
                <table className="tbl">
                  <thead>
                    <tr>
                      <th>Ngày</th>
                      <th>Tên</th>
                      <th className="num">Phụ thu</th>
                      <th>Phạm vi</th>
                      <th />
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td>24/12/2026</td>
                      <td>Giáng sinh</td>
                      <td className="num">5%</td>
                      <td>Mọi khu</td>
                      <td className="num dots">⋯</td>
                    </tr>
                    <tr>
                      <td>31/12/2026</td>
                      <td>Giao thừa dương lịch</td>
                      <td className="num">10%</td>
                      <td>Mọi khu</td>
                      <td className="num dots">⋯</td>
                    </tr>
                    <tr>
                      <td>01/01/2027</td>
                      <td>Tết Dương lịch</td>
                      <td className="num">10%</td>
                      <td>Mọi khu</td>
                      <td className="num dots">⋯</td>
                    </tr>
                    <tr className="new">
                      <td>
                        <div className="input sm">
                          <span className="ph-t">dd/MM/yyyy</span>
                        </div>
                      </td>
                      <td>
                        <div className="input sm">
                          <span className="ph-t">Tên ngày lễ</span>
                        </div>
                      </td>
                      <td className="num">
                        <div className="input sm num">0 %</div>
                      </td>
                      <td>
                        <div className="select sm">Mọi khu</div>
                      </td>
                      <td />
                    </tr>
                    <tr className="off">
                      <td>02/09/2026</td>
                      <td>Quốc khánh</td>
                      <td className="num">10%</td>
                      <td>Mọi khu</td>
                      <td className="sm">Đã qua</td>
                    </tr>
                  </tbody>
                </table>
              </div>
              <p className="hint mt-2">Phòng VIP vào ngày lễ chịu cả hai phụ thu.</p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
