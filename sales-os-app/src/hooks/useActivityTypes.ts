import { useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { listActivityTypes, type ActivityTypeOption } from "../services/masterData";

export const ACTIVITY_TYPES_LOAD_ERROR = "Activity types could not be loaded. Close this form and open it again.";

const NONE: ActivityTypeOption[] = [];

// D17 of docs/Activity-Type-Table-Implementation-Plan.md: loaded at sign-in
// (DemoApp calls this) and kept, then refreshed in the background each time a
// form that uses it opens. `failed` is true only when there is no list at all;
// a failed refresh keeps the list already held. `enabled` is false for a
// Marketing User, who logs no Activity and whom the server refuses this list
// (Marketing User access plan D6).
export default function useActivityTypes(isFormOpen = false, enabled = true) {
  const { data, isError, refetch } = useQuery({
    queryKey: ["master-data", "activity-types"],
    queryFn: listActivityTypes,
    staleTime: Infinity,
    gcTime: Infinity,
    enabled,
  });

  useEffect(() => {
    if (enabled && isFormOpen) refetch();
  }, [enabled, isFormOpen, refetch]);

  return { types: data ?? NONE, loaded: !!data, failed: isError && !data };
}
