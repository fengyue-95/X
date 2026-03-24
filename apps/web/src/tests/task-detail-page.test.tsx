import { render, screen } from "@testing-library/react";

import { BrowserPanel } from "../features/task-detail/components/browser-panel";
import { SearchResultsPanel } from "../features/task-detail/components/search-results-panel";
import { TaskDetailPage } from "../features/task-detail/pages/task-detail-page";

test("task detail shows dag timeline search and browser panels", () => {
  render(<TaskDetailPage />);

  expect(screen.getByText("执行计划")).toBeInTheDocument();
  expect(screen.getByText("实时执行流")).toBeInTheDocument();
  expect(screen.getByText("搜索结果")).toBeInTheDocument();
  expect(screen.getByText("浏览器现场")).toBeInTheDocument();
});

test("search results panel renders query tags and source cards", () => {
  render(
    <SearchResultsPanel
      queries={["官网", "API 文档"]}
      results={[
        {
          title: "Docs",
          domain: "platform.openai.com",
          summary: "官方文档摘要",
          sourceType: "docs",
        },
      ]}
    />,
  );

  expect(screen.getByText("官网")).toBeInTheDocument();
  expect(screen.getByText("platform.openai.com")).toBeInTheDocument();
});

test("browser panel renders current url and latest actions", () => {
  render(
    <BrowserPanel
      session={{
        currentUrl: "https://example.com",
        latestActions: ["click login"],
        latestSnapshot: "/tmp/example.png",
      }}
    />,
  );

  expect(screen.getByText("https://example.com")).toBeInTheDocument();
  expect(screen.getByText("click login")).toBeInTheDocument();
});
