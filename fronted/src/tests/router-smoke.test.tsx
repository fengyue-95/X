import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";

import { AuthProvider } from "../app/providers/auth-provider";
import { AppRouter } from "../app/router";

test("defaults to login page", () => {
  render(
    <MemoryRouter initialEntries={["/"]}>
      <AuthProvider>
        <AppRouter />
      </AuthProvider>
    </MemoryRouter>,
  );

  expect(screen.getByLabelText("几何角色舞台")).toBeInTheDocument();
  expect(screen.getByRole("tab", { name: "登录" })).toBeInTheDocument();
});

test("legacy conversation route is no longer available after redesign reset", () => {
  render(
    <MemoryRouter initialEntries={["/conversations/1"]}>
      <AuthProvider>
        <AppRouter />
      </AuthProvider>
    </MemoryRouter>,
  );

  expect(screen.getByText("工作台正在重新设计")).toBeInTheDocument();
});
