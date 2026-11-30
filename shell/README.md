# 触屏外壳

参照 [scimusmn/stele](https://github.com/scimusmn/stele)。这个目录只全屏打开一个网页。

它不包含植物、台词、故事、图片或六屏状态。那些都在 `../app/`。改展项不要改这里；改全屏、快捷键和空闲重载不要改 `app/src`。

## 运行

先在另一个终端把展项网页跑起来：

```bash
cd app
npm install
npm run dev
```

再开外壳：

```bash
cd shell
npm install
npm start
```

默认打开 `http://127.0.0.1:5173/`。换地址：

```bash
npm start -- --url=http://127.0.0.1:4173/
```

或在运行中按 `Ctrl+,` 写入本机配置。本机配置在 Electron 的 userData 目录，不写回仓库，也不写进 `app/`。

## 快捷键

| 按键 | 作用 |
|---|---|
| Ctrl+, | 外壳设置 |
| Ctrl+R | 重载当前页 |
| Ctrl+Shift+I | 开发工具 |
| Ctrl+H | 隐藏窗口 |
| Ctrl+Q | 退出 |

系统空闲达到配置的秒数后，外壳重新打开起始地址。页面自己的 120 秒回首页仍然留在 `app/`。
