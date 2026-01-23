import userEvent from "@testing-library/user-event"
import { describe, expect, it, vi } from "vitest"
import type { GeneratedBanner } from "@/api/types"
import { render, screen } from "@/test/test-utils"
import { ResultsGrid } from "./ResultsGrid"

describe("ResultsGrid", () => {
  const mockBanners: GeneratedBanner[] = [
    {
      id: "1",
      image_url: "https://example.com/1.jpg",
      text: "Banner 1",
      style: "minimalist",
      language: "ru",
    },
    {
      id: "2",
      image_url: "https://example.com/2.jpg",
      text: "Banner 2",
      style: "bold",
      language: "ru",
    },
    {
      id: "3",
      image_url: "https://example.com/3.jpg",
      text: "Banner 3",
      style: "modern",
      language: "en",
    },
  ]

  const defaultProps = {
    banners: mockBanners,
    onDownloadSingle: vi.fn(),
    onDownloadAll: vi.fn(),
    onClear: vi.fn(),
  }

  it("renders nothing when banners array is empty", () => {
    const { container } = render(<ResultsGrid {...defaultProps} banners={[]} />)
    expect(container.firstChild).toBeNull()
  })

  it("renders header with banner count", () => {
    render(<ResultsGrid {...defaultProps} />)
    expect(screen.getByText("Результаты")).toBeInTheDocument()
    expect(screen.getByText("3 баннера")).toBeInTheDocument()
  })

  it("renders singular form for 1 banner", () => {
    render(<ResultsGrid {...defaultProps} banners={[mockBanners[0] as GeneratedBanner]} />)
    expect(screen.getByText("1 баннер")).toBeInTheDocument()
  })

  it("renders plural form for 5+ banners", () => {
    const baseBanner = mockBanners[0] as GeneratedBanner
    const manyBanners: GeneratedBanner[] = Array.from({ length: 5 }, (_, i) => ({
      ...baseBanner,
      id: String(i),
    }))
    render(<ResultsGrid {...defaultProps} banners={manyBanners} />)
    expect(screen.getByText("5 баннеров")).toBeInTheDocument()
  })

  it("renders all banner cards", () => {
    render(<ResultsGrid {...defaultProps} />)
    expect(screen.getByText("Banner 1")).toBeInTheDocument()
    expect(screen.getByText("Banner 2")).toBeInTheDocument()
    expect(screen.getByText("Banner 3")).toBeInTheDocument()
  })

  it("renders Download All and Clear buttons", () => {
    render(<ResultsGrid {...defaultProps} />)
    expect(screen.getByText("Скачать все")).toBeInTheDocument()
    expect(screen.getByText("Очистить")).toBeInTheDocument()
  })

  it("calls onDownloadAll when Download All button is clicked", async () => {
    const onDownloadAll = vi.fn()
    const user = userEvent.setup()
    render(<ResultsGrid {...defaultProps} onDownloadAll={onDownloadAll} />)

    await user.click(screen.getByText("Скачать все"))
    expect(onDownloadAll).toHaveBeenCalledTimes(1)
  })

  it("calls onClear when Clear button is clicked", async () => {
    const onClear = vi.fn()
    const user = userEvent.setup()
    render(<ResultsGrid {...defaultProps} onClear={onClear} />)

    await user.click(screen.getByText("Очистить"))
    expect(onClear).toHaveBeenCalledTimes(1)
  })

  it("renders edit links to banner edit pages", () => {
    render(<ResultsGrid {...defaultProps} />)

    const editLinks = screen.getAllByRole("link", { name: /редактировать/i })
    expect(editLinks).toHaveLength(3)
    expect(editLinks[0]).toHaveAttribute("href", "/gallery/1/edit")
    expect(editLinks[1]).toHaveAttribute("href", "/gallery/2/edit")
    expect(editLinks[2]).toHaveAttribute("href", "/gallery/3/edit")
  })

  it("calls onDownloadSingle when download button is clicked on a card", async () => {
    const onDownloadSingle = vi.fn()
    const user = userEvent.setup()
    render(<ResultsGrid {...defaultProps} onDownloadSingle={onDownloadSingle} />)

    // Get card download buttons (exact match "Скачать", not "Скачать все")
    const downloadButtons = screen.getAllByRole("button", { name: "Скачать" })
    const firstDownloadButton = downloadButtons[0]
    expect(firstDownloadButton).toBeDefined()
    await user.click(firstDownloadButton as Element)
    expect(onDownloadSingle).toHaveBeenCalledWith(mockBanners[0])
  })

  it("shows downloading state when isDownloading is true", () => {
    render(<ResultsGrid {...defaultProps} isDownloading />)
    expect(screen.getByText("Скачивание...")).toBeInTheDocument()
    expect(screen.queryByText("Скачать все")).not.toBeInTheDocument()
  })

  it("disables Download All button when isDownloading is true", () => {
    render(<ResultsGrid {...defaultProps} isDownloading />)
    const downloadButton = screen.getByText("Скачивание...").closest("button")
    expect(downloadButton).toBeDisabled()
  })

  it("applies responsive grid classes", () => {
    const { container } = render(<ResultsGrid {...defaultProps} />)
    const grid = container.querySelector(".grid")
    expect(grid).toHaveClass("grid-cols-1")
    expect(grid).toHaveClass("md:grid-cols-2")
    expect(grid).toHaveClass("lg:grid-cols-3")
  })
})
