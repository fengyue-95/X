import { fireEvent, render, screen } from "@testing-library/react";

import { LoginPage } from "../features/auth/pages/login-page";

test("login page renders login and register entry", () => {
  render(<LoginPage />);

  expect(screen.getByRole("tab", { name: "登录" })).toBeInTheDocument();
  expect(screen.getByRole("tab", { name: "注册" })).toBeInTheDocument();
});

test("register form requires invite code field", () => {
  render(<LoginPage />);

  fireEvent.click(screen.getByRole("tab", { name: "注册" }));

  expect(screen.getByLabelText("邀请码")).toBeInTheDocument();
});
