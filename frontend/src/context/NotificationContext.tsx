import { createContext, type ReactNode, useCallback, useContext, useMemo, useState } from "react"

// Notification types
export type NotificationType = "success" | "error" | "warning" | "info"

export interface Notification {
  id: string
  type: NotificationType
  title: string
  message?: string
  timestamp: Date
  read: boolean
  action?: {
    label: string
    href?: string
    onClick?: () => void
  }
}

interface NotificationContextValue {
  notifications: Notification[]
  unreadCount: number
  addNotification: (notification: Omit<Notification, "id" | "timestamp" | "read">) => string
  removeNotification: (id: string) => void
  markAsRead: (id: string) => void
  markAllAsRead: () => void
  clearAll: () => void
}

const NotificationContext = createContext<NotificationContextValue | null>(null)

// Generate unique ID
const generateId = () => `${Date.now()}-${Math.random().toString(36).slice(2, 9)}`

// Load notifications from localStorage
const loadNotifications = (): Notification[] => {
  try {
    const stored = localStorage.getItem("bannergen-notifications")
    if (stored) {
      const parsed = JSON.parse(stored)
      return parsed.map((n: Notification) => ({
        ...n,
        timestamp: new Date(n.timestamp),
      }))
    }
  } catch {
    // Ignore parse errors
  }
  return []
}

// Save notifications to localStorage
const saveNotifications = (notifications: Notification[]) => {
  try {
    // Keep only last 50 notifications
    const toSave = notifications.slice(0, 50)
    localStorage.setItem("bannergen-notifications", JSON.stringify(toSave))
  } catch {
    // Ignore storage errors
  }
}

export function NotificationProvider({ children }: { children: ReactNode }) {
  // Lazy initialization from localStorage (rerender-lazy-state-init)
  const [notifications, setNotifications] = useState<Notification[]>(loadNotifications)

  // Derived state for unread count (rerender-derived-state)
  const unreadCount = useMemo(() => notifications.filter((n) => !n.read).length, [notifications])

  // Stable callbacks using functional setState (rerender-functional-setstate)
  const addNotification = useCallback(
    (notification: Omit<Notification, "id" | "timestamp" | "read">) => {
      const id = generateId()
      const newNotification: Notification = {
        ...notification,
        id,
        timestamp: new Date(),
        read: false,
      }

      setNotifications((prev) => {
        const updated = [newNotification, ...prev]
        saveNotifications(updated)
        return updated
      })

      return id
    },
    [],
  )

  const removeNotification = useCallback((id: string) => {
    setNotifications((prev) => {
      const updated = prev.filter((n) => n.id !== id)
      saveNotifications(updated)
      return updated
    })
  }, [])

  const markAsRead = useCallback((id: string) => {
    setNotifications((prev) => {
      const updated = prev.map((n) => (n.id === id ? { ...n, read: true } : n))
      saveNotifications(updated)
      return updated
    })
  }, [])

  const markAllAsRead = useCallback(() => {
    setNotifications((prev) => {
      const updated = prev.map((n) => ({ ...n, read: true }))
      saveNotifications(updated)
      return updated
    })
  }, [])

  const clearAll = useCallback(() => {
    setNotifications([])
    saveNotifications([])
  }, [])

  // Memoize context value to prevent unnecessary re-renders
  const value = useMemo(
    () => ({
      notifications,
      unreadCount,
      addNotification,
      removeNotification,
      markAsRead,
      markAllAsRead,
      clearAll,
    }),
    [
      notifications,
      unreadCount,
      addNotification,
      removeNotification,
      markAsRead,
      markAllAsRead,
      clearAll,
    ],
  )

  return <NotificationContext.Provider value={value}>{children}</NotificationContext.Provider>
}

export function useNotifications() {
  const context = useContext(NotificationContext)
  if (!context) {
    throw new Error("useNotifications must be used within NotificationProvider")
  }
  return context
}

// Helper hook for adding notifications quickly
export function useNotify() {
  const { addNotification } = useNotifications()

  return useMemo(
    () => ({
      success: (title: string, message?: string) =>
        addNotification(message ? { type: "success", title, message } : { type: "success", title }),
      error: (title: string, message?: string) =>
        addNotification(message ? { type: "error", title, message } : { type: "error", title }),
      warning: (title: string, message?: string) =>
        addNotification(message ? { type: "warning", title, message } : { type: "warning", title }),
      info: (title: string, message?: string) =>
        addNotification(message ? { type: "info", title, message } : { type: "info", title }),
    }),
    [addNotification],
  )
}
