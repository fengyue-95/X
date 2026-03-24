import { PropsWithChildren } from "react";

import "../../shared/styles/tokens.css";

/** 全局应用壳负责注入全局样式和页面基础容器。 */
export function AppShell({ children }: PropsWithChildren) {
  return <div className="app-shell">{children}</div>;
}
