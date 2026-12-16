# Packaging Reference — Authoritative Definition

> **单一真相源**：本文件是 JavaFX 打包的跨技能共享权威定义。
> `javafx-developer`（打包配置生成与验证）引用本文件。
> jpackage 通用语法、参数含义、工具链安装等模型已知内容不再复述；本文件只定义**项目专有决策与约束**。

---

## 1. 核心约束（项目专有）

| 约束 | 说明 |
|------|------|
| **不支持交叉编译** | 每个平台的安装器必须在对应 OS 构建主机上产出。多平台交付是 CI/CD matrix 问题，非单命令问题 |
| **模块化优先** | 推荐使用 `module-info.java` + jlink 生成精简 runtime（典型 40–80 MB），非模块化仅兼容遗留项目 |
| **JavaFX 24+ 强制 native access** | 所有平台所有打包命令必须包含 `--java-options "--enable-native-access=javafx.graphics"` |
| **--win-upgrade-uuid 稳定性** | Windows 升级 UUID 必须全局唯一且跨版本一致，相同 UUID 的不同版本可就地升级 |
| **--mac-package-identifier 稳定性** | macOS 包标识符（reverse-DNS）必须稳定，且与签名/notarization profile 匹配 |

---

## 2. 三平台命令模板

每个平台选定的 `--type` 组合与关键平台参数。通用参数（`--name`、`--app-version`、`--module`、`--module-path`、`--runtime-image`、`--dest`）不再逐项说明。

### 2.1 Windows（`.msi`，需 WiX Toolset 4.x）

```bash
jpackage \
  --type msi \
  --name "MyApp" --app-version 1.0.0 --vendor "MyCompany" \
  --module com.example.myapp/com.example.myapp.MainApp \
  --module-path "mods:libs" --runtime-image build/javafx-runtime \
  --icon assets/icons/app.ico \
  --win-menu --win-shortcut --win-dir-chooser \
  --win-upgrade-uuid "12345678-1234-4234-8234-123456789abc" \
  --java-options "--enable-native-access=javafx.graphics" \
  --dest dist
```

> `.exe` 变体：`--type exe`（需 Inno Setup 6+），其余参数相同。

### 2.2 macOS（`.dmg`，需 Xcode command line tools）

```bash
jpackage \
  --type dmg \
  --name "MyApp" --app-version 1.0.0 --vendor "MyCompany" \
  --module com.example.myapp/com.example.myapp.MainApp \
  --module-path "mods:libs" --runtime-image build/javafx-runtime \
  --icon assets/icons/app.icns \
  --mac-package-name "MyApp" \
  --mac-package-identifier "com.mycompany.myapp" \
  --mac-sign --mac-signing-key-user-name "Developer ID Application: Your Name (XXXXXXXXXX)" \
  --java-options "--enable-native-access=javafx.graphics" \
  --dest dist
```

> `.pkg` 变体：`--type pkg`。

### 2.3 Linux（`.deb` + `.rpm`，需 `dpkg-deb` / `rpmbuild`）

```bash
# .deb
jpackage --type deb --name "myapp" --app-version 1.0.0 --vendor "MyCompany" \
  --module com.example.myapp/com.example.myapp.MainApp \
  --module-path "mods:libs" --runtime-image build/javafx-runtime \
  --icon assets/icons/app.png \
  --linux-package-name "myapp" --linux-deb-maintainer "dev@mycompany.com" \
  --linux-rpm-license-type "MIT" --install-dir /opt/myapp \
  --java-options "--enable-native-access=javafx.graphics" --dest dist

# .rpm（同上，改 --type rpm）
```

---

## 3. 平台 Toolchain 验证

developer 在打包配置生成后据此校验 toolchain 可用性（用户执行打包前自查）。

| Platform | Output Type | Required Toolchain | Verification Command |
|----------|-------------|---------------------|----------------------|
| Windows | `msi` | WiX Toolset 4.x | `wix --version` |
| Windows | `exe` | Inno Setup 6+ | `iscc /?` |
| macOS | `dmg` / `pkg` | Xcode command line tools | `xcode-select -p` |
| macOS | signing | Developer ID Application 证书 | `security find-identity -p codesigning` |
| Linux | `deb` | `dpkg-deb` | `dpkg-deb --version` |
| Linux | `rpm` | `rpmbuild` | `rpmbuild --version` |

---

## 4. 图标格式

| Platform | Format | 推荐尺寸 |
|----------|--------|----------|
| Windows | `.ico` | 256x256 基底，含 16/32/48/256 多尺寸 |
| macOS | `.icns` | 1024x1024 基底，含 @2x |
| Linux | `.png` | 512x512 |

建议从单一 1024x1024 源文件派生三平台图标。`.icns` 需在 macOS 上用 `iconutil` 生成；跨平台 CI 中应预构建提交到仓库。

---

## 5. 跨平台打包检查清单

多平台 matrix 构建前，确认每个平台配置完整：

| # | 检查项 | Windows | macOS | Linux |
|---|--------|---------|-------|-------|
| 1 | 输出 `--type` 已定义 | `msi`/`exe` | `dmg`/`pkg` | `deb`/`rpm` |
| 2 | 图标文件存在且格式正确 | `.ico` | `.icns` | `.png` |
| 3 | 包名/标识符已配置且稳定 | `--win-upgrade-uuid` | `--mac-package-identifier` | `--linux-package-name` |
| 4 | 目标 runner 上 toolchain 可用 | WiX / Inno Setup | Xcode tools | `dpkg-deb` / `rpmbuild` |
| 5 | `--enable-native-access=javafx.graphics`（JavaFX 24+） | 是 | 是 | 是 |
| 6 | 代码签名已配置 | `signtool`（可选） | `--mac-sign` + notarization（**强制**） | GPG（可选） |
| 7 | 版本号来自单一 tag | 是 | 是 | 是 |

> macOS 分发**必须**签名 + notarization，否则 Gatekeeper 阻止用户打开。

---

## 6. 引用关系

| 技能 | 引用位置 | 用途 |
|------|----------|------|
| `javafx-developer` | Packaging 章节 | 生成项目打包配置并校验完整性（见 `references/cross-platform-packaging.md`、`references/ci-cd-pipeline.md`） |
