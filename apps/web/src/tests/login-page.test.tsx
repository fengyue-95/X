import { fireEvent, render, screen } from "@testing-library/react";

import { LoginPage } from "../features/auth/pages/login-page";

test("login page renders login and register entry", () => {
  render(<LoginPage />);

  const authLayout = document.querySelector(".auth-layout");
  const tabList = screen.getByRole("tablist", { name: "认证方式切换" });
  const stage = screen.getByLabelText("几何角色舞台");

  expect(authLayout).toHaveAttribute("data-page-mode", "viewport-lock");
  expect(stage).toBeInTheDocument();
  expect(stage).toHaveAttribute("data-scene-layout", "single-row");
  expect(screen.getByText("Control Tower")).toBeInTheDocument();
  expect(screen.getByText("Agent Workspace")).toBeInTheDocument();
  expect(screen.getByRole("img", { name: "紫色长方形角色" })).toBeInTheDocument();
  expect(screen.getByRole("img", { name: "黑色长方形角色" })).toBeInTheDocument();
  expect(screen.getByRole("img", { name: "橙色半圆角色" })).toBeInTheDocument();
  expect(screen.getByRole("img", { name: "黄色圆角矩形角色" })).toBeInTheDocument();
  expect(screen.getByRole("tab", { name: "登录" })).toBeInTheDocument();
  expect(screen.getByRole("tab", { name: "注册" })).toBeInTheDocument();
  expect(screen.queryByText("登录后进入 chat-first 工作台")).not.toBeInTheDocument();
  expect(tabList.parentElement).toHaveClass("auth-tabs-wrap");
});

test("register form requires invite code field", () => {
  render(<LoginPage />);

  fireEvent.click(screen.getByRole("tab", { name: "注册" }));

  expect(screen.getByLabelText("邀请码")).toBeInTheDocument();
});

test("password focus turns characters into privacy mode", () => {
  render(<LoginPage />);

  const stage = screen.getByLabelText("几何角色舞台");

  expect(stage).toHaveAttribute("data-privacy-mode", "false");
  expect(stage).toHaveAttribute("data-privacy-pose", "direct-gaze");

  fireEvent.focus(screen.getByLabelText("密码"));

  expect(stage).toHaveAttribute("data-privacy-mode", "true");
  expect(stage).toHaveAttribute("data-privacy-pose", "averted-eyes");
});

test("characters keep tracking global pointer after leaving stage", () => {
  render(<LoginPage />);

  const stage = screen.getByLabelText("几何角色舞台");
  const purpleCharacter = screen.getByRole("img", { name: "紫色长方形角色" });
  const initialStyle = purpleCharacter.getAttribute("style");

  fireEvent.mouseMove(window, { clientX: 980, clientY: 120 });

  const movedStyle = purpleCharacter.getAttribute("style");
  expect(movedStyle).not.toEqual(initialStyle);

  fireEvent.mouseLeave(stage);
  fireEvent.mouseMove(window, { clientX: 80, clientY: 640 });

  expect(purpleCharacter.getAttribute("style")).not.toEqual(movedStyle);
});
