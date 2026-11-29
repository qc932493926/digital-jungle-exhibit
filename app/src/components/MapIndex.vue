<script setup lang="ts">
/**
 * 地图索引页
 *
 * 正文只要求：返回主界面，或停留 30 秒自动返回。
 * 真实平面图还没有，中央只写该株地点，不编造分区。
 */
import { computed } from 'vue'
import type { Plant } from '../data/plants'

const props = defineProps<{
  plant: Plant
  /** 剩余自动返回秒数 */
  countdown: number
}>()

const emit = defineEmits<{ (e: 'back'): void }>()

const SCENE_URL = '/exhibit-art/scene-home.jpg'

/** 猪笼草流程写专区，台词写食虫植物馆，两句都留。 */
const lines = computed(() =>
  props.plant.id === 'zhulongcao'
    ? ['热带花果馆 · 食虫植物专区', '食虫植物馆']
    : ['热带花果馆'],
)
</script>

<template>
  <div class="map-page">
    <img class="map-bg" :src="SCENE_URL" alt="" />

    <div class="map-card">
      <h2 class="map-title">{{ plant.name }}在哪里？</h2>
      <p v-for="line in lines" :key="line" class="map-place">{{ line }}</p>
      <p class="map-note">去看真正的植株。地图还没有园里的平面，先按上面的地点找。</p>
      <div class="map-foot">
        <button class="btn-back" type="button" @click="emit('back')">返回主界面</button>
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
  filter: brightness(0.55);
}
.map-card {
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  width: 920px;
  padding: 48px 56px 40px;
  border-radius: 36px;
  background: linear-gradient(180deg, #fdf8ea 0%, #f0e6cb 100%);
  border: 5px solid #ffffff;
  box-shadow: 0 16px 44px rgba(0, 0, 0, 0.4);
  text-align: center;
  z-index: 10;
}
.map-title {
  margin: 0 0 28px;
  font-size: 48px;
  font-weight: 900;
  color: #23491f;
}
.map-place {
  margin: 0 0 12px;
  font-size: 36px;
  font-weight: 800;
  color: #e2572a;
}
.map-note {
  margin: 18px 0 32px;
  font-size: 22px;
  font-weight: 700;
  color: #4a6740;
}
.map-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.btn-back {
  padding: 14px 36px;
  border-radius: 999px;
  border: 3px solid #3a2a08;
  background: linear-gradient(180deg, #ffd964 0%, #f0b62c 100%);
  color: #3a2a08;
  font-size: 26px;
  font-weight: 800;
  font-family: inherit;
  cursor: pointer;
}
.countdown {
  font-size: 22px;
  color: #6d8a55;
  font-weight: 700;
}
</style>
