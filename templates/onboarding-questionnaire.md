# Edition onboarding questionnaire

Answer these before configuring anything. The answers become your edition config, locale pack, source registry, and editorial skill bindings. If you are adapting an existing edition, update the answers and diff the config.

## 1. Identity and reader

1. What is the edition's name, tagline, and one-sentence purpose?
2. Who is the reader? (Situation, reading times, what they already know, what they want from you.)
3. What is the **home dateline** — the city/region the reader lives in or identifies with? (It is one dateline, never the automatic centre.)
4. What timezone governs edition dates, schedules, and day boundaries?
5. What are the publication days and preferred reading times? (Weekday/weekend/holiday differences?)

## 2. Language and locale

6. What is the primary publishing language and script? (BCP 47 tag, e.g. `en-GB`, `es-MX`, `ja-JP`, `ar-EG`, `zh-Hant-HK`.)
7. Text direction (`ltr`/`rtl`) and font preferences (serif body, sans labels, availability on readers' devices).
8. How are dates, times, numbers, currency, units, quotes, and lists formatted locally?
9. What are the conversational tone and register? Give 2–3 examples of writing you like and 2–3 you dislike.
10. What local vocabulary/terms should be used, and what foreign slang or bureaucratic jargon should be banned?
11. What are natural headline and body length budgets in your language (characters or words)? Do not copy budgets from another language.
12. How do you want names, places, and foreign words transliterated or rendered? Are original titles kept beside translations?
13. Fill the locale pack's labels: product names, section headings (`front page`, `lead`, `must-reads`, `leader`, `briefs`, `trade-offs`, `watch list`, `editor's note`, `cover story`, `list`, `sourcing note`, `next month`), badges, and notices.

## 3. Geography, desks, and products

14. What is the balance between international and home coverage? (Default: international not below home.)
15. Which desks are active? What optional desk (e.g., sport) is opted out?
16. What are the desk definitions and boundary clarifications? Include known misfile examples from your sources.
17. Which products do you want at launch, and which later? Daily edition / science weekly / culture monthly / photo albums / periodic reviews.
18. For the culture magazine: what pools fit your readership, what is the hard exclusion list, and what minimum share of items comes from outside the home region?
19. For the science weekly: which domains are in scope, and what is explicitly not science?
20. For photo albums: do you want automatic screening (with an evaluation gate) or human-only curation? What visual sensitivities apply?

## 4. Sources and ingestion

21. Which publishers/languages/regions do you seed first? (At least 15–30 healthy feeds across 3+ regions and 2+ languages for launch.)
22. For each source: display name, short name, website, feed URL, content language, default desk, region, weight, enabled, translate flag.
23. What import window and per-feed cap? How often should ingestion run around reading times?
24. Should disabled/retired sources be hidden publicly? (Yes by default; existing story links remain intact.)
25. Is on-demand full text allowed for a private reader only, or summary+link only? What are the source/legal constraints?

## 5. Language pipeline and AI policy

26. Are any sources in other languages or scripts? Is deterministic script conversion needed? Which converter/glossary?
27. Is machine translation local-only or may it use an API? Which languages? How should translated/converted/untranslated badges and notices read?
28. Is AI classification allowed? Budget ceiling (calls/day, token cost)? Model candidate?
29. Is AI photo screening allowed? Budget ceiling? Who reviews threshold/margins?
30. Who labels the evaluation set, who reviews disagreements, and what acceptance thresholds apply (default: classification AI ≥85% and > rules; photo shortlist precision ≥90%)?

## 6. Privacy, operations, and delivery

31. Private LAN/home/VPN deployment or public web? Who are the readers/editors?
32. Where do secrets live (outside repo and web root)? Who rotates them?
33. Where are backups stored, how often, and when will you test a restore?
34. Do you want push delivery? Which channel/bot, schedule, full text vs short preview? Who owns credentials?
35. What is the rollback plan, and who is on call for a failed timer/save?

## 7. First-run acceptance

36. What will make the first edition "good enough to publish"? Write three concrete criteria.
37. What will make you turn an AI feature off immediately? (Define the off switch and who can flip it.)
