import { createTool } from "@mastra/core/tools";
import { z } from "zod";
import { DOCUMENTATION } from "../data/context-sources.js";

export const searchDocumentation = createTool({
  id: "search_documentation",
  description:
    "Busca información en la documentación técnica del producto. Útil para encontrar instrucciones de configuración, guías de usuario, y especificaciones técnicas.",
  inputSchema: z.object({
    query: z.string().describe("Consulta de búsqueda (palabras clave o pregunta)"),
    category: z
      .enum(["configuration", "troubleshooting", "api", "general", "installation", "integrations", "updates"])
      .optional()
      .default("general")
      .describe("Categoría de documentación"),
  }),
  outputSchema: z.object({
    query: z.string(),
    category: z.string(),
    results: z.array(
      z.object({
        doc_id: z.string(),
        topic: z.string(),
        category: z.string(),
        content: z.string(),
        relevance: z.number(),
        matches: z.array(z.string()),
      })
    ),
    total_results: z.number(),
    message: z.string().optional(),
  }),
  execute: async (input) => {
    const { query, category } = input;
    const queryWords = query.toLowerCase().split(/\s+/);

    const results: Array<{
      doc_id: string;
      topic: string;
      category: string;
      content: string;
      relevance: number;
      matches: string[];
    }> = [];

    for (const [docId, doc] of Object.entries(DOCUMENTATION)) {
      // Filter by category if specified
      if (category !== "general" && doc.category !== category) {
        continue;
      }

      let relevance = 0;
      const matches: string[] = [];

      for (const word of queryWords) {
        // Search in keywords
        if (doc.keywords.some((kw) => kw.toLowerCase().includes(word))) {
          relevance += 0.3;
          matches.push(`keyword:${word}`);
        }

        // Search in topic
        if (doc.topic.toLowerCase().includes(word)) {
          relevance += 0.2;
          matches.push(`title:${word}`);
        }

        // Search in content
        if (doc.content.toLowerCase().includes(word)) {
          relevance += 0.1;
          matches.push(`content:${word}`);
        }
      }

      if (relevance > 0) {
        results.push({
          doc_id: docId,
          topic: doc.topic,
          category: doc.category,
          content: doc.content,
          relevance: Math.min(relevance, 1.0),
          matches: matches.slice(0, 3),
        });
      }
    }

    // Sort by relevance descending
    results.sort((a, b) => b.relevance - a.relevance);

    // Limit to top 5
    const topResults = results.slice(0, 5);

    if (topResults.length === 0) {
      return {
        query,
        category: category ?? "general",
        results: [],
        total_results: 0,
        message: `No se encontró documentación específica para '${query}' en categoría '${category}'`,
      };
    }

    return {
      query,
      category: category ?? "general",
      results: topResults,
      total_results: topResults.length,
    };
  },
});
