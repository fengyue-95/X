import { PropsWithChildren } from "react";

interface SectionCardProps extends PropsWithChildren {
  title: string;
  description?: string;
  accent?: string;
}

/** 统一渲染页面里的大块信息区域，避免不同页面各写一套外框。 */
export function SectionCard({
  title,
  description,
  accent,
  children,
}: SectionCardProps) {
  return (
    <section className="section-card">
      <header className="section-card__header">
        <div>
          <h2>{title}</h2>
          {description ? <p>{description}</p> : null}
        </div>
        {accent ? <span className="section-card__accent">{accent}</span> : null}
      </header>
      <div className="section-card__body">{children}</div>
    </section>
  );
}
