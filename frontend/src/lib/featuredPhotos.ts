export const FEATURED_PHOTO_CAP = 4
export const PHOTO_POOL_CAP = 8

export function uniquePoolPhotos<T extends { url?: string; order?: number }>(
  images: T[] | undefined,
  cap: number = PHOTO_POOL_CAP,
): T[] {
  const rows = [...(images || [])].sort((a, b) => (a.order || 0) - (b.order || 0))
  const seen = new Set<string>()
  const out: T[] = []
  for (const img of rows) {
    const raw = String(img.url || '')
    const name = raw.split('?')[0].split('/').pop() || raw
    const key = name.toLowerCase().replace(/\.(jpg|jpeg|png|webp|gif)$/i, '').replace(/^(l-|sm-|large-|small-|thumb-)/, '')
    if (!key || seen.has(key)) continue
    seen.add(key)
    out.push(img)
    if (out.length >= cap) break
  }
  return out
}

export function featuredSlots(existingCount: number, cap = FEATURED_PHOTO_CAP): number {
  return Math.max(0, cap - Math.max(0, existingCount))
}
