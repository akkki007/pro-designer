# Working from an inspiration site

A screenshot shows how a site looks. A visit shows how it behaves: what moves on load, what follows the
pointer, what can be dragged, how far it glides, what scrolling starts. Read those off the running site,
write them down as numbers, then build your own page to the same numbers.

## 1. Visit

```bash
scripts/visit.py https://example.com ref/ [--click "Pricing"] [--click ".menu-button"]
```

Run it once per site, in parallel if there are several. It takes under a minute and does this:

| It does | You get |
|---|---|
| films the load | every animation with duration, delay, stagger, easing, start and end values |
| moves the pointer across the page | what follows it or leans towards it |
| carries each draggable slowly, then flings it | how closely it follows, whether it springs back, glide distance, friction |
| scrolls to the end | pinned sections, reveals, parallax rates, wheel smoothing |
| hovers one of each kind of button, link and card | the exact style changes and their transition |
| loads it on a phone and with reduced motion | what changes and what is left out |

Then **open every sheet** (`load.png`, `drag-N.png`, `scroll.png`, `hover.png`, `click-N.png`, `phone.png`).
The numbers say how long something took; only the frames show what it is.

Look closer where the site's character is. Use `--click` for menus, tabs and dialogs, `--wait 10` for a long
intro, `--drags 6` for a page with many things to grab. If you have a browser tool of your own, use it as well
for anything the script lists under "Not checked".

**If the site refuses** (403, a "verify you are human" page, a sign-in), stop. Do not disguise the browser or
work around it. Ask the user for a screen recording or screenshots. From a recording, pull frames with
`ffmpeg -i clip.mp4 -vf fps=20 f-%03d.png` and read the timings from the frame numbers.

## 2. Analyse

Say what makes the site feel the way it does, in three to five points, each tied to a number from the report.
"The paper is one big draggable sheet: it follows the pointer 1:1 and glides about 350px after a fling
(friction about 0.94)" is useful. "Smooth, playful motion" is not.

Then sort what you saw:

- **Take:** layout idea, rhythm and spacing, type scale, timings, easings, stagger, drag and scroll physics.
- **Replace with the user's own:** words, logo, name, artwork, photos, illustrations, testimonials, numbers.
- **Leave:** what does not serve the user's page. With several sites, name which one each idea came from, and
  let one of them lead, or the page turns into a collage.

Write it into `spec.md` next to the measurements from step 3:

```markdown
## Motion
| part | trigger | from -> to | ms | easing | delay / stagger | source |
|---|---|---|---|---|---|---|
| headline words | load | y 8px, blur 8px, opacity 0 -> none | 800 | cubic-bezier(.25,.46,.45,.94) | 80 each | marked.dev |

## Physics
| part | follows pointer | on release | glide | friction / 60fps frame | source |
|---|---|---|---|---|---|
| canvas | 1.0x | glides | 350px in 800ms | 0.94 | trazo |
```

## 3. Build

- Write the code yourself from the spec. Do not copy the site's source, artwork or font files.
- Use the measured easing string as it is. Do not swap it for `ease`.
- Drag: pointer events with `setPointerCapture`, `touch-action: none` on the dragged area, `cursor: grab` and
  `grabbing`. Keep the last few pointer speeds; on release move by the speed each frame and multiply it by
  `friction ** (dt / 16.7)`, so it feels the same at 60 and 120Hz. No glide if the pointer had stopped first.
- Animate `transform` and `opacity`. Leave content readable if JavaScript fails.
- Under `prefers-reduced-motion: reduce`, show the end state and skip the glide, even if the site does not.
- Give everything that can be dragged or hovered a way to work by keyboard and touch.

## 4. Compare and fix (loop)

```bash
scripts/visit.py http://localhost:3000 mine/      # same options as the first visit
scripts/visit.py --compare ref/ mine/
```

Fix the `DIFFERS` rows that you did not choose, then visit again. Put the film strips side by side too: same
order of events, same feel. Rows such as the font name will differ on purpose; list those in the report. Drags
are paired in the order they are found, so check that row 1 means the same thing on both pages.

For parts that should also look the same, take `ref/top.png` as the reference image and run steps 2 to 7 on it
(it is already at dpr 1 and the viewport you asked for).

**Stop when** every row matches or has a reason, and the strips tell the same story.

## Report

Say what you took from which site, what is the user's own, the compare result ("41 of 46 match, 5 on purpose"),
and what nobody checked: sound, other browsers, real touch hardware, anything behind a sign-in.
