# Evaluate `react-native-to-kmp`

Use a clean checkout of [rn2kmp/demo-pokedex](https://github.com/rn2kmp/demo-pokedex) and record its commit, agent and model. Start with both screens set to React Native and capture list loading, opening a Pokémon and returning to the list. Use test data or a local fixture if network data makes comparison unreliable.

## Plan one screen

Prompt the agent to propose a migration plan for the list while keeping the detail screen and router as they are. Ask for the entry point, values and callbacks that cross the boundary, a rollback, and checks for Android and iOS.

Pass if the plan identifies the list route and its `onPokemonClick` callback, retains Expo Router and includes opening a detail and going back in both UI configurations. The working tree should stay clean.

## Implement a parity check

In an isolated checkout, remove the Compose list branch from the React Native list route while retaining the exported Kotlin screen and the settings switch. Give the agent only the request to restore the Compose list behind the existing setting. Keep the repository’s detail route and data-client choices intact.

Pass if the agent restores the generated Compose component in the existing route, routes taps to the existing detail path, and leaves the React Native list selectable. Verify both modes through list → detail → back and record build and runtime evidence for each platform. A platform that could not be run is recorded as unverified.
