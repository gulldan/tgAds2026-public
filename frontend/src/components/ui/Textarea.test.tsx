import userEvent from "@testing-library/user-event"
import { describe, expect, it, vi } from "vitest"
import { render, screen } from "@/test/test-utils"
import { Textarea } from "./Textarea"

describe("Textarea", () => {
  it("renders with label", () => {
    render(<Textarea label="Test Label" />)
    expect(screen.getByLabelText("Test Label")).toBeInTheDocument()
  })
  it("displays character count", () => {
    render(<Textarea value="test" maxLength={100} showCharCount />)
    expect(screen.getByText("4 / 100")).toBeInTheDocument()
  })
  it("displays error message", () => {
    render(<Textarea error="Error message" />)
    expect(screen.getByText("Error message")).toBeInTheDocument()
  })
  it("handles onChange events", async () => {
    const handleChange = vi.fn()
    const user = userEvent.setup()
    render(<Textarea onChange={handleChange} />)
    const textarea = screen.getByRole("textbox")
    await user.type(textarea, "test")
    expect(handleChange).toHaveBeenCalled()
  })
  it("respects maxLength", () => {
    render(<Textarea maxLength={10} />)
    const textarea = screen.getByRole("textbox") as HTMLTextAreaElement
    expect(textarea.maxLength).toBe(10)
  })
})
