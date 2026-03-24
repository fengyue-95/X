import {
  ConversationMessageViewModel,
  MessageCard,
} from "./message-card";

interface ConversationThreadProps {
  messages?: ConversationMessageViewModel[];
}

export const defaultConversationMessages: ConversationMessageViewModel[] = [
  {
    id: "m-1",
    role: "user",
    messageType: "text",
    content: {
      text: "帮我研究目标网站，并说明登录后有哪些关键操作页面。",
    },
  },
  {
    id: "m-2",
    role: "assistant",
    messageType: "plan",
    content: {
      summary: "我会先拆分搜索、官网抓取和浏览器观察三个并行步骤。",
    },
  },
  {
    id: "m-3",
    role: "assistant",
    messageType: "search",
    content: {
      queries: ["官网", "帮助中心"],
      results: [
        {
          title: "官方文档",
          domain: "docs.example.com",
          summary: "命中登录说明和接口边界。",
        },
      ],
    },
  },
  {
    id: "m-4",
    role: "agent",
    messageType: "approval",
    content: {
      riskLevel: "high",
      actionSummary: "下一步将使用 Browser 登录并进入控制台页面，需要你确认。",
    },
  },
];

/** 会话线程只保留用户真正需要阅读的消息，把高密度执行细节留给 inspector。 */
export function ConversationThread({
  messages = defaultConversationMessages,
}: ConversationThreadProps) {
  return (
    <section className="conversation-thread">
      <header className="conversation-thread__header">
        <p>Active Conversation</p>
        <h2>边聊边执行的任务线程</h2>
      </header>

      <div className="conversation-thread__stream">
        {messages.map((message) => (
          <MessageCard key={message.id} message={message} />
        ))}
      </div>
    </section>
  );
}
