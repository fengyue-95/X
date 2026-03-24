/** 认证相关的共享请求模型，集中放在独立模块里方便后续切换真实后端。 */

export interface LoginPayload {
  email: string;
  password: string;
}

/** 登录成功后前端真正关心的是令牌和当前用户摘要。 */
export interface LoginResponse {
  accessToken: string;
  refreshToken: string;
  user: {
    id: number;
    email: string;
    displayName: string;
  };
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
  message: string;
}

/** 认证客户端先稳定住调用契约，避免页面组件直接依赖 fetch 细节。 */
export class AuthApiClient {
  async login(payload: LoginPayload): Promise<LoginResponse> {
    return {
      accessToken: "dev-access-token",
      refreshToken: "dev-refresh-token",
      user: {
        id: 1,
        email: payload.email,
        displayName: "Control Tower User",
      },
    };
  }

  async register(payload: RegisterPayload): Promise<{ email: string }> {
    return { email: payload.email };
  }

  async verifyInviteCode(inviteCode: string): Promise<InviteCodeVerification> {
    const normalizedCode = inviteCode.trim();

    if (normalizedCode.length < 6) {
      return {
        valid: false,
        message: "邀请码长度不足，无法通过预校验。",
      };
    }

    return {
      valid: true,
      message: "邀请码格式可用，提交注册后会再次校验。",
    };
  }
}

/** 默认客户端供页面直接复用，后续可替换为真正的依赖注入。 */
export const authApiClient = new AuthApiClient();
