<script setup lang="ts">
/**
 * 角色亮相 + 故事播放（画中画）
 *
 * 文档要求：
 *  - 游客发现植物后，角色自我介绍并邀请听故事，设置「听故事」选择图标
 *  - 点击后画面自然切换为画中画视频，角色位于右下角，故事画面为主体
 *
 * 技术要点（见《技术选型调研》）：
 *  - 视频用原生 <video>，不要塞进 WebGL 纹理：角色要压在视频之上、对话框再压在角色之上，
 *    DOM + z-index 天然满足，canvas 反而要在 shader 合成上折腾
 *  - 角色是静态 PNG，用 CSS/GSAP 做变换实现「探头/眨眼/挥手/缩回」
 *  - autoplay 策略是硬约束：必须由用户点击触发，不能指望加载即播
 */
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import gsap from 'gsap'
import type { Plant } from '../data/plants'

const props = defineProps<{
  plant: Plant
  /** 当前阶段 */
  stage: 'found' | 'greeted' | 'story' | 'invite'
}>()

const emit = defineEmits<{
  (e: 'greet'): void
  (e: 'play'): void
  (e: 'invite'): void
}>()

const videoRef = ref<HTMLVideoElement | null>(null)
const charRef = ref<HTMLElement | null>(null)
const bubbleRef = ref<HTMLElement | null>(null)

/** 角色当前表情帧 */
const expr = ref<string>('')

/** 表情帧候选：优先用切好的表情图，退化为角色本体 */
const exprAsset = computed(() => `/assets/char/${props.plant.id}/${expr.value || 'idle'}.png`)

watch(
  () => props.stage,
  async (s, old) => {
    if (s === 'greeted' && old === 'found') {
      await nextTick()
      // 角色从果实里探出 + 气泡弹入
      gsap.fromTo(
        charRef.value,
        { x: 60, y: 40, scale: 0.82, opacity: 0 },
        { x: 0, y: 0, scale: 1, opacity: 1, duration: 0.7, ease: 'back.out(1.7)' },
      )
      gsap.fromTo(
        bubbleRef.value,
        { scale: 0.7, opacity: 0, transformOrigin: 'left bottom' },
        { scale: 1, opacity: 1, duration: 0.45, ease: 'back.out(2)', delay: 0.25 },
      )
    }
    if (s === 'invite' && old === 'story') {
      await nextTick()
      gsap.fromTo(
        charRef.value,
        { scale: 1, y: 0 },
        { scale: 1.06, y: -14, duration: 0.5, ease: 'power2.out', yoyo: true, repeat: 1 },
      )
    }
  },
)

/** 视频结束 → 出现寻找邀请 */
function onVideoEnded() {
  emit('invite')
}

/** 视频出错时不能卡死流程 */
function onVideoError() {
  console.warn('[exhibit] 视频加载失败，跳过故事直接进入寻找邀请', props.plant.video)
  emit('invite')
}

/** 循环播放角色待机动作 */
let idleTween: gsap.core.Tween | null = null
function startIdle() {
  stopIdle()
  if (!charRef.value) return
  idleTween = gsap.to(charRef.value, {
    y: -10,
    duration: 1.6,
    ease: 'sine.inOut',
    repeat: -1,
    yoyo: true,
  })
}
function stopIdle() {
  idleTween?.kill()
  idleTween = null
}

watch(
  () => props.stage,
  (s) => {
    if (s === 'greeted' || s === 'invite') startIdle()
    else stopIdle()
  },
  { immediate: true },
)

onBeforeUnmount(stopIdle)

/** 眨眼：随机切换闭眼帧 */
let blinkTimer: number | undefined
function startBlink() {
  blinkTimer = window.setInterval(() => {
    if (props.stage !== 'greeted') return
    expr.value = 'blink'
    setTimeout(() => (expr.value = ''), 130)
  }, 3200)
}
startBlink()
onBeforeUnmount(() => {
  if (blinkTimer) window.clearInterval(blinkTimer)
})
</script>

