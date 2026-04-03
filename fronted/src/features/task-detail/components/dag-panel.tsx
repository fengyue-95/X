import { SectionCard } from "../../../shared/ui/section-card";

export interface DagNodeViewModel {
  id: string;
  title: string;
  state: "ready" | "running" | "blocked" | "completed";
}

interface DagPanelProps {
  nodes?: DagNodeViewModel[];
}

const defaultNodes: DagNodeViewModel[] = [
  { id: "plan", title: "拆分 DAG", state: "completed" },
  { id: "research", title: "并行搜索与抓取", state: "running" },
  { id: "critic", title: "自检与汇总", state: "ready" },
];

/** DAG 面板负责让用户快速看懂当前有哪些步骤正在并行推进。 */
export function DagPanel({ nodes = defaultNodes }: DagPanelProps) {
  return (
    <SectionCard
      title="执行计划"
      description="Planner 生成的 DAG 节点会按状态直观展示。"
      accent="DAG"
    >
      <div className="dag-list">
        {nodes.map((node) => (
          <article className={`dag-node dag-node--${node.state}`} key={node.id}>
            <span>{node.id}</span>
            <strong>{node.title}</strong>
            <em>{node.state}</em>
          </article>
        ))}
      </div>
    </SectionCard>
  );
}
