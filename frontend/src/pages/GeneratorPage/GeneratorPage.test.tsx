import userEvent from "@testing-library/user-event"
import { describe, expect, it } from "vitest"
import { render, screen } from "@/test/test-utils"
import { GeneratorPage } from "./GeneratorPage"

describe("GeneratorPage", () => {
  it("renders hero heading", () => {
    render(<GeneratorPage />)
    expect(screen.getByRole("heading", { name: /создавайте/i })).toBeInTheDocument()
  })
  it("renders description", () => {
    render(<GeneratorPage />)
    expect(screen.getAllByText(/Опишите идею/i).length).toBeGreaterThan(0)
  })
  it("renders teaser button", () => {
    render(<GeneratorPage />)
    expect(screen.getByText(/пиши тут/i)).toBeInTheDocument()
  })
  it("opens form modal on teaser click", async () => {
    const user = userEvent.setup()
    render(<GeneratorPage />)
    const teaser = screen.getByText(/пиши тут/i)
    await user.click(teaser)
    expect(screen.getByRole("dialog")).toBeInTheDocument()
    expect(screen.getByLabelText(/Описание баннера/i)).toBeInTheDocument()
  })
  it("enables submit button when description is valid", async () => {
    const user = userEvent.setup()
    render(<GeneratorPage />)
    // Open the modal first
    const teaser = screen.getByText(/пиши тут/i)
    await user.click(teaser)
    const textarea = screen.getByLabelText(/Описание баннера/i)
    const submitButton = screen.getByRole("button", {
      name: /Генерировать/i,
    })
    expect(submitButton).toBeDisabled()
    await user.type(textarea, "Valid description text")
    expect(submitButton).toBeEnabled()
  })
})
