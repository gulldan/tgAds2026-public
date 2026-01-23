import userEvent from "@testing-library/user-event"
import { describe, expect, it } from "vitest"
import { render, screen } from "@/test/test-utils"
import { Navigation } from "./Navigation"

describe("Navigation", () => {
  it("renders logo and navigation links", () => {
    render(<Navigation />)
    expect(screen.getByText("BANNERGEN")).toBeInTheDocument()
    expect(screen.getByText("Генератор")).toBeInTheDocument()
    expect(screen.getByText("Галерея")).toBeInTheDocument()
  })
  it("highlights active page", () => {
    render(<Navigation />, { route: "/gallery" })
    const galleryLink = screen.getByRole("link", { name: "Галерея" })
    expect(galleryLink).toHaveAttribute("aria-current", "page")
  })
  it("renders correct link targets", () => {
    render(<Navigation />)
    expect(screen.getByRole("link", { name: "Генератор" })).toHaveAttribute("href", "/")
    expect(screen.getByRole("link", { name: "Галерея" })).toHaveAttribute("href", "/gallery")
  })
  it("toggles language on button click", async () => {
    const user = userEvent.setup()
    render(<Navigation />)
    const langButton = screen.getByText("RU")
    expect(langButton).toBeInTheDocument()
    await user.click(langButton)
    expect(screen.getByText("EN")).toBeInTheDocument()
  })
  it("navigates to home when clicking logo", async () => {
    const user = userEvent.setup()
    render(<Navigation />, { route: "/gallery" })
    await user.click(screen.getByLabelText("BannerGen Home"))
    expect(screen.getByLabelText("BannerGen Home")).toHaveAttribute("href", "/")
  })
})
