import { beforeEach, describe, expect, it, vi } from "vitest"
import { apiClient } from "@/api/client"
import { render, screen, waitFor } from "@/test/test-utils"
import { GalleryPage } from "./GalleryPage"

const emptyListResponse = {
  data: {
    banners: [],
    total: 0,
    page: 1,
    page_size: 20,
  },
  timestamp: "2024-01-01T00:00:00Z",
}

describe("GalleryPage", () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(apiClient.listBanners).mockResolvedValue(emptyListResponse)
  })

  it("renders gallery heading", () => {
    render(<GalleryPage />)
    expect(screen.getByText("ГАЛЕРЕЯ")).toBeInTheDocument()
  })

  it("renders description when no API banners", async () => {
    render(<GalleryPage />)
    await waitFor(() => {
      expect(screen.getByText(/Баннеры появятся здесь после генерации/i)).toBeInTheDocument()
    })
  })

  it("shows API banners when loaded", async () => {
    vi.mocked(apiClient.listBanners).mockResolvedValue({
      data: {
        banners: [
          {
            id: "api-1",
            image_url: "https://example.com/api-banner.jpg",
            text: "API Banner Text",
            style: "minimalist" as const,
            language: "ru" as const,
            prompt: "test prompt",
            created_at: "2024-01-01",
            version_number: 1,
            total_versions: 1,
          },
        ],
        total: 1,
        page: 1,
        page_size: 20,
      },
      timestamp: "2024-01-01T00:00:00Z",
    })

    render(<GalleryPage />)

    expect(await screen.findByText("API Banner Text")).toBeInTheDocument()
  })

  it("has edit link to banner edit page", async () => {
    vi.mocked(apiClient.listBanners).mockResolvedValue({
      data: {
        banners: [
          {
            id: "api-1",
            image_url: "https://example.com/api-banner.jpg",
            text: "API Banner Text",
            style: "minimalist" as const,
            language: "ru" as const,
            prompt: "test prompt",
            created_at: "2024-01-01",
            version_number: 1,
            total_versions: 1,
          },
        ],
        total: 1,
        page: 1,
        page_size: 20,
      },
      timestamp: "2024-01-01T00:00:00Z",
    })

    render(<GalleryPage />)

    await screen.findByText("API Banner Text")
    const editLink = await screen.findByRole("link", { name: /редактировать/i })
    expect(editLink).toHaveAttribute("href", "/gallery/api-1/edit")
  })

  it("shows error state", async () => {
    const mockError = { message: "Failed to load", status: 500 }
    vi.mocked(apiClient.listBanners).mockRejectedValue(mockError)

    render(<GalleryPage />)

    await waitFor(() => {
      expect(screen.getByText("Ошибка загрузки")).toBeInTheDocument()
    })
  })
})
