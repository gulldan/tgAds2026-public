import { describe, expect, it } from "vitest"
import { render, screen } from "@/test/test-utils"
import { Card } from "./Card"

describe("Card", () => {
  it("renders children", () => {
    render(<Card>Test content</Card>)
    expect(screen.getByText("Test content")).toBeInTheDocument()
  })
  it("applies padding styles", () => {
    const { container, rerender } = render(<Card padding="none">Content</Card>)
    let card = container.firstChild as HTMLElement
    expect(card).not.toHaveClass("p-4", "p-6", "p-8")
    rerender(<Card padding="sm">Content</Card>)
    card = container.firstChild as HTMLElement
    expect(card).toHaveClass("p-4")
    rerender(<Card padding="md">Content</Card>)
    card = container.firstChild as HTMLElement
    expect(card).toHaveClass("p-6")
    rerender(<Card padding="lg">Content</Card>)
    card = container.firstChild as HTMLElement
    expect(card).toHaveClass("p-8")
  })
  it("applies custom className", () => {
    const { container } = render(<Card className="custom-class">Content</Card>)
    expect(container.firstChild).toHaveClass("custom-class")
  })
})
