import { useCallback, useState } from "react"
import { downloadAllBanners, downloadBanner, generateFileName } from "@/services/downloadService"

interface DownloadProgress {
  current: number
  total: number
}

interface UseDownloadResult {
  downloadSingleBanner: (imageUrl: string, fileName?: string) => Promise<void>
  downloadAll: (banners: Array<{ imageUrl: string; id: string }>) => Promise<void>
  isDownloading: boolean
  downloadProgress: DownloadProgress | null
  error: Error | null
  clearError: () => void
}

/**
 * Hook for managing banner downloads with progress tracking
 */
export function useDownload(): UseDownloadResult {
  const [isDownloading, setIsDownloading] = useState(false)
  const [downloadProgress, setDownloadProgress] = useState<DownloadProgress | null>(null)
  const [error, setError] = useState<Error | null>(null)

  const downloadSingleBanner = useCallback(async (imageUrl: string, fileName?: string) => {
    setIsDownloading(true)
    setError(null)
    try {
      const finalFileName = fileName || generateFileName("banner")
      await downloadBanner(imageUrl, finalFileName)
    } catch (err) {
      setError(err instanceof Error ? err : new Error("Failed to download banner"))
    } finally {
      setIsDownloading(false)
    }
  }, [])

  const downloadAll = useCallback(async (banners: Array<{ imageUrl: string; id: string }>) => {
    if (banners.length === 0) {
      return
    }

    setIsDownloading(true)
    setError(null)
    setDownloadProgress({ current: 0, total: banners.length })

    try {
      await downloadAllBanners(banners, (current, total) => {
        setDownloadProgress({ current, total })
      })
    } catch (err) {
      setError(err instanceof Error ? err : new Error("Failed to download banners"))
    } finally {
      setIsDownloading(false)
      setDownloadProgress(null)
    }
  }, [])

  const clearError = useCallback(() => {
    setError(null)
  }, [])

  return {
    downloadSingleBanner,
    downloadAll,
    isDownloading,
    downloadProgress,
    error,
    clearError,
  }
}
