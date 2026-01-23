import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

// Unmock the module since setup.ts mocks it globally
vi.unmock("@/api/client")

import { apiClient } from "./client"
import { ApiError } from "./types"

// Mock fetch
global.fetch = vi.fn()
describe("API Client", () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })
  afterEach(() => {
    vi.restoreAllMocks()
  })
  describe("healthCheck", () => {
    it("returns health check response", async () => {
      const mockResponse = {
        data: {
          status: "healthy",
          version: "0.1.0",
          timestamp: "2024-01-01T00:00:00Z",
        },
        timestamp: "2024-01-01T00:00:00Z",
      }
      ;(global.fetch as ReturnType<typeof vi.fn>).mockResolvedValueOnce({
        ok: true,
        json: async () => mockResponse,
      })
      const result = await apiClient.healthCheck()
      expect(result.data.status).toBe("healthy")
    })
  })
  describe("generateBanners", () => {
    it("generates banners successfully", async () => {
      const mockResponse = {
        data: {
          banners: [
            {
              id: "1",
              image_url: "https://example.com/banner.jpg",
              text: "Test Banner",
              style: "minimalist",
              language: "ru",
            },
          ],
          total_generated: 1,
          generation_time: 1.5,
        },
        timestamp: "2024-01-01T00:00:00Z",
      }
      ;(global.fetch as ReturnType<typeof vi.fn>).mockResolvedValueOnce({
        ok: true,
        json: async () => mockResponse,
      })
      const result = await apiClient.generateBanners({
        prompt: "Test banner",
        style: "minimalist",
        language: "ru",
        variants_count: 1,
      })
      expect(result.data.banners).toHaveLength(1)
      expect(result.data.total_generated).toBe(1)
    })
    it("throws ApiError on failure", async () => {
      ;(global.fetch as ReturnType<typeof vi.fn>).mockResolvedValueOnce({
        ok: false,
        status: 422,
        statusText: "Unprocessable Entity",
        json: async () => ({
          message: "Validation error",
        }),
      })
      await expect(
        apiClient.generateBanners({
          prompt: "",
          style: "minimalist",
          language: "ru",
          variants_count: 1,
        }),
      ).rejects.toThrow(ApiError)
    })
  })
  describe("listBanners", () => {
    it("lists banners with pagination", async () => {
      const mockResponse = {
        data: {
          banners: [],
          total: 0,
          page: 1,
          page_size: 20,
        },
        timestamp: "2024-01-01T00:00:00Z",
      }
      ;(global.fetch as ReturnType<typeof vi.fn>).mockResolvedValueOnce({
        ok: true,
        json: async () => mockResponse,
      })
      const result = await apiClient.listBanners({
        page: 1,
        page_size: 20,
      })
      expect(result.data.page).toBe(1)
      expect(result.data.page_size).toBe(20)
    })
  })
  describe("deleteBanner", () => {
    it("deletes banner successfully", async () => {
      const mockResponse = {
        data: {
          success: true,
        },
        timestamp: "2024-01-01T00:00:00Z",
      }
      ;(global.fetch as ReturnType<typeof vi.fn>).mockResolvedValueOnce({
        ok: true,
        json: async () => mockResponse,
      })
      const result = await apiClient.deleteBanner("test-id")
      expect(result.data).toHaveProperty("success")
    })
  })
})
