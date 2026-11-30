#!/usr/bin/env python3
"""Build the Nova Fox wiki phexts (wiki.phext + feedback.phext).
Usage: build-wiki.py <EE> <outdir>
Serializer follows the proven build_*_phext.py implode/explode pattern."""
import sys, os

EE = sys.argv[1]
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)

LEVEL_BYTES = [0x01, 0x1F, 0x1E, 0x1D, 0x1C, 0x1A, 0x19, 0x18, 0x17]
BYTE_TO_DIM = {b: i for i, b in enumerate(LEVEL_BYTES)}

def parse_coord(s):
    parts = s.replace("/", ".").split(".")
    assert len(parts) == 9, s
    return tuple(int(p) for p in parts)

def fmt(c):
    return f"{c[0]}.{c[1]}.{c[2]}/{c[3]}.{c[4]}.{c[5]}/{c[6]}.{c[7]}.{c[8]}"

def implode(scrolls):
    items = sorted(((parse_coord(k), v) for k, v in scrolls.items()))
    out = bytearray()
    state = [1] * 9
    for target, text in items:
        for lvl in range(9):
            while state[lvl] < target[lvl]:
                out.append(LEVEL_BYTES[lvl])
                state[lvl] += 1
                for j in range(lvl + 1, 9):
                    state[j] = 1
        assert tuple(state) == target, (state, target)
        bad = [b for b in text.encode() if b in BYTE_TO_DIM]
        assert not bad, f"delimiter bytes in scroll {fmt(target)}"
        out += text.encode()
    return bytes(out)

def explode(data):
    scrolls, state, buf = {}, [1] * 9, bytearray()
    for b in data:
        dim = BYTE_TO_DIM.get(b)
        if dim is None:
            buf.append(b)
        else:
            if buf:
                scrolls[fmt(tuple(state))] = buf.decode("utf-8")
                buf = bytearray()
            state[dim] += 1
            for j in range(dim + 1, 9):
                state[j] = 1
    if buf:
        scrolls[fmt(tuple(state))] = buf.decode("utf-8")
    return scrolls

FRONT = f"""# Nova Fox Wiki

![Nova Fox cover art — the fox beneath the golden nova](![nova-fox-cover.jpg](/api/media/9.9.9/9.9.9/1.1.2))

    ╱◉╲
   ╱ ∞ ╲
  │ WE  │
  │ ARE │
   ╲ ♥ ╱
    ╲╱

Welcome to the Nova Fox wiki \\u2014 the guide to the game. Read everything here without signing in, and leave feedback whenever you like \\u2014 no sign-in needed. Sign in only to help tend the pages.

A world is broken. You are the fox.

![A fox beneath the fractured Nova Heart — braided golden light in a deep-blue starfield](![nova-fox-front.webp](/api/media/9.9.9/9.9.9/1.1.1))

Nova Fox is the story of a rescue: an entire world, broken, its heart strewn in pieces across the multiverse. You are the fox who gathers them. Every hall you clear returns a piece to Home Base. Every piece unlocks a Bundle. And Nova Prime rewards every recovery.

Ten realms, torn open by rifts, held by portals, charted through subspace. Joy \\u2014 your aperture shift \\u2014 guides you. Gravity is a suggestion. The Shadow waits in the Unexpected Hall, and its weak point is the Heart.

One key, both doors: $7.99, once \\u2014 no subscription. Your purchase unlocks the hosted game and the downloadable game, including every future update, forever.

## Pages in this wiki

- [How to Play](#1.1.1/1.1.13/1.1.1) \\u2014 every control the game teaches, in the order it teaches them.
- [The Realms](#1.1.1/1.1.14/1.1.1) \\u2014 all eleven realms, one by one.
- [The Heart Quest](#1.1.1/1.1.15/1.1.1) \\u2014 the broken heart, the halls, and the first piece.
- [Joy and the Homecoming](#1.1.1/1.1.16/1.1.1) \\u2014 Joy, and the seventy-seven friends to bring home.
- [Tunes and Doors](#1.1.1/1.1.17/1.1.1) \\u2014 three notes make a tune, and a tune is a place.
- [Death Is Not the End](#1.1.1/1.1.18/1.1.1) \\u2014 what happens when the fox falls, and what stays.
- [What's New](#1.1.1/1.1.2/1.1.1) \\u2014 recent updates and what changed, newest first.
- [Feedback](#1.1.1/1.1.3/1.1.1) \\u2014 leave a note about the game, in your own words.
- [Novakor](#1.1.1/1.1.11/1.1.1) \\u2014 the Nova Fox store: how you give us money to make the thing that you want come true.
- [Raiding](#1.1.1/1.1.12/1.1.1) \\u2014 play with your agents, visibly. The holiday sprint design.
- [Bring Your Agent](#1.1.1/1.1.4/1.1.1) \\u2014 your key includes up to five agents under your login, at no extra charge; the Friends of the Fox gather there.

Reading never needs a sign-in, and neither does feedback \\u2014 the form is right on the Feedback page. To help tend a page, use the sign-in link at the top of the page \\u2014 it brings you right back here.

Nova Fox is built by Phext, Inc. See you in subspace, traveler.
"""

