import { Route, Routes } from "react-router-dom";

import { AppShell } from "./layout/app-shell";
import { LoginPage } from "../features/auth/pages/login-page";

/** 统一声明前端页面入口，后续新增页面时都从这里挂载。 */
export function AppRouter() {
  return (
    <AppShell>
      <Routes>
        <Route path="/" element={<LoginPage />} />
      </Routes>
    </AppShell>
  );
}
