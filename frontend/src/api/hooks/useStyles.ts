import useSWR from "swr"
import { apiClient } from "../client"
import type { ApiError, ApiStyle } from "../types"

interface UseStylesResult {
  styles: ApiStyle[]
  isLoading: boolean
  error: ApiError | null
  refetch: () => Promise<void>
}

/**
 * Hook for fetching available styles with SWR caching and deduplication
 */
export function useStyles(): UseStylesResult {
  const { data, error, isLoading, mutate } = useSWR<ApiStyle[], ApiError>(
    "styles",
    async () => {
      const response = await apiClient.listStyles()
      return response.data
    },
    {
      revalidateOnFocus: false,
      dedupingInterval: 60000, // 1 minute deduplication
    },
  )

  const refetch = async () => {
    await mutate()
  }

  return {
    styles: data ?? [],
    isLoading,
    error: error ?? null,
    refetch,
  }
}
