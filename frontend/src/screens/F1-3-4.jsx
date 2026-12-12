import { useState } from "react";
import { Icon, useScreen } from "../shell";

/* Chuyển từ docs/ui/giao-dien/man-hinh/F1-3-4.html.
   Lá F1.3.4: bếp trưởng lập, chủ quán duyệt (QT-TD-02). Trạng thái bản đề xuất giữ trong màn;
   khi có backend, trạng thái và lịch sử duyệt lưu ở máy chủ. */
export const meta = { screen: "F1.3.4", day: "Chủ nhật 15/11/2026", time: "09:40" };

const TT = {
  "cho-duyet": ["s-warning", "Chờ duyệt"],
  "da-duyet": ["s-success", "Hiệu lực"],
  "tu-choi": ["s-danger", "Bị từ chối"],
  nhap: ["s-neutral", "Nháp"],
};

export default function ScreenF1_3_4() {
  const { role, time } = useScreen();
  const chuQuan = role === "chuquan";
  const [tt, setTt] = useState("cho-duyet");
  const [moTuChoi, setMoTuChoi] = useState(false);
  const [lyDo, setLyDo] = useState("");
  const [ketQua, setKetQua] = useState("");
  const [tag, tenTt] = TT[tt];
  const duyet = () => { setTt("da-duyet"); setKetQua(`Đã duyệt lúc ${time}: bản 3 có hiệu lực cho order gửi từ giờ; order đã gửi giữ định mức bản 2.`); };
  const tuChoi = () => { setTt("tu-choi"); setMoTuChoi(false); setKetQua(`Đã từ chối lúc ${time}. Lý do: ${lyDo.trim()}. Bản 2 tiếp tục hiệu lực.`); };
  const rutLai = () => { setTt("nhap"); setKetQua("Đã rút lại đề xuất, bản 3 trở về nháp."); };
  const gui = () => { setTt("cho-duyet"); setKetQua(`Đã gửi chủ quán duyệt lúc ${time}.`); };
  return (
    <>
      <header className="ph">
        <div>
          <h1>Định mức món</h1>
          <p className="ctx">Lượng nguyên liệu cho một đơn vị món; dùng để giữ tồn khi gọi và trừ kho khi thanh toán</p>
        </div>
      </header>
      <div className="toolbar">
        <div className="search">
          <Icon name="search" />
          <input className="input" placeholder="Tìm món" />
        </div>
        <div className="chips">
          <span className="chip on">Tất cả</span>
          <span className="chip">
            Chờ chủ quán duyệt <span className="n">{tt === "cho-duyet" ? 1 : 0}</span>
          </span>
          <span className="chip">
            Chưa có định mức <span className="n">0</span>
          </span>
        </div>
      </div>
      <div className="content">
        <div className="split">
          <div className="list">
            <div className="li on">
              <div className="t1">
                M041 Lẩu thái hải sản <span className={"tag " + tag}>{tenTt}</span>
              </div>
              <div className="t2">{tt === "da-duyet" ? "Bản 3 hiệu lực từ 15/11" : "Bản 3 đề xuất 15/11 · bản 2 đang hiệu lực"}</div>
            </div>
            <div className="li">
              <div className="t1">
                M034 Mực nướng sa tế <span className="tag s-success">Hiệu lực</span>
              </div>
              <div className="t2">Mực ống tươi 0,3 kg …</div>
            </div>
            <div className="li">
              <div className="t1">
                M015 Ngô chiên bơ <span className="tag s-success">Hiệu lực</span>
              </div>
              <div className="t2">Ngô ngọt hạt 0,1 kg …</div>
            </div>
            <div className="li">
              <div className="t1">
                M030 Ba chỉ nướng <span className="tag s-success">Hiệu lực</span>
              </div>
              <div className="t2">Thịt ba chỉ 0,2 kg …</div>
            </div>
            <div className="li">
              <div className="t1">
                D001 Bia Hà Nội chai <span className="tag s-success">Hiệu lực</span>
              </div>
              <div className="t2">Bia Hà Nội chai 1 chai</div>
            </div>
          </div>
          <div className="card">
            <div className="card-h">
              <div>
                <h2>Lẩu thái hải sản · bản 3</h2>
                <div className="muted sm">Đơn vị món: 1 nồi · bếp trưởng lập 15/11/2026 09:30</div>
              </div>
              <span className={"tag " + tag}>{tenTt}</span>
            </div>
            <div className="card-b">
              <div className="banner b-warning">
                <Icon name="scale" />
                <div className="grow">
                  Kiểm kê 14/11 lệch tôm sú −0,6 kg (43%). Đề xuất tăng tôm từ 0,1 lên 0,12 kg / nồi theo cân thực tế 5
                  nồi.
                </div>
              </div>
              <div className="tbl-wrap mt-4">
                <table className="tbl">
                  <thead>
                    <tr>
                      <th>Nguyên liệu</th>
                      <th>Loại</th>
                      <th>ĐVT kho</th>
                      <th className="num">Bản 2 (hiệu lực)</th>
                      <th className="num">Bản 3 (đề xuất)</th>
                      <th />
                    </tr>
                  </thead>
                  <tbody>
                    <tr className="warn">
                      <td className="b">Tôm sú đông lạnh</td>
                      <td>
                        <span className="tag s-neutral nodot">Có HSD</span>
                      </td>
                      <td>kg</td>
                      <td className="num">0,10</td>
                      <td className="num edit b">0,12</td>
                      <td className="num">
                        <Icon name="x" className="ic-sm" />
                      </td>
                    </tr>
                    <tr>
                      <td className="b">Nghêu</td>
                      <td>
                        <span className="tag s-neutral nodot">Tươi</span>
                      </td>
                      <td>kg</td>
                      <td className="num">0,20</td>
                      <td className="num edit">0,20</td>
                      <td className="num">
                        <Icon name="x" className="ic-sm" />
                      </td>
                    </tr>
                    <tr>
                      <td className="b">Nấm kim châm</td>
                      <td>
                        <span className="tag s-neutral nodot">Tươi</span>
                      </td>
                      <td>kg</td>
                      <td className="num">0,15</td>
                      <td className="num edit">0,15</td>
                      <td className="num">
                        <Icon name="x" className="ic-sm" />
                      </td>
                    </tr>
                    <tr>
                      <td className="b">Cốt lẩu thái</td>
                      <td>
                        <span className="tag s-neutral nodot">Có HSD</span>
                      </td>
                      <td>gói</td>
                      <td className="num">1</td>
                      <td className="num edit">1</td>
                      <td className="num">
                        <Icon name="x" className="ic-sm" />
                      </td>
                    </tr>
                    <tr>
                      <td className="b">Rau ăn lẩu</td>
                      <td>
                        <span className="tag s-neutral nodot">Tươi</span>
                      </td>
                      <td>kg</td>
                      <td className="num">0,30</td>
                      <td className="num edit">0,30</td>
                      <td className="num">
                        <Icon name="x" className="ic-sm" />
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
              <button className="btn btn-text btn-sm mt-2">
                <Icon name="plus" />
                Thêm nguyên liệu
              </button>
              <p className="hint mt-2">
                Bản mới chỉ có hiệu lực sau khi chủ quán duyệt; order đã gửi trước đó giữ định mức cũ.
              </p>
              {ketQua && (
                <div className={"banner mt-3 " + (tt === "tu-choi" ? "b-danger" : "b-success")}>
                  <Icon name={tt === "tu-choi" ? "alert-triangle" : "check-circle-2"} />
                  <div className="grow">{ketQua}</div>
                </div>
              )}
              {chuQuan && moTuChoi && (
                <div className="field mt-3">
                  <label htmlFor="ly-do-tu-choi">Lý do từ chối <span className="req">*</span></label>
                  <textarea id="ly-do-tu-choi" className="textarea" rows={2} value={lyDo} onChange={(e) => setLyDo(e.target.value)}
                    placeholder="Ví dụ: cân lại 5 nồi nữa trước khi đổi định mức" />
                </div>
              )}
            </div>
            <div className="card-f">
              {chuQuan ? (
                tt === "cho-duyet" ? (
                  moTuChoi ? (
                    <>
                      <span className="grow" />
                      <button className="btn btn-text" onClick={() => setMoTuChoi(false)}>Hủy</button>
                      <button className="btn btn-danger-o" disabled={!lyDo.trim()} onClick={tuChoi}>Xác nhận từ chối</button>
                    </>
                  ) : (
                    <>
                      <button className="btn btn-danger-o" onClick={() => setMoTuChoi(true)}>Từ chối</button>
                      <span className="grow" />
                      <button className="btn btn-primary" onClick={duyet}>
                        <Icon name="check" />
                        Duyệt bản 3
                      </button>
                    </>
                  )
                ) : (
                  <span className="sm muted grow">Không có bản đề xuất nào chờ duyệt.</span>
                )
              ) : tt === "cho-duyet" ? (
                <>
                  <span className="sm muted grow">Đang chờ chủ quán duyệt.</span>
                  <button className="btn btn-text" onClick={rutLai}>Rút lại đề xuất</button>
                </>
              ) : tt === "da-duyet" ? (
                <span className="sm muted grow">Bản 3 đã có hiệu lực.</span>
              ) : (
                <>
                  <span className="grow" />
                  <button className="btn btn-primary" onClick={gui}>
                    <Icon name="send" />
                    Gửi chủ quán duyệt
                  </button>
                </>
              )}
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
