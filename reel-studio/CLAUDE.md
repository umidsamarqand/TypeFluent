# reel-studio — instructions for Claude

You are making Instagram Reels for an Uzbek audience with code (canvas + Playwright + ffmpeg).

1. Read `README.md` (project state, user preferences, pipeline) and **`MOTION.md` (mandatory
   motion rules)** before doing anything.
2. Never produce linear / simultaneous / hard-cut "slideshow" motion. Follow MOTION.md,
   plan a motion-script table first, run its QA protocol, and report each rule pass/fail.
3. Do not treat the previous video as a design template; the engine in `poster-reel/` is only code.
4. Deliver exactly one video file with music unless told otherwise. Uzbek language/people only.
5. If asked to continue earlier work, check whether `poster-reel/` exists; if not, the files are on
   branch `ccr-8621af9d-v543j1` (run `git fetch origin ccr-8621af9d-v543j1 && git checkout ccr-8621af9d-v543j1`).
