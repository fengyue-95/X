import { PageFrame } from "../../../shared/ui/page-frame";

/** 登录页先提供清晰的产品入口，不在这个阶段提前引入真实表单逻辑。 */
export function LoginPage() {
  return (
    <PageFrame>
      <h1>Control Tower</h1>
      <p>多 Agent 任务控制台</p>
    </PageFrame>
  );
}
