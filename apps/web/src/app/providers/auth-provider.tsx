import { PropsWithChildren } from "react";

/** 认证上下文占位组件，先锁定包结构，后续再接真实登录态。 */
export function AuthProvider({ children }: PropsWithChildren) {
  return children;
}
