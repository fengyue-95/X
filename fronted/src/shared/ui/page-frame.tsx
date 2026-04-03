import { PropsWithChildren } from "react";

interface PageFrameProps extends PropsWithChildren {
  fullBleed?: boolean;
}

/** 统一页面容器，避免每个页面重复定义外边距和宽度。 */
export function PageFrame({ children, fullBleed = false }: PageFrameProps) {
  const className = fullBleed ? "page-frame page-frame--fullbleed" : "page-frame";

  return <main className={className}>{children}</main>;
}
