# 数字丛林 · 交互应用

Vue 3 + Vite + TypeScript + GSAP。布放在展厅触屏一体机上的离线互动应用。

完整说明见 [../README.md](../README.md)。

## 开发

```bash
npm install
npm run dev          # 开发预览
npm run build        # 产出静态文件到 dist/
npm run preview      # 预览生产构建
```

调试：`?debug=1` 显示当前阶段与 idle 倒计时。

## 目录

```
src/
├── App.vue                 根组件，状态机编排
├── components/
│   ├── SceneHome.vue       主场景：点击隐藏植物
│   ├── CharacterStage.vue  角色亮相 + 画中画故事
│   └── MapIndex.vue        馆内地图索引
├── composables/
│   ├── useExhibit.ts       展项状态机（home→found→greeted→story→invite→map）
│   ├── useIdleReset.ts     无操作自动回首页
│   └── useScaleBox.ts      1920×1080 等比缩放
└── data/plants.ts          5 株植物内容数据
public/
├── assets/
│   ├── scene-greenhouse.jpg   场景底图（1920×1080）
│   ├── map-interior.jpg       室内地图插画
│   ├── char/<id>/idle.png     角色立绘（透明底）
│   └── poster/<id>.jpg        视频封面
└── media/<id>.mp4             30 秒故事视频（待生成）
```

## 资产缺口

| 缺什么 | 说明 |
|---|---|
| `public/media/*.mp4` | 5 条 30 秒故事视频，H.264+AAC / 1920×1080 / 30fps / faststart |
| `public/assets/char/<id>/<表情>.png` | 表情帧，命名如 `happy.png`、`wonder.png`、`blink.png`；当前只有 `idle.png` |

## 注意事项

- **台词不可改**：所有台词取自任务书，逐字一致（约束 U-01 / U-02）
- **切勿在 resize 时 reload**：无人值守展项会自重启
- **视频必须由点击触发**：浏览器 autoplay 策略限制
- `cursor: none` 是刻意的：展机为纯触屏，隐藏鼠标指针
- 全屏外壳在 `../shell/`。这里不要写 kiosk 窗口、快捷键或 Electron。壳也不要反过来读本目录的源码
