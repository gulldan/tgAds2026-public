import { Layers, Layout, Palette, Type } from "lucide-react"
import { useCallback, useState } from "react"
import { useNotify } from "@/context/NotificationContext"
import { useDocumentTitle, useHistory } from "@/hooks"
import { useI18n } from "@/i18n"
import { exportAndDownload } from "@/services/canvasExportService"
import type { Background, Layer } from "@/types"
import { BackgroundPanel } from "./BackgroundPanel"
import { EditorCanvas } from "./EditorCanvas"
import { EditorToolbar } from "./EditorToolbar"
import { LayersPanel } from "./LayersPanel"
import { PresetsPanel } from "./PresetsPanel"
import { SectionHeader } from "./SectionHeader"
import { TypographyPanel } from "./TypographyPanel"
import type { EditorState, SectionId } from "./types"
export interface EditorPageProps {
  onBack: () => void
  initialTitle?: string
  initialColor?: string
  initialImageUrl?: string
}
/**
 * Main editor page component for banner editing
 */
export function EditorPage({
  onBack,
  initialTitle = "Your Banner",
  initialColor = "bg-blue-600",
  initialImageUrl,
}: EditorPageProps) {
  const { t } = useI18n()
  const notify = useNotify()
  useDocumentTitle(t.editor.title)
  const [layers, setLayers] = useState<Layer[]>([
    {
      id: "1",
      text: initialTitle,
      fontSize: 64,
      fontFamily: "Inter",
      fontWeight: "900",
      textAlign: "left",
      color: "#ffffff",
      opacity: 100,
      letterSpacing: -0.05,
      lineHeight: 1.1,
      uppercase: false,
      shadow: true,
      visible: true,
      y: 40,
      bgEnabled: false,
      bgColor: "#000000",
      bgOpacity: 70,
      bgPadding: 16,
      bgRadius: 8,
    },
    {
      id: "2",
      text: "Subtitle text here",
      fontSize: 24,
      fontFamily: "Inter",
      fontWeight: "400",
      textAlign: "left",
      color: "#cccccc",
      opacity: 80,
      letterSpacing: 0,
      lineHeight: 1.5,
      uppercase: false,
      shadow: false,
      visible: true,
      y: 60,
      bgEnabled: false,
      bgColor: "#000000",
      bgOpacity: 70,
      bgPadding: 12,
      bgRadius: 4,
    },
  ])
  const [activeLayerId, setActiveLayerId] = useState<string>("1")
  const [background, setBackground] = useState<Background>({
    type: "solid",
    color1: initialColor.replace("bg-", ""),
    color2: "purple-600",
    angle: 45,
    pattern: "none",
    ...(initialImageUrl ? { imageUrl: initialImageUrl } : {}),
  })
  const [expandedSection, setExpandedSection] = useState<SectionId>("typography")
  const { canUndo, canRedo, undo, redo, addToHistory, reset } = useHistory<EditorState>({
    layers,
    activeLayerId,
    background,
  })
  const activeLayer = layers.find((l) => l.id === activeLayerId) ?? layers[0]
  const updateLayer = useCallback(
    (id: string, updates: Partial<Layer>) => {
      setLayers((prev) => {
        const newLayers = prev.map((l) =>
          l.id === id
            ? {
                ...l,
                ...updates,
              }
            : l,
        )
        addToHistory({
          layers: newLayers,
          activeLayerId,
          background,
        })
        return newLayers
      })
    },
    [activeLayerId, background, addToHistory],
  )
  const addLayer = useCallback(() => {
    const newLayer: Layer = {
      id: Date.now().toString(),
      text: "New Text Layer",
      fontSize: 32,
      fontFamily: "Inter",
      fontWeight: "500",
      textAlign: "center",
      color: "#ffffff",
      opacity: 100,
      letterSpacing: 0,
      lineHeight: 1.2,
      uppercase: false,
      shadow: false,
      visible: true,
      y: 50,
      bgEnabled: false,
      bgColor: "#000000",
      bgOpacity: 70,
      bgPadding: 12,
      bgRadius: 4,
    }
    setLayers((prev) => {
      const newLayers = [...prev, newLayer]
      addToHistory({
        layers: newLayers,
        activeLayerId: newLayer.id,
        background,
      })
      return newLayers
    })
    setActiveLayerId(newLayer.id)
  }, [background, addToHistory])
  const deleteLayer = useCallback(
    (id: string) => {
      if (layers.length <= 1) return
      setLayers((prev) => {
        const newLayers = prev.filter((l) => l.id !== id)
        const firstLayer = newLayers[0]
        if (!firstLayer) return prev
        const newActiveId = activeLayerId === id ? firstLayer.id : activeLayerId
        addToHistory({
          layers: newLayers,
          activeLayerId: newActiveId,
          background,
        })
        if (activeLayerId === id) {
          setActiveLayerId(newActiveId)
        }
        return newLayers
      })
    },
    [layers.length, activeLayerId, background, addToHistory],
  )
  const handleUndo = useCallback(() => {
    const prevState = undo()
    if (prevState) {
      setLayers(prevState.layers)
      setActiveLayerId(prevState.activeLayerId)
      setBackground(prevState.background)
    }
  }, [undo])
  const handleRedo = useCallback(() => {
    const nextState = redo()
    if (nextState) {
      setLayers(nextState.layers)
      setActiveLayerId(nextState.activeLayerId)
      setBackground(nextState.background)
    }
  }, [redo])
  const handleReset = useCallback(() => {
    reset()
    window.location.reload()
  }, [reset])
  const updateBackground = useCallback(
    (updates: Partial<Background>) => {
      setBackground((prev) => {
        const newBackground = {
          ...prev,
          ...updates,
        }
        addToHistory({
          layers,
          activeLayerId,
          background: newBackground,
        })
        return newBackground
      })
    },
    [layers, activeLayerId, addToHistory],
  )
  const handleApplyPreset = useCallback(
    (preset: string) => {
      notify.info(t.editor.title, preset)
      // Preset logic would go here
    },
    [notify, t.editor.title],
  )

  const handleToggleVisibility = useCallback((id: string) => {
    setLayers((prev) => prev.map((l) => (l.id === id ? { ...l, visible: !l.visible } : l)))
  }, [])

  const handleTypographyUpdate = useCallback(
    (updates: Partial<Layer>) => {
      setLayers((prev) => {
        const activeId = prev.find((l) => l.id === activeLayerId)?.id
        if (!activeId) return prev
        return prev.map((l) => (l.id === activeId ? { ...l, ...updates } : l))
      })
    },
    [activeLayerId],
  )

  const handleExport = useCallback(async () => {
    try {
      await exportAndDownload(layers, background, {
        format: "png",
        filename: `banner_${Date.now()}.png`,
      })
      notify.success(t.editor.download)
    } catch (err) {
      notify.error(t.editor.loadError, err instanceof Error ? err.message : undefined)
    }
  }, [layers, background, notify, t.editor.download, t.editor.loadError])

  return (
    <div className="min-h-screen pt-20 bg-black text-white">
      <div className="mx-auto max-w-[1800px] px-6 py-8 h-[calc(100vh-5rem)] flex flex-col">
        <EditorToolbar
          canUndo={canUndo}
          canRedo={canRedo}
          onBack={onBack}
          onUndo={handleUndo}
          onRedo={handleRedo}
          onReset={handleReset}
          onExport={handleExport}
        />

        <div className="flex-1 grid grid-cols-12 gap-4 lg:gap-8 min-h-0 auto-rows-min lg:auto-rows-fr">
          <EditorCanvas
            layers={layers}
            background={background}
            activeLayerId={activeLayerId}
            onLayerClick={setActiveLayerId}
            onLayerMove={(id, y) => updateLayer(id, { y })}
            onLayerTextChange={(id, text) => updateLayer(id, { text })}
            onDeleteLayer={deleteLayer}
          />

          <div className="col-span-12 lg:col-span-4 flex flex-col bg-zinc-900 border border-white/5 rounded-sm overflow-hidden lg:h-full max-h-[600px] lg:max-h-none">
            <div className="flex-1 overflow-y-auto">
              <div className="border-b border-white/5">
                <SectionHeader
                  id="layers"
                  title="Слои"
                  icon={Layers}
                  isExpanded={expandedSection === "layers"}
                  onToggle={setExpandedSection}
                />
                {expandedSection === "layers" && (
                  <LayersPanel
                    layers={layers}
                    activeLayerId={activeLayerId}
                    onLayerClick={setActiveLayerId}
                    onToggleVisibility={handleToggleVisibility}
                    onDeleteLayer={deleteLayer}
                    onAddLayer={addLayer}
                  />
                )}
              </div>

              <div className="border-b border-white/5">
                <SectionHeader
                  id="typography"
                  title="Типографика"
                  icon={Type}
                  isExpanded={expandedSection === "typography"}
                  onToggle={setExpandedSection}
                />
                {expandedSection === "typography" && activeLayer && (
                  <TypographyPanel layer={activeLayer} onUpdate={handleTypographyUpdate} />
                )}
              </div>

              <div className="border-b border-white/5">
                <SectionHeader
                  id="background"
                  title="Фон"
                  icon={Palette}
                  isExpanded={expandedSection === "background"}
                  onToggle={setExpandedSection}
                />
                {expandedSection === "background" && (
                  <BackgroundPanel background={background} onUpdate={updateBackground} />
                )}
              </div>

              <div className="border-b border-white/5">
                <SectionHeader
                  id="presets"
                  title="Стили"
                  icon={Layout}
                  isExpanded={expandedSection === "presets"}
                  onToggle={setExpandedSection}
                />
                {expandedSection === "presets" && (
                  <PresetsPanel onApplyPreset={handleApplyPreset} />
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
