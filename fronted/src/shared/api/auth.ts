/** 认证相关的共享请求模型，集中放在独立模块里方便后续切换真实后端。 */

import { requestJson } from "./http-client";

export interface LoginPayload {
  email: string;
  password: string;
}

export interface AuthUser {
  id: string;
  email: string;
  displayName: string;
}

/** 登录成功后前端真正关心的是令牌和当前用户摘要。 */
export interface LoginResponse {
  accessToken: string;
  refreshToken: string;
  user: AuthUser;
}

/** 注册阶段除了账号信息外，还必须携带邀请码。 */
export interface RegisterPayload {
  displayName: string;
  email: string;
  password: string;
  inviteCode: string;
}

/** 邀请码校验结果先保持极简，后续接真实接口时可以直接扩字段。 */
export interface InviteCodeVerification {
  valid: boolean;
  status: string;
  remainingUses: number;
  message: string;
}

/** 右上角用户信息区使用的用户详情模型。 */
export interface UserInfo {
  id: number;
  username: string;
  email: string;
  isActive: boolean;
  isSuperuser: boolean;
  fullName: string;
}

interface BackendAuthUser {
  user_id: string | number;
  email: string;
  display_name: string;
}

interface BackendLoginResponse {
  access_token: string;
  refresh_token: string;
  user: BackendAuthUser;
}

interface BackendInviteCodeVerification {
  valid: boolean;
  status: string;
  remaining_uses: number;
}

interface BackendUserInfoResponse {
  id: number;
  username: string;
  email: string;
  is_active: boolean;
  is_superuser: boolean;
  full_name: string;
}

/** 把后端 snake_case 用户结构映射成前端稳定的 camelCase 模型。 */
function mapAuthUser(user: BackendAuthUser): AuthUser {
  return {
    id: String(user.user_id),
    email: user.email,
    displayName: user.display_name,
  };
}

/** 把邀请码校验结果翻译成人能直接读懂的文案，避免表单层硬编码状态解释。 */
function buildInviteMessage(payload: BackendInviteCodeVerification): string {
  if (payload.valid) {
    return `邀请码可用，剩余 ${payload.remaining_uses} 次使用机会。`;
  }

  if (payload.status === "missing") {
    return "邀请码不存在，请检查后重新输入。";
  }

  if (payload.status === "expired") {
    return "邀请码已过期，请联系管理员重新发放。";
  }

  if (payload.status === "disabled") {
    return "邀请码当前不可用，请联系管理员。";
  }

  return "邀请码不可用，请更换后重试。";
}

/** 映射 user_info 接口返回，统一前端字段命名。 */
function mapUserInfo(payload: BackendUserInfoResponse): UserInfo {
  return {
    id: payload.id,
    username: payload.username,
    email: payload.email,
    isActive: payload.is_active,
    isSuperuser: payload.is_superuser,
    fullName: payload.full_name,
  };
}

/** 认证客户端先稳定住调用契约，避免页面组件直接依赖 fetch 细节。 */
export class AuthApiClient {
  async login(payload: LoginPayload): Promise<LoginResponse> {
    const response = await requestJson<BackendLoginResponse>("/api/auth/login", {
      method: "POST",
      body: {
        email: payload.email,
        password: payload.password,
      },
    });

    return {
      accessToken: response.access_token,
      refreshToken: response.refresh_token,
      user: mapAuthUser(response.user),
    };
  }

  async register(payload: RegisterPayload): Promise<AuthUser> {
    const response = await requestJson<BackendAuthUser>("/api/auth/register", {
      method: "POST",
      body: {
        display_name: payload.displayName,
        email: payload.email,
        password: payload.password,
        invite_code: payload.inviteCode,
      },
    });

    return mapAuthUser(response);
  }

  async verifyInviteCode(inviteCode: string): Promise<InviteCodeVerification> {
    const response = await requestJson<BackendInviteCodeVerification>("/api/auth/invite-codes/verify", {
      method: "POST",
      body: {
        invite_code: inviteCode.trim(),
      },
    });

    return {
      valid: response.valid,
      status: response.status,
      remainingUses: response.remaining_uses,
      message: buildInviteMessage(response),
    };
  }

  async fetchUserInfo(userId: string | number): Promise<UserInfo> {
    const response = await requestJson<BackendUserInfoResponse>(
      `/api/user/info?user_id=${encodeURIComponent(String(userId))}`,
      {
        method: "GET",
      },
    );
    return mapUserInfo(response);
  }

  async restoreSession(): Promise<AuthUser> {
    const response = await requestJson<BackendAuthUser>("/api/auth/session", {
      method: "GET",
    });
    return mapAuthUser(response);
  }

  async logout(): Promise<void> {
    await requestJson<{ status: string }>("/api/auth/logout", {
      method: "POST",
    });
  }
}

/** 默认客户端供页面直接复用，后续可替换为真正的依赖注入。 */
export const authApiClient = new AuthApiClient();
