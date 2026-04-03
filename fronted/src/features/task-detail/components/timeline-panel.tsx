import { SectionCard } from "../../../shared/ui/section-card";

export interface TimelineItem {
  id: string;
  actor: string;
  summary: string;
}

interface TimelinePanelProps {
  items?: TimelineItem[];
}

const defaultItems: TimelineItem[] = [
  { id: "t1", actor: "Planner", summary: "已生成 4 个可并行步骤" },
  { id: "t2", actor: "Researcher", summary: "正在收集官网与 API 文档证据" },
  { id: "t3", actor: "Critic", summary: "等待执行结果后进行汇总复核" },
];

/** 时间线面板承载模型流式输出、工具日志和关键阶段总结。 */
export function TimelinePanel({ items = defaultItems }: TimelinePanelProps) {
  return (
    <SectionCard
      title="实时执行流"
      description="按时间顺序聚合 Agent、模型输出和工具事件。"
      accent="Live"
    >
      <div className="timeline-list">
        {items.map((item) => (
          <article className="timeline-item" key={item.id}>
            <span>{item.actor}</span>
            <p>{item.summary}</p>
          </article>
        ))}
      </div>
    </SectionCard>
  );
}
