/** 统一封装 JSON 请求，避免各个 API 模块重复处理 base url、序列化和错误解析。 */

interface JsonRequestOptions {
  method?: "GET" | "POST" | "PUT" | "PATCH" | "DELETE";
  body?: unknown;
}

/** 约束最小错误结构，保证前端能稳定展示后端 detail。 */
interface ErrorPayload {
  detail?: string;
}

/** 用显式类型守卫判断响应是否携带后端 detail，避免直接对泛型对象做 in 判断。 */
function hasErrorDetail(payload: unknown): payload is ErrorPayload {
  return typeof payload === "object" && payload !== null && "detail" in payload;
}

/** 解析当前环境下的 API 基地址，开发期默认回退到本地后端。 */
function resolveApiBaseUrl(): string {
  const configuredBaseUrl = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";
  return configuredBaseUrl.replace(/\/+$/, "");
}

/** 发起 JSON 请求并统一把失败响应转换成 Error，避免页面层关心协议细节。 */
export async function requestJson<TResponse>(
  path: string,
  options: JsonRequestOptions = {},
): Promise<TResponse> {
  const response = await fetch(`${resolveApiBaseUrl()}${path}`, {
    method: options.method ?? "GET",
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
    },
    body: options.body === undefined ? undefined : JSON.stringify(options.body),
  });

  const payload = (await response.json()) as TResponse | ErrorPayload;

  if (!response.ok) {
    throw new Error(
      hasErrorDetail(payload) && typeof payload.detail === "string"
        ? payload.detail
        : "request failed",
    );
  }

  return payload as TResponse;
}
