import React from "react";
import { createRoot } from "react-dom/client";

// NeoOS Classic 안내 페이지.
// 2026-02~10의 초창기 NeoOS 데모는 종료됐다. 소스는 Neoos-2 저장소의
// archive/classic/ 과 neoos-classic 저장소에 보존돼 있다.
function ClassicNotice() {
  const wrap = {
    minHeight: "100vh",
    margin: 0,
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    background: "#0b1220",
    color: "#e5e7eb",
    fontFamily: "system-ui, -apple-system, sans-serif",
    padding: "24px",
    boxSizing: "border-box",
  };
  const card = { maxWidth: "560px", textAlign: "center", lineHeight: 1.7 };
  const link = {
    display: "block",
    margin: "10px auto",
    padding: "12px 16px",
    border: "1px solid #334155",
    borderRadius: "10px",
    color: "#93c5fd",
    textDecoration: "none",
    maxWidth: "420px",
    background: "#111827",
  };
  return (
    <div style={wrap}>
      <main style={card}>
        <div style={{ fontSize: "44px" }}>◈</div>
        <h1 style={{ margin: "8px 0" }}>NeoOS Classic</h1>
        <p>
          2026년 2월부터 10월까지 만들었던 초창기 NeoOS입니다.
          <br />
          이 사이트의 데모는 종료됐고, 소스와 기록은 보존돼 있습니다.
          <br />
          최신 NeoOS는 본진에서 이어집니다.
        </p>
        <a style={link} href="https://neoos-2.vercel.app">
          본진 Neoos-2로 이동 →
        </a>
        <a
          style={link}
          href="https://github.com/gw140427-rgb/Neoos-2/tree/main/archive/classic"
        >
          클래식 전시관 (소스 보기) →
        </a>
        <a style={link} href="https://github.com/gw140427-rgb/neoos-classic">
          neoos-classic 저장소 →
        </a>
        <p style={{ color: "#94a3b8", fontSize: "13px", marginTop: "28px" }}>
          NeoOS Classic · 2026.02 — 2026.10 · 보존판
        </p>
      </main>
    </div>
  );
}

createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <ClassicNotice />
  </React.StrictMode>
);
