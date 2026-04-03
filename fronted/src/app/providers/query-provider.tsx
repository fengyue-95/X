import { PropsWithChildren } from "react";

/** 数据查询上下文占位组件，先保留统一挂载点，避免页面后续各自初始化客户端。 */
export function QueryProvider({ children }: PropsWithChildren) {
  return children;
}
