import {
  AlertCircle,
  ChevronLeft,
  ChevronRight,
  ChevronsLeft,
  ChevronsRight,
  ImagePlus,
} from "lucide-react"
import { useCallback, useMemo, useState } from "react"
import { Link } from "react-router-dom"
import { apiClient } from "@/api/client"
import { useBanners } from "@/api/hooks"
import type { ApiBanner } from "@/api/types"
import { GeneratedBannerCard } from "@/components/GeneratedBannerCard"
import { BannerGridSkeleton, Button } from "@/components/ui"
import { useNotify } from "@/context/NotificationContext"
import { useDocumentTitle } from "@/hooks"
import { useDownload } from "@/hooks/useDownload"
import { useI18n } from "@/i18n"
import { generateFileName } from "@/services/downloadService"
import { resolveImageUrl } from "@/utils"

const ITEMS_PER_PAGE = 18

/**
 * Gallery page displaying banners from API
 */
export function GalleryPage() {
  const { t } = useI18n()
  useDocumentTitle(t.nav.gallery)
  const { banners, total, page, isLoading, error, refetch, setPage } = useBanners({
    page_size: ITEMS_PER_PAGE,
  })
  const { downloadSingleBanner } = useDownload()
  const notify = useNotify()
  const [deletingId, setDeletingId] = useState<string | null>(null)

  const totalPages = Math.ceil(total / ITEMS_PER_PAGE)

  const goToPage = useCallback(
    (newPage: number) => {
      const clampedPage = Math.max(1, Math.min(newPage, totalPages))
      setPage(clampedPage)
      window.scrollTo({ top: 0, behavior: "smooth" })
    },
    [totalPages, setPage],
  )

  const pageNumbers = useMemo(() => {
    const pages: (number | "ellipsis")[] = []
    const showEllipsisThreshold = 7

    if (totalPages <= showEllipsisThreshold) {
      for (let i = 1; i <= totalPages; i++) pages.push(i)
    } else {
      pages.push(1)

      if (page > 3) pages.push("ellipsis")

      const start = Math.max(2, page - 1)
      const end = Math.min(totalPages - 1, page + 1)

      for (let i = start; i <= end; i++) pages.push(i)

      if (page < totalPages - 2) pages.push("ellipsis")

      pages.push(totalPages)
    }

    return pages
  }, [page, totalPages])

  const startItem = (page - 1) * ITEMS_PER_PAGE + 1
  const endItem = Math.min(page * ITEMS_PER_PAGE, total)

  const handleDownload = useCallback(
    async (banner: ApiBanner) => {
      const fileName = generateFileName(`banner_${banner.id}`)
      await downloadSingleBanner(resolveImageUrl(banner.image_url), fileName)
    },
    [downloadSingleBanner],
  )

  const handleDelete = useCallback(
    async (banner: ApiBanner) => {
      if (!window.confirm(t.bannerCard.deleteConfirm)) return

      setDeletingId(banner.id)
      try {
        await apiClient.deleteBanner(banner.id)
        notify.success(t.bannerCard.deleteSuccess)
        await refetch()
      } catch (err) {
        notify.error(t.gallery.errorTitle, err instanceof Error ? err.message : "Delete failed")
      } finally {
        setDeletingId(null)
      }
    },
    [t.bannerCard.deleteConfirm, t.bannerCard.deleteSuccess, t.gallery.errorTitle, notify, refetch],
  )

  const hasApiBanners = banners.length > 0

  return (
    <div className="min-h-screen bg-black pt-20">
      <main className="mx-auto max-w-[1400px] px-6 py-12 lg:px-12 lg:py-24">
        <h1 className="text-6xl font-black tracking-tighter text-white sm:text-8xl lg:text-9xl leading-[0.85] mb-16">
          {t.gallery.title}
        </h1>

        {isLoading && <BannerGridSkeleton count={6} />}

        {error && (
          <div
            role="alert"
            aria-live="assertive"
            className="flex items-start gap-3 p-4 mb-8 bg-red-500/10 border border-red-500/20 rounded-sm"
          >
            <AlertCircle className="h-5 w-5 text-red-400 flex-shrink-0 mt-0.5" aria-hidden="true" />
            <div className="flex-1">
              <p className="text-sm font-medium text-red-400">{t.gallery.errorTitle}</p>
              <p className="text-xs text-red-300 mt-1">{error.message}</p>
            </div>
            <Button variant="secondary" size="sm" onClick={() => refetch()}>
              {t.common.retry}
            </Button>
          </div>
        )}

        {hasApiBanners && !isLoading && (
          <div>
            <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3 auto-rows-min">
              {banners.map((banner) => (
                <GeneratedBannerCard
                  key={banner.id}
                  id={banner.id}
                  imageUrl={banner.image_url}
                  text={banner.text}
                  style={banner.style}
                  prompt={banner.prompt}
                  totalVersions={banner.total_versions}
                  onDownload={() => handleDownload(banner)}
                  onDelete={() => handleDelete(banner)}
                  isDeleting={deletingId === banner.id}
                />
              ))}
            </div>

            {totalPages > 1 && (
              <div className="mt-16 flex flex-col items-center gap-6">
                <p className="text-sm text-zinc-500">
                  <span className="text-zinc-300 font-medium">
                    {startItem}–{endItem}
                  </span>{" "}
                  of <span className="text-zinc-300 font-medium">{total}</span>
                </p>

                <nav aria-label="Pagination" className="flex items-center gap-1">
                  <button
                    type="button"
                    onClick={() => goToPage(1)}
                    disabled={page === 1}
                    className="flex items-center justify-center w-9 h-9 rounded-lg text-zinc-400 hover:text-white hover:bg-white/10 disabled:opacity-30 disabled:hover:bg-transparent disabled:hover:text-zinc-400 disabled:cursor-not-allowed transition-all"
                    aria-label="First page"
                  >
                    <ChevronsLeft className="w-4 h-4" />
                  </button>

                  <button
                    type="button"
                    onClick={() => goToPage(page - 1)}
                    disabled={page === 1}
                    className="flex items-center justify-center w-9 h-9 rounded-lg text-zinc-400 hover:text-white hover:bg-white/10 disabled:opacity-30 disabled:hover:bg-transparent disabled:hover:text-zinc-400 disabled:cursor-not-allowed transition-all"
                    aria-label="Previous page"
                  >
                    <ChevronLeft className="w-4 h-4" />
                  </button>

                  <div className="flex items-center gap-1 mx-2">
                    {pageNumbers.map((item, idx) =>
                      item === "ellipsis" ? (
                        <span
                          key={`ellipsis-${idx}`}
                          className="w-9 h-9 flex items-center justify-center text-zinc-600 text-sm"
                        >
                          ...
                        </span>
                      ) : (
                        <button
                          key={item}
                          type="button"
                          onClick={() => goToPage(item)}
                          className={`flex items-center justify-center w-9 h-9 rounded-lg text-sm font-medium transition-all ${
                            page === item
                              ? "bg-white text-black"
                              : "text-zinc-400 hover:text-white hover:bg-white/10"
                          }`}
                          aria-current={page === item ? "page" : undefined}
                        >
                          {item}
                        </button>
                      ),
                    )}
                  </div>

                  <button
                    type="button"
                    onClick={() => goToPage(page + 1)}
                    disabled={page === totalPages}
                    className="flex items-center justify-center w-9 h-9 rounded-lg text-zinc-400 hover:text-white hover:bg-white/10 disabled:opacity-30 disabled:hover:bg-transparent disabled:hover:text-zinc-400 disabled:cursor-not-allowed transition-all"
                    aria-label="Next page"
                  >
                    <ChevronRight className="w-4 h-4" />
                  </button>

                  <button
                    type="button"
                    onClick={() => goToPage(totalPages)}
                    disabled={page === totalPages}
                    className="flex items-center justify-center w-9 h-9 rounded-lg text-zinc-400 hover:text-white hover:bg-white/10 disabled:opacity-30 disabled:hover:bg-transparent disabled:hover:text-zinc-400 disabled:cursor-not-allowed transition-all"
                    aria-label="Last page"
                  >
                    <ChevronsRight className="w-4 h-4" />
                  </button>
                </nav>
              </div>
            )}
          </div>
        )}

        {!hasApiBanners && !isLoading && !error && (
          <div className="rounded-sm border border-white/10 bg-zinc-900/40 p-12 text-center">
            <ImagePlus className="h-12 w-12 text-zinc-600 mx-auto mb-4" aria-hidden="true" />
            <p className="text-zinc-400 mb-6">{t.gallery.emptyState}</p>
            <Link
              to="/"
              className="inline-flex items-center justify-center gap-2 px-6 py-3 text-base font-semibold text-white bg-blue-600 hover:bg-blue-500 rounded-sm transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-offset-2 focus-visible:ring-offset-zinc-900"
            >
              {t.gallery.createFirst}
            </Link>
          </div>
        )}
      </main>
    </div>
  )
}
