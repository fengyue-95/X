import { FormEvent } from "react";

export interface TaskFormPayload {
  goal: string;
  constraints: string;
  toolScope: string;
  riskMode: string;
}

interface TaskFormProps {
  onSubmit?: (payload: TaskFormPayload) => void | Promise<void>;
}

/** 结构化任务表单是任务入口，不用聊天气泡来伪装复杂任务输入。 */
export function TaskForm({ onSubmit }: TaskFormProps) {
  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);
    onSubmit?.({
      goal: String(formData.get("goal") ?? ""),
      constraints: String(formData.get("constraints") ?? ""),
      toolScope: String(formData.get("toolScope") ?? "file-shell-web-browser"),
      riskMode: String(formData.get("riskMode") ?? "balanced"),
    });
  }

  return (
    <form className="task-form" onSubmit={handleSubmit}>
      <div className="task-form__field">
        <label htmlFor="goal">任务目标</label>
        <textarea
          id="goal"
          name="goal"
          rows={5}
          placeholder="例如：先搜索官网和 API 文档，再用浏览器验证关键流程，最后输出摘要报告。"
        />
      </div>

      <div className="task-form__field">
        <label htmlFor="constraints">约束条件</label>
        <textarea
          id="constraints"
          name="constraints"
          rows={4}
          placeholder="例如：不得提交表单；所有高风险动作需要审批；只允许在指定项目内写文件。"
        />
      </div>

      <div className="task-form__row">
        <div className="task-form__field">
          <label htmlFor="toolScope">工具范围</label>
          <select id="toolScope" name="toolScope" defaultValue="file-shell-web-browser">
            <option value="file-shell-web-browser">文件 / Shell / Web / Browser</option>
            <option value="file-shell-web">文件 / Shell / Web</option>
            <option value="web-browser">Web / Browser</option>
          </select>
        </div>

        <div className="task-form__field">
          <label htmlFor="riskMode">风险模式</label>
          <select id="riskMode" name="riskMode" defaultValue="balanced">
            <option value="balanced">平衡型</option>
            <option value="cautious">审慎型</option>
            <option value="autonomous">全自主型</option>
          </select>
        </div>
      </div>

      <button className="primary-button" type="submit">
        创建任务
      </button>
    </form>
  );
}
