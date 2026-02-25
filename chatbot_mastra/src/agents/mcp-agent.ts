import { Agent } from "@mastra/core/agent";
import { MCP_SYSTEM_PROMPT } from "../prompts/system-prompts.js";
import { createModel } from "../config.js";
import {
  searchDocumentation,
  queryKnowledgeBase,
  checkTicketStatus,
  getOnboardingInfo,
} from "../tools/index.js";

export function createMcpAgent(): Agent {
  return new Agent({
    id: "gemini-mcp",
    name: "gemini-mcp",
    instructions: MCP_SYSTEM_PROMPT,
    model: createModel(),
    tools: {
      search_documentation: searchDocumentation,
      query_knowledge_base: queryKnowledgeBase,
      check_ticket_status: checkTicketStatus,
      get_onboarding_info: getOnboardingInfo,
    },
  });
}
