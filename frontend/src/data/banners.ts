import type { BannerSize, BannerStyle } from "@/types"
export interface BannerExample {
  title: string
  style: BannerStyle
  color: string
  size?: BannerSize
}

/**
 * Example banners for the gallery
 */
export const BANNER_EXAMPLES: readonly BannerExample[] = [
  {
    title: "Organic skincare launch",
    style: "Смелый",
    color: "bg-orange-600",
    size: "large",
  },
  {
    title: "Tech conference 2025",
    style: "Минималистичный",
    color: "bg-blue-600",
  },
  {
    title: "Summer Sale",
    style: "Смелый",
    color: "bg-emerald-600",
  },
  {
    title: "Modern Architecture",
    style: "Минималистичный",
    color: "bg-zinc-700",
  },
  {
    title: "Digital Course",
    style: "Смелый",
    color: "bg-indigo-600",
  },
  {
    title: "Design Studio",
    style: "Минималистичный",
    color: "bg-purple-600",
    size: "large",
  },
  {
    title: "New Collection",
    style: "Смелый",
    color: "bg-rose-600",
  },
] as const
