import { useCallback, useState } from "react"
import { apiClient } from "../client"
import type { ApiError, GenerateBannerRequest, GenerateBannerResponse } from "../types"
import { useProgressSimulation } from "./useProgressSimulation"

interface UseGenerateBannersResult {
  generateBanners: (request: GenerateBannerRequest) => Promise<GenerateBannerResponse | null>
  data: GenerateBannerResponse | null
  isLoading: boolean
  error: ApiError | null
  progress: number
  reset: () => void
}

/**
 * Hook for generating banners with progress tracking
 */
export function useGenerateBanners(): UseGenerateBannersResult {
  const [data, setData] = useState<GenerateBannerResponse | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<ApiError | null>(null)
  const { progress, start, complete, reset: resetProgress } = useProgressSimulation()

  const generateBanners = useCallback(
    async (request: GenerateBannerRequest) => {
      setIsLoading(true)
      setError(null)
      start(request.variants_count)
      try {
        const response = await apiClient.generateBanners(request)
        setData(response.data)
        complete()
        return response.data
      } catch (err) {
        const apiError = err as ApiError
        setError(apiError)
        resetProgress()
        return null
      } finally {
        setIsLoading(false)
      }
    },
    [start, complete, resetProgress],
  )

  const reset = useCallback(() => {
    setData(null)
    setError(null)
    setIsLoading(false)
    resetProgress()
  }, [resetProgress])

  return {
    generateBanners,
    data,
    isLoading,
    error,
    progress,
    reset,
  }
}
