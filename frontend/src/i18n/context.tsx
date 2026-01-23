import type { ReactNode } from "react"
import { createContext, useCallback, useContext, useMemo, useState } from "react"
import { LANGUAGES, type Language, type Translations, translations } from "./translations"

interface I18nContextValue {
  language: Language
  t: Translations
  setLanguage: (lang: Language) => void
  cycleLanguage: () => void
}

const I18nContext = createContext<I18nContextValue | null>(null)

const STORAGE_KEY = "bannergen-language"

function getInitialLanguage(): Language {
  if (typeof window === "undefined") return "ru"
  try {
    const stored = localStorage.getItem(STORAGE_KEY)
    if (stored && LANGUAGES.includes(stored as Language)) {
      return stored as Language
    }
  } catch {
    // localStorage not available (e.g., in tests)
  }
  return "ru"
}

export function I18nProvider({ children }: { children: ReactNode }) {
  const [language, setLanguageState] = useState<Language>(getInitialLanguage)

  const setLanguage = useCallback((lang: Language) => {
    setLanguageState(lang)
    try {
      localStorage.setItem(STORAGE_KEY, lang)
    } catch {
      // localStorage not available
    }
  }, [])

  const cycleLanguage = useCallback(() => {
    setLanguageState((current) => {
      const currentIndex = LANGUAGES.indexOf(current)
      const nextIndex = (currentIndex + 1) % LANGUAGES.length
      const next = LANGUAGES[nextIndex] ?? "ru"
      try {
        localStorage.setItem(STORAGE_KEY, next)
      } catch {
        // localStorage not available
      }
      return next
    })
  }, [])

  const t = useMemo(() => translations[language], [language])

  const value = useMemo(
    () => ({ language, t, setLanguage, cycleLanguage }),
    [language, t, setLanguage, cycleLanguage],
  )

  return <I18nContext.Provider value={value}>{children}</I18nContext.Provider>
}

export function useI18n(): I18nContextValue {
  const context = useContext(I18nContext)
  if (!context) {
    throw new Error("useI18n must be used within I18nProvider")
  }
  return context
}
