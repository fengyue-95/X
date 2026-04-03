import {
  ConversationMessageViewModel,
  MessageCard,
} from "./message-card";

interface ConversationThreadProps {
  messages?: ConversationMessageViewModel[];
  className?: string;
}

/** 会话线程只保留用户真正需要阅读的消息，把高密度执行细节留给 inspector。 */
export function ConversationThread({
  messages = [],
  className,
}: ConversationThreadProps) {
  const threadClassName = className
    ? `conversation-thread ${className}`
    : "conversation-thread";

  return (
    <section className={threadClassName}>
      <header className="conversation-thread__header">
        <p>Active Conversation</p>
        <h2>边聊边执行的任务线程</h2>
      </header>

      <div className="conversation-thread__stream">
        {messages.length === 0 ? (
          <article className="conversation-thread__empty">
            <strong>还没有任务消息，先输入你的目标。</strong>
            <p>系统会在这里持续输出计划、搜索结果、浏览器过程和审批动作。</p>
          </article>
        ) : (
          messages.map((message) => <MessageCard key={message.id} message={message} />)
        )}
      </div>
    </section>
  );
}
