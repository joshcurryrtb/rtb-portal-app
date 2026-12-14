# Crew stickers: add a CREW layout to Share it

For Claude Code on the RTB Mac mini (portal source). Build here, not on GitHub: GitHub only holds built files.

## What to build
1. On the Share it screen, add a **CREW** button to the layout pills (beside PB, SESSION, BIG NUMBER, WEEK, LIFT LIST, SMALL TAG). It always shows, even with no session data.
2. Tapping CREW opens a second row (or swipeable strip) of 10 crew designs: THE BLOCK, THE SEAL, TAPE, VARSITY, ECHO, ALARM CLOCK, PILL TAG, TICKET, SUNRISE, SLASH. Tapping one shows it in the preview.
3. Draw each design live in the existing share sticker canvas code (same module as the `lifts` and `tag` layouts, same Anton font and RTB logo), not as static PNGs, so the crew time is real text. Transparent background, same export size and scale as the other stickers.
4. Crew time: default to the member's most booked class start time over the last 8 weeks (e.g. 5AM, 5:20AM, 6PM; drop ":00"). If that isn't in member_home.record yet, have the feed job add `share.crew` with it. Under the designs, show "YOUR CREW: 5AM" with a CHANGE button that lists class times; save the pick on the device.
5. ALARM CLOCK shows the time as "5:20" plus "AM". TICKET stub shows "NO. 0520" (hour padded to 2 digits).
6. Copy sticker and Save or share work exactly as they do now.

## Rules
- No body weight anywhere.
- No dashes (hyphens or em dashes) in any copy.
- Long times (5:20AM, 12:30PM) must shrink to fit, never overflow.
- Colours: black, white, RTB red #FF0028; SUNRISE also uses #FF7000 and #FFFF00.

## Visual targets (match these)
Branch `crew-stickers-design` of joshcurryrtb/rtb-portal-app, folder `design/crew-stickers/` (`git fetch origin crew-stickers-design`):
- 00_contact_sheet.png: all 10, numbered
- 01_the_block.png to 10_slash.png: each design
- render.py: exact layout maths (sizes, positions) used to draw them; port it to canvas. Runs with the bundled fonts/ and rtb-logo-white.png
- This spec: MAC_MINI_SPEC.md

Do not merge this branch into main: it is reference only. Build in the portal source, then deploy as usual.

## Check before deploy
Josh's account shows the CREW button, all 10 designs render with his crew time, CHANGE updates all 10, Copy and Save work, and the other layouts are unchanged.
