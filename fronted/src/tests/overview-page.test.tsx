import { render, screen } from "@testing-library/react";

import { OverviewPage } from "../features/overview/pages/overview-page";

test("overview shows active task summary", () => {
  render(
    <OverviewPage
      data={{
        activeTasks: 3,
        pendingApprovals: 2,
        successRate: "94%",
        latestProject: "Alpha Workspace",
      }}
    />,
  );

  expect(screen.getByText("运行中任务")).toBeInTheDocument();
  expect(screen.getByText("3")).toBeInTheDocument();
  expect(screen.getByText("待审批动作")).toBeInTheDocument();
});
