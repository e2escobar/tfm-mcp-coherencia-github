import { createTool } from "@mastra/core/tools";
import { z } from "zod";
import { ONBOARDING_INFO } from "../data/context-sources.js";

export const getOnboardingInfo = createTool({
  id: "get_onboarding_info",
  description:
    "Obtiene información y materiales para onboarding de nuevos usuarios o productos.",
  inputSchema: z.object({
    topic: z
      .string()
      .describe(
        "Tema de onboarding (ej: 'getting_started', 'first_steps', 'account_setup')"
      ),
  }),
  outputSchema: z.object({
    topic: z.string(),
    found: z.boolean(),
    matched_topic: z.string().optional(),
    title: z.string().optional(),
    content: z.string().optional(),
    keywords: z.array(z.string()).optional(),
    message: z.string().optional(),
  }),
  execute: async (input) => {
    const { topic } = input;

    // Direct key match
    if (topic in ONBOARDING_INFO) {
      const info = ONBOARDING_INFO[topic];
      return {
        topic,
        found: true,
        title: info.title,
        content: info.content,
        keywords: info.keywords,
      };
    }

    // Approximate search by keywords
    for (const [key, info] of Object.entries(ONBOARDING_INFO)) {
      if (
        info.keywords.some((kw) =>
          topic.toLowerCase().includes(kw.toLowerCase())
        )
      ) {
        return {
          topic,
          found: true,
          matched_topic: key,
          title: info.title,
          content: info.content,
          keywords: info.keywords,
        };
      }
    }

    return {
      topic,
      found: false,
      message: `No se encontró información de onboarding para el tema '${topic}'. Temas disponibles: primeros_pasos, configuracion_cuenta, equipos_y_roles`,
    };
  },
});
