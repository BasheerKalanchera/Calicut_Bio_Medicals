import type { HelpFaqResponse, HelpPageResponse, HelpPageSave } from "../types/api-aliases";

// What one screen's `?` shows: its purpose text, then its questions in the
// screen's order. Common tasks belong to "Related questions", not here.
export function helpContent(page: HelpPageResponse, faqs: HelpFaqResponse[]): HelpPageSave {
  const order = new Map(page.question_order.map((id, i) => [id, i]));
  const place = (faq: HelpFaqResponse) => order.get(faq.id) ?? order.size;
  const questions = faqs
    .filter((f) => f.screens.includes(page.view_id) && !f.is_common_task && !f.is_hidden)
    .sort((a, b) => place(a) - place(b));
  const purposeHeading = `What this ${page.view_id.startsWith("popup_") ? "screen" : "page"} is for`;
  return {
    title: page.title,
    sections: [
      ...(page.purpose ? [{ heading: purposeHeading, body: page.purpose }] : []),
      ...questions.map((f) => ({ heading: f.question, body: f.answer })),
    ],
    manager_note: page.manager_note,
  };
}
