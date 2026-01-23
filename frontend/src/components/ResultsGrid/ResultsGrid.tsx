import { Download, Trash2 } from "lucide-react"
import type { GeneratedBanner } from "@/api/types"
import { GeneratedBannerCard } from "@/components/GeneratedBannerCard"
import { Button } from "@/components/ui"
import { resolveImageUrl } from "@/utils"

export interface ResultsGridProps {
  banners: GeneratedBanner[]
  onDownloadSingle: (banner: GeneratedBanner) => void
  onDownloadAll: () => void
  onClear: () => void
  isDownloading?: boolean
}

/**
 * Grid component for displaying generated banner results
 */
export function ResultsGrid({
  banners,
  onDownloadSingle,
  onDownloadAll,
  onClear,
  isDownloading = false,
}: ResultsGridProps) {
  if (banners.length === 0) {
    return null
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between border-b border-white/10 pb-4">
        <div>
          <h3 className="text-lg font-bold text-white">Результаты</h3>
          <p className="text-sm text-zinc-400 mt-1">
            {banners.length}{" "}
            {banners.length === 1 ? "баннер" : banners.length < 5 ? "баннера" : "баннеров"}
          </p>
        </div>
        <div className="flex gap-3">
          <Button
            variant="secondary"
            size="sm"
            onClick={onDownloadAll}
            disabled={isDownloading}
            icon={Download}
          >
            {isDownloading ? "Скачивание..." : "Скачать все"}
          </Button>
          <Button variant="ghost" size="sm" onClick={onClear} icon={Trash2}>
            Очистить
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
        {banners.map((banner) => (
          <GeneratedBannerCard
            key={banner.id}
            id={banner.id}
            imageUrl={resolveImageUrl(banner.image_url)}
            text={banner.text}
            style={banner.style}
            onDownload={() => onDownloadSingle(banner)}
          />
        ))}
      </div>
    </div>
  )
}
