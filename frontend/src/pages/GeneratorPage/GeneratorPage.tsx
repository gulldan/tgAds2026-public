import { AnimatePresence, motion, useReducedMotion } from "framer-motion"
import { X } from "lucide-react"
import { useCallback, useEffect, useRef, useState } from "react"
import { useDocumentTitle } from "@/hooks"
import { useI18n } from "@/i18n"
import { GeneratorForm } from "./GeneratorForm"

// Onboarding steps with image paths
const onboardingSteps = [
  {
    image: "/onboarding/step-1.png",
    titleKey: "onboardingStep1Title" as const,
    descKey: "onboardingStep1Desc" as const,
  },
  {
    image: "/onboarding/step-2.png",
    titleKey: "onboardingStep2Title" as const,
    descKey: "onboardingStep2Desc" as const,
  },
  {
    image: "/onboarding/step-3.png",
    titleKey: "onboardingStep3Title" as const,
    descKey: "onboardingStep3Desc" as const,
  },
]

/**
 * Generator page with progressive disclosure:
 * - Initially shows hero text with teaser input aligned to "БАННЕРЫ"
 * - On click, form appears in center then slides left, revealing onboarding
 */
export function GeneratorPage() {
  const { t } = useI18n()
  useDocumentTitle(t.nav.generator)
  const [isExpanded, setIsExpanded] = useState(false)
  const [showOnboarding, setShowOnboarding] = useState(false)
  const modalRef = useRef<HTMLDivElement>(null)
  const shouldReduceMotion = useReducedMotion()

  const handleTeaserClick = useCallback(() => {
    setIsExpanded(true)
    // Delay onboarding reveal for the slide animation
    if (!shouldReduceMotion) {
      setTimeout(() => setShowOnboarding(true), 400)
    } else {
      setShowOnboarding(true)
    }
  }, [shouldReduceMotion])

  const handleClose = useCallback(() => {
    setShowOnboarding(false)
    setIsExpanded(false)
  }, [])

  // Close on click outside
  useEffect(() => {
    if (!isExpanded) return

    const handleClickOutside = (e: MouseEvent) => {
      if (modalRef.current && !modalRef.current.contains(e.target as Node)) {
        handleClose()
      }
    }

    const timer = setTimeout(() => {
      document.addEventListener("mousedown", handleClickOutside)
    }, 100)

    return () => {
      clearTimeout(timer)
      document.removeEventListener("mousedown", handleClickOutside)
    }
  }, [isExpanded, handleClose])

  // Close on Escape key
  useEffect(() => {
    if (!isExpanded) return

    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === "Escape") handleClose()
    }

    document.addEventListener("keydown", handleEscape)
    return () => document.removeEventListener("keydown", handleEscape)
  }, [isExpanded, handleClose])

  return (
    <div className="relative min-h-screen pt-20">
      {/* Hero section */}
      <section
        className="mx-auto max-w-[1400px] px-6 py-12 lg:px-12 lg:py-24"
        aria-labelledby="generator-heading"
      >
        <div className="grid gap-8 lg:grid-cols-12 lg:gap-12 items-start">
          {/* Left side - Hero text */}
          <div className="lg:col-span-7">
            <h1
              id="generator-heading"
              className="text-6xl font-black tracking-tighter text-white sm:text-8xl lg:text-9xl leading-[0.85]"
            >
              {t.generator.heroTitle1}
              <br />
              <span className="text-zinc-800">{t.generator.heroTitle2}</span>
              <br />
              {t.generator.heroTitle3}
            </h1>

            <p className="mt-12 text-xl leading-relaxed text-zinc-400 font-light border-l border-purple-600 pl-6 max-w-xl">
              {t.generator.heroDescription}
            </p>
          </div>

          {/* Right side - Teaser aligned with "БАННЕРЫ" */}
          <div className="lg:col-span-5 lg:mt-[13.6rem] flex items-start justify-start">
            <AnimatePresence>
              {!isExpanded && (
                <motion.button
                  type="button"
                  onClick={handleTeaserClick}
                  initial={shouldReduceMotion ? { opacity: 0 } : { opacity: 0, y: 150 }}
                  animate={shouldReduceMotion ? { opacity: 1 } : { opacity: 1, y: 0 }}
                  exit={shouldReduceMotion ? { opacity: 0 } : { opacity: 0, scale: 0.95 }}
                  transition={{ duration: shouldReduceMotion ? 0.1 : 0.7, ease: [0.16, 1, 0.3, 1] }}
                  className="max-w-[280px] text-left focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500 rounded-2xl"
                >
                  {/* Teaser - tall and narrow */}
                  <div className="bg-zinc-800 hover:bg-zinc-700 rounded-2xl px-5 py-6 min-h-[8rem] transition-colors duration-300 hover:ring-2 hover:ring-purple-500/50 flex items-center justify-center">
                    <span className="text-zinc-500 text-3xl font-medium">
                      {t.generator.teaserPlaceholder}
                    </span>
                  </div>
                </motion.button>
              )}
            </AnimatePresence>
          </div>
        </div>
      </section>

      {/* Expanded form modal with onboarding */}
      <AnimatePresence>
        {isExpanded && (
          <>
            {/* Backdrop */}
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              transition={{ duration: shouldReduceMotion ? 0.1 : 0.2 }}
              className="fixed inset-0 bg-black/90 backdrop-blur-md z-40"
              aria-hidden="true"
            />

            {/* Content container - form + onboarding */}
            <motion.div
              role="dialog"
              aria-modal="true"
              aria-labelledby="generator-form-title"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              transition={{ duration: shouldReduceMotion ? 0.1 : 0.3 }}
              className="fixed inset-0 z-50 overflow-y-auto"
            >
              <div className="min-h-full flex items-center justify-center p-4 py-12">
                <div
                  ref={modalRef}
                  className="relative flex gap-6 items-stretch max-w-5xl w-full justify-center"
                >
                  {/* Form card - animates from center to left */}
                  <motion.div
                    initial={shouldReduceMotion ? { opacity: 0 } : { opacity: 0, x: 0, y: 40 }}
                    animate={
                      shouldReduceMotion
                        ? { opacity: 1 }
                        : {
                            opacity: 1,
                            x: showOnboarding ? 0 : 100,
                            y: 0,
                          }
                    }
                    exit={shouldReduceMotion ? { opacity: 0 } : { opacity: 0, y: 40 }}
                    transition={{
                      duration: shouldReduceMotion ? 0.1 : 0.5,
                      ease: [0.16, 1, 0.3, 1],
                    }}
                    className="relative w-full max-w-2xl flex-shrink-0"
                  >
                    {/* Close button */}
                    <button
                      type="button"
                      onClick={handleClose}
                      className="absolute -top-14 right-0 p-3 text-zinc-500 hover:text-white transition-colors rounded-full hover:bg-white/10 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-purple-500"
                      aria-label={t.common.close}
                    >
                      <X className="h-7 w-7" />
                    </button>

                    {/* Form card */}
                    <div className="bg-zinc-900 rounded-3xl p-8 shadow-2xl border border-zinc-800">
                      <GeneratorForm onSuccess={handleClose} autoFocus />
                    </div>
                  </motion.div>

                  {/* Onboarding panel - clean cards with images */}
                  <AnimatePresence>
                    {showOnboarding && (
                      <motion.div
                        initial={shouldReduceMotion ? { opacity: 0 } : { opacity: 0, x: 40 }}
                        animate={shouldReduceMotion ? { opacity: 1 } : { opacity: 1, x: 0 }}
                        exit={shouldReduceMotion ? { opacity: 0 } : { opacity: 0, x: 40 }}
                        transition={{
                          duration: shouldReduceMotion ? 0.1 : 0.4,
                          ease: [0.16, 1, 0.3, 1] as const,
                        }}
                        className="hidden lg:flex lg:flex-col w-72 flex-shrink-0 gap-3"
                      >
                        {onboardingSteps.map((step, index) => (
                          <motion.div
                            key={step.titleKey}
                            initial={shouldReduceMotion ? { opacity: 0 } : { opacity: 0, y: 20 }}
                            animate={shouldReduceMotion ? { opacity: 1 } : { opacity: 1, y: 0 }}
                            transition={{
                              duration: shouldReduceMotion ? 0.1 : 0.4,
                              delay: shouldReduceMotion ? 0 : 0.2 + index * 0.15,
                              ease: [0.16, 1, 0.3, 1] as const,
                            }}
                            className="flex-1 group flex flex-col"
                          >
                            {/* Image container - fills available height */}
                            <div className="relative rounded-xl overflow-hidden bg-zinc-800/50 border border-zinc-700/50 flex-1 min-h-[120px]">
                              <img
                                src={step.image}
                                alt={t.generator[step.titleKey]}
                                className="w-full h-full object-cover object-center"
                                onError={(e) => {
                                  e.currentTarget.style.display = "none"
                                  e.currentTarget.nextElementSibling?.classList.remove("hidden")
                                }}
                              />
                              {/* Placeholder shown if image fails */}
                              <div className="hidden w-full h-full bg-gradient-to-br from-purple-900/30 to-zinc-900 flex items-center justify-center">
                                <span className="text-4xl font-bold text-purple-500/30">
                                  {index + 1}
                                </span>
                              </div>
                              {/* Step number badge */}
                              <span className="absolute top-2 left-2 w-6 h-6 rounded-full bg-purple-600 text-white text-xs font-bold flex items-center justify-center shadow-lg">
                                {index + 1}
                              </span>
                            </div>

                            {/* Text */}
                            <h4 className="text-sm font-medium text-white mt-2">
                              {t.generator[step.titleKey]}
                            </h4>
                            <p className="text-xs text-zinc-500">{t.generator[step.descKey]}</p>
                          </motion.div>
                        ))}
                      </motion.div>
                    )}
                  </AnimatePresence>
                </div>
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>
    </div>
  )
}
