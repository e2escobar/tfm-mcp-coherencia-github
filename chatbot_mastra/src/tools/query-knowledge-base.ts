import { createTool } from "@mastra/core/tools";
import { z } from "zod";
import { KNOWLEDGE_BASE } from "../data/context-sources.js";

function simpleSimilarity(str1: string, str2: string): number {
  const words1 = new Set(str1.toLowerCase().split(/\s+/));
  const words2 = new Set(str2.toLowerCase().split(/\s+/));

  const intersection = new Set([...words1].filter((w) => words2.has(w)));
  const union = new Set([...words1, ...words2]);

  return union.size > 0 ? intersection.size / union.size : 0.0;
}

export const queryKnowledgeBase = createTool({
  id: "query_knowledge_base",
  description:
    "Consulta la base de conocimiento con FAQs, preguntas frecuentes y soluciones a problemas comunes.",
  inputSchema: z.object({
    question: z.string().describe("Pregunta o problema del usuario"),
  }),
  outputSchema: z.object({
    question: z.string(),
    matches: z.array(
      z.object({
        id: z.string(),
        question: z.string(),
        answer: z.string(),
        category: z.string(),
        confidence: z.number(),
        views: z.number(),
        helpful_votes: z.number(),
      })
    ),
    total_matches: z.number(),
    message: z.string().optional(),
  }),
  execute: async (input) => {
    const { question } = input;

    const bestMatches: Array<{
      id: string;
      question: string;
      answer: string;
      category: string;
      confidence: number;
      views: number;
      helpful_votes: number;
    }> = [];

    for (const faq of KNOWLEDGE_BASE) {
      let score = simpleSimilarity(question, faq.question);

      // Also search in keywords
      for (const keyword of faq.keywords) {
        if (question.toLowerCase().includes(keyword.toLowerCase())) {
          score += 0.2;
        }
      }

      if (score > 0.3) {
        bestMatches.push({
          id: faq.id,
          question: faq.question,
          answer: faq.answer,
          category: faq.category,
          confidence: Math.min(score, 1.0),
          views: faq.views,
          helpful_votes: faq.helpful_votes,
        });
      }
    }

    // Sort by confidence descending
    bestMatches.sort((a, b) => b.confidence - a.confidence);

    // Return top 3
    const topMatches = bestMatches.slice(0, 3);

    if (topMatches.length > 0) {
      return {
        question,
        matches: topMatches,
        total_matches: topMatches.length,
      };
    } else {
      return {
        question,
        matches: [],
        total_matches: 0,
        message:
          "No se encontró una respuesta en la base de conocimiento. Te recomiendo contactar con soporte.",
      };
    }
  },
});
