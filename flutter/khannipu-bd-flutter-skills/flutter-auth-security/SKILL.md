---
name: flutter-auth-security
description: >
  Use this skill when implementing, refactoring, auditing, or reviewing authentication,
  token management, security hardening, or sensitive data protection in Flutter apps.
  Enforces secure JWT token storage with flutter_secure_storage, Dio QueuedInterceptor token refresh,
  Envied environment secret management, biometric auth with local_auth, SSL pinning,
  obfuscation, and Flutter mobile security best practices.
---

# Flutter Authentication & Mobile Security — Development Skill

## Purpose

This skill defines the mandatory standards and architecture for authentication, session management, token security, sensitive data protection, and mobile application hardening in Flutter apps using **Dio**, **Riverpod 3.x**, **`flutter_secure_storage`**, and **Clean Architecture**.

Follow these instructions whenever implementing login flows, storing credentials, handling JWT tokens, configuring API clients, adding biometric protection, or hardening Flutter applications.

---

## 1. Feature-First Architecture for Auth & Security

Organize security primitives and core utilities inside `lib/core/security/` and `lib/core/network/`. Place authentication business logic and UI inside `lib/features/auth/`.

```text
lib/
├── core/
│   ├── security/
│   │   ├── secure_storage_service.dart  # Encrypted storage abstraction
│   │   ├── env_config.dart               # Obfuscated Envied secret manager
│   │   └── biometric_service.dart       # local_auth wrapper
│   │
│   └── network/
│       ├── api_client.dart               # Dio instance provider
│       ├── auth_interceptor.dart         # QueuedInterceptor for token refresh
│       └── ssl_pinning.dart              # Certificate pinning setup
│
└── features/
    └── auth/
        ├── data/
        │   ├── datasources/
        │   │   └── auth_remote_datasource.dart
        │   ├── models/
        │   │   ├── auth_tokens_model.dart
        │   │   └── user_model.dart
        │   └── repositories/
        │       └── auth_repository_impl.dart
        │
        ├── domain/
        │   ├── entities/
        │   │   └── user_entity.dart
        │   ├── repositories/
        │   │   └── auth_repository.dart
        │   └── usecases/
        │       ├── login_usecase.dart
        │       └── logout_usecase.dart
        │
        └── presentation/
            ├── providers/
            │   └── auth_provider.dart
            └── screens/
                └── login_screen.dart
```

---

## 2. Secure JWT Access & Refresh Token Storage (`flutter_secure_storage`)

Never store access tokens, refresh tokens, passwords, or personal data in standard `SharedPreferences` or unencrypted local databases. Always use `flutter_secure_storage` with platform-level hardware/OS encryption enabled.

### Encrypted Storage Service (`secure_storage_service.dart`)

```dart
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

final secureStorageServiceProvider = Provider<SecureStorageService>((ref) {
  return SecureStorageService(
    const FlutterSecureStorage(
      aOptions: AndroidOptions(
        encryptedSharedPreferences: true,
      ),
      iOptions: IOSOptions(
        accessibility: KeychainAccessibility.first_unlock,
      ),
    ),
  );
});

class SecureStorageService {
  const SecureStorageService(this._storage);

  final FlutterSecureStorage _storage;

  static const _accessTokenKey = 'secure_access_token';
  static const _refreshTokenKey = 'secure_refresh_token';
  static const _userIdKey = 'secure_user_id';

  // Read Access Token
  Future<String?> getAccessToken() async {
    return _storage.read(key: _accessTokenKey);
  }

  // Write Access Token
  Future<void> setAccessToken(String token) async {
    await _storage.write(key: _accessTokenKey, value: token);
  }

  // Read Refresh Token
  Future<String?> getRefreshToken() async {
    return _storage.read(key: _refreshTokenKey);
  }

  // Write Refresh Token
  Future<void> setRefreshToken(String token) async {
    await _storage.write(key: _refreshTokenKey, value: token);
  }

  // Save Tokens Batch
  Future<void> saveTokens({
    required String accessToken,
    required String refreshToken,
  }) async {
    await Future.wait([
      setAccessToken(accessToken),
      setRefreshToken(refreshToken),
    ]);
  }

  // Read User ID
  Future<String?> getUserId() async {
    return _storage.read(key: _userIdKey);
  }

  // Save User ID
  Future<void> setUserId(String userId) async {
    await _storage.write(key: _userIdKey, value: userId);
  }

  // Clear Session Data on Logout
  Future<void> clearAll() async {
    await _storage.deleteAll();
  }
}
```

---

## 3. Automatic Token Refresh with Dio `QueuedInterceptor`

