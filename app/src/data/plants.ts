/**
 * 数字丛林 · 展项内容数据
 *
 * 来源：《任务一 互动内容策划与平面视觉成果制作》文档
 * - 台词：逐字取自文档，验收时须与原文一致（约束 U-01 / U-02）
 * - 互动流程：隐藏 → 发现 → 打开 → 角色苏醒 → 故事播放 → 寻找真身 → 地图索引
 *
 * 注意：所有台词不得擅自改写。若需修改，须同步更新《科学准确性约束清单_验收表.md》。
 */

export type PlantId = 'pingpo' | 'zhulongcao' | 'beiyezong' | 'keke' | 'lizhi'

export interface Plant {
  id: PlantId
  name: string
  /** 拉丁名，用于角标 */
  latin: string
  /** 核心吸引点 */
  hook: string
  /** 隐藏线索：在场景中的提示（不得承诺现场一定有成熟果实） */
  hiding: string
  /** 点击后的触发描述 */
  trigger: string
  /** 角色亮相台词（逐字取自文档） */
  greeting: string
  /** 视频结束后的寻找邀请（逐字取自文档） */
  invitation: string
  /** 角色性格 */
  persona: string
  /** 表情 */
  expressions: string[]
  /** 动作 */
  actions: string[]
  /** 故事标题 */
  storyTitle: string
  /** 故事副标题 */
  storySubtitle: string
  /** 视频文件名（public/media/ 下） */
  video: string
  /** 视频文件名（不含扩展名），用于断点续播 */
  videoBase: string
  /** 真实植株所在位置（地图页标注） */
  location: string
  /** 场景热点坐标（百分比，相对 1920×1080 基准） */
  hotspot: { x: number; y: number }
  /** 约束编号，便于验收追溯 */
  constraints: string[]
}

