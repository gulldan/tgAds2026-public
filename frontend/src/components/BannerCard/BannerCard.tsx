import { ArrowUpRight, Download, Edit2 } from "lucide-react"
import { useI18n } from "@/i18n"
import type { BannerSize, BannerStyle } from "@/types"
export interface BannerCardProps {
  title: string
  style: BannerStyle
  color: string
  size?: BannerSize | undefined
  onEdit?: () => void
  onDownload?: () => void
}
/**
 * Banner card component displaying a banner preview with actions
 */
export function BannerCard({
  title,
  style,
  color,
  size = "normal",
  onEdit,
  onDownload,
}: BannerCardProps) {
  const { t } = useI18n()
  const isLarge = size === "large"
  const gridClasses = isLarge ? "md:col-span-2 md:row-span-2" : ""
  const heightClass = isLarge ? "h-80" : "h-48"
  const titleSize = isLarge ? "text-5xl" : "text-3xl"
  return (
    <div
      className={`group relative bg-zinc-900 border border-white/5 transition-all duration-300 hover:-translate-y-1 hover:border-white/20 ${gridClasses}`}
    >
      <div
        className={`relative w-full ${heightClass} ${color} p-8 flex flex-col justify-between overflow-hidden`}
      >
        <div className="absolute inset-0 bg-black/10 group-hover:bg-transparent transition-colors duration-500" />

        <div className="relative z-10 flex justify-between items-start">
          <span className="inline-flex items-center border border-black/10 px-3 py-1 text-[10px] font-bold uppercase tracking-widest text-black/70 bg-white/20 backdrop-blur-md">
            {style}
          </span>
        </div>

        <h3
          className={`relative z-10 font-bold text-white drop-shadow-lg leading-none tracking-tight ${titleSize}`}
        >
          {title}
        </h3>
      </div>

      <div className="flex items-center justify-between p-6 bg-zinc-900">
        <div className="flex gap-6">
          <button
            type="button"
            onClick={onEdit}
            aria-label={t.bannerCard.edit}
            className="flex items-center gap-2 text-xs font-bold uppercase tracking-widest text-zinc-400 hover:text-white transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-offset-2 focus-visible:ring-offset-zinc-900 rounded-sm motion-reduce:transition-none group/btn"
          >
            <Edit2 className="h-3 w-3" aria-hidden="true" />
            <span className="group-hover/btn:underline decoration-blue-600 underline-offset-4">
              {t.bannerCard.edit}
            </span>
          </button>
          <button
            type="button"
            onClick={onDownload}
            aria-label={t.bannerCard.download}
            className="flex items-center gap-2 text-xs font-bold uppercase tracking-widest text-zinc-400 hover:text-white transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-offset-2 focus-visible:ring-offset-zinc-900 rounded-sm motion-reduce:transition-none group/btn"
          >
            <Download className="h-3 w-3" aria-hidden="true" />
            <span className="group-hover/btn:underline decoration-blue-600 underline-offset-4">
              {t.bannerCard.download}
            </span>
          </button>
        </div>

        <ArrowUpRight
          className="h-5 w-5 text-zinc-700 group-hover:text-blue-600 transition-colors motion-reduce:transition-none"
          aria-hidden="true"
        />
      </div>
    </div>
  )
}
