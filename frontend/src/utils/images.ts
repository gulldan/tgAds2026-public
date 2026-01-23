const INTERNAL_IMAGE_HOSTS = new Set(["rustfs", "minio", "localhost", "127.0.0.1", "0.0.0.0"])

const getImageBaseUrl = (): string => {
  const value = import.meta.env.VITE_IMAGE_BASE_URL
  return typeof value === "string" ? value.trim() : ""
}

const getBrowserHostname = (): string => {
  if (typeof window === "undefined") {
    return "localhost"
  }
  return window.location.hostname || "localhost"
}

export const resolveImageUrl = (imageUrl: string): string => {
  if (!imageUrl) return imageUrl

  const imageBaseUrl = getImageBaseUrl()

  try {
    const parsed = new URL(imageUrl)
    if (INTERNAL_IMAGE_HOSTS.has(parsed.hostname)) {
      if (imageBaseUrl) {
        return new URL(`${parsed.pathname}${parsed.search}${parsed.hash}`, imageBaseUrl).toString()
      }
      const fallbackHost = getBrowserHostname()
      const fallbackBase = `${parsed.protocol}//${fallbackHost}${parsed.port ? `:${parsed.port}` : ""}`
      return `${fallbackBase}${parsed.pathname}${parsed.search}${parsed.hash}`
    }
    return parsed.toString()
  } catch {
    if (imageBaseUrl) {
      try {
        return new URL(imageUrl, imageBaseUrl).toString()
      } catch {
        return imageUrl
      }
    }
    return imageUrl
  }
}
