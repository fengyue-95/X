/** 统一封装前端 API 访问，避免页面组件直接拼接请求细节。 */

import { ConversationMessageViewModel } from "../../features/conversation/components/message-card";

export interface OverviewSnapshot {
  activeTasks: number;
  pendingApprovals: number;
  successRate: string;
  latestProject: string;
}

export interface CreateTaskPayload {
  goal: string;
  constraints: string;
  toolScope: string;
  riskMode: string;
}

export interface CreateTaskResponse {
  taskId: string;
}

export interface SendConversationMessagePayload {
  conversationId: string;
  text: string;
}

export interface SendConversationMessageResponse {
  message: ConversationMessageViewModel;
  taskId: string;
}

/** API 客户端当前先提供稳定接口，后续再接真实后端。 */
export class ApiClient {
  async fetchOverview(): Promise<OverviewSnapshot> {
    return {
      activeTasks: 3,
      pendingApprovals: 2,
      successRate: "94%",
      latestProject: "Alpha Workspace",
    };
  }

  async createTask(_payload: CreateTaskPayload): Promise<CreateTaskResponse> {
    return { taskId: "task-demo" };
  }

  async sendConversationMessage(
    payload: SendConversationMessagePayload,
  ): Promise<SendConversationMessageResponse> {
    return {
      message: {
        id: `message-${Date.now()}`,
        role: "user",
        messageType: "text",
        content: {
          text: payload.text,
        },
      },
      taskId: `task-${payload.conversationId}`,
    };
  }
}

/** 共享默认客户端，避免页面各自创建实例。 */
export const apiClient = new ApiClient();
