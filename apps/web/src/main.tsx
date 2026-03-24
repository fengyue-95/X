import React from "react";
import ReactDOM from "react-dom/client";

/** 最小入口先只验证 React 应用可以正常挂载。 */
function App() {
  return <div>Control Tower</div>;
}

const rootElement = document.getElementById("root");

if (rootElement) {
  ReactDOM.createRoot(rootElement).render(
    <React.StrictMode>
      <App />
    </React.StrictMode>,
  );
}
