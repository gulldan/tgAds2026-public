import { AlignCenter, AlignLeft, AlignRight } from "lucide-react"
import { memo } from "react"
import { IconButton, Select, Slider, Textarea } from "@/components/ui"
import { FONT_SIZE, FONT_WEIGHTS, FONTS, LETTER_SPACING, LINE_HEIGHT } from "@/constants"
import { useI18n } from "@/i18n"
import type { Layer } from "@/types"

export interface TypographyPanelProps {
  layer: Layer
  onUpdate: (updates: Partial<Layer>) => void
}

/**
 * Panel for typography controls
 * Memoized to prevent unnecessary re-renders
 */
export const TypographyPanel = memo(function TypographyPanel({
  layer,
  onUpdate,
}: TypographyPanelProps) {
  const { t } = useI18n()

  return (
    <div className="p-6 space-y-6 bg-black/20">
      <Textarea
        label={t.editor.text}
        value={layer.text}
        onChange={(e) => onUpdate({ text: e.target.value })}
        fullWidth
        rows={3}
      />

      <div className="grid grid-cols-2 gap-4">
        <Select
          label={t.editor.font}
          options={FONTS}
          value={layer.fontFamily}
          onChange={(e) => onUpdate({ fontFamily: e.target.value })}
          fullWidth
        />
        <Select
          label={t.editor.weight}
          options={FONT_WEIGHTS}
          value={layer.fontWeight}
          onChange={(e) => onUpdate({ fontWeight: e.target.value })}
          fullWidth
        />
      </div>

      <Slider
        label={t.editor.size}
        min={FONT_SIZE.MIN}
        max={FONT_SIZE.MAX}
        value={layer.fontSize}
        onChange={(e) => onUpdate({ fontSize: Number(e.target.value) })}
        valueFormatter={(v) => `${v}px`}
      />

      <Slider
        label={t.editor.spacing}
        min={LETTER_SPACING.MIN}
        max={LETTER_SPACING.MAX}
        step={LETTER_SPACING.STEP}
        value={layer.letterSpacing}
        onChange={(e) => onUpdate({ letterSpacing: Number(e.target.value) })}
        valueFormatter={(v) => `${v.toFixed(2)}em`}
      />

      <Slider
        label={t.editor.lineHeight}
        min={LINE_HEIGHT.MIN}
        max={LINE_HEIGHT.MAX}
        step={LINE_HEIGHT.STEP}
        value={layer.lineHeight}
        onChange={(e) => onUpdate({ lineHeight: Number(e.target.value) })}
        valueFormatter={(v) => v.toFixed(1)}
      />

      <div className="flex gap-2">
        <IconButton
          icon={AlignLeft}
          label={t.editor.alignLeft}
          size="lg"
          variant={layer.textAlign === "left" ? "default" : "ghost"}
          onClick={() => onUpdate({ textAlign: "left" })}
        />
        <IconButton
          icon={AlignCenter}
          label={t.editor.alignCenter}
          size="lg"
          variant={layer.textAlign === "center" ? "default" : "ghost"}
          onClick={() => onUpdate({ textAlign: "center" })}
        />
        <IconButton
          icon={AlignRight}
          label={t.editor.alignRight}
          size="lg"
          variant={layer.textAlign === "right" ? "default" : "ghost"}
          onClick={() => onUpdate({ textAlign: "right" })}
        />
      </div>

      {/* Text Background Section */}
      <div className="border-t border-white/10 pt-6 space-y-4">
        <label className="block text-[10px] font-bold uppercase tracking-widest text-zinc-500">
          {t.editor.textBackground}
        </label>

        <label className="flex items-center gap-3 cursor-pointer">
          <input
            type="checkbox"
            checked={layer.bgEnabled}
            onChange={(e) => onUpdate({ bgEnabled: e.target.checked })}
            className="w-4 h-4 rounded border-zinc-600 bg-zinc-800 text-blue-500 focus:ring-blue-500"
          />
          <span className="text-sm text-zinc-300">{t.editor.enableBackground}</span>
        </label>

        {layer.bgEnabled && (
          <>
            <div className="space-y-2">
              <label className="block text-[10px] font-bold uppercase tracking-widest text-zinc-500">
                {t.editor.backgroundColor}
              </label>
              <input
                type="color"
                value={layer.bgColor}
                onChange={(e) => onUpdate({ bgColor: e.target.value })}
                className="w-full h-10 rounded-sm border border-zinc-700 bg-zinc-800 cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500"
              />
            </div>

            <Slider
              label={t.editor.opacity}
              min={10}
              max={100}
              value={layer.bgOpacity}
              onChange={(e) => onUpdate({ bgOpacity: Number(e.target.value) })}
              valueFormatter={(v) => `${v}%`}
            />

            <Slider
              label={t.editor.padding}
              min={0}
              max={48}
              value={layer.bgPadding}
              onChange={(e) => onUpdate({ bgPadding: Number(e.target.value) })}
              valueFormatter={(v) => `${v}px`}
            />

            <Slider
              label={t.editor.borderRadius}
              min={0}
              max={24}
              value={layer.bgRadius}
              onChange={(e) => onUpdate({ bgRadius: Number(e.target.value) })}
              valueFormatter={(v) => `${v}px`}
            />
          </>
        )}
      </div>
    </div>
  )
})
