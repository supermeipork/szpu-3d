import { createHash } from 'node:crypto'
import { readdirSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { defineConfig } from 'vite'

// A campus release is a matched set of geometry, terrain, navigation masks and photographs.
// Give every linked resource the same build key, including the poster shown before JS starts.
function releaseKey(dir) {
  const hash = createHash('sha256')
  for (const file of readdirSync(dir, { recursive: true }).sort()) {
    if (!/\.(webp|jpg|png|glb|woff2|mp4|pdf|zip|txt|svg)$/.test(file)) continue
    hash.update(file).update(readFileSync(join(dir, file)))
  }
  return hash.digest('hex').slice(0, 12)
}
export default defineConfig(({ command }) => {
  const key = command === 'build' ? releaseKey('public') : 'dev'
  return {
    define: { __CAMPUS_KEY__: JSON.stringify(key) },
    plugins: [
      {
        name: 'campus-assets',
        enforce: 'pre',
        transform(code, id) {
          if (command === 'build' && id.endsWith('/src/style.css'))
            return code.replace(
              /url\((\/[^)]+\.woff2)\)/g,
              'url($1?v=' + key + ')',
            )
        },
        transformIndexHtml: {
          order: 'pre',
          handler(html) {
            if (command !== 'build') return html
            return html.replace(
              /((?:src|srcset|href|content)="(?:https:\/\/szpus\.zhongmengdong\.tech)?\/[^"]+\.(?:webp|woff2|txt|zip|pdf|mp4|svg))"/g,
              '$1?v=' + key + '"',
            )
          },
        },
      },
    ],
  }
})
