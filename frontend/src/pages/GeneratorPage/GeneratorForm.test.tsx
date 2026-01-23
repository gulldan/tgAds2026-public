import userEvent from "@testing-library/user-event"
import { beforeAll, beforeEach, describe, expect, it, vi } from "vitest"
import { useGenerateBanners, useGenerateBannersWithText, useStyleProfiles } from "@/api/hooks"
import { render, screen, waitFor } from "@/test/test-utils"
import { GeneratorForm } from "./GeneratorForm"

vi.mock("@/api/hooks", () => ({
  useGenerateBanners: vi.fn(),
  useGenerateBannersWithText: vi.fn(),
  useStyleProfiles: vi.fn(),
}))

const mockGenerateBanners = vi.fn()
const mockGenerateBannersWithText = vi.fn()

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

const setupMocks = () => {
  vi.mocked(useStyleProfiles).mockReturnValue({
    profiles: [
      {
        key: "minimalist",
        name: "Минималистичный",
        energy: "calm",
        art_direction: "",
        camera: "",
        lighting: "",
        grade: "",
        texture: "",
        composition: "",
        graphics: "",
        updated_at: "2024-01-01T00:00:00Z",
        is_default: true,
      },
    ],
    isLoading: false,
    error: null,
    refetch: vi.fn(),
    createProfile: vi.fn(),
    updateProfile: vi.fn(),
    deleteProfile: vi.fn(),
    resetProfile: vi.fn(),
    isUpdating: false,
  })
  vi.mocked(useGenerateBanners).mockReturnValue({
    generateBanners: mockGenerateBanners,
    data: null,
    isLoading: false,
    error: null,
    progress: 0,
    reset: vi.fn(),
  })
  vi.mocked(useGenerateBannersWithText).mockReturnValue({
    generateBannersWithText: mockGenerateBannersWithText,
    data: null,
    isLoading: false,
    error: null,
    progress: 0,
    reset: vi.fn(),
  })
}

describe("GeneratorForm", () => {
  beforeEach(() => {
    mockGenerateBanners.mockReset()
    mockGenerateBannersWithText.mockReset()
    mockGenerateBanners.mockResolvedValue(null)
    mockGenerateBannersWithText.mockResolvedValue(null)
  })

  it("passes reference image when generating with text", async () => {
    setupMocks()
    const user = userEvent.setup()

    render(<GeneratorForm />)

    await user.type(screen.getByPlaceholderText(/опишите/i), "Описание баннера для теста")
    await user.type(screen.getByPlaceholderText(/введите текст/i), "Текст на баннере")

    const fileInput = screen.getByLabelText(/референс/i)
    await user.upload(fileInput, new File(["file"], "ref.png", { type: "image/png" }))

    await user.click(screen.getByRole("button", { name: /сгенерировать/i }))

    await waitFor(() => {
      expect(mockGenerateBannersWithText).toHaveBeenCalled()
    })

    expect(mockGenerateBannersWithText).toHaveBeenCalledWith(
      expect.objectContaining({
        prompt: "Описание баннера для теста",
        text: "Текст на баннере",
        reference_image_base64: "BASE64DATA",
      }),
    )
    expect(mockGenerateBanners).not.toHaveBeenCalled()
  })

  it("passes reference image when generating without text", async () => {
    setupMocks()
    const user = userEvent.setup()

    render(<GeneratorForm />)

    await user.type(screen.getByPlaceholderText(/опишите/i), "Описание баннера для теста")

    const fileInput = screen.getByLabelText(/референс/i)
    await user.upload(fileInput, new File(["file"], "ref.png", { type: "image/png" }))

    await user.click(screen.getByRole("button", { name: /сгенерировать/i }))

    await waitFor(() => {
      expect(mockGenerateBanners).toHaveBeenCalled()
    })

    expect(mockGenerateBanners).toHaveBeenCalledWith(
      expect.objectContaining({
        prompt: "Описание баннера для теста",
        reference_image_base64: "BASE64DATA",
      }),
    )
    expect(mockGenerateBannersWithText).not.toHaveBeenCalled()
  })
})
