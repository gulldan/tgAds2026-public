import userEvent from "@testing-library/user-event"
import { Download } from "lucide-react"
import { describe, expect, it, vi } from "vitest"
import { render, screen } from "@/test/test-utils"
import { IconButton } from "./IconButton"

describe("IconButton", () => {
  it("renders with accessible label", () => {
    render(<IconButton icon={Download} label="Download file" />)
    expect(screen.getByLabelText("Download file")).toBeInTheDocument()
  })
  it("applies variant styles", () => {
    const { rerender } = render(<IconButton icon={Download} label="Test" variant="default" />)
    let button = screen.getByRole("button")
    expect(button).toHaveClass("text-zinc-400")
    rerender(<IconButton icon={Download} label="Test" variant="danger" />)
    button = screen.getByRole("button")
    expect(button).toHaveClass("hover:text-red-500")
  })
  it("handles click events", async () => {
    const handleClick = vi.fn()
    const user = userEvent.setup()
    render(<IconButton icon={Download} label="Test" onClick={handleClick} />)
    await user.click(screen.getByRole("button"))
    expect(handleClick).toHaveBeenCalledTimes(1)
  })
  it("shows title on hover", () => {
    render(<IconButton icon={Download} label="Download" />)
    const button = screen.getByRole("button")
    expect(button).toHaveAttribute("title", "Download")
  })
})
