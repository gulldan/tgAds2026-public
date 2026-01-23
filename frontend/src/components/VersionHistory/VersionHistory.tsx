import { AlertCircle, Clock, Loader2, Trash2 } from "lucide-react"
import { memo, useCallback } from "react"
import { Link } from "react-router-dom"
import type { BannerVersion } from "@/api/types"
import { useI18n } from "@/i18n"
import { resolveImageUrl } from "@/utils"

export interface VersionHistoryProps {
  versions: BannerVersion[]
  currentId: string
  isLoading: boolean
  error: string | null
  onDeleteVersion?: (versionId: string) => void
  deletingVersionId?: string | null
}

function formatRelativeTime(dateString: string): string {
  const date = new Date(dateString)
  const now = new Date()
  const diffMs = now.getTime() - date.getTime()
  const diffMins = Math.floor(diffMs / 60000)
  const diffHours = Math.floor(diffMs / 3600000)
  const diffDays = Math.floor(diffMs / 86400000)

  if (diffMins < 1) return "just now"
  if (diffMins < 60) return `${diffMins}m ago`
  if (diffHours < 24) return `${diffHours}h ago`
  if (diffDays < 7) return `${diffDays}d ago`
  return date.toLocaleDateString()
}

/**
 * Timeline component showing version history of a banner
 */
export const VersionHistory = memo(function VersionHistory({
  versions,
  currentId,
  isLoading,
  error,
  onDeleteVersion,
  deletingVersionId,
}: VersionHistoryProps) {
  const { t } = useI18n()

  const handleDeleteClick = useCallback(
    (e: React.MouseEvent, versionId: string, isCurrent: boolean) => {
      e.preventDefault()
      e.stopPropagation()
      if (isCurrent) {
        alert(t.versionHistory.cannotDeleteCurrent)
        return
      }
      if (window.confirm(t.versionHistory.deleteVersionConfirm)) {
        onDeleteVersion?.(versionId)
      }
    },
    [onDeleteVersion, t.versionHistory.cannotDeleteCurrent, t.versionHistory.deleteVersionConfirm],
  )

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-8">
        <Loader2 className="h-5 w-5 animate-spin text-blue-500" />
        <span className="ml-2 text-xs text-zinc-400">{t.versionHistory.loading}</span>
      </div>
    )
  }

  if (error) {
    return (
      <div className="flex items-start gap-2 p-3 bg-red-500/10 border border-red-500/20 rounded-sm">
        <AlertCircle className="h-4 w-4 text-red-400 flex-shrink-0 mt-0.5" />
        <p className="text-xs text-red-400">{error}</p>
      </div>
    )
  }

  if (versions.length === 0) {
    return (
      <div className="text-center py-8">
        <p className="text-xs text-zinc-500">{t.versionHistory.noVersions}</p>
      </div>
    )
  }

  return (
    <div className="space-y-0">
      {versions.map((version, index) => {
        const isCurrent = version.id === currentId
        const isFirst = index === versions.length - 1 // Original is last (sorted desc by version)
        const isLast = index === 0 // Latest is first

        return (
          <div key={version.id} className="relative">
            {/* Timeline line */}
            {!isLast && (
              <div
                className="absolute left-[27px] top-[60px] w-0.5 h-[calc(100%-60px)] bg-zinc-700"
                aria-hidden="true"
              />
            )}

            <div
              className={`group/item relative flex gap-3 p-3 transition-colors rounded-sm ${
                isCurrent
                  ? "bg-blue-500/10 border border-blue-500/30"
                  : "hover:bg-zinc-800/50 border border-transparent"
              }`}
            >
              <Link to={`/gallery/${version.id}/edit`} className="flex gap-3 flex-1 min-w-0">
                {/* Version indicator */}
                <div className="flex-shrink-0 relative">
                  <div
                    className={`w-[14px] h-[14px] rounded-full border-2 ${
                      isCurrent
                        ? "bg-blue-500 border-blue-400"
                        : isFirst
                          ? "bg-zinc-600 border-zinc-500"
                          : "bg-zinc-700 border-zinc-600"
                    }`}
                  />
                </div>

                {/* Image preview */}
                <div className="flex-shrink-0">
                  <img
                    src={resolveImageUrl(version.image_url)}
                    alt={`Version ${version.version_number}`}
                    className="w-12 h-8 object-cover rounded-sm"
                  />
                </div>

                {/* Version info */}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <span
                      className={`text-xs font-bold ${isCurrent ? "text-blue-400" : "text-white"}`}
                    >
                      {isFirst ? t.versionHistory.original : `v${version.version_number}`}
                    </span>
                    {isCurrent && (
                      <span className="text-[10px] font-medium text-blue-400 bg-blue-500/20 px-1.5 py-0.5 rounded">
                        {t.versionHistory.current}
                      </span>
                    )}
                  </div>

                  {version.edit_prompt && (
                    <p className="text-[11px] text-zinc-400 mt-1 line-clamp-2">
                      {version.edit_prompt}
                    </p>
                  )}

                  <div className="flex items-center gap-1 mt-1.5 text-[10px] text-zinc-500">
                    <Clock className="h-3 w-3" />
                    <span>{formatRelativeTime(version.created_at)}</span>
                  </div>
                </div>
              </Link>

              {/* Delete button */}
              {onDeleteVersion && (
                <button
                  type="button"
                  onClick={(e) => handleDeleteClick(e, version.id, isCurrent)}
                  disabled={deletingVersionId === version.id}
                  className={`flex-shrink-0 p-1.5 rounded opacity-0 group-hover/item:opacity-100 transition-opacity focus:opacity-100 ${
                    isCurrent
                      ? "text-zinc-600 cursor-not-allowed"
                      : "text-zinc-500 hover:text-red-400 hover:bg-red-500/10"
                  } disabled:opacity-50`}
                  aria-label={t.versionHistory.deleteVersion}
                  title={
                    isCurrent
                      ? t.versionHistory.cannotDeleteCurrent
                      : t.versionHistory.deleteVersion
                  }
                >
                  {deletingVersionId === version.id ? (
                    <Loader2 className="h-3.5 w-3.5 animate-spin" />
                  ) : (
                    <Trash2 className="h-3.5 w-3.5" />
                  )}
                </button>
              )}
            </div>
          </div>
        )
      })}
    </div>
  )
})
