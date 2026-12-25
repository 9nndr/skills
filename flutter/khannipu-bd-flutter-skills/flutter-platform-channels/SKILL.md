---
name: flutter-platform-channels
description: >
  Use this skill when implementing native platform integrations, writing MethodChannel or EventChannel code,
  generating type-safe Pigeon interop interfaces, handling platform exceptions, managing native threading,
  or unit testing platform channel implementations in Flutter apps with Kotlin and Swift.
---

# Flutter Platform Channels & Native Interop — Development Skill

## Purpose

This skill defines the mandatory architecture and coding standards for native platform integration between **Flutter (Dart)**, **Android (Kotlin)**, and **iOS (Swift)** using **Pigeon**, **MethodChannel**, and **EventChannel**.

Follow these instructions whenever writing platform channels, invoking native APIs, handling system permissions, streaming native events, or unit testing platform integration code.

---

## 1. Interop Selection Matrix: Pigeon vs MethodChannel vs EventChannel

| Mechanism | Primary Use Case | Type Safety | Code Maintenance |
|---|---|---|---|
| **Pigeon** | Structured host/Flutter API methods with complex parameters, data classes, and responses. | 🟢 100% Type Safe (Compile-Time) | Highly maintainable (Auto-generated Kotlin & Swift) |
| **MethodChannel** | Simple, one-off primitive calls (e.g., getting a single string or integer). | 🔴 Manual casting (`as Map<String, dynamic>`) | Fragile (Prone to runtime string typos) |
| **EventChannel** | Continuous event streams from native to Dart (e.g., sensor updates, battery status, location changes). | 🟡 Semi-Typed Stream | Requires stream lifecycle management |

### Rule

**Strongly prefer Pigeon** for all non-trivial platform communications. Do not manually parse untyped `Map<String, dynamic>` payloads over raw `MethodChannel`s when Pigeon schema generator can guarantee compile-time type safety.

---

## 2. Type-Safe Platform Interop with Pigeon

### 1. Define Pigeon Schema (`pigeons/battery_api.dart`)

```dart
import 'package:pigeon/pigeon.dart';

@ConfigurePigeon(
  PigeonOptions(
    dartOut: 'lib/core/native/pigeon_battery_api.g.dart',
    kotlinOut: 'android/app/src/main/kotlin/com/example/app/BatteryApi.g.kt',
    kotlinOptions: KotlinOptions(package: 'com.example.app'),
    swiftOut: 'ios/Runner/BatteryApi.g.swift',
  ),
)
class BatteryInfo {
  BatteryInfo({required this.level, required this.isCharging});
  final int level;
  final bool isCharging;
}

@HostApi()
abstract class BatteryHostApi {
  @async
  BatteryInfo getBatteryInfo();
}
```

Run code generation:

```bash
flutter pub run pigeon --input pigeons/battery_api.dart
```

### 2. Android Implementation (Kotlin)

Implement the generated `BatteryHostApi` in Kotlin. Use Kotlin Coroutines (`Dispatchers.IO`) for background processing.

```kotlin
// android/app/src/main/kotlin/com/example/app/MainActivity.kt
package com.example.app

import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import kotlinx.coroutines.*

class MainActivity : FlutterActivity() {
    private val scope = CoroutineScope(Dispatchers.Main + SupervisorJob())

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)

        BatteryHostApi.setUp(flutterEngine.dartExecutor.binaryMessenger, BatteryApiImpl(context, scope))
    }

    override fun onDestroy() {
        super.onDestroy()
        scope.cancel()
    }
}

class BatteryApiImpl(
    private val context: android.content.Context,
    private val scope: CoroutineScope
) : BatteryHostApi {

    override fun getBatteryInfo(callback: (Result<BatteryInfo>) -> Unit) {
        // Offload heavy hardware/system check to I/O thread
        scope.launch(Dispatchers.IO) {
            try {
                val batteryManager = context.getSystemService(android.content.Context.BATTERY_SERVICE) as android.os.BatteryManager
                val level = batteryManager.getIntProperty(android.os.BatteryManager.BATTERY_PROPERTY_CAPACITY)
                val isCharging = batteryManager.isCharging

                val info = BatteryInfo(level = level.toLong(), isCharging = isCharging)

                // Return result on main thread
                withContext(Dispatchers.Main) {
                    callback(Result.success(info))
                }
            } catch (e: Exception) {
                withContext(Dispatchers.Main) {
                    callback(Result.failure(FlutterError("BATTERY_ERROR", e.localizedMessage, null)))
                }
            }
        }
    }
}
```

