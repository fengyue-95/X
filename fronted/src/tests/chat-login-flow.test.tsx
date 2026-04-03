import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";

import { AppRouter } from "../app/router";
import { AuthProvider } from "../app/providers/auth-provider";

afterEach(() => {
  vi.unstubAllGlobals();
});

/** 统一返回一个最小 JSON Response，避免每个认证测试重复拼装 fetch mock。 */
function createJsonResponse(payload: unknown) {
  return Promise.resolve(
    new Response(JSON.stringify(payload), {
      status: 200,
      headers: {
        "Content-Type": "application/json",
      },
    }),
  );
}

test("login success navigates to workspace placeholder page", async () => {
  const fetchMock = vi.fn(async (input: RequestInfo | URL) => {
    const requestUrl = String(input);

    if (requestUrl.endsWith("/api/auth/login")) {
      return createJsonResponse({
        access_token: "access-user-2",
        refresh_token: "refresh-user-2",
        user: {
          user_id: "user-2",
          email: "user@example.com",
          display_name: "Control Tower User",
        },
      });
    }

    throw new Error(`unexpected request: ${requestUrl}`);
  });

  vi.stubGlobal("fetch", fetchMock);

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

  expect(await screen.findByText("工作台正在重新设计")).toBeInTheDocument();
  expect(fetchMock).toHaveBeenCalledWith(
    "http://localhost:8000/api/auth/login",
    expect.objectContaining({
      method: "POST",
    }),
  );
});

test("register success creates session and navigates to workspace placeholder page", async () => {
  const fetchMock = vi.fn(async (input: RequestInfo | URL) => {
    const requestUrl = String(input);

    if (requestUrl.endsWith("/api/auth/register")) {
      return createJsonResponse({
        user_id: "user-9",
        email: "new-user@example.com",
        display_name: "fengyue",
      });
    }

    if (requestUrl.endsWith("/api/auth/login")) {
      return createJsonResponse({
        access_token: "access-user-9",
        refresh_token: "refresh-user-9",
        user: {
          user_id: "user-9",
          email: "new-user@example.com",
          display_name: "fengyue",
        },
      });
    }

    throw new Error(`unexpected request: ${requestUrl}`);
  });

  vi.stubGlobal("fetch", fetchMock);

  render(
    <MemoryRouter initialEntries={["/"]}>
      <AuthProvider>
        <AppRouter />
      </AuthProvider>
    </MemoryRouter>,
  );

  fireEvent.click(screen.getByRole("tab", { name: "注册" }));
  fireEvent.change(screen.getByLabelText("显示名"), {
    target: { value: "fengyue" },
  });
  fireEvent.change(screen.getByLabelText("邮箱"), {
    target: { value: "new-user@example.com" },
  });
  fireEvent.change(screen.getByLabelText("密码"), {
    target: { value: "secret-123" },
  });
  fireEvent.change(screen.getByLabelText("邀请码"), {
    target: { value: "INVITE-1" },
  });
  fireEvent.click(screen.getByRole("button", { name: "注册并创建账号" }));

  expect(await screen.findByText("工作台正在重新设计")).toBeInTheDocument();
  expect(fetchMock).toHaveBeenNthCalledWith(
    1,
    "http://localhost:8000/api/auth/register",
    expect.objectContaining({
      method: "POST",
    }),
  );
  expect(fetchMock).toHaveBeenNthCalledWith(
    2,
    "http://localhost:8000/api/auth/login",
    expect.objectContaining({
      method: "POST",
    }),
  );
});
