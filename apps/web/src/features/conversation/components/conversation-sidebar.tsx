interface ConversationSummary {
  id: string;
  title: string;
  lastEvent: string;
}

interface ConversationSidebarProps {
  conversations?: ConversationSummary[];
}

const defaultConversations: ConversationSummary[] = [
  { id: "c-1", title: "OpenAI API 调研", lastEvent: "Researcher 正在整理官网证据" },
  { id: "c-2", title: "登录流回归", lastEvent: "Critic 等待审批决策" },
];

/** 会话侧边栏只负责切换上下文和展示最近活跃度，不承载执行细节。 */
export function ConversationSidebar({
  conversations = defaultConversations,
}: ConversationSidebarProps) {
  return (
    <aside className="conversation-sidebar">
      <header className="conversation-sidebar__header">
        <p>Workspace</p>
        <h2>会话</h2>
      </header>

      <button className="conversation-sidebar__action" type="button">
        新建会话
      </button>

      <div className="conversation-sidebar__list">
        {conversations.map((conversation) => (
          <article className="conversation-sidebar__item" key={conversation.id}>
            <strong>{conversation.title}</strong>
            <span>{conversation.lastEvent}</span>
          </article>
        ))}
      </div>
    </aside>
  );
}
