import { useState } from "react";
import { Link } from "react-router-dom";
import { BFD as L, BRANCHES as B, DEVICES as D, ROLES, screenPath } from "../data/bfd";
import "./KiemTraBfd.css";

/* Bảng đối chiếu 78 lá BFD với màn hình – tài liệu nội bộ của nhóm, không thuộc giao diện hệ thống */
const devShort = { desktop: "Máy tính", tablet: "Máy tính bảng", kds: "Màn bếp/bar", mobile: "Điện thoại khách" };
const count = (f) => L.filter(f).length;
const rolesOf = (c) => {
  if (/^F1\.8\.[1-5]$/.test(c)) return "Khách (trang ngoài)";
  if (c === "F1.0.1") return "Mọi nhân viên";
  if (c === "F1.6.6") return "Máy chấm công";
  return Object.keys(ROLES).filter((k) => ROLES[k].leaves.includes(c)).map((k) => ROLES[k].label).join(", ");
};
const BFD_DOC = "https://github.com/PhuPA26/Pub-Management-System/blob/main/docs/survey/bfd-phan-ra-chuc-nang.md";

function Chips({ items, value, onChange }) {
  return (
    <div className="chips">
      {items.map(([v, label, n]) => (
        <span key={v} className={"chip" + (value === v ? " on" : "")} onClick={() => onChange(v)}>
          {label}{n != null && <>{" "}<span className="n">{n}</span></>}
        </span>
      ))}
    </div>
  );
}

export default function KiemTraBfd() {
  const [dev, setDev] = useState("all");
  const [mem, setMem] = useState("all");
  const kpis = [
    [L.length, "màn hình = số lá BFD"],
    [B.length, "nhánh cấp 2"],
    [count((x) => /^F1\.[1-4]\./.test(x.c)), "màn của TV1 (F1.1–F1.4)"],
    [count((x) => /^F1\.[5-8]\./.test(x.c)), "màn của TV2 (F1.5–F1.8)"],
    [count((x) => /^F1\.0\./.test(x.c)), "màn quản trị dùng chung"],
  ];

  return (
    <div className="pg-kiem-tra-bfd">
      <header className="hero">
        <div className="wrap">
          <div className="cap" style={{ opacity: ".75", textTransform: "uppercase", letterSpacing: ".06em", fontWeight: "700" }}>
            Tài liệu nội bộ của nhóm · không thuộc giao diện hệ thống
          </div>
          <h1>Bảng đối chiếu BFD với màn hình</h1>
          <p>
            Mỗi chức năng lá <b>F1.x.y</b> trong{" "}
            <a style={{ color: "var(--accent-500)" }} href={BFD_DOC} target="_blank" rel="noreferrer">bfd-phan-ra-chuc-nang.md</a>{" "}
            là đúng một màn hình của hệ thống. Bấm tên màn để mở; hệ thống tự đăng nhập bằng tài khoản có quyền dùng màn đó.
            Đối chiếu nội dung màn với cột "Nội dung chính trên form" của BFD. Muốn đi theo đúng luồng người dùng thì bắt
            đầu từ <Link style={{ color: "var(--accent-500)" }} to="/">trang chủ</Link> rồi đăng nhập.
          </p>
          <div className="kpis">
            {kpis.map(([n, t]) => <div key={t}><b>{n}</b>{t}</div>)}
          </div>
        </div>
      </header>

      <div className="wrap" style={{ paddingTop: 0 }}>
        <div className="filters">
          <div className="row wrap between">
            <Chips
              value={dev}
              onChange={setDev}
              items={[["all", "Mọi thiết bị"], ...Object.keys(D).map((k) => [k, devShort[k], count((x) => x.d === k)])]}
            />
            <Chips value={mem} onChange={setMem} items={[["all", "Cả nhóm"], ["Chung", "Chung"], ["TV1", "TV1"], ["TV2", "TV2"]]} />
          </div>
        </div>
        <div>
          {B.map((b) => {
            if (mem !== "all" && b.m !== mem) return null;
            const leaves = L.filter((x) => x.c.startsWith(b.c + ".") && (dev === "all" || x.d === dev));
            if (!leaves.length) return null;
            return (
              <section className="branch" key={b.c}>
                <div className="branch-h">
                  <span className="cd">{b.c}</span>
                  <h2>{b.n}</h2>
                  <span className="tag s-brand nodot">{b.m}</span>
                  <span className="muted sm">{leaves.length} màn</span>
                </div>
                <div className="tbl-wrap">
                  <table className="tbl">
                    <thead>
                      <tr>
                        <th style={{ width: "90px" }}>Mã lá</th>
                        <th>Màn hình (form)</th>
                        <th style={{ width: "130px" }}>Loại form</th>
                        <th>Người dùng</th>
                        <th style={{ width: "220px" }}>Mở bằng tài khoản</th>
                        <th style={{ width: "230px" }}>Quy tắc, yêu cầu</th>
                      </tr>
                    </thead>
                    <tbody>
                      {leaves.map((x) => (
                        <tr className="leaf" key={x.c}>
                          <td className="b">{x.c}</td>
                          <td><Link to={screenPath(x.c)}>{x.n}</Link></td>
                          <td><span className="tag s-neutral nodot">{x.t}</span></td>
                          <td className="sm">{x.u}</td>
                          <td className="sm">{rolesOf(x.c)}</td>
                          <td className="cap muted">{x.r}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </section>
            );
          })}
        </div>
      </div>
    </div>
  );
}
