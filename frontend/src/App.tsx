import { lazy, Suspense } from "react"
import { Navigate, Route, Routes } from "react-router-dom"
import { Navigation } from "@/components/Navigation"

// Lazy load pages for code splitting
const GeneratorPage = lazy(() =>
  import("@/pages/GeneratorPage").then((m) => ({ default: m.GeneratorPage })),
)
const GalleryPage = lazy(() =>
  import("@/pages/GalleryPage").then((m) => ({ default: m.GalleryPage })),
)
const BannerEditPage = lazy(() =>
  import("@/pages/BannerEditPage").then((m) => ({ default: m.BannerEditPage })),
)
const SettingsPage = lazy(() =>
  import("@/pages/SettingsPage").then((m) => ({ default: m.SettingsPage })),
)

function PageLoader() {
  return (
    <output className="min-h-screen flex items-center justify-center" aria-label="Loading page">
      <div className="flex flex-col items-center gap-4">
        <div className="h-8 w-8 animate-spin rounded-full border-2 border-white/20 border-t-white motion-reduce:animate-none" />
        <span className="text-sm text-zinc-500">Loading...</span>
      </div>
    </output>
  )
}

function SkipLink() {
  return (
    <a
      href="#main-content"
      className="sr-only focus:not-sr-only focus:absolute focus:top-4 focus:left-4 focus:z-[100] focus:px-4 focus:py-2 focus:bg-white focus:text-black focus:rounded-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
    >
      Skip to main content
    </a>
  )
}

export function App() {
  return (
    <div className="min-h-screen bg-black font-sans text-white selection:bg-blue-600 selection:text-white">
      <SkipLink />
      <Navigation />

      <main id="main-content" tabIndex={-1} className="outline-none">
        <Suspense fallback={<PageLoader />}>
          <Routes>
            <Route path="/" element={<GeneratorPage />} />
            <Route path="/gallery" element={<GalleryPage />} />
            <Route path="/gallery/:id/edit" element={<BannerEditPage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Suspense>
      </main>
    </div>
  )
}
