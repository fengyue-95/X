import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";

import { AppRouter } from "../app/router";

test("task creation flow navigates to detail page shell", async () => {
  render(
    <MemoryRouter initialEntries={["/tasks/new"]}>
      <AppRouter />
    </MemoryRouter>,
  );

  fireEvent.click(screen.getByRole("button", { name: "创建任务" }));

  expect(await screen.findByText("实时执行流")).toBeInTheDocument();
});
