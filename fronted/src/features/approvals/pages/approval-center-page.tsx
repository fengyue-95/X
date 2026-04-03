import { PageFrame } from "../../../shared/ui/page-frame";
import { SectionCard } from "../../../shared/ui/section-card";

export interface ApprovalItemViewModel {
  id: string;
  riskLevel: string;
  actionSummary: string;
  scope: string;
}

interface ApprovalCenterPageProps {
  items?: ApprovalItemViewModel[];
}

const defaultItems: ApprovalItemViewModel[] = [
  {
    id: "approval-1",
    riskLevel: "high",
    actionSummary: "执行 shell 修改",
    scope: "repo",
  },
];

/** 审批中心单独承载高风险动作，避免把阻塞信息淹没在时间线里。 */
export function ApprovalCenterPage({
  items = defaultItems,
}: ApprovalCenterPageProps) {
  return (
    <PageFrame>
      <section className="hero-banner">
        <div>
          <p className="hero-banner__eyebrow">Approvals</p>
          <h1>审批中心</h1>
          <p className="hero-banner__copy">
            高风险动作在这里集中展示，便于快速判定放行或拒绝。
          </p>
        </div>
        <div className="hero-banner__chip">{items.length} Pending</div>
      </section>

      <SectionCard
        title="待审批动作"
        description="每条卡片都明确风险等级、动作摘要和影响范围。"
        accent="Review"
      >
        <div className="approval-list">
          {items.map((item) => (
            <article className="approval-card" key={item.id}>
              <strong>{item.actionSummary}</strong>
              <p>{item.id}</p>
              <div className="approval-card__meta">
                <span>{item.riskLevel}</span>
                <span>{item.scope}</span>
              </div>
            </article>
          ))}
        </div>
      </SectionCard>
    </PageFrame>
  );
}
