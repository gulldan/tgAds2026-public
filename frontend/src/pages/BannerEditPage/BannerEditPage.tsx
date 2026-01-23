import {
  AlertCircle,
  ArrowLeft,
  CheckCircle2,
  Download,
  History,
  ImagePlus,
  Loader2,
  Redo2,
  Sparkles,
  Undo2,
  X,
} from "lucide-react"
import {
  type ChangeEvent,
  type DragEvent as ReactDragEvent,
  useCallback,
  useEffect,
  useRef,
  useState,
} from "react"
import { Link, useNavigate, useParams } from "react-router-dom"
import { apiClient } from "@/api/client"
import { useBannerVersions } from "@/api/hooks"
import type { ApiBanner, EditModel } from "@/api/types"
import { ApiError } from "@/api/types"
import { Button, ProgressBar, Textarea } from "@/components/ui"
import { VersionHistory } from "@/components/VersionHistory"
import { useNotify } from "@/context/NotificationContext"
import { useDocumentTitle, useHistory } from "@/hooks"
import { useI18n } from "@/i18n"
import { exportAndDownload } from "@/services/canvasExportService"
import type { Background, Layer } from "@/types"
import { resolveImageUrl } from "@/utils"
import { EditorCanvas } from "../EditorPage/EditorCanvas"
import { LayersPanel } from "../EditorPage/LayersPanel"
import { TypographyPanel } from "../EditorPage/TypographyPanel"
import type { EditorState } from "../EditorPage/types"

const STYLE_COLOR_MAP: Record<string, string> = {
  minimalist: "zinc-900",
  bold: "orange-600",
  elegant: "purple-600",
  modern: "blue-600",
  vibrant: "emerald-600",
  corporate: "indigo-600",
  promo: "red-600",
  retro: "rose-600",
  tech: "indigo-600",
  flat: "blue-600",
}

