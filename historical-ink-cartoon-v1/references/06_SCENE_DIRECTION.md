# 06 — Scene Direction and Storyboard Skill

## Scene grammar
Each shot: one core message, focal subject, precise visual action, reaction/secondary cue, camera plan, transition, optional graphic and audio. Distinguish shot (composition) from beat (visual change within shot). Visual beat may be a glance, map reveal or prop entrance, not a new asset. For a 15–18 min documentary, ~150–240 beats is a planning range, never a forced count.

| Type | Recommended length | Use |
|---|---:|---|
| HOOK | 2–3 s per beat | startling fact, tension, contradiction, curiosity |
| NARRATOR | 4–8 s | framing, explanation, transitions |
| REENACTMENT | 4–7 s | event, actor goals, action/reaction |
| ESTABLISHING | 4–7 s | time/place, period environment |
| DETAIL | 2–5 s | coins, documents, objects, hands |
| MAP | 6–12 s | geography, location, changes |
| EXPLAINER | 6–12 s | cause/effect, chronology, hierarchy |
| COMEDY | 2–5 s | controlled visual contradiction, reaction |
| ARCHIVAL | 5–10 s | source, evidence or contested record |
| RESOLUTION | 5–8 s | outcome, synthesis |

## Hook design (example 10 s)
0.0–2.4: intriguing historical object close-up; movement on first stress.
2.4–4.9: actor reaction or contradictory fact, clear silhouette.
4.9–7.4: visual consequence, map/graphic/action.
7.4–10.0: narrator question and unresolved visual, then context.
Adapt to actual voice; do not show unrelated sensational images or misrepresent a historical event.

## Scene map rules
Use exact SRT start/end (or marked estimates), contiguous chronological ordering, no subtitle boundary splitting that breaks meaning. Merge adjacent subtitle lines into one scene when they communicate same thought. Include scene_id, start/end, narration_es, source IDs/status, type, location/period, cast IDs, assets (layer ID + asset ID + z + pose + position), primary action, visual description, on-screen text, motion cues, camera, SFX, transition, QC flags. Separate visual prompts from technical instructions. Scene prompt includes concrete composition and character DNA, no timestamps or rig notes leaked into images.

## Directing example
Narration: “En el mercado, una sola moneda podía revelar mucho sobre el poder de quien la emitía.” (fictional illustrative sample, not a sourced historical assertion).
Shot: period-neutral archive table close-up, hand holds coin, eye-level/overhead. Beat 1 coin placed on table at 0.6; beat 2 outline reveals emblem at 1.3; beat 3 zoom subtly toward emblem and editable text 'PODER' at 2.5. Sound: coin contact at 0.6; quiet paper. Preserve hand anatomy and anchor. Use actual historical coin only after source verification.

## Variety and continuity
Rotate shot scale and scene type naturally. Avoid excessive presenter shots or map-only sequences. Same room uses same ground line, entrances, character clothing and geography. Use cutaway only when narration links it. Build contrast between stillness and motion. Let information-rich moments breathe. Use a reaction after a reveal only if it adds meaning. Prefer continuity cuts, matching look direction and motion.

## Asset plan
Group by recurring cast, reusable environment kits, unique historical prop, graphic overlays and one-off poses. Generate reusable sheets first. Each asset request includes ID, version, historical reference, transparency, size, anchor, intended rig view, dependencies. Scene Text remains strictly numbered Spanish spoken lines only. Output machine-readable scene_map and animation timeline; human-readable scene prompts and quality notes separately.
