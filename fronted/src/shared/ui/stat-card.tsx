interface StatCardProps {
  eyebrow: string;
  value: string;
  detail: string;
  tone?: "default" | "success" | "warning";
}

/** 统一渲染控制塔首页的数据指标卡片。 */
export function StatCard({
  eyebrow,
  value,
  detail,
  tone = "default",
}: StatCardProps) {
  return (
    <article className={`stat-card stat-card--${tone}`}>
      <p className="stat-card__eyebrow">{eyebrow}</p>
      <strong className="stat-card__value">{value}</strong>
      <p className="stat-card__detail">{detail}</p>
    </article>
  );
}