<template>
  <div class="stage-wrap" :class="`stage-${stage}`">
    <!-- 背景 -->
    <img class="bg" src="/assets/scene-greenhouse.jpg" alt="" />

    <!-- 角色（左下或右下） -->
    <img
      ref="charRef"
      class="character"
      :src="exprAsset"
      :alt="`${plant.name}角色`"
      :class="{
        'is-pip': stage === 'story' || stage === 'invite',
        'is-left': stage === 'greeted',
      }"
    />

    <!-- 台词气泡（DOM 文字，中文渲染清晰） -->
    <div v-if="stage === 'greeted'" ref="bubbleRef" class="bubble">
      <p class="bubble-text">{{ plant.greeting }}</p>
      <button class="btn-listen" @click="emit('play')">
        <span class="btn-icon">▶</span>
        <span>听听我的故事吧！</span>
      </button>
    </div>

    <!-- 画中画：故事视频为主体 -->
    <div v-if="stage === 'story'" class="pip">
      <video
        :ref="(el) => (videoRef = el as HTMLVideoElement)"
        class="pip-video"
        :src="plant.video"
        :poster="`/assets/poster/${plant.id}.jpg`"
        controls
        autoplay
        playsinline
        @ended="onVideoEnded"
        @error="onVideoError"
      />
      <div class="pip-caption">{{ plant.storyTitle }}</div>
    </div>

    <!-- 视频结束后的寻找邀请 -->
    <div v-if="stage === 'invite'" class="bubble bubble-invite">
      <p class="bubble-text">{{ plant.invitation }}</p>
      <button class="btn-find" @click="emit('invite')">
        <span class="btn-pin">📍</span>
        <span>去找我吧！</span>
      </button>
    </div>
  </div>
</template>

<style scoped>
.stage-wrap {
  position: absolute;
  inset: 0;
  overflow: hidden;
  background: #0d2b1c;
}
.bg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  filter: brightness(0.92);
}

/* 角色 */
.character {
  position: absolute;
  left: 1180px;
  bottom: 40px;
  width: 620px;
  height: auto;
  z-index: 20;
  filter: drop-shadow(0 18px 26px rgba(0, 0, 0, 0.4));
  pointer-events: none;
}
.character.is-pip {
  width: 360px;
  left: 1490px;
  bottom: 24px;
}
.character.is-left {
  left: 60px;
  bottom: 30px;
  width: 660px;
}

/* 气泡 */
.bubble {
  position: absolute;
  left: 120px;
  top: 190px;
  width: 780px;
  padding: 34px 44px 30px;
  border-radius: 48px;
  background: linear-gradient(180deg, #fffdf2 0%, #f6ecd2 100%);
  border: 5px solid #ffffff;
  box-shadow: 0 14px 0 rgba(0, 0, 0, 0.16);
  z-index: 30;
}
.bubble::after {
  content: '';
  position: absolute;
  right: -46px;
  bottom: 70px;
  width: 0;
  height: 0;
  border: 26px solid transparent;
  border-left-color: #fffdf2;
  filter: drop-shadow(4px 0 0 #ffffff);
}
.bubble-text {
  margin: 0 0 26px;
  font-size: 33px;
  line-height: 1.62;
  font-weight: 700;
  color: #23491f;
}

/* 按钮 */
.btn-listen,
.btn-find {
  display: inline-flex;
  align-items: center;
  gap: 16px;
  padding: 16px 44px;
  border-radius: 999px;
  border: 4px solid #3a2a08;
  background: linear-gradient(180deg, #ffd964 0%, #f0b62c 100%);
  color: #3a2a08;
  font-size: 32px;
  font-weight: 800;
  font-family: inherit;
  cursor: pointer;
  box-shadow: 0 6px 0 #a97e12;
  transition: transform 0.12s, box-shadow 0.12s;
}
.btn-find {
  background: linear-gradient(180deg, #ffd964 0%, #f0b62c 100%);
}
.btn-listen:active,
.btn-find:active {
  transform: translateY(4px);
  box-shadow: 0 2px 0 #a97e12;
}
.btn-icon {
  display: grid;
  place-items: center;
  width: 46px;
  height: 46px;
  border-radius: 50%;
  background: #3a2a08;
  color: #ffd964;
  font-size: 22px;
}
.btn-pin {
  font-size: 34px;
}

/* 画中画 */
.pip {
  position: absolute;
  left: 84px;
  top: 150px;
  width: 1180px;
  z-index: 25;
}
.pip-video {
  width: 100%;
  border-radius: 22px;
  border: 5px solid #ffffff;
  box-shadow: 0 16px 40px rgba(0, 0, 0, 0.45);
  background: #000;
  display: block;
}
.pip-caption {
  margin-top: 14px;
  display: inline-block;
  padding: 8px 28px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.92);
  color: #23491f;
  font-size: 26px;
  font-weight: 800;
}

.bubble-invite {
  left: 120px;
  top: 260px;
  width: 820px;
}
</style>
