import { useState } from "react";

import { apiClient } from "../../../shared/api/client";
import { ChatComposer } from "../components/chat-composer";
import { ConversationDrawer } from "../components/conversation-drawer";
import { ConversationSidebar } from "../components/conversation-sidebar";
import { ConversationThread } from "../components/conversation-thread";
import { ConversationMessageViewModel } from "../components/message-card";
import { PageFrame } from "../../../shared/ui/page-frame";

/** 会话页负责协调任务列表、聊天主舞台和执行抽屉三者的布局状态。 */
export function ConversationPage() {
  const [messages, setMessages] = useState<ConversationMessageViewModel[]>([]);
  const [isSidebarVisible, setIsSidebarVisible] = useState(true);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);

  async function handleSendMessage(text: string) {
    const response = await apiClient.sendConversationMessage({
      conversationId: "1",
      text,
    });

    setMessages((currentMessages) => [...currentMessages, response.message]);
  }

  function handleOpenDrawer() {
    setIsDrawerOpen(true);
    setIsSidebarVisible(false);
  }

  function handleCloseDrawer() {
    setIsDrawerOpen(false);
  }

  const shouldRenderSidebar = isSidebarVisible && !isDrawerOpen;
  const layoutClassName = shouldRenderSidebar
    ? "conversation-layout conversation-layout--sidebar-visible"
    : "conversation-layout conversation-layout--sidebar-hidden";
  const stageClassName = isDrawerOpen
    ? "conversation-stage conversation-stage--drawer-open"
    : "conversation-stage";

  return (
    <PageFrame fullBleed>
      <section className={layoutClassName}>
        {shouldRenderSidebar ? <ConversationSidebar /> : null}

        <section className="conversation-workspace conversation-workspace--bounded">
          <header className="conversation-workspace__header">
            <div className="conversation-workspace__summary">
              <p>Active Task</p>
              <h1>新任务会话</h1>
              <span>先在底部输入目标，系统会在这里持续生成对话、计划和执行反馈。</span>
            </div>

            <div className="conversation-workspace__actions">
              {isDrawerOpen ? null : (
                <button
                  className="conversation-workspace__button conversation-workspace__button--ghost"
                  type="button"
                  onClick={() => setIsSidebarVisible((current) => !current)}
                >
                  {isSidebarVisible ? "隐藏任务列表" : "显示任务列表"}
                </button>
              )}
              <button
                className="conversation-workspace__button conversation-workspace__button--primary"
                type="button"
                onClick={isDrawerOpen ? handleCloseDrawer : handleOpenDrawer}
              >
                {isDrawerOpen ? "关闭工具抽屉" : "打开工具抽屉"}
              </button>
            </div>
          </header>

          <div className={`${stageClassName} conversation-stage--bounded`}>
            <div className="conversation-chat-pane conversation-chat-pane--bounded">
              <ConversationThread
                className="conversation-thread--scroll-shell"
                messages={messages}
              />
              <ChatComposer className="chat-composer--docked" onSubmit={handleSendMessage} />
            </div>

            {isDrawerOpen ? <ConversationDrawer onClose={handleCloseDrawer} /> : null}
          </div>
        </section>
      </section>
    </PageFrame>
  );
}
