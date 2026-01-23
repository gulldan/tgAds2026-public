import { Plus, Trash2 } from "lucide-react"
import { useState } from "react"
import { useStyleProfiles } from "@/api/hooks"
import type { StyleProfile, StyleProfileCreate } from "@/api/types"
import { Button } from "@/components/ui/Button"
import { Input } from "@/components/ui/Input"
import { Textarea } from "@/components/ui/Textarea"
import { useDocumentTitle } from "@/hooks"
import { useI18n } from "@/i18n"

interface StyleProfileFormProps {
  profile: StyleProfile
  onSave: (profile: StyleProfileCreate) => Promise<void>
  onReset: () => Promise<void>
  onDelete?: () => Promise<void>
  isUpdating: boolean
}

function StyleProfileForm({
  profile,
  onSave,
  onReset,
  onDelete,
  isUpdating,
}: StyleProfileFormProps) {
  const { t } = useI18n()
  const [formData, setFormData] = useState<StyleProfileCreate>({
    key: profile.key,
    name: profile.name,
    energy: profile.energy,
    art_direction: profile.art_direction,
    camera: profile.camera,
    lighting: profile.lighting,
    grade: profile.grade,
    texture: profile.texture,
    composition: profile.composition,
    graphics: profile.graphics,
  })
  const [isDirty, setIsDirty] = useState(false)

  const handleChange = (field: keyof StyleProfileCreate, value: string) => {
    setFormData((prev) => ({ ...prev, [field]: value }))
    setIsDirty(true)
  }

  const handleSave = async () => {
    await onSave(formData)
    setIsDirty(false)
  }

  const handleReset = async () => {
    await onReset()
    setIsDirty(false)
  }

  const fields: {
    key: keyof StyleProfileCreate
    labelKey: keyof typeof t.settings
    multiline: boolean
  }[] = [
    { key: "name", labelKey: "name", multiline: false },
    { key: "energy", labelKey: "energy", multiline: false },
    { key: "art_direction", labelKey: "artDirection", multiline: true },
    { key: "camera", labelKey: "camera", multiline: true },
    { key: "lighting", labelKey: "lighting", multiline: true },
    { key: "grade", labelKey: "grade", multiline: true },
    { key: "texture", labelKey: "texture", multiline: true },
    { key: "composition", labelKey: "composition", multiline: true },
    { key: "graphics", labelKey: "graphics", multiline: true },
  ]

  return (
    <div className="space-y-4">
      {fields.map(({ key, labelKey, multiline }) => (
        <div key={key}>
          <label htmlFor={`field-${key}`} className="block text-sm font-medium text-zinc-300 mb-1">
            {t.settings[labelKey]}
          </label>
          {multiline ? (
            <Textarea
              id={`field-${key}`}
              value={formData[key]}
              onChange={(e) => handleChange(key, e.target.value)}
              rows={3}
              className="w-full"
            />
          ) : (
            <Input
              id={`field-${key}`}
              value={formData[key]}
              onChange={(e) => handleChange(key, e.target.value)}
              className="w-full"
            />
          )}
        </div>
      ))}

      <div className="flex gap-3 pt-4">
        <Button onClick={handleSave} disabled={!isDirty || isUpdating} variant="primary">
          {isUpdating ? `${t.settings.save}...` : t.settings.save}
        </Button>
        {profile.is_default && (
          <Button onClick={handleReset} disabled={isUpdating} variant="secondary">
            {t.settings.reset}
          </Button>
        )}
        {onDelete && !profile.is_default && (
          <Button
            onClick={async () => {
              if (window.confirm(t.settings.deleteConfirm)) {
                await onDelete()
              }
            }}
            disabled={isUpdating}
            variant="secondary"
            className="text-red-400 hover:text-red-300 hover:bg-red-500/10"
          >
            <Trash2 className="h-4 w-4 mr-2" />
            {t.settings.deleteProfile}
          </Button>
        )}
      </div>
    </div>
  )
}

