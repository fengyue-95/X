import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";

import { AppRouter } from "../app/router";
import { AuthProvider } from "../app/providers/auth-provider";

test("login success navigates to conversation page and sends a message", async () => {
  render(
    <MemoryRouter initialEntries={["/"]}>
      <AuthProvider>
        <AppRouter />
      </AuthProvider>
    </MemoryRouter>,
  );

  fireEvent.change(screen.getByLabelText("邮箱"), {
    target: { value: "user@example.com" },
  });
  fireEvent.change(screen.getByLabelText("密码"), {
    target: { value: "secret" },
  });
  fireEvent.click(screen.getByRole("button", { name: "登录" }));

  expect(await screen.findByText("执行检查器")).toBeInTheDocument();

  fireEvent.change(screen.getByPlaceholderText("输入任务目标，系统会边聊边执行"), {
    target: { value: "调研官网并总结接口能力" },
  });
  fireEvent.click(screen.getByRole("button", { name: "发送任务" }));

  expect(await screen.findByText("调研官网并总结接口能力")).toBeInTheDocument();
});
