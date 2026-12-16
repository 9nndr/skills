# 运行时、KVC、KVO、分类与方法交换

当任务涉及动态 selector、KVC/KVO、category 方法、associated object 或 method swizzling 时读取本文件。若 category 方法来自静态库、Pod 或闭源 `.a`，并在线上表现为 `unrecognized selector`，继续读取 `references/build-system-dependencies.md` 检查 `-ObjC`、`-force_load` 和最终 target 链接配置。

## 快速目录

- KVC 边界
- 使用 Context 指针的 KVO
- 手动 KVO
- 分类（Category）
- 方法交换（Method Swizzling）
- 存量 Hook 审计
- 消息转发链与动态类名

## KVC 边界

KVC 是基于字符串且以异常表达错误的机制。修改 KVC 代码前检查：

- key 是否符合 KVC lookup 规则，对应 accessor 或 ivar 是否存在？
- 标量属性是否可能收到 `nil`？
- key 是否来自用户输入或服务端数据？
- 是否可以改为类型化访问，从而不再需要 KVC？

保护动态 key：

```objc
if ([object respondsToSelector:NSSelectorFromString(key)]) {
    [object setValue:value forKey:key];
}
```

这个检查不能覆盖所有 KVC lookup 路径，但比盲目套用任意 key 更安全。

## 使用 Context 指针的 KVO

使用唯一的 static context 指针：

```objc
static void *PlayerStatusContext = &PlayerStatusContext;

[self.player addObserver:self
              forKeyPath:@"status"
                 options:NSKeyValueObservingOptionInitial | NSKeyValueObservingOptionNew
                 context:PlayerStatusContext];

- (void)observeValueForKeyPath:(NSString *)keyPath
                      ofObject:(id)object
                        change:(NSDictionary<NSKeyValueChangeKey, id> *)change
                       context:(void *)context {
    if (context == PlayerStatusContext) {
        [self updateForPlayerStatus];
        return;
    }

    [super observeValueForKeyPath:keyPath ofObject:object change:change context:context];
}
```

在所有 teardown 路径上确保 observation 只移除一次。避免移除从未添加过的 observer。

## 手动 KVO

只有在禁用自动通知，或 mutation 对 KVO 不可见时，才使用手动通知：

```objc
+ (BOOL)automaticallyNotifiesObserversForKey:(NSString *)key {
    if ([key isEqualToString:@"state"]) {
        return NO;
    }
    return [super automaticallyNotifiesObserversForKey:key];
}

- (void)setState:(State)state {
    if (_state == state) {
        return;
    }
    [self willChangeValueForKey:@"state"];
    _state = state;
    [self didChangeValueForKey:@"state"];
}
```

## 分类（Category）

category 方法共享目标类的全局 selector 命名空间。给方法加项目前缀以减少冲突：

```objc
@interface NSString (ACMEValidation)
- (BOOL)acme_isValidAccountIdentifier;
@end
```

category 不能添加 ivar。必要时使用 associated object，并使用 static key：

```objc
static void *ACMEStateKey = &ACMEStateKey;
objc_setAssociatedObject(self, ACMEStateKey, state, OBJC_ASSOCIATION_RETAIN_NONATOMIC);
```

associated object 是运行时挂载状态，不是 ivar 的完全替代。维护 category 时检查：

- key 使用稳定 static 地址，不使用通用字符串 key。
- `OBJC_ASSOCIATION_ASSIGN` 不是 zeroing weak，对象释放后不会自动置 nil。
- 没有原生 weak association；需要弱引用时用一个 retained wrapper 包 weak 属性。
- block 和值语义对象用 `OBJC_ASSOCIATION_COPY_NONATOMIC`，并检查 block 捕获链。
- 不调用 `objc_removeAssociatedObjects` 清空宿主对象上其他模块的关联状态；只 set nil 清理自己的 key。

如果 category 位于静态库、Pod 或闭源 `.a`，还要检查最终 App/Extension target 的链接设置。category 方法符号可能因静态库 object file 未被加载而消失，Release 或 Archive 包才触发 `unrecognized selector`。这类问题优先按 `references/build-system-dependencies.md` 排查 `OTHER_LDFLAGS`、`$(inherited)`、`-ObjC` 和精确 `-force_load`。

## 方法交换（Method Swizzling）

swizzling 很脆弱，因为它会改变全局 runtime 行为。只有在无法使用局部组合时才使用。

不可避免要 swizzling 时检查：

- 用 `dispatch_once` 包住交换逻辑。
- 确认两个方法都存在，且 type encoding 兼容。
- 在只会加载一次的受控位置交换实现。
- 通过 swizzled selector 调用原实现。
- 避免以影响无关页面的方式 swizzle 公共 framework 行为。

```objc
+ (void)load {
    static dispatch_once_t onceToken;
    dispatch_once(&onceToken, ^{
        Method original = class_getInstanceMethod(self, @selector(viewDidAppear:));
        Method replacement = class_getInstanceMethod(self, @selector(acme_viewDidAppear:));
        method_exchangeImplementations(original, replacement);
    });
}

- (void)acme_viewDidAppear:(BOOL)animated {
    [self acme_viewDidAppear:animated];
    [self acme_trackAppearance];
}
```

## 存量 Hook 审计

老项目里已经存在的 hook 先做清单，再决定是否移动或删除：

- 记录 hook 所在类、category、文件、所属模块和加载方式，是主工程、Pod、静态库还是二进制 SDK。
- 记录原 selector、替换 selector、type encoding，以及是否通过 swizzled selector 调回原实现。
- 查同一个类和 selector 是否被多个 category、SDK 或业务模块重复交换。重复交换会让“原实现”含义随加载顺序改变。
- 检查 `+load` 中是否依赖其它类或 category 已经完成初始化。`+load` 顺序不应作为业务契约。
- 如果 swizzling 代码使用 `class_addMethod` / `class_replaceMethod`，分别审查 add 成功和失败分支，确认两个分支最终都能调用正确实现。
- 对必须保留的 hook 加最小作用域、日志和回滚开关；不要让 hook 成为普通业务逻辑入口。

## 消息转发链与动态类名

看到下面任一方法时，先判断它是弱代理、路由分发、动态方法解析，还是 runtime crash guard：

```text
+resolveInstanceMethod:
-forwardingTargetForSelector:
-methodSignatureForSelector:
-forwardInvocation:
```

审计重点：

- `forwardingTargetForSelector:` 只适合明确代理或路由，不要在这里吞掉未知 selector。
- `methodSignatureForSelector:` 不能随意伪造通用签名；返回值 ABI、结构体、浮点、block 和 C++ 对象都可能出问题。
- `forwardInvocation:` 如果吞掉调用，必须记录 class、selector、调用栈、线程和降级动作，并证明后续业务状态仍可恢复。
- 弱代理模板应只服务明确生命周期问题，例如 timer/display link target 循环引用，不应变成全局 unknown selector 兜底。
- `NSClassFromString(@"HardCodedName")`、`objc_getClass("HardCodedName")` 等字符串类名要有存在性判断和降级路径。类重命名、Swift module 名变化、插件未加载、静态库符号裁剪都会让解析结果为 `nil`。
- 不要用服务端或用户输入直接拼类名并实例化对象；如果确实需要动态路由，使用白名单表把外部 key 映射到受控类。
