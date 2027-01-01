/** True when every word typed is in one of the texts, in any order. Words are
 * found as typed; misspellings are not matched (How do I page plan). */
export function matchesSearch(search: string, ...texts: (string | null | undefined)[]): boolean {
  const all = texts.filter(Boolean).join(" ").toLowerCase().replace(/\*\*/g, "");
  return search.toLowerCase().split(/\s+/).every((word) => all.includes(word));
}
