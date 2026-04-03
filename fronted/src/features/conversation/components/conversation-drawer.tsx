import { useState } from "react";

import { BrowserPanel } from "../../task-detail/components/browser-panel";
import { GeneratedFilesPanel } from "../../task-detail/components/generated-files-panel";
import { SearchResultsPanel } from "../../task-detail/components/search-results-panel";

type DrawerTabKey = "search" | "browser" | "files";

const drawerTabs: Array<{ key: DrawerTabKey; label: string }> = [
  { key: "search", label: "搜索" },
  { key: "browser", label: "浏览器" },
  { key: "files", label: "文件" },
];

interface ConversationDrawerProps {
  onClose?: () => void;
}

/** 执行抽屉只承载搜索、浏览器和文件三类高频查看内容，避免重新长成旧版 inspector。 */
export function ConversationDrawer({ onClose }: ConversationDrawerProps) {
  const [activeTab, setActiveTab] = useState<DrawerTabKey>("search");

  return (
    <aside className="conversation-drawer">
      <header className="conversation-drawer__header">
        <div>
          <p>Execution Drawer</p>
          <h2>执行抽屉</h2>
        </div>
        <button
          className="conversation-drawer__close"
          type="button"
          aria-label="关闭工具抽屉"
          onClick={onClose}
        >
          收起
        </button>
      </header>

      <div className="conversation-drawer__tabs" role="tablist" aria-label="执行抽屉切换">
        {drawerTabs.map((tab) => (
          <button
            key={tab.key}
            aria-selected={activeTab === tab.key}
            className={
              activeTab === tab.key
                ? "conversation-drawer__tab conversation-drawer__tab--active"
                : "conversation-drawer__tab"
            }
            role="tab"
            type="button"
            onClick={() => setActiveTab(tab.key)}
          >
            {tab.label}
          </button>
        ))}
      </div>

      <div className="conversation-drawer__body">
        {activeTab === "search" ? <SearchResultsPanel /> : null}
        {activeTab === "browser" ? <BrowserPanel /> : null}
        {activeTab === "files" ? <GeneratedFilesPanel /> : null}
      </div>
    </aside>
  );
}
