---
name: react-native
description: Build, debug, optimize, or review React Native and Expo apps - navigation, platform-specific code, native modules, New Architecture, FlatList and FlashList performance, JS versus UI thread, images, startup time, offline-first sync, secure storage with Keychain and Keystore, permissions, deep links, mobile accessibility, OTA updates, store releases, and Detox or Maestro tests. Use for iOS and Android apps written in React Native or Expo. Not for generic React component or hook rules (use `react`) or web-only UI (use `frontend-architecture`).
---

# React Native

Ship React Native and Expo apps that feel native on both platforms: smooth lists and gestures, fast startup, correct behavior offline and across app lifecycle events, secrets kept in platform secure storage, accessible to screen readers and large text, and releasable through stores and OTA updates without breaking installed binaries. Generic React rules (rendering purity, effects, state ownership) come from `react`; this skill covers what changes on mobile.

## Working method

1. Inspect the project before writing code: `react-native` and Expo SDK versions (`package.json`, `app.json`/`app.config.*`), whether the New Architecture (Fabric, TurboModules) is enabled, workflow (Expo managed with prebuild/CNG, or bare with committed `ios/` and `android/`), navigation library and version, state/data libraries, build tooling (EAS, Fastlane, Xcode/Gradle), minimum OS versions, and test setup.
2. Use documentation matched to the installed versions; RN and Expo APIs, config plugins, and library compatibility change between releases. Check a library's New Architecture and Expo compatibility before adding it.
3. Reproduce on the real target: both platforms, a release or production-like build for performance, and a physical low-end Android device when performance matters. Debug builds are not representative.
4. Make the smallest change in the right layer: JS, config plugin, or native code. In managed/CNG projects, change native config through config plugins, not by hand-editing generated folders.
5. Handle lifecycle: backgrounding, process death, network changes, permission revocation, and OS-level settings (dark mode, font scale, reduced motion).
6. Verify on both platforms with screen readers and large text for UI changes, and with the project's unit, component, and E2E tests.
7. Report what was verified on which platform, device, and build type.

## Guardrails

- MUST NOT store tokens, credentials, or other secrets in AsyncStorage, MMKV without encryption, plain files, or JS bundle constants; use Keychain/Keystore-backed storage (for example expo-secure-store or react-native-keychain).
- MUST NOT embed private API keys in the app bundle; anything shipped in the binary or OTA bundle is extractable. Proxy through a backend.
- MUST NOT ship an OTA update that requires native code, permissions, or config changes absent from installed binaries; gate by runtime version / binary compatibility.
- MUST keep OTA changes within store policies; do not use OTA to change the app's primary purpose or bypass review.
- MUST request permissions in context, handle denial and "don't ask again", and declare usage descriptions (iOS `Info.plist` strings, Android manifest) for each permission used.
- MUST validate deep link and universal link parameters as untrusted input; never perform state-changing actions from a link without user confirmation and authentication.
- MUST NOT run store submissions, production EAS builds/updates, signing-key changes, or credential rotations without explicit authorization.
- MUST NOT claim device, platform, or screen-reader verification that was not performed.

## Project setup and platform code

- Prefer cross-platform JS with `Platform.select` or `.ios.tsx`/`.android.tsx` files for real divergence; avoid scattered `Platform.OS` checks inside render logic.
- Respect platform conventions: back button and predictive back on Android, swipe-back on iOS, safe areas (`react-native-safe-area-context`), status bar, keyboard avoidance, and haptics.
- Native modules: prefer a maintained library; when writing one, use the current module system for the installed version (Expo Modules API or TurboModules with Codegen on the New Architecture). Keep the JS interface typed and small, and do expensive work off the main thread.
- Keep native dependency upgrades deliberate: upgrade RN/Expo SDK with the official upgrade helper or `expo install --fix`, one major at a time, and rebuild clean.

## Navigation and deep links

- Use the project's navigator (React Navigation or Expo Router). Type route params; keep params serializable and small (pass IDs, not objects).
- Configure deep links and universal/app links in one place, including domain association files (`apple-app-site-association`, `assetlinks.json`). Test cold start, warm start, and logged-out states.
- Handle links that arrive before auth or data are ready: queue, authenticate, then navigate.
- Avoid deep navigator nesting that duplicates headers or breaks back behavior; unmount or freeze inactive screens where supported to save memory.

## Performance

Understand the threads: JS runs business logic and React; the UI/main thread renders native views and handles touch; animations and gestures stutter when they depend on a busy JS thread.

