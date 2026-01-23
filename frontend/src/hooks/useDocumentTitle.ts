import { useEffect } from "react"

/**
 * Custom hook to set the document title
 * Restores default title on unmount
 */
export function useDocumentTitle(title: string) {
  useEffect(() => {
    const previousTitle = document.title
    document.title = title ? `${title} | BannerGen` : "BannerGen"

    return () => {
      document.title = previousTitle
    }
  }, [title])
}
