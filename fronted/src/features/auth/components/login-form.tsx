import { FormEvent, useState } from "react";

import { LoginPayload } from "../../../shared/api/auth";

interface LoginFormProps {
  onSubmit: (payload: LoginPayload) => Promise<void> | void;
  onPasswordFocusChange?: (focused: boolean) => void;
}

/** 登录表单只关心最小账号输入，真正的鉴权和跳转逻辑交给上层编排。 */
export function LoginForm({ onSubmit, onPasswordFocusChange }: LoginFormProps) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    await onSubmit({ email, password });
  }

  return (
    <form className="auth-form" onSubmit={handleSubmit}>
      <label className="auth-form__field">
        <span>邮箱</span>
        <input
          type="email"
          name="email"
          value={email}
          onChange={(event) => setEmail(event.target.value)}
          placeholder="you@workspace.dev"
          autoComplete="email"
          required
        />
      </label>

      <label className="auth-form__field">
        <span>密码</span>
        <input
          type="password"
          name="password"
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          onFocus={() => onPasswordFocusChange?.(true)}
          onBlur={() => onPasswordFocusChange?.(false)}
          placeholder="输入你的密码"
          autoComplete="current-password"
          required
        />
      </label>

      <button className="auth-form__submit" type="submit">
        登录
      </button>
    </form>
  );
}
