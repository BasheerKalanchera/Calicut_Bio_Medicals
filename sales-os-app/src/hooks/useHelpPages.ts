import { useCallback, useMemo } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { listHelpFaqs, listHelpPages } from "../services/helpPages";
import { helpContent } from "../utils/helpContent";
import type { HelpPageSave } from "../types/api-aliases";

export const HELP_PAGES_KEY = ["helpPages"];
const HELP_FAQS_KEY = [...HELP_PAGES_KEY, "faqs"];

// Help is kept while the app is open, and read again when `reload` is called:
// each time a `?` or Help Pages is opened.
const KEEP = { staleTime: Infinity, gcTime: Infinity, networkMode: "always" } as const;

export default function useHelpPages() {
  const client = useQueryClient();
  const pagesQuery = useQuery({ queryKey: HELP_PAGES_KEY, queryFn: listHelpPages, ...KEEP });
  const faqsQuery = useQuery({ queryKey: HELP_FAQS_KEY, queryFn: listHelpFaqs, ...KEEP });
  const pages = useMemo<Record<string, HelpPageSave>>(() => {
    const faqs = faqsQuery.data;
    if (!pagesQuery.data || !faqs) return {};
    return Object.fromEntries(pagesQuery.data.map((page) => [page.view_id, helpContent(page, faqs)]));
  }, [pagesQuery.data, faqsQuery.data]);
  const reload = useCallback(() => void client.invalidateQueries({ queryKey: HELP_PAGES_KEY }), [client]);
  return {
    pages,
    reload,
    isLoading: pagesQuery.isLoading || faqsQuery.isLoading,
    isError: pagesQuery.isError || faqsQuery.isError,
    hasData: pagesQuery.data !== undefined && faqsQuery.data !== undefined,
  };
}
