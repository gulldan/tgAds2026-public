import userEvent from "@testing-library/user-event"
import { describe, expect, it, vi } from "vitest"
import { render, screen } from "@/test/test-utils"
import { ColorPicker } from "./ColorPicker"

describe("ColorPicker", () => {
  const defaultProps = {
    value: "blue-600",
    onChange: vi.fn(),
  }
  it("renders with label", () => {
    render(<ColorPicker {...defaultProps} label="Test Color" />)
    expect(screen.getByText("Test Color")).toBeInTheDocument()
  })
  it("renders all color options", () => {
    render(<ColorPicker {...defaultProps} />)
    const buttons = screen.getAllByRole("button")
    expect(buttons.length).toBeGreaterThan(0)
  })
  it("highlights selected color", () => {
    render(<ColorPicker {...defaultProps} value="blue-600" />)
    const blueButton = screen.getByRole("button", { name: /синий/i })
    expect(blueButton).toHaveClass("border-white", "scale-110")
  })
  it("calls onChange when color is clicked", async () => {
    const handleChange = vi.fn()
    const user = userEvent.setup()
    render(<ColorPicker {...defaultProps} onChange={handleChange} />)
    const redButton = screen.getByRole("button", { name: /красный/i })
    await user.click(redButton)
    expect(handleChange).toHaveBeenCalledWith("red-600")
  })
})
