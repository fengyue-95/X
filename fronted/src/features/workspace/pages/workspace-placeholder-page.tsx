import { KeyboardEvent as ReactKeyboardEvent, useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";

import { useAuthSession } from "../../../app/providers/auth-provider";
import { authApiClient, UserInfo } from "../../../shared/api/auth";

interface ConversationRecord {
  id: string;
  title: string;
  preview: string;
  time: string;
}

/** 基于视觉稿生成的默认任务历史，等后端会话接口接入后可直接替换数据源。 */
function buildDefaultConversations(): ConversationRecord[] {
  const visibleRecords: ConversationRecord[] = [
    {
      id: "c-1",
      title: "生成一个在ai agent落地项...",
      preview: "生成一个在ai agent落地项目中，怎么去实...",
      time: "10:31",
    },
    {
      id: "c-2",
      title: "生成一份关于勾股定理的教...",
      preview: "education",
      time: "14:04",
    },
    {
      id: "c-3",
      title: "[勿删]查询明天南京到杭州...",
      preview: "travel",
      time: "01:02",
    },
    {
      id: "c-4",
      title: "【勿动】写一个俄罗斯方块...",
      preview: "【勿动】写一个俄罗斯方块小游戏",
      time: "13:50",
    },
    {
      id: "c-5",
      title: "【勿动】生成一个以夏天为...",
      preview: "【勿动】生成一个以夏天为主题图文并茂...",
      time: "13:13",
    },
    {
      id: "c-6",
      title: "生成一个以春天为主题图文...",
      preview: "生成一个以春天为主题图文并茂的ppt，图...",
      time: "00:46",
    },
    {
      id: "c-7",
      title: "生成一个以春天为主题图文...",
      preview: "生成一个以春天为主题图文并茂的ppt",
      time: "23:53",
    },
  ];

  const extraRecords = Array.from({ length: 10 }, (_, index) => ({
    id: `c-extra-${index + 1}`,
    title: `归档任务 ${index + 1}`,
    preview: "历史对话记录",
    time: `${String((index + 8) % 24).padStart(2, "0")}:12`,
  }));

  return [...visibleRecords, ...extraRecords];
}

function ChevronDownIcon() {
  return (
    <svg viewBox="0 0 20 20" aria-hidden="true">
      <path d="M5 7.5 10 12.5 15 7.5" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

function ChevronLeftIcon() {
  return (
    <svg viewBox="0 0 20 20" aria-hidden="true">
      <path d="M12.5 5 7.5 10l5 5" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

function ChevronRightIcon() {
  return (
    <svg viewBox="0 0 20 20" aria-hidden="true">
      <path d="m7.5 5 5 5-5 5" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

function SettingsIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M4 7h10" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
      <path d="M4 12h16" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
      <path d="M4 17h12" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
      <circle cx="16.5" cy="7" r="2.2" fill="none" stroke="currentColor" strokeWidth="1.8" />
      <circle cx="9" cy="12" r="2.2" fill="none" stroke="currentColor" strokeWidth="1.8" />
      <circle cx="18" cy="17" r="2.2" fill="none" stroke="currentColor" strokeWidth="1.8" />
    </svg>
  );
}

/** 登录后主工作台，布局与交互对齐 manus 风格。 */
export function WorkspacePlaceholderPage() {
  const navigate = useNavigate();
  const authSession = useAuthSession();
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);
  const [isSidebarHidden, setIsSidebarHidden] = useState(false);
  const [isConversationListCollapsed, setIsConversationListCollapsed] = useState(false);
  const [composerText, setComposerText] = useState("");
  const [userInfo, setUserInfo] = useState<UserInfo | null>(null);
  const [isUserInfoLoading, setIsUserInfoLoading] = useState(false);

  const fallbackDisplayName = authSession.currentUser?.displayName ?? "User";
  const conversationRecords = buildDefaultConversations();

  useEffect(() => {
    if (!authSession.currentUser) {
      return;
    }

    let cancelled = false;
    setIsUserInfoLoading(true);

    authApiClient.fetchUserInfo(authSession.currentUser.id)
      .then((payload) => {
        if (!cancelled) {
          setUserInfo(payload);
        }
      })
      .catch(() => {
        if (!cancelled) {
          setUserInfo(null);
        }
      })
      .finally(() => {
        if (!cancelled) {
          setIsUserInfoLoading(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, [authSession.currentUser]);

  useEffect(() => {
    function handleGlobalKeydown(event: KeyboardEvent) {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        handleQuickCreate();
      }
    }

    window.addEventListener("keydown", handleGlobalKeydown);
    return () => {
      window.removeEventListener("keydown", handleGlobalKeydown);
    };
  }, []);

  function handleQuickCreate() {
    setIsSidebarHidden(false);
    setComposerText((currentText) => (currentText.length > 0 ? currentText : "新建任务："));
    textareaRef.current?.focus();
  }

  function handleComposerKeydown(event: ReactKeyboardEvent<HTMLTextAreaElement>) {
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "enter") {
      event.preventDefault();
      textareaRef.current?.blur();
    }
  }

  async function handleLogout() {
    await authSession.logout();
    navigate("/", { replace: true });
  }

  const displayName = userInfo?.fullName || userInfo?.username || fallbackDisplayName;
  const userSubline = userInfo
    ? userInfo.email
    : isUserInfoLoading
      ? "加载中…"
      : authSession.currentUser?.email ?? "";
  const avatarLetter = displayName.slice(0, 1).toUpperCase() || "U";

  return (
    <section
      className={isSidebarHidden ? "workspace-shell workspace-shell--sidebar-hidden" : "workspace-shell"}
    >
      <div
        className={
          isSidebarHidden
            ? "workspace-sidebar-rail workspace-sidebar-rail--hidden"
            : "workspace-sidebar-rail"
        }
      >
        <aside className={isSidebarHidden ? "workspace-sidebar workspace-sidebar--hidden" : "workspace-sidebar"}>
          {isSidebarHidden ? null : (
            <>
              <div className="workspace-quick-create">
                <button
                  className="workspace-quick-create__main"
                  type="button"
                  aria-label="新建任务"
                  onClick={handleQuickCreate}
                >
                  <span className="workspace-quick-create__plus" aria-hidden="true">+</span>
                  <span>新建任务</span>
                </button>

                <div className="workspace-quick-create__hotkeys" aria-label="快速创建快捷键">
                  <button type="button" onClick={handleQuickCreate} aria-label="快捷键 Command">
                    ⌘
                  </button>
                  <button type="button" onClick={handleQuickCreate} aria-label="快捷键 K">
                    K
                  </button>
                </div>
              </div>

              <div className="workspace-conversation-header">
                <h2>
                  所有任务 <span>{conversationRecords.length}</span>
                </h2>
                <button
                  type="button"
                  aria-label={isConversationListCollapsed ? "展开对话记录" : "折叠对话记录"}
                  onClick={() => setIsConversationListCollapsed((current) => !current)}
                >
                  {isConversationListCollapsed ? <ChevronRightIcon /> : <ChevronDownIcon />}
                </button>
              </div>

              {isConversationListCollapsed ? null : (
                <div className="workspace-conversation-list">
                  {conversationRecords.map((record) => (
                    <article key={record.id} className="workspace-conversation-card">
                      <header>
                        <strong>{record.title}</strong>
                        <span>{record.time}</span>
                      </header>
                      <p>{record.preview}</p>
                    </article>
                  ))}
                </div>
              )}

              <div className="workspace-sidebar__footer">
                <button type="button" className="workspace-sidebar__settings" aria-label="打开设置">
                  <SettingsIcon />
                </button>
                <span className="workspace-sidebar__settings-badge">2</span>
              </div>
            </>
          )}
        </aside>
      </div>

      <section className="workspace-main-pane">
        <header className="workspace-main-pane__topbar">
          <div className="workspace-main-pane__left">
            <button
              type="button"
              className="workspace-toggle-sidebar"
              aria-label={isSidebarHidden ? "展开侧栏" : "收起侧栏"}
              onClick={() => setIsSidebarHidden((current) => !current)}
            >
              {isSidebarHidden ? <ChevronRightIcon /> : <ChevronLeftIcon />}
            </button>
            <strong>AYA</strong>
          </div>

          <div className="workspace-main-pane__user">
            <button type="button" className="workspace-logout" onClick={handleLogout}>
              退出登录
            </button>
            <article className="workspace-user-chip">
              <span>{avatarLetter}</span>
              <div>
                <strong>{displayName}</strong>
                <p>{userSubline}</p>
              </div>
            </article>
          </div>
        </header>

        <div className="workspace-chat-stage">
          <section className="workspace-chat-panel">
            <h1>我能为你做什么？</h1>

            <div className="workspace-chat-composer">
              <textarea
                ref={textareaRef}
                placeholder="分配一个任务或提出任何问题"
                value={composerText}
                onChange={(event) => setComposerText(event.target.value)}
                onKeyDown={handleComposerKeydown}
              />

              <footer>
                <button type="button" aria-label="添加附件">+</button>
                <button type="button" aria-label="发送消息">↑</button>
              </footer>
            </div>

            <div className="workspace-suggestion-row">
              <button type="button">🧳 规划出行</button>
              <button type="button">🧩 查天气</button>
              <button type="button">🚆 12306</button>
              <button type="button">✏️ 旅游推荐</button>
              <button type="button">更多</button>
            </div>
          </section>
        </div>
      </section>
    </section>
  );
}
