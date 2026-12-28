import { useQuery } from "@tanstack/react-query";
import { listHelpPages } from "../services/helpPages";
import type { HelpPageResponse } from "../types/api-aliases";

export const HELP_PAGES_KEY = ["helpPages"];

/** Every screen's help, keyed by view_id. Loaded once: someone else's edit shows
 * on the next open or reload of the app (In-App Help Editor plan D10). */
export default function useHelpPages() {
  const query = useQuery({
    queryKey: HELP_PAGES_KEY,
    queryFn: listHelpPages,
    staleTime: Infinity,
    gcTime: Infinity,
  });
  const pages: Record<string, HelpPageResponse> = Object.fromEntries(
    (query.data ?? []).map((page) => [page.view_id, page]),
  );
  return { pages, isLoading: query.isLoading, isError: query.isError };
}