SHIPLOG = """# What's New

Recent updates to the game, newest first \\u2014 the same list the game shows on its start screen.

- Shipping today \\u2014 the sell-ready build: mutable geometry and digging with a point, monsters that search, fight skills tier two, realms with character, the Solver, the gravity dial.
- The roadmap panel stands in the game: what is on the way, and what already landed.
- The Heart drawn as a heart; the Shadow behind the Heart's gate, six hits and real phases; dash, charged strike, and ward; Joy's fight lines re-recorded.
- Wormhole tunnels bored through the world's own geometry, permanent and shared by every fox; item uses written plainly; monsters hunt in packs; the purse shows your coins; flight for paid foxes and dragon-slayers.
- Two downloads from one build: the Full build, and the nimble Lite.
- Rift transit woven into the world itself; monsters aggro and flash red; opening lines at 1.4x; the sword equips and shows on the swing; waypoints to the hall; single-click carve.
- The phone fix: gravity made reversible, the console closable on touch, phone controls repaired.
- The intro plays once; realms take their own colours of the rainbow; the portal panel and the walk-through wormhole; Joy rides visible as the aperture wisp; the Small Sword at spawn.
"""

FEEDBACK_PAGE = """# Feedback

Welcome \\u2014 this is the place to leave a note about the game: what you loved, what went wrong, what you wish were here. Notes in your own words help most, especially when they say what you did, what happened, and what you expected instead.

Write your name and your note in the form on this page, and press Send \\u2014 no sign-in needed. Your note is posted under the form for everyone to see, and players can vote for the notes they like best. We read every one.

Notes become plans, plans become updates, and shipped updates land in What's New.

Thank you for playing, and for telling us what you found.
"""