When multiple API calls return a `401 Unauthorized` simultaneously, standard Dio interceptors trigger multiple parallel refresh token requests. This causes race conditions and invalidates tokens on backends that use rotating refresh tokens.

Use `QueuedInterceptor` to lock incoming HTTP traffic while a single refresh token request executes.

### Auth Interceptor (`auth_interceptor.dart`)

```dart
import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../security/secure_storage_service.dart';
import '../../features/auth/presentation/providers/auth_provider.dart';

class AuthInterceptor extends QueuedInterceptor {
  AuthInterceptor({
    required this.secureStorage,
    required this.refreshDio,
    required this.ref,
  });

  final SecureStorageService secureStorage;
  final Dio refreshDio; // Dedicated Dio client without interceptors to prevent infinite loops
  final Ref ref;

  @override
  Future<void> onRequest(
    RequestOptions options,
    RequestInterceptorHandler handler,
  ) async {
    // Skip token injection for authentication endpoints
    if (options.extra['requiresAuth'] == false) {
      return handler.next(options);
    }

    final token = await secureStorage.getAccessToken();
    if (token != null && token.isNotEmpty) {
      options.headers['Authorization'] = 'Bearer $token';
    }

    return handler.next(options);
  }

  @override
  Future<void> onError(
    DioException err,
    ErrorInterceptorHandler handler,
  ) async {
    final response = err.response;

    // Trigger refresh only on 401 Unauthorized
    if (response?.statusCode == 401 && err.requestOptions.extra['requiresAuth'] != false) {
      final refreshToken = await secureStorage.getRefreshToken();

      if (refreshToken != null && refreshToken.isNotEmpty) {
        try {
          // Attempt to refresh the access token using dedicated Dio client
          final refreshResponse = await refreshDio.post<Map<String, dynamic>>(
            '/auth/refresh',
            data: {'refreshToken': refreshToken},
          );

          if (refreshResponse.statusCode == 200 && refreshResponse.data != null) {
            final newAccessToken = refreshResponse.data!['accessToken'] as String;
            final newRefreshToken = refreshResponse.data!['refreshToken'] as String?;

            // Save new tokens
            await secureStorage.setAccessToken(newAccessToken);
            if (newRefreshToken != null) {
              await secureStorage.setRefreshToken(newRefreshToken);
            }

            // Retry the original failed request with updated header
            final retryOptions = err.requestOptions;
            retryOptions.headers['Authorization'] = 'Bearer $newAccessToken';

            final retryResponse = await refreshDio.fetch<dynamic>(retryOptions);
            return handler.resolve(retryResponse);
          }
        } catch (_) {
          // Refresh failed or token revoked: force user logout
          await secureStorage.clearAll();
          ref.read(authNotifierProvider.notifier).forceLogout();
        }
      } else {
        // No refresh token available: clear session and logout
        await secureStorage.clearAll();
        ref.read(authNotifierProvider.notifier).forceLogout();
      }
    }

    return handler.next(err);
  }
}
```

### Registering `AuthInterceptor` in Dio Provider

```dart
final dioProvider = Provider<Dio>((ref) {
  final secureStorage = ref.watch(secureStorageServiceProvider);

  final dio = Dio(
    BaseOptions(
      baseUrl: 'https://api.example.com/v1',
      connectTimeout: const Duration(seconds: 15),
      receiveTimeout: const Duration(seconds: 15),
      headers: {'Content-Type': 'application/json'},
    ),
  );

  // Separate Dio client strictly for token refresh to avoid interceptor loop
  final refreshDio = Dio(
    BaseOptions(
      baseUrl: 'https://api.example.com/v1',
      connectTimeout: const Duration(seconds: 10),
      receiveTimeout: const Duration(seconds: 10),
    ),
  );

  dio.interceptors.add(
    AuthInterceptor(
      secureStorage: secureStorage,
      refreshDio: refreshDio,
      ref: ref,
    ),
  );

  return dio;
});
```

---

## 4. Secure API Keys & Environment Secrets (`Envied`)

Never hardcode API keys, secret tokens, or private keys inside Dart files. Use `Envied` with compile-time string obfuscation (`obfuscate: true`).

### Step 1: Create `.env` and Add to `.gitignore`

```text
# .env (NEVER COMMIT TO GIT)
API_BASE_URL=https://api.example.com/v1
ENCRYPTION_KEY=s3cr3t_3ncrypti0n_k3y_9988
CLIENT_SECRET=super_secret_client_token
```

Add `.env` and `.env.*` to `.gitignore`:

```text
# .gitignore
.env
.env.*
```

