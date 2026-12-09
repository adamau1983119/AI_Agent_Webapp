/**
 * 互動按鈕組件
 * 提供 Like/Dislike/Edit/Replace 功能（全裝置頁內小鈕，無固定底欄）
 */
import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { interactionsAPI } from '@/api/client'
import { ThumbsUp, ThumbsDown, Pencil, Image as ImageIcon, History } from 'lucide-react'
import { useTranslation } from '@/i18n'
import toast from 'react-hot-toast'
import { RatingReason, positiveReasons, negativeReasons, ratingReasonI18nKeys } from '@/api/ratings'
import { useAuthStore } from '@/stores/authStore'
import { APIError } from '@/api/errors'

type InteractionSubmitVars = {
  reasons?: RatingReason[]
  comment?: string
}

interface InteractionButtonsProps {
  topicId: string
  articleId?: string
  scriptId?: string
  onEdit?: () => void
  onReplace?: () => void
  onViewHistory?: () => void
  userId?: string
}

export default function InteractionButtons({
  topicId,
  articleId,
  scriptId,
  onEdit,
  onReplace,
  onViewHistory,
  userId,
}: InteractionButtonsProps) {
  const { t } = useTranslation()
  const { user } = useAuthStore()
  const effectiveUserId = userId ?? user?.id ?? 'user_default'
  const queryClient = useQueryClient()
  const [isLiked, setIsLiked] = useState(false)
  const [isDisliked, setIsDisliked] = useState(false)
  const [showReasonPanel, setShowReasonPanel] = useState(false)
  const [selectedAction, setSelectedAction] = useState<'like' | 'dislike' | null>(null)
  const [selectedReasons, setSelectedReasons] = useState<RatingReason[]>([])
  const [comment, setComment] = useState('')

  const submitInteraction = (action: 'like' | 'dislike', vars: InteractionSubmitVars) =>
    interactionsAPI.createInteraction({
      user_id: effectiveUserId,
      topic_id: topicId,
      article_id: articleId,
      script_id: scriptId,
      action,
      reasons: vars.reasons,
      comment: vars.comment,
    })

  const formatInteractionError = (error: unknown) => {
    if (error instanceof APIError) return error.message
    if (error instanceof Error) return error.message
    return t('common.failed')
  }

  const likeMutation = useMutation({
    mutationFn: (vars: InteractionSubmitVars) => submitInteraction('like', vars),
    onSuccess: () => {
      setIsLiked(true)
      setIsDisliked(false)
      setShowReasonPanel(false)
      setSelectedAction(null)
      setSelectedReasons([])
      setComment('')
      toast.success(t('common.success'))
      queryClient.invalidateQueries({ queryKey: ['user', 'preferences'] })
    },
    onError: (error: unknown) => {
      toast.error(formatInteractionError(error))
    },
  })

  const dislikeMutation = useMutation({
    mutationFn: (vars: InteractionSubmitVars) => submitInteraction('dislike', vars),
    onSuccess: () => {
      setIsDisliked(true)
      setIsLiked(false)
      setShowReasonPanel(false)
      setSelectedAction(null)
      setSelectedReasons([])
      setComment('')
      toast.success(t('common.success'))
      queryClient.invalidateQueries({ queryKey: ['user', 'preferences'] })
    },
    onError: (error: unknown) => {
      toast.error(formatInteractionError(error))
    },
  })

  const handleLike = () => {
    if (isLiked) return
    setSelectedAction('like')
    setShowReasonPanel(true)
    setSelectedReasons([])
    setComment('')
  }

  const handleDislike = () => {
    if (isDisliked) return
    setSelectedAction('dislike')
    setShowReasonPanel(true)
    setSelectedReasons([])
    setComment('')
  }

  const toggleReason = (reason: RatingReason) => {
    setSelectedReasons((prev) =>
      prev.includes(reason)
        ? prev.filter((r) => r !== reason)
        : [...prev, reason]
    )
  }

  const handleSubmitReason = () => {
    const payload: InteractionSubmitVars = {
      reasons: selectedReasons.length > 0 ? selectedReasons : undefined,
      comment: comment.trim() || undefined,
    }
    if (selectedAction === 'like') {
      likeMutation.mutate(payload)
    } else if (selectedAction === 'dislike') {
      dislikeMutation.mutate(payload)
    }
  }

  const handleCancelReason = () => {
    setShowReasonPanel(false)
    setSelectedAction(null)
    setSelectedReasons([])
    setComment('')
  }

  const reasons = selectedAction === 'like' ? positiveReasons : negativeReasons

  return (
    <div className="flex flex-wrap gap-2 w-full">
      {showReasonPanel && selectedAction && (
        <div className="w-full mb-2 p-4 bg-gray-50 dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
          <div className="mb-3">
            <h4 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              {selectedAction === 'like' ? t('interaction.selectLikeReasons') : t('interaction.selectDislikeReasons')}
            </h4>
            <div className="flex flex-wrap gap-2 mb-3">
              {reasons.map((reason) => (
                <button
                  key={reason}
                  type="button"
                  onClick={() => toggleReason(reason)}
                  className={`px-3 py-1.5 rounded-full text-sm font-medium transition-all min-h-[44px] touch-manipulation ${
                    selectedReasons.includes(reason)
                      ? selectedAction === 'like'
                        ? 'bg-green-500 text-white'
                        : 'bg-red-500 text-white'
                      : 'bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-300 dark:hover:bg-gray-600'
                  }`}
                >
                  {t(ratingReasonI18nKeys[reason])}
                </button>
              ))}
            </div>
            <textarea
              value={comment}
              onChange={(e) => setComment(e.target.value)}
              placeholder={t('interaction.additionalComments')}
              className="w-full px-3 py-2 text-sm border border-gray-300 dark:border-gray-600 rounded-md bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 focus:outline-none focus:ring-2 focus:ring-primary resize-none"
              rows={2}
            />
          </div>
          <div className="flex gap-2">
            <button
              type="button"
              onClick={handleSubmitReason}
              disabled={likeMutation.isPending || dislikeMutation.isPending}
              className={`px-4 py-2 text-sm font-medium text-white rounded-md transition-colors min-h-[44px] touch-manipulation ${
                selectedAction === 'like'
                  ? 'bg-green-600 hover:bg-green-700'
                  : 'bg-red-600 hover:bg-red-700'
              } disabled:opacity-50 disabled:cursor-not-allowed`}
            >
              {t('common.submit')}
            </button>
            <button
              type="button"
              onClick={handleCancelReason}
              disabled={likeMutation.isPending || dislikeMutation.isPending}
              className="px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-300 bg-gray-200 dark:bg-gray-700 hover:bg-gray-300 dark:hover:bg-gray-600 rounded-md transition-colors min-h-[44px] touch-manipulation disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {t('common.cancel')}
            </button>
          </div>
        </div>
      )}

      <div className="flex flex-wrap gap-2">
        <button
          type="button"
          data-testid="btn-interact-like"
          onClick={handleLike}
          disabled={likeMutation.isPending || isLiked}
          className={`flex items-center gap-2 px-3 sm:px-4 py-2 rounded-lg transition-colors touch-manipulation min-w-[44px] min-h-[44px] ${
            isLiked
              ? 'bg-green-100 text-green-700 border-2 border-green-500'
              : 'bg-green-50 hover:bg-green-100 text-green-700'
          } disabled:opacity-50 disabled:cursor-not-allowed`}
        >
          <ThumbsUp className="w-5 h-5 shrink-0" />
          <span className="text-sm font-medium">{t('style.like')}</span>
        </button>

        <button
          type="button"
          data-testid="btn-interact-dislike"
          onClick={handleDislike}
          disabled={dislikeMutation.isPending || isDisliked}
          className={`flex items-center gap-2 px-3 sm:px-4 py-2 rounded-lg transition-colors touch-manipulation min-w-[44px] min-h-[44px] ${
            isDisliked
              ? 'bg-red-100 text-red-700 border-2 border-red-500'
              : 'bg-red-50 hover:bg-red-100 text-red-700'
          } disabled:opacity-50 disabled:cursor-not-allowed`}
        >
          <ThumbsDown className="w-5 h-5 shrink-0" />
          <span className="text-sm font-medium">{t('style.dislike')}</span>
        </button>

        {onEdit && (
          <button
            type="button"
            onClick={onEdit}
            className="flex items-center gap-2 px-3 sm:px-4 py-2 bg-blue-50 hover:bg-blue-100 text-blue-700 rounded-lg transition-colors touch-manipulation min-w-[44px] min-h-[44px]"
          >
            <Pencil className="w-5 h-5 shrink-0" />
            <span className="text-sm font-medium">{t('common.edit')}</span>
          </button>
        )}

        {onReplace && (
          <button
            type="button"
            onClick={onReplace}
            className="flex items-center gap-2 px-3 sm:px-4 py-2 bg-purple-50 hover:bg-purple-100 text-purple-700 rounded-lg transition-colors touch-manipulation min-w-[44px] min-h-[44px]"
          >
            <ImageIcon className="w-5 h-5 shrink-0" />
            <span className="text-sm font-medium">{t('images.replacePhoto')}</span>
          </button>
        )}

        {onViewHistory && (
          <button
            type="button"
            onClick={onViewHistory}
            className="flex items-center gap-2 px-3 sm:px-4 py-2 bg-gray-50 hover:bg-gray-100 text-gray-700 rounded-lg transition-colors touch-manipulation min-w-[44px] min-h-[44px]"
          >
            <History className="w-5 h-5 shrink-0" />
            <span className="text-sm font-medium">{t('common.history')}</span>
          </button>
        )}
      </div>
    </div>
  )
}
