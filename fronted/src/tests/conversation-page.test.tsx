import { fireEvent, render, screen } from "@testing-library/react";

import { ConversationPage } from "../features/conversation/pages/conversation-page";
import { MessageCard } from "../features/conversation/components/message-card";

test("conversation page renders task list and chat workspace by default", () => {
  render(<ConversationPage />);

  expect(screen.getByText("任务")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "新建任务" })).toBeInTheDocument();
  expect(screen.getByPlaceholderText("输入任务目标，系统会边聊边执行")).toBeInTheDocument();
  expect(screen.getByText("还没有任务消息，先输入你的目标。")).toBeInTheDocument();
  expect(screen.queryByText("执行检查器")).not.toBeInTheDocument();
  expect(screen.getByRole("main")).toHaveClass("page-frame", "page-frame--fullbleed");
});

test("conversation page can hide sidebar and open execution drawer", () => {
  render(<ConversationPage />);

  fireEvent.click(screen.getByRole("button", { name: "隐藏任务列表" }));
  expect(screen.queryByText("任务")).not.toBeInTheDocument();

  fireEvent.click(screen.getByRole("button", { name: "显示任务列表" }));
  expect(screen.getByText("任务")).toBeInTheDocument();

  fireEvent.click(screen.getByRole("button", { name: "打开工具抽屉" }));

  expect(screen.queryByText("任务")).not.toBeInTheDocument();
  expect(screen.getByText("执行抽屉")).toBeInTheDocument();
  expect(screen.getByRole("tab", { name: "搜索" })).toBeInTheDocument();
  expect(screen.getByRole("tab", { name: "浏览器" })).toBeInTheDocument();
  expect(screen.getByRole("tab", { name: "文件" })).toBeInTheDocument();
});

test("conversation page keeps full-height shell while chat and drawer scroll internally", () => {
  render(<ConversationPage />);

  fireEvent.click(screen.getByRole("button", { name: "打开工具抽屉" }));

  expect(document.querySelector(".conversation-layout")).toHaveClass("conversation-layout");
  expect(document.querySelector(".conversation-workspace")).toHaveClass(
    "conversation-workspace",
    "conversation-workspace--bounded",
  );
  expect(document.querySelector(".conversation-stage")).toHaveClass(
    "conversation-stage",
    "conversation-stage--bounded",
    "conversation-stage--drawer-open",
  );
  expect(document.querySelector(".conversation-chat-pane")).toHaveClass(
    "conversation-chat-pane",
    "conversation-chat-pane--bounded",
  );
  expect(document.querySelector(".conversation-thread")).toHaveClass(
    "conversation-thread",
    "conversation-thread--scroll-shell",
  );
  expect(document.querySelector(".chat-composer")).toHaveClass(
    "chat-composer",
    "chat-composer--docked",
  );
  expect(document.querySelector(".conversation-thread__stream")).toHaveClass("conversation-thread__stream");
  expect(document.querySelector(".conversation-drawer__body")).toHaveClass("conversation-drawer__body");
});

test("message card renders search content", () => {
  render(
    <MessageCard
      message={{
        id: "message-1",
        role: "assistant",
        messageType: "search",
        content: {
          queries: ["官网"],
          results: [
            {
              title: "OpenAI Docs",
              domain: "platform.openai.com",
              summary: "官方说明",
            },
          ],
        },
      }}
    />,
  );

  expect(screen.getByText("官网")).toBeInTheDocument();
  expect(screen.getByText("platform.openai.com")).toBeInTheDocument();
});
