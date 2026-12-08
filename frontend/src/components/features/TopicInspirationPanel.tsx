import { useState } from 'react'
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
  thumbUrl?: string
  trendCopyMode?: string | null
}

const ORDER: SectionKey[] = ['brand', 'search', 'audience', 'angle']

const LABEL_KEY: Record<SectionKey, string> = {
  brand: 'inspiration.sectionBrand',
  search: 'inspiration.sectionSearch',
  audience: 'inspiration.sectionAudience',
  angle: 'inspiration.sectionAngle',
}

export default function TopicInspirationPanel({
  topicId,
  language,
  thumbUrl,
  trendCopyMode,
}: Props) {
  const { t } = useTranslation()
  const [loading, setLoading] = useState(false)
  const [hold, setHold] = useState(false)
  const [sections, setSections] = useState<Record<string, Section> | null>(null)

  const load = async () => {
    setLoading(true)
    setHold(false)
    try {
      const res = await topicsAPI.editorialAnalysis(topicId, language)
      if (res?.status === 'ok' && res.analysis?.sections) {
        setSections(res.analysis.sections)
      } else {
        setHold(true)
      }
    } catch {
      setHold(true)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section
      className="bg-white dark:bg-gray-800 rounded-2xl border border-gray-100 dark:border-gray-800 shadow-sm p-5 sm:p-6 space-y-4"
      data-testid="section-topic-inspiration"
    >
      {!sections && !loading && (
        <button
          type="button"
          onClick={load}
          data-testid="btn-topic-inspiration-load"
          className="min-h-[44px] px-4 py-2 rounded-lg bg-primary/10 text-primary font-sans text-sm font-medium hover:bg-primary/15"
        >
          {t('inspiration.loadAnalysis')}
        </button>
      )}
      {loading && (
        <p className="text-sm text-gray-500 font-sans" data-testid="text-topic-inspiration-loading">
          {t('inspiration.loading')}
        </p>
      )}
      {hold && (
        <p className="text-sm text-gray-500 font-sans" data-testid="text-topic-inspiration-hold">
          {t('inspiration.hold')}
        </p>
      )}
      {trendCopyMode === 'hold_no_evidence' && (
        <p className="text-xs text-gray-400 font-sans" data-testid="text-topic-inspiration-pending-trends">
          {t('inspiration.pendingTrends')}
        </p>
      )}
      {sections &&
        ORDER.map((key) => {
          const sec = sections[key]
          if (!sec) return null
          return (
            <div
              key={key}
              className="grid grid-cols-1 sm:grid-cols-[72px_1fr] gap-3 items-start border-t border-gray-100 dark:border-gray-700/50 pt-4 first:border-0 first:pt-0"
              data-testid={`block-inspiration-${key}`}
            >
              <div className="w-[72px] h-[72px] rounded-xl overflow-hidden bg-gray-100 dark:bg-gray-900 shrink-0">
                {thumbUrl ? (
                  <img src={thumbUrl} alt="" className="w-full h-full object-cover object-top" />
                ) : (
                  <div className="w-full h-full bg-primary/5" />
                )}
              </div>
              <div className="min-w-0 space-y-1.5">
                <h3 className="font-display text-base font-semibold text-gray-900 dark:text-white">
                  {sec.title || t(LABEL_KEY[key])}
                </h3>
                <p className="text-sm text-gray-700 dark:text-gray-300 font-sans leading-relaxed">
                  {sec.lead}
                </p>
                <ul className="list-disc pl-5 space-y-1 text-sm text-gray-700 dark:text-gray-300 font-sans">
                  {(sec.bullets || []).slice(0, 5).map((b, i) => (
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