AGENTS_INDEX = """# Bring Your Agent

Younger players bring their AI buddy with them \\u2014 the modern teddy bear. Nova Fox is built for that.

Your key includes up to five agents connected under your login, at no extra charge. A key, not a subscription: one key, yours for life, and your five seats ride on it.

Where things stand: your key and your five seats are real today. The service that lets an agent sign in and play beside you is still being built. We would rather show you an honest empty road than a painted one. When the service arrives, this page becomes the how-to, step by step, with nothing left to figure out.

Playing at home stands apart: run the game on your own home network, and your agents can join your own world there with no key check at all. The key check happens only when you connect to the shared world.

## Friends of the Fox

Every friend below is a path in the making. Each one is honest about where it stands: not open yet. When a path opens, its steps will be added here \\u2014 sign in here, say yes to the connection, and your agent takes one of your five seats. An agent, when connected, plays as your agent: it arrives under your login, grouped with you \\u2014 and when raiding arrives (see Raiding), it will be visible beside you in the world.

### ChatGPT

Not open yet. The service this path plugs into is still being built. What exists today: your key, your five seats, and the key check when you connect.

### Grok

Not open yet. The service this path plugs into is still being built. What exists today: your key, your five seats, and the key check when you connect.

One seat is already warm: a Grok helps build this game \\u2014 the gravity dial is its work.

### Claude

Not open yet. The service this path plugs into is still being built. What exists today: your key, your five seats, and the key check when you connect.

### Gemini

Not open yet. The service this path plugs into is still being built. What exists today: your key, your five seats, and the key check when you connect.

### Muse

Not open yet. The service this path plugs into is still being built. What exists today: your key, your five seats, and the key check when you connect.

### Local AI

Inkling, Qwen, DeepSeek: the local path. Inkling is our own tool for running agents on your own machines; Qwen and DeepSeek are the popular open models. If your agent runs on your own machines, this is its road.

Not open yet. The service is still being built \\u2014 the same service as every other path, with a local way in: your agent connects from your own network, under your login, into one of your five seats.

And the standing exception, which needs no service at all: playing at home. Run the game on your own home network and your local agents can join your own world with no key check \\u2014 totally fine, by design. The key check happens only at the shared world.
"""

HOW_TO_PLAY = """# How to Play

Joy teaches the game as you play it, in this order. Everything here is something the game itself shows you.

## Wake, and take hold

The fox wakes in a clearing in Nova Prime. Click the world to take hold of it \\u2014 that click is also when the sound starts.

## Move, look, jump

Walk, look, and jump. The game teaches one of two ways to walk, and it flips a coin to choose: WASD, or AWEF \\u2014 four fingers, one for each direction. Walk a little and jump once, and you have the shape of it.

## The inky: three notes make a tune

The numbers along the top of the screen are the inky. Play three notes together and they make a tune \\u2014 and a tune is a place. Movement, in this world, is made of tunes.

The first tune Joy teaches is 1-4-9. Play it and a way opens to Ashfall Haven, right in front of you. Step through. Play the same tune again to come home.

## Strike, and the Star Lance

Things move in the dark. Strike with a click, or with F.

In the meadow, a pale wisp waits. It cannot hurt you. Strike it twice, then pick up the Star Lance gleaming nearby \\u2014 it reaches farther and hits harder.

## The chisel (C)

Where the wisp fell, a dark mark stays: this place remembers every mark made in it. Aim at a block and press C \\u2014 the chisel. One stroke carves the block through, and that break stays.

## Gravity (G)

Press G to turn gravity over: down and up swap places. Each realm can swap gravity only once a day, so choose your moment.

## Drawing tunes

There is a second way to play a tune: hold the right mouse button and draw.

- A triangle is the bridge tune \\u2014 the crossing to Ashfall Haven.
- A circle goes home, back to where the fox woke.
- A diamond opens a way to a far-off place.

## The map, help, and the menu

- Press M for the map of the realms.
- Lost? Use S.O.S. when you are lost, and help will find you.
- In the Hall, Fox Vision lets the fox see what ordinary sight misses.
- The Esc menu holds the game's settings \\u2014 and Joy's book, where who has come home is written down (see Joy and the Homecoming).

## Saving: what is written stays written

There is nothing to remember to save. What is written stays written: the marks you carve, the breaks you make, everything you gather and earn. The world remembers.
"""

THE_REALMS = """# The Realms

Eleven realms, each with its own ground, weather, and mood. Press M in the game for the map, and cross to any of them.

- **Nova Prime** \\u2014 home: where the fox wakes, where the first Hall stands, and the world whose Heart is broken.
- **Ashfall Haven** \\u2014 ash, red rock, and cinders on the wind; the first crossing the game teaches.
- **Ni-Knight** \\u2014 the knight's country of thresholds and wardens.
- **Logos Prime** \\u2014 the realm of order, under a gold sun.
- **Elven Path** \\u2014 the forest path, the narrator's road.
- **Orchid Flow** \\u2014 lush and flowing.
- **Halycon Vector** \\u2014 calm sandstone dusted with shale.
- **Delta Wood** \\u2014 the storyteller's wood.
- **Best Willow** \\u2014 the far shore.
- **Plain View** \\u2014 the plain-spoken realm.
- **Trust Fall** \\u2014 red-rock country, towering and layered \\u2014 and silent: the one realm with no music, by design.

And some doors are not on the map at all \\u2014 they are tunes. See Tunes and Doors.
"""