### 3. iOS Implementation (Swift)

Implement the generated `BatteryHostApi` in Swift. Use `DispatchQueue.global(qos: .userInitiated)` for non-blocking native execution.

```swift
// ios/Runner/AppDelegate.swift
import UIKit
import Flutter

@UIApplicationMain
@objc class AppDelegate: FlutterAppDelegate {
    override func application(
        _ application: UIApplication,
        didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?
    ) -> Bool {
        GeneratedPluginRegistrant.register(with: self)

        let controller = window?.rootViewController as! FlutterViewController
        let batteryApi = BatteryApiImpl()
        BatteryHostApiSetup.setUp(binaryMessenger: controller.binaryMessenger, api: batteryApi)

        return super.application(application, didFinishLaunchingWithOptions: launchOptions)
    }
}

class BatteryApiImpl: BatteryHostApi {
    func getBatteryInfo(completion: @escaping (Result<BatteryInfo, Error>) -> Void) {
        // Offload work to background thread
        DispatchQueue.global(qos: .userInitiated).async {
            UIDevice.current.isBatteryMonitoringEnabled = true
            let level = Int(UIDevice.current.batteryLevel * 100)
            let isCharging = UIDevice.current.batteryState == .charging || UIDevice.current.batteryState == .full

            let info = BatteryInfo(level: Int64(level), isCharging: isCharging)

            // Return callback on main queue
            DispatchQueue.main.async {
                if level < 0 {
                    completion(.failure(FlutterError(code: "UNAVAILABLE", message: "Battery info unavailable", details: nil)))
                } else {
                    completion(.success(info))
                }
            }
        }
    }
}
```

---

## 3. Clean Abstraction Layer & Error Handling

Never call `MethodChannel` or Pigeon APIs directly inside UI widgets or viewmodels. Wrap native channels inside a repository or service abstraction.

### Repository Interface & Implementation (`lib/core/native/battery_repository.dart`)

```dart
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'pigeon_battery_api.g.dart';

final batteryRepositoryProvider = Provider<BatteryRepository>((ref) {
  return BatteryRepositoryImpl(BatteryHostApi());
});

abstract class BatteryRepository {
  Future<BatteryInfo> getBatteryInfo();
}

class BatteryRepositoryImpl implements BatteryRepository {
  BatteryRepositoryImpl(this._batteryApi);

  final BatteryHostApi _batteryApi;

  @override
  Future<BatteryInfo> getBatteryInfo() async {
    try {
      return await _batteryApi.getBatteryInfo();
    } on PlatformException catch (e) {
      throw BatteryFailure(
        code: e.code,
        message: e.message ?? 'Failed to retrieve battery status',
      );
    } on MissingPluginException {
      throw const BatteryFailure(
        code: 'UNSUPPORTED_PLATFORM',
        message: 'Battery API is not supported on this platform',
      );
    } catch (e) {
      throw BatteryFailure(
        code: 'UNKNOWN',
        message: e.toString(),
      );
    }
  }
}

class BatteryFailure implements Exception {
  const BatteryFailure({required this.code, required this.message});
  final String code;
  final String message;
}
```

---

## 4. Continuous Native Event Streams (`EventChannel`)

Use `EventChannel` to stream continuous hardware events (e.g. sensor readings, location updates, connection status) from native code to Dart.

### 1. Dart Stream Subscription

```dart
class SensorStreamService {
  static const _eventChannel = EventChannel('com.example.app/sensor_stream');

  Stream<double> get sensorStream {
    return _eventChannel
        .receiveBroadcastStream()
        .map((event) => (event as num).toDouble());
  }
}
```

### 2. Android Kotlin `StreamHandler`

```kotlin
class SensorStreamHandler : EventChannel.StreamHandler {
    private var eventSink: EventChannel.EventSink? = null

    override fun onListen(arguments: Any?, events: EventChannel.EventSink?) {
        this.eventSink = events
        // Start native sensor updates and pass values to eventSink?.success(value)
    }

    override fun onCancel(arguments: Any?) {
        this.eventSink = null
        // Stop native sensor listeners to prevent memory leaks
    }
}
```

