import { useCallback, useMemo } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { listHelpFaqs, listHelpPages } from "../services/helpPages";
import { helpContent, type HelpContent } from "../utils/helpContent";

export const HELP_PAGES_KEY = ["helpPages"];
const HELP_FAQS_KEY = [...HELP_PAGES_KEY, "faqs"];

// Help is kept while the app is open, and read again when `reload` is called:
// each time a `?` or Help Pages is opened.
const KEEP = { staleTime: Infinity, gcTime: Infinity, networkMode: "always" } as const;
export const HELP_PAGES_QUERY = { queryKey: HELP_PAGES_KEY, queryFn: listHelpPages, ...KEEP };
export const HELP_FAQS_QUERY = { queryKey: HELP_FAQS_KEY, queryFn: listHelpFaqs, ...KEEP };

export default function useHelpPages() {
  const client = useQueryClient();
  const pagesQuery = useQuery(HELP_PAGES_QUERY);
  const faqsQuery = useQuery(HELP_FAQS_QUERY);
  const pages = useMemo<Record<string, HelpContent>>(() => {
    const faqs = faqsQuery.data;
    if (!pagesQuery.data || !faqs) return {};
    return Object.fromEntries(pagesQuery.data.map((page) => [page.view_id, helpContent(page, faqs)]));
  }, [pagesQuery.data, faqsQuery.data]);
  const reload = useCallback(() => void client.invalidateQueries({ queryKey: HELP_PAGES_KEY }), [client]);
  return {
    pages,
    // As the server sends them, for the editors on Help Pages.
    savedPages: pagesQuery.data,
    faqs: faqsQuery.data,
    reload,
    isLoading: pagesQuery.isLoading || faqsQuery.isLoading,
    isError: pagesQuery.isError || faqsQuery.isError,
    hasData: pagesQuery.data !== undefined && faqsQuery.data !== undefined,
  };
}
