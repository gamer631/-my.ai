# Android Voice Assistant Architecture

## Goal

Add a native Android assistant to this repository without replacing the existing Python API, web client, database, or tests. The Android application will live in `android/` and target modern Android devices, including the vivo Y04.

## Product scope

- JARVIS-inspired dark interface with an animated listening / thinking / speaking state.
- Nepali and English speech input using Android `SpeechRecognizer` when available, with typed input as a reliable fallback.
- Spoken responses through Android `TextToSpeech`, preferring Nepali or English voices installed on the device.
- A local command router for safe, deterministic actions: open supported apps through Android intents, open web searches, report device/app capabilities, and handle common assistant commands.
- Optional remote AI provider configured by the user. API credentials must not be committed to source control; client-side keys are extractable from APKs, so production deployments should use a secured server-side proxy.
- Explicit permission prompts and visible foreground-service notification for any background listening. No hidden microphone use.
- Accessibility-based interactions are out of scope for the initial milestone; any later implementation must be opt-in, explain the capability, and never bypass Android security prompts.

## Architecture

```
android/
  app/
    src/main/
      java/.../assistant/
        MainActivity.kt
        AssistantViewModel.kt
        voice/ SpeechInputController.kt, SpeechOutputController.kt
        commands/ CommandRouter.kt, AppLaunchCommand.kt, WebSearchCommand.kt
        ai/ AiProvider.kt, LocalFallbackProvider.kt
        service/ ListeningService.kt (only when explicitly enabled)
      res/ layout, drawable, values
    build.gradle
  build.gradle
  settings.gradle
  gradle.properties
```

The Android app is a separate native Kotlin application. It does not depend on the Python server for basic voice and local commands. The existing Python API may later provide authenticated remote intelligence through a dedicated client interface.

## Device and Android constraints

- Runtime permissions are requested in context; microphone access is never assumed.
- Speech recognition availability and Nepali language support depend on the device's installed recognition services and language packs.
- Continuous wake-word detection is not promised for the first APK: Android background execution, battery restrictions, and vendor-specific process management can interrupt it. Initial voice interaction is foreground and user-initiated.
- Android 13+ notification permission is requested when a foreground listening service is enabled.
- The app must remain usable without an AI API key through local commands and typed input.

## Build and verification

GitHub Actions will build a debug APK on pushes and pull requests, run available JVM unit tests, and upload the APK as a workflow artifact. A release APK should only be published after a successful build and device-level smoke test. The vivo Y04 must be tested on-device for microphone permissions, speech recognition, text-to-speech, and app launching.

## Milestones

1. **M001 — Android foundation:** Kotlin project, adaptive UI, permission-safe voice input/output, local command router, unit tests, CI APK artifact.
2. **M002 — AI provider integration:** configurable provider interface, safe settings, request/error handling, server-proxy-ready design.
3. **M003 — assistant experience:** conversation history, polished JARVIS visual states, Nepali/English UX improvements, accessibility review.
4. **M004 — optional background mode:** explicit foreground service, notification controls, battery guidance, device testing; wake phrase only if technically reliable and user-enabled.

## Security requirements

- Never commit API keys, signing keys, passwords, or user data.
- Do not request Accessibility, contacts, SMS, call logs, or location permissions for the initial milestone.
- Do not execute generated code or shell commands on the device.
- External intents must be explicit and user initiated.
- Keep microphone use visible and stoppable at all times.
