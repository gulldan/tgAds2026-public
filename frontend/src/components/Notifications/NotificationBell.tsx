import { AnimatePresence, motion } from "framer-motion"
import { AlertCircle, Bell, Check, CheckCheck, Info, Trash2, X } from "lucide-react"
import { useCallback, useEffect, useRef, useState } from "react"
import { Link } from "react-router-dom"
import {
  type Notification,
  type NotificationType,
  useNotifications,
} from "@/context/NotificationContext"
import { useI18n } from "@/i18n"

// Icon mapping for notification types
const typeIcons: Record<NotificationType, typeof Check> = {
  success: Check,
  error: X,
  warning: AlertCircle,
  info: Info,
}

// Color mapping for notification types
const typeColors: Record<NotificationType, string> = {
  success: "text-emerald-400 bg-emerald-500/20",
  error: "text-red-400 bg-red-500/20",
  warning: "text-amber-400 bg-amber-500/20",
  info: "text-blue-400 bg-blue-500/20",
}

// Format relative time (2026 style - concise)
function formatRelativeTime(date: Date): string {
  const now = new Date()
  const diffMs = now.getTime() - date.getTime()
  const diffSec = Math.floor(diffMs / 1000)
  const diffMin = Math.floor(diffSec / 60)
  const diffHour = Math.floor(diffMin / 60)
  const diffDay = Math.floor(diffHour / 24)

  if (diffSec < 60) return "now"
  if (diffMin < 60) return `${diffMin}m`
  if (diffHour < 24) return `${diffHour}h`
  if (diffDay < 7) return `${diffDay}d`
  return date.toLocaleDateString(undefined, { month: "short", day: "numeric" })
}

interface NotificationItemProps {
  notification: Notification
  onMarkRead: (id: string) => void
  onRemove: (id: string) => void
}

function NotificationItem({ notification, onMarkRead, onRemove }: NotificationItemProps) {
  const Icon = typeIcons[notification.type]
  const colorClass = typeColors[notification.type]

  return (
    <motion.div
      layout
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, x: -20, height: 0 }}
      className={`group relative flex gap-3 p-3 rounded-xl transition-colors ${
        notification.read ? "bg-transparent hover:bg-white/5" : "bg-white/5 hover:bg-white/10"
      }`}
    >
      {/* Type indicator */}
      <div className={`shrink-0 w-8 h-8 rounded-lg flex items-center justify-center ${colorClass}`}>
        <Icon className="w-4 h-4" aria-hidden="true" />
      </div>

      {/* Content */}
      <div className="flex-1 min-w-0">
        <div className="flex items-start justify-between gap-2">
          <p
            className={`text-sm font-medium truncate ${
              notification.read ? "text-zinc-400" : "text-white"
            }`}
          >
            {notification.title}
          </p>
          <span className="shrink-0 text-xs text-zinc-500">
            {formatRelativeTime(notification.timestamp)}
          </span>
        </div>

        {notification.message ? (
          <p className="text-xs text-zinc-500 mt-0.5 line-clamp-2">{notification.message}</p>
        ) : null}

        {notification.action ? (
          notification.action.href ? (
            <Link
              to={notification.action.href}
              className="mt-2 inline-block text-xs font-medium text-purple-400 hover:text-purple-300 transition-[color] duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500 rounded"
            >
              {notification.action.label}
            </Link>
          ) : notification.action.onClick ? (
            <button
              type="button"
              onClick={notification.action.onClick}
              className="mt-2 text-xs font-medium text-purple-400 hover:text-purple-300 transition-[color] duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500 rounded"
            >
              {notification.action.label}
            </button>
          ) : null
        ) : null}
      </div>

      {/* Actions (visible on hover) */}
      <div className="absolute right-2 top-2 flex gap-1 opacity-0 group-hover:opacity-100 group-focus-within:opacity-100 transition-[opacity] duration-150">
        {!notification.read ? (
          <button
            type="button"
            onClick={() => onMarkRead(notification.id)}
            className="p-1.5 rounded-md bg-zinc-800 hover:bg-zinc-700 text-zinc-400 hover:text-white transition-[background-color,color] duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500"
            aria-label="Mark as read"
          >
            <Check className="w-3 h-3" aria-hidden="true" />
          </button>
        ) : null}
        <button
          type="button"
          onClick={() => onRemove(notification.id)}
          className="p-1.5 rounded-md bg-zinc-800 hover:bg-red-600 text-zinc-400 hover:text-white transition-[background-color,color] duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500"
          aria-label="Remove notification"
        >
          <X className="w-3 h-3" aria-hidden="true" />
        </button>
      </div>

      {/* Unread indicator */}
      {!notification.read ? (
        <div className="absolute left-1 top-1/2 -translate-y-1/2 w-1.5 h-1.5 rounded-full bg-purple-500" />
      ) : null}
    </motion.div>
  )
}

