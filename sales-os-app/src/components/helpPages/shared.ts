// What the Help Pages editors share (How do I page plan, step 3).
import { useRef } from "react";
import { useMutation, useQueryClient, type QueryClient } from "@tanstack/react-query";
import { HELP_FAQS_QUERY, HELP_PAGES_KEY, HELP_PAGES_QUERY } from "../../hooks/useHelpPages";
import { HELP_SCREEN_GROUPS, type HelpScreen } from "../../utils/helpScreens";
import type { HelpFaqResponse, HelpFaqSave } from "../../types/api-aliases";

export const ALL_SCREENS: HelpScreen[] = HELP_SCREEN_GROUPS.flatMap((g) => g.screens);
const BY_ID = new Map(ALL_SCREENS.map((s) => [s.id, s]));

export const screenName = (id: string) => BY_ID.get(id)?.label ?? id;
export const screenNames = (ids: string[]) => ids.map(screenName).join(", ");
export const defaultTitle = (id: string) => `${BY_ID.get(id)?.titleName ?? id} — Help`;

export const AUDIENCES: { value: HelpFaqSave["audience"]; label: string }[] = [
  { value: "EVERYONE", label: "Everyone" },
  { value: "MANAGERS", label: "Managers" },
  { value: "ADMIN_GM", label: "Admin and General Manager" },
];
export const audienceLabel = (value: string) => AUDIENCES.find((a) => a.value === value)?.label ?? value;

export const toFaqSave = (faq: Omit<HelpFaqResponse, "id">): HelpFaqSave => ({
  question: faq.question,
  answer: faq.answer,
  audience: faq.audience as HelpFaqSave["audience"],
  is_common_task: faq.is_common_task,
  screens: faq.screens,
  is_hidden: faq.is_hidden,
  // A screen with no help yet gets its page along with the question.
  new_page_titles: Object.fromEntries(faq.screens.map((id) => [id, defaultTitle(id)])),
});

export const faqContent = (faq: HelpFaqResponse | undefined) =>
  faq
    ? JSON.stringify([faq.question, faq.answer, faq.audience, faq.is_common_task, faq.screens, faq.is_hidden])
    : "";

/** The help as the server has it this moment. */
export const readPages = (client: QueryClient) => client.fetchQuery({ ...HELP_PAGES_QUERY, staleTime: 0 });
export const readFaqs = (client: QueryClient) => client.fetchQuery({ ...HELP_FAQS_QUERY, staleTime: 0 });

export const OPEN_FAILED = "That help could not be opened. Check your connection and try again.";

export const CHANGED_SINCE =
  "Someone else has changed this help since you opened it. Press Save again to replace their version with yours, or Cancel to keep theirs.";

export function errorText(error: unknown): string | null {
  if (!error) return null;
  const e = error as { response?: { data?: { message?: string } }; message?: string };
  return e.response?.data?.message ?? e.message ?? "Something went wrong";
}

/** Saves only if nobody has changed the same thing since `opened`; it warns
 * once, and the next Save goes through. */
export function useGuardedSave({
  opened,
  readNow,
  write,
  onDone,
}: {
  opened: string;
  readNow: (client: QueryClient) => Promise<string>;
  write: () => Promise<unknown>;
  onDone: () => void;
}) {
  const client = useQueryClient();
  const seen = useRef(opened);
  return useMutation({
    networkMode: "always",
    mutationFn: async () => {
      const now = await readNow(client);
      if (now !== seen.current) {
        seen.current = now;
        throw new Error(CHANGED_SINCE);
      }
      await write();
    },
    onSuccess: async () => {
      await client.invalidateQueries({ queryKey: HELP_PAGES_KEY });
      onDone();
    },
  });
}
