import {
  PropsWithChildren,
  createContext,
  useContext,
  useMemo,
  useState,
} from "react";

import {
  AuthUser,
  authApiClient,
  InviteCodeVerification,
  LoginPayload,
  RegisterPayload,
} from "../../shared/api/auth";

interface AuthContextValue {
  currentUser: AuthUser | null;
  login: (payload: LoginPayload) => Promise<void>;
  register: (payload: RegisterPayload) => Promise<void>;
  verifyInviteCode: (inviteCode: string) => Promise<InviteCodeVerification>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

/** 认证 Provider 负责集中管理当前用户和认证动作，避免登录逻辑散落在页面组件里。 */
export function AuthProvider({ children }: PropsWithChildren) {
  const [currentUser, setCurrentUser] = useState<AuthContextValue["currentUser"]>(null);

  const value = useMemo<AuthContextValue>(
    () => ({
      currentUser,
      async login(payload) {
        const session = await authApiClient.login(payload);
        setCurrentUser(session.user);
      },
      async register(payload) {
        await authApiClient.register(payload);
        const session = await authApiClient.login({
          email: payload.email,
          password: payload.password,
        });
        setCurrentUser(session.user);
      },
      async verifyInviteCode(inviteCode) {
        return authApiClient.verifyInviteCode(inviteCode);
      },
    }),
    [currentUser],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

/** 自定义 Hook 统一暴露认证上下文，未挂 Provider 时直接报错避免静默失效。 */
export function useAuthSession() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuthSession must be used within AuthProvider");
  }

  return context;
}
