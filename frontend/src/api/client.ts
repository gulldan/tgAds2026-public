import type {
  ActiveModelResponse,
  ApiBanner,
  ApiResponse,
  ApiStyle,
  BannerVersionsResponse,
  DeleteBannerResponse,
  DeleteBannerScope,
  EditImageRequest,
  EditImageResponse,
  GenerateBannerRequest,
  GenerateBannerResponse,
  GenerateBannerWithTextRequest,
  GenerateBannerWithTextResponse,
  HealthCheckResponse,
  ListBannersParams,
  ListBannersResponse,
  StyleProfile,
  StyleProfileCreate,
  StyleProfileListResponse,
} from "./types"
import { ApiError } from "./types"

const getApiBaseUrl = (): string => {
  const envUrl = (import.meta.env.VITE_API_URL || "").trim()
  if (envUrl) return envUrl
  const envBaseUrl = (import.meta.env.VITE_API_BASE_URL || "").trim()
  if (envBaseUrl) return envBaseUrl
  if (typeof window !== "undefined") {
    const { protocol, hostname } = window.location
    if (hostname) {
      return `${protocol}//${hostname}:8000`
    }
  }
  return "http://localhost:8000"
}

const API_BASE_URL = getApiBaseUrl()

/**
 * Base fetch wrapper with error handling
 */
async function fetchApi<T>(endpoint: string, options: RequestInit = {}): Promise<ApiResponse<T>> {
  const url = `${API_BASE_URL}${endpoint}`
  try {
    const response = await fetch(url, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...options.headers,
      },
    })
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}))
      throw new ApiError(
        errorData.message || `HTTP ${response.status}: ${response.statusText}`,
        response.status,
        errorData,
      )
    }
    return await response.json()
  } catch (error) {
    if (error instanceof ApiError) {
      throw error
    }
    throw new ApiError(error instanceof Error ? error.message : "Network error", 0, error)
  }
}

/**
 * API Client
 */
