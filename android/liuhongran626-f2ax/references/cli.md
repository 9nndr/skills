# F2AX 命令行与生成报告

以下命令在下载的仓库根目录中执行。[返回快速开始](../README.md)。

## 从终端调用

下面各条命令独立执行。输出目录或 XML 文件必须是新的，重复运行请换名字。

```bash
# 自建样例，可复制运行
python3 -B run.py --repo examples/reader --input examples/reading_card.json --generate outputs/reader --name reading_card
python3 -B run.py --repo examples/catalog --input examples/reading_card.json --xml outputs/reading_preview.xml

# 将 module 和 frame.json 换成自己的路径
python3 -B run.py --repo module --input frame.json --generate outputs/screen --name my_screen
python3 -B run.py --repo module --figma "$FIGMA_URL" --ask-token --generate outputs/from_link
python3 -B run.py --repo module --text "加入书架" --text "关闭" --generate outputs/outline
python3 -B run.py --repo module --input frame.json --out matches.json
```

`--generate` 生成独立目录，项目交付优先使用这一模式。

```text
screen/
├── res/layout/my_screen.xml
├── res/values/my_screen_strings.xml       按需生成
├── res/drawable/my_screen_bg_1.xml        圆角、椭圆或描边
├── res/drawable-nodpi/my_screen_image_2.png  已附带的图片
└── report.json
```

接入时将新资源按子目录合并到目标模块的 `src/main/res/`，保留工程原有的样式、自定义 View 和依赖。先检查同名文件及键。生成器不自动覆盖目标文件，也不复制原页面上的监听器、数据绑定表达式和父布局约束。未指定 `--generate` 或 `--xml` 时仅输出匹配报告。

| 选项 | 用法 |
| --- | --- |
| `--repo`、`--check` | 指向工程或模块，缺省为当前目录。用 `--check` 检查可读布局数量。没有可用布局时也能生成原生 XML |
| `--input`、`--node-id` | 本地节点 JSON、单区域目录或 `-` 标准输入。多节点时指定唯一可见 ID |
| `--generate DIR --name NAME` | 在新目录生成资源包，默认名为 `figma_screen` |
| `--xml FILE` | 只生成布局。保留可用的工程引用，将新增文字内联，不创建圆角、描边和图片文件 |
| `--layout` | 指定候选布局相对于 `--repo` 的精确路径。用于有源码依据的重名消歧 |
| `--px-per-dp`、`--px-per-sp` | 生成默认按 1 px 对应 1 dp，字号默认沿用相同比例。两倍设计稿传 `--px-per-dp 2`。核对既有字号时只有显式提供 `--px-per-sp` 才推算 sp 差异 |
| `--locale`、`--aar` | 按指定语言优先解析 values，例如 zh。可重复提供本地 AAR，只读 values XML |
| `--out` | 将匹配报告另存到新的 JSON 文件 |
| `--settings` | 打开本机模型设置。附加 `--no-browser` 可在本机终端打印私有会话链接 |
| `--ai` | 使用网页中保存的默认模型进行多阶段匹配。默认关闭 |
| `--ai --model ID` | 本次显式指定模型，不读取默认配置。单独使用 `--model` 时只处理并列布局 |
| `--port`、`--base-url`、`--adapter` | 三选一。本机端口、API 基础地址或受信任的 Python 适配器 |
| `--provider` | 使用 `--base-url` 时选择 `openai`（默认）或 `anthropic` 协议 |
| `--api-key-env` | 显式指定服务时供 API 或适配器读取的密钥变量名 |
| `--response-model` | API 将别名解析为不同快照名时，指定预期返回的精确标识 |

## 解读结果

- `generation.layout` 指向新文件。`generation.bindings` 列出实际复用的节点、类、原布局和 XML 路径。`generation.reused` 是写入新布局的已有控件数。`generation.warnings` 提醒哪些效果、位置或资源要检查。
- `status`、`mapping` 和 `layout` 在规则模式下描述命中最佳单一旧布局的情况。可能为 matched、partial、ambiguous 或 no_match。整页可能对应多个旧布局，所以生成阶段还会在同一模块内找唯一控件。同名歧义保留候选，使用原生控件兜底。AI 模式查看 `ai.stages`、`ai.stop` 以及实际绑定的 `properties`。
- `checks` 核对已识别的原控件字号。`references` 是布局或 View Binding 的源码引用。`resource_evidence` 展示字符串与代码引用，单项命中不证明运行时绑定到了某个 View。纯文案输入的序号对应输入顺序。
- 纵向和横向 Auto Layout 转换为 LinearLayout，支持内边距、间距、对齐、权重和两端分布。自由定位使用 FrameLayout 和相对父节点的偏移，需检查不同屏宽。背景支持纯色和基础形状。复杂蒙版、渐变、阴影、混合字体、部分嵌套实例、动态状态及点击逻辑需要开发者继续处理。只生成 Android View XML，不输出 Compose。
- 桌面插件不会获取项目源码。携带图片时仅导出可见图片叶节点和矢量资产，PNG 文件按 1 倍输出，单张上限 8 MiB、总计 24 MiB、最多 100 张。缺少数据的图片保留位置并报告。生成器不会自动下载远程图片。请按设计与工程的授权范围处理文件。
