import sharp from 'sharp'
import { readdir, mkdir } from 'node:fs/promises'
await mkdir('public/thumbs', { recursive: true })
for (const file of await readdir('public/photos')) {
  if (file.endsWith('.webp'))
    await sharp('public/photos/' + file)
      .resize(264, 160)
      .webp({ quality: 83 })
      .toFile('public/thumbs/' + file)
}
