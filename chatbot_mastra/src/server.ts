import { Hono } from "hono";
import { ConversationManager } from "./conversations/manager.js";
import { config } from "./config.js";

export function createServer(
  manager: ConversationManager,
  mode: string
): Hono {
  const app = new Hono();

  const modeLabel =
    mode === "mcp"
      ? "GEMINI-MCP (Dynamic Tools)"
      : "GEMINI-BASELINE (Static Context)";

  // GET / — API info
  app.get("/", (c) =>
    c.json({
      message: "Chatbot Gemini API",
      version: "1.0.0",
      type: modeLabel,
      model: config.geminiModel,
      endpoints: {
        start: "/conversation/start",
        message: "/conversation/message",
        history: "/conversation/history/{conversation_id}",
        health: "/health",
      },
    })
  );

  // GET /health
  app.get("/health", (c) =>
    c.json({
      status: "healthy",
      mode,
      active_conversations: manager.activeCount,
    })
  );

  // POST /conversation/start
  app.post("/conversation/start", async (c) => {
    try {
      const body = (await c.req.json().catch(() => ({}))) as {
        conversation_id?: string;
      };
      const conversationId = manager.startConversation(body.conversation_id);

      const systemType = mode === "mcp" ? "GEMINI-MCP" : "GEMINI-BASELINE";
      return c.json({
        conversation_id: conversationId,
        message: "Conversacion iniciada. En que puedo ayudarte?",
        system_type: systemType,
      });
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : String(e);
      console.error(`Error starting conversation: ${msg}`);
      return c.json({ detail: msg }, 500);
    }
  });

  // POST /conversation/message
  app.post("/conversation/message", async (c) => {
    try {
      const body = (await c.req.json()) as {
        conversation_id: string;
        message: string;
      };

      if (!manager.hasConversation(body.conversation_id)) {
        return c.json(
          {
            detail: `Conversacion ${body.conversation_id} no encontrada`,
          },
          404
        );
      }

      const result = await manager.processMessage(
        body.conversation_id,
        body.message
      );

      return c.json({
        conversation_id: result.conversation_id,
        response: result.response,
        turn_number: result.turn_number,
        timestamp: result.timestamp,
      });
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : String(e);
      console.error(`Error processing message: ${msg}`);
      return c.json({ detail: msg }, 500);
    }
  });

  // POST /conversation/end
  app.post("/conversation/end", async (c) => {
    try {
      const body = (await c.req.json()) as { conversation_id: string };

      if (!manager.hasConversation(body.conversation_id)) {
        return c.json(
          {
            detail: `Conversacion ${body.conversation_id} no encontrada`,
          },
          404
        );
      }

      manager.endConversation(body.conversation_id);

      return c.json({
        message: `Conversacion ${body.conversation_id} finalizada`,
        status: "success",
      });
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : String(e);
      console.error(`Error ending conversation: ${msg}`);
      return c.json({ detail: msg }, 500);
    }
  });

  // GET /conversation/history/:id
  app.get("/conversation/history/:id", (c) => {
    const conversationId = c.req.param("id");

    if (!manager.hasConversation(conversationId)) {
      return c.json(
        {
          detail: `Conversacion ${conversationId} no encontrada`,
        },
        404
      );
    }

    const history = manager.getHistory(conversationId);

    return c.json({
      conversation_id: conversationId,
      history,
      total_turns: Math.floor(history.length / 2),
    });
  });

  return app;
}
