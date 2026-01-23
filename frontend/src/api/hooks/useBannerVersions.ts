import { useCallback } from "react"
import useSWR from "swr"
import { apiClient } from "../client"
import type { ApiError, BannerVersion, BannerVersionsResponse } from "../types"

interface UseBannerVersionsResult {
  versions: BannerVersion[]
  rootId: string | null
  currentId: string | null
  totalVersions: number
  isLoading: boolean
  error: ApiError | null
  refetch: () => Promise<void>
}

/**
 * Hook for fetching banner version history with SWR caching
 */
export function useBannerVersions(bannerId: string | null): UseBannerVersionsResult {
  const { data, error, isLoading, mutate } = useSWR<BannerVersionsResponse, ApiError>(
    bannerId ? ["banner-versions", bannerId] : null,
    async () => {
      if (!bannerId) throw new Error("Banner ID is required")
      const response = await apiClient.getBannerVersions(bannerId)
      return response.data
    },
    {
      revalidateOnFocus: false,
      dedupingInterval: 30000,
    },
  )

  const refetch = useCallback(async () => {
    await mutate()
  }, [mutate])

  return {
    versions: data?.versions ?? [],
    rootId: data?.root_id ?? null,
    currentId: data?.current_id ?? null,
    totalVersions: data?.total_versions ?? 0,
    isLoading,
    error: error ?? null,
    refetch,
  }
}
