import userEvent from "@testing-library/user-event"
import { beforeEach, describe, expect, it, vi } from "vitest"
import { render, screen, waitFor } from "@/test/test-utils"
import { SettingsPage } from "./SettingsPage"

// Mock the API hooks
vi.mock("@/api/hooks", () => ({
  useStyleProfiles: vi.fn(),
}))

import { useStyleProfiles } from "@/api/hooks"

const mockProfiles = [
  {
    key: "zen_air",
    name: "Zen Air",
    energy: "very calm, quiet confidence",
    art_direction: "Ultra-minimal design",
    camera: "50mm look",
    lighting: "Soft window light",
    grade: "Clean filmic grade",
    texture: "Almost textureless",
    composition: "One hero element",
    graphics: "Subtle geometric accents",
    updated_at: "2026-01-18T00:00:00Z",
    is_default: true,
  },
  {
    key: "neon_noir",
    name: "Neon Noir",
    energy: "bold, moody, high drama",
    art_direction: "Night thriller vibe",
    camera: "40mm anamorphic feel",
    lighting: "Strong neon rim light",
    grade: "Teal/magenta grade",
    texture: "Noticeable film grain",
    composition: "Dynamic framing",
    graphics: "Minimal",
    updated_at: "2026-01-18T00:00:00Z",
    is_default: true,
  },
]

describe("SettingsPage", () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it("renders loading state", () => {
    vi.mocked(useStyleProfiles).mockReturnValue({
      profiles: [],
      isLoading: true,
      error: null,
      refetch: vi.fn(),
      createProfile: vi.fn(),
      updateProfile: vi.fn(),
      deleteProfile: vi.fn(),
      resetProfile: vi.fn(),
      isUpdating: false,
    })

    render(<SettingsPage />)

    expect(screen.getByText(/загрузка/i)).toBeInTheDocument()
  })

  it("renders error state", () => {
    vi.mocked(useStyleProfiles).mockReturnValue({
      profiles: [],
      isLoading: false,
      error: { message: "Network error", name: "ApiError", status: 500 } as never,
      refetch: vi.fn(),
      createProfile: vi.fn(),
      updateProfile: vi.fn(),
      deleteProfile: vi.fn(),
      resetProfile: vi.fn(),
      isUpdating: false,
    })

    render(<SettingsPage />)

    expect(screen.getByText(/Network error/i)).toBeInTheDocument()
  })

  it("renders profile list", () => {
    vi.mocked(useStyleProfiles).mockReturnValue({
      profiles: mockProfiles,
      isLoading: false,
      error: null,
      refetch: vi.fn(),
      createProfile: vi.fn(),
      updateProfile: vi.fn(),
      deleteProfile: vi.fn(),
      resetProfile: vi.fn(),
      isUpdating: false,
    })

    render(<SettingsPage />)

    expect(screen.getByText("Zen Air")).toBeInTheDocument()
    expect(screen.getByText("Neon Noir")).toBeInTheDocument()
  })

  it("shows profile details when selected", async () => {
    vi.mocked(useStyleProfiles).mockReturnValue({
      profiles: mockProfiles,
      isLoading: false,
      error: null,
      refetch: vi.fn(),
      createProfile: vi.fn(),
      updateProfile: vi.fn(),
      deleteProfile: vi.fn(),
      resetProfile: vi.fn(),
      isUpdating: false,
    })

    const user = userEvent.setup()

    render(<SettingsPage />)

    // Click on first profile
    await user.click(screen.getByRole("option", { name: /zen air/i }))

    // Should show form fields
    await waitFor(() => {
      expect(screen.getByLabelText(/название/i)).toBeInTheDocument()
    })
  })

  it("calls updateProfile on save", async () => {
    const updateProfile = vi.fn().mockResolvedValue(mockProfiles[0])

    vi.mocked(useStyleProfiles).mockReturnValue({
      profiles: mockProfiles,
      isLoading: false,
      error: null,
      refetch: vi.fn(),
      createProfile: vi.fn(),
      updateProfile,
      deleteProfile: vi.fn(),
      resetProfile: vi.fn(),
      isUpdating: false,
    })

    const user = userEvent.setup()

    render(<SettingsPage />)

    // Select profile
    await user.click(screen.getByRole("option", { name: /zen air/i }))

    // Modify a field
    const nameInput = screen.getByLabelText(/название/i)
    await user.clear(nameInput)
    await user.type(nameInput, "Modified Name")

    // Save
    await user.click(screen.getByRole("button", { name: /сохранить/i }))

    expect(updateProfile).toHaveBeenCalled()
  })

  it("shows reset button for default profiles", async () => {
    vi.mocked(useStyleProfiles).mockReturnValue({
      profiles: mockProfiles,
      isLoading: false,
      error: null,
      refetch: vi.fn(),
      createProfile: vi.fn(),
      updateProfile: vi.fn(),
      deleteProfile: vi.fn(),
      resetProfile: vi.fn(),
      isUpdating: false,
    })

    const user = userEvent.setup()

    render(<SettingsPage />)

    await user.click(screen.getByRole("option", { name: /zen air/i }))

    await waitFor(() => {
      expect(screen.getByRole("button", { name: /сбросить/i })).toBeInTheDocument()
    })
  })
})
