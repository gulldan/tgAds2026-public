import userEvent from "@testing-library/user-event"
import { describe, expect, it, vi } from "vitest"
import { render, screen } from "@/test/test-utils"
import { Input } from "./Input"

describe("Input", () => {
  it("renders with label", () => {
    render(<Input label="Test Label" />)
    expect(screen.getByLabelText("Test Label")).toBeInTheDocument()
  })
  it("renders without label", () => {
    render(<Input placeholder="Test" />)
    expect(screen.getByPlaceholderText("Test")).toBeInTheDocument()
  })
  it("displays error message", () => {
    render(<Input label="Test" error="Error message" />)
    expect(screen.getByText("Error message")).toBeInTheDocument()
  })
  it("applies error styles when error is present", () => {
    render(<Input error="Error" />)
    const input = screen.getByRole("textbox")
    expect(input).toHaveClass("border-red-500")
  })
  it("handles onChange events", async () => {
    const handleChange = vi.fn()
    const user = userEvent.setup()
    render(<Input onChange={handleChange} />)
    const input = screen.getByRole("textbox")
    await user.type(input, "test")
    expect(handleChange).toHaveBeenCalled()
  })
  it("applies fullWidth styles", () => {
    const { container } = render(<Input fullWidth />)
    expect(container.firstChild).toHaveClass("w-full")
  })
})