export function NotificationBell() {
  const { t } = useI18n()
  const { notifications, unreadCount, markAsRead, markAllAsRead, removeNotification, clearAll } =
    useNotifications()
  const [isOpen, setIsOpen] = useState(false)
  const panelRef = useRef<HTMLDivElement>(null)
  const buttonRef = useRef<HTMLButtonElement>(null)

  // Close on click outside
  useEffect(() => {
    if (!isOpen) return

    const handleClickOutside = (e: MouseEvent) => {
      if (
        panelRef.current &&
        !panelRef.current.contains(e.target as Node) &&
        buttonRef.current &&
        !buttonRef.current.contains(e.target as Node)
      ) {
        setIsOpen(false)
      }
    }

    document.addEventListener("mousedown", handleClickOutside)
    return () => document.removeEventListener("mousedown", handleClickOutside)
  }, [isOpen])

  // Close on Escape
  useEffect(() => {
    if (!isOpen) return

    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === "Escape") setIsOpen(false)
    }

    document.addEventListener("keydown", handleEscape)
    return () => document.removeEventListener("keydown", handleEscape)
  }, [isOpen])

  const togglePanel = useCallback(() => {
    setIsOpen((prev) => !prev)
  }, [])

  return (
    <div className="relative">
      {/* Bell button */}
      <button
        ref={buttonRef}
        type="button"
        onClick={togglePanel}
        className="relative p-2 rounded-xl text-zinc-400 hover:text-white hover:bg-white/10 transition-[background-color,color] duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500 touch-action-manipulation"
        aria-label={t.notifications.bell}
        aria-expanded={isOpen}
        aria-haspopup="true"
      >
        <Bell className="w-5 h-5" aria-hidden="true" />

        {/* Badge */}
        <AnimatePresence>
          {unreadCount > 0 ? (
            <motion.span
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              exit={{ scale: 0 }}
              className="absolute -top-0.5 -right-0.5 min-w-[18px] h-[18px] px-1 flex items-center justify-center text-[10px] font-bold text-white bg-red-500 rounded-full"
            >
              {unreadCount > 99 ? "99+" : unreadCount}
            </motion.span>
          ) : null}
        </AnimatePresence>
      </button>

      {/* Dropdown panel */}
      <AnimatePresence>
        {isOpen ? (
          <motion.div
            ref={panelRef}
            initial={{ opacity: 0, y: 8, scale: 0.96 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 8, scale: 0.96 }}
            transition={{ duration: 0.15, ease: [0.16, 1, 0.3, 1] }}
            className="absolute right-0 top-full mt-2 w-[360px] max-h-[480px] bg-zinc-900/95 backdrop-blur-xl border border-zinc-800 rounded-2xl shadow-2xl shadow-black/50 overflow-hidden z-50"
            role="dialog"
            aria-label={t.notifications.title}
          >
            {/* Header */}
            <div className="flex items-center justify-between px-4 py-3 border-b border-zinc-800">
              <h3 className="text-sm font-semibold text-white">{t.notifications.title}</h3>
              <div className="flex gap-1">
                {unreadCount > 0 ? (
                  <button
                    type="button"
                    onClick={markAllAsRead}
                    className="p-1.5 rounded-lg text-zinc-400 hover:text-white hover:bg-white/10 transition-[background-color,color] duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500"
                    aria-label={t.notifications.markAllRead}
                    title={t.notifications.markAllRead}
                  >
                    <CheckCheck className="w-4 h-4" aria-hidden="true" />
                  </button>
                ) : null}
                {notifications.length > 0 ? (
                  <button
                    type="button"
                    onClick={clearAll}
                    className="p-1.5 rounded-lg text-zinc-400 hover:text-red-400 hover:bg-white/10 transition-[background-color,color] duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500"
                    aria-label={t.notifications.clearAll}
                    title={t.notifications.clearAll}
                  >
                    <Trash2 className="w-4 h-4" aria-hidden="true" />
                  </button>
                ) : null}
              </div>
            </div>

            {/* Notifications list */}
            <div className="overflow-y-auto max-h-[380px] p-2 overscroll-contain">
              {notifications.length > 0 ? (
                <AnimatePresence initial={false}>
                  {notifications.map((notification) => (
                    <NotificationItem
                      key={notification.id}
                      notification={notification}
                      onMarkRead={markAsRead}
                      onRemove={removeNotification}
                    />
                  ))}
                </AnimatePresence>
              ) : (
                <div className="flex flex-col items-center justify-center py-12 text-center">
                  <div className="w-12 h-12 rounded-full bg-zinc-800 flex items-center justify-center mb-3">
                    <Bell className="w-6 h-6 text-zinc-600" aria-hidden="true" />
                  </div>
                  <p className="text-sm text-zinc-500">{t.notifications.empty}</p>
                </div>
              )}
            </div>
          </motion.div>
        ) : null}
      </AnimatePresence>
    </div>
  )
}
