# 构建脚本

## `build_storyboard.py`

生成《数字丛林_30秒故事分镜时间轴表_V1.0.xlsx》。

数据源：`docs/任务书正文提取.txt`（从任务一 docx 提取的正文），逐段拆解为可拍摄镜头。
**未新增任务书之外的科学结论**，仅做结构化与编号。

```bash
pip install openpyxl
python scripts/build_storyboard.py
```

产出：`docs/数字丛林_30秒故事分镜时间轴表_V1.0.xlsx`

### 校验

工作簿为 formula-first（473 个活公式），改任一镜头时长，总览与校验列会立即重算。

交付前必须通过 LibreOffice 重算校验：

```bash
python <excel-skill>/scripts/recalc.py docs/数字丛林_30秒故事分镜时间轴表_V1.0.xlsx 90
# 期望：{"status":"success","total_errors":0,"total_formulas":473}
```

当前状态：**427 公式 / 0 错误**，5 株各恰好 30 秒，硬约束未覆盖数均为 0。
