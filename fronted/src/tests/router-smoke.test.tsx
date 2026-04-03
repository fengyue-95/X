import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";

import { AuthProvider } from "../app/providers/auth-provider";
import { AppRouter } from "../app/router";

afterEach(() => {
  document.cookie = "control_tower_session_present=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/";
  vi.unstubAllGlobals();
});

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

  expect(screen.getByRole("tab", { name: "登录" })).toBeInTheDocument();
});

test("restores workspace session from cookie after refresh", async () => {
  document.cookie = "control_tower_session_present=1; path=/";

  vi.stubGlobal("fetch", vi.fn(async (input: RequestInfo | URL) => {
    const requestUrl = String(input);

    if (requestUrl.endsWith("/api/auth/session")) {
      return new Response(JSON.stringify({
        user_id: "2",
        email: "user@example.com",
        display_name: "Control Tower User",
      }), {
        status: 200,
        headers: {
          "Content-Type": "application/json",
        },
      });
    }

    if (requestUrl.includes("/api/user/info?user_id=2")) {
      return new Response(JSON.stringify({
        id: 2,
        username: "fengyue",
        email: "user@example.com",
        is_active: true,
        is_superuser: false,
        full_name: "fengyue",
      }), {
        status: 200,
        headers: {
          "Content-Type": "application/json",
        },
      });
    }

    throw new Error(`unexpected request: ${requestUrl}`);
  }));

  render(
    <MemoryRouter initialEntries={["/workspace"]}>
      <AuthProvider>
        <AppRouter />
      </AuthProvider>
    </MemoryRouter>,
  );

  expect(await screen.findByText("我能为你做什么？")).toBeInTheDocument();
});
