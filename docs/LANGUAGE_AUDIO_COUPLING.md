# Language selection coupling: TextBible and dialogue audio

## Confirmed in source
In `code/presentation/gui/guitextbible.cpp`, `CGuiTextBible::SetCurrentLanguage(language)` performs three operations:
1. Calls Scrooby `App::SetLocalizationLanguage(language)`.
2. Stores the selected value as the current GUI language.
3. Calls `GetSoundManager()->SetDialogueLanguage(language)`.

The current language menu therefore couples UI localization selection to the dialogue-audio language selector. A new Portuguese entry cannot be treated as a purely text-only option without investigating the audio manager's behavior for an unsupported language.

## Design implication
Before adding PT-BR to the existing selector, inspect the sound manager's language-to-RCF mapping and decide whether to:
- provide Portuguese dialogue assets (not part of the current goal), or
- separate the text language from the dialogue language / implement a safe fallback to English.

A text-only PT-BR mode should preserve the existing English, French, German, and Spanish choices and explicitly select a supported audio language for Portuguese, rather than assume the audio system will fall back correctly.

## Still unknown
- Exact behavior when `SetDialogueLanguage` receives a language without corresponding dialogue RCF.
- Whether the Android release APK's asset setup differs from this source branch.
- Whether synchronized spoken-dialogue subtitles exist in the shipped assets or runtime.

No game assets were modified and no in-game test was performed.
