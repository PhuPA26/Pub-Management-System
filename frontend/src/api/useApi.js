import { useCallback, useEffect, useState } from "react";

/* Gọi một hàm API khi màn mở và mỗi khi deps đổi.
   const { data, loading, error, reload } = useApi(() => banApi.danhSach({ khuVuc }), [khuVuc]);
   moiGiay > 0: tự tải lại theo chu kỳ (màn bếp, bàn trong khu vực, thu ngân).
   dat((cu) => moi): thay dữ liệu đang hiện bằng kết quả máy chủ vừa trả, không chờ tải lại. */
export function useApi(fn, deps = [], moiGiay = 0) {
  const [state, setState] = useState({ data: null, loading: true, error: null });
  const [tick, setTick] = useState(0);
  const reload = useCallback(() => setTick((t) => t + 1), []);
  const dat = useCallback((sua) => setState((s) => ({ ...s, data: sua(s.data) })), []);

  useEffect(() => {
    let live = true;
    setState((s) => ({ ...s, loading: true, error: null }));
    Promise.resolve(fn()).then(
      (data) => live && setState({ data, loading: false, error: null }),
      (error) => live && setState((s) => ({ ...s, loading: false, error })),
    );
    return () => { live = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, tick]);

  useEffect(() => {
    if (!moiGiay) return;
    const t = setInterval(reload, moiGiay * 1000);
    return () => clearInterval(t);
  }, [moiGiay, reload]);

  return { ...state, reload, dat };
}
