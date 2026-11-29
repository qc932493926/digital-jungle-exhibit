/**
 * 无人操作自动回首页（idle reset）
 *
 * 两层保障（见《技术选型调研》部署章节）：
 *  1) 页面层：本 composable，监听触摸/指针/键盘/滚动，N 秒无操作即触发
 *  2) 壳层：Electron 的 powerMonitor.getSystemIdleTime() 兜底，页面 JS 失效也能回
 *
 * 注意：Windows Assigned Access 的 IdleTimeOut 对 Edge kiosk 模式无效，
 * 因此必须由页面自己实现（微软官方文档明确说明）。
 */
import { onBeforeUnmount, onMounted, ref } from 'vue'

/** 默认无操作阈值（毫秒）。可按现场人流调整。 */
export const DEFAULT_IDLE_MS = 120_000

/** 触发时回调 */
export function useIdleReset(onIdle: () => void, idleMs: number = DEFAULT_IDLE_MS) {
  const idleMsLeft = ref(idleMs)
  let timer: number | undefined
  let tick: number | undefined
  let lastActive = Date.now()

  /** 触摸优先——展项是触屏一体机，鼠标事件不可靠 */
  const EVENTS = [
    'pointerdown',
    'pointermove',
    'touchstart',
    'touchmove',
    'keydown',
    'wheel',
    'visibilitychange',
  ] as const

  function onActivity() {
    lastActive = Date.now()
  }

  function check() {
    idleMsLeft.value = Math.max(0, idleMs - (Date.now() - lastActive))
    if (Date.now() - lastActive >= idleMs) {
      onIdle()
      lastActive = Date.now() // 重置，避免连续触发
    }
  }

  onMounted(() => {
    EVENTS.forEach((e) => window.addEventListener(e, onActivity, { passive: true }))
    tick = window.setInterval(check, 1000)
  })

  onBeforeUnmount(() => {
    EVENTS.forEach((e) => window.removeEventListener(e, onActivity))
    if (timer) window.clearTimeout(timer)
    if (tick) window.clearInterval(tick)
  })

  return { idleMsLeft }
}
