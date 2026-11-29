<script setup lang="ts">
/**
 * 主场景：找一找珍奇植物
 *
 * 场景是一张 1920×1080 平面插画（3D 卡通风格），植物用 DOM 图层叠加。
 * 游客点击植物 → 触发「发现」→ 进入角色流程。
 */
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { PLANTS, HOME_COPY, type PlantId } from '../data/plants'

const SCENE_URL = '/exhibit-art/scene-home.jpg'

const CLUE_SRC: Record<PlantId, string> = {
  pingpo: '/exhibit-art/clues/clue-pingpo.png',
  zhulongcao: '/exhibit-art/clues/clue-zhulongcao.png',
  beiyezong: '/exhibit-art/clues/clue-beiyezong.png',
  keke: '/exhibit-art/clues/clue-keke.png',
  lizhi: '/exhibit-art/clues/clue-lizhi.png',
}

/** 点中之后、亮相之前。只换已经画好的图，晃一下就停。 */
const DISCOVER_FRAMES: Record<PlantId, string[]> = {
  pingpo: ['/exhibit-art/clues/pingpo-pod-closed.png', '/exhibit-art/clues/pingpo-pod-open.png'],
  zhulongcao: ['/exhibit-art/clues/clue-zhulongcao.png'],
  beiyezong: ['/exhibit-art/clues/clue-beiyezong.png'],
  keke: ['/exhibit-art/clues/clue-keke.png', '/exhibit-art/clues/clue-keke-cut.png'],
  lizhi: ['/exhibit-art/clues/clue-lizhi.png', '/exhibit-art/clues/clue-lizhi-cut.png'],
}

const props = defineProps<{
  discovered: Set<PlantId>
  /** 某株植物是否正在被发现 */
  activeId: PlantId | null
  /** 停在主界面上播发现动作 */
  found: boolean
}>()

const emit = defineEmits<{
  (e: 'discover', id: PlantId): void
  (e: 'greet'): void
}>()

const frameIndex = ref(0)
const swaying = ref(false)
let beatTimers: number[] = []

const discoverSrc = computed(() => {
  if (!props.activeId) return ''
  const frames = DISCOVER_FRAMES[props.activeId]
  return frames[Math.min(frameIndex.value, frames.length - 1)]
})

function clearBeat() {
  beatTimers.forEach((id) => window.clearTimeout(id))
  beatTimers = []
}

watch(
  () => props.found,
  (on) => {
    clearBeat()
    frameIndex.value = 0
    swaying.value = false
    if (!on || !props.activeId) return
    const frames = DISCOVER_FRAMES[props.activeId]
    const swayFirst = props.activeId !== 'pingpo'
    swaying.value = swayFirst
    if (frames.length > 1) {
      beatTimers.push(window.setTimeout(() => {
        swaying.value = false
        frameIndex.value = 1
      }, 900))
      beatTimers.push(window.setTimeout(() => emit('greet'), 2100))
    } else {
      beatTimers.push(window.setTimeout(() => emit('greet'), 1400))
    }
  },
)

onBeforeUnmount(clearBeat)

/** 线索图边长（相对 1920×1080 画面） */
const CLUE_SIZE = 300

function onPlantClick(id: PlantId) {
  emit('discover', id)
}

const plants = computed(() => PLANTS)
</script>

<template>
  <div class="scene">
    <!-- 场景底图（温室丛林插画） -->
    <img class="scene-bg" :src="SCENE_URL" alt="热带温室丛林" />

    <!-- 标题牌 -->
    <div class="title-plaque">
      <h1 class="title-main">{{ HOME_COPY.title }}</h1>
      <h2 class="title-accent">{{ HOME_COPY.titleAccent }}</h2>
      <p class="title-sub">{{ HOME_COPY.subtitle }}</p>
    </div>

    <!-- 提示条 -->
    <div class="hint-bar">
      <span class="hint-hand">☝</span>
      <span class="hint-text">{{ HOME_COPY.hint }}</span>
    </div>

    <div v-if="found && activeId" class="discover">
      <img class="discover-clue" :class="{ sway: swaying }" :src="discoverSrc" :alt="activeId" />
    </div>

    <!-- 可点击的隐藏植物 -->
    <button
      v-for="p in plants"
      v-show="!found"
      :key="p.id"
      class="hotspot"
      :class="{
        'is-discovered': discovered.has(p.id),
        'is-active': activeId === p.id,
      }"
      :style="{
        left: `${p.hotspot.x}%`,
        top: `${p.hotspot.y}%`,
        width: `${CLUE_SIZE}px`,
        height: `${CLUE_SIZE}px`,
      }"
      :aria-label="`发现${p.name}`"
      @click="onPlantClick(p.id)"
    >
      <img class="clue" :src="CLUE_SRC[p.id]" :alt="p.name" />
      <span class="hotspot-ring" />
      <span class="hotspot-label">{{ p.name }}</span>
    </button>
  </div>
