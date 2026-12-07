---
name: internationalization
description: Implement, refactor, or review internationalization (i18n) and localization (l10n) - externalized messages, ICU MessageFormat plurals and select, locale negotiation and fallback, Intl date, number, currency, list, and relative-time formatting, time zones, RTL and bidi layout, text expansion, locale-aware sorting, translation keys and workflow, and pseudo-localization. Use when adding languages, translating UI, fixing plurals or dates, or supporting Arabic or Hebrew. Not for hreflang or localized SEO (use `seo`) or general UI design (use `ui-design`).
---

# Internationalization

Make software work correctly for any supported language, region, script, and writing direction without code changes per locale: every user-facing string externalized, every value formatted by locale, every layout direction-agnostic, and a translation workflow that keeps catalogs complete and safe. Hand back code that a translator can localize without asking an engineer.

## Working method

1. Discover the existing setup first: i18n library (for example i18next, react-intl/FormatJS, Lingui, vue-i18n, next-intl, Angular i18n, gettext, ICU4J, Rails I18n), message format, catalog location and file format, key conventions, supported and default locales, fallback chain, translation management system, and CI checks. Use the project's library and conventions; do not introduce a second one.
2. Identify where locale is determined (URL, user profile, cookie, Accept-Language, device) and where it flows: client rendering, server rendering, APIs, emails, notifications, PDFs, logs.
3. Inventory hard-coded user-facing strings, concatenations, manual date/number formatting, direction-specific CSS, and locale-insensitive sorting in the scope.
4. Externalize messages with complete ICU-style patterns and translator context.
5. Replace manual formatting with Intl or the library's equivalent, passing explicit locale and time zone.
6. Make layout direction-agnostic and resilient to expansion.
7. Verify with pseudo-localization, an RTL locale, and plural-heavy locales; run catalog checks.
8. Report changes, new keys, untranslated keys, and residual hard-coded strings.

## Guardrails

- MUST NOT build sentences by concatenating translated fragments or by interpolating translated words into other messages; word order, gender, and case differ by language.
- MUST use plural rules from CLDR (via ICU MessageFormat, Intl.PluralRules, or the library), never `count === 1 ? a : b`.
- MUST format dates, times, numbers, currencies, units, and lists with an explicit locale; never with string templates or hard-coded separators.
- MUST store and transmit instants in UTC or with an offset; convert to a named IANA time zone only for display or calendar logic.
- MUST treat translated strings as untrusted for markup: no raw HTML injection from catalogs; use the library's rich-text/component interpolation.
- MUST NOT change existing message keys or delete translations without migrating catalogs; renamed keys orphan existing translations.
- MUST NOT send catalogs or user content to external translation or machine-translation services without explicit authorization, and MUST NOT print or commit translation-service API keys.
- MUST NOT claim RTL or locale verification that was not rendered or run.

## Messages and keys

- Use stable, semantic keys scoped by feature (`checkout.summary.itemCount`), or the project's established convention (some libraries use source text as ID). Do not reuse a key because two English strings happen to match; context may require different translations.
- Provide translator context: description, where it appears, placeholders and their meaning, maximum length if constrained, and a screenshot reference when the system supports it.
- Keep whole sentences in one message, including punctuation. Use named placeholders (`{name}`), never positional fragments.
- Embedded links and emphasis belong inside the message as tags (`<link>terms</link>`) mapped to components, so translators can move them.
- Plurals: write all categories the source language needs and let translators add others (`zero`, `one`, `two`, `few`, `many`, `other`). Always include `other`. Use `=0` for an exact-zero phrasing distinct from the grammatical category.
- Select: use `select` for gender or variant phrasing and `selectordinal` for ordinals. Nest only when unavoidable; prefer separate full sentences over deeply nested patterns.
- Format numbers inside messages with the message formatter (`{count, number}`) so digits localize.
- Do not translate identifiers, log messages meant for engineers, or data values; do translate accessibility labels, alt text, titles, validation errors, emails, and notifications.

## Locale negotiation and fallback

- Use BCP 47 tags (`pt-BR`, `zh-Hant-TW`, `sr-Latn`). Normalize casing and match with a proper algorithm (lookup or best-fit), not string prefix hacks.
- Define a fallback chain per locale (for example `fr-CA -> fr -> en`) and a missing-key policy: fall back in production, fail or warn loudly in development and CI.
- Respect an explicit user choice over headers or device settings, persist it, and make it changeable from every page.
- Separate language from region-specific settings when the product needs it (language, formatting region, currency, time zone, units, first day of week).
- Load only the needed locale's catalogs; avoid shipping every language in the main bundle. Ensure server and client render with the same locale and time zone to prevent hydration mismatches.

## Formatting with Intl

