import userEvent from "@testing-library/user-event"
import { describe, expect, it } from "vitest"
import { render, screen } from "@/test/test-utils"
import { App } from "./App"

describe("App", () => {
  it("renders navigation", () => {
    render(<App />)
    expect(screen.getByText("BANNERGEN")).toBeInTheDocument()
  })
  it("renders generator page by default", () => {
    render(<App />)
    return expect(
      screen.findByRole("heading", { name: /создавайте/i }),
    ).resolves.toBeInTheDocument()
  })
  it("navigates to gallery page", async () => {
    const user = userEvent.setup()
    render(<App />)
    await user.click(screen.getByText("Галерея"))
    expect(await screen.findByText("ГАЛЕРЕЯ")).toBeInTheDocument()
  })
  it("navigates back to generator from gallery", async () => {
    const user = userEvent.setup()
    render(<App />)
    await user.click(screen.getByText("Галерея"))
    await user.click(screen.getByText("Генератор"))
    expect(await screen.findByRole("heading", { name: /создавайте/i })).toBeInTheDocument()
  })
})
