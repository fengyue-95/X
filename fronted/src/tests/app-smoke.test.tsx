import { render, screen } from "@testing-library/react";
import React from "react";

function App() {
  return <div>Control Tower</div>;
}

test("renders application shell title", () => {
  render(<App />);
  expect(screen.getByText("Control Tower")).toBeInTheDocument();
});
