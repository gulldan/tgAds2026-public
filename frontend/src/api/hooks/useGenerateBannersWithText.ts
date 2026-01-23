import { useCallback, useState } from "react"
import { apiClient } from "../client"
import type {
  ApiError,
  GenerateBannerWithTextRequest,
  GenerateBannerWithTextResponse,
} from "../types"
import { useProgressSimulation } from "./useProgressSimulation"

interface UseGenerateBannersWithTextResult {
  generateBannersWithText: (
    request: GenerateBannerWithTextRequest,
  ) => Promise<GenerateBannerWithTextResponse | null>
  data: GenerateBannerWithTextResponse | null
  isLoading: boolean
  error: ApiError | null
  progress: number
  reset: () => void
}

/**
 * Hook for generating banners with text placement and progress tracking
 */
export function useGenerateBannersWithText(): UseGenerateBannersWithTextResult {
  const [data, setData] = useState<GenerateBannerWithTextResponse | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<ApiError | null>(null)
  const { progress, start, complete, reset: resetProgress } = useProgressSimulation()

  const generateBannersWithText = useCallback(
    async (request: GenerateBannerWithTextRequest) => {
      setIsLoading(true)
      setError(null)
      start(request.variants_count ?? 1)
      try {
        const response = await apiClient.generateBannersWithText(request)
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
    generateBannersWithText,
    data,
    isLoading,
    error,
    progress,
    reset,
  }
}
