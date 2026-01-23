import { Wand2 } from "lucide-react"
import { Link, NavLink } from "react-router-dom"
import { NotificationBell } from "@/components/Notifications"
import { Button } from "@/components/ui"
import { LANGUAGE_NAMES, useI18n } from "@/i18n"

/**
 * Main navigation component with logo, nav links, and language switcher
 */
export function Navigation() {
  const { language, t, cycleLanguage } = useI18n()
  return (
    <nav className="fixed top-0 z-50 w-full bg-black/50 backdrop-blur-xl border-b border-white/5">
      <div className="mx-auto flex h-20 max-w-[1400px] items-center justify-between px-6 lg:px-12">
        <div className="flex items-center gap-12">
          <Link
            to="/"
            className="group flex items-center gap-3 text-xl font-bold tracking-tight text-white transition-opacity hover:opacity-80"
            aria-label="BannerGen Home"
          >
            <div className="flex h-8 w-8 items-center justify-center bg-white text-black rounded-sm">
              <Wand2 className="h-5 w-5" />
            </div>
            <span className="font-mono tracking-tighter">BANNERGEN</span>
          </Link>

          <div className="hidden md:flex md:gap-8">
            <NavLink
              to="/"
              end
              className={({ isActive }) =>
                `text-xs font-bold uppercase tracking-widest transition-colors rounded-sm px-2 py-1 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 motion-reduce:transition-none ${isActive ? "text-white" : "text-zinc-400 hover:text-white"}`
              }
            >
              {t.nav.generator}
            </NavLink>
            <NavLink
              to="/gallery"
              className={({ isActive }) =>
                `text-xs font-bold uppercase tracking-widest transition-colors rounded-sm px-2 py-1 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 motion-reduce:transition-none ${isActive ? "text-white" : "text-zinc-400 hover:text-white"}`
              }
            >
              {t.nav.gallery}
            </NavLink>
            <NavLink
              to="/settings"
              className={({ isActive }) =>
                `text-xs font-bold uppercase tracking-widest transition-colors rounded-sm px-2 py-1 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 motion-reduce:transition-none ${isActive ? "text-white" : "text-zinc-400 hover:text-white"}`
              }
            >
              {t.nav.settings}
            </NavLink>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <NotificationBell />
          <Button variant="secondary" size="sm" onClick={cycleLanguage}>
            {LANGUAGE_NAMES[language]}
          </Button>
        </div>
      </div>
    </nav>
  )
}
