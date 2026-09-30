import { readFile } from "node:fs/promises";
import path from "node:path";
import { z } from "zod";

const templateSchema = z.object({
  version: z.literal(1),
  accessChoiceTemplates: z.array(
    z.object({
      id: z.string().min(1),
      requireAllText: z.array(z.string().min(1)).min(1),
      preferredLabels: z.array(z.string().min(1)).min(1),
    }),
  ),
  pdfLinkLabels: z.array(z.string().min(1)).min(1),
});

export type PublisherTemplates = z.infer<typeof templateSchema>;

export const DEFAULT_PUBLISHER_TEMPLATES: PublisherTemplates = {
  version: 1,
  accessChoiceTemplates: [
    {
      id: "staff-or-student",
      requireAllText: ["staff", "student"],
      preferredLabels: [
        "Student",
        "Students",
        "NUS Student",
        "Student Login",
        "Student Sign In",
        "Student Access",
      ],
    },
  ],
  pdfLinkLabels: [
    "Download PDF",
    "View PDF",
    "Open PDF",
    "Full Text PDF",
    "Full Text Online",
    "PDF",
  ],
};

export async function loadPublisherTemplates(dataRoot: string): Promise<PublisherTemplates> {
  const templatePath = path.join(dataRoot, "publisher-templates.json");
  try {
    const parsed = JSON.parse(await readFile(templatePath, "utf8"));
    return templateSchema.parse(parsed);
  } catch (error) {
    console.error(
      `Publisher template file unavailable or invalid at ${templatePath}; using built-in defaults. ${String(error)}`,
    );
    return DEFAULT_PUBLISHER_TEMPLATES;
  }
}
