import { render, screen } from "@testing-library/react";

import { ApprovalCenterPage } from "../features/approvals/pages/approval-center-page";

test("approval center renders risk and action summary", () => {
  render(
    <ApprovalCenterPage
      items={[
        {
          id: "a-1",
          riskLevel: "high",
          actionSummary: "执行 shell 修改",
          scope: "repo",
        },
      ]}
    />,
  );

  expect(screen.getByText("执行 shell 修改")).toBeInTheDocument();
  expect(screen.getByText("high")).toBeInTheDocument();
  expect(screen.getByText("repo")).toBeInTheDocument();
});
