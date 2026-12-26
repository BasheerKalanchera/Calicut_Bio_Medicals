// Training Videos: a video opened a second time comes from the kept copy and
// must still reach the player (failed in E2E, 26 Dec).
import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import TrainingVideosScreen from "./TrainingVideosScreen";
import { downloadTrainingVideo } from "../services/trainingVideos";

vi.mock("../services/trainingVideos", () => ({
  listTrainingVideos: vi.fn(async () => [
    { key: "plan", title: "Plan your quarter", heading: "Targets and planning", audience: "everyone", path: "everyone/plan.mp4" },
  ]),
  downloadTrainingVideo: vi.fn(async () => new Blob(["video"])),
}));
vi.mock("../contexts/AuthContext", () => ({ useAuth: () => ({ userProfile: { id: "me" } }) }));

const player = () => document.querySelector("video")!;

beforeEach(() => {
  // jsdom has neither of these.
  URL.createObjectURL = vi.fn(() => "blob:video");
  URL.revokeObjectURL = vi.fn();
  window.HTMLMediaElement.prototype.load = vi.fn();
});

describe("Training Videos", () => {
  it("gives the player the video on the first and the second opening", async () => {
    const user = userEvent.setup();
    render(
      <QueryClientProvider client={new QueryClient()}>
        <TrainingVideosScreen />
      </QueryClientProvider>,
    );
    const title = await screen.findByRole("button", { name: "Plan your quarter" });

    for (const _opening of [1, 2]) {
      await user.click(title);
      await screen.findByRole("button", { name: "▶ Play" });
      await waitFor(() => expect(player().getAttribute("src")).toBe("blob:video"));
      await user.click(screen.getByRole("button", { name: "Close" }));
      await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    }
    expect(downloadTrainingVideo).toHaveBeenCalledTimes(1);
  });
});
