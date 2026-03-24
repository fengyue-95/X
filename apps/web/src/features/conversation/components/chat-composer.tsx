/** 输入框区域先稳定 chat-first 页面骨架，后续真正接入消息发送和流式状态。 */
export function ChatComposer() {
  return (
    <section className="chat-composer">
      <label className="chat-composer__field">
        <span>输入任务目标</span>
        <textarea placeholder="输入任务目标，系统会边聊边执行" />
      </label>

      <div className="chat-composer__actions">
        <button className="chat-composer__ghost" type="button">
          添加附件
        </button>
        <button className="chat-composer__primary" type="button">
          发送任务
        </button>
      </div>
    </section>
  );
}
