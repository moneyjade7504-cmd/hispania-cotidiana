# V6.1 test report
- Run 1: synthetic Spanish audio (27.037s), generated cue SRT, 8 shots, 8 different camera types, 11 cast IDs, 31 draft asset requests. Structural QA PASS.
- Run 2: same voice/script, new project ID and saved usage history; 8 shots, 31 draft requests. Structural QA PASS.
- No-SRT run: 8 shots, 30 draft requests, marked provisional.
- Audio duration obtained from ffprobe; full timing coverage, no adjacent camera or variant duplicates, exact cue text token conservation. Cue-level timing within cues remains estimated.
- No new art or animation produced by director. Visual QA NOT_TESTED. Existing V6 engine and original eight-view motion test retained.