- Dates and times: `Intl.DateTimeFormat` with `dateStyle`/`timeStyle` or skeleton-like options; never hard-code `MM/DD/YYYY`. Pass `timeZone` explicitly when rendering on a server.
- Numbers and units: `Intl.NumberFormat` (including `style: 'unit'`, `notation: 'compact'`, `signDisplay`).
- Currency: format with the transaction's currency code, not the user's locale default; keep amounts in minor units or decimals, never floats for money. Locale controls presentation, not which currency.
- Lists: `Intl.ListFormat` for "A, B, and C".
- Relative time: `Intl.RelativeTimeFormat`, with a defined threshold for switching to absolute dates.
- Names of languages, regions, and currencies: `Intl.DisplayNames`.
- Parsing user input (numbers, dates) is harder than formatting; use locale-aware parsing or constrained inputs, and never assume `.` is the decimal separator.
- Cache formatter instances when formatting in hot loops.

## Time zones and calendars

- Distinguish instants (a moment in time), local date-times (a wall-clock event in a named zone), and dates without time (birthdays, due dates). Store each accordingly; a date-only value converted through UTC can shift by a day.
- Use IANA zone names, not fixed offsets, for future events; offsets change with DST and policy.
- Schedule recurring events in the user's zone, and test DST transitions and zones with non-hour offsets.
- Respect first day of week, week numbering, and non-Gregorian calendars where the product supports them.

## Layout, RTL, and bidi

- Set `lang` and `dir` on the document root (and on embedded content in another language). Derive direction from the locale, not from a hard-coded list scattered in components.
- Use CSS logical properties and values (`margin-inline-start`, `padding-block`, `inset-inline-end`, `text-align: start`) instead of left/right. Flexbox and grid follow direction automatically when not overridden.
- Mirror directional icons (back/forward arrows, progress) but not logos, media playback controls by convention, or icons depicting real objects. Check the platform's guidance.
- Isolate user-generated or mixed-direction text with `dir="auto"` or `<bdi>` so phone numbers, usernames, and code do not reorder surrounding text.
- Allow for text expansion (often 30-40 percent, more for short labels) and contraction; avoid fixed widths, truncation of critical labels, and text baked into images.
- Support scripts with taller glyphs and line breaking rules (CJK, Thai); do not rely on spaces for word breaks or on uppercase transforms that some scripts lack.

## Sorting, search, and text processing

- Sort with `Intl.Collator` (or database collations) for the user's locale; byte order is wrong for most languages.
- Search and compare with appropriate sensitivity (accents, case) and Unicode normalization (NFC/NFKC); use `localeCompare` or collator options rather than `toLowerCase()` equality.
- Count and truncate by grapheme clusters (`Intl.Segmenter`), not UTF-16 code units, to avoid splitting emoji and combined characters.
- Use locale-aware case mapping (`toLocaleUpperCase(locale)`); Turkish dotted/dotless i is the classic failure.

## Backend and non-UI surfaces

- Accept locale explicitly in API calls for localized output; keep machine-readable payloads locale-neutral (ISO 8601 dates, numeric amounts, currency codes).
- Localize emails, push notifications, PDFs, and SMS using the recipient's stored locale and time zone, not the server's or the sender's.
- Return error codes plus parameters from APIs so clients can localize messages, or localize server-side by explicit locale.
- Store text as UTF-8 end to end, including databases, files, and CSV exports (consider BOM requirements of target tools).

## Translation workflow

- Extract keys automatically where the library supports it; keep source catalogs generated, not hand-merged.
- CI should fail on missing keys in the source locale, invalid ICU syntax, placeholder mismatches between source and translation, and unused keys (warn).
- Version catalogs with the code; avoid editing translations directly in production systems without a sync path.
- Mark machine-translated strings for review; never ship them silently for legal, medical, or pricing content.

## Pseudo-localization and testing

- Use pseudo-localization (accented characters, expansion padding, bracket markers) to reveal hard-coded strings, truncation, and concatenation. Add a pseudo-RTL mode if available.
- Unit test message formatting for plural categories in at least one language with complex plurals (for example Arabic, Polish, or Russian) and with zero.
- Test date logic across DST boundaries and with the process time zone set to something other than UTC.
- Snapshot or visually check key screens in one RTL and one long-text locale.

## Verification

- Grep the scope for remaining string literals in UI code, `+` or template concatenation around translated text, `toFixed`, manual date formatting, `left`/`right` CSS, and plain `sort()` on user text.
- Run the project's extraction and catalog validation; confirm no missing source keys and no placeholder mismatches.
- Render pseudo-locale and an RTL locale; check layout, mirroring, and bidi isolation.
- State which checks ran and which are recommended only.

## Report

Return: library and conventions followed; strings externalized and keys added or renamed (with migration notes); formatting and time zone changes; RTL/layout changes; checks run (with results) separated from checks not run or only recommended; and remaining untranslated or hard-coded items. For hreflang, localized URLs, and international SEO, point to `seo`.
