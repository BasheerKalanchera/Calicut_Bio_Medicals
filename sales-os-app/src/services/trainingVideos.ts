import api from "../lib/api";
import { supabase } from "../lib/supabase";
import type { TrainingVideoResponse } from "../types/api-aliases";

export async function listTrainingVideos(): Promise<TrainingVideoResponse[]> {
  const response = await api.get("/training-videos");
  return response.data.data;
}

/** The whole file, fetched with the person's own login: Supabase checks their
 * role before sending it, and no shareable link is made. */
export async function downloadTrainingVideo(path: string): Promise<Blob> {
  const { data, error } = await supabase.storage.from("training-videos").download(path);
  if (error) throw error;
  return data;
}
