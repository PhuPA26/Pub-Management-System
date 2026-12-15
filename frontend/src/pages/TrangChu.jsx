import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Icon } from "../shell";
import "./TrangChu.css";

/* Chuyển từ docs/ui/giao-dien/index.html */
export const meta = { frame: "site" };

/* Giờ đến trong giờ mở cửa, mỗi 30 phút, muộn nhất 22:30 (giống F1.8.4) */
const GIO = Array.from({ length: 26 }, (_, i) => String(10 + Math.floor(i / 2)).padStart(2, "0") + (i % 2 ? ":30" : ":00"));

export default function TrangChu() {
  const navigate = useNavigate();
  const [datNhanh, setDatNhanh] = useState({ ngay: "2026-11-21", gio: "19:00", soKhach: 6, khu: "Sân" });
  return (
    <>
      <section className="hero">
        <div className="site-in">
          <span className="hero-kicker">
            <Icon name="sparkles" />
            Quán nhậu bia tươi · Từ 2016
          </span>
          <h1>
            Bia tươi mát lạnh <em>mồi ngon đậm vị quê</em>
          </h1>
          <p>
            Cốc bia hơi vàng óng, bọt trắng mịn, đĩa nem chua rán vừa ra lò và những câu chuyện chẳng muốn dứt. Sông Quê
            là chỗ anh em tan ca ghé lại.
          </p>
          <div className="hero-cta">
            <Link className="btn btn-primary btn-xl" to="/man-hinh/F1-8-4">
              <Icon name="calendar-check" />
              Đặt bàn ngay
            </Link>{" "}
            <Link className="btn btn-ghost-w btn-xl" to="/thuc-don">
              <Icon name="book-open" />
              Xem thực đơn
            </Link>
          </div>
        </div>
        <div className="hero-info">
          <div className="site-in">
            <div className="hi">
              <Icon name="clock-3" />
              <div>
                <b>10:00 – 24:00</b>
                <span>Mở cửa tất cả các ngày</span>
              </div>
            </div>
            <div className="hi">
              <Icon name="map-pin" />
              <div>
                <b>Số 18 đường Ven Sông</b>
                <span>Phường Bến Quê</span>
              </div>
            </div>
            <div className="hi">
              <Icon name="armchair" />
              <div>
                <b>150 chỗ ngồi</b>
                <span>Tầng 1, sân, 4 phòng VIP</span>
              </div>
            </div>
            <div className="hi">
              <Icon name="phone-call" />
              <div>
                <b>0123 456 789</b>
                <span>Hotline đặt bàn</span>
              </div>
            </div>
          </div>
        </div>
      </section>
      <section className="sec sec-cream" id="gioi-thieu">
        <div className="site-in about">
          <div className="about-pics">
            <div
              className="photo"
              style={{
                backgroundImage:
                  "url('https://images.unsplash.com/photo-1535958636474-b021ee887b13?w=1000&q=70&auto=format&fit=crop')",
              }}
            />
            <div
              className="photo"
              style={{
                backgroundImage:
                  "url('https://images.unsplash.com/photo-1608270586620-248524c67de9?w=800&q=70&auto=format&fit=crop')",
              }}
            />
            <div className="about-badge">
              <b>10 năm</b>
              giữ vị bia tươi
            </div>
          </div>
          <div>
            <div className="eyebrow">Về Sông Quê</div>
            <h2 className="sec-title">Chất lượng làm nên thương hiệu</h2>
            <p className="sec-lead">
              Bia tươi nhập trong ngày, giữ lạnh đúng độ, rót cốc nào ra cốc đó. Mồi nhậu nấu từ nguyên liệu chợ sáng:
              thịt, mực, hải sản tươi chỉ bán trong ngày, hết là báo hết chứ không để qua đêm.
            </p>
            <p className="sec-lead">
              Không gian mộc mạc, rộng rãi, có sân vườn thoáng cho nhóm bạn và phòng riêng tầng 2 cho tiệc sinh nhật,
              liên hoan công ty.
            </p>
            <div className="stats">
              <div>
                <b>30</b>
                <span>bàn và phòng</span>
              </div>
              <div>
                <b>110</b>
                <span>món ăn và đồ uống</span>
              </div>
              <div>
                <b>12'</b>
                <span>món ra trung bình</span>
              </div>
            </div>
            <div className="row mt-6" style={{ gap: "12px" }}>
              <Link className="btn btn-primary btn-lg" to="/man-hinh/F1-8-4">
                Đặt bàn
              </Link>
              <a className="btn btn-secondary btn-lg" href="#khong-gian">
                Xem không gian
              </a>
            </div>
          </div>
        </div>
      </section>
      <section className="sec" id="mon-dac-trung">
        <div className="site-in">
          <div className="center-h">
            <div className="eyebrow">Món nhậu làm nên tên tuổi</div>
            <h2 className="sec-title">Bán chạy nhất 30 ngày qua</h2>
            <p className="sec-lead">Những món khách gọi nhiều nhất, xếp theo số phần bán ra trong 30 ngày gần nhất.</p>
          </div>
          <div className="foods">
            <article className="food-card">
              <div
                className="photo"
                style={{
                  backgroundImage:
                    "url('https://images.unsplash.com/photo-1626082927389-6cd097cdc6ec?w=800&q=70&auto=format&fit=crop')",
                }}
              >
                <span className="tag nodot">Top 1 món ăn</span>
              </div>
              <div className="fc-b">
                <h3>Nem chua rán</h3>
                <p>
                  Nem chua Thanh Hóa chiên giòn vàng, chấm tương ớt, ăn kèm dưa chuột. Món gọi đầu tiên của mọi cuộc
                  nhậu.
                </p>
                <div className="fc-f">
                  <span className="price">65.000 đ</span>
                  <span className="muted sm">/ đĩa</span>
                </div>
              </div>
            </article>
            <article className="food-card">
              <div
                className="photo"
                style={{
                  backgroundImage:
                    "url('https://images.unsplash.com/photo-1559847844-5315695dadae?w=800&q=70&auto=format&fit=crop')",
                }}
              >
                <span className="tag nodot">Bán chạy nhất nhóm Lẩu</span>
              </div>
              <div className="fc-b">
                <h3>Lẩu thái hải sản</h3>
                <p>Nước lẩu chua cay sả ớt, tôm, mực, nghêu tươi, nấm và rau ăn kèm. Nồi đủ cho 4 người.</p>
                <div className="fc-f">
                  <span className="price">280.000 đ</span>
                  <span className="muted sm">/ nồi</span>
                </div>
              </div>
            </article>
            <article className="food-card">
              <div
                className="photo"
                style={{
                  backgroundImage:
                    "url('https://images.unsplash.com/photo-1569058242253-92a9c755a0ec?w=800&q=70&auto=format&fit=crop')",
                }}
              >
                <span className="tag nodot">Cứ 10 bàn có 3 bàn gọi</span>
              </div>
              <div className="fc-b">
                <h3>Gà rang muối (nửa con)</h3>
                <p>Nửa con gà ta rang muối lá chanh, da giòn, thịt chắc, đậm vị. Gọi kèm bia hơi là hết sảy.</p>
                <div className="fc-f">
                  <span className="price">180.000 đ</span>
                  <span className="muted sm">/ đĩa</span>
                </div>
              </div>
            </article>
            <article className="food-card">
              <div
                className="photo"
                style={{
                  backgroundImage:
                    "url('https://images.unsplash.com/photo-1558030006-450675393462?w=800&q=70&auto=format&fit=crop')",
                }}
              >
                <span className="tag nodot">Top 3 món ăn</span>
              </div>
              <div className="fc-b">
                <h3>Ba chỉ nướng</h3>
                <p>Ba chỉ ướp mắc khén nướng than hoa, cháy cạnh thơm lừng, cuốn rau rừng chấm chẳm chéo.</p>
                <div className="fc-f">
                  <span className="price">120.000 đ</span>
                  <span className="muted sm">/ đĩa</span>
                </div>
              </div>
            </article>
            <article className="food-card">
              <div
                className="photo"
                style={{
                  backgroundImage:
                    "url('https://images.unsplash.com/photo-1544025162-d76694265947?w=800&q=70&auto=format&fit=crop')",
                }}
              >
                <span className="tag nodot">Cứ 10 bàn có 2 bàn gọi</span>
              </div>
              <div className="fc-b">
                <h3>Mực nướng sa tế</h3>
                <p>Mực ống tươi trong ngày, phết sa tế nướng lửa lớn. Mỗi ngày chỉ nhập có hạn, hết là hết.</p>
                <div className="fc-f">
                  <span className="price">150.000 đ</span>
                  <span className="muted sm">/ đĩa</span>
                </div>
              </div>
            </article>
            <article className="food-card">
              <div
                className="photo"
                style={{
                  backgroundImage:
                    "url('https://images.unsplash.com/photo-1600788886242-5c96aabe3757?w=800&q=70&auto=format&fit=crop')",
                }}
              >
                <span className="tag nodot">Top 1 đồ uống</span>
              </div>
              <div className="fc-b">
                <h3>Bia hơi</h3>
                <p>Bia hơi nhập mỗi sáng, giữ lạnh 2–4 độ, rót cốc vại bọt mịn. Bán theo cốc hoặc tháp 3 lít.</p>
                <div className="fc-f">
                  <span className="price">15.000 đ</span>
                  <span className="muted sm">/ cốc</span>
                </div>
              </div>
            </article>
          </div>
          <div className="center-h mt-6">
            <Link className="btn btn-secondary btn-lg" to="/thuc-don">
              Xem toàn bộ thực đơn
              <Icon name="arrow-right" />
            </Link>
          </div>
        </div>
      </section>
      <section className="sec sec-cream" id="khong-gian">
        <div className="site-in">
          <div className="eyebrow">Không gian</div>
          <h2 className="sec-title">Ba khu, đủ kiểu cuộc vui</h2>
          <div className="spaces">
            <div
              className="space"
              style={{
                backgroundImage:
                  "url('https://images.unsplash.com/photo-1559339352-11d035aa65de?w=1200&q=70&auto=format&fit=crop')",
              }}
            >
              <div>
                <span className="tag nodot">10 bàn</span>
                <h3>Sân</h3>
                <p>Ngồi ngoài trời mát mẻ, hợp nhóm bạn đông, xem bóng đá màn hình lớn mỗi cuối tuần.</p>
              </div>
            </div>
            <div
              className="space"
              style={{
                backgroundImage:
                  "url('https://images.unsplash.com/photo-1552566626-52f8b828add9?w=900&q=70&auto=format&fit=crop')",
              }}
            >
              <div>
                <span className="tag nodot">16 bàn</span>
                <h3>Tầng 1</h3>
                <p>Sảnh chung có điều hòa, gần quầy bia, phục vụ nhanh.</p>
              </div>
            </div>
            <div
              className="space"
              style={{
                backgroundImage:
                  "url('https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=900&q=70&auto=format&fit=crop')",
              }}
            >
              <div>
                <span className="tag nodot">4 phòng VIP</span>
                <h3>Phòng riêng tầng 2</h3>
                <p>10–12 khách mỗi phòng. Nhận trang trí sinh nhật, sự kiện theo gói.</p>
              </div>
            </div>
          </div>
        </div>
      </section>
      <section className="sec sec-dark" id="thanh-vien">
        <div className="site-in club">
          <div>
            <div className="eyebrow">Sông Quê Club</div>
            <h2 className="sec-title">Ghé càng nhiều, ưu đãi càng lớn</h2>
            <p className="sec-lead">
              Muốn tích điểm thì đăng ký thành viên bằng số điện thoại và mật khẩu, rồi đưa mã QR cho thu ngân mỗi lần
              thanh toán để tích điểm và dùng voucher.
            </p>
            <div className="perks">
              <div className="perk">
                <Icon name="coins" />
                <b>Tích điểm mọi hóa đơn</b>
                <span>10.000 đ được 1 điểm, 100 điểm đổi voucher 50.000 đ</span>
              </div>
              <div className="perk">
                <Icon name="cake" />
                <b>Quà tháng sinh nhật</b>
                <span>Voucher giảm 15% dùng trong cả tháng sinh</span>
              </div>
              <div className="perk">
                <Icon name="award" />
                <b>Hạng Bạc, Vàng</b>
                <span>Lên hạng nhận quà, có ưu đãi riêng cho khách quen</span>
              </div>
              <div className="perk">
                <Icon name="qr-code" />
                <b>Gọi món tại bàn</b>
                <span>Quét mã QR trên bàn để gọi thêm món, gọi thanh toán</span>
              </div>
            </div>
            <div className="row mt-6" style={{ gap: "12px", flexWrap: "wrap" }}>
              <Link className="btn btn-primary btn-lg" to="/man-hinh/F1-8-1">
                Đăng ký thành viên
              </Link>
              <Link className="btn btn-ghost-w btn-lg" to="/man-hinh/F1-8-1#dang-nhap">
                Tôi đã có tài khoản
              </Link>
            </div>
          </div>
          <div className="club-card">
            <div className="row between">
              <span className="logo-word">Sông Quê</span>
              <span className="tag nodot" style={{ background: "var(--accent-500)", color: "var(--brand-700)" }}>
                Club
              </span>
            </div>
            <div className="lv mt-6">Hạng Bạc</div>
            <div className="sm" style={{ opacity: ".8" }}>
              Nguyễn Quang Huy · 0912 ••• 678
            </div>
            <div className="row between mt-4 sm">
              <span>Chi tiêu 12 tháng</span>
              <b>7.850.000 đ</b>
            </div>
            <div className="progress mt-2" style={{ background: "rgba(255,255,255,.15)" }}>
              <i style={{ width: "39%", background: "var(--accent-500)" }} />
            </div>
            <div className="row between mt-4">
              <div>
                <div className="cap" style={{ opacity: ".7" }}>
                  Điểm
                </div>
                <b style={{ fontSize: "24px" }}>270</b>
              </div>
              <div>
                <div className="cap" style={{ opacity: ".7" }}>
                  Voucher
                </div>
                <b style={{ fontSize: "24px" }}>3</b>
              </div>
              <div className="qr" style={{ width: "74px", height: "74px", borderWidth: "5px" }} />
            </div>
          </div>
        </div>
      </section>
      <section className="sec">
        <div className="site-in">
          <div className="book">
            <div>
              <h2>Đặt bàn trước, khỏi phải chờ</h2>
              <p className="mt-2" style={{ color: "var(--brand-700)" }}>
                Không cần đăng nhập. Quán gọi lại xác nhận trong 15 phút.
              </p>
            </div>
            <form
              className="book-form"
              onSubmit={(e) => {
                e.preventDefault();
                navigate("/man-hinh/F1-8-4", { state: datNhanh });
              }}
            >
              <div className="field">
                <label htmlFor="dn-ngay">Ngày</label>
                <input id="dn-ngay" className="input" type="date" min="2026-11-14" value={datNhanh.ngay} onChange={(e) => setDatNhanh((d) => ({ ...d, ngay: e.target.value }))} />
              </div>
              <div className="field">
                <label htmlFor="dn-gio">Giờ</label>
                <select id="dn-gio" className="input" value={datNhanh.gio} onChange={(e) => setDatNhanh((d) => ({ ...d, gio: e.target.value }))}>
                  {GIO.map((g) => <option key={g}>{g}</option>)}
                </select>
              </div>
              <div className="field">
                <label htmlFor="dn-khach">Số khách</label>
                <select id="dn-khach" className="input" value={datNhanh.soKhach} onChange={(e) => setDatNhanh((d) => ({ ...d, soKhach: +e.target.value }))}>
                  {Array.from({ length: 19 }, (_, i) => i + 2).map((n) => <option key={n} value={n}>{n} người</option>)}
                </select>
              </div>
              <div className="field">
                <label htmlFor="dn-khu">Khu vực</label>
                <select id="dn-khu" className="input" value={datNhanh.khu} onChange={(e) => setDatNhanh((d) => ({ ...d, khu: e.target.value }))}>
                  {["Tầng 1", "Sân", "Phòng VIP", "Quán xếp giúp"].map((k) => <option key={k}>{k}</option>)}
                </select>
              </div>
              <button className="btn btn-lg" type="submit">
                Tiếp tục
                <Icon name="arrow-right" />
              </button>
            </form>
          </div>
        </div>
      </section>
      <a className="float-call" href="tel:0123456789">
        <Icon name="phone-call" />
        0123 456 789
      </a>
    </>
  );
}
