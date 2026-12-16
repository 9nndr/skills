"""Chinese source strings and English copy for the local model settings window."""

import html
import json
import re


# Only marked UI text in the trusted page template is translated. Model IDs, user
# input, URLs and profile data are never interpolated into this template.
EN = {
    "English": "Chinese",
    "切换到英文界面": "Switch to Simplified Chinese",
    "模型设置 · F2AX": "Model settings · F2AX",
    "仅本机访问": "Local access only",
    "退出设置": "Close settings",
    "模型设置": "Model settings",
    "选择默认模型，开启 AI 匹配时自动使用。": "Choose the default model for AI-assisted component matching.",
    "我的模型": "My models",
    "添加模型": "Add model",
    "在 Codex 中使用": "Use in Codex",
    "保存后，直接对 Skill 说「用默认模型匹配这份设计稿，生成 Android XML」。": "After saving, ask the skill to match a frame with your default model and generate Android XML.",
    "当前默认": "Current default",
    "删除": "Delete",
    "模型服务": "Model provider",
    "编辑": "Edit",
    "API 基础地址": "API base URL",
    "接口协议": "API protocol",
    "OpenAI 兼容": "OpenAI-compatible",
    "模型": "Model",
    "获取模型列表": "Fetch models",
    "使用 API Key": "Use an API key",
    "使用环境变量": "Use an environment variable",
    "无需密钥": "No API key",
    "高级设置": "Advanced settings",
    "预期返回的模型 ID": "Expected response model ID",
    "（可选）": "(optional)",
    "测试连接": "Test connection",
    "保存并使用": "Save as default",
    "正在打开本机设置…": "Opening local settings…",
    "取消": "Cancel",
    "继续": "Continue",
    "向上方地址查询模型列表，不发起推理": "Fetch the model list from this endpoint without running inference",
    "选择模型": "Select a model",
    "获取模型列表，或输入自定义模型 ID": "Fetch models or enter a model ID",
    "自定义模型 ID": "Custom model ID",
    "密钥来源": "Authentication method",
    "API Key": "API key",
    "粘贴 API Key": "Paste your API key",
    "显示新密钥": "Show the new API key",
    "例如 MODEL_API_KEY": "e.g. MODEL_API_KEY",
    "服务返回与请求不同的模型版本名时填写": "Use if the service returns a different model ID",
    "智谱 GLM": "Zhipu GLM",
    "本地 / 自定义": "Local / custom",
    "请从 Skill 或启动器重新打开设置页。": "Reopen settings from the skill or launcher.",
    "无法连接本机设置服务，请重新打开设置页。": "Cannot reach the local settings service. Reopen settings and try again.",
    "操作失败，请重新打开设置页。": "The action failed. Reopen settings and try again.",
    "放弃未保存的更改？": "Discard unsaved changes?",
    "当前输入的内容还没有保存。": "Your edits have not been saved.",
    "放弃更改": "Discard changes",
    "隐藏新密钥": "Hide the new API key",
    "密钥变量名": "Environment variable",
    "认证方式": "Authentication",
    "密钥已保存，留空即可保留": "Leave blank to keep the saved key",
    "服务已更改，请重新填写密钥。": "The endpoint or protocol has changed. Enter the key again.",
    "密钥保存在本机钥匙串中，保存后不再显示。": "Your key stays in the macOS Keychain and is hidden after saving.",
    "密钥保存在系统凭据库中，保存后不再显示。": "Your key stays in the system credential store and is hidden after saving.",
    "只保存以 _API_KEY 结尾的变量名，运行时从本机读取。": "Only the variable name is saved. It must end in _API_KEY. Its value is read at runtime.",
    "适用于无需认证的本机服务或自建接口。": "Use this for a local or self-hosted endpoint that needs no authentication.",
    "收起": "Collapse",
    "请填写服务地址": "Enter an endpoint URL",
    "请选择模型": "Select a model",
    "（当前配置）": " (current)",
    "手动输入其他模型…": "Enter another model ID…",
    "服务商返回 · ": "From provider · ",
    "当前配置 / 预设": "Current / preset",
    "预设": "Preset",
    "正在获取…": "Fetching…",
    "列表未包含当前模型，已保留原选择。": "Your model was not in the list. Your selection has been kept.",
    "已显示部分模型，其他模型仍可手动添加。": "Only part of the list is shown. You can enter other model IDs manually.",
    "模型列表已更新": "Model list updated.",
    "请选择支持对话的模型": "Select a model that supports chat.",
    "请检查 API Key 和模型访问权限。": "Check your API key and model access.",
    "获取失败（HTTP %s），仍可选择预设或手动输入。": "Could not fetch models (HTTP %s). Choose a preset or enter a model ID.",
    "新模型": "New model",
    "尚未保存": "Not saved yet",
    "默认": "Default",
    "编辑模型": "Edit model",
    "保存更改": "Save changes",
    "移除已存密钥？": "Remove the saved key?",
    "保存后，这个模型原有的密钥将从系统凭据库中删除。": "Saving will remove this model’s existing key from the system credential store.",
    "移除并保存": "Remove key and save",
    "已保存，当前为默认模型": "Saved as your default model.",
    "测试模型连接？": "Test this connection?",
    "将向 %s 发送一条固定的 JSON 测试消息，可能产生少量费用。不会发送设计稿或工程信息。": "Send a fixed JSON test message to %s? A charge may apply. No design or project data will be sent.",
    "发送测试": "Send test",
    "测试中…": "Testing…",
    "正在等待模型回复": "Waiting for the model…",
    "连接成功，配置尚未保存": "Connection successful. This profile has not been saved.",
    "连接成功": "Connection successful.",
    "删除此模型？": "Delete this model?",
    "将移除 %s 的配置和对应的本机密钥。删除默认模型后需要重新选择。": "Remove the profile and local key for %s? If it is the default model, select a new default afterward.",
    "已删除模型配置": "Model profile deleted.",
    "设置服务已断开": "The settings service has disconnected",
    "请关闭此页面。需要更改模型时，请重新打开设置。": "You can close this tab. Reopen settings when you need to change the model.",
    "已退出模型设置": "Model settings closed",
    "可以关闭此页面。下次打开设置时，已保存的模型仍然可用。": "You can close this tab. Your saved models will be available next time.",
    "无法打开模型设置": "Could not open model settings",
}

