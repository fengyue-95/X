import { Route, Routes } from "react-router-dom";

import { AppShell } from "./layout/app-shell";
import { ApprovalCenterPage } from "../features/approvals/pages/approval-center-page";
import { LoginPage } from "../features/auth/pages/login-page";
import { OverviewPage } from "../features/overview/pages/overview-page";
import { TaskDetailPage } from "../features/task-detail/pages/task-detail-page";
import { NewTaskPage } from "../features/task-create/pages/new-task-page";

/** 统一声明前端页面入口，后续新增页面时都从这里挂载。 */
export function AppRouter() {
  return (
    <AppShell>
      <Routes>
        <Route path="/" element={<LoginPage />} />
        <Route path="/overview" element={<OverviewPage />} />
        <Route path="/tasks/new" element={<NewTaskPage />} />
        <Route path="/tasks/:taskId" element={<TaskDetailPage />} />
        <Route path="/approvals" element={<ApprovalCenterPage />} />
      </Routes>
    </AppShell>
  );
}
