import { useState } from "react";

interface ChatComposerProps {
  onSubmit?: (text: string) => Promise<void> | void;
  className?: string;
}

/** 输入框区域负责把用户目标发送给会话页，上层再决定是否写入后端或本地状态。 */
export function ChatComposer({ onSubmit, className }: ChatComposerProps) {
  const [text, setText] = useState("");
  const composerClassName = className ? `chat-composer ${className}` : "chat-composer";

  async function handleSubmit() {
    const normalizedText = text.trim();

    if (normalizedText.length === 0) {
      return;
    }

    await onSubmit?.(normalizedText);
    setText("");
  }

  return (
    <section className={composerClassName}>
      <label className="chat-composer__field">
        <span>输入任务目标</span>
        <textarea
          placeholder="输入任务目标，系统会边聊边执行"
          value={text}
          onChange={(event) => setText(event.target.value)}
        />
      </label>

      <div className="chat-composer__actions">
        <button className="chat-composer__ghost" type="button">
          添加附件
        </button>
        <button className="chat-composer__primary" type="button" onClick={handleSubmit}>
          发送任务
        </button>
      </div>
    </section>
  );
}
