import { PageFrame } from "../../../shared/ui/page-frame";
import { BrowserPanel } from "../components/browser-panel";
import { DagPanel } from "../components/dag-panel";
import { SearchResultsPanel } from "../components/search-results-panel";
import { TimelinePanel } from "../components/timeline-panel";

/** 任务详情页是控制台的核心页面，承担计划、执行、证据和浏览器现场的统一观察。 */
export function TaskDetailPage() {
  return (
    <PageFrame>
      <section className="hero-banner">
        <div>
          <p className="hero-banner__eyebrow">Task Run</p>
          <h1>复合任务执行详情</h1>
          <p className="hero-banner__copy">
            左侧看 DAG 与时间线，右侧同时看搜索证据和浏览器现场。
          </p>
        </div>
        <div className="hero-banner__chip">run-1 / task-1</div>
      </section>

      <section className="task-detail-grid">
        <DagPanel />
        <TimelinePanel />
        <SearchResultsPanel />
        <BrowserPanel />
      </section>
    </PageFrame>
  );
}