- Measure first with the RN performance monitor, Flipper/React Native DevTools, Hermes profiler, Android Studio/Xcode Instruments, or the project's tooling, on a release build.
- Lists: never render long data with `ScrollView` + `map`. Use `FlatList`/`SectionList` with stable `keyExtractor`, memoized row components, `getItemLayout` or fixed heights when possible, tuned `windowSize`/`initialNumToRender`, or FlashList with an accurate size estimate where adopted. Avoid inline heavy objects and anonymous functions that defeat row memoization.
- Animations and gestures: run them on the UI thread (Reanimated worklets, `useNativeDriver: true` for Animated, Gesture Handler). Do not drive per-frame updates through React state.
- Defer non-urgent work after interactions and transitions; batch bridge/JSI calls; avoid large JSON over the bridge on hot paths.
- Images: size and compress at the source, use a caching image component (for example expo-image or FastImage), set explicit dimensions, and prefer modern formats supported on target OS versions.
- Startup: enable Hermes (default on current versions), minimize work and imports at module scope, lazy-load heavy screens, keep the splash screen until essential data is ready but not longer, and measure time to interactive on a cold start.
- Memory: unsubscribe listeners, cancel requests on unmount, and watch for leaks from timers and large cached images.

## Data, offline, and sync

- Decide the offline contract per feature: read-only cache, queued writes, or full offline-first with a local database (SQLite, WatermelonDB, Realm, or the project's choice).
- Queue mutations with idempotency keys; retry with backoff on reconnect; survive app kill by persisting the queue.
- Define conflict resolution explicitly (server wins, last-write-wins with timestamps from a trusted clock, field-level merge, or user resolution) and surface conflicts users must resolve.
- Treat network status as a hint; requests can still fail on "connected" networks. Show stale-data indicators and sync status.
- Migrate local schemas forward safely; an app update must open old local data.

## Security and storage

- Secrets and tokens: Keychain/Keystore-backed storage with appropriate accessibility (for example after-first-unlock vs. when-unlocked). Clear on logout.
- Non-sensitive preferences and caches may use AsyncStorage or MMKV.
- Use HTTPS only; consider certificate pinning only with a rotation plan. Disable verbose logging of payloads in release builds.
- Biometric prompts protect access to a stored secret; they are not authentication by themselves.
- Server-side authorization still decides access; client checks are UX only. See `authentication` and `secure-coding` for depth.

## Mobile accessibility

- Give every interactive element an `accessibilityLabel` when its visible text is insufficient, plus `accessibilityRole`, `accessibilityState` (selected, disabled, checked, expanded), and `accessibilityHint` only when the result is not obvious.
- Group related content (`accessible` on a container) so screen readers announce a row as one item; ensure focus order matches visual order.
- Support Dynamic Type and Android font scale: do not disable font scaling globally; let layouts grow; test at the largest sizes.
- Touch targets at least about 44x44 pt (iOS) / 48x48 dp (Android), using `hitSlop` where visuals are smaller.
- Announce async results (`AccessibilityInfo.announceForAccessibility`) and move focus after navigation or modal open when needed. Respect reduced motion.
- Test with VoiceOver and TalkBack on devices; simulators miss real behavior. Web accessibility depth stays in `accessibility`.

## Releases and OTA updates

- Know the release path: store builds (EAS Build or native pipelines), signing credentials, versioning (`version` plus `buildNumber`/`versionCode`), and staged rollout.
- OTA (EAS Update or the project's equivalent) can change JS and assets only. Pin updates to a runtime version that changes whenever native code changes; test an update against the exact production binary before publishing broadly.
- Provide rollback: keep the previous update available, monitor crash and error rates after publishing, and stage rollouts.
- Plan for store review time and minimum OS changes; deprecations (target SDK, privacy manifests, permission policies) can block releases.
- Coordinate with `ci-cd` and `deployment` for pipeline changes.

## Testing

- Unit test logic with Jest; component test with React Native Testing Library by role, label, and text, not test IDs alone.
- Mock native modules at the boundary; keep mocks aligned with real module behavior.
- E2E with Detox or Maestro (whichever the project uses) for critical journeys: launch, auth, core task, deep link entry, offline/online transition. Run on both platforms in CI where feasible.
- Test permission denial, backgrounding mid-task, low connectivity, and large font scale.
- Broader strategy belongs to `testing` and `e2e-testing`.

## Verification

- Build and run on iOS and Android; note simulator vs. physical device and debug vs. release.
- For performance work, report before/after measurements from the same device and build type.
- For UI changes, check VoiceOver/TalkBack labels and order, largest font scale, dark mode, and small screens.
- Run unit/component tests and relevant E2E flows; run type checks and lint.
- For OTA changes, confirm the runtime version matches the target binaries.
- State any platform or check that was not run.

## Report

Return: versions and workflow detected; changes by layer (JS, config plugin, native); platform-specific behavior; security and permission implications; release impact (store build required or OTA-safe); checks run per platform and device (with results), separated from checks not run or only recommended. Never claim device verification that was not performed.
