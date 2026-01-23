import { Grid, Maximize } from "lucide-react"
import { useCallback, useEffect, useRef, useState } from "react"
import { IconButton } from "@/components/ui"
import type { Background, Layer } from "@/types"
import { getBackgroundStyle, getPatternStyle, resolveImageUrl } from "@/utils"

export interface EditorCanvasProps {
  layers: Layer[]
  background: Background
  activeLayerId: string
  onLayerClick: (id: string) => void
  onLayerMove?: (id: string, y: number) => void
  onLayerTextChange?: (id: string, text: string) => void
  onDeleteLayer?: (id: string) => void
}

const MOVE_STEP = 2 // Percentage step for keyboard movement

/**
 * Canvas component for displaying and interacting with banner layers
 */
export function EditorCanvas({
  layers,
  background,
  activeLayerId,
  onLayerClick,
  onLayerMove,
  onLayerTextChange,
  onDeleteLayer,
}: EditorCanvasProps) {
  const backgroundImageUrl = background.imageUrl ? resolveImageUrl(background.imageUrl) : ""
  const canvasRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLInputElement>(null)
  const [editingLayerId, setEditingLayerId] = useState<string | null>(null)
  const [dragState, setDragState] = useState<{
    layerId: string
    startY: number
    startLayerY: number
  } | null>(null)

  useEffect(() => {
    if (editingLayerId && inputRef.current) {
      inputRef.current.focus()
    }
  }, [editingLayerId])

  const handleMouseDown = useCallback(
    (e: React.MouseEvent, layer: Layer) => {
      e.preventDefault()
      e.stopPropagation()
      onLayerClick(layer.id)

      if (!canvasRef.current) return

      setDragState({
        layerId: layer.id,
        startY: e.clientY,
        startLayerY: layer.y,
      })
    },
    [onLayerClick],
  )

  const handleMouseMove = useCallback(
    (e: React.MouseEvent) => {
      if (!dragState || !canvasRef.current || !onLayerMove) return

      const canvasRect = canvasRef.current.getBoundingClientRect()
      const deltaY = e.clientY - dragState.startY
      const deltaPercent = (deltaY / canvasRect.height) * 100

      const newY = Math.max(5, Math.min(95, dragState.startLayerY + deltaPercent))
      onLayerMove(dragState.layerId, newY)
    },
    [dragState, onLayerMove],
  )

  const handleMouseUp = useCallback(() => {
    setDragState(null)
  }, [])

  const handleDoubleClick = useCallback((e: React.MouseEvent, layer: Layer) => {
    e.preventDefault()
    e.stopPropagation()
    setEditingLayerId(layer.id)
  }, [])

  const handleTextBlur = useCallback(
    (layerId: string, text: string) => {
      setEditingLayerId(null)
      if (onLayerTextChange && text.trim()) {
        onLayerTextChange(layerId, text)
      }
    },
    [onLayerTextChange],
  )

  const handleTextKeyDown = useCallback(
    (e: React.KeyboardEvent<HTMLInputElement>, _layerId: string) => {
      if (e.key === "Enter") {
        e.currentTarget.blur()
      } else if (e.key === "Escape") {
        setEditingLayerId(null)
      }
    },
    [],
  )

  // Keyboard navigation handler
  const handleCanvasKeyDown = useCallback(
    (e: React.KeyboardEvent) => {
      // Don't handle if editing text
      if (editingLayerId) return

      const activeLayer = layers.find((l) => l.id === activeLayerId)
      const visibleLayers = layers.filter((l) => l.visible)
      const currentIndex = visibleLayers.findIndex((l) => l.id === activeLayerId)

      switch (e.key) {
        case "ArrowUp": {
          e.preventDefault()
          if (activeLayer && onLayerMove) {
            const newY = Math.max(5, activeLayer.y - MOVE_STEP)
            onLayerMove(activeLayerId, newY)
          }
          break
        }
        case "ArrowDown": {
          e.preventDefault()
          if (activeLayer && onLayerMove) {
            const newY = Math.min(95, activeLayer.y + MOVE_STEP)
            onLayerMove(activeLayerId, newY)
          }
          break
        }
        case "Tab": {
          e.preventDefault()
          if (visibleLayers.length > 1) {
            const nextIndex = e.shiftKey
              ? (currentIndex - 1 + visibleLayers.length) % visibleLayers.length
              : (currentIndex + 1) % visibleLayers.length
            const nextLayer = visibleLayers[nextIndex]
            if (nextLayer) {
              onLayerClick(nextLayer.id)
            }
          }
          break
        }
        case "Enter": {
          e.preventDefault()
          if (activeLayer) {
            setEditingLayerId(activeLayer.id)
          }
          break
        }
        case "Delete":
        case "Backspace": {
          e.preventDefault()
          if (activeLayer && onDeleteLayer && layers.length > 1) {
            onDeleteLayer(activeLayer.id)
          }
          break
        }
        case "Escape": {
          e.preventDefault()
          setEditingLayerId(null)
          break
        }
      }
    },
    [editingLayerId, layers, activeLayerId, onLayerMove, onLayerClick, onDeleteLayer],
  )

  return (
    <section
      className="col-span-12 lg:col-span-8 flex flex-col bg-zinc-900/30 border border-white/5 rounded-sm relative overflow-hidden min-h-[400px]"
      aria-labelledby="canvas-label"
      onMouseMove={dragState ? handleMouseMove : undefined}
      onMouseUp={dragState ? handleMouseUp : undefined}
      onMouseLeave={dragState ? handleMouseUp : undefined}
    >
      <span id="canvas-label" className="sr-only">
        Banner editor canvas
      </span>
      <div className="absolute top-4 left-4 z-10 flex gap-2">
        <IconButton icon={Maximize} label="Maximize" variant="default" />
        <IconButton icon={Grid} label="Toggle grid" variant="default" />
      </div>

      <div
        className="flex-1 flex items-center justify-center p-12 overflow-auto focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-inset"
        tabIndex={0}
        role="application"
        aria-label="Layer editor - use arrow keys to move, Tab to switch layers, Enter to edit, Delete to remove"
        onKeyDown={handleCanvasKeyDown}
      >
        <div
          ref={canvasRef}
          className="relative w-[1200px] h-[600px] shadow-2xl transition-all duration-300 origin-center scale-[0.6] lg:scale-[0.7] xl:scale-[0.8]"
          style={{
            ...getBackgroundStyle(background),
            ...getPatternStyle(background.pattern),
          }}
          onClick={() => setEditingLayerId(null)}
        >
          {backgroundImageUrl && (
            <img
              src={backgroundImageUrl}
              alt="Banner background"
              className="absolute inset-0 h-full w-full object-cover pointer-events-none"
            />
          )}
          {layers.map(
            (layer) =>
              layer.visible && (
                <div
                  key={layer.id}
                  className={`absolute z-10 w-full px-12 transition-colors duration-200 ${
                    dragState?.layerId === layer.id ? "cursor-grabbing" : "cursor-grab"
                  } ${
                    activeLayerId === layer.id
                      ? "ring-2 ring-blue-500 ring-offset-2 ring-offset-black/50"
                      : "hover:ring-1 hover:ring-white/20"
                  }`}
                  style={{
                    top: `${layer.y}%`,
                    transform: "translateY(-50%)",
                    textAlign: layer.textAlign,
                  }}
                  onMouseDown={(e) => handleMouseDown(e, layer)}
                  onDoubleClick={(e) => handleDoubleClick(e, layer)}
                >
                  {editingLayerId === layer.id ? (
                    <span
                      className="inline-block"
                      style={{
                        backgroundColor: layer.bgEnabled ? layer.bgColor : "transparent",
                        opacity: layer.bgEnabled ? layer.bgOpacity / 100 : 1,
                        padding: layer.bgEnabled ? `${layer.bgPadding}px` : 0,
                        borderRadius: layer.bgEnabled ? `${layer.bgRadius}px` : 0,
                      }}
                    >
                      <input
                        ref={inputRef}
                        type="text"
                        defaultValue={layer.text}
                        className="bg-transparent border-none outline-none"
                        style={{
                          fontSize: `${layer.fontSize}px`,
                          fontFamily: layer.fontFamily,
                          fontWeight: layer.fontWeight,
                          color: layer.color,
                          opacity: layer.opacity / 100,
                          letterSpacing: `${layer.letterSpacing}em`,
                          lineHeight: layer.lineHeight,
                          textTransform: layer.uppercase ? "uppercase" : "none",
                          textShadow: layer.shadow ? "0 4px 12px rgba(0,0,0,0.5)" : "none",
                          textAlign: layer.textAlign,
                        }}
                        onBlur={(e) => handleTextBlur(layer.id, e.target.value)}
                        onKeyDown={(e) => handleTextKeyDown(e, layer.id)}
                        onClick={(e) => e.stopPropagation()}
                      />
                    </span>
                  ) : (
                    <span
                      className="inline-block"
                      style={{
                        backgroundColor: layer.bgEnabled ? layer.bgColor : "transparent",
                        opacity: layer.bgEnabled ? layer.bgOpacity / 100 : 1,
                        padding: layer.bgEnabled ? `${layer.bgPadding}px` : 0,
                        borderRadius: layer.bgEnabled ? `${layer.bgRadius}px` : 0,
                      }}
                    >
                      <p
                        style={{
                          fontSize: `${layer.fontSize}px`,
                          fontFamily: layer.fontFamily,
                          fontWeight: layer.fontWeight,
                          color: layer.color,
                          opacity: layer.opacity / 100,
                          letterSpacing: `${layer.letterSpacing}em`,
                          lineHeight: layer.lineHeight,
                          textTransform: layer.uppercase ? "uppercase" : "none",
                          textShadow: layer.shadow ? "0 4px 12px rgba(0,0,0,0.5)" : "none",
                        }}
                      >
                        {layer.text}
                      </p>
                    </span>
                  )}
                </div>
              ),
          )}

          {/* Hint overlay */}
          {layers.length > 0 && !dragState && !editingLayerId && (
            <div
              id="canvas-keyboard-hint"
              className="absolute bottom-4 left-1/2 -translate-x-1/2 bg-black/60 text-white/70 text-xs px-3 py-1.5 rounded-full backdrop-blur-sm pointer-events-none"
            >
              ↑↓ перемещение · Tab переключение · Enter редактирование · Del удаление
            </div>
          )}
        </div>
      </div>
    </section>
  )
}
