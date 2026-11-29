/**
 * 展项状态机
 *
 * 流程（取自文档「互动流程」）：
 *   hidden  隐藏     植物藏在场景中，游客尚未发现
 *   found   发现     点击后触发动作
 *   opened  打开     果实剖开，角色苏醒
 *   greeted 角色亮相 台词气泡 + 「听故事」按钮
 *   story   故事播放 画中画：视频为主体，角色在右下角
 *   invite  寻找邀请 「去找它」按钮
 *   map     地图索引 指向真实植株，返回键或停留 30s 自动跳转
 *
 * 每次只允许一个植物进入流程；退出地图即回到 hidden。
 */
import { computed, ref } from 'vue'
import { PLANTS, type PlantId } from '../data/plants'

export type Stage = 'home' | 'found' | 'greeted' | 'story' | 'invite' | 'map'

/** 地图页停留多少秒自动回到主界面（文档 P38/P86/P135/P179/P230） */
export const MAP_AUTO_RETURN_MS = 30_000

export function useExhibit() {
  /** 当前阶段 */
  const stage = ref<Stage>('home')
  /** 当前聚焦的植物 */
  const current = ref<PlantId | null>(null)
  /** 已被发现过的植物（用于主界面标记） */
  const discovered = ref<Set<PlantId>>(new Set())
  /** 地图页倒计时（秒） */
  const mapCountdown = ref(Math.floor(MAP_AUTO_RETURN_MS / 1000))

  const currentPlant = computed(() => (current.value ? PLANTS.find((p) => p.id === current.value)! : null))

  function reset() {
    stage.value = 'home'
    current.value = null
    mapCountdown.value = Math.floor(MAP_AUTO_RETURN_MS / 1000)
  }

  /** 游客点击隐藏的植物 */
  function discover(id: PlantId) {
    current.value = id
    discovered.value = new Set([...discovered.value, id])
    stage.value = 'found'
  }

  /** 果实打开、角色苏醒 → 台词气泡 */
  function greet() {
    if (stage.value === 'found' || stage.value === 'greeted') stage.value = 'greeted'
  }

  /** 点击「听故事」→ 画中画视频 */
  function playStory() {
    if (stage.value === 'greeted') stage.value = 'story'
  }

  /** 视频结束 → 寻找邀请 */
  function invite() {
    if (stage.value === 'story') stage.value = 'invite'
  }

  /** 点击「去找它」→ 地图索引 */
  function toMap() {
    if (stage.value === 'invite') {
      stage.value = 'map'
      mapCountdown.value = Math.floor(MAP_AUTO_RETURN_MS / 1000)
    }
  }

  /** 地图页「返回」按钮：回主界面 */
  function backHome() {
    reset()
  }

  /**
   * 退回上一步。
   * 亮相、发现 → 主界面；故事、邀请 → 亮相（故事已播过，不再自动重播）。
   */
  function back() {
    if (stage.value === 'story' || stage.value === 'invite') {
      stage.value = 'greeted'
      return
    }
    reset()
  }

  return {
    stage,
    current,
    currentPlant,
    discovered,
    mapCountdown,
    reset,
    discover,
    greet,
    playStory,
    invite,
    toMap,
    backHome,
    back,
  }
}
