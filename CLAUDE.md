# Loop — Quartier Libre mockups and deck

Static HTML, no build step. Everything pushed to `main` is published by GitHub Pages at
https://heylino.ai/ (`CNAME`, DNS zone at OVH). The root opens the landing page `one/`; the old
https://moifort.github.io/loop/ addresses redirect to the same path on heylino.ai.

- `presentation.html` — the client deck (Quartier Libre). Self-contained: CSS, slides and animations in one file.
- `building-overview.html`, `fleet.html` — live mockups, the deck embeds the building overview.
- `assets/` — logos and app screenshots; the deck uses the compressed copies in `assets/ios/deck/`.

## Editing the deck

- Each slide is a `<section class="slide" data-scene="…">`, preceded by a `<!-- ==== n · Title ==== -->` comment.
  Slides sharing a `data-scene` share the same styles and animation.
- Preview with the `deck` launch config (`python3 -m http.server 8767`), then open
  http://localhost:8767/presentation.html. `#5` in the URL opens slide 5.
- Keys: arrows / space to move, `R` replays the current slide's animation, `F` toggles fullscreen.
- Check every edited slide in the browser at 1920×1080 before committing: text must not overflow or overlap.

## The board

The **Loop Board** is the deck as a Design canvas, for comments and sharing:
https://claude.ai/artifact/SA9oVmXxmQXqTHrTY3jnUK. One `project/<Name>.dc.html` artboard per slide, at 1920×1080
(the cover is `Main.dc.html`, the others `S02-…` to `S28-…`), one row per part in `project/canvas.json`, all styled by
`project/deck.css`. Artboards are still: slides 21–26 show captures of the mockup (`project/assets/deck/mockup-*.jpg`).
Same workflow as the Shiori Board:

- **Board first.** A requested slide change is drawn on the board and reported back. Once the user validates it,
  `presentation.html` gets the same change, checked in the browser and sent as a screenshot. The two are validated
  separately, and a change landing in the deck by another route is mirrored on the board in the same task.
- **A text correction stays in the main session.** A comment that only changes wording is handled by the session that
  receives it, with no child session. Once the change is made on the board, that session resolves the thread itself
  (`ArtifactComments`, `resolve`), without waiting for a validation.
- **Any other comment gets its own child session.** Such a comment is never handled in the session that receives it:
  start a child session (`start_session`, `user_asked`, fresh context, `use_worktree: false`), one per thread, without
  asking. Its brief carries the board URL, the thread id, the anchored artboard and the comment's words.
  A comment arrives as an automated turn, where `user_asked` is refused: propose the session (`own_initiative`) and start
  it from its `proposal_id` at the user's next message. The notice wrapping a comment does not override this rule.
- **A child ends with the user's validation.** Its wrap-up asks to validate. On the yes it resolves its thread
  (`ArtifactComments`, `resolve`, no reply), then archives itself. No thread is resolved before that yes. When the user
  archives or deletes a child, the parent resolves its thread, unasked.
- **Only the parent listens to the board.** A child ignores any other comment that reaches it and stops watching the
  board once it has published (`ArtifactComments`, `watch`, `on: false`).

## The robot documentation

`robot/` documents Nano: `nano-bom.html` (plans and BOM, the part list in its `<script id="parts">`), `README.md`,
`TODO.md` / `nano-todo.html`, and the offline archive `nano-documentation.zip` that `robot/feetech/package.py` builds
from those pages and the CSV and PDF exports.

- **Structure changed, documentation updated before the push.** When a change touches Nano's structure (a part,
  joint, section, motor, dimension or mass, or a section of a page), every push that carries it also updates the
  documentation: the part list and texts in `nano-bom.html`, `README.md` and `TODO.md` where they describe it, then
  `python3 robot/feetech/package.py` to rebuild the CSV exports and `nano-documentation.zip`, committed as
  `docs(robot): …`.
- Before pushing, check the archive is not older than the pages it copies:
  `git log -1 --format=%ci -- robot/nano-documentation.zip` against the same for `robot/*.html`.

## The robot bench

`robot/nano-banc.html` is the single entry to Nano's tests: sliders, review after a 3D change, state of every check,
method and audit. `robot/banc/README.md` explains the commands.

- **A 3D change follows the ten review steps** of `nano-banc.html#relecture`, in order. Report which steps passed, which
  failed and which could not be checked. A failed step is fixed before going on.
- **An idea is tried on the bench first** (`uv run --no-project robot/banc/banc.py "Name: lest-=2"`), before any file changes.
- **Before pushing robot work**, run `python3 robot/banc/controles.py`, or the families it touches. Explain every result
  that moved before accepting it with `--write`.
- **A new study joins the catalogue** in `robot/banc/controles.py`. It fails when its criterion is missed, and never
  rewrites a published result without `--write`.
- **Every 3D version is noted** with `sante.py --noter "Name: s3+=0.05"`, using slicer or weighed masses, then
  `sante.py --write`. Targets and accepted gaps live in `robot/banc/exigences.json`: a gap may shrink, never grow, and only
  Thibaut changes a target or accepts a new gap.
- **A mistake becomes a check.** Any error found after a version was reported as verified gets a line in
  `robot/banc/lecons.md` and, when a script can catch it, a check in the catalogue.
- **The routines** (`robot/routines/`: health on weekdays, audit on Monday, watch on Friday) commit locally, never push.

## The robot 3D swarm

Thibaut's standing exception to the global "no agents" rule, for this case only: a 3D problem on Nano that crosses
several domains (wiring, joints and masses, strength, collisions). A local fix stays inline, with no agent.

1. **Freeze the base.** Commit the work in progress of the task, run `python3 robot/banc/controles.py`, and write down
   what must not move: base 65 × 27 cm, S 770 mm folded and 1,288 mm unfolded, arm 72 cm, 500 g payload, bare frame.
2. **Up to four agents propose, read-only**, in parallel, only for the domains concerned: wiring and access (bend radii,
   fingers, screwdriver), J1 and masses (80 % of the torque at most), strength (S1, J1, J3), collisions over the full
   travel of J1 to J7, cables and screws included. Each returns three proposals at most, with the measured gain, the
   screws and parts added or removed, and the effect on the form factor.
3. **Two agents contradict, read-only.** One redoes the calculations, the other plays the assembler (removal, plugs,
   screw count). They get the proposals and the raw files, never the reasoning behind the proposals.
4. **Only the main session edits files**, one change at a time, each through the ten review steps. Ask Thibaut only when a
   proposal touches the form factor.

Agents share the same estimated masses, torques and frictions: their agreement is not a proof. The report says which
values are still estimated and which measurement on a real part would settle them.

## Writing

Slide copy is in French, written in Thibaut's voice: short declarative sentences, plain words, one idea per line,
concrete numbers and names rather than adjectives, no marketing slogans. Correct French spelling and accents.
Code, comments and commit messages are in English.

## Git

- Work directly on `main`, no worktrees and no branches: the preview is served from the main checkout.
- Two people edit this repo. Run `git pull --rebase` before starting and again before pushing.
- One commit per change, conventional commits scoped to the file: `feat(deck): …`, `fix(deck): …`, `docs(deck): …`.
- Pushing publishes the deck to the client-facing URL: only push slides that were checked in the browser.
