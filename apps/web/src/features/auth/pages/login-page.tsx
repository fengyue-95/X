import { useState } from "react";

import { AuthPanel, AuthTabKey } from "../components/auth-panel";
import { LoginForm } from "../components/login-form";
import { RegisterForm } from "../components/register-form";
import {
  authApiClient,
  InviteCodeVerification,
  LoginPayload,
  RegisterPayload,
} from "../../../shared/api/auth";
import { PageFrame } from "../../../shared/ui/page-frame";

const authSignals = [
  "Search",
  "Browser",
  "Approvals",
];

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
  const loginHandler = onLogin ?? ((payload: LoginPayload) => authApiClient.login(payload).then(() => undefined));
  const registerHandler =
    onRegister ?? ((payload: RegisterPayload) => authApiClient.register(payload).then(() => undefined));
  const verifyInviteCodeHandler =
    onVerifyInviteCode ?? ((inviteCode: string) => authApiClient.verifyInviteCode(inviteCode));

  return (
    <PageFrame>
      <section className="auth-layout">
        <div className="auth-stage">
          <h2 className="auth-stage__eyebrow">Control Tower</h2>
          <h1>让多 Agent 在同一条对话里研究、执行与自检。</h1>
          <p className="auth-stage__copy">
            这不是普通聊天框。你发出目标后，系统会在同一条会话中展示计划、搜索证据、浏览器过程、审批动作和最终结果。
          </p>

          <div className="auth-stage__signal-row" aria-label="平台能力标签">
            {authSignals.map((signal) => (
              <span key={signal} className="auth-stage__signal">
                {signal}
              </span>
            ))}
          </div>

          <div className="auth-stage__rail">
            <article className="auth-stage__metric">
              <span>入口方式</span>
              <strong>邀请码注册 + 账号登录</strong>
            </article>
            <article className="auth-stage__metric">
              <span>默认工作模式</span>
              <strong>Chat-First Conversation</strong>
            </article>
            <article className="auth-stage__metric">
              <span>执行现场</span>
              <strong>搜索结果、Browser 快照、审批卡片同屏可见</strong>
            </article>
          </div>
        </div>

        <AuthPanel activeTab={activeTab} onTabChange={setActiveTab}>
          {activeTab === "login" ? (
            <LoginForm onSubmit={loginHandler} />
          ) : (
            <RegisterForm
              onSubmit={registerHandler}
              onVerifyInviteCode={verifyInviteCodeHandler}
            />
          )}
        </AuthPanel>
      </section>
    </PageFrame>
  );
}
