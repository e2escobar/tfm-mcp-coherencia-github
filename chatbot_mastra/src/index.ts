import { serve } from "@hono/node-server";
import { parseArgs } from "node:util";
import { config, validateConfig } from "./config.js";
import { createMcpAgent } from "./agents/mcp-agent.js";
import { createBaselineAgent } from "./agents/baseline-agent.js";
import { ConversationManager } from "./conversations/manager.js";
import { createServer } from "./server.js";

// Parse CLI arguments
const { values } = parseArgs({
  options: {
    mode: { type: "string", default: "baseline" },
    port: { type: "string", default: String(config.port) },
    host: { type: "string", default: config.host },
  },
  strict: false,
});

const mode = (values.mode as string) === "mcp" ? "mcp" : "baseline";
const port = parseInt(values.port as string, 10);
const host = values.host as string;

// Validate config
validateConfig();

// Create agent based on mode
const agent = mode === "mcp" ? createMcpAgent() : createBaselineAgent();

// Create conversation manager and HTTP server
const manager = new ConversationManager(agent, mode);
const app = createServer(manager, mode);

console.log("=".repeat(60));
console.log(`CHATBOT GEMINI (MASTRA) - Mode: ${mode.toUpperCase()}`);
console.log(`Model: ${config.geminiModel}`);
console.log(`Port: ${port}`);
console.log("=".repeat(60));

serve({ fetch: app.fetch, port, hostname: host }, (info) => {
  console.log(`Server listening on http://${host}:${info.port}`);
});
