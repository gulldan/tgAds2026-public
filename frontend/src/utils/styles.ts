import { COLOR_MAP } from "@/constants"
import type { Background, PatternType } from "@/types"

/**
 * Get background style object from background configuration
 */
export function getBackgroundStyle(background: Background): React.CSSProperties {
  const c1 = COLOR_MAP[background.color1] || background.color1
  const c2 = COLOR_MAP[background.color2] || background.color2

  if (background.type === "gradient") {
    return {
      background: `linear-gradient(${background.angle}deg, ${c1}, ${c2})`,
    }
  }
  // Default: solid
  return {
    backgroundColor: c1,
  }
}

/**
 * Get pattern style object from pattern type
 */
export function getPatternStyle(pattern: PatternType): React.CSSProperties {
  switch (pattern) {
    case "dots":
      return {
        backgroundImage: "radial-gradient(circle, rgba(255,255,255,0.1) 1px, transparent 1px)",
        backgroundSize: "20px 20px",
      }
    case "grid":
      return {
        backgroundImage:
          "linear-gradient(rgba(255,255,255,0.05) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.05) 1px, transparent 1px)",
        backgroundSize: "20px 20px",
      }
    case "lines":
      return {
        backgroundImage:
          "repeating-linear-gradient(45deg, transparent, transparent 10px, rgba(255,255,255,0.05) 10px, rgba(255,255,255,0.05) 20px)",
      }
    default:
      return {}
  }
}

/**
 * Combine multiple className strings
 */
export function cn(...classes: (string | boolean | undefined)[]): string {
  return classes.filter(Boolean).join(" ")
}
