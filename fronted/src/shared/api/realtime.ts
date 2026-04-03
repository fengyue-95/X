/** 统一封装任务实时流客户端，避免页面直接操作原生 WebSocket。 */

export interface RealtimeTaskEvent {
  eventType: string;
  taskId: string;
  payload: Record<string, unknown>;
}

/** 会话流事件和 task 流事件分开建模，便于聊天线程和右侧 inspector 走不同订阅。 */
export interface RealtimeConversationEvent {
  eventType: string;
  conversationId: string;
  payload: Record<string, unknown>;
}

export interface TaskStreamSubscription {
  close: () => void;
}

/** 当前阶段先稳定订阅接口，后续再接真实 WebSocket。 */
export class RealtimeClient {
  subscribeToTask(
    _taskId: string,
    _onEvent: (event: RealtimeTaskEvent) => void,
  ): TaskStreamSubscription {
    return {
      close() {
        return undefined;
      },
    };
  }

  subscribeToConversation(
    _conversationId: string,
    _onEvent: (event: RealtimeConversationEvent) => void,
  ): TaskStreamSubscription {
    return {
      close() {
        return undefined;
      },
    };
  }
}

/** 共享默认实时客户端。 */
export const realtimeClient = new RealtimeClient();
