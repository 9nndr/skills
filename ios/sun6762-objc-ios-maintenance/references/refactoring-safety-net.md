# 重构安全网

当任务涉及老 Objective-C 代码重构、Massive ViewController 拆分、补测试、characterization test、OCMock、快照测试、单例治理或 `NSNotificationCenter` 收敛时读取本文件。目标是先锁定现有行为，再做小步结构调整；没有安全网的大重构默认不可取。

## 快速目录

- 处理原则
- Characterization Test
- OCMock 使用边界
- 快照测试
- Massive ViewController 拆分
- 单例收敛
- Notification 收敛
- 重构执行节奏
- 验证清单

## 处理原则

重构旧代码前先回答三个问题：

- 当前行为是什么，包括历史 bug、兼容逻辑和灰色边界？
- 哪些行为必须保持，哪些行为可以借重构修正？
- 用什么测试、日志、快照或手工脚本证明没有破坏核心路径？

默认顺序：

1. 先选一条用户可见或线上高风险路径，不要一口气重构整个模块。
2. 为现有行为补 characterization test。即使行为丑，也先把它写下来。
3. 在测试覆盖的边界内做提取、移动、命名和依赖注入。
4. 每一步保持可编译、可运行、可回滚。
5. 重构完成后再补面向新设计的单元测试和集成测试。

如果没有测试环境，先补最小 harness：能构造对象、喂输入、断言输出或回调即可。不要因为缺少完整 UI 自动化就跳过安全网。

## Characterization Test

characterization test 不是证明设计正确，而是记录旧代码“现在实际怎么工作”。适合：

- 复杂 formatter、parser、路由、权限判断、配置开关和兼容分支。
- view model、service、manager、category helper 等可直接实例化对象。
- 有历史线上行为依赖但没人敢改的逻辑。

写法：

- 用真实历史输入样本做 fixture，包含空值、`NSNull`、类型错误、边界数组、旧版本字段和失败响应。
- 断言外部可观察行为：返回值、error domain/code、回调次数、通知发送、delegate 调用、持久化 key、生成 URL。
- 对异步逻辑使用 expectation，并断言 completion 只调用一次、队列正确、取消后不再更新状态。
- 对暂时无法断言的行为，用注释标明“锁定历史行为”，不要把它美化成期望设计。

避免：

- 为了测试方便直接改生产代码逻辑。
- 一上来 mock 所有东西，导致测试只验证 mock 配置。
- 把脆弱私有方法当主要断言对象。优先从公开入口或窄 façade 测。

## OCMock 使用边界

OCMock 适合把外部依赖从旧代码里隔离出来，但不要让测试变成调用顺序猜谜。

适合 mock：

- 网络 client、数据库 façade、Keychain wrapper、通知中心 façade、时间/随机数/设备环境 provider。
- delegate、analytics、router、feature flag 和权限服务。

谨慎 mock：

- UIKit view 生命周期。能抽出 presenter/view model 时，优先测 presenter/view model。
- `NSUserDefaults`、`NSNotificationCenter`、单例 manager。先包成协议或 façade，再 mock façade。
- category 和 swizzling 产生的全局行为。优先把调用点改成显式 helper。

建议：

- 用 protocol 表达依赖，而不是在测试里 mock 具体单例类。
- 对关键交互断言次数和参数；非关键交互用 stub，避免测试过度绑定实现细节。
- 旧代码暂时无法注入依赖时，可以先引入窄 initializer 或 test-only factory，再逐步替换直接单例调用。

## 快照测试

快照测试适合锁定旧 UIKit 页面、cell 和复杂状态视觉输出，尤其是准备拆 Massive ViewController 前。

覆盖矩阵先小后大：

- 关键状态：加载、空态、错误、正常数据、权限拒绝。
- 关键环境：浅色/深色、默认字体/大字体、典型设备宽度。
- 关键组件：cell、header/footer、独立 view，优先于整页截图。

稳定性要求：

- 固定数据、时间、图片、locale、content size category 和 trait collection。
- 禁用或等待动画完成。
- 网络图片用本地 fixture 或 image provider 注入。
- 快照失败要人工判断是预期 UI 变更还是回归；不要盲目重录。

