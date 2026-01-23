import { describe, expect, it } from "vitest"
import { render, screen } from "@/test/test-utils"
import { ProgressBar } from "./ProgressBar"

describe("ProgressBar", () => {
  it("renders with correct progress width", () => {
    const { container } = render(<ProgressBar progress={50} />)
    const progressFill = container.querySelector(".bg-blue-600")
    expect(progressFill).toHaveStyle({ width: "50%" })
  })

  it("clamps progress to 0-100 range", () => {
    const { container, rerender } = render(<ProgressBar progress={150} />)
    let progressFill = container.querySelector(".bg-blue-600")
    expect(progressFill).toHaveStyle({ width: "100%" })

    rerender(<ProgressBar progress={-20} />)
    progressFill = container.querySelector(".bg-blue-600")
    expect(progressFill).toHaveStyle({ width: "0%" })
  })

  it("shows label when showLabel is true", () => {
    render(<ProgressBar progress={75} showLabel />)
    expect(screen.getByText("75%")).toBeInTheDocument()
  })

  it("hides label by default", () => {
    render(<ProgressBar progress={75} />)
    expect(screen.queryByText("75%")).not.toBeInTheDocument()
  })

  it("has correct accessibility attributes", () => {
    render(<ProgressBar progress={60} />)
    const progressbar = screen.getByRole("progressbar")
    expect(progressbar).toHaveAttribute("aria-valuenow", "60")
    expect(progressbar).toHaveAttribute("aria-valuemin", "0")
    expect(progressbar).toHaveAttribute("aria-valuemax", "100")
  })

  it("applies sm size class", () => {
    const { container } = render(<ProgressBar progress={50} size="sm" />)
    const track = container.querySelector('[role="progressbar"]')
    expect(track).toHaveClass("h-1")
  })

  it("applies md size class by default", () => {
    const { container } = render(<ProgressBar progress={50} />)
    const track = container.querySelector('[role="progressbar"]')
    expect(track).toHaveClass("h-2")
  })

  it("applies lg size class", () => {
    const { container } = render(<ProgressBar progress={50} size="lg" />)
    const track = container.querySelector('[role="progressbar"]')
    expect(track).toHaveClass("h-3")
  })
})
