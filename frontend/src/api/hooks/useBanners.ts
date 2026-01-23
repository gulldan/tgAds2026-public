import { useCallback, useState } from "react"
import useSWR from "swr"
import { apiClient } from "../client"
import type { ApiBanner, ApiError, ListBannersParams } from "../types"

interface UseBannersResult {
  banners: ApiBanner[]
  total: number
  page: number
  pageSize: number
  isLoading: boolean
  error: ApiError | null
  refetch: () => Promise<void>
  setPage: (page: number) => void
}

/**
 * Hook for fetching banners list with pagination and SWR caching
 */
export function useBanners(initialParams?: ListBannersParams): UseBannersResult {
  const [page, setPageState] = useState(initialParams?.page ?? 1)
  const [pageSize] = useState(initialParams?.page_size ?? 20)

  const { data, error, isLoading, mutate } = useSWR<
    { banners: ApiBanner[]; total: number },
    ApiError
  >(
    ["banners", page, pageSize, initialParams],
    async () => {
      const response = await apiClient.listBanners({
        ...initialParams,
        page,
        page_size: pageSize,
      })
      return response.data
    },
    {
      revalidateOnFocus: false,
      dedupingInterval: 30000, // 30 seconds deduplication
    },
  )

  const refetch = useCallback(async () => {
    await mutate()
  }, [mutate])

  const setPage = useCallback((newPage: number) => {
    setPageState(newPage)
  }, [])

  return {
    banners: data?.banners ?? [],
    total: data?.total ?? 0,
    page,
    pageSize,
    isLoading,
    error: error ?? null,
    refetch,
    setPage,
  }
}
