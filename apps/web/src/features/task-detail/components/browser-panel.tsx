import { SectionCard } from "../../../shared/ui/section-card";

export interface BrowserSessionViewModel {
  currentUrl: string;
  latestActions: string[];
  latestSnapshot?: string;
}

interface BrowserPanelProps {
  session?: BrowserSessionViewModel;
}

const defaultSession: BrowserSessionViewModel = {
  currentUrl: "https://example.com",
  latestActions: ["open homepage", "capture snapshot"],
  latestSnapshot: "/tmp/example.png",
};

/** 浏览器面板负责展示当前 URL、最近动作和最新快照。 */
export function BrowserPanel({ session = defaultSession }: BrowserPanelProps) {
  return (
    <SectionCard
      title="浏览器现场"
      description="把浏览器执行过程显性化，避免它退化成不可解释的黑盒日志。"
      accent="Browser"
    >
      <div className="browser-panel">
        <div className="browser-panel__surface">
          <span className="browser-panel__url">{session.currentUrl}</span>
          {session.latestSnapshot ? (
            <div className="browser-panel__snapshot">{session.latestSnapshot}</div>
          ) : null}
        </div>

        <div className="browser-panel__actions">
          {session.latestActions.map((action) => (
            <p key={action}>{action}</p>
          ))}
        </div>
      </div>
    </SectionCard>
  );
}
