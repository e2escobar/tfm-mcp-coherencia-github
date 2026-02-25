import { createTool } from "@mastra/core/tools";
import { z } from "zod";
import { TICKET_SYSTEM } from "../data/context-sources.js";

export const checkTicketStatus = createTool({
  id: "check_ticket_status",
  description: "Consulta el estado de un ticket de soporte técnico.",
  inputSchema: z.object({
    ticket_id: z
      .string()
      .describe("ID del ticket (ejemplo: 'TKT-12345')"),
  }),
  outputSchema: z.object({
    ticket_id: z.string(),
    found: z.boolean(),
    title: z.string().optional(),
    status: z.string().optional(),
    priority: z.string().optional(),
    assigned_to: z.string().optional(),
    created_at: z.string().optional(),
    updated_at: z.string().optional(),
    description: z.string().optional(),
    tags: z.array(z.string()).optional(),
    comments: z.number().optional(),
    sla_status: z.string().optional(),
    related_tickets: z.array(z.string()).optional(),
    resolution: z.string().nullable().optional(),
    message: z.string().optional(),
  }),
  execute: async (input) => {
    const ticketId = input.ticket_id.toUpperCase();

    if (ticketId in TICKET_SYSTEM) {
      const ticket = TICKET_SYSTEM[ticketId];
      return {
        ticket_id: ticketId,
        found: true,
        title: ticket.title,
        status: ticket.status,
        priority: ticket.priority,
        assigned_to: ticket.assigned_to,
        created_at: ticket.created_at,
        updated_at: ticket.updated_at,
        description: ticket.description,
        tags: ticket.tags,
        comments: ticket.comments,
        sla_status: ticket.sla_status,
        related_tickets: ticket.related_tickets ?? [],
        resolution: ticket.resolution ?? null,
      };
    } else {
      return {
        ticket_id: ticketId,
        found: false,
        message: `Ticket ${ticketId} no encontrado en el sistema. Verifica el ID e intenta nuevamente.`,
      };
    }
  },
});
