/**
 * Auto-generated types from OpenAPI specification
 * DO NOT EDIT MANUALLY
 */

export type BannerStyle =
  | "minimalist"
  | "bold"
  | "elegant"
  | "modern"
  | "vibrant"
  | "corporate"
  | "promo"
  | "retro"
  | "tech"
  | "flat"
export type BannerLanguage = "ru" | "en" | "es"
export type TextAlignment = "left" | "center" | "right"
export type TextVerticalAlignment = "top" | "middle" | "bottom"
export type HealthStatus = "healthy" | "degraded" | "unhealthy"
export interface ApiResponse<T> {
  data: T
  message?: string | null
  timestamp: string
}
export interface HealthCheckResponse {
  status: HealthStatus
  version: string
  timestamp: string
}
export interface ApiStyle {
  id: string
  name: BannerStyle
  display_name: string
  description: string
  preview_url?: string | null
}
export interface GenerateBannerRequest {
  prompt: string
  style?: BannerStyle | null | undefined
  language?: BannerLanguage
  variants_count: number
  width?: number | null
  height?: number | null
  reference_image_base64?: string | null
}
export interface GeneratedBanner {
  id: string
  image_url: string
  text: string
  style?: BannerStyle | null | undefined
  language: BannerLanguage
}
export interface GenerateBannerResponse {
  banners: GeneratedBanner[]
  total_generated: number
  generation_time: number
}
export interface ApiBanner {
  id: string
  image_url: string
  text: string
  style?: BannerStyle | null | undefined
  language: BannerLanguage
  prompt: string
  created_at: string
  // Versioning fields
  parent_id?: string | null
  root_id?: string | null
  version_number: number
  edit_prompt?: string | null
  total_versions: number // Total versions in the chain
}
export interface ListBannersResponse {
  banners: ApiBanner[]
  total: number
  page: number
  page_size: number
}
export interface ListBannersParams {
  page?: number
  page_size?: number
  style?: string | null
  language?: string | null
}
export interface ValidationError {
  loc: (string | number)[]
  msg: string
  type: string
}
export interface HTTPValidationError {
  detail?: ValidationError[]
}
export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
    public data?: unknown,
  ) {
    super(message)
    this.name = "ApiError"
  }
}

// Text placement types

export interface TextStyleRequest {
  font_family?: string
  font_size?: number
  font_weight?: number
  color?: [number, number, number, number]
  stroke_color?: [number, number, number, number] | null
  stroke_width?: number
  shadow_offset?: [number, number]
  shadow_blur?: number
  shadow_color?: [number, number, number, number]
  line_height?: number
  alignment?: TextAlignment
  vertical_alignment?: TextVerticalAlignment
  max_lines?: number
}

export interface SafeAreaRequest {
  left?: number
  right?: number
  top?: number
  bottom?: number
}

export interface GenerateBannerWithTextRequest {
  prompt: string
  text: string
  style?: BannerStyle | null | undefined
  language?: BannerLanguage
  variants_count?: number
  width?: number | null
  height?: number | null
  reference_image_base64?: string | null
  text_style?: TextStyleRequest | null
  safe_area?: SafeAreaRequest | null
  use_segmentation?: boolean
}

export interface RectResponse {
  x: number
  y: number
  width: number
  height: number
}

export interface TextPlacementScores {
  total_score: number
  overlap_penalty: number
  saliency_penalty: number
  busyness_penalty: number
  edge_penalty: number
  position_name: string
}

export interface TextPlacementInfo {
  rect: RectResponse
  lines: string[]
  scores: TextPlacementScores
}

export interface TimingInfo {
  decode_resize_ms: number
  saliency_ms: number
  segmentation_ms: number
  scoring_ms: number
  render_ms: number
  total_ms: number
}

export interface GeneratedBannerWithText {
  id: string
  image_url: string
  text: string
  style?: BannerStyle | null | undefined
  language: BannerLanguage
  placement: TextPlacementInfo
}

export interface GenerateBannerWithTextResponse {
  banners: GeneratedBannerWithText[]
  total_generated: number
  generation_time: number
  timing?: TimingInfo | null
}

// Style Profile types

export interface StyleProfile {
  key: string
  name: string
  energy: string
  art_direction: string
  camera: string
  lighting: string
  grade: string
  texture: string
  composition: string
  graphics: string
  updated_at: string
  is_default: boolean
}

export interface StyleProfileCreate {
  key: string
  name: string
  energy: string
  art_direction: string
  camera: string
  lighting: string
  grade: string
  texture: string
  composition: string
  graphics: string
}

export interface StyleProfileListResponse {
  profiles: StyleProfile[]
  total: number
}

// Image Editing types

export type EditModel = "klein" | "qwen_edit"

export interface EditImageRequest {
  banner_id: string
  prompt: string
  model?: EditModel
  reference_image_base64?: string | null
}

export interface EditImageResponse {
  id: string
  image_url: string
  original_id: string
  prompt: string
  model: string
  edit_time: number
  // Versioning fields
  version_number: number
  root_id: string
  parent_id: string
}

// Banner Versioning types

export interface BannerVersion {
  id: string
  image_url: string
  version_number: number
  edit_prompt?: string | null
  parent_id?: string | null
  created_at: string
  is_current: boolean
}

export interface BannerVersionsResponse {
  root_id: string
  current_id: string
  total_versions: number
  versions: BannerVersion[]
}

export interface ActiveModelResponse {
  active_model: string
}

// Delete Banner types

export type DeleteBannerScope = "auto" | "single" | "descendants" | "chain"

export interface DeleteBannerResponse {
  deleted: boolean
  id: string
  scope: DeleteBannerScope
  deleted_count: number
  deleted_ids: string[]
  reparented_ids: string[]
  storage_failed: Array<{ id: string; image_key: string }>
}
