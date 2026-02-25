import { Agent } from "@mastra/core/agent";
import { BASELINE_SYSTEM_PROMPT } from "../prompts/system-prompts.js";
import { createModel } from "../config.js";

export function createBaselineAgent(): Agent {
  return new Agent({
    id: "gemini-baseline",
    name: "gemini-baseline",
    instructions: BASELINE_SYSTEM_PROMPT,
    model: createModel(),
  });
}
