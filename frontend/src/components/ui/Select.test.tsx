import userEvent from "@testing-library/user-event"
import { describe, expect, it, vi } from "vitest"
import { render, screen } from "@/test/test-utils"
import { Select } from "./Select"

describe("Select", () => {
  const options = ["Option 1", "Option 2", "Option 3"]
  it("renders with label", () => {
    render(<Select label="Test Label" options={options} />)
    expect(screen.getByLabelText("Test Label")).toBeInTheDocument()
  })
  it("renders all options", () => {
    render(<Select options={options} />)
    options.forEach((option) => {
      expect(screen.getByText(option)).toBeInTheDocument()
    })
  })
  it("handles onChange events", async () => {
    const handleChange = vi.fn()
    const user = userEvent.setup()
    render(<Select options={options} onChange={handleChange} />)
    const select = screen.getByRole("combobox")
    await user.selectOptions(select, "Option 2")
    expect(handleChange).toHaveBeenCalled()
  })
  it("applies fullWidth styles", () => {
    const { container } = render(<Select options={options} fullWidth />)
    const wrapper = container.firstChild as HTMLElement
    expect(wrapper).toHaveClass("w-full")
  })
})
