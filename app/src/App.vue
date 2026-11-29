<script setup lang="ts">
/**
 * 数字丛林 · 互动展项 V1
 *
 * 完整流程：主界面 → 发现 → 角色亮相 → 画中画故事 → 寻找邀请 → 地图索引 → 回主界面
 */
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import SceneHome from './components/SceneHome.vue'
import CharacterStage from './components/CharacterStage.vue'
import MapIndex from './components/MapIndex.vue'
import { useExhibit } from './composables/useExhibit'
import { useIdleReset } from './composables/useIdleReset'
import { useScaleBox } from './composables/useScaleBox'
import type { PlantId } from './data/plants'

const exhibit = useExhibit()
const { root, wrapperStyle } = useScaleBox(1920, 1080)
// root 通过 :ref 回调绑定到根节点，供 useScaleBox 测量尺寸

// 无操作 120 秒回主界面
const { idleMsLeft } = useIdleReset(() => exhibit.reset())

/** 地图页倒计时 */
const mapSeconds = ref(30)
let mapTimer: number | undefined

watch(
  () => exhibit.stage.value,
  (s) => {
    if (mapTimer) {
      window.clearInterval(mapTimer)
      mapTimer = undefined
    }
    if (s === 'map') {
      mapSeconds.value = 30
      mapTimer = window.setInterval(() => {
        mapSeconds.value -= 1
        if (mapSeconds.value <= 0) exhibit.backHome()
      }, 1000)
    }
  },
)

onBeforeUnmount(() => {
  if (mapTimer) window.clearInterval(mapTimer)
})

const stage = computed(() => exhibit.stage.value)
const plant = computed(() => exhibit.currentPlant.value)

function onDiscover(id: PlantId) {
  exhibit.discover(id)
}
</script>

<template>
  <div :ref="(el) => (root = el as HTMLElement)" class="exhibit-root">
    <div class="canvas" :style="wrapperStyle">
      <!-- 主界面 -->
      <SceneHome
        v-if="stage === 'home' || stage === 'found'"
        :discovered="exhibit.discovered.value"
        :active-id="exhibit.current.value"
        :found="stage === 'found'"
        @discover="onDiscover"
        @greet="exhibit.greet()"
      />

      <!-- 角色流程：发现 → 亮相 → 故事 → 邀请 -->
      <CharacterStage
        v-else-if="plant && stage !== 'map'"
        :plant="plant"
        :stage="stage as 'found' | 'greeted' | 'story' | 'invite'"
        @greet="exhibit.greet()"
        @play="exhibit.playStory()"
        @ended="exhibit.invite()"
        @find="exhibit.toMap()"
        @back="exhibit.back()"
      />

      <!-- 地图索引 -->
      <MapIndex v-else-if="plant" :plant="plant" :countdown="mapSeconds" @back="exhibit.backHome()" />
    </div>

    <!-- 调试信息（展机正式部署时用 ?debug=1 打开） -->
    <div v-if="debug" class="debug">
      stage: {{ stage }} | idle: {{ Math.round(idleMsLeft / 1000) }}s | plant: {{ plant?.name ?? '-' }}
    </div>
  </div>
</template>

<script lang="ts">
const debug = new URLSearchParams(location.search).has('debug')
export default { data: () => ({ debug }) }
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}
html,
body,
#app {
  width: 100%;
  height: 100%;
  overflow: hidden;
  background: #05150d;
  font-family: 'PingFang SC', 'Microsoft YaHei', 'Noto Sans SC', sans-serif;
  /* 触屏一体机硬化：禁选文本、禁右键、禁缩放、禁选中 */
  -webkit-user-select: none;
  user-select: none;
  -webkit-tap-highlight-color: transparent;
  touch-action: manipulation;
  overscroll-behavior: none;
  cursor: none;
}
img {
  -webkit-user-drag: none;
}
button {
  font-family: inherit;
  cursor: pointer;
  -webkit-tap-highlight-color: transparent;
}
.exhibit-root {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
}
.canvas {
  position: absolute;
  left: 50%;
  top: 50%;
  transform-origin: center center;
}
.debug {
  position: fixed;
  left: 10px;
  bottom: 10px;
  padding: 6px 14px;
  border-radius: 8px;
  background: rgba(0, 0, 0, 0.7);
  color: #8f8;
  font: 13px/1.5 monospace;
  z-index: 999;
}
</style>