快照测试不是布局正确性的唯一证明。仍要覆盖约束冲突、可访问性字号、滚动复用和交互路径。

## Massive ViewController 拆分

拆分目标不是追求文件变短，而是让职责有明确 owner。

优先识别职责：

- ViewController：生命周期、view 绑定、导航、轻量状态分发。
- Data source / adapter：table/collection 数据源、cell 配置、diff 或批量更新。
- ViewModel / Presenter：状态转换、展示文案、按钮可用性、错误映射。
- Service / Repository：网络、缓存、持久化、取消、重试。
- Coordinator / Router：页面跳转、URL/deep link、跨模块路由。

拆分顺序：

1. 先为当前页面补 characterization 或快照测试。
2. 把纯函数或输入输出明确的 formatter/parser 提出去。
3. 把 table/collection data source 提出去，保持 cell 配置幂等。
4. 把网络和持久化 owner 提出去，返回 cancel token 或 task。
5. 把导航和外部副作用提成 protocol，让 ViewController 只调用协议。

每次只移动一类职责。不要同时重命名大量方法、调整线程、迁移网络层和改 UI。

## 单例收敛

旧项目常把网络、配置、用户态、缓存、定位、通知和路由都做成单例。治理时不要一刀切删除，先建立可替换边界：

- 盘点单例读写的全局状态、线程假设、生命周期和测试影响。
- 为单例创建窄 protocol 或 façade，只暴露当前模块需要的能力。
- 新代码依赖 protocol 注入；旧代码仍可由 façade 内部转发到原单例。
- 对用户态、环境、feature flag 和时间相关单例，优先注入 snapshot，避免调用中状态变化。
- 对可变全局状态，定义唯一写 owner，所有读写走同一队列或锁。

避免在重构第一步把所有 `[Manager sharedInstance]` 全局替换成新容器。先从一个模块开始，把调用点变少，行为保持一致。

## Notification 收敛

`NSNotificationCenter` 满天飞时，先把它当作隐式跨模块 API 来治理。

盘点维度：

- notification name、sender object、`userInfo` key/value 类型、发送线程、接收方、生命周期。
- 是否要求主线程处理 UI。
- 是否可能重复注册、忘记移除、block token 丢失或跨账号串状态。

治理方式：

- 对稳定业务事件定义 typed constants 和 `userInfo` builder/parser。
- block observer token 必须保存并在生命周期边界移除。
- UI 接收方统一切回主队列，且确认页面仍有效。
- 高频或强顺序事件优先改为 delegate、callback、state store 或显式 service API。
- 跨模块广播保留最小事件，不在 `userInfo` 中塞可变 model 或 UIKit 对象。

测试：

- 用 notification façade 或 injected center 捕获发送行为。
- 断言 notification name、object、payload 类型、线程和次数。
- 对观察者测试 add/remove 平衡和 dealloc 后不再收到回调。

## 重构执行节奏

建议每个 PR 或提交只做一种变化：

- 第一步：只补测试或快照，不改行为。
- 第二步：只抽取无副作用 helper。
- 第三步：只引入 protocol/façade，不替换所有调用点。
- 第四步：迁移一个调用链，并删除对应旧路径。
- 第五步：扩大覆盖并清理残留。

如果测试失败，先判断是测试锁错历史行为、重构破坏行为，还是历史 bug 被暴露。不要为了让测试过而把旧 bug 固化到新设计里；需要改变行为时，写清楚兼容影响和验证路径。

## 验证清单

- 是否先补了 characterization test、OCMock 依赖隔离或快照测试？
- 测试是否覆盖正常、空态、错误、取消、重复回调、旧数据和边界输入？
- Massive ViewController 拆分是否按职责小步移动，而不是一次性重排目录？
- 新抽出的对象是否有明确依赖、输入输出和线程契约？
- 单例是否先被 façade/protocol 包住，再逐步迁移调用点？
- Notification 是否有 typed name/payload、token 生命周期和线程约束？
- UI 快照是否固定字体、主题、设备宽度、图片、时间和 locale？
- 是否运行了单元测试、快照测试、关键 UI 手工路径和目标 build？
- 是否明确列出无法自动验证的行为和人工回归路径？
