import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { khach } from "../api/client";
import { useApi } from "../api/useApi";
import { Icon, useNgayKd } from "../shell";
import { nenMon } from "../shell/khach";
import { congNgay, tien } from "../shell/tien";
import "./TrangChu.css";

export const meta = { frame: "site", api: true };

/* Giờ đến trong giờ mở cửa, mỗi 30 phút, muộn nhất 22:30 (giống F1.8.4) */
const GIO = Array.from({ length: 26 }, (_, i) => String(10 + Math.floor(i / 2)).padStart(2, "0") + (i % 2 ? ":30" : ":00"));

const coAnh = (m) => (nenMon(m).backgroundImage ? 1 : 0);

export default function TrangChu() {
  const navigate = useNavigate();
  const [datNhanh, setDatNhanh] = useState({ ngay: "", gio: "19:00", soKhach: 6, khu: "Sân" });
  const homNay = useNgayKd();
  const ngayDat = datNhanh.ngay || (homNay ? congNgay(homNay, 1) : "");
  const td = useApi(() => khach.get("/app-khach/thuc-don"), []);
  /* Chưa có danh sách bán chạy (quán mới mở, ít ngày số liệu): hiện vài món đang bán, ưu tiên món có ảnh */
  const banChay = td.data ? td.data.banChay : [];
  const mon = banChay.length ? banChay.slice(0, 6) : td.data ? td.data.nhom.flatMap((n) => n.mon.filter((m) => m.conBan)).sort((a, b) => coAnh(b) - coAnh(a)).slice(0, 6) : [];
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
            <h2 className="sec-title">{banChay.length ? "Bán chạy nhất gần đây" : "Món ngon của quán"}</h2>
            <p className="sec-lead">{banChay.length ? "Những món khách gọi nhiều nhất, tính từ số phần bán ra." : "Vài món trong thực đơn hôm nay."}</p>
          </div>
          <div className="foods">
            {mon.map((m) => (
              <article className="food-card" key={m.id}>
                <div className="photo" style={nenMon(m)}>{m.banChay && <span className="tag nodot">{m.banChay}</span>}</div>
                <div className="fc-b">
                  <h3>{m.ten}</h3>
                  <p>{m.moTa}</p>
                  <div className="fc-f"><span className="price">{tien(m.gia)}</span><span className="muted sm">/ {m.donViBan}</span></div>
                </div>
              </article>
            ))}
            {td.error && <p className="muted">Chưa tải được thực đơn. Vui lòng thử lại sau.</p>}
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
              Thẻ thành viên minh họa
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
                navigate("/man-hinh/F1-8-4", { state: { ...datNhanh, ngay: ngayDat } });
              }}
            >
              <div className="field">
                <label htmlFor="dn-ngay">Ngày</label>
                <input id="dn-ngay" className="input" type="date" min={homNay || undefined} value={ngayDat} onChange={(e) => setDatNhanh((d) => ({ ...d, ngay: e.target.value }))} />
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
      <a className="float-call" href="tel:0123456789" aria-label="Gọi đặt bàn 0123 456 789">
        <Icon name="phone-call" />
        <span>0123 456 789</span>
      </a>
    </>
  );
}
