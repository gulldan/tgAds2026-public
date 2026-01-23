import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

// Unmock the module since setup.ts mocks it globally
vi.unmock("@/services/downloadService")

import { downloadAllBanners, downloadBanner, generateFileName } from "./downloadService"

describe("downloadService", () => {
  describe("generateFileName", () => {
    it("generates filename with prefix and timestamp", () => {
      const fileName = generateFileName("banner")
      expect(fileName).toMatch(/^banner_\d+_[a-z0-9-]+\.png$/)
    })

    it("uses specified format", () => {
      const fileName = generateFileName("banner", "jpg")
      expect(fileName).toMatch(/\.jpg$/)
    })

    it("generates unique filenames", () => {
      const fileName1 = generateFileName("banner")
      const fileName2 = generateFileName("banner")
      expect(fileName1).not.toBe(fileName2)
    })
  })

  describe("downloadBanner", () => {
    let mockClick: ReturnType<typeof vi.fn>
    let mockLink: HTMLAnchorElement

    beforeEach(() => {
      mockClick = vi.fn()

      mockLink = {
        href: "",
        download: "",
        click: mockClick,
      } as unknown as HTMLAnchorElement

      // Mock window.URL methods instead of replacing the entire URL class
      vi.spyOn(window.URL, "createObjectURL").mockImplementation(() => "blob:test-url")
      vi.spyOn(window.URL, "revokeObjectURL").mockImplementation(() => {})

      vi.spyOn(document, "createElement").mockReturnValue(mockLink)
      vi.spyOn(document.body, "appendChild").mockImplementation(() => mockLink)
      vi.spyOn(document.body, "removeChild").mockImplementation(() => mockLink)
    })

    afterEach(() => {
      vi.restoreAllMocks()
      vi.unstubAllGlobals()
    })

    it("downloads banner successfully", async () => {
      const mockBlob = new Blob(["test"], { type: "image/png" })
      vi.stubGlobal(
        "fetch",
        vi.fn().mockResolvedValue({
          ok: true,
          blob: () => Promise.resolve(mockBlob),
        }),
      )

      await downloadBanner("https://example.com/image.png", "test.png")

      expect(fetch).toHaveBeenCalledWith("https://example.com/image.png")
      expect(window.URL.createObjectURL).toHaveBeenCalledWith(mockBlob)
      expect(mockLink.download).toBe("test.png")
      expect(mockClick).toHaveBeenCalled()
      expect(window.URL.revokeObjectURL).toHaveBeenCalledWith("blob:test-url")
    })

    it("throws error on fetch failure", async () => {
      vi.stubGlobal(
        "fetch",
        vi.fn().mockResolvedValue({
          ok: false,
          status: 404,
        }),
      )

      await expect(downloadBanner("https://example.com/missing.png", "test.png")).rejects.toThrow(
        "Failed to download banner",
      )
    })

    it("throws error on network failure", async () => {
      vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("Network error")))

      await expect(downloadBanner("https://example.com/image.png", "test.png")).rejects.toThrow(
        "Failed to download banner",
      )
    })
  })

  describe("downloadAllBanners", () => {
    beforeEach(() => {
      const mockBlob = new Blob(["test"], { type: "image/png" })
      vi.stubGlobal(
        "fetch",
        vi.fn().mockResolvedValue({
          ok: true,
          blob: () => Promise.resolve(mockBlob),
        }),
      )

      // Mock window.URL methods instead of replacing the entire URL class
      vi.spyOn(window.URL, "createObjectURL").mockReturnValue("blob:test-url")
      vi.spyOn(window.URL, "revokeObjectURL").mockImplementation(() => {})

      const mockLink = {
        href: "",
        download: "",
        click: vi.fn(),
      } as unknown as HTMLAnchorElement

      vi.spyOn(document, "createElement").mockReturnValue(mockLink)
      vi.spyOn(document.body, "appendChild").mockImplementation(() => mockLink)
      vi.spyOn(document.body, "removeChild").mockImplementation(() => mockLink)

      vi.useFakeTimers()
    })

    afterEach(() => {
      vi.restoreAllMocks()
      vi.unstubAllGlobals()
      vi.useRealTimers()
    })

    it("downloads all banners with progress callback", async () => {
      const banners = [
        { imageUrl: "https://example.com/1.png", id: "1" },
        { imageUrl: "https://example.com/2.png", id: "2" },
        { imageUrl: "https://example.com/3.png", id: "3" },
      ]
      const onProgress = vi.fn()

      const downloadPromise = downloadAllBanners(banners, onProgress)

      await vi.advanceTimersByTimeAsync(0)
      expect(onProgress).toHaveBeenCalledWith(1, 3)

      await vi.advanceTimersByTimeAsync(500)
      expect(onProgress).toHaveBeenCalledWith(2, 3)

      await vi.advanceTimersByTimeAsync(500)
      expect(onProgress).toHaveBeenCalledWith(3, 3)

      await downloadPromise
      expect(onProgress).toHaveBeenCalledTimes(3)
    })

    it("downloads empty array without errors", async () => {
      const onProgress = vi.fn()
      await downloadAllBanners([], onProgress)
      expect(onProgress).not.toHaveBeenCalled()
    })
  })
})
