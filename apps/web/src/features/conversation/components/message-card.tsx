export type ConversationMessageType =
  | "text"
  | "plan"
  | "search"
  | "browser"
  | "approval"
  | "result";

export interface ConversationMessageViewModel {
  id: string;
  role: "user" | "assistant" | "system" | "agent";
  messageType: ConversationMessageType;
  content: Record<string, unknown>;
}

interface MessageCardProps {
  message: ConversationMessageViewModel;
}

/** 消息卡片统一承载聊天线程里的多种载荷，避免线程组件里出现大片条件胶水。 */
export function MessageCard({ message }: MessageCardProps) {
  if (message.messageType === "search") {
    const queries = Array.isArray(message.content.queries) ? message.content.queries : [];
    const results = Array.isArray(message.content.results) ? message.content.results : [];

    return (
      <article className={`message-card message-card--${message.role}`}>
        <header className="message-card__meta">
          <span>搜索</span>
          <strong>{message.role}</strong>
        </header>
        <div className="message-card__query-row">
          {queries.map((query) => (
            <span className="query-tag" key={String(query)}>
              {String(query)}
            </span>
          ))}
        </div>
        <div className="message-card__result-list">
          {results.map((result, index) => {
            const resultRecord =
              typeof result === "object" && result !== null ? (result as Record<string, unknown>) : {};

            return (
              <section className="message-card__result" key={`${String(resultRecord.domain)}-${index}`}>
                <strong>{String(resultRecord.title ?? "未命名结果")}</strong>
                <span>{String(resultRecord.domain ?? "")}</span>
                <p>{String(resultRecord.summary ?? "")}</p>
              </section>
            );
          })}
        </div>
      </article>
    );
  }

  if (message.messageType === "approval") {
    return (
      <article className={`message-card message-card--${message.role}`}>
        <header className="message-card__meta">
          <span>审批</span>
          <strong>{String(message.content.riskLevel ?? "unknown")}</strong>
        </header>
        <p className="message-card__text">{String(message.content.actionSummary ?? "")}</p>
      </article>
    );
  }

  return (
    <article className={`message-card message-card--${message.role}`}>
      <header className="message-card__meta">
        <span>{message.messageType}</span>
        <strong>{message.role}</strong>
      </header>
      <p className="message-card__text">{String(message.content.text ?? message.content.summary ?? "")}</p>
    </article>
  );
}
