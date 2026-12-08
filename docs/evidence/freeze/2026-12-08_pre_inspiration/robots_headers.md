# robots／GSC 基線摘要 — 2026-12-08 P0

## www.ai-alterego.com/robots.txt

```
User-agent: *
Allow: /

Sitemap: https://www.ai-alterego.com/sitemap.xml
```

- HTTP 200（Vercel）
- 全文見 `robots_www.txt`／標頭見 `robots_www_headers.txt`

## api.ai-alterego.com/robots.txt

```
User-agent: *
Allow: /
```

- HTTP 200（Railway）
- 回應標頭 **`x-robots-tag: noindex, nofollow`**（預期；**勿改**）
- 全文見 `robots_api.txt`／標頭見 `robots_api_headers.txt`

## 複核指令（每 Phase 結束）

```bash
diff -u docs/evidence/freeze/2026-12-08_pre_inspiration/robots_www.txt <(curl -sS https://www.ai-alterego.com/robots.txt)
curl -sSI https://api.ai-alterego.com/robots.txt | tr -d '\r' | grep -i 'x-robots-tag'
```
