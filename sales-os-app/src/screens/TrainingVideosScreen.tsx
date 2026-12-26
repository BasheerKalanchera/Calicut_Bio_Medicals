import { useEffect, useRef, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Alert, Box, Button, Chip, CircularProgress, Dialog, Typography } from "@mui/material";
import { useAuth } from "../contexts/AuthContext";
import { downloadTrainingVideo, listTrainingVideos } from "../services/trainingVideos";
import type { TrainingVideoResponse } from "../types/api-aliases";

// iPhone Safari has no requestFullscreen; a video has its own call there.
type PhoneVideo = HTMLVideoElement & { webkitEnterFullscreen?: () => void };

// Mounted only while its page is open (DemoApp.tsx), so leaving the page stops
// the video.
export default function TrainingVideosScreen() {
  const { userProfile } = useAuth();
  const userId = (userProfile as { id?: string } | null)?.id;
  const { data: videos, isError, refetch } = useQuery({
    queryKey: ["trainingVideos", userId],
    queryFn: listTrainingVideos,
  });
  const [selected, setSelected] = useState<TrainingVideoResponse | null>(null);

  const headings = [...new Set((videos ?? []).map((v) => v.heading))];

  return (
    <Box sx={{ flex: 1, overflow: "auto", p: 2 }}>
      <Box sx={{ maxWidth: 720, mx: "auto", display: "flex", flexDirection: "column", gap: 1.5 }}>
        <Typography variant="body2" sx={{ color: "gray.600" }}>
          Names and figures in these videos are examples only.
        </Typography>
        {isError && (
          <Alert severity="error" action={<Button onClick={() => refetch()}>Try again</Button>}>
            The list of videos couldn't be loaded.
          </Alert>
        )}
        {!videos && !isError && <CircularProgress sx={{ alignSelf: "center" }} />}
        {headings.map((heading) => (
          <Box key={heading} sx={{ display: "flex", flexDirection: "column", gap: 1 }}>
            <Typography component="h3" sx={{ typography: "subtitle2", fontWeight: 800, color: "gray.700" }}>
              {heading}
            </Typography>
            {videos!
              .filter((v) => v.heading === heading)
              .map((video) => (
                <Button
                  key={video.key}
                  variant="outlined"
                  onClick={() => setSelected(video)}
                  sx={{ justifyContent: "space-between", textAlign: "left", textTransform: "none", gap: 1, py: 1.5 }}
                >
                  {video.title}
                  {video.audience === "managers" && <Chip size="small" label="Managers" />}
                </Button>
              ))}
          </Box>
        ))}
      </Box>
      {selected && <VideoPlayer key={selected.key} video={selected} onClose={() => setSelected(null)} />}
    </Box>
  );
}

// Two taps: the video is fetched first, then the Play tap starts it in full
// screen. A browser allows full screen only straight after a tap, and the
// fetch takes too long for the first one to count.
function VideoPlayer({ video, onClose }: { video: TrainingVideoResponse; onClose: () => void }) {
  // Kept for the visit, so replaying doesn't send the file again.
  const file = useQuery({
    queryKey: ["trainingVideoFile", video.path],
    queryFn: () => downloadTrainingVideo(video.path),
    staleTime: Infinity,
    gcTime: Infinity,
    retry: false,
  });
  const videoRef = useRef<PhoneVideo>(null);
  const [ready, setReady] = useState(false);
  const [started, setStarted] = useState(false);

  // The address is set on the element itself, and withdrawn on close.
  useEffect(() => {
    const player = videoRef.current;
    if (!file.data || !player) return;
    const url = URL.createObjectURL(file.data);
    player.src = url;
    return () => URL.revokeObjectURL(url);
  }, [file.data]);

  function play() {
    const player = videoRef.current;
    if (!player) return;
    if (typeof player.requestFullscreen === "function") player.requestFullscreen().catch(() => {});
    else player.webkitEnterFullscreen?.();
    player.play().catch(() => {}); // the player's own controls remain
    setStarted(true);
  }

  return (
    <Dialog open fullScreen onClose={onClose} slotProps={{ paper: { sx: { bgcolor: "common.black", color: "common.white" } } }}>
      <Box sx={{ display: "flex", alignItems: "center", gap: 1, px: 2, py: 1, flexShrink: 0 }}>
        <Typography sx={{ flex: 1, fontWeight: 700 }}>{video.title}</Typography>
        <Button color="inherit" onClick={onClose}>Close</Button>
      </Box>
      <Box sx={{ flex: 1, minHeight: 0, position: "relative", display: "flex", alignItems: "center", justifyContent: "center" }}>
        {file.isError && !file.isFetching ? (
          <Box sx={{ textAlign: "center", px: 2 }}>
            <Typography sx={{ mb: 2 }}>
              This video couldn't be loaded. Check your connection and try again.
            </Typography>
            <Button variant="contained" onClick={() => file.refetch()}>Try again</Button>
          </Box>
        ) : (
          <>
            <Box
              component="video"
              ref={videoRef}
              controls={started}
              playsInline
              preload="auto"
              controlsList="nodownload"
              onContextMenu={(e: React.MouseEvent) => e.preventDefault()}
              onLoadedMetadata={() => setReady(true)}
              sx={{ width: "100%", height: "100%", objectFit: "contain" }}
            />
            {!ready && (
              <Box sx={{ position: "absolute", textAlign: "center" }}>
                <CircularProgress color="inherit" />
                <Typography sx={{ mt: 1 }}>Loading video…</Typography>
              </Box>
            )}
            {ready && !started && (
              <Button variant="contained" size="large" onClick={play} sx={{ position: "absolute", px: 6, py: 2 }}>
                ▶ Play
              </Button>
            )}
          </>
        )}
      </Box>
    </Dialog>
  );
}