export const apiClient = {
  /**
   * Health check endpoint
   */
  async healthCheck(): Promise<ApiResponse<HealthCheckResponse>> {
    return fetchApi<HealthCheckResponse>("/api/health")
  },
  /**
   * Get all available styles
   */
  async listStyles(): Promise<ApiResponse<ApiStyle[]>> {
    return fetchApi<ApiStyle[]>("/api/v1/styles")
  },
  /**
   * Get a specific style by ID
   */
  async getStyle(styleId: string): Promise<ApiResponse<ApiStyle>> {
    return fetchApi<ApiStyle>(`/api/v1/styles/${styleId}`)
  },
  /**
   * Generate banners
   */
  async generateBanners(
    request: GenerateBannerRequest,
  ): Promise<ApiResponse<GenerateBannerResponse>> {
    return fetchApi<GenerateBannerResponse>("/api/v1/banners/generate", {
      method: "POST",
      body: JSON.stringify(request),
    })
  },
  /**
   * Generate banners with text placement
   */
  async generateBannersWithText(
    request: GenerateBannerWithTextRequest,
  ): Promise<ApiResponse<GenerateBannerWithTextResponse>> {
    return fetchApi<GenerateBannerWithTextResponse>("/api/v1/banners/generate-with-text", {
      method: "POST",
      body: JSON.stringify(request),
    })
  },
  /**
   * List banners with pagination and filters
   */
  async listBanners(params?: ListBannersParams): Promise<ApiResponse<ListBannersResponse>> {
    const searchParams = new URLSearchParams()
    if (params?.page) searchParams.set("page", params.page.toString())
    if (params?.page_size) searchParams.set("page_size", params.page_size.toString())
    if (params?.style) searchParams.set("style", params.style)
    if (params?.language) searchParams.set("language", params.language)
    const query = searchParams.toString()
    const endpoint = query ? `/api/v1/banners?${query}` : "/api/v1/banners"
    return fetchApi<ListBannersResponse>(endpoint)
  },
  /**
   * Get a specific banner by ID
   */
  async getBanner(bannerId: string): Promise<ApiResponse<ApiBanner>> {
    return fetchApi<ApiBanner>(`/api/v1/banners/${bannerId}`)
  },
  /**
   * Delete a banner by ID with optional scope
   * @param bannerId - Banner ID to delete
   * @param scope - Deletion scope:
   *   - "auto" (default): chain if root, single if not root
   *   - "single": delete only this banner, reparent children
   *   - "descendants": delete this banner and all descendants
   *   - "chain": delete entire version chain
   */
  async deleteBanner(
    bannerId: string,
    scope: DeleteBannerScope = "auto",
  ): Promise<ApiResponse<DeleteBannerResponse>> {
    const endpoint =
      scope === "auto"
        ? `/api/v1/banners/${bannerId}`
        : `/api/v1/banners/${bannerId}?scope=${scope}`
    return fetchApi<DeleteBannerResponse>(endpoint, {
      method: "DELETE",
    })
  },

  /**
   * Get all versions in a banner's version chain
   */
  async getBannerVersions(bannerId: string): Promise<ApiResponse<BannerVersionsResponse>> {
    return fetchApi<BannerVersionsResponse>(`/api/v1/banners/${bannerId}/versions`)
  },

  // Style Profile endpoints

  /**
   * List all style profiles
   */
  async listStyleProfiles(): Promise<ApiResponse<StyleProfileListResponse>> {
    return fetchApi<StyleProfileListResponse>("/api/v1/style-profiles")
  },

  /**
   * Get a specific style profile by key
   */
  async getStyleProfile(key: string): Promise<ApiResponse<StyleProfile>> {
    return fetchApi<StyleProfile>(`/api/v1/style-profiles/${key}`)
  },

  /**
   * Create or update a style profile
   */
  async upsertStyleProfile(profile: StyleProfileCreate): Promise<ApiResponse<StyleProfile>> {
    return fetchApi<StyleProfile>("/api/v1/style-profiles", {
      method: "PUT",
      body: JSON.stringify(profile),
    })
  },

  /**
   * Delete a custom style profile
   */
  async deleteStyleProfile(key: string): Promise<ApiResponse<Record<string, unknown>>> {
    return fetchApi<Record<string, unknown>>(`/api/v1/style-profiles/${key}`, {
      method: "DELETE",
    })
  },

  /**
   * Reset a style profile to default values
   */
  async resetStyleProfile(key: string): Promise<ApiResponse<StyleProfile>> {
    return fetchApi<StyleProfile>(`/api/v1/style-profiles/${key}/reset`, {
      method: "POST",
    })
  },

  // Image Editing endpoints

  /**
   * Edit a banner image using AI with a text prompt
   */
  async editBanner(request: EditImageRequest): Promise<ApiResponse<EditImageResponse>> {
    return fetchApi<EditImageResponse>("/api/v1/banners/edit", {
      method: "POST",
      body: JSON.stringify(request),
    })
  },

  // Model management endpoints

  /**
   * Unload all models and free GPU memory
   */
  async unloadModels(): Promise<ApiResponse<Record<string, unknown>>> {
    return fetchApi<Record<string, unknown>>("/api/v1/models/unload", {
      method: "POST",
    })
  },

  /**
   * Switch to a specific model
   */
  async switchModel(
    modelName: "klein" | "qwen_edit",
  ): Promise<ApiResponse<Record<string, unknown>>> {
    return fetchApi<Record<string, unknown>>(`/api/v1/models/switch/${modelName}`, {
      method: "POST",
    })
  },

  /**
   * Get the currently active model
   */
  async getActiveModel(): Promise<ApiResponse<ActiveModelResponse>> {
    return fetchApi<ActiveModelResponse>("/api/v1/models/active")
  },
}