export function BannerEditPage() {
  const { t } = useI18n()
  const notify = useNotify()
  useDocumentTitle(t.editor.title)
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [banner, setBanner] = useState<ApiBanner | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const [layers, setLayers] = useState<Layer[]>([])
  const [activeLayerId, setActiveLayerId] = useState<string>("1")
  const [background, setBackground] = useState<Background>({
    type: "solid",
    color1: "blue-600",
    color2: "purple-600",
    angle: 45,
    pattern: "none",
  })
  const [activePanel, setActivePanel] = useState<"layers" | "typography" | "aiEdit" | "history">(
    "layers",
  )

  // Version history
  const {
    versions,
    isLoading: isLoadingVersions,
    error: versionsError,
    refetch: refetchVersions,
  } = useBannerVersions(id ?? null)
  const [isExporting, setIsExporting] = useState(false)
  const [deletingVersionId, setDeletingVersionId] = useState<string | null>(null)

  // AI Edit state
  const [aiEditPrompt, setAiEditPrompt] = useState("")
  const [isAiEditing, setIsAiEditing] = useState(false)
  const [aiEditProgress, setAiEditProgress] = useState(0)
  const [aiEditError, setAiEditError] = useState<string | null>(null)
  const [aiEditSuccess, setAiEditSuccess] = useState(false)
  const [selectedModel, setSelectedModel] = useState<EditModel>("qwen_edit")
  const [aiReferenceImage, setAiReferenceImage] = useState<string | null>(null)
  const [aiReferencePreview, setAiReferencePreview] = useState<string | null>(null)
  const [isReferenceDragOver, setIsReferenceDragOver] = useState(false)
  const aiReferenceInputRef = useRef<HTMLInputElement>(null)

  const { canUndo, canRedo, undo, redo, addToHistory } = useHistory<EditorState>({
    layers,
    activeLayerId,
    background,
  })

  useEffect(() => {
    if (!id) {
      setError(t.editor.bannerIdMissing)
      setIsLoading(false)
      return
    }

    const loadBanner = async () => {
      try {
        const response = await apiClient.getBanner(id)
        const found = response.data

        setBanner(found)

        const styleColor = (found.style && STYLE_COLOR_MAP[found.style]) ?? "blue-600"
        setLayers([
          {
            id: "1",
            text: found.text,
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
            visible: false,
            y: 40,
            bgEnabled: false,
            bgColor: "#000000",
            bgOpacity: 70,
            bgPadding: 16,
            bgRadius: 8,
          },
        ])
        setBackground({
          type: "solid",
          color1: styleColor,
          color2: "purple-600",
          angle: 45,
          pattern: "none",
          imageUrl: found.image_url,
        })
        setIsLoading(false)
      } catch (err) {
        if (err instanceof ApiError && err.status === 404) {
          setError(t.editor.bannerNotFound)
        } else {
          setError(err instanceof Error ? err.message : t.editor.loadError)
        }
        setIsLoading(false)
      }
    }

    loadBanner()
  }, [id, t.editor.bannerIdMissing, t.editor.bannerNotFound, t.editor.loadError])

  const activeLayer = layers.find((l) => l.id === activeLayerId) ?? layers[0]

  const updateLayer = useCallback(
    (layerId: string, updates: Partial<Layer>) => {
      setLayers((prev) => {
        const newLayers = prev.map((l) => (l.id === layerId ? { ...l, ...updates } : l))
        addToHistory({ layers: newLayers, activeLayerId, background })
        return newLayers
      })
    },
    [activeLayerId, background, addToHistory],
  )

  const addLayer = useCallback(() => {
    const newLayer: Layer = {
      id: Date.now().toString(),
      text: t.editor.newText,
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
      visible: false,
      y: 50,
      bgEnabled: false,
      bgColor: "#000000",
      bgOpacity: 70,
      bgPadding: 12,
      bgRadius: 4,
    }
    setLayers((prev) => {
      const newLayers = [...prev, newLayer]
      addToHistory({ layers: newLayers, activeLayerId: newLayer.id, background })
      return newLayers
    })
    setActiveLayerId(newLayer.id)
  }, [background, addToHistory, t.editor.newText])

  const deleteLayer = useCallback(
    (layerId: string) => {
      if (layers.length <= 1) return
      setLayers((prev) => {
        const newLayers = prev.filter((l) => l.id !== layerId)
        const firstLayer = newLayers[0]
        if (!firstLayer) return prev
        const newActiveId = activeLayerId === layerId ? firstLayer.id : activeLayerId
        addToHistory({ layers: newLayers, activeLayerId: newActiveId, background })
        if (activeLayerId === layerId) setActiveLayerId(newActiveId)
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

  const handleExport = useCallback(async () => {
    if (isExporting) return
    setIsExporting(true)
    try {
      await exportAndDownload(layers, background, {
        format: "png",
        filename: `banner_${id ?? "edited"}.png`,
      })
      notify.success(t.editor.download)
    } catch (err) {
      notify.error(t.editor.loadError, err instanceof Error ? err.message : undefined)
    } finally {
      setIsExporting(false)
    }
  }, [layers, background, id, isExporting, notify, t.editor.download, t.editor.loadError])

  const handleReferenceImageSelect = useCallback((file: File) => {
    if (!file.type.startsWith("image/")) return
    const reader = new FileReader()
    reader.onload = (event) => {
      const base64 = event.target?.result as string
      setAiReferencePreview(base64)
      const base64Content = base64.split(",")[1] ?? null
      setAiReferenceImage(base64Content)
    }
    reader.readAsDataURL(file)
  }, [])

  const handleReferenceFileDrop = useCallback(
    (event: ReactDragEvent<HTMLButtonElement>) => {
      event.preventDefault()
      setIsReferenceDragOver(false)
      const file = event.dataTransfer.files[0]
      if (file) handleReferenceImageSelect(file)
    },
    [handleReferenceImageSelect],
  )

  const handleReferenceFileChange = useCallback(
    (event: ChangeEvent<HTMLInputElement>) => {
      const file = event.target.files?.[0]
      if (file) handleReferenceImageSelect(file)
    },
    [handleReferenceImageSelect],
  )

  const clearReferenceImage = useCallback(() => {
    setAiReferenceImage(null)
    setAiReferencePreview(null)
    if (aiReferenceInputRef.current) {
      aiReferenceInputRef.current.value = ""
    }
  }, [])

  const handleAiEdit = useCallback(async () => {
    if (!id || !aiEditPrompt.trim() || isAiEditing) return

    setIsAiEditing(true)
    setAiEditError(null)
    setAiEditSuccess(false)
    setAiEditProgress(0)

    // Simulate progress while waiting
    const progressInterval = setInterval(() => {
      setAiEditProgress((prev) => (prev >= 90 ? prev : prev + 2))
    }, 500)

    try {
      const response = await apiClient.editBanner({
        banner_id: id,
        prompt: aiEditPrompt.trim(),
        model: selectedModel,
        reference_image_base64: aiReferenceImage,
      })

      clearInterval(progressInterval)
      setAiEditProgress(100)

      // Update background with new image
      setBackground((prev) => ({
        ...prev,
        imageUrl: response.data.image_url,
      }))

      // Update banner reference
      setBanner((prev) =>
        prev
          ? {
              ...prev,
              id: response.data.id,
              image_url: response.data.image_url,
            }
          : null,
      )

      setAiEditSuccess(true)
      setAiEditPrompt("")
      clearReferenceImage()

      // Navigate to new edited banner
      navigate(`/gallery/${response.data.id}/edit`, { replace: true })
    } catch (err) {
      clearInterval(progressInterval)
      setAiEditError(err instanceof Error ? err.message : t.editor.aiEditError)
    } finally {
      setIsAiEditing(false)
      setTimeout(() => setAiEditProgress(0), 1000)
    }
  }, [
    id,
    aiEditPrompt,
    isAiEditing,
    selectedModel,
    aiReferenceImage,
    navigate,
    t.editor.aiEditError,
    clearReferenceImage,
  ])

  const handleDeleteVersion = useCallback(
    async (versionId: string) => {
      setDeletingVersionId(versionId)
      try {
        await apiClient.deleteBanner(versionId, "single")
        notify.success(t.bannerCard.deleteSuccess)
        await refetchVersions()
      } catch (err) {
        notify.error(t.editor.loadError, err instanceof Error ? err.message : "Delete failed")
      } finally {
        setDeletingVersionId(null)
      }
    },
    [notify, refetchVersions, t.bannerCard.deleteSuccess, t.editor.loadError],
  )

  if (isLoading) {
    return (
      <div className="min-h-screen pt-20 bg-black flex items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-blue-500" />
        <span className="ml-3 text-zinc-400">{t.editor.loadingBanner}</span>
      </div>
    )
  }

  if (error || !banner) {
    return (
      <div className="min-h-screen pt-20 bg-black">
        <div className="mx-auto max-w-2xl px-6 py-12">
          <div className="flex items-start gap-3 p-4 bg-red-500/10 border border-red-500/20 rounded-sm">
            <AlertCircle className="h-5 w-5 text-red-500 flex-shrink-0 mt-0.5" />
            <div className="flex-1">
              <p className="text-sm font-medium text-red-500">{t.common.error}</p>
              <p className="text-xs text-red-400 mt-1">{error}</p>
            </div>
          </div>
          <Link
            to="/gallery"
            className="inline-flex items-center gap-2 mt-6 text-zinc-400 hover:text-white"
          >
            <ArrowLeft className="h-4 w-4" />
            {t.common.backToGallery}
          </Link>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen pt-20 bg-black text-white">
      <div className="mx-auto max-w-[1800px] px-6 py-8 h-[calc(100vh-5rem)] flex flex-col">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-4">
            <Button variant="ghost" size="sm" onClick={() => navigate("/gallery")} icon={ArrowLeft}>
              {t.editor.back}
            </Button>
            <div className="h-4 w-px bg-zinc-700" />
            <h1 className="text-lg font-semibold">{t.editor.title}</h1>
          </div>
          <div className="flex items-center gap-2">
            <Button variant="secondary" size="sm" onClick={handleUndo} disabled={!canUndo}>
              <Undo2 className="h-4 w-4" />
            </Button>
            <Button variant="secondary" size="sm" onClick={handleRedo} disabled={!canRedo}>
              <Redo2 className="h-4 w-4" />
            </Button>
            <div className="h-4 w-px bg-zinc-700" />
            <Button variant="primary" size="sm" onClick={handleExport} disabled={isExporting}>
              {isExporting ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Download className="h-4 w-4" />
              )}
              <span className="ml-2">{isExporting ? t.editor.exporting : t.editor.download}</span>
            </Button>
          </div>
        </div>

        <div className="mb-4 p-4 bg-zinc-900 border border-white/5 rounded-sm">
          <div className="flex items-start gap-4">
            <img
              src={resolveImageUrl(banner.image_url)}
              alt={banner.text}
              className="w-24 h-16 object-cover rounded-sm"
            />
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-white truncate">{banner.text}</p>
              <p className="text-xs text-zinc-500 mt-1">
                {t.editor.style}: {banner.style}
              </p>
              {banner.prompt && (
                <p className="text-xs text-zinc-400 mt-2 line-clamp-2">
                  {t.editor.prompt}: {banner.prompt}
                </p>
              )}
            </div>
          </div>
        </div>

        <div className="flex-1 grid grid-cols-12 gap-4 lg:gap-6 min-h-0 auto-rows-min lg:auto-rows-fr">
          <div className="col-span-12 lg:col-span-8 min-h-[400px]">
            <EditorCanvas
              layers={layers}
              background={background}
              activeLayerId={activeLayerId}
              onLayerClick={setActiveLayerId}
              onLayerMove={(layerId, y) => updateLayer(layerId, { y })}
              onLayerTextChange={(layerId, text) => updateLayer(layerId, { text })}
              onDeleteLayer={deleteLayer}
            />
          </div>

          <div className="col-span-12 lg:col-span-4 flex flex-col bg-zinc-900 border border-white/5 rounded-sm overflow-hidden max-h-[600px] lg:max-h-none">
            <div className="flex border-b border-white/5" role="tablist" aria-label="Editor panels">
              <button
                type="button"
                role="tab"
                aria-selected={activePanel === "layers"}
                aria-controls="panel-layers"
                id="tab-layers"
                onClick={() => setActivePanel("layers")}
                className={`flex-1 py-3 text-xs font-bold uppercase tracking-widest transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-inset motion-reduce:transition-none ${
                  activePanel === "layers"
                    ? "text-white bg-zinc-800"
                    : "text-zinc-400 hover:text-white"
                }`}
              >
                {t.editor.layers}
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={activePanel === "typography"}
                aria-controls="panel-typography"
                id="tab-typography"
                onClick={() => setActivePanel("typography")}
                className={`flex-1 py-3 text-xs font-bold uppercase tracking-widest transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-inset motion-reduce:transition-none ${
                  activePanel === "typography"
                    ? "text-white bg-zinc-800"
                    : "text-zinc-400 hover:text-white"
                }`}
              >
                {t.editor.typography}
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={activePanel === "aiEdit"}
                aria-controls="panel-aiEdit"
                id="tab-aiEdit"
                onClick={() => setActivePanel("aiEdit")}
                className={`flex-1 py-3 text-xs font-bold uppercase tracking-widest transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-inset motion-reduce:transition-none ${
                  activePanel === "aiEdit"
                    ? "text-white bg-zinc-800"
                    : "text-zinc-400 hover:text-white"
                }`}
              >
                <span className="flex items-center justify-center gap-1">
                  <Sparkles className="h-3 w-3" />
                  {t.editor.aiEdit}
                </span>
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={activePanel === "history"}
                aria-controls="panel-history"
                id="tab-history"
                onClick={() => setActivePanel("history")}
                className={`flex-1 py-3 text-xs font-bold uppercase tracking-widest transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-inset motion-reduce:transition-none ${
                  activePanel === "history"
                    ? "text-white bg-zinc-800"
                    : "text-zinc-400 hover:text-white"
                }`}
              >
                <span className="flex items-center justify-center gap-1">
                  <History className="h-3 w-3" />
                  {t.versionHistory.title}
                  {versions.length > 1 && (
                    <span className="ml-1 text-[10px] bg-zinc-700 px-1.5 py-0.5 rounded-full">
                      {versions.length}
                    </span>
                  )}
                </span>
              </button>
            </div>

            <div className="flex-1 overflow-y-auto">
              {activePanel === "layers" && (
                <div role="tabpanel" id="panel-layers" aria-labelledby="tab-layers">
                  <LayersPanel
                    layers={layers}
                    activeLayerId={activeLayerId}
                    onLayerClick={setActiveLayerId}
                    onToggleVisibility={(layerId) => {
                      const layer = layers.find((l) => l.id === layerId)
                      if (layer) updateLayer(layerId, { visible: !layer.visible })
                    }}
                    onDeleteLayer={deleteLayer}
                    onAddLayer={addLayer}
                  />
                </div>
              )}
              {activePanel === "typography" && activeLayer && (
                <div role="tabpanel" id="panel-typography" aria-labelledby="tab-typography">
                  <TypographyPanel
                    layer={activeLayer}
                    onUpdate={(updates) => updateLayer(activeLayer.id, updates)}
                  />
                </div>
              )}
              {activePanel === "aiEdit" && (
                <div role="tabpanel" id="panel-aiEdit" aria-labelledby="tab-aiEdit" className="p-4">
                  <div className="space-y-4">
                    {/* Model selection */}
                    <div>
                      <label className="block text-xs font-medium text-zinc-400 mb-2">
                        {t.editor.selectModel}
                      </label>
                      <div className="grid grid-cols-2 gap-2">
                        <button
                          type="button"
                          onClick={() => setSelectedModel("qwen_edit")}
                          disabled={isAiEditing}
                          className={`p-3 rounded-sm border text-left transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 ${
                            selectedModel === "qwen_edit"
                              ? "border-blue-500 bg-blue-500/10"
                              : "border-white/10 bg-zinc-800 hover:border-white/20"
                          } ${isAiEditing ? "opacity-50 cursor-not-allowed" : ""}`}
                        >
                          <p className="text-xs font-semibold text-white">
                            {t.editor.modelQwenEdit}
                          </p>
                          <p className="text-[10px] text-zinc-400 mt-1">
                            {t.editor.modelQwenEditDesc}
                          </p>
                        </button>
                        <button
                          type="button"
                          onClick={() => setSelectedModel("klein")}
                          disabled={isAiEditing}
                          className={`p-3 rounded-sm border text-left transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 ${
                            selectedModel === "klein"
                              ? "border-blue-500 bg-blue-500/10"
                              : "border-white/10 bg-zinc-800 hover:border-white/20"
                          } ${isAiEditing ? "opacity-50 cursor-not-allowed" : ""}`}
                        >
                          <p className="text-xs font-semibold text-white">{t.editor.modelKlein}</p>
                          <p className="text-[10px] text-zinc-400 mt-1">
                            {t.editor.modelKleinDesc}
                          </p>
                        </button>
                      </div>
                    </div>

                    <div className="space-y-2">
                      <label className="block text-xs font-medium text-zinc-400">
                        {t.generator.referenceImageLabel}
                      </label>
                      {aiReferencePreview ? (
                        <div className="relative inline-block">
                          <img
                            src={aiReferencePreview}
                            alt={t.generator.referenceImageLabel}
                            width={160}
                            height={120}
                            className="h-24 w-auto rounded-sm object-contain border border-white/10"
                          />
                          <button
                            type="button"
                            onClick={clearReferenceImage}
                            className="absolute -right-2 -top-2 p-1.5 bg-zinc-800/90 text-zinc-300 hover:bg-red-600 hover:text-white rounded-full shadow-lg transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500"
                            aria-label={t.generator.removeImage}
                            disabled={isAiEditing}
                          >
                            <X className="h-3 w-3" />
                          </button>
                        </div>
                      ) : (
                        <button
                          type="button"
                          onDrop={handleReferenceFileDrop}
                          onDragOver={(event) => {
                            event.preventDefault()
                            setIsReferenceDragOver(true)
                          }}
                          onDragLeave={() => setIsReferenceDragOver(false)}
                          onClick={() => {
                            if (!isAiEditing) {
                              aiReferenceInputRef.current?.click()
                            }
                          }}
                          disabled={isAiEditing}
                          className={`flex w-full cursor-pointer flex-col items-center justify-center gap-2 rounded-sm border border-dashed p-4 text-xs transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 ${
                            isReferenceDragOver
                              ? "border-blue-500 bg-blue-500/10 text-blue-300"
                              : "border-white/10 text-zinc-500 hover:border-white/20"
                          } ${isAiEditing ? "cursor-not-allowed opacity-60" : ""}`}
                        >
                          <ImagePlus className="h-5 w-5" aria-hidden="true" />
                          <span className="text-center">{t.generator.referenceImageHint}</span>
                        </button>
                      )}
                      <input
                        ref={aiReferenceInputRef}
                        type="file"
                        accept="image/*"
                        onChange={handleReferenceFileChange}
                        className="hidden"
                        aria-label={t.generator.referenceImageLabel}
                        disabled={isAiEditing}
                      />
                    </div>

                    <Textarea
                      label={t.editor.aiEditPrompt}
                      placeholder={t.editor.aiEditPlaceholder}
                      value={aiEditPrompt}
                      onChange={(e) => setAiEditPrompt(e.target.value)}
                      maxLength={500}
                      showCharCount
                      fullWidth
                      rows={4}
                      disabled={isAiEditing}
                    />

                    {isAiEditing && (
                      <div className="space-y-2">
                        <ProgressBar progress={aiEditProgress} showLabel size="md" />
                        <p className="text-xs text-zinc-400 text-center">{t.editor.aiEditing}</p>
                      </div>
                    )}

                    {aiEditError && (
                      <div className="flex items-start gap-2 p-3 bg-red-500/10 border border-red-500/20 rounded-sm">
                        <AlertCircle className="h-4 w-4 text-red-400 flex-shrink-0 mt-0.5" />
                        <p className="text-xs text-red-400">{aiEditError}</p>
                      </div>
                    )}

                    {aiEditSuccess && (
                      <div className="flex items-start gap-2 p-3 bg-emerald-500/10 border border-emerald-500/20 rounded-sm">
                        <CheckCircle2 className="h-4 w-4 text-emerald-400 flex-shrink-0 mt-0.5" />
                        <p className="text-xs text-emerald-400">{t.editor.aiEditSuccess}</p>
                      </div>
                    )}

                    <Button
                      variant="primary"
                      size="md"
                      fullWidth
                      onClick={handleAiEdit}
                      disabled={!aiEditPrompt.trim() || isAiEditing}
                      icon={isAiEditing ? Loader2 : Sparkles}
                    >
                      {isAiEditing ? t.editor.aiEditing : t.editor.aiEditButton}
                    </Button>
                  </div>
                </div>
              )}
              {activePanel === "history" && (
                <div
                  role="tabpanel"
                  id="panel-history"
                  aria-labelledby="tab-history"
                  className="p-4"
                >
                  <VersionHistory
                    versions={versions}
                    currentId={id ?? ""}
                    isLoading={isLoadingVersions}
                    error={versionsError?.message ?? null}
                    onDeleteVersion={handleDeleteVersion}
                    deletingVersionId={deletingVersionId}
                  />
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
