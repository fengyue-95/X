import { useState } from "react";

import { apiClient } from "../../../shared/api/client";
import { ChatComposer } from "../components/chat-composer";
import { ConversationSidebar } from "../components/conversation-sidebar";
import {
  ConversationThread,
  defaultConversationMessages,
} from "../components/conversation-thread";
import { RunInspector } from "../components/run-inspector";
import { PageFrame } from "../../../shared/ui/page-frame";

/** 会话页是新的产品主舞台：左边切会话，中间看线程和输入框，右边看执行细节。 */
export function ConversationPage() {
  const [messages, setMessages] = useState(defaultConversationMessages);

  async function handleSendMessage(text: string) {
    const response = await apiClient.sendConversationMessage({
      conversationId: "1",
      text,
    });

    setMessages((currentMessages) => [...currentMessages, response.message]);
  }

  return (
    <PageFrame>
      <section className="conversation-layout">
        <ConversationSidebar />

        <div className="conversation-main">
          <ConversationThread messages={messages} />
          <ChatComposer onSubmit={handleSendMessage} />
        </div>

        <RunInspector />
      </section>
    </PageFrame>
  );
}
