/**
 * Available font families
 */
export const FONTS = ["Inter", "Roboto", "Playfair Display", "Montserrat", "Space Grotesk"] as const

/**
 * Available font weights
 */
export const FONT_WEIGHTS = ["300", "400", "500", "700", "900"] as const

/**
 * Available background patterns
 */
export const PATTERNS = ["none", "dots", "grid", "lines"] as const

/**
 * Font size constraints
 */
export const FONT_SIZE = {
  MIN: 12,
  MAX: 200,
  DEFAULT: 64,
} as const

/**
 * Letter spacing constraints
 */
export const LETTER_SPACING = {
  MIN: -0.1,
  MAX: 0.5,
  STEP: 0.01,
  DEFAULT: 0,
} as const

/**
 * Line height constraints
 */
export const LINE_HEIGHT = {
  MIN: 0.8,
  MAX: 2.5,
  STEP: 0.1,
  DEFAULT: 1.2,
} as const

/**
 * Gradient angle constraints
 */
export const GRADIENT_ANGLE = {
  MIN: 0,
  MAX: 360,
  DEFAULT: 45,
} as const

/**
 * History stack size limit
 */
export const HISTORY_LIMIT = 20
