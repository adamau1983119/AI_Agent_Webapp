import { describe, expect, it } from 'vitest'
import {
  dedupeTopicsByTitle,
  normalizeTopicSourceUrl,
  normalizeTopicTitle,
} from './topicDayHkt'

describe('normalizeTopicTitle', () => {
  it('strips punctuation and lowercases', () => {
    expect(normalizeTopicTitle('Hello, World!')).toBe('hello world')
  })
})

describe('normalizeTopicSourceUrl', () => {
  it('strips tracking params and www', () => {
    const a = normalizeTopicSourceUrl(
      'https://www.Example.com/path/story?utm_source=x&id=1#frag'
    )
    const b = normalizeTopicSourceUrl('https://example.com/path/story?id=1')
    expect(a).toBe(b)
  })
})

describe('dedupeTopicsByTitle', () => {
  it('keeps first occurrence of duplicate titles', () => {
    const topics = [
      { id: 'a', title: 'Nike 新鞋發表' },
      { id: 'b', title: 'Nike 新鞋發表！！' },
      { id: 'c', title: '另一則' },
    ]
    const result = dedupeTopicsByTitle(topics)
    expect(result.map((t) => t.id)).toEqual(['a', 'c'])
  })

  it('dedupes by original_title when zh titles differ', () => {
    const topics = [
      {
        id: 'a',
        title: '找到你的 Spotify 音樂雙胞胎',
        original_title: 'Someone made a website Spotify Twin',
      },
      {
        id: 'b',
        title: '有人做了個網站幫你找 Spotify 雙胞胎',
        original_title: 'Someone made a website Spotify Twin',
      },
    ]
    expect(dedupeTopicsByTitle(topics).map((t) => t.id)).toEqual(['a'])
  })

  it('dedupes by source url', () => {
    const topics = [
      {
        id: 'a',
        title: '標題甲',
        sources: [{ url: 'https://news.example.com/a/1?utm_source=rss' }],
      },
      {
        id: 'b',
        title: '標題乙完全不同',
        sources: [{ url: 'https://www.news.example.com/a/1' }],
      },
    ]
    expect(dedupeTopicsByTitle(topics).map((t) => t.id)).toEqual(['a'])
  })
})
