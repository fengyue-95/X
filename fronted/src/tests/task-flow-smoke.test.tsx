import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";

import { AuthProvider } from "../app/providers/auth-provider";
import { AppRouter } from "../app/router";

test("task creation flow navigates to detail page shell", async () => {
  render(
    <MemoryRouter initialEntries={["/tasks/new"]}>
      <AuthProvider>
        <AppRouter />
      </AuthProvider>
    </MemoryRouter>,
  );

  fireEvent.click(screen.getByRole("button", { name: "创建任务" }));

  expect(await screen.findByText("实时执行流")).toBeInTheDocument();
});
