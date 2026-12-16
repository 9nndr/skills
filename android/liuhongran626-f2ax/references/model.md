# F2AX 模型接入与多阶段组件匹配

模型负责检索词、候选取舍和属性来源。程序只从当前工程的已解析控件中取值，校验模型的选择，再本地生成 XML。桌面插件的直接 XML 导出保持离线。要让模型结合工程匹配，使用选区 JSON、已授权的链接或可见文字。

## 网页设置

运行 `python3 -B run.py --settings` 打开本机设置页。右上角可切换中文和英文，已保存的模型配置共用。选择服务商并核对地址，确认预选模型并按需填写密钥，点「保存并使用」。默认地址及协议可编辑。服务返回的模型快照名不同时，在「高级设置」里填写预期的精确返回名。

- **选择模型**。常用服务有离线预设，首次添加默认选中 [DeepSeek Flash](https://api-docs.deepseek.com/zh-cn/)。可以从下拉菜单选择其他模型。预设仅供快速填写，不保证账号有权限。
- **获取模型列表**。点击按钮后，程序向当前基础地址追加 `/models` 发送一次 GET，例如 [DeepSeek 模型列表](https://api-docs.deepseek.com/zh-cn/api/list-models/) 或 [Claude 模型列表](https://platform.claude.com/docs/en/api/models/list)。这一步只使用当前服务的认证信息，不发送设计、工程摘要或推理提示词。页面仅展示首批返回的有效 ID，最多 500 个。请选择支持对应对话协议并能输出 JSON 的模型。接口未开放或列表不完整时，可保留原选择或选「手动输入其他模型」。查询不会自动保存。
- **切换和删除**。点击「添加模型」可保留多套配置。切换时选择对应条目，点击「保存并使用」。删除默认模型后需重新选择。已保存的密钥不会返回浏览器，留空可保留，重新填写可替换。更换地址或协议后需重新提供密钥。切换至「无需密钥」或「使用环境变量」并保存会移除对应的系统凭据。
- **本机存储**。新安装使用 `~/.config/f2ax/models.json`。如果只有旧版的 `~/.config/figma-android-mapper/models.json`，F2AX 会继续读写原文件。两者同时存在时优先使用新路径。文件只含非密钥设置及随机标识。macOS 使用系统钥匙串，凭据服务名沿用 `Figma Android Mapper`，已有 Key 无需重填。Windows 和 Linux 保存密钥需在同一 Python 环境安装 [keyring](https://keyring.readthedocs.io/en/latest/)（`python -m pip install keyring`），启用 Windows 凭据管理器或 Linux Secret Service。若不可用可选环境变量，输入以 `_API_KEY` 结尾的专用名称，例如 `MODEL_API_KEY`。启动设置页和执行匹配的进程都需要能读取该变量。无认证本机服务可选「无需密钥」。
- **使用范围**。网页只在 `127.0.0.1` 的临时端口提供服务。点击「退出设置」或空闲 30 分钟后服务结束，已保存的模型仍可使用。`--settings --no-browser` 会在本机终端输出一次会话的私有地址，请勿分享。保存、编辑和删除均不调用模型。「测试连接」单独确认后只发一条固定 JSON 请求，不带设计或工程信息，可能计费。
- **优先级**。仅传 `--ai` 时读取已保存的默认模型。`--ai --model ...` 使用显式参数，不继承保存的地址或密钥。默认没有 AI 请求。自定义 Python 适配器仍需命令行显式指定，不能从网页配置可执行文件。

## 一次对照

先看 [自建阅读卡片](../examples/semantic_card.json)。新文案是“放入书架”，已有工程同时有“加入书架”和“移出书架”。下面两次执行使用相同工程和输入。请先将 `MODEL_ID` 设为可用模型的真实标识，并根据服务调整端口。

```bash
python3 -B run.py --repo examples/reader --input examples/semantic_card.json --generate outputs/baseline --name reading_card --px-per-sp 1
python3 -B run.py --repo examples/reader --input examples/semantic_card.json --generate outputs/model --name reading_card --px-per-sp 1 --ai --model "$MODEL_ID" --port 11434
```

比较两个目录的 `report.json` 和 `res/layout/reading_card.xml`。核对新文案、18 sp 字号、已有按钮的高度、样式以及是否错误选择了反向操作。模型可能找不到可信的复用对象。不要用单一演示推算准确率。

## 选择模型服务

已有网页配置时使用 `--ai`。也可以用 `--ai --model "$MODEL_ID"` 为本次执行指定服务。每次只选一种接入方式。省略模型参数可离线匹配本地输入。单独使用 `--model` 只在多个布局并列时向本机服务请求消歧。

| 使用场景 | 附加参数 | 请求方式 |
| --- | --- | --- |
| 本机无鉴权的兼容服务 | `--port 11434`（默认值） | `http://127.0.0.1:11434/v1/chat/completions` |
| Chat Completions 兼容服务 | `--base-url "$MODEL_BASE_URL" --provider openai` | 追加 `/chat/completions`，有密钥时使用 Bearer |
| Anthropic Messages 服务 | `--base-url "$MODEL_BASE_URL" --provider anthropic` | 追加 `/messages`，有密钥时使用 `x-api-key` |
| 独立登录、私有 SDK 或其他协议 | `--adapter /absolute/path/bridge.py` | 每个阶段调用一次指定的 Python 脚本 |

### 用自己的 API

`--provider` 表示接口格式。下表列出官方基础地址示例，选择服务前请核对账号、地域和可用模型。基础地址保留版本前缀，末尾可有斜杠。不要拼接请求方法、查询参数或密钥。

| 服务及官方文档 | `--provider` | `--base-url` |
| --- | --- | --- |
| [智谱 GLM](https://docs.bigmodel.cn/cn/guide/develop/openai/introduction) | `openai` | `https://open.bigmodel.cn/api/paas/v4` |
| [DeepSeek](https://api-docs.deepseek.com/) | `openai` | `https://api.deepseek.com` |
| [OpenAI Chat Completions](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create) | `openai` | `https://api.openai.com/v1` |
| [Gemini OpenAI 兼容接口](https://ai.google.dev/gemini-api/docs/openai) | `openai` | `https://generativelanguage.googleapis.com/v1beta/openai` |
| [Claude Messages](https://platform.claude.com/docs/en/api/messages/create) | `anthropic` | `https://api.anthropic.com/v1` |

在本机的密钥管理工具或运行环境中设置对应服务的密钥，示例使用 `MODEL_API_KEY`。把 `MODEL_ID` 设为当前账号可用的模型 ID。以下命令任选一条，都会向相应服务发送自建阅读卡片摘要并可能产生费用。换服务时也要切换到该服务的密钥。不要在命令行、项目文件或聊天中粘贴密钥。

```bash
# 用兼容接口，例如智谱 GLM
python3 -B run.py --repo examples/reader --input examples/semantic_card.json \
  --ai --provider openai --base-url https://open.bigmodel.cn/api/paas/v4 \
  --model "$MODEL_ID" --api-key-env MODEL_API_KEY --generate outputs/chat-card

# 用原生 Messages 接口
python3 -B run.py --repo examples/reader --input examples/semantic_card.json \
  --ai --provider anthropic --base-url https://api.anthropic.com/v1 \
  --model "$MODEL_ID" --api-key-env MODEL_API_KEY --generate outputs/messages-card
```

- 同一服务下换模型只改 `--model`。省略 `--provider` 时，`--base-url` 默认走 Chat Completions。仅支持能接受非流式文本请求并按指令返回 JSON 的模型。原生 Responses、其他协议或需要签名的网关可走适配器。上表用于配置参考，自动化测试使用模拟服务。
- 服务若返回 `model`，默认要求它等于请求名。使用别名且服务返回不同的快照名时，请查明真实标识后加 `--response-model "$SNAPSHOT_ID"`，此时每次回复都必须带该标识。报告的 `ai.model` 和 `ai.response_model` 分别记录请求名和显式指定的返回名。
- `--api-key-env` 只接受环境变量名。省略时不自动读取现有模型密钥。设置了变量名但没有有效值会在发请求前报错。网络请求只通过认证头带密钥。主程序不会自动加载项目里的 `.env` 或模型路由。
- 远程连接必须使用 HTTPS。本机 `127.0.0.1`、`localhost` 或 `[::1]` 可用 HTTP，带认证的本机服务也可显式传 `--base-url`。内置 HTTP 客户端不读取代理环境变量，不跟随重定向。请核实服务地址和转发策略，尤其是要发送私人设计或工程摘要时。
- 失败时先看阶段和状态码。401 或 403 检查密钥及权限，404 检查版本路径和模型，429 检查额度或频率。若提示 JSON 格式错误，确认模型能按每个阶段的约束输出。不会自动切换服务或重试扣费。

### 适配器契约

已有独立的模型客户端时，在通用包外维护一个受信任的 Python 脚本。传 `--ai --model "$MODEL_ID" --adapter /absolute/path/bridge.py`。主程序用当前解释器在临时空目录下运行脚本，以标准输入和输出交换 JSON。脚本以用户的权限运行，临时目录不提供系统级隔离。只运行经过检查且明确授权的脚本。

每个阶段只启动一次适配器。标准输入是含 `stage`、`model`、`system` 和 `input` 的 JSON 对象。适配器将 system 和序列化后的 input 作为独立的指令与数据传入指定模型，再从最终回答提取单个 JSON 对象。校验服务端返回的模型身份。禁止把工具输出、日志、会话历史或推理过程当作回答。标准输出仅写一份 JSON。下面示意一次筛选的返回格式。

```json
{"model":"configured-model","result":{"candidates":["C2"]},"usage":{"input_tokens":120,"output_tokens":10}}
```

`model` 必须与请求一致。usage 可省略。错误应以非零状态码退出。适配器工作进程最长 390 秒。主程序仅传递运行所需的基本环境（含代理和证书设置），不会自动转交模型密钥或 Figma 令牌。若脚本需要密钥，可显式添加 `--api-key-env MODEL_API_KEY`，脚本只需读取 `os.environ["MAPPER_API_KEY"]`。密钥不放入标准输入。适配器自身的日志和外发行为由适配器作者负责。

## 三个阶段

| 阶段 | 输入与决策 | 校验 |
| --- | --- | --- |
| planner | 按精简设计生成 `{"queries":["书架","bookmark"]}` | 最多 8 项。每项最多 80 个字符。本地在布局文件名、控件类、ID、资源名和文案里做普通字符串查找 |
| selector | 从最多 32 个候选中选择 `{"candidates":["C1"]}` | 只能引用已检索的候选，最多保留 12 个，空数组会提前停止 |
| generate | 把实际节点关联到选中的控件，决定属性采用设计值还是组件值 | 拒绝虚构的节点、控件、属性、重复绑定及跨模块混用。允许放弃匹配 |

```json
{"bindings":[{"node":"1:6","candidate":"C1","properties":{"text":"design","textSize":"design","layout_height":"component"}}]}
```

属性限定为 `text`、`textSize`、`textColor`、`textStyle`、`layout_width` 和 `layout_height`。字段值只能是有对应证据的 `design` 或 `component`。文字节点必须保留设计文案。模型不提供任意 XML、路径、控件类名、尺寸字面量或可执行事件。布局、位置、其他视觉属性和资源输出沿用本地生成器规则。组件检索针对已有 XML 叶子控件，动态运行时 UI 和完整自定义容器需要单独核对。

## 读取证据及限制

- 输入按可见文字和实例提取，最多 120 项。向模型提供节点 ID、图层名称、文案以及可用的字体、颜色和尺寸。候选摘要含类名、控件 ID、布局文件名和部分视觉属性。最终阶段还可能包含引用布局的 Kotlin 或 Java 文件名。不会传入完整源码、绝对工程路径、图片、Figma 令牌或整个设计文件。每阶段输入限制 64 KB，超限时缩小画框。设计文案和命名依然可能敏感。
- `ai.baseline` 是初始规则结果，`ai.stages` 记录各阶段耗时、输入摘要、结果数和可获取的用量。`ai.stop` 标识 no_candidates、no_selection、abstained 或 mapped。接口、身份或格式失败会终止，不重试，也不会静默回退到纯规则。
- 只有 `generation.bindings` 中的绑定实际写入了布局。模型未绑定的文字由原生控件呈现。报告可能含项目文案、路径和属性，分享前请复核。模型推理并不等于编译、运行或视觉验收。
