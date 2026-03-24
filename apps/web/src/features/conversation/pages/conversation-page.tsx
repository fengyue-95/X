import { ChatComposer } from "../components/chat-composer";
import { ConversationSidebar } from "../components/conversation-sidebar";
import { ConversationThread } from "../components/conversation-thread";
import { RunInspector } from "../components/run-inspector";
import { PageFrame } from "../../../shared/ui/page-frame";

/** 会话页是新的产品主舞台：左边切会话，中间看线程和输入框，右边看执行细节。 */
export function ConversationPage() {
  return (
    <PageFrame>
      <section className="conversation-layout">
        <ConversationSidebar />

        <div className="conversation-main">
          <ConversationThread />
          <ChatComposer />
        </div>

        <RunInspector />
      </section>
    </PageFrame>
  );
}
