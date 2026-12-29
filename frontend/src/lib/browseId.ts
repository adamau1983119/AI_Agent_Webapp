const STORAGE_KEY = 'ae_browse_id'

/** First-party guest browse id. Same localStorage key as topic open logs. */
export function guestBrowseId(): string {
  try {
    const existing = localStorage.getItem(STORAGE_KEY)
    if (existing) return existing
    const created = `guest_${crypto.randomUUID()}`
    localStorage.setItem(STORAGE_KEY, created)
    return created
  } catch {
    return 'guest_local'
  }
}
