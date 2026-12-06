# Consolidated Inconsistency Report

> **Status:** No files modified.
> **Canon:** `chapters/*.md` — `LEGACY_REFERENCE.md` is only a guide and is partially stale.

---

## Table of Contents

1. [High Priority — Timeline / Dates](#1-high-priority--timeline--dates)
2. [High Priority — Ch23 vs LEGACY_REFERENCE.md](#2-high-priority--ch23-vs-legacy_referencemd)
3. [High Priority — Geography / Locations](#3-high-priority--geography--locations)
4. [Medium Priority — Stats / Character Details](#4-medium-priority--stats--character-details)
5. [Medium Priority — Lore Docs / Tech](#5-medium-priority--lore-docs--tech)
6. [Low Priority — Typos / Wording](#6-low-priority--typos--wording)
7. [Dropped False Positives](#7-dropped-false-positives)
8. [Reference Fixes: Applied vs Stale](#8-reference-fixes-applied-vs-stale)
9. [Suggested Next Steps](#9-suggested-next-steps)

---

## 1. High Priority — Timeline / Dates

### 1.1 Ch18 → Ch19 → Ch20 time regression

- `chapters/chapter_18.md:447` — Sept 15, 12:15
- `chapters/chapter_19.md:3` — Sept 15, 10:30 (earlier than Ch18)
- `chapters/chapter_20.md:3` — Sept 15, 3:30 (earlier again), then `:449` "One month passed," and `:585` status = Oct 15, 10:30
- **Issue:** This is a clear chronology break.

### 1.2 Ch20 header still wrong

- `chapters/chapter_20.md:3` says "September 15, 2120 | 3:30."
- `LEGACY_REFERENCE.md:228` claims the header now reads "September 15 – October 15, 2120," but that fix was not applied.
- **Fix:** The header should be a Sept 15–Oct 15 montage or Oct 15.

### 1.3 Ch20 "barely over a month"

- `chapters/chapter_20.md:506` says Kael entered the apocalypse "barely over a month ago."
- Aug 9 → Oct 15 is 67 days, i.e. barely over two months.

### 1.4 Ch3 timing

- `chapters/chapter_3.md:3` starts 19:45; status at `:260` is 20:15.
- `:5-7` says "nearly two hours" of searching, then cooking/eating. Thirty minutes is impossible.

### 1.5 Ch8 "a few days ago"

- `chapters/chapter_8.md:81-82` says Cherry was found "a few days ago."
- Ch5 is Sept 10 20:30; Ch8 is Sept 11 09:30 — about 13 hours.

### 1.6 Ch15/Ch16 day count

- `chapters/chapter_15.md:451` — "Three days passed."
- `chapters/chapter_16.md:604` — "For the following four days…"
- Could be inclusive counting, but wording conflicts. **Lower priority.**

---

## 2. High Priority — Ch23 vs LEGACY_REFERENCE.md

`LEGACY_REFERENCE.md` describes a different siege than the actual chapter.

### Actual chapter_23.md

- Two waves.
- First lull at 22:00 (`:129`).
- Second wave shortly before midnight (`:177`).
- Cleared by 00:30, Oct 16 (`:259`).
- Relief arrives during/after the second wave, around midnight.
- Fleet: 20 Leviathan cruisers + 5 Juggernaut Strike-Cruisers (`:241`).
- No sika deer, no rake wound, no "94 combat + 40 SDD" count.
- 15 TPV soldiers total, ~3,000 civilians.

### LEGACY_REFERENCE.md:180 says

- 4 waves in 7 hours
- Midnight third wave
- Pre-dawn fourth wave with a blade-antlered sika deer
- Kael takes a rake across the shoulder
- Dawn relief fleet
- 94 combat troops + 40 SDD general personnel
- `:69` and `:150` call it the "Four-Waves Siege"
- `:188` says Kael has an antler-rake wound

### Conclusion

Either the reference is from an older/longer draft, or `chapter_23.md` is missing two waves and the sika-deer/rake beat. **This is the biggest reference-vs-chapter mismatch.**

### Minor

`Chapter_22.md:99` establishes mutated sika deer among the animals; the Ch23 wave descriptions (`:91`, `:179`) omit them.

---

## 3. High Priority — Geography / Locations

### 3.1 Hyōgo vs Kyoto

- `chapter_21.md:3` — "Foothills of Mount Myōken, Hyōgo"
- `Chapter_22.md:3` — "Mountain Foothills base Town, Kyoto"
- `chapter_23.md:3` — "Kyoto Shelter Complex, Mountain Foothills"
- Likely one is a command region and one a prefecture, but the headers treat them as the same place.

### 3.2 Blast direction

- `Chapter_22.md:337` — Ariga saw the blast from the south-southwest.
- `chapter_18.md:334` — Japan epicenter is Shingu, Wakayama, which is south-southeast of Mount Myōken.
- If Ariga means the Shingu awakening, this is wrong; if he means the Osaka/Giant Tree event, "south-southwest" could work. **Needs clarification.**

### 3.3 Ch11/Ch12 Yodo crossing

- Ch11 crosses/fights on "Yodo River Bridge."
- Ch12 then reaches the river again with every bridge destroyed. The group's position relative to the Yodo is muddled.

### 3.4 Cable distances

- `chapter_12.md:400` — both cables "stretched over 900 meters."
- `:471` — "After crossing 150 meters…"
- `:492` — at least another hundred meters to the pillar.
- **Total:** ~250–300 m, not 900 m.
- `chapter_13.md:418` — third arc "Same length as the first" (~900 m).
- `:466` — 80 m; `:529` — 46 m; `chapter_14.md:250` — 34 m remaining. **Total:** ~160 m.
- **Issue:** Major distance contradiction.

### 3.5 Ch18 destruction scale — known/intentional

- `prelude.md:28` — "more than 100km2 area"
- `chapter_18.md:326` — destruction radius "exceeds one hundred kilometers"
- `LEGACY_REFERENCE.md:86,238` explicitly says this is knowingly ignored. **Note only.**

---

## 4. Medium Priority — Stats / Character Details

### 4.1 Ch10 strength increase

- `chapter_10.md:86` — initial strength increased "nearly forty percent."
- `chapter_1.md:716,786` — 0.65 → 1.05, about +61.5%.

### 4.2 Ch2 arm vs shoulder

- `chapter_2.md:79-80` — teeth graze "his arm."
- `:147-148`, `:185-186` — wound is the right shoulder.
- **Issue:** Minor anatomical inconsistency.

### 4.3 Ch10 "mutated birds"

- `chapter_10.md:295` — "mutated birds (four Japanese serows)."
- Serows are goat-antelopes, not birds.

### 4.4 Ch5 vs Ch14 mutation mechanism

- `chapter_5.md:167` — Cherry's mutation came from Kael's energy, "like unlocking a sealed door."
- `chapter_14.md:723` — "she drank my blood."
- **Issue:** Retcon/mechanism inconsistency.

### 4.5 Ch22 "ragged teenager"

- `Chapter_22.md:221` — Kael is called a "ragged teenager."
- He is 21 (`chapter_1.md:558,661`).

### 4.6 Ch1 age line vs reference

- `chapter_1.md:137` still says "Twenty years old."
- Status sheet says 21 (`:558,661`); pre-apocalypse sheet says 20 (`:733`).
- Because it is his birthday, the text is defensible. But `LEGACY_REFERENCE.md:226` claims the line was changed to "Twenty-one" and it was not applied. Treat as a **stale-reference note**, not necessarily a story error.

---

## 5. Medium Priority — Lore Docs / Tech

### 5.1 Ch18.5 vs Ch21 vehicle tech

- `chapter_18_5.md:135-139` — ground vehicles no longer use wheels; magnetic levitation/repulsors, hydrogen or fusion power.
- `chapter_21.md:583-587` — HMVs use wheels/natural gas; after the "Great War," humanity shifted to "electric-powered transportation."
- HMVs can be old pre-war relics, but "electric" vs maglev/hydrogen/fusion needs reconciliation.

### 5.2 Ch9 vs Ch18.5 Nakamura

- `chapter_9.md:44` — Nakamura is "currently serving" at Izumo Coastal Base.
- `chapter_18_5.md:64` — Izumo is his "Former station."
- **Issue:** Direct current-vs-former contradiction.

### 5.3 Caste percentages

- `Caste Hierachy.txt:32` — Class 2 = 0.9%.
- `chapter_18_5.md:87` — Class 2 = 0.1%.
- **Issue:** Tenfold discrepancy.

### 5.4 World doc

- `world_in_2120.md:8` — title says "The World in 2126"; story is 2120.
- `:10` — population "18–22 billion," inconsistent with the post-collapse scale / LEGACY_REFERENCE 10.46B.
- **Issue:** Major doc inconsistency.

### 5.5 Military naming

- `Military/Military.md:221` — Verdant Guard HQ = "Kyoto Black Citadel."
- `:496` — RC-05 Western Defense Command HQ = "Kyoto Strategic Fortress."
- `:630` — JB-24 = "Kyoto Black Citadel."
- Could be the same installation with two names, or two different HQs. **Needs clarification.**

### 5.6 JB-26 / TPV

- `Chapter_22.md:357` — Ariga commands a TPV contingent attached to JB-26 Himeji Naval Fortress.
- `Military/Military.md:632` — JB-26's primary branch is HRA.
- A TPV contingent at an HRA base is plausible; not a hard error, but worth clarifying.

### 5.7 Medicals gel

- `Medicals.txt:55-58` — bio-printed regenerative gel is restricted to Class 3/2.
- `chapter_6.md:36-47` — Kael finds "Rapid Dermal Repair -- Gen II" and regeneration gel in a civilian Food Hub.
- **Issue:** Possible contradiction depending on whether that is true regenerative medicine.

### 5.8 Ch22 power timeline

- `Chapter_22.md:75` — "For the past month, there had been no functioning power facility in the area."
- `:351` — electrical equipment "came back to life a few days later."
- **Clarify:** whether "came back" means shelter backup, not grid power.

### 5.9 Weapons wording

- `Weapons.md:18` — spear is "salvaged alloys."
- `chapter_18_5.md` — "scavenged unrefined alloy."
- **Issue:** Minor.

---

## 6. Low Priority — Typos / Wording

- `chapter_7.md:215` — "One hours later."
- `chapter_23.md:67` — "sufferring."
- `chapter_9.md:44` — "my son,Aoi" — intentionally kept per `LEGACY_REFERENCE.md:227`.
- `Chapter_22.md:3` — "Mountain Foothills base Town" capitalization/grammar.
- `chapter_20.md:502` — "first-year university student" is fine as a comparison; not a contradiction.

---

## 7. Dropped False Positives

- Ch5/Ch6 cat "white-brown" → "pristine white" is explained by dirt.
- Ch16 → Ch17 depth change is an in-story correction, not a hard continuity error.
- Ch3 "after the collapse" refers to the older ecological collapse, confirmed by `LostEarth_ChapterLog.xlsx`.
- Ch22 "four public branches" is consistent with Ch18.5's five branches because Verdant Guard is classified.
- Ch22 "40 minutes" vs "an hour" fighting is reconcilable: the SDD fought before Kael arrived.
- Ch10 pulse-gun ownership is not clearly inconsistent.

---

## 8. Reference Fixes: Applied vs Stale

### Applied

- Crow count = 8 (`chapter_15.md:10`).
- Distance = 98 km (`chapter_18.md:504`, `chapter_20.md:215`).
- Ch2 header 17:30.
- Ch15 status "1.9" (`chapter_15.md:525`).

### Not applied / stale

- Ch1 age line still "Twenty years old" (`:137`), despite `LEGACY_REFERENCE.md:226`.
- Ch20 header still "September 15, 2120 | 3:30" (`:3`), despite `LEGACY_REFERENCE.md:228`.
- `LEGACY_REFERENCE.md:180,188` describes Ch23 content not present in `chapter_23.md`.

---

## 9. Suggested Next Steps

1. Decide Ch23 canon: two-wave chapter or four-wave reference. Update whichever is stale.
2. Fix the Ch18–Ch20 time/date cluster and the Ch20 header.
3. Define whether "Kyoto" in Ch22/Ch23 is a prefecture or a command region; align with Ch21's Hyōgo.
4. Fix hard numbers: cable lengths, strength %, Class 2 %, world year/population.
5. Reconcile vehicle tech and Nakamura's Izumo status.
6. Clean up typos last.

> Tell me which group you want fixed first, and I can apply the edits.
