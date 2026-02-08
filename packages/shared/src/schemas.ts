import { z } from "zod";

export const StyleProfileSchema = z.object({
  language: z.string(),
  question_types: z.array(z.object({ type: z.string(), share: z.number() })),
  depth_level: z.string(),
  topics_weight: z.array(z.object({ topic: z.string(), weight: z.number() })),
  common_traps: z.array(z.string()),
  grading_preferences: z.array(z.string()),
  format_rules: z.object({ points_distribution: z.string(), time_pressure: z.string() }),
  style_notes: z.array(z.string()),
});

export const MockExamSchema = z.object({
  title: z.string(),
  instructions: z.string(),
  total_points: z.number(),
  time_minutes: z.number(),
  sections: z.array(
    z.object({
      name: z.string(),
      points: z.number(),
      questions: z.array(
        z.object({
          id: z.string(),
          type: z.string(),
          points: z.number(),
          prompt: z.string(),
          choices: z.array(z.string()),
          answer: z.string(),
          rubric: z.array(z.string()),
          tags: z.array(z.string()),
        })
      ),
    })
  ),
  similarity_risk_notes: z.array(z.string()),
});

export type StyleProfile = z.infer<typeof StyleProfileSchema>;
export type MockExam = z.infer<typeof MockExamSchema>;
