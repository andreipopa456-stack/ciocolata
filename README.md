# Călătorie în lumea ciocolatei – educational animated film

**De la arborele de cacao la tableta de ciocolată**
An animated educational film in Romanian for children in 2nd grade (8–9 years old).

---

## What is in this repository

```
calatorie-in-lumea-ciocolatei/
├── README.md            ← this file: the full instructions (read it first)
├── characters.md        ← character bible: how every character looks (follow it exactly)
├── facts.md             ← verified facts, flags, stages and route (nothing on screen may contradict it)
├── audio/
│   └── narration.mp3    ← the finished Romanian voiceover (5 voices), the master timeline
├── script/
│   └── scenariu.txt     ← the exact script, with the speaker of every line
└── references/          ← real photos and flags, used as drawing references
```

Read **all** of these files before starting.

---

## The task

This is animation, not motion graphics. Make a high-quality 2D or 2.5D educational animated film for Romanian children aged 8–9. It should combine illustrated animation, infographic storytelling and explanation graphics: illustrated scenes, characters, environments and visual storytelling, not just text and shapes moving.

### 1. The audio is the master timeline (most important rule)

- `audio/narration.mp3` is the finished voiceover. Do **not** change, cut, speed up or re-record it.
- It has **5 speakers**:
  - **Andrei**: the main character
  - **Kofi**: a boy from Ghana
  - **Sofia**: a girl from Ecuador
  - **Bunicul Pedro**: a cocoa farmer, Sofia's grandfather
  - **Doamna Marie**: a chocolate specialist in Belgium
- `script/scenariu.txt` says who speaks each line. Some names are spelled phonetically in the audio (Kito, Cimborazo, Akuaba, Tete Kuarși, Mari). **On screen and in the subtitles, always use the correct spelling from the script** (Quito, Chimborazo, Akwaaba, Tetteh Quarshie, Marie).
- First, transcribe and align the audio with **word-level timestamps** (for example with Whisper or a forced-alignment tool), using `script/scenariu.txt` as the reference text. Save `subtitles.srt` and a JSON file with word and speaker timings.
- Split the audio into the **19 scenes** of the script by matching each scene's first line. The real scene lengths come from the audio. The timings in the script are only a guide.
- **Every visual must appear exactly when its words are spoken.** When someone says „steagul”, the flag appears. When they say „fermentarea”, we see fermentation. Romanian labels pop in on the matching word.
- **Lip-sync:** only the character who is speaking moves their mouth. The others listen and react.
- Where the visuals need more time than the voice, extend the picture with music and ambience. After each of the 5 recap questions in scene 19, hold the picture for **6–8 seconds** so children can answer, and shift the following audio accordingly.

### 2. Characters

Follow `characters.md` exactly. Make turnaround sheets, expression sheets and mouth shapes for all 5 characters first, then reuse them so they look identical in every scene. Andrei wears his **winter outfit** in Romania (scenes 1, 2, 19) and his **travel outfit** everywhere else.

### 3. Accuracy

Everything on screen must match `facts.md`: flags, maps, capitals, the cocoa tree, the pod, the stages and the ship's route (Pacific → Panama Canal → Atlantic). Where `facts.md` says nothing, check Wikipedia or Britannica. Never invent numbers. Show no real brands or logos. All on-screen text is in **Romanian** with correct diacritics (ă, â, î, ș, ț), short and easy to read.

### 4. Reference images

- `references/` contains a **starter set** of photos, sorted in folders: `maps-flags/`, `romania/`, `ghana/`, `ecuador/`, `plantation/`. Use them first. The flags are complete and correct.
- The starter set is **not complete**. Actively search for more and better reference images yourself on Wikimedia Commons (or Unsplash and Pexels), wherever you think they will improve the film. Priorities:
  1. **Plantation** (only 2 photos so far). Find more of:
     - the cocoa tree with pods on the trunk
     - the small flowers on the trunk
     - pods in different colors
     - a pod cut open with the beans in white pulp
     - beans fermenting under banana leaves or in wooden boxes
     - beans drying in the sun
     - jute sacks
  2. **Belgium and the factory** (no photos yet):
     - Brussels (Grand-Place)
     - pralines
     - roasted beans and cocoa nibs
     - cocoa butter and powder
     - liquid chocolate, molds, a conveyor belt
     - dark, milk and white chocolate
  3. **Transport:** a port with cranes, a cargo ship, the Panama Canal.
  4. Anything else that helps you draw places, plants, animals and machines accurately.
- Use only freely licensed images and note every source in `references/sources_used.txt`.
- If you cannot download images, draw from reliable knowledge and `facts.md`. Never guess the look of the cocoa tree, pod or beans: describe them as in `facts.md`.
- The photos are **drawing references only**. The film itself is illustrated, not a photo collage.

