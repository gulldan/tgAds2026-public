import userEvent from "@testing-library/user-event"
import { describe, expect, it, vi } from "vitest"
import { render, screen } from "@/test/test-utils"
import { GeneratedBannerCard } from "./GeneratedBannerCard"

describe("GeneratedBannerCard", () => {
  const defaultProps = {
    id: "banner-1",
    imageUrl: "https://example.com/banner.jpg",
    text: "Test Banner Text",
    style: "minimalist" as const,
    onDownload: vi.fn(),
  }

  it("renders banner image with correct src and alt", () => {
    render(<GeneratedBannerCard {...defaultProps} />)
    const img = screen.getByRole("img")
    expect(img).toHaveAttribute("src", defaultProps.imageUrl)
    expect(img).toHaveAttribute("alt", defaultProps.text)
  })

  it("renders banner text", () => {
    render(<GeneratedBannerCard {...defaultProps} />)
    expect(screen.getByText("Test Banner Text")).toBeInTheDocument()
  })

  it("renders style badge with display name", () => {
    render(<GeneratedBannerCard {...defaultProps} />)
    expect(screen.getByText("Минималистичный")).toBeInTheDocument()
  })

  it("renders bold style badge correctly", () => {
    render(<GeneratedBannerCard {...defaultProps} style="bold" />)
    expect(screen.getByText("Смелый")).toBeInTheDocument()
  })

  it("renders action buttons", () => {
    render(<GeneratedBannerCard {...defaultProps} />)
    expect(screen.getByRole("link", { name: /редактировать/i })).toBeInTheDocument()
    expect(screen.getByRole("button", { name: /скачать/i })).toBeInTheDocument()
  })

  it("renders edit link with correct href", () => {
    render(<GeneratedBannerCard {...defaultProps} />)
    const editLink = screen.getByRole("link", { name: /редактировать/i })
    expect(editLink).toHaveAttribute("href", "/gallery/banner-1/edit")
  })

  it("calls onDownload when download button is clicked", async () => {
    const onDownload = vi.fn()
    const user = userEvent.setup()
    render(<GeneratedBannerCard {...defaultProps} onDownload={onDownload} />)

    await user.click(screen.getByRole("button", { name: /скачать/i }))
    expect(onDownload).toHaveBeenCalledTimes(1)
  })

  it("applies hover styles container class", () => {
    const { container } = render(<GeneratedBannerCard {...defaultProps} />)
    const card = container.firstChild as HTMLElement
    expect(card).toHaveClass("group")
    expect(card).toHaveClass("hover:-translate-y-1")
    expect(card).toHaveClass("hover:border-white/20")
  })

  it("renders image with aspect-video class", () => {
    const { container } = render(<GeneratedBannerCard {...defaultProps} />)
    const imageContainer = container.querySelector(".aspect-video")
    expect(imageContainer).toBeInTheDocument()
  })

  it("does not render prompt button when prompt is not provided", () => {
    render(<GeneratedBannerCard {...defaultProps} />)
    expect(screen.queryByRole("button", { name: /промпт/i })).not.toBeInTheDocument()
  })

  it("renders prompt toggle button when prompt is provided", () => {
    render(<GeneratedBannerCard {...defaultProps} prompt="A beautiful sunset" />)
    expect(screen.getByRole("button", { name: /промпт/i })).toBeInTheDocument()
  })

  it("toggles prompt visibility on button click", async () => {
    const user = userEvent.setup()
    const promptText = "A beautiful sunset over mountains"

    render(<GeneratedBannerCard {...defaultProps} prompt={promptText} />)

    // Prompt should not be visible initially
    expect(screen.queryByText(promptText)).not.toBeInTheDocument()

    // Click to show prompt
    await user.click(screen.getByRole("button", { name: /промпт/i }))
    expect(screen.getByText(promptText)).toBeInTheDocument()

    // Click again to hide prompt
    await user.click(screen.getByRole("button", { name: /промпт/i }))
    expect(screen.queryByText(promptText)).not.toBeInTheDocument()
  })

  it("renders prompt in collapsible section", async () => {
    const user = userEvent.setup()
    const promptText = "Test prompt text for generation"

    const { container } = render(<GeneratedBannerCard {...defaultProps} prompt={promptText} />)

    await user.click(screen.getByRole("button", { name: /промпт/i }))

    // Check that prompt is in the correct container
    const promptContainer = container.querySelector(".border-t.border-white\\/5")
    expect(promptContainer).toBeInTheDocument()
    expect(promptContainer).toHaveTextContent(promptText)
  })
})
