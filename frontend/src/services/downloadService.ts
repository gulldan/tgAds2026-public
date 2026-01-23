/**
 * Service for downloading banner images
 */

/**
 * Downloads a single banner image
 */
export async function downloadBanner(imageUrl: string, fileName: string): Promise<void> {
  try {
    const response = await fetch(imageUrl)
    if (!response.ok) {
      throw new Error(`Failed to fetch image: ${response.status}`)
    }
    const blob = await response.blob()
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement("a")
    link.href = url
    link.download = fileName
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
  } catch (error) {
    console.error("Failed to download banner:", error)
    throw new Error("Failed to download banner")
  }
}

/**
 * Generates a unique filename for a banner
 */
export function generateFileName(prefix: string, format: "png" | "jpg" = "png"): string {
  const timestamp = Date.now()
  const uniqueSuffix =
    typeof crypto !== "undefined" && "randomUUID" in crypto
      ? crypto.randomUUID().slice(0, 8)
      : Math.random().toString(36).slice(2, 10)
  return `${prefix}_${timestamp}_${uniqueSuffix}.${format}`
}

/**
 * Helper to delay execution
 */
function delay(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms))
}

/**
 * Downloads all banners with progress tracking
 */
export async function downloadAllBanners(
  banners: Array<{ imageUrl: string; id: string }>,
  onProgress?: (current: number, total: number) => void,
): Promise<void> {
  const total = banners.length
  for (const [index, banner] of banners.entries()) {
    const fileName = generateFileName(`banner_${banner.id}`)
    await downloadBanner(banner.imageUrl, fileName)
    onProgress?.(index + 1, total)
    if (index < total - 1) {
      await delay(500)
    }
  }
}
