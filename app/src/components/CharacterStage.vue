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
import type { Plant, PlantId } from '../data/plants'

/** 成片未落地前，用已生成的分镜短片按顺序播。贝叶棕、可可、荔枝还没有片段。 */
const STORY_CLIPS: Partial<Record<PlantId, string[]>> = {
  pingpo: [1, 2, 3, 4, 5, 6, 7, 8, 9].map((n) => `/clips/pingpo-0${n}.mp4`),
  zhulongcao: [1, 2, 3, 4, 5, 6, 7, 8, 9].map((n) => `/clips/zhulongcao-0${n}.mp4`),
}

/** 与片段对齐的旁白。左上角跟这一句走，不固定显示整条故事的标题。 */
const NARRATION: Partial<Record<PlantId, string[]>> = {
  pingpo: [
    '七姐诞的供桌上，为什么会有这种红果？',
    '它就是苹婆，也叫凤眼果。',
    '果期恰在夏末秋初。',
    '红皮黑籽，形似凤眼。',
    '岭南姑娘用它向七姐乞巧。',
    '祈求心灵手巧，生活美满。',
    '它因此得名七姐果。',
    '苹婆结实率不高，供品常不够。',
    '近似的假苹婆，常被请来替代。',
  ],
  zhulongcao: [
    '一只小瓶子挂在叶片末端。',
    '笼盖一直敞开，为什么还能抓虫？',
    '捕虫笼是一片特化的叶子。',
    '蜜液与鲜艳的笼缘吸引昆虫。',
    '湿滑的笼缘让它们滑落笼中。',
    '笼液分解猎物，补给矿质营养。',
    '研究者在广东珠海有了意外发现。',
    '老化的笼液里，竟有蚊子孵化。',
    '一处陷阱，一处成长的水域。',
  ],
}

const props = defineProps<{
  plant: Plant
  /** 当前阶段 */
  stage: 'found' | 'greeted' | 'story' | 'invite'
}>()

const emit = defineEmits<{
  (e: 'greet'): void
  (e: 'play'): void
  (e: 'ended'): void
  (e: 'find'): void
  (e: 'back'): void
}>()

const videoRef = ref<HTMLVideoElement | null>(null)
const audioRef = ref<HTMLAudioElement | null>(null)
const charRef = ref<HTMLElement | null>(null)
const bubbleRef = ref<HTMLElement | null>(null)
const clipIndex = ref(0)
const storyMissing = ref(false)

const storyClips = computed(() => STORY_CLIPS[props.plant.id] ?? [])
const storySrc = computed(() => storyClips.value[clipIndex.value] ?? props.plant.video)
/** 旁白与片段同名：pingpo-02.mp4 → pingpo-02.mp3。画面文件本身无声。 */
const narrationSrc = computed(() => {
  const name = storySrc.value.split('/').pop()?.replace(/\.mp4$/i, '.mp3')
  return storyClips.value.length && name ? `/narration/${name}` : ''
})
const currentLine = computed(() => NARRATION[props.plant.id]?.[clipIndex.value] ?? '')

/** 亮相用新画的单帧招手，不循环换图、不上下平移 */
const SCENE_URL = '/exhibit-art/scene-home.jpg'

/** 进亮相时先探头或好奇，停在招手。只换一次，不循环。 */
const WAKE_POSE: Record<PlantId, [string, string]> = {
  pingpo: ['pingpo/tantou.png', 'pingpo/huishou.png'],
  zhulongcao: ['zhulongcao/tantou.png', 'zhulongcao/zhaoshou.png'],
  beiyezong: ['beiyezong/haoqi.png', 'beiyezong/weixiao-zhaoshou.png'],
  keke: ['keke/haoqi.png', 'keke/zhaoshou.png'],
  lizhi: ['lizhi/haoqi.png', 'lizhi/zhaoshou.png'],
}
const poseFile = ref('')
let wakeTimer: number | undefined

function holdWave() {
  poseFile.value = WAKE_POSE[props.plant.id][1]
}

function playWake() {
  if (wakeTimer) window.clearTimeout(wakeTimer)
  poseFile.value = WAKE_POSE[props.plant.id][0]
  wakeTimer = window.setTimeout(holdWave, 700)
}

const exprAsset = computed(() => `/exhibit-art/characters/${poseFile.value || WAKE_POSE[props.plant.id][1]}`)

onBeforeUnmount(() => {
  if (wakeTimer) window.clearTimeout(wakeTimer)
})

watch(
  () => props.stage,
  async (s, old) => {
    if (s === 'greeted' && old !== 'story' && old !== 'invite') {
      playWake()
      await nextTick()
      gsap.fromTo(charRef.value, { opacity: 0 }, { opacity: 1, duration: 0.35, ease: 'power1.out' })
      gsap.fromTo(
        bubbleRef.value,
        { opacity: 0 },
        { opacity: 1, duration: 0.35, ease: 'power1.out', delay: 0.08 },
      )
    } else if (s === 'greeted') {
      holdWave()
    }
  },
  { immediate: true },
)

async function startPlayback() {
  const video = videoRef.value
  if (!video || props.stage !== 'story' || storyMissing.value) return
  const audio = audioRef.value
  if (audio && narrationSrc.value) {
    audio.src = narrationSrc.value
    audio.currentTime = 0
    audio.play().catch(() => {
      /* 旁白被拦截时画面仍继续 */
    })
  }
  try {
    await video.play()
  } catch {
    video.muted = true
    try {
      await video.play()
    } catch {
      /* 浏览器仍拦截时保留画面 */
    }
  }
}

