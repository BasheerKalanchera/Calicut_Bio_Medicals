// Each way the close-reminder pop-up can open shows its own help (In-App Help
// Editor plan D5).
import { describe, expect, it, vi } from "vitest";
import { render } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import CloseReminderModal from "./CloseReminderModal";

const helpKeys = vi.hoisted(() => [] as (string | undefined)[]);

vi.mock("./FormModal", () => ({
  default: ({ helpKey }: { helpKey?: string }) => {
    helpKeys.push(helpKey);
    return null;
  },
}));
vi.mock("./QuickLeadModal", () => ({ default: () => null }));
vi.mock("../contexts/AuthContext", () => ({ useAuth: () => ({ userProfile: { id: "u1" } }) }));
vi.mock("../hooks/useActivityTypes", () => ({
  default: () => ({ types: [], loaded: false, failed: false }),
  ACTIVITY_TYPES_LOAD_ERROR: "",
}));

const onSave = async () => {};

function helpKeyFor(props: Partial<React.ComponentProps<typeof CloseReminderModal>>) {
  helpKeys.length = 0;
  render(
    <QueryClientProvider client={new QueryClient()}>
      <CloseReminderModal isOpen onClose={() => {}} reminder={null} {...props} />
    </QueryClientProvider>,
  );
  return helpKeys.at(-1);
}

describe("the close-reminder pop-up's help", () => {
  it("follows the way it was opened", () => {
    expect(helpKeyFor({})).toBe("popup_closeNextAction");
    expect(helpKeyFor({ firstActivity: { onSave } })).toBe("popup_firstActivity");
    expect(helpKeyFor({ stageChange: { ownReminders: [], newStatus: { code: "OPEN", name: "Open" }, onSave } }))
      .toBe("popup_whyThisChange");
    expect(helpKeyFor({ productChange: { onSave } })).toBe("popup_whyThisChangeProducts");
  });
});
