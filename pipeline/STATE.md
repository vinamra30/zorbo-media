# Free/hybrid pipeline (26 Nov)
- Voice: kokoro-onnx bm_george speed .95 (models in pipe/models), tts.py in p1/
- Render: lib/render_band.py (landscape AI image band + blurred bg + hook + burned captions, <2.9MB)
- Upload: Drive create_file (<=3.1MB) -> share anyoneWithLink -> vidiq_video_upload(url) -> social draft
- Existing Sun AI images: /tmp/claude-tool-results/*/ (list in existing.txt)
Batch1 drafts (unpublished): A 66c49d6a rev57daf937 27Nov; B b402b6d2 d42c56b4 28Nov; C 11e7f58f 34b17752 29Nov; D 40a960a8 9a3df372 2Dec; E 7eb07aa2 7644d1f3 3Dec (19:00 IST)
PUBLISHED batch1 (18:00 UTC): 27Nov U2-uq660AYs, 28Nov 0mWhKCnzaog, 29Nov mjME5a7twMg, 2Dec EQD2QezB7L0, 3Dec pY-Uj9IUI4w
Rescheduled 18:00 UTC: 30Nov 7Q8JQFTX68s, 1Dec ppwOHv7gNR4, 7Dec egBpSQf68kY, 8Dec -yDPtW31D9M
Audience: US+UK -> publish 18:00 UTC (6pm UK, 1pm ET)
Batch2 drafts (unpublished, Earth teasers, 18:00 UTC): F 4Dec 4f105b94 rev dd956890; G 5Dec bb2ef836 rev 34822935; H 6Dec e3bad2ff rev 0080bf5b
Weekly trigger trig_015oAYSNTKMdqaRTJdcs6yDe (Mon 09:35 IST)
GitHub route: repo vinamra30/zorbo-media (public), videos/ -> raw URL -> vidiq_video_upload. Weekly trigger updated to use it.
Batch3 Gravity drafts (unpublished): I 9Dec 0c837128 d147f473; J 10Dec 9d3f6bf6 c129e976; K 11Dec 40a26bc9 6e2e5bd0; L 12Dec c2c19f38 36119190; M 13Dec 23d11310 1c5fe852; N 14Dec ce973d48 04243fea

## Data-driven Shorts rules (from 1 Dec analysis: 22 Nov–30 Nov)
- 95% of views come from the Shorts feed; 94% of viewers are in the US. Publish 18:00 UTC.
- Winners: "Where Would Earth Go If the Sun Disappeared?" (1,398 views, ~26x channel norm), "Would We Suffocate If the Sun Vanished?" (1,341 views, 7 subs). The band layout + hook title outperforms the old full-frame vidIQ compose layout (328 and 2 views).
- "Would Earth Notice..." had 127% average view percentage (rewatches): loopable ending works.
- Average view duration only ~17–20 s on 30–37 s Shorts -> make Shorts 20–28 s, open with the most surprising claim in the first sentence (under 2 s), cut the spoken "full video is on this channel" line, end on a line that loops back to the first, and put the CTA on screen instead (plan.json "cta_text": "FULL VIDEO: TAP THE LINK ABOVE", shown for the last ~2.5 s).
- Use US units first (miles, °F) with metric second.
- Angles that win: big-picture consequence questions ("Where would Earth go?", "Would we suffocate?"). Weak: slow-burn numbers ("How fast would Earth freeze?").

## Batch 15-21 Dec (SCHEDULED 6 Dec)
O moon dark 15 | P shield 16 | Q body 17 | R survive 18 | S moon falls 19 | T planets 20 | U where live 21 (18:00 UTC)
IDs: 15 D5xXMTqA7uQ | 16 jGO7pFDZeLo | 17 -tDs8V_-T-Y | 18 clundddq0oA | 19 77nyr82EdZE | 20 _61IBZoQFn0 | 21 lgnJzIdFnKo

## 17 Dec analysis (own channel 20 Nov-16 Dec + competitors)
- Shorts feed = 3,406 of ~3,640 views (1-16 Dec). Shorts->long clicks only 8 views: on-screen "tap the link" CTA is not converting. Long videos: 25-82 views, avg view % 17-42%.
- Own winners: survival/"you" stakes (Suffocate 1,344 + 7 subs; Where would Earth go 1,425; Oceans freeze 844 @ 91% AVP). Moon topic proven (June Moon Shorts 1.2K-1.9K; D5xX Moon dark 370 in 1 day). Gravity series weaker (~100-300, 45-58% AVP).
- Competitors (outliers, last 3 months): Moon is the hottest topic: "What If the Moon Got Too Close?" 3.3M (20s), "What if moon gets break apart" 880K (2 days), "Moon Gets Too Close to Earth" 701K, "Sun Could Steal Earth's Moon" 711K. Survival framing: "How long would we survive without the Sun? 🥶" 2.1M. Titles are short questions + one emoji. 20-35 s.
- Long-form winners use escalation formats ("1 Second -> 1 Month Later", "1% closer every day", "Couldn't Stop?!").
- NEW RULES: title = short question + 1 emoji; survival/"you" angle where possible; end card = comment question (cta_text e.g. "WOULD YOU STAY OR RUN? COMMENT") instead of "tap the link"; 22-28 s; long-video cold open must state the payoff in line 1.

## Batch Moon (PUBLISHED/scheduled 17 Dec) long = 3PTnpdRuhNc
Long: "What If the Moon Started Falling Toward Earth? (Day 1 to the End)" Sun 20 Dec 16:00 UTC, post 94ff47c2 rev 65c642dd
Shorts 18:00 UTC: 22 fd1f29ac d899b0cd | 23 90f5043d 81f63a4d | 24 9ca28858 a04fdff1 | 25 0aea8a0c 8c4b3400 | 26 a4e330b0 9e922ad2 | 27 b09420af d04494d7 | 28 f10f262a f4107731
After the long video publishes: add its youtu.be link to each Moon Short description.
Moon Short IDs (desc linked to 3PTnpdRuhNc): 22 yO6Z6y1qaRU | 23 05jB0oAmyfs | 24 v3Ym5Ia2diU | 25 jS7grUJnoYU | 26 4ul4KtqBk4Y | 27 _G7jbi54AKQ | 28 nP4uhueUyQs

## 25 Dec: NEW ENGINE (moving 3D animation replaces still-picture Shorts)
- pipeline/engine/: eng.c (build: gcc -O3 -march=native -ffast-math -shared -fPIC eng.c -o eng.so -lm), prep.py (makes textures), lib/scenes/aud, long.py, longaud.py, shorts.py (sheet/render A-G), thumb.py, tts.py (kokoro full onnx, bm_george).
- RULE: no more still-image band Shorts. Every Short = continuous motion, cut about every 2 s, strongest picture on frame 1, text above y=1450.
- Test: silent (A,B,D,G) vs voiced (C,E,F). Compare average % viewed and views after 7 days, then make only the winner.
- Batch "Spin": long Sun 27 Dec 16:00 UTC; Shorts 18:00 UTC A 29 Dec, B 30, C 31, D 1 Jan, E 2, F 3, G 4. After the long publishes, add its link to A, C, F.
- Related videos set on all Shorts through 28 Dec (done 25 Dec).
Spin DRAFTS (unpublished until user says publish), post rev: long 2a8665ae-287b-4075-94ab-a099dae4dfb6 d83b568e | A b6087653-c8ce-4e3f-83c1-46384d43f04d ef6e5740 | B 79ab360f-3ab8-4e03-ae4a-97a1fb9abe94 be81de5d | C bbedd3bd-219f-4928-84bc-8bb48de2ccd6 af7b7f02 | D 0c33db0a-b5fc-4960-b7d8-5b181be055c6 215f2304 | E bb122dc8-5e66-4495-9f5f-71fb4e50e01a 93dcc414 | F 44e1fc3a-3827-4481-9947-77d432349478 38091e71 | G ff9b65d2-b604-4d86-b328-30512ddf748f d08f6462
Spin batch SCHEDULED 25 Dec (user approved): long rZc_KR1x9y0 (27 Dec 16:00 UTC); A TGocbfUxU4o, B 8UttiVb4Ljg, C ksig94Bmp9s, D N-IoGEhCOVk, E 0y2gNSbDddc, F ut_0lJbE2Bo, G j0qui0HBPcM.
Related video set on B, D, E, G. STILL TO DO after the long is public: set related video rZc_KR1x9y0 on A, C, F (needs Chrome). Its link is already in their descriptions.
Moon long: comment pinned.
