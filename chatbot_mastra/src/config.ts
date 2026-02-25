import dotenv from "dotenv";
import { createGoogleGenerativeAI } from "@ai-sdk/google";

dotenv.config();

export const config = {
  geminiApiKey: process.env.GEMINI_API_KEY ?? "",
  geminiModel: process.env.GEMINI_MODEL ?? "gemini-2.5-flash-preview",
  host: process.env.HOST ?? "localhost",
  port: parseInt(process.env.PORT ?? "8002", 10),
  logLevel: process.env.LOG_LEVEL ?? "INFO",
  maxTokens: 1024,
  temperature: 0.7,
  maxHistoryTurns: 20,
};

export function validateConfig(): void {
  if (!config.geminiApiKey) {
    console.error("GEMINI_API_KEY not set. Add to .env or environment.");
    process.exit(1);
  }
  console.log(
    `Config OK: model=${config.geminiModel}, max_tokens=${config.maxTokens}, temperature=${config.temperature}`
  );
}

export function createModel() {
  const google = createGoogleGenerativeAI({ apiKey: config.geminiApiKey });
  return google(config.geminiModel);
}
