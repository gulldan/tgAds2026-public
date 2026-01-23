import type { ColorOption } from "@/types"

/**
 * Color mapping from Tailwind classes to hex values
 */
export const COLOR_MAP: Record<string, string> = {
  "blue-600": "#2563eb",
  "red-600": "#dc2626",
  "emerald-600": "#059669",
  "orange-600": "#ea580c",
  "purple-600": "#9333ea",
  "indigo-600": "#4f46e5",
  "rose-600": "#e11d48",
  "zinc-900": "#18181b",
  black: "#000000",
} as const

/**
 * Available color options for the editor
 */
export const COLOR_OPTIONS: readonly ColorOption[] = [
  {
    name: "Синий",
    value: "blue-600",
    hex: "#2563eb",
  },
  {
    name: "Красный",
    value: "red-600",
    hex: "#dc2626",
  },
  {
    name: "Зелёный",
    value: "emerald-600",
    hex: "#059669",
  },
  {
    name: "Оранжевый",
    value: "orange-600",
    hex: "#ea580c",
  },
  {
    name: "Фиолетовый",
    value: "purple-600",
    hex: "#9333ea",
  },
  {
    name: "Индиго",
    value: "indigo-600",
    hex: "#4f46e5",
  },
  {
    name: "Розовый",
    value: "rose-600",
    hex: "#e11d48",
  },
  {
    name: "Серый",
    value: "zinc-900",
    hex: "#18181b",
  },
  {
    name: "Чёрный",
    value: "black",
    hex: "#000000",
  },
] as const
