import { useState } from "react";

import { BrowserPanel } from "../../task-detail/components/browser-panel";
import { DagPanel } from "../../task-detail/components/dag-panel";
import { SearchResultsPanel } from "../../task-detail/components/search-results-panel";
import { TimelinePanel } from "../../task-detail/components/timeline-panel";
import { SectionCard } from "../../../shared/ui/section-card";

type InspectorTabKey = "plan" | "search" | "browser" | "approvals" | "events";

const inspectorTabs: Array<{ key: InspectorTabKey; label: string }> = [
  { key: "plan", label: "计划" },
  { key: "search", label: "搜索" },
  { key: "browser", label: "浏览器" },
  { key: "approvals", label: "审批" },
  { key: "events", label: "事件流" },
];

/** 右侧检查器承载高密度执行信息，和聊天线程形成“读消息 / 查细节”的双轨结构。 */
export function RunInspector() {
  const [activeTab, setActiveTab] = useState<InspectorTabKey>("plan");

  return (
    <aside className="run-inspector">
      <header className="run-inspector__header">
        <p>Run Inspector</p>
        <h2>执行检查器</h2>
      </header>

      <div className="run-inspector__tabs" role="tablist" aria-label="执行检查器切换">
        {inspectorTabs.map((tab) => (
          <button
            key={tab.key}
            type="button"
            role="tab"
            aria-selected={activeTab === tab.key}
            className={
              activeTab === tab.key
                ? "run-inspector__tab run-inspector__tab--active"
                : "run-inspector__tab"
            }
            onClick={() => setActiveTab(tab.key)}
          >
            {tab.label}
          </button>
        ))}
      </div>

      <div className="run-inspector__body">
        {activeTab === "plan" ? <DagPanel /> : null}
        {activeTab === "search" ? <SearchResultsPanel /> : null}
        {activeTab === "browser" ? <BrowserPanel /> : null}
        {activeTab === "events" ? <TimelinePanel /> : null}
        {activeTab === "approvals" ? (
          <SectionCard
            title="审批队列"
            description="会话中触发的高风险动作会在这里集中展示，方便用户快速确认。"
            accent="Approval"
          >
            <div className="approval-list">
              <article className="approval-card">
                <strong>等待执行 Browser 登录</strong>
                <p>准备进入登录态页面并继续抓取受限内容。</p>
                <div className="approval-card__meta">
                  <span>high risk</span>
                  <span>需要人工确认</span>
                </div>
              </article>
            </div>
          </SectionCard>
        ) : null}
      </div>
    </aside>
  );
}
