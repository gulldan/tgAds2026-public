import userEvent from "@testing-library/user-event"
import { describe, expect, it, vi } from "vitest"
import { render, screen } from "@/test/test-utils"
import { EditorPage } from "./EditorPage"

describe("EditorPage", () => {
  const defaultProps = {
    onBack: vi.fn(),
    initialTitle: "Test Banner",
    initialColor: "bg-blue-600",
  }
  it("renders editor toolbar", () => {
    render(<EditorPage {...defaultProps} />)
    expect(screen.getByText("Назад")).toBeInTheDocument()
    expect(screen.getByText("Экспорт")).toBeInTheDocument()
  })
  it("renders canvas with initial layers", () => {
    render(<EditorPage {...defaultProps} />)
    expect(screen.getAllByText("Test Banner").length).toBeGreaterThan(0)
    expect(screen.getByText("Subtitle text here")).toBeInTheDocument()
  })
  it("renders editor panels", () => {
    render(<EditorPage {...defaultProps} />)
    expect(screen.getByText("Слои")).toBeInTheDocument()
    expect(screen.getByText("Типографика")).toBeInTheDocument()
    expect(screen.getByText("Фон")).toBeInTheDocument()
    expect(screen.getByText("Стили")).toBeInTheDocument()
  })
  it("renders background image when provided", () => {
    render(<EditorPage {...defaultProps} initialImageUrl="https://example.com/banner.jpg" />)
    const image = screen.getByAltText("Banner background")
    expect(image).toHaveAttribute("src", "https://example.com/banner.jpg")
  })
  it("calls onBack when back button is clicked", async () => {
    const onBack = vi.fn()
    const user = userEvent.setup()
    render(<EditorPage {...defaultProps} onBack={onBack} />)
    await user.click(screen.getByText("Назад"))
    expect(onBack).toHaveBeenCalledTimes(1)
  })
  it("adds new layer when add button is clicked", async () => {
    const user = userEvent.setup()
    render(<EditorPage {...defaultProps} />)
    // Open layers panel
    await user.click(screen.getByText("Слои"))
    // Click add layer button
    await user.click(screen.getByText("Добавить слой"))
    // Check that new layer appears
    expect(screen.getAllByText("New Text Layer").length).toBeGreaterThan(0)
  })
  it("toggles section expansion", async () => {
    const user = userEvent.setup()
    render(<EditorPage {...defaultProps} />)
    // Typography section should be expanded by default
    expect(screen.getByLabelText(/Текст/i)).toBeInTheDocument()
    // Click another section to collapse typography
    await user.click(screen.getByText("Фон"))
    // Typography controls should be hidden
    expect(screen.queryByLabelText(/Текст/i)).not.toBeInTheDocument()
  })
  it("updates layer text", async () => {
    const user = userEvent.setup()
    render(<EditorPage {...defaultProps} />)
    const textarea = screen.getByLabelText(/Текст/i) as HTMLTextAreaElement
    await user.clear(textarea)
    await user.type(textarea, "Updated text")
    expect(textarea.value).toBe("Updated text")
  })
})
