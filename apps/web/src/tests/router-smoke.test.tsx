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

  expect(screen.getByRole("heading", { name: "Control Tower" })).toBeInTheDocument();
});
