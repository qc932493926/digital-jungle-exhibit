/**
 * 触屏外壳。参照 scimusmn/stele：全屏打开一个已经做好的网页。
 * 不读取 app/src，不知道展项有哪些植物或停在哪一屏。
 */
const { app, BrowserWindow, globalShortcut, ipcMain, powerMonitor } = require('electron')
const fs = require('fs')
const path = require('path')

const DEFAULTS = {
  url: 'http://127.0.0.1:5173/',
  idleReloadSeconds: 120,
}

let config = { ...DEFAULTS }
let exhibitWindow = null
let settingsWindow = null

function readJson(file) {
  try {
    return JSON.parse(fs.readFileSync(file, 'utf8'))
  } catch {
    return {}
  }
}

function userConfigPath() {
  return path.join(app.getPath('userData'), 'kiosk.json')
}

function normalizeUrl(value) {
  const url = new URL(String(value))
  if (url.protocol !== 'http:' && url.protocol !== 'https:') {
    throw new Error('只接受 http 或 https 地址')
  }
  return url.toString()
}

function loadConfig() {
  const merged = {
    ...DEFAULTS,
    ...readJson(path.join(__dirname, 'kiosk.default.json')),
    ...readJson(userConfigPath()),
  }
  const fromArg = process.argv.find((arg) => arg.startsWith('--url='))
  if (fromArg) merged.url = fromArg.slice('--url='.length)
  config = {
    url: normalizeUrl(merged.url),
    idleReloadSeconds: Math.max(30, Number(merged.idleReloadSeconds) || DEFAULTS.idleReloadSeconds),
  }
}

function saveUserConfig() {
  fs.mkdirSync(path.dirname(userConfigPath()), { recursive: true })
  fs.writeFileSync(userConfigPath(), JSON.stringify(config, null, 2))
}

function sameStart(current, start) {
  try {
    const a = new URL(current)
    const b = new URL(start)
    a.hash = ''
    b.hash = ''
    return a.toString().replace(/\/$/, '') === b.toString().replace(/\/$/, '')
  } catch {
    return false
  }
}

function createExhibitWindow() {
  exhibitWindow = new BrowserWindow({
    fullscreen: true,
    kiosk: true,
    frame: false,
    autoHideMenuBar: true,
    backgroundColor: '#05150d',
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      sandbox: true,
    },
  })
  exhibitWindow.webContents.setWindowOpenHandler(() => ({ action: 'deny' }))
  exhibitWindow.webContents.on('unresponsive', () => {
    if (exhibitWindow && !exhibitWindow.isDestroyed()) exhibitWindow.webContents.reload()
  })
  exhibitWindow.on('closed', () => {
    exhibitWindow = null
  })
  exhibitWindow.loadURL(config.url)
}

function openSettings() {
  if (settingsWindow && !settingsWindow.isDestroyed()) {
    settingsWindow.focus()
    return
  }
  settingsWindow = new BrowserWindow({
    width: 760,
    height: 520,
    fullscreen: false,
    kiosk: false,
    autoHideMenuBar: true,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      nodeIntegration: false,
      contextIsolation: true,
    },
  })
  settingsWindow.on('closed', () => {
    settingsWindow = null
  })
  settingsWindow.loadFile(path.join(__dirname, 'settings.html'))
}

function registerShortcuts() {
  globalShortcut.register('CommandOrControl+,', openSettings)
  globalShortcut.register('CommandOrControl+R', () => {
    if (exhibitWindow && !exhibitWindow.isDestroyed()) exhibitWindow.webContents.reload()
  })
  globalShortcut.register('CommandOrControl+Shift+I', () => {
    if (exhibitWindow && !exhibitWindow.isDestroyed()) exhibitWindow.webContents.toggleDevTools()
  })
  globalShortcut.register('CommandOrControl+H', () => {
    if (exhibitWindow && !exhibitWindow.isDestroyed()) exhibitWindow.hide()
  })
  globalShortcut.register('CommandOrControl+Q', () => app.quit())
}

function watchIdle() {
  setInterval(() => {
    if (!exhibitWindow || exhibitWindow.isDestroyed()) return
    const idleSeconds = powerMonitor.getSystemIdleTime()
    if (idleSeconds < config.idleReloadSeconds) return
    const current = exhibitWindow.webContents.getURL()
    if (!sameStart(current, config.url)) exhibitWindow.loadURL(config.url)
  }, 5000)
}

ipcMain.handle('shell:get-config', () => config)
ipcMain.handle('shell:set-config', (_event, next) => {
  config = {
    url: normalizeUrl(next.url),
    idleReloadSeconds: Math.max(30, Number(next.idleReloadSeconds) || DEFAULTS.idleReloadSeconds),
  }
  saveUserConfig()
  if (exhibitWindow && !exhibitWindow.isDestroyed()) exhibitWindow.loadURL(config.url)
  if (settingsWindow && !settingsWindow.isDestroyed()) settingsWindow.close()
  return config
})

const gotLock = app.requestSingleInstanceLock()
if (!gotLock) {
  app.quit()
} else {
  app.on('second-instance', () => {
    if (exhibitWindow) {
      if (exhibitWindow.isMinimized()) exhibitWindow.restore()
      exhibitWindow.focus()
    }
  })

  app.whenReady().then(() => {
    loadConfig()
    createExhibitWindow()
    registerShortcuts()
    watchIdle()
  })
}

app.on('will-quit', () => {
  globalShortcut.unregisterAll()
})

app.on('window-all-closed', () => {
  app.quit()
})
