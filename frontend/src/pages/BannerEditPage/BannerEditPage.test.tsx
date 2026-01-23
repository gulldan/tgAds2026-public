import userEvent from "@testing-library/user-event"
import { Route, Routes } from "react-router-dom"
import { beforeAll, describe, expect, it } from "vitest"
import { apiClient } from "@/api/client"
import { render, screen, waitFor } from "@/test/test-utils"
import { BannerEditPage } from "./BannerEditPage"

beforeAll(() => {
  const fileReaderMock = class {
    public onload: ((event: ProgressEvent<FileReader>) => void) | null = null

    readAsDataURL() {
      if (!this.onload) return
      this.onload({
        target: {
          result: "data:image/png;base64,BASE64DATA",
        },
      } as ProgressEvent<FileReader>)
    }
  }

  Object.defineProperty(global, "FileReader", {
    writable: true,
    value: fileReaderMock,
  })
})

describe("BannerEditPage", () => {
  it("includes reference image when applying AI edit", async () => {
    const user = userEvent.setup()

    render(
      <Routes>
        <Route path="/gallery/:id/edit" element={<BannerEditPage />} />
      </Routes>,
      { route: "/gallery/mock-banner-1/edit" },
    )

    await screen.findByRole("tab", { name: /ai/i })

    await user.click(screen.getByRole("tab", { name: /ai/i }))

    const fileInput = screen.getByLabelText(/референс/i)
    await user.upload(fileInput, new File(["file"], "ref.png", { type: "image/png" }))

    await user.type(screen.getByLabelText(/опишите/i), "Добавь закат на небо")

    await user.click(screen.getByRole("button", { name: /применить/i }))

    await waitFor(() => {
      expect(apiClient.editBanner).toHaveBeenCalled()
    })

    expect(apiClient.editBanner).toHaveBeenCalledWith(
      expect.objectContaining({
        banner_id: "mock-banner-1",
        prompt: "Добавь закат на небо",
        reference_image_base64: "BASE64DATA",
      }),
    )
  })
})