</template>

<style scoped>
.scene {
  position: absolute;
  inset: 0;
  overflow: hidden;
  background: #0d2b1c;
}

.scene-bg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/* ---- 标题牌 ---- */
.title-plaque {
  position: absolute;
  left: 50%;
  top: 26px;
  transform: translateX(-50%);
  padding: 18px 56px 16px;
  border-radius: 28px;
  background: linear-gradient(180deg, #fdf6e3 0%, #f3e6c6 100%);
  border: 4px solid #ffffff;
  box-shadow: 0 10px 0 rgba(0, 0, 0, 0.18);
  text-align: center;
}
.title-main {
  margin: 0;
  font-size: 54px;
  font-weight: 800;
  color: #2f7d3a;
  letter-spacing: 6px;
  text-shadow: 3px 3px 0 #ffffff;
}
.title-accent {
  margin: 0;
  font-size: 76px;
  font-weight: 900;
  color: #e2572a;
  letter-spacing: 8px;
  text-shadow: 4px 4px 0 #ffffff;
}
.title-sub {
  margin: 6px 0 0;
  font-size: 26px;
  font-weight: 700;
  color: #4a7c3a;
}

/* ---- 提示条 ---- */
.hint-bar {
  position: absolute;
  left: 50%;
  bottom: 28px;
  transform: translateX(-50%);
  z-index: 5;
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 42px;
  border-radius: 999px;
  background: rgba(23, 82, 42, 0.9);
  border: 3px solid #8ed081;
  color: #fff8dc;
  font-size: 30px;
  font-weight: 700;
}
.hint-hand {
  font-size: 40px;
}

/* ---- 植物热区 ---- */
.hotspot {
  position: absolute;
  transform: translate(-50%, -50%);
  background: none;
  border: none;
  padding: 0;
  cursor: pointer;
  display: grid;
  place-items: center;
}
.clue {
  width: 86%;
  height: 86%;
  object-fit: contain;
  filter: drop-shadow(0 10px 14px rgba(0, 0, 0, 0.35));
  pointer-events: none;
}
.hotspot-ring {
  position: absolute;
  inset: 0;
  border-radius: 50%;
  border: 5px solid rgba(255, 224, 138, 0.95);
  box-shadow: 0 0 0 8px rgba(255, 224, 138, 0.25);
  pointer-events: none;
  opacity: 0;
  transition: opacity 0.15s ease;
}
.hotspot-label {
  position: absolute;
  bottom: -6px;
  left: 50%;
  transform: translateX(-50%);
  padding: 4px 16px;
  border-radius: 999px;
  background: #ffe08a;
  color: #4a3a10;
  font-size: 20px;
  font-weight: 800;
  white-space: nowrap;
  opacity: 0;
  transition: opacity 0.15s ease;
}
.discover {
  position: absolute;
  inset: 0;
  z-index: 8;
  display: grid;
  place-items: center;
  background: rgba(5, 21, 13, 0.28);
}
.discover-clue {
  width: 640px;
  height: 640px;
  object-fit: contain;
  filter: drop-shadow(0 18px 24px rgba(0, 0, 0, 0.4));
}
.discover-clue.sway {
  animation: sway-once 0.9s ease-in-out 1;
}
@keyframes sway-once {
  0%,
  100% {
    transform: rotate(0deg);
  }
  40% {
    transform: rotate(-7deg);
  }
  70% {
    transform: rotate(5deg);
  }
}
.hotspot:hover .hotspot-ring,
.hotspot:hover .hotspot-label,
.hotspot:focus-visible .hotspot-ring,
.hotspot:focus-visible .hotspot-label {
  opacity: 1;
}
</style>