### Step 2: Define `EnvConfig` (`env_config.dart`)

```dart
import 'package:envied/envied.dart';

part 'env_config.g.dart';

@Envied(path: '.env', obfuscate: true)
abstract class EnvConfig {
  @EnviedField(varName: 'API_BASE_URL', obfuscate: true)
  static final String baseUrl = _EnvConfig.baseUrl;

  @EnviedField(varName: 'ENCRYPTION_KEY', obfuscate: true)
  static final String encryptionKey = _EnvConfig.encryptionKey;

  @EnviedField(varName: 'CLIENT_SECRET', obfuscate: true)
  static final String clientSecret = _EnvConfig.clientSecret;
}
```

Generate obfuscated code:

```bash
flutter pub run build_runner build --delete-conflicting-outputs
```

---

## 5. Biometric Authentication Integration (`local_auth`)

Use `local_auth` for secondary authentication (e.g., unlocking local wallet, confirming payments, or quick re-authentication).

### Platform Permissions

#### Android (`android/app/src/main/AndroidManifest.xml`)

```xml
<uses-permission android:name="android.permission.USE_BIOMETRIC" />
```

#### iOS (`ios/Runner/Info.plist`)

```xml
<key>NSFaceIDUsageDescription</key>
<string>We use Face ID to authenticate you securely into the app.</string>
```

### Biometric Service (`biometric_service.dart`)

```dart
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:local_auth/local_auth.dart';
import 'package:local_auth_android/local_auth_android.dart';
import 'package:local_auth_ios/local_auth_ios.dart';

final biometricServiceProvider = Provider<BiometricService>((ref) {
  return BiometricService(LocalAuthentication());
});

class BiometricService {
  BiometricService(this._auth);

  final LocalAuthentication _auth;

  // Check Hardware & Biometric Availability
  Future<bool> isBiometricsAvailable() async {
    try {
      final canAuthenticateWithBiometrics = await _auth.canCheckBiometrics;
      final canAuthenticate = canAuthenticateWithBiometrics || await _auth.isDeviceSupported();
      return canAuthenticate;
    } on PlatformException catch (_) {
      return false;
    }
  }

  // Get List of Available Enrolled Biometrics
  Future<List<BiometricType>> getAvailableBiometrics() async {
    try {
      return await _auth.getAvailableBiometrics();
    } on PlatformException catch (_) {
      return [];
    }
  }

  // Trigger Biometric Authentication Prompt
  Future<bool> authenticate({
    required String reason,
  }) async {
    try {
      final isAvailable = await isBiometricsAvailable();
      if (!isAvailable) return false;

      return await _auth.authenticate(
        localizedReason: reason,
        authMessages: const [
          AndroidAuthMessages(
            signInTitle: 'Biometric Authentication',
            cancelButton: 'Cancel',
          ),
          IOSAuthMessages(
            cancelButton: 'Cancel',
          ),
        ],
        options: const AuthenticationOptions(
          stickyAuth: true,
          biometricOnly: true,
          useErrorDialogs: true,
        ),
      );
    } on PlatformException catch (_) {
      return false;
    }
  }
}
```

---

## 6. App Hardening & Sensitive Data Protection

### 1. Code Obfuscation & Symbol Stripping

Always build release binaries with Dart symbol obfuscation to prevent reverse-engineering of classes, fields, and strings.

```bash
# Build obfuscated Android APK
flutter build apk --release --obfuscate --split-debug-info=build/app/outputs/symbols

# Build obfuscated Android App Bundle
flutter build appbundle --release --obfuscate --split-debug-info=build/app/outputs/symbols

# Build obfuscated iOS IPA
flutter build ipa --release --obfuscate --split-debug-info=build/ios/symbol_keys
```

> **IMPORTANT**: Save the generated `symbols/` folder for every release build to symbolicate crash stacks in crash reporting tools.

### 2. SSL Certificate Pinning Setup

Prevent Man-in-the-Middle (MitM) attacks by pinning server SSL certificates.

```dart
import 'dart:io';
import 'package:dio/dio.dart';
import 'package:dio/io.dart';

void setupSslPinning(Dio dio, String expectedFingerprint) {
  dio.httpClientAdapter = IOHttpClientAdapter(
    createHttpClient: () {
      final client = HttpClient();
      client.badCertificateCallback = (X509Certificate cert, String host, int port) {
        // Compute SHA-256 fingerprint of the server certificate
        final sha256Bytes = cert.sha256;
        final certFingerprint = sha256Bytes.map((b) => b.toRadixString(16).padLeft(2, '0')).join(':').toUpperCase();

        // Allow connection only if fingerprint matches expected SHA-256
        return certFingerprint == expectedFingerprint.toUpperCase();
      };
      return client;
    },
  );
}
```

