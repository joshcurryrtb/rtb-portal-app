# Test week PB stickers: add a TEST WEEK layout to Share it

For Claude Code on the RTB Mac mini (portal source). Build in the portal source, not on GitHub: GitHub only holds built files. Same approach as the CREW stickers.

## What to build
1. On the Share it screen, add a **TEST WEEK** button to the layout pills (beside PB, SESSION, BIG NUMBER, WEEK, LIFT LIST, SMALL TAG, CREW). Show it when the member has at least one deadlift, squat or bench logged in the latest test week.
2. Tapping TEST WEEK opens a row of 3 designs Josh picked: **TAPE**, **SLASH**, **STACK**. Tapping one shows it in the preview.
3. Draw each design live in the existing share sticker canvas code (same module as the `pb`, `lifts` and CREW layouts, same Anton and Barlow Condensed fonts and RTB logo), not as static PNGs, so the numbers are the member's real PBs. Transparent background, same export size and scale as the other stickers.
4. Numbers: the member's own best 1 rep max for DEADLIFT, SQUAT and BENCH logged in the latest test week window (the same `testWeek` start to end window and TrainHeroic data the leaderboard already ranks on), in kg. Always in that order: DEADLIFT, SQUAT, BENCH. If `member_home.record` doesn't carry these yet, have the feed job add `share.testWeek` = { label, deadlift, squat, bench } (kg numbers, null if not tested).
5. A lift with no test week result shows `TBC` in place of the number, with no KG.
6. Decimals: show 142.5 as 142.5, drop ".0". Long numbers shrink to fit, never overflow.
7. Copy sticker and Save or share work exactly as they do now.

## Rules
- No body weight anywhere, on the stickers or in any new feed field.
- No dashes (hyphens or em dashes) in any copy.
- Colours: black #141414, white, RTB red #FF0028 only.
- Every other layout, including CREW and the hidden body weights, stays exactly as it is.

## Visual targets (match these)
Branch `test-week-stickers-design` of joshcurryrtb/rtb-portal-app, folder `design/test-week-stickers/` (`git fetch origin test-week-stickers-design`):
- 04_tape.png, 08_slash.png, 10_stack.png: the 3 picked designs (sample numbers 180, 140, 100)
- 00_contact_sheet.png: all 10 options Josh saw (he picked 4, 8 and 10)
- render.py: exact layout maths (sizes, positions) for the 3 designs, functions d4 (TAPE), d8 (SLASH), d10 (STACK); port them to canvas. Runs with the bundled fonts/ and rtb-logo-white.png
- This spec: MAC_MINI_SPEC.md

Do not merge this branch into main: it is reference only.

## Check before deploy
Josh's account shows the TEST WEEK button, all 3 designs render with his real test week PBs (or TBC), Copy and Save work, the other layouts are unchanged, and leaderboard.json still has no body weight. Reply with the build number.