### 5. Visual style for 8–9-year-olds

- Warm, beautiful and high-budget, but **not babyish**. Think of a modern 2D animated series for 6–10-year-olds, not a preschool show. Natural proportions (about 5 heads tall for the children), expressive but not exaggerated faces, smart and curious characters.
- Stylized 2D or 2.5D: clean outlines, soft cel shading, painterly backgrounds with real detail, warm lighting, parallax depth and smooth camera moves.
- Color worlds:
  - **Romania**: cozy winter blues and warm indoor light
  - **Ghana**: sunny golds, oranges and lush greens
  - **Ecuador**: deep rainforest greens and Andean blues
  - **Plantation**: greens with pod colors
  - **Belgian factory**: clean whites and steel with rich chocolate browns
  - **The chocolate theme throughout**: cocoa, caramel and cream
- Infographic layer, integrated into the scenes:
  - Romanian labels, arrows and step numbers
  - a **progress bar** of the whole process in the plantation and factory scenes
  - Andrei's **travel journal** pages and the **map with an animated route** at every change of country
  - a **passport stamp** for each country
- Readable text: big, clear font, few words, on screen long enough for slow readers.
- Respectful, varied and modern depictions of every country: cities and villages, everyday life, no stereotypes.

### 6. Sound design (separate from the voice)

Create sound effects, ambience and music on **separate tracks** under the voice:

| Track | Content |
| --- | --- |
| 1. Voice | `audio/narration.mp3`, untouched |
| 2. Ambience + effects | see the list below |
| 3. Music | see the list below |

Mix music and ambience low under the voice (about −18 to −24 dB below speech, with automatic ducking while someone speaks). Let them rise a little in pauses and transitions. Use royalty-free or AI-generated sounds (for example the ElevenLabs Sound Effects generator, or freesound.org with suitable licenses) and list every source.

Sounds by place:
- **Romania (1, 2, 19):** winter wind, a rustling wrapper, a chocolate bar snapping, journal pages turning, a cozy room
- **Map and globe:** a globe spinning, map paper unfolding, a whoosh along the route, a stamp sound for each country
- **Ghana (3):** the murmur of Accra, a market with no clear words, tropical birds, light rain, children laughing at school, a football bouncing, traditional drums in the music
- **Ecuador and plantation (4–10):**
  - rainforest, parrots, insects, Andean wind
  - rain on leaves, a pod being cut, beans poured into wooden boxes, banana leaves rustling, beans raked while drying, sacks dropped
  - a truck, port cranes, a ship horn, ocean waves
- **Belgian factory (11–18):** running water (hand washing), the factory hum, rotating roaster drums, a grinder, a press, rollers, flowing liquid chocolate, mixers, a conveyor belt, the cooling-tunnel hiss, molds tapping, wrapping paper, boxes closing
- **Recap questions (19):** a soft „ding” on each question, gentle music during the pauses

Music:
- **Romania:** playful and warm
- **Ghana:** light West African percussion and guitar
- **Ecuador:** Andean flute and guitar
- **Factory:** curious and rhythmic
- **Finale:** a happy, warm theme

All transitions are smooth.

### 7. Work in this order

1. Read all the files in this repository.
2. Research how high-quality educational animations for children are made and what makes them look high-budget.
3. Transcribe and align the audio, split it into the 19 scenes, and write down the scene timecodes.
4. Design the style, the character sheets (from `characters.md`) and the key environments.
5. Make an animatic synced to the audio.
6. Animate the full film, then add effects, ambience and music on separate tracks.
7. Review your own draft and improve it. Check:
   - lip-sync and timing against the audio
   - character consistency
   - accuracy against `facts.md`
   - Romanian text and diacritics
   - pacing for 8-year-olds
   - audio balance
8. Deliver the output (below).

The film is long (about 16–20 minutes). Work **part by part** (Part I: scenes 1–4, Part II: 5–10, Part III: 11–18, Part IV: 19), but keep the style, the characters and the audio sync identical across parts.

### 8. Output

Put everything in an `output/` folder:

- `film_final.mp4`: 1920×1080, H.264, all audio mixed
- `film_voice_only.mp4`: the same picture with the voice only
- `audio_voice.wav`, `audio_effects.wav` and `audio_music.wav`: the separate tracks
- `subtitles_ro.srt`: Romanian subtitles with correct spelling
- `scene_timecodes.txt`: where each of the 19 scenes starts
- `credits_sources.txt`: sources for facts, images, sounds and music

Start from scratch and choose your own tools.
