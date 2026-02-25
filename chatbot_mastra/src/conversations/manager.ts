import { Agent } from "@mastra/core/agent";
import { config } from "../config.js";

interface HistoryMessage {
  role: "user" | "assistant";
  content: string;
}

interface ConversationState {
  id: string;
  history: HistoryMessage[];
}

interface TurnResult {
  response: string;
  conversation_id: string;
  turn_number: number;
  timestamp: string;
  system_type: string;
}

export class ConversationManager {
  private conversations = new Map<string, ConversationState>();
  private agent: Agent;
  private systemType: string;

  constructor(agent: Agent, mode: "mcp" | "baseline") {
    this.agent = agent;
    this.systemType = mode === "mcp" ? "gemini_mcp" : "gemini_baseline";
  }

  get activeCount(): number {
    return this.conversations.size;
  }

  startConversation(conversationId?: string): string {
    const id =
      conversationId ??
      `conv_${new Date().toISOString().replace(/[-:T.Z]/g, "").slice(0, 15)}`;

    this.conversations.set(id, { id, history: [] });
    console.log(`[${this.systemType.toUpperCase()}] New conversation: ${id}`);
    return id;
  }

  hasConversation(id: string): boolean {
    return this.conversations.has(id);
  }

  async processMessage(
    conversationId: string,
    userMessage: string
  ): Promise<TurnResult> {
    const conv = this.conversations.get(conversationId);
    if (!conv) {
      throw new Error(`Conversation ${conversationId} not found`);
    }

    try {
      // Build messages array for the agent
      const messages: Array<
        | { role: "user"; content: string }
        | { role: "assistant"; content: string }
      > = [];
      for (const msg of conv.history) {
        messages.push({ role: msg.role, content: msg.content });
      }
      messages.push({ role: "user", content: userMessage });

      // Call agent.generate() — Mastra handles the tool loop internally
      const result = await this.agent.generate(
        messages as Parameters<typeof this.agent.generate>[0],
        { maxSteps: 10 }
      );

      const assistantResponse = result.text ?? "Lo siento, no tengo respuesta en este momento.";

      // Update history
      conv.history.push({ role: "user", content: userMessage });
      conv.history.push({ role: "assistant", content: assistantResponse });

      // Trim history to MAX_HISTORY_TURNS * 2 messages
      const maxMessages = config.maxHistoryTurns * 2;
      if (conv.history.length > maxMessages) {
        conv.history = conv.history.slice(-maxMessages);
      }

      return {
        response: assistantResponse,
        conversation_id: conversationId,
        turn_number: Math.floor(conv.history.length / 2),
        timestamp: new Date().toISOString(),
        system_type: this.systemType,
      };
    } catch (e: unknown) {
      const errMsg = e instanceof Error ? e.message : String(e);
      console.error(
        `[${this.systemType.toUpperCase()}] Error processing turn: ${errMsg}`
      );

      // Record error in history (same as Python)
      conv.history.push({ role: "user", content: userMessage });
      conv.history.push({
        role: "assistant",
        content: `[ERROR: ${errMsg}]`,
      });

      return {
        response: `Lo siento, ha ocurrido un error procesando tu solicitud. Error: ${errMsg}`,
        conversation_id: conversationId,
        turn_number: Math.floor(conv.history.length / 2),
        timestamp: new Date().toISOString(),
        system_type: this.systemType,
      };
    }
  }

  getHistory(conversationId: string): HistoryMessage[] {
    return this.conversations.get(conversationId)?.history ?? [];
  }

  endConversation(conversationId: string): void {
    this.conversations.delete(conversationId);
    console.log(
      `[${this.systemType.toUpperCase()}] Conversation ${conversationId} ended`
    );
  }
}
