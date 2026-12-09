import { useEffect, useState } from 'react'
import { Tag, Search, Users, Sparkles } from 'lucide-react'
import { useTranslation } from '@/i18n'
import { topicsAPI } from '@/api/topics'

type SectionKey = 'brand' | 'search' | 'audience' | 'angle'

type Section = {
  title: string
  lead: string
  bullets: string[]
}

type Props = {
  topicId: string
  language: string
  trendCopyMode?: string | null
}

const ORDER: SectionKey[] = ['brand', 'search', 'audience', 'angle']

const LABEL_KEY: Record<SectionKey, string> = {
  brand: 'inspiration.sectionBrand',
  search: 'inspiration.sectionSearch',
  audience: 'inspiration.sectionAudience',
  angle: 'inspiration.sectionAngle',
}

const ICONS = {
  brand: Tag,
  search: Search,
  audience: Users,
  angle: Sparkles,
} as const

export default function TopicInspirationPanel({
  topicId,
  language,
  trendCopyMode,
}: Props) {
  const { t } = useTranslation()
  const [loading, setLoading] = useState(false)
  const [hold, setHold] = useState(false)
  const [holdReason, setHoldReason] = useState<string | null>(null)
  const [sections, setSections] = useState<Record<string, Section> | null>(null)
  const [loadedLang, setLoadedLang] = useState<string | null>(null)

  useEffect(() => {
    if (!topicId || !language) return
    let cancelled = false
    // Clear previous language body immediately so UI never shows mixed languages.
    setSections(null)
    setHold(false)
    setHoldReason(null)
    setLoadedLang(null)
    setLoading(true)

    const run = async () => {
      try {
        // Cache-only read keyed by system UI language (no live LLM on open).
        const res = await topicsAPI.editorialAnalysis(topicId, language)
        if (cancelled) return
        if (res?.status === 'ok' && res.analysis?.sections) {
          setSections(res.analysis.sections)
          setLoadedLang(language)
        } else {
          setHold(true)
          setHoldReason(res?.reason || 'hold')
        }
      } catch {
        if (!cancelled) {
          setHold(true)
          setHoldReason('hold')
        }
      } finally {
        if (!cancelled) setLoading(false)
      }
    }
    void run()
    return () => {
      cancelled = true
    }
  }, [topicId, language])

  const showSections = sections && loadedLang === language

  return (
    <section
      className="bg-white dark:bg-gray-800 rounded-2xl border border-gray-100 dark:border-gray-800 shadow-sm p-4 sm:p-5 lg:p-6 space-y-4 sm:space-y-5 w-full min-w-0"
      data-testid="section-topic-inspiration"
    >
      {loading && (
        <p className="text-sm text-gray-500 font-sans" data-testid="text-topic-inspiration-loading">
          {t('inspiration.loading')}
        </p>
      )}
      {hold && !loading && (
        <p className="text-sm text-gray-500 font-sans" data-testid="text-topic-inspiration-hold">
          {holdReason === 'editorial_pregen_pending'
            ? t('inspiration.pregenPending')
            : t('inspiration.hold')}
        </p>
      )}
      {trendCopyMode === 'hold_no_evidence' && (
        <p className="text-xs text-gray-400 font-sans" data-testid="text-topic-inspiration-pending-trends">
          {t('inspiration.pendingTrends')}
        </p>
      )}
      {showSections &&
        ORDER.map((key) => {
          const sec = sections[key]
          if (!sec) return null
          const Icon = ICONS[key]
          return (
            <div
              key={key}
              className="w-full min-w-0 space-y-2.5 sm:space-y-3"
              data-testid={`block-inspiration-${key}`}
            >
              <div className="flex items-center justify-between gap-3 w-full min-w-0 rounded-full bg-primary px-4 sm:px-5 py-2.5 sm:py-3 shadow-sm">
                <span className="min-w-0 flex-1 font-sans text-xs sm:text-sm font-semibold tracking-wide text-white break-words">
                  {t(LABEL_KEY[key])}
                </span>
                <span
                  className="shrink-0 inline-flex h-8 w-8 sm:h-9 sm:w-9 items-center justify-center rounded-full border border-white/80 text-white"
                  aria-hidden
                >
                  <Icon className="h-3.5 w-3.5 sm:h-4 sm:w-4" strokeWidth={2} />
                </span>
              </div>
              <div className="min-w-0 space-y-1.5 px-0.5 sm:px-1">
                {sec.title ? (
                  <h3 className="font-display text-base sm:text-lg font-semibold text-gray-900 dark:text-white break-words">
                    {sec.title}
                  </h3>
                ) : null}
                <p className="text-sm sm:text-base text-gray-700 dark:text-gray-300 font-sans leading-relaxed break-words">
                  {sec.lead}
                </p>
                <ul className="list-disc pl-5 space-y-1 text-sm sm:text-base text-gray-700 dark:text-gray-300 font-sans break-words">
                  {(sec.bullets || []).slice(0, 3).map((b, i) => (
                    <li key={i}>{b}</li>
                  ))}
                </ul>
              </div>
            </div>
          )
        })}
    </section>
  )
}