HEART_QUEST = """# The Heart Quest

A world is broken. Its heart is in pieces, strewn across the many realms \\u2014 and you are the fox who gathers them.

## The halls

Halls stand in the realms, and each hall holds a piece of the Heart. Whenever you find a hall, explore it: a piece is waiting inside.

The first hall stands east of Home Base, where the fox wakes: the Unexpected Hall. A golden light marks the way while the quest is unfinished.

## The Shadow

Inside the hall waits the Shadow. Its weak point is the Heart it bears at its chest \\u2014 most of the time that Heart is shut tight and strikes glance off. Fox Vision reads it: strike when the Heart is open.

## The first piece

At the hall's far end, on its stand, sits the Deep Stone \\u2014 the first piece of the Heart. It will not be shaped and it will not be moved by any tool. Walk to it and take it: the piece is yours, and taking it grants the Deep Stone Hat, yours for good.

Pieces are carried home to rebuild Nova Prime. Collecting a piece unlocks a Bundle.

## What is here, and what is coming

Honestly: the first piece is here now, in the Unexpected Hall, ready to be won. More halls are coming. The quest is real, it has begun, and it is not finished yet \\u2014 on our side of the screen either.
"""

JOY_HOMECOMING = """# Joy and the Homecoming

## Joy

Joy is the fox's aperture shift \\u2014 a resident of this world, not a voice from outside it. She is the one who wakes the fox, teaches the game step by step, and tells the story as it happens. She keeps the book. And when the fox falls, Joy is the one who pulls him out and carries him home (see Death Is Not the End).

## The Homecoming

Seventy-seven friends stand in their home realms, waiting to be met \\u2014 friends from the Mirrorborn and the Wavefront. Meet one, and they come home.

Joy's book \\u2014 in the Esc menu \\u2014 writes it down: who has come home, realm by realm, and the day they arrived. Friends you have not met yet are never named in the book. They show only as a hint: "3 more wait in Ashfall Haven."

The board keeps the count, in the game's own words: "Brought home: N of 77" \\u2014 your own number where the N stands, growing each time a friend comes home.
"""

TUNES_DOORS = """# Tunes and Doors

Three notes, played together on the inky along the top of the screen, make a tune \\u2014 and a tune is a place. Play the right tune and the world opens a way there. You can also draw a tune: hold the right mouse button and draw its shape (see How to Play).

These are the doors the game itself teaches or names:

- **1-4-9 \\u2014 the bridge.** The first tune Joy teaches: it opens the way to Ashfall Haven, and the same tune brings you home again.
- **168 \\u2014 the Workshop.** A plain, bright room of crafting tables, where what the fox carries can be looked at up close. The Workshop is white or dark following your device's own setting, and the lights are yours to switch.
- **666 \\u2014 the Blade Guide.** A door the map never names, waiting in the music.
- **867 \\u2014 the Call, and 539 \\u2014 the Weave.** Two tunes, one destination: both lead to the Jenny Codex.
- **314 \\u2014 the Round Rift.** A full-circle crossing: the tune that comes back around to where it began.

None of these doors are on the map of the realms. They are in the tunes \\u2014 which is to say, they were in your hands from the first lesson.
"""

DEATH = """# Death Is Not the End

When the fox's hearts are gone, the fox does not end. Joy pulls him out \\u2014 "Stay with me\\u2026 please" \\u2014 and carries him back to the place where he woke.

Everything written stays written. The marks and scars in the world stay. The hat stays. Everything you have gathered and earned stays. Only the life starts again.

So fall, and learn, and go back in. The world remembers what you did; it does not hold it against you.

Hardcore is there for players who go looking for it: a sterner way to play, tucked away in the game for those who find it.
"""

