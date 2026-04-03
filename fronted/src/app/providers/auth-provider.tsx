import {
  PropsWithChildren,
  createContext,
  useContext,
  useEffect,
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
  isReady: boolean;
  login: (payload: LoginPayload) => Promise<void>;
  register: (payload: RegisterPayload) => Promise<void>;
  verifyInviteCode: (inviteCode: string) => Promise<InviteCodeVerification>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);
const SESSION_MARKER_COOKIE_NAME = "control_tower_session_present";

function hasSessionMarkerCookie(): boolean {
  if (typeof document === "undefined") {
    return false;
  }

  return document.cookie
    .split("; ")
    .some((entry) => entry.startsWith(`${SESSION_MARKER_COOKIE_NAME}=`));
}

function clearSessionMarkerCookie() {
  if (typeof document === "undefined") {
    return;
  }

  document.cookie = `${SESSION_MARKER_COOKIE_NAME}=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/; SameSite=Lax`;
}

/** 认证 Provider 负责集中管理当前用户和认证动作，避免登录逻辑散落在页面组件里。 */
export function AuthProvider({ children }: PropsWithChildren) {
  const [currentUser, setCurrentUser] = useState<AuthContextValue["currentUser"]>(null);
  const [isReady, setIsReady] = useState(() => !hasSessionMarkerCookie());

  useEffect(() => {
    if (!hasSessionMarkerCookie()) {
      setIsReady(true);
      return;
    }

    let cancelled = false;

    authApiClient.restoreSession()
      .then((user) => {
        if (!cancelled) {
          setCurrentUser(user);
        }
      })
      .catch(() => {
        if (!cancelled) {
          setCurrentUser(null);
          clearSessionMarkerCookie();
        }
      })
      .finally(() => {
        if (!cancelled) {
          setIsReady(true);
        }
      });

    return () => {
      cancelled = true;
    };
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({
      currentUser,
      isReady,
      async login(payload) {
        const session = await authApiClient.login(payload);
        setCurrentUser(session.user);
        setIsReady(true);
      },
      async register(payload) {
        await authApiClient.register(payload);
        const session = await authApiClient.login({
          email: payload.email,
          password: payload.password,
        });
        setCurrentUser(session.user);
        setIsReady(true);
      },
      async verifyInviteCode(inviteCode) {
        return authApiClient.verifyInviteCode(inviteCode);
      },
      async logout() {
        try {
          await authApiClient.logout();
        } finally {
          clearSessionMarkerCookie();
        }
        setCurrentUser(null);
        setIsReady(true);
      },
    }),
    [currentUser, isReady],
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
