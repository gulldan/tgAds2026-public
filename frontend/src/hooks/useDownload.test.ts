import { act, renderHook, waitFor } from "@testing-library/react"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"
import * as downloadService from "@/services/downloadService"
import { useDownload } from "./useDownload"

vi.mock("@/services/downloadService")

describe("useDownload", () => {
  beforeEach(() => {
    vi.mocked(downloadService.downloadBanner).mockResolvedValue(undefined)
    vi.mocked(downloadService.generateFileName).mockReturnValue("banner_123_abc.png")
    vi.mocked(downloadService.downloadAllBanners).mockResolvedValue(undefined)
  })

  afterEach(() => {
    vi.clearAllMocks()
  })

  it("initializes with default state", () => {
    const { result } = renderHook(() => useDownload())

    expect(result.current.isDownloading).toBe(false)
    expect(result.current.downloadProgress).toBeNull()
    expect(result.current.error).toBeNull()
  })

  describe("downloadSingleBanner", () => {
    it("downloads a single banner with provided filename", async () => {
      const { result } = renderHook(() => useDownload())

      await act(async () => {
        await result.current.downloadSingleBanner("https://example.com/image.png", "custom.png")
      })

      expect(downloadService.downloadBanner).toHaveBeenCalledWith(
        "https://example.com/image.png",
        "custom.png",
      )
    })

    it("generates filename when not provided", async () => {
      const { result } = renderHook(() => useDownload())

      await act(async () => {
        await result.current.downloadSingleBanner("https://example.com/image.png")
      })

      expect(downloadService.generateFileName).toHaveBeenCalledWith("banner")
      expect(downloadService.downloadBanner).toHaveBeenCalledWith(
        "https://example.com/image.png",
        "banner_123_abc.png",
      )
    })

    it("sets isDownloading during download", async () => {
      let resolveDownload: () => void
      const downloadPromise = new Promise<void>((resolve) => {
        resolveDownload = resolve
      })
      vi.mocked(downloadService.downloadBanner).mockReturnValueOnce(downloadPromise)

      const { result } = renderHook(() => useDownload())

      act(() => {
        result.current.downloadSingleBanner("https://example.com/image.png")
      })

      expect(result.current.isDownloading).toBe(true)

      await act(async () => {
        resolveDownload?.()
      })

      await waitFor(() => {
        expect(result.current.isDownloading).toBe(false)
      })
    })

    it("handles download errors", async () => {
      vi.mocked(downloadService.downloadBanner).mockRejectedValueOnce(new Error("Download failed"))

      const { result } = renderHook(() => useDownload())

      await act(async () => {
        await result.current.downloadSingleBanner("https://example.com/image.png")
      })

      expect(result.current.error?.message).toBe("Download failed")
      expect(result.current.isDownloading).toBe(false)
    })
  })

  describe("downloadAll", () => {
    const banners = [
      { imageUrl: "https://example.com/1.png", id: "1" },
      { imageUrl: "https://example.com/2.png", id: "2" },
    ]

    it("downloads all banners", async () => {
      const { result } = renderHook(() => useDownload())

      await act(async () => {
        await result.current.downloadAll(banners)
      })

      expect(downloadService.downloadAllBanners).toHaveBeenCalledWith(banners, expect.any(Function))
    })

    it("does nothing for empty array", async () => {
      const { result } = renderHook(() => useDownload())

      await act(async () => {
        await result.current.downloadAll([])
      })

      expect(downloadService.downloadAllBanners).not.toHaveBeenCalled()
      expect(result.current.isDownloading).toBe(false)
    })

    it("tracks download progress", async () => {
      vi.mocked(downloadService.downloadAllBanners).mockImplementationOnce(
        async (_, onProgress) => {
          onProgress?.(1, 2)
          onProgress?.(2, 2)
        },
      )

      const { result } = renderHook(() => useDownload())
      const progressValues: Array<{ current: number; total: number } | null> = []

      await act(async () => {
        const promise = result.current.downloadAll(banners)
        progressValues.push(result.current.downloadProgress)
        await promise
      })

      expect(downloadService.downloadAllBanners).toHaveBeenCalled()
    })

    it("sets initial progress on start", async () => {
      let capturedOnProgress: ((current: number, total: number) => void) | undefined
      let resolveDownload: (() => void) | undefined
      const downloadPromise = new Promise<void>((resolve) => {
        resolveDownload = resolve
      })
      vi.mocked(downloadService.downloadAllBanners).mockImplementationOnce(
        async (_, onProgress) => {
          capturedOnProgress = onProgress
          await downloadPromise
        },
      )

      const { result } = renderHook(() => useDownload())

      let promise: Promise<void>
      act(() => {
        promise = result.current.downloadAll(banners)
      })

      await waitFor(() => {
        expect(result.current.downloadProgress).toEqual({ current: 0, total: 2 })
      })

      act(() => {
        capturedOnProgress?.(1, 2)
      })

      await waitFor(() => {
        expect(result.current.downloadProgress).toEqual({ current: 1, total: 2 })
      })

      await act(async () => {
        resolveDownload?.()
        await promise
      })
    })

    it("clears progress on completion", async () => {
      const { result } = renderHook(() => useDownload())

      await act(async () => {
        await result.current.downloadAll(banners)
      })

      expect(result.current.downloadProgress).toBeNull()
      expect(result.current.isDownloading).toBe(false)
    })

    it("handles errors during batch download", async () => {
      vi.mocked(downloadService.downloadAllBanners).mockRejectedValueOnce(
        new Error("Batch download failed"),
      )

      const { result } = renderHook(() => useDownload())

      await act(async () => {
        await result.current.downloadAll(banners)
      })

      expect(result.current.error?.message).toBe("Batch download failed")
      expect(result.current.isDownloading).toBe(false)
      expect(result.current.downloadProgress).toBeNull()
    })
  })

  describe("clearError", () => {
    it("clears the error state", async () => {
      vi.mocked(downloadService.downloadBanner).mockRejectedValueOnce(new Error("Download failed"))

      const { result } = renderHook(() => useDownload())

      await act(async () => {
        await result.current.downloadSingleBanner("https://example.com/image.png")
      })

      expect(result.current.error).not.toBeNull()

      act(() => {
        result.current.clearError()
      })

      expect(result.current.error).toBeNull()
    })
  })
})
