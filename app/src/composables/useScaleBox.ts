/**
 * 1920×1080 画布缩放容器
 *
 * 展项在固定分辨率一体机上运行，但可能出现在 1366×768 / 2560×1440 / 4K 等屏上。
 * 业界两条路线：
 *   1) body 级 transform: scale() —— 非等比拉伸会让圆变椭圆，且需处理二次校正
 *   2) ScaleBox 等比容器 —— 取 min(比例) 等比缩放 + 居中补偿（留黑边），严格等比不失真
 *
 * 采用第 2 条（宁可留黑边，不能裁内容），与《技术选型调研》结论一致。
 * 自研 20–50 行即可，不引入社区标准库（实测 amfe-flexview / screen-flex / vscode-scale 均查无此物）。
 */
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'

export function useScaleBox(designWidth = 1920, designHeight = 1080) {
  const scale = ref(1)
  const root = ref<HTMLElement | null>(null)

  function update() {
    if (!root.value) return
    const w = root.value.clientWidth
    const h = root.value.clientHeight
    if (!w || !h) return
    scale.value = Math.min(w / designWidth, h / designHeight)
  }

  onMounted(() => {
    update()
    window.addEventListener('resize', update)
    // 全屏切换后尺寸会变，用 rAF 二次校正
    const onFs = () => requestAnimationFrame(update)
    document.addEventListener('fullscreenchange', onFs)
    window.addEventListener('orientationchange', onFs)

    onBeforeUnmount(() => {
      window.removeEventListener('resize', update)
      document.removeEventListener('fullscreenchange', onFs)
      window.removeEventListener('orientationchange', onFs)
    })
  })

  const wrapperStyle = computed(() => ({
    width: `${designWidth}px`,
    height: `${designHeight}px`,
    transform: `translate(-50%, -50%) scale(${scale.value})`,
  }))

  return { scale, root, wrapperStyle, designWidth, designHeight }
}
