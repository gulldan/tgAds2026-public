import userEvent from "@testing-library/user-event"
import { Download } from "lucide-react"
import { describe, expect, it, vi } from "vitest"
import { render, screen } from "@/test/test-utils"
import { Button } from "./Button"

describe("Button", () => {
  it("renders with children", () => {
    render(<Button>Click me</Button>)
    expect(
      screen.getByRole("button", {
        name: /click me/i,
      }),
    ).toBeInTheDocument()
  })
  it("applies primary variant styles by default", () => {
    render(<Button>Primary</Button>)
    const button = screen.getByRole("button")
    expect(button).toHaveClass("bg-blue-600")
  })
  it("applies secondary variant styles", () => {
    render(<Button variant="secondary">Secondary</Button>)
    const button = screen.getByRole("button")
    expect(button).toHaveClass("bg-zinc-900")
  })
  it("renders with icon on left", () => {
    render(
      <Button icon={Download} iconPosition="left">
        Download
      </Button>,
    )
    const button = screen.getByRole("button")
    expect(button.querySelector("svg")).toBeInTheDocument()
  })
  it("renders with icon on right", () => {
    render(
      <Button icon={Download} iconPosition="right">
        Download
      </Button>,
    )
    const button = screen.getByRole("button")
    expect(button.querySelector("svg")).toBeInTheDocument()
  })
  it("handles click events", async () => {
    const handleClick = vi.fn()
    const user = userEvent.setup()
    render(<Button onClick={handleClick}>Click</Button>)
    await user.click(screen.getByRole("button"))
    expect(handleClick).toHaveBeenCalledTimes(1)
  })
  it("disables button when disabled prop is true", () => {
    render(<Button disabled>Disabled</Button>)
    expect(screen.getByRole("button")).toBeDisabled()
  })
  it("applies fullWidth styles", () => {
    render(<Button fullWidth>Full Width</Button>)
    expect(screen.getByRole("button")).toHaveClass("w-full")
  })
  it("applies custom className", () => {
    render(<Button className="custom-class">Custom</Button>)
    expect(screen.getByRole("button")).toHaveClass("custom-class")
  })
})
