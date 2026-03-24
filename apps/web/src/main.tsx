import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router-dom";

import { AppRouter } from "./app/router";
import { AuthProvider } from "./app/providers/auth-provider";
import { QueryProvider } from "./app/providers/query-provider";

const rootElement = document.getElementById("root");

if (rootElement) {
  /** 前端根入口统一挂上 Router、Auth 和 Query Provider，避免页面层自己拼装全局依赖。 */
  ReactDOM.createRoot(rootElement).render(
    <React.StrictMode>
      <BrowserRouter>
        <AuthProvider>
          <QueryProvider>
            <AppRouter />
          </QueryProvider>
        </AuthProvider>
      </BrowserRouter>
    </React.StrictMode>,
  );
}
