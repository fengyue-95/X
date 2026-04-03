import { FormEvent, useState } from "react";

import { InviteCodeVerification, RegisterPayload } from "../../../shared/api/auth";

interface RegisterFormProps {
  onSubmit: (payload: RegisterPayload) => Promise<void> | void;
  onVerifyInviteCode: (inviteCode: string) => Promise<InviteCodeVerification>;
  onPasswordFocusChange?: (focused: boolean) => void;
}

/** 注册表单显式暴露邀请码输入和预校验结果，为后续接真实注册流程保留稳定边界。 */
export function RegisterForm({
  onSubmit,
  onVerifyInviteCode,
  onPasswordFocusChange,
}: RegisterFormProps) {
  const [displayName, setDisplayName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [inviteCode, setInviteCode] = useState("");
  const [inviteStatus, setInviteStatus] = useState("请输入邀请码后提交注册。");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    await onSubmit({
      displayName,
      email,
      password,
      inviteCode,
    });
  }

  async function handleInviteCodeBlur() {
    if (inviteCode.trim().length === 0) {
      setInviteStatus("邀请码不能为空。");
      return;
    }

    const verification = await onVerifyInviteCode(inviteCode);
    setInviteStatus(verification.message);
  }

  return (
    <form className="auth-form" onSubmit={handleSubmit}>
      <label className="auth-form__field">
        <span>显示名</span>
        <input
          type="text"
          name="displayName"
          value={displayName}
          onChange={(event) => setDisplayName(event.target.value)}
          placeholder="给自己起一个名字"
          autoComplete="nickname"
          required
        />
      </label>

      <label className="auth-form__field">
        <span>邮箱</span>
        <input
          type="email"
          name="email"
          value={email}
          onChange={(event) => setEmail(event.target.value)}
          placeholder="name@workspace.dev"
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
          placeholder="至少使用一组安全密码"
          autoComplete="new-password"
          required
        />
      </label>

      <label className="auth-form__field">
        <span>邀请码</span>
        <input
          type="text"
          name="inviteCode"
          value={inviteCode}
          onChange={(event) => setInviteCode(event.target.value)}
          onBlur={handleInviteCodeBlur}
          placeholder="输入你的开通邀请码"
          required
        />
      </label>

      <p className="auth-form__hint">{inviteStatus}</p>

      <button className="auth-form__submit auth-form__submit--register" type="submit">
        注册并创建账号
      </button>
    </form>
  );
}
