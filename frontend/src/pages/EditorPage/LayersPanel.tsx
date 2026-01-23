import { Eye, EyeOff, Plus, Trash2 } from "lucide-react"
import { memo } from "react"
import { Button, IconButton } from "@/components/ui"
import type { Layer } from "@/types"

export interface LayersPanelProps {
  layers: Layer[]
  activeLayerId: string
  onLayerClick: (id: string) => void
  onToggleVisibility: (id: string) => void
  onDeleteLayer: (id: string) => void
  onAddLayer: () => void
}

/**
 * Panel for managing banner layers
 * Memoized to prevent unnecessary re-renders
 */
export const LayersPanel = memo(function LayersPanel({
  layers,
  activeLayerId,
  onLayerClick,
  onToggleVisibility,
  onDeleteLayer,
  onAddLayer,
}: LayersPanelProps) {
  return (
    <div className="p-4 space-y-2 bg-black/20" role="listbox" aria-label="Layers">
      {layers.map((layer, index) => (
        <div
          key={layer.id}
          role="option"
          aria-selected={activeLayerId === layer.id}
          tabIndex={0}
          className={`flex w-full items-center gap-3 p-3 rounded-sm border transition-colors cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-inset ${activeLayerId === layer.id ? "bg-blue-600/10 border-blue-600" : "bg-zinc-900 border-zinc-800 hover:border-zinc-700"}`}
          onClick={() => onLayerClick(layer.id)}
          onKeyDown={(e) => {
            if (e.key === "Enter" || e.key === " ") {
              e.preventDefault()
              onLayerClick(layer.id)
            }
          }}
        >
          <span className="text-xs font-mono text-zinc-500 w-4">{index + 1}</span>
          <span className="text-sm font-medium text-white flex-1 truncate text-left">
            {layer.text}
          </span>
          <div className="flex items-center gap-1">
            <IconButton
              icon={layer.visible ? Eye : EyeOff}
              label={layer.visible ? "Hide layer" : "Show layer"}
              size="sm"
              onClick={(e) => {
                e.stopPropagation()
                onToggleVisibility(layer.id)
              }}
            />
            <IconButton
              icon={Trash2}
              label="Delete layer"
              variant="danger"
              size="sm"
              onClick={(e) => {
                e.stopPropagation()
                onDeleteLayer(layer.id)
              }}
            />
          </div>
        </div>
      ))}
      <Button variant="ghost" size="md" fullWidth icon={Plus} onClick={onAddLayer}>
        Добавить слой
      </Button>
    </div>
  )
})
