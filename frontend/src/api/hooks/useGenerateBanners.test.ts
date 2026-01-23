import { act, renderHook } from "@testing-library/react"
import { afterEach, describe, expect, it, vi } from "vitest"
import { apiClient } from "@/api/client"
import { useGenerateBanners } from "./useGenerateBanners"

const createDeferred = <T>() => {
  let resolve!: (value: T) => void
  let reject!: (reason?: unknown) => void
  const promise = new Promise<T>((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}

describe("useGenerateBanners", () => {
  afterEach(() => {
    vi.clearAllMocks()
  })

  it("initializes with default state", () => {
    const { result } = renderHook(() => useGenerateBanners())
    expect(result.current.data).toBeNull()
    expect(result.current.isLoading).toBe(false)
    expect(result.current.error).toBeNull()
    expect(result.current.progress).toBe(0)
  })

  it("generates banners successfully", async () => {
    const mockResponse = {
      data: {
        banners: [
          {
            id: "1",
            image_url: "https://example.com/banner.jpg",
            text: "Test",
            style: "minimalist" as const,
            language: "ru" as const,
          },
        ],
        total_generated: 1,
        generation_time: 1.5,
      },
      timestamp: "2024-01-01T00:00:00Z",
    }
    const deferred = createDeferred<typeof mockResponse>()
    vi.mocked(apiClient.generateBanners).mockReturnValueOnce(deferred.promise as never)
    const { result } = renderHook(() => useGenerateBanners())

    let promise: Promise<ReturnType<typeof useGenerateBanners>["data"]>
    act(() => {
      promise = result.current.generateBanners({
        prompt: "Test",
        style: "minimalist",
        language: "ru",
        variants_count: 1,
      })
    })

    expect(result.current.isLoading).toBe(true)

    await act(async () => {
      deferred.resolve(mockResponse)
      await promise
    })

    expect(result.current.isLoading).toBe(false)
    expect(result.current.data).toEqual(mockResponse.data)
    expect(result.current.error).toBeNull()
    expect(result.current.progress).toBe(100)
  })

  it("handles errors", async () => {
    const mockError = new Error("API Error")
    vi.mocked(apiClient.generateBanners).mockRejectedValueOnce(mockError)
    const { result } = renderHook(() => useGenerateBanners())

    await act(async () => {
      await result.current.generateBanners({
        prompt: "Test",
        style: "minimalist",
        language: "ru",
        variants_count: 1,
      })
    })

    expect(result.current.isLoading).toBe(false)
    expect(result.current.error).toBeTruthy()
    expect(result.current.data).toBeNull()
    expect(result.current.progress).toBe(0)
  })

  it("resets state", async () => {
    const { result } = renderHook(() => useGenerateBanners())
    act(() => {
      result.current.reset()
    })
    expect(result.current.data).toBeNull()
    expect(result.current.error).toBeNull()
    expect(result.current.isLoading).toBe(false)
    expect(result.current.progress).toBe(0)
  })
})
