# 数字丛林 · 互动展项

辰山植物园温室「数字丛林」互动触屏展项的内容策划、视觉规格与交互应用。

## 项目性质

这是一个**布放在展厅触屏一体机上的离线互动网页应用**，不是网站、不是小程序。

| 项 | 说明 |
|---|---|
| 交互形态 | 游客在虚拟温室丛林中寻找 5 株隐藏植物，点击后触发角色对话、播放 30 秒故事视频、引导至馆内地图 |
| 运行形态 | 1920×1080 横版，离线一体机，Electron 壳 + 全屏 kiosk 模式 |
| 视频 | 每株 1 条 30 秒故事视频，画中画播放（视频为主体，角色位于右下角） |
| 云依赖 | **运行时零云依赖**。素材（图像/视频）产出后全部本地化 |

## 目录结构

```
.
├── docs/                       # 交付文档（研究、规格、验收）
│   ├── 技术选型调研_互动网页框架与视频生成可行性.md
│   ├── 科学准确性约束清单_验收表.md
│   └── 数字丛林_30秒故事分镜时间轴表_V1.0.xlsx
├── app/                        # Vue 3 交互应用
│   ├── src/
│   │   ├── App.vue             # 根组件，状态机编排
│   │   ├── components/
│   │   │   ├── SceneHome.vue   # 主场景：点击隐藏植物
│   │   │   ├── CharacterStage.vue  # 角色亮相 + 画中画故事
│   │   │   └── MapIndex.vue    # 馆内地图索引
│   │   ├── composables/
│   │   │   ├── useExhibit.ts   # 展项状态机
│   │   │   ├── useIdleReset.ts # 无操作自动回首页
│   │   │   └── useScaleBox.ts  # 1920×1080 等比缩放
│   │   └── data/plants.ts      # 5 株植物内容数据（台词逐字取自任务书）
│   └── public/assets/          # 视觉资产
├── reference/                  # 原始参考资料（任务书内嵌图提取）
└── README.md
```

## 技术选型摘要

> 完整论证见 `docs/技术选型调研_互动网页框架与视频生成可行性.md`

**Vue 3 + Vite + TypeScript + GSAP + 原生 `<video>` + Electron 壳。**

不需要 3D 引擎，也不需要序列帧动画：

- 场景是**单张平面插画**，植物用 DOM 图层叠加
- 角色是**静态 PNG**，「探头/摆手/缩回」由 CSS/GSAP 变换实现
- 「表情」是若干静态 PNG 之间切换
- 视频用原生 `<video>` + CSS 定位做画中画

> ⚠️ **重要修正**：早期调研曾建议 PixiJS v8 或 Three.js r187。复核任务书内 33 张参考图后确认该建议的前提有误——任务书交付的是平面视觉参考，不是 3D 模型。故最终方案不含任何渲染引擎。

关键实现决策：

| 决策 | 理由 |
|---|---|
| 画中画用 `<video>` + CSS，不用 WebGL 纹理 | 角色要压在视频之上、对话框再压在角色之上，DOM + z-index 天然满足；canvas 需在 shader 层做合成 |
| 不引入播放器库（Video.js/xgplayer/hls.js） | 离线本地 mp4 固定机位固定素材，`<video controls autoplay playsinline>` 零依赖零故障面 |
| 自研 ScaleBox（等比缩放） | 实测 `amfe-flexview`/`screen-flex`/`vscode-scale` 均查无此物；业界无权威大屏适配标准库 |
| Electron 而非纯浏览器 kiosk | 官方明确 Windows Assigned Access 的 `IdleTimeOut` 对 Edge kiosk 模式**无效**，超时回首页必须自行实现 |

## 开发

```bash
cd app
npm install
npm run dev          # 开发预览
npm run build        # 产出静态文件到 dist/
```

调试参数：`?debug=1` 显示当前阶段与 idle 倒计时。

## 素材与部署

- 视频：`app/public/media/<plantId>.mp4`，H.264+AAC、1920×1080、30fps、`-movflags +faststart`
- 离线要求：所有资源本地相对路径，无外链
- 触摸硬化：禁文本选中/右键/缩放/下拉刷新，隐藏光标，屏蔽边缘滑出系统手势
- 无操作回首页：页面层 `useIdleReset` + 壳层 `powerMonitor.getSystemIdleTime()` 双保险

## 内容纪律

**所有台词必须与任务书逐字一致**（约束 U-01 / U-02）。
每条成片须逐条核对 `docs/科学准确性约束清单_验收表.md`，其中标记 **[硬]** 的条目违反即判定不合格。
