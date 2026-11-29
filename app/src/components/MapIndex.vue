<script setup lang="ts">
/**
 * 地图索引页
 *
 * 文档要求：
 *  - 切换至地图索引界面，设置返回键跳转至主界面，或停留 30s 自动跳转
 *  - 地图引导应指向真实植株，而不是承诺游客一定能看到果实
 *  - 提供「馆内地图 / 路线指引 / 寻找要找」三个选择（取自 image10 参考）
 */
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { MAP_BUTTONS, MAP_HINT, type Plant } from '../data/plants'

const props = defineProps<{
  plant: Plant
  /** 剩余自动返回秒数 */
  countdown: number
}>()

const emit = defineEmits<{ (e: 'back'): void }>()

const activeTab = ref<'map' | 'route' | 'find'>('map')

/** 地图上该植物的图钉位置（百分比，相对地图插画） */
const PIN_POS: Record<string, { x: number; y: number }> = {
  食虫植物馆: { x: 26, y: 40 },
  棕榈广场: { x: 52, y: 30 },
  风情花园: { x: 74, y: 44 },
  热带花果馆: { x: 58, y: 68 },
}
const pin = computed(() => PIN_POS[props.plant.location] ?? { x: 58, y: 68 })

let timer: number | undefined
onMounted(() => {
  // 文档要求：停留 30s 自动跳转回主界面
  timer = window.setTimeout(() => emit('back'), 30_000)
})
onBeforeUnmount(() => {
  if (timer) window.clearTimeout(timer)
})
</script>

<template>
  <div class="map-page">
    <img class="map-bg" src="/assets/scene-greenhouse.jpg" alt="" />

    <div class="map-panel">
      <h2 class="map-title">
        {{ plant.name }}在哪里？
        <span class="map-sub">热带花果馆 · 室内地图</span>
      </h2>

      <!-- 室内地图插画 -->
      <div class="map-canvas">
        <img class="map-img" src="/assets/map-interior.jpg" alt="室内地图" />
        <!-- 图钉 -->
        <div class="pin" :style="{ left: `${pin.x}%`, top: `${pin.y}%` }">
          <span class="pin-dot">📍</span>
          <span class="pin-label">{{ plant.name }}</span>
        </div>
        <!-- 路线（仅路线指引页显示） -->
        <svg v-if="activeTab === 'route'" class="route" viewBox="0 0 100 100" preserveAspectRatio="none">
          <path
            d="M 12 84 Q 34 70 44 52 T 58 40"
            fill="none"
            stroke="#e2572a"
            stroke-width="1.6"
            stroke-linecap="round"
            stroke-dasharray="4 3"
          />
        </svg>
      </div>

      <!-- 三个选择按钮 -->
      <div class="btn-row">
        <button
          v-for="b in MAP_BUTTONS"
          :key="b.id"
          class="map-btn"
          :class="{ 'is-active': activeTab === b.id }"
          @click="activeTab = b.id as typeof activeTab"
        >
          <span class="map-btn-icon">{{ b.id === 'map' ? '📍' : b.id === 'route' ? '🔗' : '🔍' }}</span>
          <span>{{ b.label }}</span>
        </button>
      </div>

      <!-- 底部提示 -->
      <p class="map-hint">{{ MAP_HINT }}</p>

      <!-- 返回 + 倒计时 -->
      <div class="map-foot">
        <button class="btn-back" @click="emit('back')">← 返回主界面</button>
        <span class="countdown">{{ countdown }}s 后自动返回</span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.map-page {
  position: absolute;
  inset: 0;
  overflow: hidden;
  background: #0d2b1c;
}
.map-bg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  filter: brightness(0.5) blur(2px);
}
.map-panel {
  position: absolute;
  right: 60px;
  top: 60px;
  width: 1180px;
  padding: 30px 40px 34px;
  border-radius: 30px;
  background: linear-gradient(180deg, #fdf8ea 0%, #f0e6cb 100%);
  border: 5px solid #ffffff;
  box-shadow: 0 16px 44px rgba(0, 0, 0, 0.4);
  z-index: 10;
}
.map-title {
  margin: 0 0 18px;
  font-size: 40px;
  font-weight: 900;
  color: #23491f;
  display: flex;
  align-items: baseline;
  gap: 18px;
}
.map-sub {
  font-size: 22px;
  font-weight: 700;
  color: #6d8a55;
}
.map-canvas {
  position: relative;
  width: 100%;
  aspect-ratio: 3 / 1;
  border-radius: 20px;
  overflow: hidden;
  background: #cfe9ef;
  border: 4px solid #ffffff;
}
.map-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.pin {
  position: absolute;
  transform: translate(-50%, -100%);
  display: flex;
  flex-direction: column;
  align-items: center;
  animation: drop 0.5s ease-out;
}
@keyframes drop {
  from {
    transform: translate(-50%, -160%);
  }
}
.pin-dot {
  font-size: 44px;
  filter: drop-shadow(0 4px 6px rgba(0, 0, 0, 0.4));
}
.pin-label {
  margin-top: 2px;
  padding: 4px 16px;
  border-radius: 999px;
  background: #e2572a;
  color: #fff;
  font-size: 21px;
  font-weight: 800;
  white-space: nowrap;
}
.route {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.btn-row {
  display: flex;
  gap: 16px;
  margin: 22px 0 14px;
}
.map-btn {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 12px 26px;
  border-radius: 999px;
  border: 3px solid #3a5a2a;
  background: #ffffff;
  color: #23491f;
  font-size: 23px;
  font-weight: 800;
  font-family: inherit;
  cursor: pointer;
}
.map-btn.is-active {
  background: #ffe08a;
  border-color: #a97e12;
}
.map-btn-icon {
  font-size: 26px;
}
.map-hint {
  margin: 0 0 18px;
  padding: 12px 26px;
  border-radius: 999px;
  background: #eaf5e2;
  color: #3f6b32;
  font-size: 22px;
  font-weight: 700;
}
.map-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.btn-back {
  padding: 12px 34px;
  border-radius: 999px;
  border: 3px solid #3a2a08;
  background: linear-gradient(180deg, #ffd964 0%, #f0b62c 100%);
  color: #3a2a08;
  font-size: 24px;
  font-weight: 800;
  font-family: inherit;
  cursor: pointer;
}
.countdown {
  font-size: 21px;
  color: #6d8a55;
  font-weight: 700;
}
</style>
