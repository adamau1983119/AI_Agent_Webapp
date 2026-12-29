import { interactionsAPI } from '@/api/interactions'
import { guestBrowseId } from '@/lib/browseId'

export { guestBrowseId }

export function logTopicBrowse(
  kind: 'topic_open' | 'topic_next' | 'topic_back' | 'topic_dwell',
  topicId: string,
  userId?: string | null,
  duration?: number,
): void {
  if (!topicId) return
  interactionsAPI
    .createInteraction({
      user_id: userId || guestBrowseId(),
      topic_id: topicId,
      action: 'view',
      duration: duration ?? 0,
      comment: kind,
    })
    .catch(() => undefined)
}
