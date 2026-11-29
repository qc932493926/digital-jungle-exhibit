import fs from 'node:fs'
import path from 'node:path'
import vue from '@vitejs/plugin-vue'
import { defineConfig, type Plugin } from 'vite'

const clipRoot = path.resolve('D:/self_project/self-video-out-pro/video-work/clips')
const audioRoot = path.resolve('D:/self_project/self-video-out-pro/video-work/audio')
const artRoot = path.resolve('D:/self_project/self-video-out-pro/digital-jungle-exhibit/deliverables/touchscreen-assets-v1')

/** 开发时把已生成的分镜短片挂到 /clips，正式成片仍走 public/media。 */
function serveStoryClips(): Plugin {
  return {
    name: 'serve-story-clips',
    configureServer(server) {
      server.middlewares.use('/clips', (req, res, next) => {
        const name = decodeURIComponent((req.url ?? '/').split('?')[0]).replace(/^\/+/, '')
        if (!/^[\w.-]+\.mp4$/.test(name)) return next()
        const file = path.join(clipRoot, name)
        if (!file.startsWith(clipRoot) || !fs.existsSync(file)) return next()
        res.setHeader('Content-Type', 'video/mp4')
        fs.createReadStream(file).pipe(res)
      })
    },
  }
}

/** 开发时把已生成的旁白挂到 /narration。成片合成前，画面片段本身没有音轨。 */
function serveNarration(): Plugin {
  return {
    name: 'serve-narration',
    configureServer(server) {
      server.middlewares.use('/narration', (req, res, next) => {
        const name = decodeURIComponent((req.url ?? '/').split('?')[0]).replace(/^\/+/, '')
        if (!/^[\w.-]+\.mp3$/.test(name)) return next()
        const file = path.join(audioRoot, name)
        if (!file.startsWith(audioRoot) || !fs.existsSync(file)) return next()
        res.setHeader('Content-Type', 'audio/mpeg')
        fs.createReadStream(file).pipe(res)
      })
    },
  }
}

/** 开发时直接读交付目录里的透明角色和线索，不复制进 public。 */
function serveExhibitArt(): Plugin {
  return {
    name: 'serve-exhibit-art',
    configureServer(server) {
      server.middlewares.use('/exhibit-art', (req, res, next) => {
        const rel = decodeURIComponent((req.url ?? '/').split('?')[0]).replace(/^\/+/, '')
        if (!rel || rel.includes('..')) return next()
        const file = path.resolve(artRoot, rel)
        if (!file.startsWith(artRoot) || !fs.existsSync(file) || !fs.statSync(file).isFile()) return next()
        const ext = path.extname(file).toLowerCase()
        res.setHeader('Content-Type', ext === '.png' ? 'image/png' : ext === '.jpg' ? 'image/jpeg' : 'application/octet-stream')
        fs.createReadStream(file).pipe(res)
      })
    },
  }
}

export default defineConfig({
  plugins: [vue(), serveStoryClips(), serveNarration(), serveExhibitArt()],
})
