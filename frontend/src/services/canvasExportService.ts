/**
 * Service for exporting canvas/banner as image
 */
import type { Background, Layer } from "@/types"
import { resolveImageUrl } from "@/utils"

const CANVAS_WIDTH = 1200
const CANVAS_HEIGHT = 600

interface ExportOptions {
  format?: "png" | "jpeg"
  quality?: number
  filename?: string
}

/**
 * Resolves Tailwind color classes to hex colors
 */
function resolveColor(colorClass: string): string {
  const colorMap: Record<string, string> = {
    "zinc-900": "#18181b",
    "zinc-800": "#27272a",
    "zinc-700": "#3f3f46",
    "orange-600": "#ea580c",
    "purple-600": "#9333ea",
    "blue-600": "#2563eb",
    "emerald-600": "#059669",
    "indigo-600": "#4f46e5",
    "red-600": "#dc2626",
    "rose-600": "#e11d48",
    "yellow-600": "#ca8a04",
    "green-600": "#16a34a",
    "cyan-600": "#0891b2",
    "pink-600": "#db2777",
    "violet-600": "#7c3aed",
    "fuchsia-600": "#c026d3",
    "lime-600": "#65a30d",
    "amber-600": "#d97706",
    "teal-600": "#0d9488",
    "sky-600": "#0284c7",
  }
  return colorMap[colorClass] ?? `#${colorClass}`
}

/**
 * Draws the background on canvas
 */
async function drawBackground(
  ctx: CanvasRenderingContext2D,
  background: Background,
): Promise<void> {
  const { type, color1, color2, angle = 45, imageUrl } = background

  // Draw base color/gradient first (as fallback if no image)
  if (type === "gradient") {
    const angleRad = (angle * Math.PI) / 180
    const x1 = CANVAS_WIDTH / 2 - Math.cos(angleRad) * CANVAS_WIDTH
    const y1 = CANVAS_HEIGHT / 2 - Math.sin(angleRad) * CANVAS_HEIGHT
    const x2 = CANVAS_WIDTH / 2 + Math.cos(angleRad) * CANVAS_WIDTH
    const y2 = CANVAS_HEIGHT / 2 + Math.sin(angleRad) * CANVAS_HEIGHT

    const gradient = ctx.createLinearGradient(x1, y1, x2, y2)
    gradient.addColorStop(0, resolveColor(color1))
    gradient.addColorStop(1, resolveColor(color2))
    ctx.fillStyle = gradient
    ctx.fillRect(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT)
  } else {
    // Solid color (default)
    ctx.fillStyle = resolveColor(color1)
    ctx.fillRect(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT)
  }

  // Draw image on top if present
  if (imageUrl) {
    const resolvedUrl = resolveImageUrl(imageUrl)
    try {
      const img = await loadImage(resolvedUrl)
      ctx.drawImage(img, 0, 0, CANVAS_WIDTH, CANVAS_HEIGHT)
    } catch (error) {
      console.warn("Failed to load background image:", error)
    }
  }
}

/**
 * Loads an image and returns a promise
 */
function loadImage(src: string): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const img = new Image()
    img.crossOrigin = "anonymous"
    img.onload = () => resolve(img)
    img.onerror = () => reject(new Error(`Failed to load image: ${src}`))
    img.src = src
  })
}

/**
 * Draws text layers on canvas
 */
