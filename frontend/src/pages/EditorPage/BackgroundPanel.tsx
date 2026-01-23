import { memo } from "react"
import { Button, ColorPicker, Select, Slider } from "@/components/ui"
import { GRADIENT_ANGLE, PATTERNS } from "@/constants"
import type { Background } from "@/types"

export interface BackgroundPanelProps {
  background: Background
  onUpdate: (updates: Partial<Background>) => void
}

/**
 * Panel for background controls (used when no image is present)
 * Memoized to prevent unnecessary re-renders
 */
export const BackgroundPanel = memo(function BackgroundPanel({
  background,
  onUpdate,
}: BackgroundPanelProps) {
  return (
    <div className="p-6 space-y-6 bg-black/20">
      <div className="flex gap-2">
        <Button
          variant={background.type === "solid" ? "primary" : "ghost"}
          size="sm"
          fullWidth
          onClick={() => onUpdate({ type: "solid" })}
        >
          Цвет
        </Button>
        <Button
          variant={background.type === "gradient" ? "primary" : "ghost"}
          size="sm"
          fullWidth
          onClick={() => onUpdate({ type: "gradient" })}
        >
          Градиент
        </Button>
      </div>

      <ColorPicker
        label="Основной цвет"
        value={background.color1}
        onChange={(value) => onUpdate({ color1: value })}
      />

      {background.type === "gradient" && (
        <>
          <ColorPicker
            label="Второй цвет"
            value={background.color2}
            onChange={(value) => onUpdate({ color2: value })}
          />
          <Slider
            label="Угол"
            min={GRADIENT_ANGLE.MIN}
            max={GRADIENT_ANGLE.MAX}
            value={background.angle}
            onChange={(e) => onUpdate({ angle: Number(e.target.value) })}
            valueFormatter={(v) => `${v}°`}
          />
        </>
      )}

      <Select
        label="Паттерн"
        options={PATTERNS}
        value={background.pattern}
        onChange={(e) => onUpdate({ pattern: e.target.value as Background["pattern"] })}
        fullWidth
      />
    </div>
  )
})
