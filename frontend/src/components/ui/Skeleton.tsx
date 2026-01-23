/**
 * Skeleton loader component for content loading states
 */
export interface SkeletonProps {
  className?: string
  variant?: "text" | "rectangular" | "circular"
  width?: string | number
  height?: string | number
}

export function Skeleton({ className = "", variant = "text", width, height }: SkeletonProps) {
  const baseStyles = "animate-pulse bg-zinc-800 motion-reduce:animate-none"

  const variantStyles = {
    text: "rounded",
    rectangular: "rounded-sm",
    circular: "rounded-full",
  }

  const style: React.CSSProperties = {
    width: width ?? (variant === "text" ? "100%" : undefined),
    height: height ?? (variant === "text" ? "1em" : undefined),
  }

  return (
    <div
      className={`${baseStyles} ${variantStyles[variant]} ${className}`}
      style={style}
      aria-hidden="true"
    />
  )
}

/**
 * Skeleton card for banner loading states
 */
export function BannerCardSkeleton() {
  return (
    <div className="bg-zinc-900 border border-white/5 rounded-sm overflow-hidden">
      <Skeleton variant="rectangular" className="w-full aspect-video" />
      <div className="p-4 space-y-3">
        <Skeleton variant="text" className="h-4 w-3/4" />
        <div className="flex gap-4">
          <Skeleton variant="text" className="h-3 w-16" />
          <Skeleton variant="text" className="h-3 w-20" />
        </div>
      </div>
    </div>
  )
}

/**
 * Skeleton grid for gallery loading state
 */
export function BannerGridSkeleton({ count = 6 }: { count?: number }) {
  return (
    <output
      className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3 block"
      aria-label="Loading banners"
    >
      {Array.from({ length: count }).map((_, i) => (
        <BannerCardSkeleton key={i} />
      ))}
      <span className="sr-only">Loading banners…</span>
    </output>
  )
}