/** 一条片段结束：还有下一条就接上，否则进入寻找邀请 */
function onVideoEnded() {
  if (clipIndex.value < storyClips.value.length - 1) {
    clipIndex.value += 1
    return
  }
  emit('ended')
}

/** 没有成片、也没有分镜短片时停在全屏提示，不跳过 */
function onVideoError() {
  if (storyClips.value.length === 0) {
    storyMissing.value = true
    return
  }
  console.warn('[exhibit] 分镜短片加载失败', storySrc.value)
}

watch(
  () => props.stage,
  (s) => {
    if (s === 'story') {
      clipIndex.value = 0
      storyMissing.value = false
      nextTick(() => startPlayback())
    }
  },
  { immediate: true },
)

watch(storySrc, () => {
  if (props.stage === 'story') nextTick(() => startPlayback())
})

</script>

<template>
  <div class="stage-wrap" :class="`stage-${stage}`">
    <!-- 背景 -->
    <img v-if="stage !== 'story'" class="bg" :src="SCENE_URL" alt="" />

    <button class="step-back" type="button" @click="emit('back')">返回</button>

    <!-- 角色（左下或右下） -->
    <img
      ref="charRef"
      class="character"
      :src="exprAsset"
      :alt="`${plant.name}角色`"
      :class="{ 'is-pip': stage === 'story' || stage === 'invite' }"
    />

    <!-- 台词气泡（DOM 文字，中文渲染清晰） -->
    <div v-if="stage === 'greeted'" ref="bubbleRef" class="bubble">
      <p class="bubble-text">{{ plant.greeting }}</p>
      <button class="btn-listen" @click="emit('play')">
        <span class="btn-icon">▶</span>
        <span>听故事</span>
      </button>
    </div>

    <!-- 故事铺满 1920×1080 画面，角色叠在右下角 -->
    <div v-if="stage === 'story'" class="story-screen">
      <video
        v-if="!storyMissing"
        :ref="(el) => (videoRef = el as HTMLVideoElement)"
        :key="storySrc"
        class="story-video"
        :src="storySrc"
        autoplay
        playsinline
        @loadeddata="startPlayback"
        @ended="onVideoEnded"
        @error="onVideoError"
      />
      <audio v-if="narrationSrc" ref="audioRef" :src="narrationSrc" />
      <div v-else class="story-missing">
        <p>{{ plant.name }}的故事片段还没到。苹婆和猪笼草可以看。</p>
        <button class="btn-find" type="button" @click="emit('ended')">去找它</button>
      </div>
      <div v-if="currentLine" class="story-hud">
        <p class="pip-caption">{{ currentLine }}</p>
        <div class="story-steps" :aria-label="`第 ${clipIndex + 1} 段，共 ${storyClips.length} 段`">
          <span v-for="(_, i) in storyClips" :key="i" :class="{ on: i <= clipIndex }" />
        </div>
      </div>
    </div>

    <!-- 视频结束后的寻找邀请 -->
    <div v-if="stage === 'invite'" class="bubble bubble-invite">
      <p class="bubble-text">{{ plant.invitation }}</p>
      <button class="btn-find" @click="emit('find')">
        <span class="btn-pin">📍</span>
        <span>去找它</span>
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
  right: 24px;
  bottom: 0;
  width: auto;
  height: 900px;
  max-width: 720px;
  object-fit: contain;
  object-position: bottom center;
  z-index: 20;
  filter: drop-shadow(0 18px 26px rgba(0, 0, 0, 0.4));
  pointer-events: none;
}
.character.is-pip {
  height: 420px;
  right: 16px;
  bottom: 8px;
}

/* 气泡 */
.bubble {
  position: absolute;
  right: 680px;
  top: 250px;
  width: 680px;
  padding: 28px 36px 24px;
  border-radius: 40px;
  background: linear-gradient(180deg, #fffdf2 0%, #f6ecd2 100%);
  border: 5px solid #ffffff;
  box-shadow: 0 14px 0 rgba(0, 0, 0, 0.16);
  z-index: 30;
}
.bubble::after {
  content: '';
  position: absolute;
  right: -28px;
  top: 42%;
  width: 0;
  height: 0;
  border: 24px solid transparent;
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

/* 故事画面铺满展项，不再嵌一块小窗 */
.story-screen {
  position: absolute;
  inset: 0;
  z-index: 10;
  background: #000;
}
.story-video {
  width: 100%;
  height: 100%;
  object-fit: contain;
  background: #000;
  display: block;
}
.story-missing {
  margin: 0;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 28px;
  color: #fffdf2;
  font-size: 40px;
  font-weight: 800;
}
.story-missing p {
  margin: 0;
}
.step-back {
  position: absolute;
  top: 28px;
  right: 28px;
  z-index: 40;
  padding: 12px 28px;
  border: 3px solid #3a2a08;
  border-radius: 999px;
  background: rgba(255, 248, 220, 0.94);
  color: #3a2a08;
  font-size: 26px;
  font-weight: 800;
  font-family: inherit;
  cursor: pointer;
}
.story-hud {
  position: absolute;
  left: 36px;
  top: 28px;
  z-index: 40;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 12px;
  max-width: 760px;
}
.pip-caption {
  display: inline-block;
  margin: 0;
  padding: 8px 28px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.92);
  color: #23491f;
  font-size: 26px;
  font-weight: 800;
}
.story-steps {
  display: flex;
  gap: 8px;
}
.story-steps span {
  width: 36px;
  height: 8px;
  border-radius: 99px;
  background: rgba(255, 255, 255, 0.35);
}
.story-steps span.on {
  background: #ffe08a;
}

.bubble-invite {
  right: 680px;
  top: 280px;
  width: 680px;
}
</style>
