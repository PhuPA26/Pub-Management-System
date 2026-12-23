import { useEffect } from "react";
import { Navigate, Route, Routes, useLocation, useParams } from "react-router-dom";
import { useGlobalBehaviors } from "./shell/behaviors";
import ChanLoi from "./shell/ChanLoi";
import SiteFrame from "./shell/SiteFrame";
import ScreenPage from "./shell/ScreenPage";
import TrangChu, { meta as trangChuMeta } from "./pages/TrangChu";
import ThucDon, { meta as thucDonMeta } from "./pages/ThucDon";
import MonAn from "./pages/MonAn";
import KiemTraBfd from "./pages/KiemTraBfd";
import NotFound from "./pages/NotFound";

function Titled({ title, children }) {
  useEffect(() => { document.title = title; }, [title]);
  return children;
}

/* Giữ đường dẫn cũ của bản HTML: /man-hinh/F1-1-1.html → /man-hinh/F1-1-1 */
function OldScreenLink() {
  const { file } = useParams();
  return <Navigate to={"/man-hinh/" + file.replace(/\.html$/, "")} replace />;
}

export default function App() {
  useGlobalBehaviors();
  const { pathname } = useLocation();
  return (
    <ChanLoi key={pathname}><Routes>
      <Route path="/" element={
        <Titled title="Quán nhậu Sông Quê – Bia tươi mát lạnh, mồi ngon đậm vị quê">
          <SiteFrame id="trang-chu" meta={trangChuMeta} scope="pg-trang-chu"><TrangChu /></SiteFrame>
        </Titled>
      } />
      <Route path="/index.html" element={<Navigate to="/" replace />} />
      <Route path="/thuc-don" element={
        <Titled title="Thực đơn – Quán nhậu Sông Quê">
          <SiteFrame id="thuc-don" meta={thucDonMeta} scope="pg-thuc-don"><ThucDon /></SiteFrame>
        </Titled>
      } />
      <Route path="/thuc-don/:id" element={<MonAn />} />
      <Route path="/thuc-don.html" element={<Navigate to="/thuc-don" replace />} />
      <Route path="/kiem-tra-bfd" element={<Titled title="Bảng đối chiếu BFD – Sông Quê"><KiemTraBfd /></Titled>} />
      <Route path="/man-hinh/:file" element={<ScreenOrOld />} />
      <Route path="*" element={<NotFound />} />
    </Routes></ChanLoi>
  );
}

function ScreenOrOld() {
  const { file } = useParams();
  return file.endsWith(".html") ? <OldScreenLink /> : <ScreenPage />;
}
