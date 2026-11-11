# PDF 解析模型评测管线（Benchmark Harness）

本目录提供一套基于 SQLite 数据库（[`benchmark.db`](benchmark.db)）的可扩展评测管线 [`harness.py`](harness.py)，用于对不同 PDF 解析模型进行增量对比评测与模型选型。

> **注意**：`build.sh` 仅打包 `manifest.json bootstrap.js prefs.js content locale`，`benchmark/` 目录不会进入最终发布的 `.xpi` 插件包。

---

## 1. 数据库结构（`benchmark.db`）

所有样本元数据、模型配置、解析出的 Markdown 文本、任务续接 ID 以及视觉评测打分均持久化在 [`benchmark.db`](benchmark.db) 中，同时在 [`dataset/`](dataset/) 下保留单页 `source.pdf`、`source.png` 及各模型的 `.md` 文件快照以便 Agent 视觉检视：

| 表名 | 主键 | 作用与增量复用机制 |
| :--- | :--- | :--- |
| `categories` | `category_id` | 版面类别定义、中文名称、描述及评分维度权重（`rubric_json`） |
| `samples` | `sample_id` | 单页测试样本元数据、来源 Zotero Key、页码、文件 `pdf_sha256`、`source.pdf` / `source.png` 相对路径 |
| `models` | `model_id` | 待测模型配置（支持 `mineru-cloud`、`paddleocr`、`custom-http`）与启用状态（`enabled`） |
| `parsed_outputs` | `(sample_id, model_id)` | 缓存每次解析的完整 Markdown 正文、图片列表、云端任务 `remote_job_id`（支持中断续接）与 `pdf_sha256` |
| `evaluations` | `(sample_id, model_id)` | 缓存视觉评测总分（`overall_score`）、分项得分（`dimension_scores_json`）与评语（`notes`） |
| `category_reports` | `category_id` | 缓存各类别的详细视觉评测报告全文（`report_markdown`）与汇总 JSON |

---

## 2. 常用命令速查

### 查看当前数据库覆盖率与得分矩阵
```sh
uv run --no-project python benchmark/harness.py status
```

### 沿三个维度增量扩展

#### 维度一：新增版面类别（Category）
```sh
uv run --no-project python benchmark/harness.py add-category \
  chinese_mixed "中英混排与古籍报告" \
  --desc "中文排版、中英公式混排、复杂中文多栏报告" \
  --rubric '{"layout_order": 0.4, "cjk_ocr": 0.4, "formula_table": 0.2}'
```

#### 维度二：新增单页样本（Sample）
支持直接传入 Zotero 附件 Key（自动从 `~/Zotero/storage/<KEY>/` 查找 PDF）或任意本地 PDF 路径，自动切出优化体积后的单页 `source.pdf` 与 150 DPI `source.png` 并写入数据库：
```sh
# 先渲染预览图供视觉筛选（可选）
uv run --no-project --with pymupdf python benchmark/harness.py preview RBJEF8W4 28

# 导出并注册样本
uv run --no-project --with pymupdf python benchmark/harness.py add-sample \
  algorithms_code algo_06 RBJEF8W4 28 \
  --desc "Multi-speaker dialogue cloning & multi-turn directing prompts"
```

#### 维度三：新增待测模型（Model）
```sh
# 注册新模型或开启已有配置（如开启强制 OCR 的 mineru-vlm-ocr）
uv run --no-project python benchmark/harness.py add-model \
  mineru-vlm-ocr mineru-cloud \
  '{"model_version": "vlm", "is_ocr": true, "enable_formula": true, "enable_table": true, "language": "ch"}' \
  --desc "MinerU 云端 v4 API (vlm + 强制全文 OCR)"
```

---

## 3. 增量运行解析与视觉评测

### 第一步：增量请求 API（仅跑缺失的 `sample × model` 组合）
`run` 命令会自动比对 `parsed_outputs` 表与 `samples.pdf_sha256`，**已完成的组合直接复用，绝不重复请求 API**：
```sh
# 运行所有启用模型的增量缺失任务
uv run --no-project python benchmark/harness.py run

# 或仅针对指定模型 / 类别 / 样本运行
uv run --no-project python benchmark/harness.py run --models mineru-vlm-ocr --categories algorithms_code
```

### 第二步：查看待评测项并录入 Subagent 视觉评分
```sh
# 列出已完成解析但尚未录入视觉评分的 (sample_id, model_id)
uv run --no-project python benchmark/harness.py pending-evals

# 派出 Subagent 对比 source.png 与 outputs/<model>.md 后录入评分
uv run --no-project python benchmark/harness.py record-eval \
  algo_01 mineru-vlm-ocr 8.5 \
  --dims '{"block_formatting": 9.0, "token_syntax_fidelity": 8.0, "float_isolation": 8.5}' \
  --notes "OCR resolved missing Fig 10 text"
```

### 第三步：从数据库重新生成汇总报告
```sh
uv run --no-project python benchmark/harness.py report
```
结果将自动更新至 [`benchmark/REPORT.md`](REPORT.md)。
