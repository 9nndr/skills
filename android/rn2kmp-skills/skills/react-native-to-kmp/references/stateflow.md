# Export StateFlow and manage the ViewModel handle

Use this pattern to move screen-owned state to Kotlin while the existing React Native route and UI stay in place. Keep a shared React store in React Native until its readers and writers can move together. For a composed screen that still needs that store, pass typed props and use callbacks for writes.

## Export and wire the state

Use RN2KMP 0.2.0 or later. If the task requires StateFlow and the project is pinned to an earlier release, resolve a compatible release using [the existing Maven Central lookup](install-and-export.md#2-apply-the-gradle-plugin). Keep the generated package name and the existing router. Work from the app's initial state, successful load, error and retry behavior.

A public read-only `StateFlow<T>` property or public non-suspending function is exportable with `@ReactNativeFlow`. A property such as `count` gives `useCount()`. A function such as `pokemonState(id: Int)` gives `usePokemonState(id)` and can take multiple supported primitive arguments. For a member on an exported Kotlin instance, pass the instance as the first hook argument. The payload must use values the bridge can copy, such as a supported data class with nullable fields.

### Pokédex example

Use a private `MutableStateFlow` in the ViewModel and expose a read-only `StateFlow`. The ViewModel owns loading, request cancellation, errors and retry. In the [Pokédex presenter](https://github.com/rn2kmp/demo-pokedex/blob/main/kotlin-multiplatform-app/shared/src/commonMain/kotlin/me/nathanfallet/pokedex/bridge/ReactNativeViewModels.kt), each route gets its own `ViewModelStore` and React receives an object handle:

```kotlin
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.ViewModelStore
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import dev.rn2kmp.annotations.ReactNativeClass
import dev.rn2kmp.annotations.ReactNativeFlow
import dev.rn2kmp.annotations.ReactNativeFunction
import kotlinx.coroutines.flow.StateFlow
import me.nathanfallet.pokedex.di.PokedexGraph
import me.nathanfallet.pokedex.presentation.detail.PokemonDetailUiState
import me.nathanfallet.pokedex.presentation.detail.PokemonDetailViewModel

@ReactNativeClass
class PokemonDetailPresenter internal constructor(id: Int) {
    private val store = ViewModelStore()
    private val viewModel = ViewModelProvider.create(
        store,
        viewModelFactory { initializer { PokemonDetailViewModel(id, PokedexGraph.getPokemonDetail) } },
    )[PokemonDetailViewModel::class]

    @ReactNativeFlow(name = "pokemonDetailState")
    val state: StateFlow<PokemonDetailUiState> get() = viewModel.state

    @ReactNativeFunction
    fun retry() = viewModel.load()

    @ReactNativeFunction
    fun close() = store.clear()
}

@ReactNativeFunction
fun openPokemonDetail(id: Int): PokemonDetailPresenter = PokemonDetailPresenter(id)
```

The ViewModel and data dependencies above come from the Pokédex. Adapt them to the app’s actual repository and state types. The explicit annotation name generates `usePokemonDetailState(presenter)`. Regenerate the bindings with `./gradlew :shared:generateReactNativeBindings`, then rebuild and reinstall the native app on its target platforms using the [existing build workflow](install-and-export.md#5-build-and-verify). The app's generated package supplies the imports below.

Pass the validated ID from the existing route. Acquire the presenter in an effect, associate it with the current ID through its factory, and keep the original React Native view:

```tsx
import { useCallback, useEffect, useState } from "react";
import {
  openPokemonDetail,
  usePokemonDetailState,
  type PokemonDetailPresenter,
} from "react-native-shared";
import { PokemonDetailView } from "@/components/PokemonDetailRn";
import { Centered, Loading } from "@/components/Ui";

export function PokemonDetailKotlinState({ id }: { id: number }) {
  const open = useCallback(() => openPokemonDetail(id), [id]);
  const [presenter, setPresenter] = useState<{
    open: () => PokemonDetailPresenter;
    value: PokemonDetailPresenter;
  }>();

  useEffect(() => {
    const value = open();
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setPresenter({ open, value });

    return () => {
      try {
        value.close();
      } finally {
        value.release();
      }
    };
  }, [open]);

  if (!presenter || presenter.open !== open) {
    return <Centered><Loading /></Centered>;
  }

  return <KotlinDetail presenter={presenter.value} />;
}

function KotlinDetail({ presenter }: { presenter: PokemonDetailPresenter }) {
  const state = usePokemonDetailState(presenter);

  return (
    <PokemonDetailView
      detail={state?.pokemon ?? null}
      error={state?.error ?? null}
      load={() => presenter.retry()}
    />
  );
}
```

The hook observes the current value and updates while mounted. It returns `undefined` before the current subscription delivers a value. A Kotlin `null` is delivered as JavaScript `null`. When the instance or function arguments change, the hook switches subscriptions. The factory check in the React component also prevents it from rendering the old presenter's data while acquiring the new one.

## Match cleanup to ownership

- The generated hook unsubscribes on cleanup.
- The owner of a route-scoped presenter closes its resources and releases its handle. In the example, `close()` clears the ViewModelStore, while `release()` releases the bridge handle and cancels subscriptions still associated with it. Pair both with the effect that acquired the handle, including during development remounts.
- If a parent already owns a shared presenter, pass the handle to child routes. Children can observe it directly and the parent decides when to close and release it.
- A factory call like `useMemo(() => openPokemonDetail(id), [id])` acquires a handle during render. React can discard that render before cleanup is registered. Acquire the handle after commit as shown above.

## Verify the migration

Exercise loading, success, failure and retry through the same route. Open a detail, go back, then open a different ID and check that the previous state does not appear. Test switching between implementations when the app has a rollout flag. Check these flows on iOS and Android if the app ships on both. In the [Pokédex](https://github.com/rn2kmp/demo-pokedex), **React Native → Kotlin (StateFlow)** requires **Ktor**, while the UI and navigation remain React Native.

[Full Pokédex React Native wiring](https://github.com/rn2kmp/demo-pokedex/blob/main/react-native-app/src/components/KotlinStateScreens.tsx) · [Site migration guide](https://rn2kmp.dev/migration/state-management/)
