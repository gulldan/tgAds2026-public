import { ChevronDown, ChevronUp, Download, Edit2, Layers, Trash2 } from "lucide-react"
import { memo, useState } from "react"
import { Link } from "react-router-dom"
import type { BannerStyle } from "@/api/types"
import { useI18n } from "@/i18n"
import { resolveImageUrl } from "@/utils"

export interface GeneratedBannerCardProps {
  id: string
  imageUrl: string
  text: string
  style?: BannerStyle | null | undefined
  prompt?: string
  totalVersions?: number
  onDownload: () => void
  onDelete?: () => void
  isDeleting?: boolean
}

/**
 * Card component for displaying generated banners with image
 * Memoized to prevent unnecessary re-renders
 */
export const GeneratedBannerCard = memo(function GeneratedBannerCard({
  id,
  imageUrl,
  text,
  style,
  prompt,
  totalVersions = 1,
  onDownload,
  onDelete,
  isDeleting = false,
}: GeneratedBannerCardProps) {
  const { t } = useI18n()
  const [showPrompt, setShowPrompt] = useState(false)
  const resolvedImageUrl = resolveImageUrl(imageUrl)
  const styleDisplayName = style ? t.styles[style] || style : t.generator.customStyleName
  const hasMultipleVersions = totalVersions > 1

  return (
    <article className="group relative bg-zinc-900 border border-white/5 rounded-lg overflow-hidden transition-[transform,border-color,box-shadow] duration-300 motion-reduce:transition-none motion-reduce:hover:transform-none hover:-translate-y-1 hover:border-white/20 hover:shadow-xl hover:shadow-black/20">
      <div className="relative w-full aspect-video overflow-hidden">
        <img
          src={resolvedImageUrl}
          alt={text}
          loading="lazy"
          width={1200}
          height={600}
          className="w-full h-full object-cover transition-transform duration-500 motion-reduce:transition-none group-hover:scale-105 motion-reduce:group-hover:scale-100"
        />
        <div
          className="absolute inset-0 bg-gradient-to-t from-black/70 via-black/20 to-transparent"
          aria-hidden="true"
        />

        {/* Style badge - top left */}
        <div className="absolute top-3 left-3">
          <span className="inline-flex items-center px-2.5 py-1 text-[10px] font-bold uppercase tracking-wider text-white bg-black/50 backdrop-blur-sm rounded-md">
            {styleDisplayName}
          </span>
        </div>

        {/* Version count indicator - top right */}
        {hasMultipleVersions && (
          <div
            className="absolute top-3 right-3 flex items-center gap-1 px-2 py-1 bg-black/50 backdrop-blur-sm rounded-md"
            title={t.versionHistory.versionsCount.replace("{count}", String(totalVersions))}
          >
            <Layers className="h-3 w-3 text-white/80" aria-hidden="true" />
            <span className="text-[10px] font-bold tabular-nums text-white/90">
              {totalVersions}
            </span>
          </div>
        )}

        {/* Text overlay - bottom */}
        <div className="absolute bottom-0 left-0 right-0 p-3">
          <p className="text-white font-medium text-sm line-clamp-2 drop-shadow-lg">{text}</p>
        </div>
      </div>

      {/* Action bar - compact icon buttons */}
      <div className="flex items-center justify-between px-3 py-2.5 bg-zinc-900/95">
        <div className="flex items-center gap-1">
          {/* Edit */}
          <Link
            to={`/gallery/${id}/edit`}
            title={t.bannerCard.edit}
            aria-label={t.bannerCard.edit}
            className="p-2 text-zinc-400 hover:text-white hover:bg-white/10 rounded-md transition-colors motion-reduce:transition-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500"
          >
            <Edit2 className="h-4 w-4" aria-hidden="true" />
          </Link>

          {/* Download */}
          <button
            type="button"
            onClick={onDownload}
            title={t.bannerCard.download}
            aria-label={t.bannerCard.download}
            className="p-2 text-zinc-400 hover:text-white hover:bg-white/10 rounded-md transition-colors motion-reduce:transition-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500"
          >
            <Download className="h-4 w-4" aria-hidden="true" />
          </button>

          {/* Delete */}
          {onDelete && (
            <button
              type="button"
              onClick={onDelete}
              disabled={isDeleting}
              title={t.bannerCard.delete}
              aria-label={t.bannerCard.delete}
              className="p-2 text-zinc-400 hover:text-red-400 hover:bg-red-500/10 rounded-md transition-colors motion-reduce:transition-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-red-500 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isDeleting ? (
                <output
                  className="h-4 w-4 border-2 border-current border-t-transparent rounded-full animate-spin block"
                  aria-label={t.common.loading}
                />
              ) : (
                <Trash2 className="h-4 w-4" aria-hidden="true" />
              )}
            </button>
          )}
        </div>

        {/* Prompt toggle */}
        {prompt && (
          <button
            type="button"
            onClick={() => setShowPrompt(!showPrompt)}
            title={t.bannerCard.prompt}
            aria-expanded={showPrompt}
            aria-label={t.bannerCard.prompt}
            className="p-2 text-zinc-400 hover:text-white hover:bg-white/10 rounded-md transition-colors motion-reduce:transition-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500"
          >
            {showPrompt ? (
              <ChevronUp className="h-4 w-4" aria-hidden="true" />
            ) : (
              <ChevronDown className="h-4 w-4" aria-hidden="true" />
            )}
          </button>
        )}
      </div>

      {/* Expandable prompt section */}
      {prompt && showPrompt && (
        <div className="px-3 pb-3 bg-zinc-900/95 border-t border-white/5">
          <p className="text-xs text-zinc-400 leading-relaxed pt-2">{prompt}</p>
        </div>
      )}
    </article>
  )
})
