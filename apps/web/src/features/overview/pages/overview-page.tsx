import { OverviewSnapshot } from "../../../shared/api/client";
import { PageFrame } from "../../../shared/ui/page-frame";
import { SectionCard } from "../../../shared/ui/section-card";
import { StatCard } from "../../../shared/ui/stat-card";

interface OverviewPageProps {
  data?: OverviewSnapshot;
}

const defaultOverviewData: OverviewSnapshot = {
  activeTasks: 0,
  pendingApprovals: 0,
  successRate: "0%",
  latestProject: "尚未选择项目",
};

/** 总览页负责展示控制塔首页的任务态势，而不是任务列表堆砌。 */
export function OverviewPage({ data = defaultOverviewData }: OverviewPageProps) {
  return (
    <PageFrame>
      <section className="hero-banner">
        <div>
          <p className="hero-banner__eyebrow">Mission Control</p>
          <h1>任务指挥台</h1>
          <p className="hero-banner__copy">
            在一个页面里看清并行任务、审批压力和最近执行表现。
          </p>
        </div>
        <div className="hero-banner__chip">{data.latestProject}</div>
      </section>

      <section className="stats-grid">
        <StatCard
          eyebrow="运行中任务"
          value={String(data.activeTasks)}
          detail="当前仍在推进中的任务数"
        />
        <StatCard
          eyebrow="待审批动作"
          value={String(data.pendingApprovals)}
          detail="需要人工确认的高风险动作"
          tone="warning"
        />
        <StatCard
          eyebrow="最近成功率"
          value={data.successRate}
          detail="最近一批任务的完成质量"
          tone="success"
        />
      </section>

      <div className="overview-grid">
        <SectionCard
          title="今日重点"
          description="控制面应该优先让你看到风险和吞吐，而不是长列表。"
          accent="Live"
        >
          <ul className="signal-list">
            <li>并行任务正在推进，优先关注阻塞节点。</li>
            <li>审批动作需要尽快处理，避免拖住 Shell 与 Browser 分支。</li>
            <li>搜索与浏览器结果会在详情页中以标签卡片和快照展示。</li>
          </ul>
        </SectionCard>

        <SectionCard
          title="工作区脉搏"
          description="任务系统的关键不是热闹，而是可见的进度与可控的风险。"
        >
          <div className="pulse-panel">
            <span>Project</span>
            <strong>{data.latestProject}</strong>
            <span>Approvals</span>
            <strong>{data.pendingApprovals}</strong>
          </div>
        </SectionCard>
      </div>
    </PageFrame>
  );
}