export const PLANTS: Plant[] = [
  {
    id: 'pingpo',
    name: '苹婆',
    latin: 'Sterculia monosperma',
    hook: '一颗红色果荚，里面竟然藏着几颗黑亮的眼睛。',
    hiding: '红色果荚藏在丛林叶片之间，偶尔轻轻晃动。',
    trigger: '果荚突然缩回去，随后又探出来；缓缓裂开，几颗黑亮的种子露出来。',
    greeting:
      '哎呀，被你发现啦！我叫苹婆，也叫凤眼果。我的红色小外套里，可藏着几颗黑亮亮的小眼睛呢！' +
      '你知道吗？我还曾经出现在岭南的七夕节日里！想不想听听我的故事。',
    invitation: '我的故事讲完啦！想认识真正的我吗？快去温室里找找我的真身吧！',
    persona: '一个喜欢躲起来、被发现后又忍不住炫耀自己宝贝的小精灵。',
    expressions: ['害羞', '好奇', '爱恶作剧'],
    actions: ['打开果荚', '探头', '眨眼', '挥手', '缩回去'],
    storyTitle: '七姐诞的供桌上，为什么有它？',
    storySubtitle: '一颗凤眼果的岭南节日记忆',
    video: '/media/pingpo.mp4',
    videoBase: 'pingpo',
    location: '热带花果馆',
    hotspot: { x: 86, y: 46 },
    constraints: ['A-01', 'A-02', 'A-04', 'U-01', 'U-02', 'U-03'],
  },
  {
    id: 'zhulongcao',
    name: '猪笼草',
    latin: 'Nepenthes',
    hook: '一只始终敞着口的小瓶子，为什么能抓住昆虫？',
    hiding: '猪笼草藏在绿色叶片之间，几只捕虫笼自然垂挂，利用瓶状轮廓吸引游客寻找。',
    trigger: '笼身轻轻晃动，笼盖保持自然展开，角色从笼身探出脑袋。',
    greeting:
      '嗨，被你发现啦！我叫猪笼草。你看到我头顶的小盖子了吗？它打开以后，可不会像捕蝇草那样合起来哦！' +
      '那我究竟是怎么抓虫的呢？想知道的话，听听我的故事吧！',
    invitation:
      '我的故事讲完啦！原来我的小笼子里，还有这么多秘密！想亲眼看看真正的我吗？快去食虫植物馆找找吧！',
    persona: '一个聪明、沉着、有点小得意的捕虫高手；善于设计机关、耐心等待的自然观察家。',
    expressions: ['神秘', '好奇', '得意', '惊喜', '开心'],
    actions: ['探头', '眨眼', '招手', '指向捕虫笼', '双手叉腰'],
    storyTitle: '捕虫笼里的意外住客',
    storySubtitle: '一只敞开的陷阱，如何成为微型生态空间？',
    video: '/media/zhulongcao.mp4',
    videoBase: 'zhulongcao',
    location: '食虫植物馆',
    hotspot: { x: 74, y: 38 },
    constraints: ['B-02', 'B-03', 'B-05', 'U-01', 'U-02', 'U-03'],
  },
  {
    id: 'beiyezong',
    name: '贝叶棕',
    latin: 'Corypha umbraculifera',
    hook: '一片树叶，为什么能变成一本书？',
    hiding: '贝叶棕藏在层层绿色植物之间，巨大的扇形叶片与周围植物融为一体，只露出部分叶片轮廓。',
    trigger: '扇形叶片轻轻摇动并舒展开来，角色从叶片中心位置探出脑袋。',
    greeting:
      '咳咳！被你找到我了！我叫贝叶棕！看见我头顶这把大蒲扇了吗？别看它只是片叶子，它可非常厉害！' +
      '经过加工，我的叶片还能变成可以刻字的书页呢！想知道人们是怎么把故事写在树叶上的吗？听听我的故事吧！',
    invitation:
      '我的故事讲完啦！原来，一片叶子也能记下这么多知识！想看看真正的我吗？' +
      '快去热带花果馆，找找那把高高举起的绿色大蒲扇吧！',
    persona: '一个沉稳、温和、有学问、略带自豪感的植物文化收藏家。',
    expressions: ['思考', '好奇', '得意', '惊喜', '专注'],
    actions: ['托腮', '观察', '微笑招手', '轻轻挥动叶片', '手持铁笔，在贝叶书页上刻写'],
    storyTitle: '一片叶子，怎么变成一本书？',
    storySubtitle: '贝叶棕与傣族贝叶经',
    video: '/media/beiyezong.mp4',
    videoBase: 'beiyezong',
    location: '热带花果馆',
    hotspot: { x: 18, y: 55 },
    constraints: ['C-01', 'C-02', 'C-03', 'U-01', 'U-02', 'U-03'],
  },
  {
    id: 'keke',
    name: '可可',
    latin: 'Theobroma cacao',
    hook: '巧克力，真的长在树上吗？',
    hiding: '可可藏在热带丛林的树木之间，长椭圆形果实直接生长在树干或较粗的枝条上。',
    trigger: '果实轻轻晃动，画面通过剖面转场揭示内部被白色果肉包裹的种子。',
    greeting:
      '嘿！被你发现啦！我叫可可！别看我长得像个小橄榄球，我肚子里可藏着巧克力的原料呢！' +
      '想知道它们是怎么变成香喷喷的巧克力的吗？听听我的故事吧！',
    invitation:
      '我的故事讲完啦！原来巧克力还有这么多秘密！想看看真正的我吗？快去热带花果馆找找吧！' +
      '记得留意我的树干，说不定还能发现小花或果实呢！',
    persona: '一个活泼、机灵、略带神秘感的「风味发明家」，喜欢卖关子，也乐于向游客揭开秘密。',
    expressions: ['神秘', '好奇', '得意', '惊喜', '开心'],
    actions: ['探头', '眨眼', '招手', '双手叉腰', '展示可可豆', '指向自己的果实剖面'],
    storyTitle: '巧克力，真的长在树上吗？',
    storySubtitle: '从可可果到巧克力的奇妙变化',
    video: '/media/keke.mp4',
    videoBase: 'keke',
    location: '热带花果馆',
    hotspot: { x: 30, y: 40 },
    constraints: ['D-02', 'D-03', 'D-04', 'U-01', 'U-02', 'U-03'],
  },
  {
    id: 'lizhi',
    name: '荔枝',
    latin: 'Litchi chinensis',
    hook: '果子还没熟，买卖已经谈好了？宋代人怎样把荔枝送到远方？',
    hiding: '荔枝藏在绿色叶片之间，利用羽状复叶和一串红色果实作为视觉线索。',
    trigger: '叶片轻轻摇动，一颗红色果实从叶片后探出，随后通过果实剖面转场。',
    greeting:
      '嘿！被你发现啦！我叫荔枝！你知道吗？宋代有位叫蔡襄的人，专门为我写了一本《荔枝谱》！' +
      '里面还记着一件有趣的事：我花刚开，买卖就已经谈好了！想知道古人怎么保存我、把我送到远方吗？听听我的故事吧！',
    invitation:
      '我的故事讲完啦！原来古人不只会欣赏我的滋味，还会提前安排果园买卖，想办法把我保存下来！' +
      '想看看真正的我吗？快去热带花果馆找找吧！记得看看我的叶子，果实可不一定随时都在哦！',
    persona: '一个热情、机灵、有点急性子的小家伙，知道自己曾被古人争相品尝，还被写进《荔枝谱》。',
    expressions: ['神气', '好奇', '得意', '着急', '惊喜', '开心'],
    actions: ['探头', '眨眼', '招手', '双手叉腰', '快速奔跑', '擦汗', '展示剥开的荔枝', '拿着书本介绍故事'],
    storyTitle: '果子还没熟，买卖已经谈好了',
    storySubtitle: '蔡襄《荔枝谱》里的果园交易与保鲜智慧',
    video: '/media/lizhi.mp4',
    videoBase: 'lizhi',
    location: '热带花果馆',
    hotspot: { x: 62, y: 62 },
    constraints: ['E-02', 'E-03', 'E-05', 'U-01', 'U-02', 'U-03'],
  },
]

export const PLANT_MAP: Record<PlantId, Plant> = Object.fromEntries(
  PLANTS.map((p) => [p.id, p]),
) as Record<PlantId, Plant>

/** 主界面文案（取自 image1 主界面参考） */
export const HOME_COPY = {
  title: '找一找',
  titleAccent: '珍奇植物',
  subtitle: '点击你发现的植物，认识它的故事吧！',
  hint: '在这里你发现了一种奇特的热带植物，快来认识它吧！',
}

/** 地图页按钮（取自 image10 / image17 地图参考） */
export const MAP_BUTTONS = [
  { id: 'map', label: '馆内地图' },
  { id: 'route', label: '路线指引' },
  { id: 'find', label: '寻找要找' },
]

/** 地图页底部提示 */
export const MAP_HINT = '请根据线路指引，在馆内寻找它。'
