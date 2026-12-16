# Scribe MD

把本地文档转成 Markdown 的 **Agent Skill**（也可当命令行工具用）。

PDF / Word / PowerPoint / EPUB / HTML / RTF / 表格 / 部分电子书 → 一份 Markdown（可选抽出图片、视频）。

PowerPoint 只是**输入**。本项目不生成幻灯片。

仓库：https://github.com/zwt0204/scribe-md

---

## 作为 Skill 给外部 Agent 用

这是一个带 `SKILL.md` 的独立目录。拷到任意支持 Skills 的 Agent 里即可，不依赖原仓库路径。

### 1. 安装到本机 Skill 目录

```bash
git clone https://github.com/zwt0204/scribe-md.git
```

按你用的 Agent，把整个文件夹放到对应位置（目录名建议 `scribe-md`）：

| Agent | 用户级（所有项目） | 当前项目 |
| --- | --- | --- |
| Grok | `~/.grok/skills/scribe-md/` | `./.grok/skills/scribe-md/` |
| Claude Code | `~/.claude/skills/scribe-md/` | `./.claude/skills/scribe-md/` |
| Cursor | `~/.cursor/skills/scribe-md/` | `./.cursor/skills/scribe-md/` |
| Codex / 其他 | 该工具文档里的 skills 目录 | 同左 |

例如 Grok：

```bash
mkdir -p ~/.grok/skills
cp -R scribe-md ~/.grok/skills/scribe-md
```

Agent 读到 `SKILL.md` 后，会在你要求「把这份 PDF/Word 转成 Markdown」时自动选用本 skill。也可以按各工具的约定用斜杠命令手动触发。

### 2. 环境

- Python 3.10+
- 可选：Poppler（`pdftotext`）、`ffmpeg`、Calibre（MOBI/AZW 需要 `ebook-convert`）

核心转换走标准库 + 自带解析器。按格式按需装依赖：

```bash
cd ~/.grok/skills/scribe-md   # 或你拷贝到的目录
python -m pip install -e ".[pdf,office]"
```

| Extra | 用途 |
| --- | --- |
| `pdf` | PDF（pypdf / pdfminer / PyMuPDF） |
| `office` | DOCX / XLSX / RTF / EPUB / HTML |
| `xls` | 旧版 `.xls`（xlrd） |
| `technical` | Docling 技术文档模式 |
| `inspector` | pdf-inspector |
| `anydoc` | firecrawl-anydoc |
| `whisper` | 本地视频转写 |
| `all` | 上面全部 |

不装 extras 也能跑很多格式（自带解析器 + 系统工具）。

### 3. Agent 应调用的命令

在 **skill 根目录** 执行（不要假设外面的仓库在 `PYTHONPATH` 上）：

```bash
python scripts/convert_with_media.py path/to/file.docx --out out
python scripts/convert_with_media.py path/to/file.pdf --out out --with-media images
python scripts/convert_with_media.py path/to/deck.pptx --out out
python scripts/convert_to_md.py path/to/file.pdf --json
```

`--out` 里会有：

- `<stem>.md` — 转出的 Markdown
- `manifest.json` — 来源元数据和媒体清单
- `media/` — 抽出的图片/视频（若开启）
- `image_analysis_tasks.json` — `--image-analysis agent` 时给当前 Agent 看图用的任务文件

详细步骤、约束和路由见 [`SKILL.md`](SKILL.md)。抽取细节见 [`references/`](references/)。

### 4. 可选配置（云端抽取 / 视觉模型 / 图片上传）

MinerU、视觉 LLM、媒体上传**没有内置私有地址**。把 `config.example.toml` 拷成：

- 工作目录下的 `scribe-md.toml`（兼容旧名 `doc-to-md.toml`）
- 或 `~/.config/scribe-md/config.toml`（兼容 `~/.config/doc-to-md/config.toml`）

优先级：配置文件 < 环境变量 < 命令行。

