# F2AX · Figma to Android XML

<!-- repo-nav -->
**简体中文** · [English](https://liuhongran626.github.io/F2AX/?lang=en) · [双语展示页](https://liuhongran626.github.io/F2AX/?lang=zh)
<!-- /repo-nav -->

把 Figma 选区转成可编辑的 **Android XML 布局初稿**，优先复用你工程里已有的控件和样式。F2AX 是一个可从命令行运行的 Skill。默认在本地匹配，也可接入大模型选择控件、映射属性。

[免 Key 跑示例](#快速开始) · [查看生成的 XML](examples/trail-atlas/trail_atlas.xml#L229-L242) · [在 Codex 中使用](#codex-skill)

## 从设计稿到 Android

![左侧是 Trail Atlas 的 Figma 原稿，右侧是 F2AX 生成的 XML 在 Android Layoutlib 中的渲染](docs/trail-atlas/comparison.zh-CN.png)

看底部的 **Save route**。这段按钮文字复用了[工程已有的 TextView](examples/trail-atlas/android/src/main/res/layout/trail_saved.xml)。在这次 DeepSeek 实跑中，[生成的 XML](examples/trail-atlas/trail_atlas.xml#L229-L242) 保留了控件的 `wrap_content` 宽高，文字颜色则采用设计稿的 `#F7F4E8`。

[打开 Figma 原稿](https://www.figma.com/design/KNsYxaz1m4PVCgccnq0tuJ/Untitled?node-id=1-2) · [查看 DeepSeek 匹配记录](examples/trail-atlas/ai-report.json) · [复现这次运行](examples/trail-atlas/README.md)

本例从已导出的 Figma 节点开始，工程里有一个候选控件。右图是本次生成的 XML 经过 Android 资源编译、链接后的 Layoutlib 渲染。

## 快速开始

同一张[阅读卡片](examples/reading_card.json)上的「加入书架」，放进两个 Android 工程，会生成什么控件？准备 Python 3.9 或更高版本，[下载项目](https://github.com/liuhongran626/F2AX/archive/refs/heads/main.zip)并解压，或克隆仓库。在项目根目录运行下面的命令。

```bash
python3 run.py --demo --generate outputs/demo
```

这条命令只跑本地规则，无需 API Key、Figma 账号或 Android SDK。打开下面两个 XML，就能看到目标工程如何改变结果。

| 目标工程 | 实际写入的控件 | 生成的文件 |
| --- | --- | --- |
| [阅读器](examples/reader) | 自定义 `ShelfButton`，复用 `@style/ReadingAction` | `outputs/demo/reader/res/layout/reading_card.xml` |
| [商品目录](examples/catalog) | 原生 `Button`，沿用工程里的 `@+id/add` | `outputs/demo/catalog/res/layout/reading_card.xml` |

Windows 可用 `py -3` 代替 `python3`。再次运行时请换一个输出目录。

## 模型配置

要让大模型参与匹配，在项目根目录运行 `python3 run.py --settings`，或双击 macOS 的 [模型设置.command](模型设置.command)／Windows 的 [settings.cmd](settings.cmd)。在本机网页选择服务商和模型，按需填写 API Key，点击「保存并使用」。

![中文模型设置页，DeepSeek 已选中，凭据输入框为空，下方可测试连接或保存模型](docs/model-settings-preview.png)

[查看完整中文设置界面](docs/model-settings.png) · [模型服务商、凭据存储与自定义接口](references/model.md)

加入 `--ai` 后才会调用模型。下面的样例让模型在工程中的「加入书架」和「移出书架」之间，为设计稿上的「放入书架」选择控件。

```bash
python3 run.py --repo examples/reader --input examples/semantic_card.json --ai --generate outputs/ai-card
```

保存配置不会发起推理。「测试连接」会发送一条测试消息，可能计费。预设包含 DeepSeek、智谱 GLM、OpenAI、Claude 和 Gemini，也支持本地或自定义的兼容服务。

## 导出设计稿

F2AX 自带一个在 **Figma 桌面端**运行的导出插件。用它把选中的画框保存为 JSON，再把 JSON 交给 **Codex 里的 F2AX Skill**，就能复用 Android 工程中的已有组件生成布局。

在 Figma 桌面端依次打开 **Plugins → Development → Import plugin from manifest**，选择 [figma-export/manifest.json](figma-export/manifest.json)。选中画框，运行 **F2AX · 导出 Android XML 与 JSON**。

- **配合自己的工程使用**　选择「工程复用 JSON」并保存 `figma-selection.json`。需要图片和图标时先点「附带图片」。
- **直接导出原生 XML**　在「Android XML」标签页复制或保存布局。这个入口不读取 Android 工程。
- **已有选区链接**　带 `node-id` 的链接也支持[直接取稿](references/figma.md)，需要相应的文件权限和 API 配额。

## 在自己的工程中使用

### Codex Skill

在 F2AX 根目录运行一次安装命令。

```bash
python3 install.py
```

在 Codex 中打开**目标 Android 工程**，附上导出的 `figma-selection.json`，发送下面这句话。

```text
$f2ax 用本地规则匹配这份设计稿，复用当前模块已有的控件和样式，生成 Android XML 和配套资源，并列出实际复用的控件。
```

配置好模型后，可将「用本地规则」换成「用默认模型」。Skill 安装到 `~/.agents/skills/f2ax`。若当前会话找不到它，可以重启 Codex。安装器会保留有改动的旧版本。

### 命令行

将 `--input` 换成你导出的文件，让 `--repo` 指向包含 `src/main/res/layout` 的 Android 模块。

```bash
python3 run.py --input "/path/to/figma-selection.json" --repo "/path/to/android-module" --name my_screen --generate outputs/my_screen
```

输出的布局在 `outputs/my_screen/res/layout/my_screen.xml`。同目录树下的 `report.json` 中，`generation.bindings` 记录实际写入的控件及来源，`generation.warnings` 列出需要核对的地方。确认资源名、主题和自定义 View 依赖后，再将 `res/` 合入目标模块，编译预览并接入交互。

## 支持范围与隐私

- **界面**　生成 Android View XML，支持文字、基础形状、图片与常见布局。纯 Compose 工程暂不支持组件复用或 Compose 代码生成。复杂蒙版、渐变、动态列表和运行时状态需人工检查。
- **输入**　Figma 节点可以保留层级和坐标。仅提供截图或文字时，输出只能作为结构草稿。
- **数据**　插件离线导出，工程检索和 XML 生成均在本机完成。启用 AI 匹配时，选定的服务商会收到选区文案、属性及候选控件摘要，可能含类名、资源名和文件名。不会发送完整源码、设计原图或 Figma 令牌。分享报告前请检查其中的路径和文案。

## 参考与测试

[命令行参数和报告字段](references/cli.md) · [Figma 取稿](references/figma.md) · [模型匹配的三个阶段](references/model.md) · [Skill 指令](SKILL.md) · [English Markdown](README.en.md)

```bash
python3 -B -m unittest discover -s tests -v
```

插件测试使用 Node.js。设置 `AAPT2` 和 `ANDROID_JAR` 后，测试还会编译并链接样例资源。缺少相应工具时，该项测试会跳过。
