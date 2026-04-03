import { Navigate, Route, Routes, useNavigate } from "react-router-dom";

import { AppShell } from "./layout/app-shell";
import { useAuthSession } from "./providers/auth-provider";
import { LoginPage } from "../features/auth/pages/login-page";
import { WorkspacePlaceholderPage } from "../features/workspace/pages/workspace-placeholder-page";

/** 登录页路由包装层负责把认证状态和页面跳转连接起来，避免 LoginPage 依赖路由细节。 */
function LoginRoutePage() {
  const navigate = useNavigate();
  const authSession = useAuthSession();

  return (
    <LoginPage
      onLogin={async (payload) => {
        await authSession.login(payload);
        navigate("/workspace");
      }}
      onRegister={async (payload) => {
        await authSession.register(payload);
        navigate("/workspace");
      }}
      onVerifyInviteCode={authSession.verifyInviteCode}
    />
  );
}

/** 统一声明前端页面入口，后续新增页面时都从这里挂载。 */
export function AppRouter() {
  return (
    <AppShell>
      <Routes>
        <Route path="/" element={<LoginRoutePage />} />
        <Route path="/workspace" element={<WorkspacePlaceholderPage />} />
        <Route path="*" element={<Navigate to="/workspace" replace />} />
      </Routes>
    </AppShell>
  );
}
