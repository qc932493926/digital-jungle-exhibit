const { contextBridge, ipcRenderer } = require('electron')

contextBridge.exposeInMainWorld('kioskShell', {
  getConfig: () => ipcRenderer.invoke('shell:get-config'),
  setConfig: (config) => ipcRenderer.invoke('shell:set-config', config),
})
