import apiClient from "@/lib/fast-api-client/axiosClient";
import type { StartAudioBookResponse } from "@/feature/create-audio-book/types";

export default function useStartCreatingAudioBook() {
  const startCreatingAudioBook = async (
    bookId: number,
    selected_chapters: number[],
  ) => {
    const response = await apiClient.post<StartAudioBookResponse>(
      "/api/converter/start",
      { book_id: bookId, selected_chapters },
    );
    return response.data;
  };

  return { startCreatingAudioBook };
}
