import { AlertCircle, ArrowRight, ImagePlus, Loader2, Sparkles, X } from "lucide-react"
import type React from "react"
import { useCallback, useEffect, useRef, useState } from "react"
import { useGenerateBanners, useGenerateBannersWithText, useStyleProfiles } from "@/api/hooks"
import type { BannerLanguage, BannerStyle } from "@/api/types"
import { ProgressBar } from "@/components/ui"
import { useNotifications } from "@/context/NotificationContext"
import { useI18n } from "@/i18n"

const VARIANT_OPTIONS = [1, 3, 5] as const

// Special key for "no style" / custom prompt mode
const CUSTOM_STYLE_KEY = "__custom__"

// Map style profile keys to BannerStyle values expected by the backend
const PROFILE_KEY_TO_BANNER_STYLE: Record<string, BannerStyle> = {
  zen_air: "minimalist",
  boardroom_clarity: "corporate",
  chrome_future: "modern",
  neon_noir: "tech",
  acid_rave: "vibrant",
  riot_punk: "promo",
  surreal_fever: "retro",
}

interface GeneratorFormProps {
  onSuccess?: () => void
  autoFocus?: boolean
}

/**
 * Comfortable, user-friendly generator form
 */
export function GeneratorForm({ onSuccess, autoFocus }: GeneratorFormProps) {
  const { t } = useI18n()
  const { addNotification } = useNotifications()
  const [description, setDescription] = useState("")
  const [bannerText, setBannerText] = useState("")
  const [selectedStyle, setSelectedStyle] = useState<string>(CUSTOM_STYLE_KEY)
  const [selectedVariantCount, setSelectedVariantCount] = useState(3)
  const [language] = useState<BannerLanguage>("ru")
  const [referenceImage, setReferenceImage] = useState<string | null>(null)
  const [referencePreview, setReferencePreview] = useState<string | null>(null)
  const [isDragOver, setIsDragOver] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  // Auto-focus textarea when form opens
  useEffect(() => {
    if (autoFocus && textareaRef.current) {
      const timer = setTimeout(() => {
        textareaRef.current?.focus()
      }, 150)
      return () => clearTimeout(timer)
    }
  }, [autoFocus])

  const handleImageSelect = useCallback((file: File) => {
    if (!file.type.startsWith("image/")) return
    const reader = new FileReader()
    reader.onload = (e) => {
      const base64 = e.target?.result as string
      setReferencePreview(base64)
      const base64Content = base64.split(",")[1] ?? null
      setReferenceImage(base64Content)
    }
    reader.readAsDataURL(file)
  }, [])

  const handleFileDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault()
      setIsDragOver(false)
      const file = e.dataTransfer.files[0]
      if (file) handleImageSelect(file)
    },
    [handleImageSelect],
  )

  const handleFileChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0]
      if (file) handleImageSelect(file)
    },
    [handleImageSelect],
  )

  const clearReferenceImage = useCallback(() => {
    setReferenceImage(null)
    setReferencePreview(null)
    if (fileInputRef.current) fileInputRef.current.value = ""
  }, [])

  const {
    generateBanners,
    isLoading: isLoadingBasic,
    error: errorBasic,
    data: dataBasic,
    progress: progressBasic,
  } = useGenerateBanners()

  const {
    generateBannersWithText,
    isLoading: isLoadingWithText,
    error: errorWithText,
    data: dataWithText,
    progress: progressWithText,
  } = useGenerateBannersWithText()

  const { profiles, isLoading: profilesLoading } = useStyleProfiles()

  const hasText = bannerText.trim().length > 0
  const isLoading = hasText ? isLoadingWithText : isLoadingBasic
  const error = hasText ? errorWithText : errorBasic
  const data = hasText ? dataWithText : dataBasic
  const progress = hasText ? progressWithText : progressBasic

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    // When custom style is selected, don't pass style - backend will use raw prompt
    const isCustom = selectedStyle === CUSTOM_STYLE_KEY
    const bannerStyle = isCustom ? null : PROFILE_KEY_TO_BANNER_STYLE[selectedStyle]
    if (hasText) {
      await generateBannersWithText({
        prompt: description,
        text: bannerText,
        style: bannerStyle,
        language,
        variants_count: selectedVariantCount,
        reference_image_base64: referenceImage,
      })
    } else {
      await generateBanners({
        prompt: description,
        style: bannerStyle,
        language,
        variants_count: selectedVariantCount,
        reference_image_base64: referenceImage,
      })
    }
  }

  const isValid = description.length >= 10
  const charCount = description.length
  const maxChars = 1000

  // No longer needed - default is CUSTOM_STYLE_KEY (custom prompt mode)

  // Notify on error
  useEffect(() => {
    if (error) {
      addNotification({
        type: "error",
        title: t.generator.errorTitle,
        message: error.message,
      })
    }
  }, [error, addNotification, t.generator.errorTitle])

  // Notify on success with action to view banner
  useEffect(() => {
    if (data?.banners?.length && !isLoading) {
      const firstBanner = data.banners[0]
      if (firstBanner) {
        addNotification({
          type: "success",
          title: t.generator.successTitle,
          message: t.generator.successDescription,
          action: {
            label: t.generator.viewInGallery,
            href: `/gallery/${firstBanner.id}/edit`,
          },
        })
      } else {
        addNotification({
          type: "success",
          title: t.generator.successTitle,
          message: t.generator.successDescription,
        })
      }
      onSuccess?.()
    }
  }, [
    data?.banners,
    isLoading,
    addNotification,
    onSuccess,
    t.generator.successTitle,
    t.generator.successDescription,
    t.generator.viewInGallery,
  ])

  return (
    <form onSubmit={handleSubmit} className="space-y-8">
      {/* Description - main input */}
      <div>
        <div className="flex justify-between items-baseline mb-3">
          <label htmlFor="description" className="text-base font-medium text-white">
            {t.generator.descriptionLabel}
          </label>
          <span className="text-sm text-zinc-500 tabular-nums">
            {charCount}/{maxChars}
          </span>
        </div>
        <textarea
          ref={textareaRef}
          id="description"
          name="description"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder={t.generator.descriptionPlaceholder}
          maxLength={maxChars}
          rows={4}
          autoComplete="off"
          className="w-full bg-zinc-800 border border-zinc-700 rounded-xl p-4 text-white text-base placeholder:text-zinc-500 focus-visible:outline-none focus-visible:border-purple-500 focus-visible:ring-1 focus-visible:ring-purple-500 resize-none transition-colors"
        />
        {!isValid && description.length > 0 && (
          <p className="mt-2 text-sm text-amber-500">{t.generator.minCharsHint}</p>
        )}
      </div>

      {/* Banner text */}
      <div>
        <label htmlFor="bannerText" className="block text-base font-medium text-white mb-3">
          {t.generator.textLabel}
        </label>
        <input
          id="bannerText"
          name="bannerText"
          type="text"
          value={bannerText}
          onChange={(e) => setBannerText(e.target.value)}
          placeholder={t.generator.textPlaceholder}
          maxLength={200}
          autoComplete="off"
          className="w-full bg-zinc-800 border border-zinc-700 rounded-xl px-4 py-3.5 text-white text-base placeholder:text-zinc-500 focus-visible:outline-none focus-visible:border-purple-500 focus-visible:ring-1 focus-visible:ring-purple-500 transition-colors"
        />
      </div>

      {/* Style selection */}
      <fieldset>
        <legend className="block text-base font-medium text-white mb-3">
          {t.generator.styleLabel}
        </legend>
        {profilesLoading ? (
          <div className="flex items-center gap-2 text-zinc-400" aria-live="polite">
            <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
            {t.common.loading}
          </div>
        ) : (
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
            {/* Custom prompt option - first in the list */}
            <button
              key={CUSTOM_STYLE_KEY}
              type="button"
              onClick={() => setSelectedStyle(CUSTOM_STYLE_KEY)}
              className={`text-left px-4 py-3 rounded-xl transition-[background-color,border-color] duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500 ${
                selectedStyle === CUSTOM_STYLE_KEY
                  ? "bg-gradient-to-r from-purple-600 to-pink-600 text-white"
                  : "bg-zinc-800 border border-zinc-700 text-zinc-300 hover:bg-zinc-700"
              }`}
            >
              <div className="font-medium text-sm">{t.generator.customStyleName}</div>
              <div className="text-xs opacity-70 truncate mt-0.5">
                {t.generator.customStyleEnergy}
              </div>
            </button>
            {/* Style profiles */}
            {profiles.map((profile) => (
              <button
                key={profile.key}
                type="button"
                onClick={() => setSelectedStyle(profile.key)}
                className={`text-left px-4 py-3 rounded-xl transition-[background-color,border-color] duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500 ${
                  selectedStyle === profile.key
                    ? "bg-purple-600 text-white"
                    : "bg-zinc-800 border border-zinc-700 text-zinc-300 hover:bg-zinc-700"
                }`}
              >
                <div className="font-medium text-sm">{profile.name}</div>
                <div className="text-xs opacity-70 truncate mt-0.5">{profile.energy}</div>
              </button>
            ))}
          </div>
        )}
      </fieldset>

      {/* Variants */}
      <fieldset>
        <legend className="block text-base font-medium text-white mb-3">
          {t.generator.variantsLabel}
        </legend>
        <div className="flex gap-2 max-w-xs">
          {VARIANT_OPTIONS.map((count) => (
            <button
              key={count}
              type="button"
              onClick={() => setSelectedVariantCount(count)}
              className={`flex-1 py-3 text-lg font-bold tabular-nums rounded-xl transition-[background-color,border-color] duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500 ${
                selectedVariantCount === count
                  ? "bg-purple-600 text-white"
                  : "bg-zinc-800 border border-zinc-700 text-zinc-400 hover:bg-zinc-700"
              }`}
            >
              {count}
            </button>
          ))}
        </div>
      </fieldset>

      {/* Reference image */}
      <div>
        <label className="block text-base font-medium text-white mb-3">
          {t.generator.referenceImageLabel}
          <span className="text-zinc-500 font-normal ml-2 text-sm">({t.generator.optional})</span>
        </label>
        {referencePreview ? (
          <div className="relative inline-block group">
            <img
              src={referencePreview}
              alt="Reference"
              width={128}
              height={128}
              className="h-32 w-auto rounded-xl object-contain border border-zinc-700"
            />
            <button
              type="button"
              onClick={clearReferenceImage}
              className="absolute -right-3 -top-3 p-2 bg-zinc-800 border border-zinc-700 text-zinc-400 hover:bg-red-600 hover:border-red-600 hover:text-white rounded-full transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500"
              aria-label={t.generator.removeImage}
            >
              <X className="h-4 w-4" aria-hidden="true" />
            </button>
          </div>
        ) : (
          <button
            type="button"
            onDrop={handleFileDrop}
            onDragOver={(e) => {
              e.preventDefault()
              setIsDragOver(true)
            }}
            onDragLeave={() => setIsDragOver(false)}
            onClick={() => fileInputRef.current?.click()}
            className={`flex w-full cursor-pointer flex-col items-center justify-center gap-3 rounded-xl p-8 border-2 border-dashed transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500 ${
              isDragOver
                ? "border-purple-500 bg-purple-500/10"
                : "border-zinc-700 bg-zinc-800/50 hover:border-zinc-600"
            }`}
          >
            <ImagePlus
              className={`h-8 w-8 ${isDragOver ? "text-purple-400" : "text-zinc-500"}`}
              aria-hidden="true"
            />
            <span className={`text-sm ${isDragOver ? "text-purple-400" : "text-zinc-400"}`}>
              {t.generator.referenceImageHint}
            </span>
          </button>
        )}
        <input
          ref={fileInputRef}
          type="file"
          accept="image/*"
          onChange={handleFileChange}
          className="hidden"
          aria-label={t.generator.referenceImageLabel}
        />
      </div>

      {/* Error */}
      {error && (
        <div
          role="alert"
          aria-live="assertive"
          className="flex items-start gap-4 p-5 bg-red-500/10 border border-red-500/30 rounded-xl"
        >
          <AlertCircle className="h-6 w-6 text-red-400 flex-shrink-0" aria-hidden="true" />
          <div>
            <p className="text-base font-medium text-red-400">{t.generator.errorTitle}</p>
            <p className="text-sm text-red-300/80 mt-1">{error.message}</p>
          </div>
        </div>
      )}

      {/* Loading */}
      {isLoading && (
        <output
          className="block p-5 bg-zinc-800 border border-zinc-700 rounded-xl"
          aria-live="polite"
          aria-busy="true"
        >
          <div className="flex items-center gap-3 mb-4">
            <Sparkles className="h-6 w-6 text-purple-400 animate-pulse" aria-hidden="true" />
            <p className="text-base font-medium text-white">{t.generator.generatingBanners}</p>
          </div>
          <ProgressBar progress={progress} showLabel size="md" />
        </output>
      )}

      {/* Submit */}
      <button
        type="submit"
        disabled={!isValid || isLoading}
        className={`w-full py-4 font-semibold text-lg rounded-xl transition-colors duration-200 flex items-center justify-center gap-3 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500 focus-visible:ring-offset-2 focus-visible:ring-offset-zinc-900 ${
          isValid && !isLoading
            ? "bg-purple-600 text-white hover:bg-purple-500 active:scale-[0.98]"
            : "bg-zinc-800 text-zinc-500 cursor-not-allowed"
        }`}
      >
        {isLoading ? (
          <>
            <Loader2 className="h-6 w-6 animate-spin" aria-hidden="true" />
            {t.generator.generating}
          </>
        ) : (
          <>
            {t.generator.generateButton}
            <ArrowRight className="h-6 w-6" aria-hidden="true" />
          </>
        )}
      </button>
    </form>
  )
}