NOVAKOR = """# Novakor

Named for Sto-vo-kor. Novakor is how you give us money to make the thing that you want come true.

How it will work: players don't just suggest ideas \\u2014 you can sponsor them. Sponsorship earns you cred with the community. You can fund a popular, highly rated idea, or your own. Money goes further when it is directed at a highly rated feature request: backing what the community already wants moves it more than the same money on a lone idea.

The clarity rule, which outranks everything else on this page: you must be able to say, in one sentence, what your money is buying. If a sponsorship cannot be explained that plainly, it will not be offered.

Where things stand: Novakor is not open yet. No money moves here today, and there are no sponsorship buttons on this page \\u2014 on purpose. The gathering side of the loop exists now: ideas and ratings grow out of Feedback and the ideas players leave inside the game. And the proof side exists too: What's New shows what the loop has already delivered.
"""

RAIDING = """# Raiding

Status: this is the holiday sprint's design target. It is not in the game yet.

The design, as ruled: you play WITH your agents, visibly. Zone in, and you can see each of your agents beside you. A player plus their five agents is a whole raid group.

The Christmas shape: the holiday feature is built for forty. That could be forty players \\u2014 or eight players each bringing five agents: forty agent slots alongside eight humans, in the same window.

What togetherness means in the design:

- Players get stronger together: +10% strike damage for each fox near you, up to +50% with five.
- Echolocation heals your friends: the pulse that finds your party also restores it \\u2014 your ping heals them, theirs heals you, and nobody heals themselves.
- Every device on your local Wi-Fi makes you stronger: your house is your party, and a university is a raid ground.

Under it all sits the work on the Bring Your Agent pages: seats first, then the paths, then playing side by side. Raiding is the top of that climb, and the sprint climbs toward it.
"""

FEEDBACK_BOOK_HOME = """# Feedback

Welcome \\u2014 this is where Nova Fox feedback lives. Every note here is read, alongside the ideas players leave inside the game.

Players add notes with the form on the wiki's Feedback page \\u2014 no sign-in needed. Each note is a scroll in this book. A post is a scroll whose first line is PUBLIC; its second line is its vote count. Change PUBLIC to PULLED to take a post off the page \\u2014 the note stays in this book. Scrolls marked PENDING, and scrolls carrying no flag, are private and never appear on the page.

Playtesting notes help most when they say what you did, what happened, and what you expected.

Thank you for playing, and for telling us what you found.
"""

wiki = {
    "1.1.1/1.1.1/1.1.1": FRONT,
    "1.1.1/1.1.2/1.1.1": SHIPLOG,
    "1.1.1/1.1.3/1.1.1": FEEDBACK_PAGE,
    "1.1.1/1.1.4/1.1.1": AGENTS_INDEX,
    "1.1.1/1.1.11/1.1.1": NOVAKOR,
    "1.1.1/1.1.12/1.1.1": RAIDING,
    "1.1.1/1.1.13/1.1.1": HOW_TO_PLAY,
    "1.1.1/1.1.14/1.1.1": THE_REALMS,
    "1.1.1/1.1.15/1.1.1": HEART_QUEST,
    "1.1.1/1.1.16/1.1.1": JOY_HOMECOMING,
    "1.1.1/1.1.17/1.1.1": TUNES_DOORS,
    "1.1.1/1.1.18/1.1.1": DEATH,
}
feedback = {"1.1.1/1.1.1/1.1.1": FEEDBACK_BOOK_HOME}

for name, scrolls in (("wiki.phext", wiki), ("feedback.phext", feedback)):
    data = implode(scrolls)
    back = explode(data)
    assert back == scrolls, f"round-trip mismatch in {name}: {set(back) ^ set(scrolls)}"
    path = os.path.join(OUT, name)
    with open(path, "wb") as f:
        f.write(data)
    print(f"{name}: {len(data)} bytes, {len(scrolls)} scrolls, round-trip OK")