---

## 5. Native Threading & Performance Rules

1. **Never Block Native Main Thread**: Heavy native work (disk access, database queries, image manipulation, network operations) **MUST NOT** run on the Android Main Thread (`UI Thread`) or iOS Main Queue (`DispatchQueue.main`).
2. **Dispatch Back to Main Queue**: Callbacks returning results to Flutter (`result.success()`, `completion(.success())`, or Pigeon callbacks) **MUST** execute on the main thread/queue to prevent concurrency crashes.

---

## 6. Unit Testing Platform Channels

Never call live platform channels in unit tests. Mock the Pigeon interface or platform channel messenger.

### Mocking Pigeon API in Dart Tests

```dart
import 'package:flutter_test/flutter_test.dart';
import 'package:mockito/annotations.dart';
import 'package:mockito/mockito.dart';
import 'package:my_app/core/native/battery_repository.dart';
import 'package:my_app/core/native/pigeon_battery_api.g.dart';

@GenerateNiceMocks([MockSpec<BatteryHostApi>()])
import 'battery_repository_test.mocks.dart';

void main() {
  late MockBatteryHostApi mockBatteryApi;
  late BatteryRepositoryImpl repository;

  setUp(() {
    mockBatteryApi = MockBatteryHostApi();
    repository = BatteryRepositoryImpl(mockBatteryApi);
  });

  test('getBatteryInfo returns BatteryInfo entity on success', () async {
    final expectedInfo = BatteryInfo(level: 85, isCharging: true);
    when(mockBatteryApi.getBatteryInfo()).thenAnswer((_) async => expectedInfo);

    final result = await repository.getBatteryInfo();

    expect(result.level, 85);
    expect(result.isCharging, isTrue);
    verify(mockBatteryApi.getBatteryInfo()).called(1);
  });

  test('getBatteryInfo throws BatteryFailure on PlatformException', () async {
    when(mockBatteryApi.getBatteryInfo()).thenThrow(
      PlatformException(code: 'UNAVAILABLE', message: 'Battery sensor offline'),
    );

    expect(
      () => repository.getBatteryInfo(),
      throwsA(isA<BatteryFailure>().having((e) => e.code, 'code', 'UNAVAILABLE')),
    );
  });
}
```

---

## 7. Anti-Patterns & Prohibited Code

| Anti-Pattern | Severity | Why it's Forbidden | Required Solution |
|---|---|---|---|
| **Direct Channel Calls in UI** (`MethodChannel(...).invokeMethod(...)` inside widgets) | 🔴 CRITICAL | Breaks Clean Architecture, prevents unit testing, duplicates channel names. | Wrap platform channels inside a repository/service implementation. |
| **Blocking Native Main Thread** (Doing I/O on Android UI Thread / Swift `main`) | 🔴 CRITICAL | Causes UI jank, frame drops, and Android ANR (App Not Responding) dialogs. | Use Kotlin Coroutines (`Dispatchers.IO`) and Swift `DispatchQueue.global()`. |
| **Untyped Maps over Raw MethodChannels** for complex objects | 🟠 HIGH | Prone to runtime type casting exceptions and typo bugs. | Use **Pigeon** schema generator for type-safe code generation. |
| **Ignoring `PlatformException` or `MissingPluginException`** | 🟠 HIGH | Unhandled platform exceptions crash the app when features are unsupported. | Catch platform exceptions and map them to domain failures. |
| **Leaking EventChannel Listeners** in Native Code | 🟡 MEDIUM | Fails to unregister native hardware listeners on `onCancel`, wasting battery. | Release native listeners inside `onCancel`. |

---

## 8. Mandatory Agent Workflow & Checklist

- [ ] Use **Pigeon** for all non-trivial structured native communications.
- [ ] Centralize platform channels inside `lib/core/native/` behind a repository interface.
- [ ] Offload heavy Kotlin execution to `Dispatchers.IO` and Swift execution to `DispatchQueue.global()`.
- [ ] Ensure result callbacks are dispatched back to the main thread.
- [ ] Handle both `PlatformException` and `MissingPluginException` cleanly.
- [ ] Unsubscribe native hardware listeners when `EventChannel.onCancel` is called.
- [ ] Write unit tests for repository implementations using Pigeon mocks.
- [ ] Run `flutter analyze` and `flutter test` to verify zero errors.
