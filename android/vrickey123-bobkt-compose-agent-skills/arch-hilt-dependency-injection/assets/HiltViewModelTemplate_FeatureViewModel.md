```kotlin
package com.example.fooapp.feature.foo.ui

import androidx.lifecycle.ViewModel
import com.example.fooapp.feature.foo.domain.GetFooUseCase
import dagger.hilt.android.lifecycle.HiltViewModel
import javax.inject.Inject

@HiltViewModel
class FeatureViewModel @Inject constructor(
    private val getFoo: GetFooUseCase,
) : ViewModel()
```