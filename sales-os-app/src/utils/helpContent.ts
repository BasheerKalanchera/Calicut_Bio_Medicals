import type { HelpFaqResponse, HelpPageResponse } from "../types/api-aliases";

/** What the `?` panel draws. */
export interface HelpContent {
  title: string;
  sections: { heading: string; body: string }[];
  manager_note?: string | null;
  /** Common tasks tagged to this screen, shown at the end (How do I page D9). */
  related?: { heading: string; body: string }[];
}

/** No `?` for a screen with nothing to list: every question hidden or kept
 * from this role, and no purpose text, manager tip or related question. */
export const hasHelp = (page: HelpContent | undefined): page is HelpContent =>
  !!page && (page.sections.length > 0 || !!page.manager_note || !!page.related?.length);

export const purposeHeading = (viewId: string) =>
  `What this ${viewId.startsWith("popup_") ? "screen" : "page"} is for`;

/** A screen's questions in its own order, hidden ones included; one missing
 * from the order shows last. Common tasks belong to "Related questions". */
export function screenQuestions(
  viewId: string,
  questionOrder: string[],
  faqs: HelpFaqResponse[],
): HelpFaqResponse[] {
  const order = new Map(questionOrder.map((id, i) => [id, i]));
  const place = (faq: HelpFaqResponse) => order.get(faq.id) ?? order.size;
  return faqs
    .filter((f) => f.screens.includes(viewId) && !f.is_common_task)
    .sort((a, b) => place(a) - place(b));
}

// What one screen's `?` shows: its purpose text, then its questions.
export function helpContent(page: HelpPageResponse, faqs: HelpFaqResponse[]): HelpContent {
  const questions = screenQuestions(page.view_id, page.question_order, faqs).filter((f) => !f.is_hidden);
  const related = faqs.filter((f) => f.is_common_task && !f.is_hidden && f.screens.includes(page.view_id));
  return {
    ...(related.length ? { related: related.map((f) => ({ heading: f.question, body: f.answer })) } : {}),
    title: page.title,
    sections: [
      ...(page.purpose ? [{ heading: purposeHeading(page.view_id), body: page.purpose }] : []),
      ...questions.map((f) => ({ heading: f.question, body: f.answer })),
    ],
    manager_note: page.manager_note,
  };
}
