import api from "../lib/api";
import type { HelpFaqResponse, HelpPageResponse, HelpPageSave } from "../types/api-aliases";

export async function listHelpPages(): Promise<HelpPageResponse[]> {
  const response = await api.get("/help-pages");
  return response.data.data;
}

export async function saveHelpPage(viewId: string, page: HelpPageSave): Promise<HelpPageResponse> {
  const response = await api.put(`/help-pages/${viewId}`, page);
  return response.data.data;
}

export async function listHelpFaqs(): Promise<HelpFaqResponse[]> {
  const response = await api.get("/help-faqs");
  return response.data.data;
}
