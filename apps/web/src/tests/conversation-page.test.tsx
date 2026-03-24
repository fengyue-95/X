import { render, screen } from "@testing-library/react";

import { ConversationPage } from "../features/conversation/pages/conversation-page";
import { MessageCard } from "../features/conversation/components/message-card";

test("conversation page renders sidebar thread composer and inspector", () => {
  render(<ConversationPage />);

  expect(screen.getByText("会话")).toBeInTheDocument();
  expect(screen.getByPlaceholderText("输入任务目标，系统会边聊边执行")).toBeInTheDocument();
  expect(screen.getByText("执行检查器")).toBeInTheDocument();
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
