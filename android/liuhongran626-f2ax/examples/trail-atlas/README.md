# Trail Atlas · F2AX

[Figma 原稿 / Live frame](https://www.figma.com/design/KNsYxaz1m4PVCgccnq0tuJ/Untitled?node-id=1-2) · [原图 / Figma PNG](../../docs/trail-atlas/figma.png) · [Android 渲染 / Android render](../../docs/trail-atlas/android.png) · [生成的 XML / Generated XML](trail_atlas.xml) · [离线复现输入 / Verified input](live-selection.json)

## 实测记录 / Verification

1. 在 Figma 中将画框 `1:2` 的路线距离改成 **9.2 km**，导出 PNG 和原生设计副本。用本地适配程序读取副本，把图层和素材交给项目的导出代码，得到 [Skill 的 JSON 输入](live-selection.json)。在线取稿和桌面插件面板均未在本次运行中验证。
2. 从已安装的 Skill 入口运行带 `--ai` 的命令，使用已保存的 DeepSeek 官方 API 配置。模型 `deepseek-flash` 完成 `planner → selector → generate`，最终状态为 `mapped`。
3. 生成了 21 个 View。模型匹配到一个已有的 `TextView`（`@id/save_route`），该控件的文字、字号、颜色和字重取自设计稿，宽高沿用工程控件的 `wrap_content`。[本次运行报告](ai-report.json)记录了阶段、用量、匹配及属性来源。
4. 将这次输出的资源用 AAPT2 编译和链接，再将原样输出的 XML 用 Layoutlib 渲染。本次单稿核对中，20 个子图层的基础类型均匹配。176 项属性中命中 174 项，未命中的是保存控件的固定宽、高。对齐原稿尺寸后，全图 RGB 通道平均绝对误差由旧版 14.74 降至 5.78（0–255）。字体、行高和透明度由通用生成器处理。

The test started with a node snapshot derived from the real Figma file. The installed Skill called DeepSeek’s official API through its OpenAI-compatible protocol. The [saved report](ai-report.json) records all three stages and the binding for the save action. The generated resources passed AAPT2 compilation and linking, and Layoutlib rendered the unchanged output XML. The direct-link and Figma desktop UI paths were not exercised. The demo Android module includes [Inter under the SIL Open Font License](android/Inter-OFL.txt). In this recorded run the model kept the existing save control’s wrap-content width and height. The older `selection.json` and SVG contain the **8.4 km** starting point for creating your own frame.

## 在个人 Figma 文件中打开

只看设计时，可以把 `trail-atlas.svg` 拖进自己的 Figma Design 文件。要获得包含独立文字图层和图片的原生画框，可以在桌面端用下面的方式创建。

1. 在个人工作区新建空白的 **Design** 文件。
2. 进入 **Plugins → Development → Import plugin from manifest**，选择本目录下的 [figma/manifest.json](figma/manifest.json)。
3. 运行 **Trail Atlas · Create sample frame**，选择本目录里的 `selection.json`。创建的 **Trail Atlas** 画框会自动选中。
4. 若要对外分享此文件，请设为允许持链接者查看，复制所选画框链接，并在未登录窗口确认可以打开。

这是项目自带的原创示例，地图采用程序生成的等高线。首页左侧由 Figma 直接导出 PNG，右侧为 Android Studio Layoutlib 对生成 XML 的渲染。地图插画作为一张图片导入，标题、说明、指标和操作文案都是独立的 Android 文本控件。样例只演示静态页面，无点击或导航行为。

## Open in Figma

Drop the SVG into a personal Figma Design file for a quick look. For an editable native frame, import [figma/manifest.json](figma/manifest.json) as a local development plugin and run **Trail Atlas · Create sample frame**. Choose the bundled [selection.json](selection.json). The plugin creates and selects a frame with separate text and illustration layers. To share your personal file, enable view-only link access, copy the frame link, and verify it in a signed-out window.

## Reproduce the Android XML

First configure DeepSeek in the model settings and install F2AX as described in the [main README](../../README.en.md#codex-skill). From the repository root, invoke the installed entry point with a fresh output directory. This command sends a compact design and candidate summary to your configured model and may incur API charges.

```sh
python3 -B "$HOME/.agents/skills/f2ax/run.py" --repo examples/trail-atlas/android --input examples/trail-atlas/live-selection.json --ai --name trail_atlas --generate outputs/trail-atlas-ai
```

Open `outputs/trail-atlas-ai/report.json` to inspect `decision`, `ai.stages`, `ai.stop`, and `generation.bindings`. Compare `outputs/trail-atlas-ai/res/layout/trail_atlas.xml` with [the layout from the recorded run](trail_atlas.xml). Model responses may vary between runs. For the offline baseline, omit `--ai` and choose another output directory.
