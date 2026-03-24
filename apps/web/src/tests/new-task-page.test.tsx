import { render, screen } from "@testing-library/react";

import { NewTaskPage } from "../features/task-create/pages/new-task-page";

test("new task page renders structured task form", () => {
  render(<NewTaskPage />);

  expect(screen.getByLabelText("任务目标")).toBeInTheDocument();
  expect(screen.getByLabelText("约束条件")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "创建任务" })).toBeInTheDocument();
});
