import { PropsWithChildren } from "react";

/** 统一页面容器，避免每个页面重复定义外边距和宽度。 */
export function PageFrame({ children }: PropsWithChildren) {
  return <main className="page-frame">{children}</main>;
}
