import { PageFrame } from "../../../shared/ui/page-frame";
import { SectionCard } from "../../../shared/ui/section-card";

/** 登录后占位页：旧工作台整体下线，等待下一版重新设计。 */
export function WorkspacePlaceholderPage() {
  return (
    <PageFrame>
      <section className="hero-banner">
        <div>
          <p className="hero-banner__eyebrow">Workspace</p>
          <h1>工作台正在重新设计</h1>
          <p className="hero-banner__copy">
            旧版会话、任务、审批页面已下线。下一版信息架构会在这里重新发布。
          </p>
        </div>
      </section>

      <SectionCard
        title="当前状态"
        description="你已成功登录。该区域暂时作为重设计期间的占位入口。"
        accent="Reset"
      >
        <p>请等待新的登录后工作台发布。</p>
      </SectionCard>
    </PageFrame>
  );
}

