<script setup lang="ts">
/**
 * 主场景：找一找珍奇植物
 *
 * 场景是一张 1920×1080 平面插画（3D 卡通风格），植物用 DOM 图层叠加。
 * 游客点击植物 → 触发「发现」→ 进入角色流程。
 */
import { computed } from 'vue'
import { PLANTS, HOME_COPY, type PlantId } from '../data/plants'

const props = defineProps<{
  discovered: Set<PlantId>
  /** 某株植物是否正在被发现（用于播放晃动动画） */
  activeId: PlantId | null
}>()

const emit = defineEmits<{ (e: 'discover', id: PlantId): void }>()

/** 每个植物的可点击半径（相对基准 1920） */
const HIT_RADIUS = 92

function onPlantClick(id: PlantId) {
  emit('discover', id)
}

const plants = computed(() => PLANTS)
</script>

<template>
  <div class="scene">
    <!-- 场景底图（温室丛林插画） -->
    <img class="scene-bg" src="/assets/scene-greenhouse.jpg" alt="热带温室丛林" />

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

    <!-- 可点击的隐藏植物 -->
    <button
      v-for="p in plants"
      :key="p.id"
      class="hotspot"
      :class="{
        'is-discovered': discovered.has(p.id),
        'is-active': activeId === p.id,
      }"
      :style="{
        left: `${p.hotspot.x}%`,
        top: `${p.hotspot.y}%`,
        width: `${HIT_RADIUS * 2}px`,
        height: `${HIT_RADIUS * 2}px`,
      }"
      :aria-label="`发现${p.name}`"
      @click="onPlantClick(p.id)"
    >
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
  top: 268px;
  transform: translateX(-50%);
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
  animation: point 1.4s ease-in-out infinite;
}
@keyframes point {
  0%,
  100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-8px);
  }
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
.hotspot-ring {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  border: 4px dashed rgba(255, 231, 150, 0.55);
  opacity: 0;
  transition: opacity 0.35s;
}
.hotspot:hover .hotspot-ring,
.hotspot.is-active .hotspot-ring {
  opacity: 1;
}
.hotspot.is-active .hotspot-ring {
  border-style: solid;
  border-color: #ffe08a;
  animation: pulse 1.1s ease-in-out infinite;
}
@keyframes pulse {
  0%,
  100% {
    transform: scale(1);
    box-shadow: 0 0 0 0 rgba(255, 224, 138, 0.55);
  }
  50% {
    transform: scale(1.08);
    box-shadow: 0 0 0 18px rgba(255, 224, 138, 0);
  }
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
  transition: opacity 0.3s;
}
.hotspot:hover .hotspot-label,
.hotspot.is-active .hotspot-label {
  opacity: 1;
}
</style>
