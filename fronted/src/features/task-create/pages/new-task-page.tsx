import { PageFrame } from "../../../shared/ui/page-frame";
import { SectionCard } from "../../../shared/ui/section-card";
import { TaskForm, TaskFormPayload } from "../components/task-form";

interface NewTaskPageProps {
  onCreateTask?: (payload: TaskFormPayload) => void | Promise<void>;
}

/** 新建任务页强调结构化输入和执行策略预览，而不是聊天界面。 */
export function NewTaskPage({ onCreateTask }: NewTaskPageProps) {
  return (
    <PageFrame>
      <div className="composer-layout">
        <SectionCard
          title="创建执行任务"
          description="先定义目标、约束和工具范围，再由 Planner 生成可并行的 DAG。"
          accent="Planner"
        >
          <TaskForm onSubmit={onCreateTask} />
        </SectionCard>

        <SectionCard
          title="默认执行策略"
          description="这部分让用户在提交前就知道系统会如何工作。"
        >
          <ul className="signal-list">
            <li>复杂规划与自检优先使用 OpenAI / DeepSeek。</li>
            <li>图片和截图理解优先使用 Qwen 多模态能力。</li>
            <li>低风险步骤可下沉到 Ollama，本地小模型负责轻量任务。</li>
            <li>高风险 Shell 与 Browser 动作会进入审批流。</li>
          </ul>
        </SectionCard>
      </div>
    </PageFrame>
  );
}
