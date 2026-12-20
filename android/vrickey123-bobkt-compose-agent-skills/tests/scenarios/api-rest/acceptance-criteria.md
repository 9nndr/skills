# API REST Acceptance Criteria

**Domain**: `api-rest`
**Purpose**: Skill testing acceptance criteria for REST endpoint contracts, HTTP status handling, and DTO specifications.

---

## 1. Correct Import Patterns

### 1.1 HTTP Status & Headers
#### ✅ CORRECT: REST Standard Models
```kotlin
package com.example.fooapp.core.network.rest

import io.ktor.http.HttpStatusCode
import io.ktor.http.HttpHeaders
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Leaking Tokens in Query Parameters
```kotlin
// WRONG - Passing auth token in query string instead of Authorization header
"?api_key=secret"
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: REST Client Interface
```kotlin
interface FooDetailApi {
    suspend fun getDetail(id: String): NetworkDetail
}
```

### 2.2 ❌ INCORRECT: Inconsistent Pluralization
```kotlin
// WRONG - Using singular verbs in REST resource paths
"/get_item"
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Standard HTTP Status Evaluation
```kotlin
when (response.status) {
    HttpStatusCode.OK -> parseBody()
    HttpStatusCode.NotFound -> handleNotFound()
    HttpStatusCode.Unauthorized -> handleUnauthorized()
}
```

### 3.2 ❌ INCORRECT: 200 OK for Error Responses
```kotlin
// WRONG - Returning 200 OK when operation failed
{"status": "error", "code": 500}
```
