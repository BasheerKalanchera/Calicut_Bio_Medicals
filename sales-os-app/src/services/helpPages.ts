import api from "../lib/api";
import type { HelpFaqResponse, HelpFaqSave, HelpPageResponse, HelpPageSave } from "../types/api-aliases";

export async function listHelpPages(): Promise<HelpPageResponse[]> {
  const response = await api.get("/help-pages");
  return response.data.data;
}

export async function saveHelpPage(viewId: string, page: HelpPageSave): Promise<HelpPageResponse> {
  const response = await api.put(`/help-pages/${viewId}`, page);
  return response.data.data;
}

export async function saveHelpQuestionOrder(viewId: string, questionOrder: string[]): Promise<HelpPageResponse> {
  const response = await api.put(`/help-pages/${viewId}/question-order`, { question_order: questionOrder });
  return response.data.data;
}

export async function listHelpFaqs(): Promise<HelpFaqResponse[]> {
  const response = await api.get("/help-faqs");
  return response.data.data;
}

/** Adds a question when there is no id. */
export async function saveHelpFaq(id: string | null, faq: HelpFaqSave): Promise<HelpFaqResponse> {
  const response = id ? await api.put(`/help-faqs/${id}`, faq) : await api.post("/help-faqs", faq);
  return response.data.data;
}
