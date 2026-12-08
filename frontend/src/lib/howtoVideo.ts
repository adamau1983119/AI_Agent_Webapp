/** P5: language → how-to video path (zh-TW/en share CN+ENG). */
export function howtoVideoSrc(language: string): string {
  const lang = (language || 'zh-TW').toLowerCase()
  if (lang.startsWith('ja')) return '/howto/one-tap-jp.mp4'
  return '/howto/one-tap-cn-eng.mp4'
}