function drawLayers(ctx: CanvasRenderingContext2D, layers: Layer[]): void {
  for (const layer of layers) {
    if (!layer.visible) continue

    const yPos = (layer.y / 100) * CANVAS_HEIGHT

    ctx.save()

    // Set font
    const fontWeight = layer.fontWeight
    const fontSize = layer.fontSize
    const fontFamily = layer.fontFamily
    ctx.font = `${fontWeight} ${fontSize}px ${fontFamily}`

    const text = layer.uppercase ? layer.text.toUpperCase() : layer.text

    // Text alignment and positioning
    let xPos: number
    if (layer.textAlign === "left") {
      ctx.textAlign = "left"
      xPos = 48 // Padding
    } else if (layer.textAlign === "right") {
      ctx.textAlign = "right"
      xPos = CANVAS_WIDTH - 48
    } else {
      ctx.textAlign = "center"
      xPos = CANVAS_WIDTH / 2
    }

    // Draw text background if enabled
    if (layer.bgEnabled) {
      const metrics = ctx.measureText(text)
      const textWidth = metrics.width
      const textHeight = fontSize * 1.2 // Approximate line height

      let bgX: number
      if (layer.textAlign === "left") {
        bgX = xPos - layer.bgPadding
      } else if (layer.textAlign === "right") {
        bgX = xPos - textWidth - layer.bgPadding
      } else {
        bgX = xPos - textWidth / 2 - layer.bgPadding
      }
      const bgY = yPos - textHeight / 2 - layer.bgPadding
      const bgWidth = textWidth + layer.bgPadding * 2
      const bgHeight = textHeight + layer.bgPadding * 2

      ctx.globalAlpha = layer.bgOpacity / 100
      ctx.fillStyle = layer.bgColor
      if (layer.bgRadius > 0) {
        ctx.beginPath()
        ctx.roundRect(bgX, bgY, bgWidth, bgHeight, layer.bgRadius)
        ctx.fill()
      } else {
        ctx.fillRect(bgX, bgY, bgWidth, bgHeight)
      }
    }

    // Reset alpha for text
    ctx.globalAlpha = layer.opacity / 100
    ctx.fillStyle = layer.color
    ctx.textBaseline = "middle"

    // Shadow
    if (layer.shadow) {
      ctx.shadowColor = "rgba(0, 0, 0, 0.5)"
      ctx.shadowBlur = 12
      ctx.shadowOffsetX = 0
      ctx.shadowOffsetY = 4
    }

    // Draw text
    ctx.fillText(text, xPos, yPos)

    ctx.restore()
  }
}

/**
 * Exports canvas content as image blob
 */
export async function exportCanvasToBlob(
  layers: Layer[],
  background: Background,
  options: ExportOptions = {},
): Promise<Blob> {
  const { format = "png", quality = 0.92 } = options

  const canvas = document.createElement("canvas")
  canvas.width = CANVAS_WIDTH
  canvas.height = CANVAS_HEIGHT

  const ctx = canvas.getContext("2d")
  if (!ctx) {
    throw new Error("Failed to get canvas context")
  }

  // Draw background
  await drawBackground(ctx, background)

  // Draw layers
  drawLayers(ctx, layers)

  // Convert to blob
  return new Promise((resolve, reject) => {
    canvas.toBlob(
      (blob) => {
        if (blob) {
          resolve(blob)
        } else {
          reject(new Error("Failed to create blob"))
        }
      },
      `image/${format}`,
      quality,
    )
  })
}

/**
 * Exports canvas content and triggers download
 */
export async function exportAndDownload(
  layers: Layer[],
  background: Background,
  options: ExportOptions = {},
): Promise<void> {
  const { format = "png", filename } = options

  const blob = await exportCanvasToBlob(layers, background, options)

  const url = URL.createObjectURL(blob)
  const link = document.createElement("a")
  link.href = url

  const defaultFilename = `banner_${Date.now()}.${format}`
  link.download = filename ?? defaultFilename

  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)

  URL.revokeObjectURL(url)
}

/**
 * Exports canvas content as data URL
 */
export async function exportCanvasToDataURL(
  layers: Layer[],
  background: Background,
  options: ExportOptions = {},
): Promise<string> {
  const { format = "png", quality = 0.92 } = options

  const canvas = document.createElement("canvas")
  canvas.width = CANVAS_WIDTH
  canvas.height = CANVAS_HEIGHT

  const ctx = canvas.getContext("2d")
  if (!ctx) {
    throw new Error("Failed to get canvas context")
  }

  await drawBackground(ctx, background)
  drawLayers(ctx, layers)

  return canvas.toDataURL(`image/${format}`, quality)
}