# Error strings from the local settings service can also appear in the form.
ERRORS = {
    "配置不完整，请重新填写。": "The profile is incomplete. Check the fields and try again.",
    "请输入有效的模型 ID。": "Enter a valid model ID.",
    "请检查实际返回的模型 ID。": "Check the expected response model ID.",
    "请选择支持的接口协议。": "Select a supported API protocol.",
    "请选择密钥来源。": "Select an authentication method.",
    "请将模型配置保存在普通目录。": "Save model profiles in a regular local directory.",
    "请输入有效的 API Key，不能包含空白或换行。": "Enter a valid API key without spaces or line breaks.",
    "请先运行 --settings 保存默认模型，或为 --ai 指定 --model。": "Save a default model in settings or pass --model with --ai.",
    "请检查表单字段。": "Check the form fields.",
    "设置已在其他页面更新，请刷新后重试。": "Another tab updated these settings. Refresh and try again.",
    "找不到对应配置，请刷新后重试。": "Profile not found. Refresh and try again.",
    "请填写 HTTPS 基础地址，去掉密钥、查询参数和请求方法。本机可用 HTTP。": "Enter an HTTPS base URL without keys, query parameters or an API method. Local endpoints may use HTTP.",
    "请填写以 _API_KEY 结尾的专用模型密钥变量名。": "Enter a model-specific environment variable name ending in _API_KEY.",
    "当前认证方式无需环境变量。": "This authentication method does not use an environment variable.",
    "模型配置无效。请检查用户目录中的配置或用 --model 指定模型。": "The saved profiles are invalid. Check the user configuration or specify --model.",
    "请确认密钥来源。": "Check the selected authentication method.",
    "服务已响应，但没有返回有效的测试 JSON。请检查模型的指令遵循能力。": "The service responded, but the model did not return the expected test JSON.",
    "未知操作。": "Unknown action.",
    "配置已更新，旧密钥未能从系统凭据库移除，请在系统中清理。": "The profile was updated. Remove the old key from the system credential store manually.",
    "未读取到模型密钥，请检查启动程序时的环境变量。": "No model key was found. Check the environment used to launch F2AX.",
    "请为这个服务输入 API Key。": "Enter an API key for this endpoint.",
    "会话无效，请重新打开模型设置。": "The session is invalid. Reopen model settings.",
    "已保存 50 个模型，请先删除不用的配置。": "You have reached 50 profiles. Delete an unused profile first.",
    "表单内容过长。": "The form is too large.",
    "操作未完成，请检查系统凭据库、文件权限和配置。": "The action did not finish. Check the credential store, file permissions and profile.",
    "当前用户没有默认钥匙串，请登录 macOS 用户账户或改用环境变量。": "There is no default Keychain. Sign in to macOS or use an environment variable.",
    "系统凭据库不可用。请安装 keyring 并启用系统凭据库，或选择环境变量。": "The system credential store is unavailable. Install keyring and enable the store, or use an environment variable.",
    "服务不支持标准模型列表，可选择预设模型或手动输入。": "This service does not support the model list endpoint. Choose a preset or enter a model ID.",
    "服务没有返回模型，可选择预设模型或手动输入。": "The service returned no models. Choose a preset or enter a model ID.",
}

_MARKER = re.compile(r"\{\{(text|js):([^{}]+)\}\}")


def render_page(template, language, nonce):
    def resolve(match):
        context, source = match.groups()
        label = EN[source] if language == "en" else source
        if context == "text":
            return html.escape(label, quote=True)
        # Emit a JavaScript string literal, including quotes, inside the nonce script.
        return json.dumps(label, ensure_ascii=True).replace("<", r"\u003c")

    return (_MARKER.sub(resolve, template)
            .replace("__LOCALE__", language)
            .replace("__LANGUAGE_PATH__", "/" if language == "en" else "/en")
            .replace("__NONCE__", nonce))


def display_error(message, language):
    if language != "en":
        return message
    code = re.fullmatch(r"无法访问系统钥匙串（(-?\d+)），请检查权限或重新填写密钥。", message)
    if code:
        return f"Keychain error {code[1]}. Check access or re-enter the key."
    return ERRORS.get(message, message)