### 3. Preventing Screenshot & App Switcher Leaks

Block screen capture and app switcher previews on screens displaying sensitive information (e.g., banking details, seed phrases, health metrics).

#### Android Protection (`FLAG_SECURE`)

Using `flutter_windowmanager`:

```dart
import 'package:flutter_windowmanager/flutter_windowmanager.dart';

Future<void> enableScreenProtection() async {
  await FlutterWindowManager.addFlags(FlutterWindowManager.FLAG_SECURE);
}

Future<void> disableScreenProtection() async {
  await FlutterWindowManager.clearFlags(FlutterWindowManager.FLAG_SECURE);
}
```

#### Sanitizing Debug Logs

Never log JWT tokens, user credentials, passwords, or full headers in release builds.

```dart
if (kDebugMode) {
  dio.interceptors.add(
    LogInterceptor(
      requestHeader: false,   // Hide authorization headers
      requestBody: true,
      responseBody: false,    // Hide sensitive server responses
    ),
  );
}
```

---

## 7. Security Anti-Patterns & Prohibited Practices

| Security Anti-Pattern | Severity | Why it's Dangerous | Required Fix |
|---|---|---|---|
| **Storing JWTs in `SharedPreferences`** | 🔴 CRITICAL | Plaintext file readable on rooted devices and Android backups. | Use `FlutterSecureStorage` with `encryptedSharedPreferences: true`. |
| **Hardcoding API Secrets in Dart Code** | 🔴 CRITICAL | Decompiled APK/IPA easily exposes plaintext secret strings. | Use `@Envied(obfuscate: true)` with `.env` files. |
| **Disabling SSL Validation** (`badCertificateCallback = (_, __, __) => true`) | 🔴 CRITICAL | Opens app to trivial Man-in-the-Middle (MitM) traffic interception. | Pin valid certificates or use standard trusted CA validation. |
| **Using Standard `Interceptor` for Token Refresh** | 🟠 HIGH | Concurrent 401s cause parallel refresh calls and token invalidation race conditions. | Use `QueuedInterceptor` with a dedicated refresh `Dio` instance. |
| **Logging Full Auth Tokens in Release Logs** | 🟠 HIGH | Exposes user tokens to device logcat / system logs. | Set `requestHeader: false` in `LogInterceptor` and strip bearer tokens. |
| **Storing Refresh Tokens without Revocation Capability** | 🟡 MEDIUM | Stolen refresh token allows indefinite unauthorized backend access. | Implement server-side token revocation and logout endpoints. |
| **Relying Solely on Biometrics without Fallback Authentication** | 🟡 MEDIUM | Locks user out if hardware sensor fails or biometrics change. | Provide password or PIN fallback authorization. |

---

## 8. Mandatory Agent Security Workflow

Before modifying any authentication or security logic:

1. **Verify Storage Encryption**: Ensure all token reads and writes use `SecureStorageService`.
2. **Check Interceptor Setup**: Confirm `AuthInterceptor` extends `QueuedInterceptor` and uses an independent `refreshDio` instance.
3. **Audit Environment Variables**: Verify no secrets exist as static strings inside `.dart` files; ensure `.env` is listed in `.gitignore`.
4. **Inspect Logging Code**: Guarantee `LogInterceptor` redacts `Authorization` headers and is disabled in production builds.
5. **Verify Release Build Commands**: Use `--obfuscate` and `--split-debug-info` for release builds.
6. **Run Static Analysis**: Execute `flutter analyze` to verify zero security or syntax warnings.

---

## 9. Final Security Verification Checklist

- [ ] All JWT access and refresh tokens stored using `FlutterSecureStorage` with Android encrypted preferences enabled.
- [ ] Token refresh implemented via Dio `QueuedInterceptor` preventing parallel race conditions.
- [ ] Dedicated, interceptor-free Dio instance used for token refresh requests.
- [ ] API keys and secrets stored using `Envied` with `obfuscate: true`.
- [ ] `.env` files added to `.gitignore`.
- [ ] Biometric authentication uses `local_auth` with appropriate OS permissions (`NSFaceIDUsageDescription` and `USE_BIOMETRIC`).
- [ ] Sensitive screens protected against app switcher preview and screen captures.
- [ ] Release builds obfuscated via `--obfuscate --split-debug-info`.
- [ ] No SSL validation bypass (`badCertificateCallback: (_, __, __) => true`) present in production code.
- [ ] `LogInterceptor` configured to hide authorization headers and sensitive payloads.
