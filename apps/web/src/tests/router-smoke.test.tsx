import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";

import { AppRouter } from "../app/router";

test("defaults to login page", () => {
  render(
    <MemoryRouter initialEntries={["/"]}>
      <AppRouter />
    </MemoryRouter>,
  );

  expect(screen.getByRole("heading", { name: "Control Tower" })).toBeInTheDocument();
});
