import { fireEvent } from "@testing-library/react"
import { describe, expect, it, vi } from "vitest"
import { render, screen } from "@/test/test-utils"
import { Slider } from "./Slider"

describe("Slider", () => {
  const createDefaultProps = () => ({
    value: 50,
    min: 0,
    max: 100,
    onChange: vi.fn(),
  })
  it("renders with label", () => {
    render(<Slider {...createDefaultProps()} label="Test Slider" />)
    expect(screen.getByText(/Test Slider/i)).toBeInTheDocument()
  })
  it("displays current value", () => {
    render(<Slider {...createDefaultProps()} label="Test" showValue />)
    expect(screen.getByText(/50/)).toBeInTheDocument()
  })
  it("formats value with custom formatter", () => {
    render(
      <Slider {...createDefaultProps()} label="Test" showValue valueFormatter={(v) => `${v}px`} />,
    )
    expect(screen.getByText(/50px/)).toBeInTheDocument()
  })
  it("handles onChange events", () => {
    const handleChange = vi.fn()
    render(<Slider {...createDefaultProps()} onChange={handleChange} />)
    const slider = screen.getByRole("slider")
    fireEvent.change(slider, { target: { value: "75" } })
    expect(handleChange).toHaveBeenCalled()
  })
  it("respects min and max values", () => {
    render(<Slider {...createDefaultProps()} min={10} max={90} />)
    const slider = screen.getByRole("slider") as HTMLInputElement
    expect(slider.min).toBe("10")
    expect(slider.max).toBe("90")
  })
})
