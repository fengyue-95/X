interface ConversationSummary {
  id: string;
  title: string;
  lastEvent: string;
  isActive?: boolean;
}

interface ConversationSidebarProps {
  conversations?: ConversationSummary[];
}

const defaultConversations: ConversationSummary[] = [
  {
    id: "c-1",
    title: "OpenAI API 调研",
    lastEvent: "Researcher 正在整理官网证据",
    isActive: true,
  },
  { id: "c-2", title: "登录流回归", lastEvent: "Critic 等待审批决策" },
];

/** 任务侧边栏只负责切换任务上下文，不承载右侧高密度执行细节。 */
export function ConversationSidebar({
  conversations = defaultConversations,
}: ConversationSidebarProps) {
  return (
    <aside className="conversation-sidebar">
      <header className="conversation-sidebar__header">
        <p>Workspace</p>
        <h2>任务</h2>
      </header>

      <button className="conversation-sidebar__action" type="button">
        新建任务
      </button>

      <div className="conversation-sidebar__list">
        {conversations.map((conversation) => (
          <article
            aria-current={conversation.isActive ? "page" : undefined}
            className={
              conversation.isActive
                ? "conversation-sidebar__item conversation-sidebar__item--active"
                : "conversation-sidebar__item"
            }
            key={conversation.id}
          >
            <strong>{conversation.title}</strong>
            <span>{conversation.lastEvent}</span>
          </article>
        ))}
      </div>
    </aside>
  );
}