| 用途 | 环境变量 | 命令行 |
| --- | --- | --- |
| 配置文件路径 | `SCRIBE_MD_CONFIG` / `DOC_TO_MD_CONFIG` | `--config` |
| MinerU Token | `MINERU_API_KEY` | `--mineru-api-key` |
| MinerU 地址 | `MINERU_BASE_URL` | `--mineru-base-url` |
| 视觉 API Key | `DOC_TO_MD_LLM_API_KEY` | `--llm-api-key` |
| 视觉 API 地址 | `DOC_TO_MD_LLM_BASE_URL` | `--llm-base-url` |
| 视觉模型 | `DOC_TO_MD_LLM_MODEL` | `--llm-model` |
| 媒体上传地址 | `DOC_TO_MD_UPLOAD_URL` | `--upload-url` |

```bash
python scripts/convert_with_media.py file.docx --out out --config ./scribe-md.toml

# 扫描件 / 复杂排版 PDF
export MINERU_API_KEY=...
python scripts/convert_with_media.py scan.pdf --out out --layout-fidelity high

# 转换时用视觉模型描述图片
export DOC_TO_MD_LLM_API_KEY=...
export DOC_TO_MD_LLM_BASE_URL=https://api.openai.com/v1
export DOC_TO_MD_LLM_MODEL=gpt-4o-mini
python scripts/convert_with_media.py file.docx --out out --image-analysis llm

# 把本地 media/ 链改成你自己的上传地址（必须自己配 endpoint）
export DOC_TO_MD_UPLOAD_URL=https://your.example/upload
python scripts/convert_with_media.py file.docx --out out --upload-media
```

默认 `--image-analysis agent` **不会**调外部 API，只写出任务文件，由当前 Agent 看本地图片。

---

## 目录结构

```
SKILL.md                 给 Agent 的说明（拷到 skills 目录后就会被发现）
scripts/                 给 Agent 调用的 CLI（无需 pip install）
doc_to_md/               Python 库（import 名仍是 doc_to_md）
references/              抽取说明、Markdown 整理规则
config.example.toml      MinerU / 视觉 LLM / 上传配置样例
```

装过 `pip install -e .` 之后也可以：

```bash
scribe-md path/to/file.docx --out out
python -m doc_to_md path/to/file.docx --out out
```

旧命令 `doc-to-md` 仍可用，效果相同。

## 测试

```bash
python scripts/self_test.py
```

离线、不需要密钥、不依赖第三方测试框架。

## License

MIT. See [LICENSE](LICENSE).

---

# Scribe MD (English)

An **agent skill** (and CLI) that converts local documents into Markdown. PDF, Word, PowerPoint, EPUB, HTML, RTF, spreadsheets, and some ebooks in; one Markdown file (plus optional media) out.

PowerPoint files are **inputs**. This project does not generate slide decks.

Repo: https://github.com/zwt0204/scribe-md

## Use it as an external skill

This folder is a self-contained skill: it has a `SKILL.md` plus scripts. Copy the whole directory into any agent that loads skills from disk.

```bash
git clone https://github.com/zwt0204/scribe-md.git
mkdir -p ~/.grok/skills
cp -R scribe-md ~/.grok/skills/scribe-md
```

| Agent | User-wide | Project |
| --- | --- | --- |
| Grok | `~/.grok/skills/scribe-md/` | `./.grok/skills/scribe-md/` |
| Claude Code | `~/.claude/skills/scribe-md/` | `./.claude/skills/scribe-md/` |
| Cursor | `~/.cursor/skills/scribe-md/` | `./.cursor/skills/scribe-md/` |

The host agent should run commands from the skill root via `scripts/`. See [`SKILL.md`](SKILL.md) for routing, constraints, and the image-analysis handshake.

```bash
cd ~/.grok/skills/scribe-md
python -m pip install -e ".[pdf,office]"   # optional extras
python scripts/convert_with_media.py path/to/file.docx --out out
```

Optional config: copy `config.example.toml` to `scribe-md.toml` or `~/.config/scribe-md/config.toml`. CLI flags override env, which override the file. There is no built-in MinerU / LLM / upload host.

After `pip install -e .`:

```bash
scribe-md path/to/file.docx --out out
```

The Python import package remains `doc_to_md` (`python -m doc_to_md ...`). The old CLI name `doc-to-md` still works.

## Tests

```bash
python scripts/self_test.py
```

## License

MIT. See [LICENSE](LICENSE).
