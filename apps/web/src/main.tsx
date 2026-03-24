import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router-dom";

import { AppRouter } from "./app/router";
import { AuthProvider } from "./app/providers/auth-provider";
import { QueryProvider } from "./app/providers/query-provider";

const rootElement = document.getElementById("root");

if (rootElement) {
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
