import { useState } from "react";

import { AuthPanel, AuthTabKey } from "../components/auth-panel";
import { AuthStageScene } from "../components/auth-stage-scene";
import { LoginForm } from "../components/login-form";
import { RegisterForm } from "../components/register-form";
import {
  authApiClient,
  InviteCodeVerification,
  LoginPayload,
  RegisterPayload,
} from "../../../shared/api/auth";
import { PageFrame } from "../../../shared/ui/page-frame";

interface LoginPageProps {
  onLogin?: (payload: LoginPayload) => Promise<void>;
  onRegister?: (payload: RegisterPayload) => Promise<void>;
  onVerifyInviteCode?: (inviteCode: string) => Promise<InviteCodeVerification>;
}

/** 登录页改为 chat-first 产品入口，左侧负责建立任务控制台的产品感，右侧承载真实认证入口。 */
export function LoginPage({
  onLogin,
  onRegister,
  onVerifyInviteCode,
}: LoginPageProps) {
  const [activeTab, setActiveTab] = useState<AuthTabKey>("login");
  const [isPasswordFocused, setIsPasswordFocused] = useState(false);
  const loginHandler = onLogin ?? ((payload: LoginPayload) => authApiClient.login(payload).then(() => undefined));
  const registerHandler =
    onRegister ?? ((payload: RegisterPayload) => authApiClient.register(payload).then(() => undefined));
  const verifyInviteCodeHandler =
    onVerifyInviteCode ?? ((inviteCode: string) => authApiClient.verifyInviteCode(inviteCode));

  return (
    <PageFrame>
      <section className="auth-layout" data-page-mode="viewport-lock">
        <div className="auth-stage">
          <AuthStageScene isPasswordFocused={isPasswordFocused} />
        </div>

        <AuthPanel activeTab={activeTab} onTabChange={setActiveTab}>
          {activeTab === "login" ? (
            <LoginForm onSubmit={loginHandler} onPasswordFocusChange={setIsPasswordFocused} />
          ) : (
            <RegisterForm
              onSubmit={registerHandler}
              onVerifyInviteCode={verifyInviteCodeHandler}
              onPasswordFocusChange={setIsPasswordFocused}
            />
          )}
        </AuthPanel>
      </section>
    </PageFrame>
  );
}
