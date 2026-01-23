import userEvent from "@testing-library/user-event"
import { describe, expect, it, vi } from "vitest"
import { render, screen } from "@/test/test-utils"
import { BannerCard } from "./BannerCard"

describe("BannerCard", () => {
  const defaultProps = {
    title: "Test Banner",
    style: "Смелый" as const,
    color: "bg-blue-600",
  }
  it("renders banner title and style", () => {
    render(<BannerCard {...defaultProps} />)
    expect(screen.getByText("Test Banner")).toBeInTheDocument()
    expect(screen.getByText("Смелый")).toBeInTheDocument()
  })
  it("renders action buttons", () => {
    render(<BannerCard {...defaultProps} />)
    expect(screen.getByText("Редактировать")).toBeInTheDocument()
    expect(screen.getByText("Скачать")).toBeInTheDocument()
  })
  it("calls onEdit when edit button is clicked", async () => {
    const onEdit = vi.fn()
    const user = userEvent.setup()
    render(<BannerCard {...defaultProps} onEdit={onEdit} />)
    await user.click(screen.getByText("Редактировать"))
    expect(onEdit).toHaveBeenCalledTimes(1)
  })
  it("calls onDownload when download button is clicked", async () => {
    const onDownload = vi.fn()
    const user = userEvent.setup()
    render(<BannerCard {...defaultProps} onDownload={onDownload} />)
    await user.click(screen.getByText("Скачать"))
    expect(onDownload).toHaveBeenCalledTimes(1)
  })
  it("applies large size classes", () => {
    const { container } = render(<BannerCard {...defaultProps} size="large" />)
    const card = container.firstChild as HTMLElement
    expect(card).toHaveClass("md:col-span-2", "md:row-span-2")
  })
  it("applies normal size by default", () => {
    const { container } = render(<BannerCard {...defaultProps} />)
    const card = container.firstChild as HTMLElement
    expect(card).not.toHaveClass("md:col-span-2")
  })
})