export function SettingsPage() {
  const { t } = useI18n()
  useDocumentTitle(t.nav.settings)
  const {
    profiles,
    isLoading,
    error,
    createProfile,
    updateProfile,
    deleteProfile,
    resetProfile,
    isUpdating,
  } = useStyleProfiles()
  const [selectedKey, setSelectedKey] = useState<string | null>(null)
  const [isCreating, setIsCreating] = useState(false)
  const [newProfileKey, setNewProfileKey] = useState("")

  const selectedProfile = profiles.find((p) => p.key === selectedKey)

  const handleSave = async (profile: StyleProfileCreate) => {
    await updateProfile(profile)
  }

  const handleReset = async () => {
    if (selectedKey) {
      await resetProfile(selectedKey)
    }
  }

  const handleDelete = async () => {
    if (selectedKey) {
      const success = await deleteProfile(selectedKey)
      if (success) {
        setSelectedKey(null)
      }
    }
  }

  const handleCreateProfile = async () => {
    const key = newProfileKey.trim().toLowerCase().replace(/\s+/g, "_")
    if (!key) return

    const newProfile: StyleProfileCreate = {
      key,
      name: t.settings.customProfile,
      energy: "",
      art_direction: "",
      camera: "",
      lighting: "",
      grade: "",
      texture: "",
      composition: "",
      graphics: "",
    }

    const created = await createProfile(newProfile)
    if (created) {
      setSelectedKey(key)
      setIsCreating(false)
      setNewProfileKey("")
    }
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-black pt-20">
        <main className="mx-auto max-w-[1400px] px-6 py-12 lg:px-12 lg:py-24">
          <div className="text-center text-zinc-400 py-20">{t.settings.loading}</div>
        </main>
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen bg-black pt-20">
        <main className="mx-auto max-w-[1400px] px-6 py-12 lg:px-12 lg:py-24">
          <div className="text-center text-red-400 py-20">
            {t.settings.error}: {error.message}
          </div>
        </main>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-black pt-20">
      <main className="mx-auto max-w-[1400px] px-6 py-12 lg:px-12 lg:py-24">
        <h1 className="text-6xl font-black tracking-tighter text-white sm:text-8xl lg:text-9xl leading-[0.85] mb-16">
          {t.settings.title}
        </h1>

        <div className="grid grid-cols-12 gap-6 lg:gap-8">
          {/* Profile list */}
          <div className="col-span-12 lg:col-span-4">
            <div className="bg-zinc-900/50 rounded-xl p-5 border border-zinc-800/50">
              <h2 className="text-lg font-semibold text-white mb-4">{t.settings.profilesTitle}</h2>
              <div className="space-y-2" role="listbox" aria-label={t.settings.profilesTitle}>
                {profiles.map((profile) => (
                  <button
                    key={profile.key}
                    type="button"
                    role="option"
                    aria-selected={selectedKey === profile.key}
                    onClick={() => {
                      setSelectedKey(profile.key)
                      setIsCreating(false)
                    }}
                    className={`w-full text-left px-4 py-3 rounded-lg transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500 ${
                      selectedKey === profile.key
                        ? "bg-purple-600 text-white"
                        : "bg-zinc-800 text-zinc-300 hover:bg-zinc-700"
                    }`}
                  >
                    <div className="flex items-center gap-2">
                      <span className="font-medium">{profile.name}</span>
                      {!profile.is_default && (
                        <span className="text-[10px] bg-zinc-700 text-zinc-400 px-1.5 py-0.5 rounded">
                          {t.settings.custom}
                        </span>
                      )}
                    </div>
                    <div className="text-sm opacity-70 truncate">{profile.energy}</div>
                  </button>
                ))}

                {/* Create custom style button */}
                {isCreating ? (
                  <div className="p-3 bg-zinc-800 rounded-lg space-y-3">
                    <Input
                      value={newProfileKey}
                      onChange={(e) => setNewProfileKey(e.target.value)}
                      placeholder={t.settings.customKey}
                      className="w-full"
                      autoFocus
                    />
                    <p className="text-[11px] text-zinc-500">{t.settings.customKeyHint}</p>
                    <div className="flex gap-2">
                      <Button
                        onClick={handleCreateProfile}
                        disabled={!newProfileKey.trim() || isUpdating}
                        variant="primary"
                        size="sm"
                      >
                        {t.common.save}
                      </Button>
                      <Button
                        onClick={() => {
                          setIsCreating(false)
                          setNewProfileKey("")
                        }}
                        variant="secondary"
                        size="sm"
                      >
                        {t.common.cancel}
                      </Button>
                    </div>
                  </div>
                ) : (
                  <button
                    type="button"
                    onClick={() => setIsCreating(true)}
                    className="w-full flex items-center justify-center gap-2 px-4 py-3 rounded-lg border-2 border-dashed border-zinc-700 text-zinc-400 hover:border-purple-500 hover:text-purple-400 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500"
                  >
                    <Plus className="h-4 w-4" />
                    <span className="text-sm font-medium">{t.settings.createCustom}</span>
                  </button>
                )}
              </div>
            </div>
          </div>

          {/* Profile editor */}
          <div className="col-span-12 lg:col-span-8">
            <div className="bg-zinc-900/50 rounded-xl p-6 border border-zinc-800/50">
              {selectedProfile ? (
                <>
                  <div className="flex items-center justify-between mb-6">
                    <h2 className="text-xl font-semibold text-white">{selectedProfile.name}</h2>
                    <span className="text-xs bg-zinc-800 text-zinc-400 px-2 py-1 rounded">
                      {selectedProfile.is_default ? t.settings.default : t.settings.custom}
                    </span>
                  </div>
                  <StyleProfileForm
                    key={selectedProfile.key}
                    profile={selectedProfile}
                    onSave={handleSave}
                    onReset={handleReset}
                    onDelete={handleDelete}
                    isUpdating={isUpdating}
                  />
                </>
              ) : (
                <div className="text-center text-zinc-500 py-20">{t.settings.selectProfile}</div>
              )}
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}
