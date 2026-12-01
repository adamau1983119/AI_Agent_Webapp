import { useEffect, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { topicsAPI } from '@/api/client'
import TopicCard from '@/components/ui/TopicCard'
import ConnectionErrorDisplay from '@/components/ui/ConnectionErrorDisplay'
import InfiniteTopicsList from '@/components/features/InfiniteTopicsList'
import { usePageTitle } from '@/hooks/usePageTitle'
import { useTranslation, languageOptions } from '@/i18n'
import PublicTourCoach from '@/components/tour/PublicTourCoach'
import FirstRunChoice from '@/components/dashboard/FirstRunChoice'
import { alterEgoApi } from '@/api/alterEgo'
import { useAuthStore } from '@/stores/authStore'
import { isAlterEgoOnboardingDone, ONBOARDING_PATH } from '@/lib/alterEgoRouting'
import {
  pickPublicTourTopic,
  readPublicTour,
  shouldForceSample,
  writePublicTour,
  type PublicTourState,
} from '@/lib/publicTour'
import {
  EXPECTED_DAILY_TOPICS,
  countTopicsForHktDay,
  dedupeTopicsByTitle,
  filterTopicsForHktDay,
  todayHktDateString,
} from '@/lib/topicDayHkt'

const FIRST_RUN_KEY = 'ae_first_run_choice'
type DashTab = 'all' | 'fashion' | 'food' | 'trend' | 'entertainment' | 'finance'
type DashCategory = 'fashion' | 'food' | 'trend' | 'entertainment' | 'finance'

/** 方案 C：收集語言固定 zh-TW（介面語系不影響產卡） */

function parseDashTab(raw: string | null): DashTab {
  if (raw === 'fashion' || raw === 'food' || raw === 'trend' || raw === 'entertainment' || raw === 'finance') return raw
  return 'all'
}

/**
 * Dashboard：全部＝五頻道今日各 6（Select shop）；分類 Tab 直接今日＋歷史，不跳 /topics。
 */
export default function Dashboard() {
  usePageTitle()
  const { t, language, setLanguage } = useTranslation()
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const tab = parseDashTab(searchParams.get('tab'))

  const todayHkt = todayHktDateString()
  const {
    data: topicsResponse,
    isLoading: topicsLoading,
    error: topicsError,
    refetch: refetchTopics,
  } = useQuery({
    queryKey: ['topics', language, todayHkt],
    queryFn: () =>
      topicsAPI.getTopics({ limit: 60, lang: language, date: todayHkt }),
    retry: false,
    staleTime: 30000,
    gcTime: 5 * 60 * 1000,
    refetchInterval: false,
    refetchOnWindowFocus: false,
    refetchOnMount: true,
  })

  const topics = topicsError ? [] : topicsResponse?.data || []
  const todayTopicsCount = countTopicsForHktDay(topics)
  const displayTopics = dedupeTopicsByTitle(filterTopicsForHktDay(topics))
  const seeAsNewUser = useAuthStore((s) => s.user?.role) === 'tester'
  const [tour, setTour] = useState<PublicTourState>(() => readPublicTour())
  const [showFirstRun, setShowFirstRun] = useState(seeAsNewUser)
  const forceSample = shouldForceSample(searchParams.toString())
  const tourPick = pickPublicTourTopic(displayTopics)

  useEffect(() => {
    // tester 可重看首跑；若已選 compose／channel 則不再強制蓋回，避免蓋掉 step 2
    if (seeAsNewUser) {
      if (!localStorage.getItem(FIRST_RUN_KEY)) setShowFirstRun(true)
      return
    }
    if (localStorage.getItem(FIRST_RUN_KEY)) return
    let cancelled = false
    alterEgoApi.getStatus().then((status) => {
      if (cancelled) return
      if (!isAlterEgoOnboardingDone(status?.dna_status)) setShowFirstRun(true)
    }).catch(() => {})
    return () => {
      cancelled = true
    }
  }, [seeAsNewUser])

  useEffect(() => {
    if (seeAsNewUser || showFirstRun) return
    // 已選「生成貼文」時禁止自動開 step 1（避免蓋掉 compose→step 2）
    if (localStorage.getItem(FIRST_RUN_KEY) === 'compose') return
    if (!tourPick) return
    if (!forceSample && (tour.status === 'skipped' || tour.status === 'done')) return
    if (tour.status === 'active' && tour.topicId) return
    const next: PublicTourState = { status: 'active', step: 1, topicId: tourPick.id }
    writePublicTour(next)
    setTour(next)
  }, [seeAsNewUser, tourPick, forceSample, tour.status, tour.topicId, showFirstRun])

  // 選「生成貼文」：主題晚到或曾被寫成 step 1 時，一律升到 step 2 並進詳情（含 tester）
  useEffect(() => {
    if (showFirstRun) return
    if (localStorage.getItem(FIRST_RUN_KEY) !== 'compose') return
    if (!tourPick) return
    if (tour.status === 'done' || tour.status === 'skipped') return
    if (tour.status === 'active' && tour.step >= 2 && tour.topicId === tourPick.id) return
    const next: PublicTourState = { status: 'active', step: 2, topicId: tourPick.id }
    writePublicTour(next)
    setTour(next)
    navigate(`/topics/${tourPick.id}`)
  }, [showFirstRun, tourPick, tour.status, tour.step, tour.topicId, navigate])

  const saveTour = (next: PublicTourState) => {
    writePublicTour(next)
    setTour(next)
  }

  useEffect(() => {
    if (tour.status !== 'active' || tour.step !== 1 || !tour.topicId) return
    const el = document.querySelector('[data-testid="card-tour-public-target"]')
    el?.scrollIntoView({ behavior: 'smooth', block: 'center' })
  }, [tour.status, tour.step, tour.topicId, displayTopics.length])

  useEffect(() => {
    if (topicsError || todayTopicsCount >= EXPECTED_DAILY_TOPICS) return
    const id = window.setInterval(() => {
      refetchTopics()
    }, 120_000)
    return () => window.clearInterval(id)
  }, [todayTopicsCount, topicsError, refetchTopics])

  const chooseChannel = () => {
    if (!seeAsNewUser) localStorage.setItem(FIRST_RUN_KEY, 'channel')
    setShowFirstRun(false)
    navigate(seeAsNewUser ? `${ONBOARDING_PATH}?preview=1` : ONBOARDING_PATH)
  }

  const chooseCompose = () => {
    // tester 也要寫 compose，否則晚到補導覽／防 step1 覆蓋都不會觸發
    localStorage.setItem(FIRST_RUN_KEY, 'compose')
    setShowFirstRun(false)
    if (!tourPick) return
    // 進詳情 step 2＝平台區（組裝器導覽起點）
    const next: PublicTourState = { status: 'active', step: 2, topicId: tourPick.id }
    writePublicTour(next)
    setTour(next)
    navigate(`/topics/${tourPick.id}`)
  }

  const handleRetry = () => {
    refetchTopics()
  }

  const selectTab = (next: DashTab) => {
    const nextParams = new URLSearchParams(searchParams)
    if (next === 'all') nextParams.delete('tab')
    else nextParams.set('tab', next)
    setSearchParams(nextParams, { replace: true })
  }

  const moreLabel = (category: DashCategory) => {
    if (category === 'fashion') return t('dashboard.moreFashion')
    if (category === 'food') return t('dashboard.moreFood')
    if (category === 'trend') return t('dashboard.moreTrend')
    if (category === 'entertainment') return t('dashboard.moreEntertainment')
    return t('dashboard.moreFinance')
  }

  const categoryLabel = (category: DashCategory) => {
    if (category === 'fashion') return t('channels.category.fashion')
    if (category === 'food') return t('channels.category.food')
    if (category === 'trend') return t('channels.category.trend')
    if (category === 'entertainment') return t('channels.category.entertainment')
    return t('channels.category.finance')
  }

  const tabs: Array<{ id: DashTab; label: string; testId: string }> = [
    { id: 'all', label: t('dashboard.tabAll'), testId: 'btn-dashboard-tab-all' },
    { id: 'fashion', label: categoryLabel('fashion'), testId: 'btn-dashboard-tab-fashion' },
    { id: 'food', label: categoryLabel('food'), testId: 'btn-dashboard-tab-food' },
    { id: 'trend', label: categoryLabel('trend'), testId: 'btn-dashboard-tab-trend' },
    {
      id: 'entertainment',
      label: categoryLabel('entertainment'),
      testId: 'btn-dashboard-tab-entertainment',
    },
    { id: 'finance', label: categoryLabel('finance'), testId: 'btn-dashboard-tab-finance' },
  ]

  const sectionDefs: Array<{ key: DashCategory; moreTestId: string }> = [
    { key: 'fashion', moreTestId: 'btn-dashboard-more-fashion' },
    { key: 'food', moreTestId: 'btn-dashboard-more-food' },
    { key: 'trend', moreTestId: 'btn-dashboard-more-trend' },
    { key: 'entertainment', moreTestId: 'btn-dashboard-more-entertainment' },
    { key: 'finance', moreTestId: 'btn-dashboard-more-finance' },
  ]

  const sections = sectionDefs.map(({ key, moreTestId }) => ({
    key,
    label: categoryLabel(key),
    moreTestId,
    topics: displayTopics.filter((topic) => topic.category === key),
  }))

  const archiveCategory: DashCategory | null = tab === 'all' ? null : tab

  const moreBtnClass =
    'inline-block min-h-[44px] px-6 py-3 text-[11px] tracking-[0.15em] uppercase text-black border border-gray-200 hover:border-black transition-all duration-300'

  const renderTopicGrid = (list: typeof displayTopics) => (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
      {list.map((topic) => (
        <div key={topic.id} className="h-full">
          <TopicCard
            topic={topic}
            enableAutoTranslate={false}
            hideCacheBadge
            highlight={tour.status === 'active' && tour.step === 1 && tour.topicId === topic.id}
          />
        </div>
      ))}
    </div>
  )

  const showAllLoading = tab === 'all' && topicsLoading && !topicsError
  const showAllEmpty = tab === 'all' && !topicsLoading && displayTopics.length === 0

  return (
    <div
      className={`min-h-screen bg-[#FAF9F7] p-6 sm:p-8 font-sans ${
        tour.status === 'active' && tour.step === 1 ? 'pb-40' : ''
      }`}
      data-testid="dashboard-topic-cards-only"
    >
      {topicsError && (
        <div className="mb-6">
          <ConnectionErrorDisplay
            error={topicsError || new Error(t('dashboard.cannotConnect'))}
            onRetry={handleRetry}
          />
        </div>
      )}

      {(topicsError as { status?: number } | null)?.status === 429 ? (
        <div className="mb-6 bg-white border border-gray-200 p-6">
          <h3 className="text-[11px] tracking-[0.15em] uppercase text-gray-800 mb-2">
            {t('dashboard.requestLimitReached')}
          </h3>
          <p className="text-sm text-gray-500 font-light mb-4">{t('dashboard.rateLimitMessage')}</p>
          <button
            type="button"
            onClick={handleRetry}
            className="px-6 py-3 bg-black text-white text-[11px] tracking-[0.2em] uppercase hover:bg-gray-900 transition-colors"
          >
            {t('dashboard.retry')}
          </button>
        </div>
      ) : null}

      <div className="mb-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h3 className="text-[11px] tracking-[0.15em] uppercase text-gray-500">
            {t('dashboard.headlines')}
          </h3>
          <div className="flex gap-2">
            {languageOptions.map((opt) => (
              <button
                key={opt.code}
                type="button"
                data-testid={`btn-dashboard-lang-${opt.code === 'zh-TW' ? 'zh' : opt.code}`}
                onClick={() => setLanguage(opt.code)}
                className={`min-h-[44px] px-2 text-xs ${language === opt.code ? 'underline' : 'text-gray-400'}`}
              >
                {opt.shortName}
              </button>
            ))}
          </div>
        </div>
        {tab === 'all' && !topicsLoading && displayTopics.length > 0 ? (
          <p className="text-sm text-gray-500 font-light mt-2">
            {t('dashboard.todayTopics')} — {displayTopics.length} {t('dashboard.items')}
          </p>
        ) : null}
      </div>

      {showFirstRun ? (
        <FirstRunChoice onChannel={chooseChannel} onCompose={chooseCompose} />
      ) : null}

      {/* 手機：2×3 grid＋sticky；md+：單列不凍結（MainLayout main 為捲動容器） */}
      <div
        className="sticky top-0 z-20 -mx-6 px-6 sm:-mx-8 sm:px-8 grid grid-cols-3 gap-1 border-b border-gray-200 mb-8 bg-[#FAF9F7] md:static md:z-auto md:flex md:overflow-x-auto md:gap-1"
        role="tablist"
      >
        {tabs.map((item) => {
          const selected = tab === item.id
          return (
            <button
              key={item.id}
              type="button"
              role="tab"
              aria-selected={selected}
              data-testid={item.testId}
              onClick={() => selectTab(item.id)}
              className={`min-h-[44px] py-3 uppercase transition-colors w-full justify-center text-center px-1 text-[10px] leading-tight tracking-[0.08em] whitespace-normal md:w-auto md:shrink-0 md:px-4 md:text-[11px] md:tracking-[0.15em] md:whitespace-nowrap ${
                selected
                  ? 'text-black border-b-2 border-black'
                  : 'text-gray-400 hover:text-gray-700'
              }`}
            >
              {item.label}
            </button>
          )
        })}
      </div>

      {showAllLoading ? (
        <div className="text-center py-16">
          <div className="inline-block animate-spin rounded-full h-6 w-6 border-b border-black" />
          <p className="mt-4 text-[11px] tracking-[0.1em] uppercase text-gray-500">{t('dashboard.loading')}</p>
        </div>
      ) : showAllEmpty ? (
        <div className="text-center py-20 bg-white border border-gray-100">
          <h4 className="text-sm tracking-[0.15em] uppercase text-black mb-4">
            {t('dashboard.todayTopicsPreparing')}
          </h4>
          <div className="w-12 h-px bg-gray-300 mx-auto mb-4" />
          <p className="text-sm text-gray-500 font-light mb-2">{t('dashboard.systemUpdatesEvery6h')}</p>
          <p className="text-[10px] tracking-[0.1em] uppercase text-gray-400">{t('dashboard.categoryList')}</p>
          <Link
            to="/topics"
            data-testid="link-dashboard-topics"
            className="inline-block mt-6 text-sm text-primary hover:text-primary-dark font-medium"
          >
            {t('dashboard.browseTopics')}
          </Link>
        </div>
      ) : tab === 'all' ? (
        <div className="space-y-10">
          {sections.map((section) => (
            <section key={section.key}>
              <div className="flex items-center justify-between mb-4">
                <h4 className="text-[11px] tracking-[0.15em] uppercase text-black">{section.label}</h4>
                <span className="text-[10px] text-gray-400 font-light">
                  {section.topics.length} {t('dashboard.topics')}
                </span>
              </div>
              {section.topics.length > 0 ? (
                renderTopicGrid(section.topics)
              ) : (
                <div className="text-center py-8 text-[10px] tracking-[0.1em] uppercase text-gray-400 bg-white border border-gray-100">
                  {t('dashboard.collecting').replace('{category}', section.label)}
                </div>
              )}
              <div className="mt-6 text-center">
                <button
                  type="button"
                  data-testid={section.moreTestId}
                  onClick={() => selectTab(section.key)}
                  className={moreBtnClass}
                >
                  {moreLabel(section.key)}
                </button>
              </div>
            </section>
          ))}
        </div>
      ) : archiveCategory ? (
        <InfiniteTopicsList
          filters={{ category: archiveCategory }}
          showTimeGroups
          pageSize={20}
          emptyMessage={t('topics.noTopics')}
        />
      ) : null}
      {tour.status === 'active' && tour.step === 1 && tour.topicId ? (
        <PublicTourCoach
          step={1}
          onNext={() => {
            saveTour({ ...tour, step: 2 })
            navigate(`/topics/${tour.topicId}`)
          }}
          onSkipStep={() => {
            saveTour({ ...tour, step: 2 })
            navigate(`/topics/${tour.topicId}`)
          }}
          onSkipAll={() => saveTour({ status: 'skipped', step: 1, topicId: tour.topicId })}
        />
      ) : null}
    </div>
  )
}
