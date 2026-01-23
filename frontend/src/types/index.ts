/**
 * Application page types
 */
export type Page = "generator" | "gallery" | "editor"

/**
 * Supported languages
 */
export type Language = "EN" | "RU"

/**
 * Banner style types
 */
export type BannerStyle = "Смелый" | "Минималистичный"

/**
 * Banner size variants
 */
export type BannerSize = "large" | "normal"

/**
 * Text alignment options
 */
export type TextAlign = "left" | "center" | "right"

/**
 * Background type options
 */
export type BackgroundType = "solid" | "gradient"

/**
 * Pattern type options
 */
export type PatternType = "none" | "dots" | "grid" | "lines"

/**
 * Layer configuration for banner editor
 */
export interface Layer {
  id: string
  text: string
  fontSize: number
  fontFamily: string
  fontWeight: string
  textAlign: TextAlign
  color: string
  opacity: number
  letterSpacing: number
  lineHeight: number
  uppercase: boolean
  shadow: boolean
  visible: boolean
  y: number
  // Text background (box behind text)
  bgEnabled: boolean
  bgColor: string
  bgOpacity: number
  bgPadding: number
  bgRadius: number
}

/**
 * Background configuration for banner editor
 */
export interface Background {
  type: BackgroundType
  color1: string
  color2: string
  angle: number
  pattern: PatternType
  imageUrl?: string
}

/**
 * Editor history state
 */
export interface EditorHistoryState {
  layers: Layer[]
  background: Background
}

/**
 * Color option configuration
 */
export interface ColorOption {
  name: string
  value: string
  hex: string
}

/**
 * Banner data for editing
 */
export interface BannerData {
  title: string
  color: string
  imageUrl?: string
}

/**
 * Display banner for UI components
 */
export interface DisplayBanner {
  id: string
  imageUrl: string
  text: string
  style: string
  language?: string
}
