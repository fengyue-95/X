import { useNavigate } from "react-router-dom";

import { apiClient } from "../../../shared/api/client";
import { TaskFormPayload } from "../components/task-form";
import { NewTaskPage } from "./new-task-page";

/** 路由容器负责处理任务创建后的导航，页面组件本身保持纯展示与表单职责。 */
export function TaskCreateRoute() {
  const navigate = useNavigate();

  async function handleCreateTask(payload: TaskFormPayload) {
    const created = await apiClient.createTask(payload);
    navigate(`/tasks/${created.taskId}`);
  }

  return <NewTaskPage onCreateTask={handleCreateTask} />;
}
