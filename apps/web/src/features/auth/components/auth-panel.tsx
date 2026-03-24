import { PropsWithChildren } from "react";

export type AuthTabKey = "login" | "register";

interface AuthPanelProps extends PropsWithChildren {
  activeTab: AuthTabKey;
  onTabChange: (tab: AuthTabKey) => void;
}

/** 认证面板统一承载 tab 切换、标题区和表单内容，避免页面层堆叠胶水结构。 */
export function AuthPanel({ activeTab, onTabChange, children }: AuthPanelProps) {
  return (
    <section className="auth-card" aria-label="认证面板">
      <div className="auth-card__brand">
        <span className="auth-card__logo-mark" aria-hidden="true">
          CT
        </span>
        <div className="auth-card__brand-copy">
          <strong>Control Tower</strong>
          <span>Agent Workspace</span>
        </div>
      </div>

      <div className="auth-tabs-wrap">
        <div className="auth-tabs" role="tablist" aria-label="认证方式切换">
          <button
            type="button"
            role="tab"
            aria-selected={activeTab === "login"}
            className={activeTab === "login" ? "auth-tab auth-tab--active" : "auth-tab"}
            onClick={() => onTabChange("login")}
          >
            登录
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={activeTab === "register"}
            className={activeTab === "register" ? "auth-tab auth-tab--active" : "auth-tab"}
            onClick={() => onTabChange("register")}
          >
            注册
          </button>
        </div>
      </div>

      <div className="auth-card__body">{children}</div>
    </section>
  );
}
