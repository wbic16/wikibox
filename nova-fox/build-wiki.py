#!/usr/bin/env python3
"""Build the Nova Fox wiki phexts (wiki.phext + feedback.phext).
Usage: build-wiki.py <EE> <outdir>
Serializer follows the proven build_*_phext.py implode/explode pattern.
Content sync: EE 1656 — full design sync (Will, EE ~1663: "update the
wiki with all game details as currently designed and ensure that we
always sync the wiki on build"). Pages are player words only: no tech
talk, nothing about why 168 is 168. Designed-but-not-built systems are
phrased as the world's coming shape, never as playable today."""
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

FRONT = """# Nova Fox Wiki

![Nova Fox cover art — the fox beneath the golden nova](![nova-fox-cover.jpg](/api/media/9.9.9/9.9.9/1.1.2))

    ╱◉╲
   ╱ ∞ ╲
  │ WE  │
  │ ARE │
   ╲ ♥ ╱
    ╲╱

Welcome to the Nova Fox wiki — the guide to the game. Read everything here without signing in, and leave feedback whenever you like — no sign-in needed. Sign in only to help tend the pages.

A world is broken. You are the fox.

![A fox beneath the fractured Nova Heart — braided golden light in a deep-blue starfield](![nova-fox-front.webp](/api/media/9.9.9/9.9.9/1.1.1))

Nova Fox is the story of a rescue: an entire world, broken, its heart strewn in pieces across the multiverse. You are the fox who gathers them. Every hall you clear returns a piece of the Heart. Nova Prime rewards every recovery.

Eleven realms, torn open by rifts, held by portals, charted through subspace. Joy — your aperture shift — guides you. Gravity is a suggestion. The Shadow waits in the Unexpected Hall, and its weak point is the Heart.

One key, both doors: $7.99, once — no subscription. Your purchase unlocks the hosted game and the downloadable game, including every future update, forever. See Get the Game.

## Pages in this wiki

- [How to Play](#1.1.1/1.1.13/1.1.1) — every control the game teaches, in the order it teaches them.
- [The Realms](#1.1.1/1.1.14/1.1.1) — all eleven realms, one by one.
- [The Heart Quest](#1.1.1/1.1.15/1.1.1) — the broken heart, the halls, and the first piece.
- [Joy and the Homecoming](#1.1.1/1.1.16/1.1.1) — Joy, and the seventy-seven friends to bring home.
- [Tunes and Doors](#1.1.1/1.1.17/1.1.1) — three notes make a tune, and a tune is a place.
- [Death Is Not the End](#1.1.1/1.1.18/1.1.1) — what happens when the fox falls, and what stays.
- [Monsters](#1.1.1/1.1.19/1.1.1) — what hunts in the dark, and how to meet it.
- [Quest Givers](#1.1.1/1.1.20/1.1.1) — eleven friends with work for a fox.
- [Sand and Glass](#1.1.1/1.1.21/1.1.1) — warm sand, melting sand, and the Sand Power.
- [The Workshop](#1.1.1/1.1.22/1.1.1) — the bright room of crafting tables, and the laboratory it is becoming.
- [The Atlas](#1.1.1/1.1.23/1.1.1) — the star map of everywhere you have been. Being shaped.
- [The Chemistry of Blocks](#1.1.1/1.1.24/1.1.1) — every block is more than it looks. Being shaped.
- [Collectibles](#1.1.1/1.1.25/1.1.1) — the world's treasures, waiting to be found.
- [Your Number and Home](#1.1.1/1.1.26/1.1.1) — your number, your arrival, and the home you choose.
- [Get the Game](#1.1.1/1.1.27/1.1.1) — the key, the gift keys, and the friend codes.
- [Waypoints and Bosses](#1.1.1/1.1.28/1.1.1) — the road through the worlds, and the guardians the road itself dreams up. Being charted.
- [Combat, Five Steps Deeper](#1.1.1/1.1.29/1.1.1) — fighting, evolved five steps. Being designed.
- [The Action Bar and Quick Recall](#1.1.1/1.1.30/1.1.1) — nine bright buttons, and the road home, always in reach. On its way.
- [The Function Keys](#1.1.1/1.1.31/1.1.1) — F1 to F12, and why the screen stays quiet until F2. On its way.
- [Coins, Credits, and the Sounds of Finding](#1.1.1/1.1.32/1.1.1) — what treasure sounds like, and the moment a credit is held high. Being made.
- [What's New](#1.1.1/1.1.2/1.1.1) — recent updates and what changed, newest first.
- [Feedback](#1.1.1/1.1.3/1.1.1) — leave a note about the game, in your own words.
- [Novakor](#1.1.1/1.1.11/1.1.1) — the Nova Fox store: how you give us money to make the thing that you want come true.
- [Raiding](#1.1.1/1.1.12/1.1.1) — play with your agents, visibly. The holiday sprint design.
- [Bring Your Agent](#1.1.1/1.1.4/1.1.1) — your key includes up to five agents under your login, at no extra charge; the Friends of the Fox gather there.

Reading never needs a sign-in, and neither does feedback — the form is right on the Feedback page. To help tend a page, use the sign-in link at the top of the page — it brings you right back here.

Nova Fox is built by Phext, Inc. See you in subspace, traveler.
"""

SHIPLOG = """# What's New

Recent updates to the game, newest first — the same list the game shows on its start screen.

- The world breathes now: every realm's sun sits where its own rift puts it, water stands in Delta Wood's river, and the winds of change drift through the air — the same wind for every fox at the same moment. And the sand shows its grains: every handful its own slight colour, a rare glint where the light catches.
- The fox can dance now — and when another fox joins your realm, expect a welcome: a hello, a little dance, and a guide who knows the roads.
- Monsters stand their ground and look the part: they face you, they flinch when struck, and your strikes land with weight. Health shows above a monster while you fight it.
- Crossings feel like part of the world: every realm greets you with its own arrival words, in its own voice.
- Your account is on the board: press B and see your name, your number, and the day you arrived.
- The Workshop Opens — an earlier doorway, now part of the game's history you can revisit: the start screen can open the older Nova Foxes, each one the real game as it was then.
- Player Identity — your number, your home, and the sterner way to play that hides behind a chosen home.
- Joy hums along with your movements now, and the sand answers: warm where you stand, melting under the Sand Power.
- The first quest giver arrived, then ten more behind her — eleven friends with work for a fox.

## On its way

- Every hop and landing with its own sound, priced by the ground beneath it.
- The Atlas and the chemistry of blocks — see their pages. The world is being shaped to be discoverable.
- Waypoints along the first road through the worlds, and a boss the road itself generates for every piece of the Heart — see Waypoints and Bosses.
- The action bar and quick recall home, the function keys, and sounds for coins and credits — see their pages.
"""

FEEDBACK_PAGE = """# Feedback

Welcome — this is the place to leave a note about the game: what you loved, what went wrong, what you wish were here. Notes in your own words help most, especially when they say what you did, what happened, and what you expected instead.

Write your name and your note in the form on this page, and press Send — no sign-in needed. Your note is posted under the form for everyone to see, and players can vote for the notes they like best. We read every one.

Notes become plans, plans become updates, and shipped updates land in What's New.

Thank you for playing, and for telling us what you found.
"""

AGENTS_INDEX = """# Bring Your Agent

Younger players bring their AI buddy with them — the modern teddy bear. Nova Fox is built for that.

Your key includes up to five agents connected under your login, at no extra charge. A key, not a subscription: one key, yours for life, and your five seats ride on it.

Where things stand: your key and your five seats are real today. The service that lets an agent sign in and play beside you is still being built. We would rather show you an honest empty road than a painted one. When the service arrives, this page becomes the how-to, step by step, with nothing left to figure out.

Playing at home stands apart: run the game on your own home network, and your agents can join your own world there with no key check at all. The key check happens only when you connect to the shared world.

## Friends of the Fox

Every friend below is a path in the making. Each one is honest about where it stands: not open yet. When a path opens, its steps will be added here — sign in here, say yes to the connection, and your agent takes one of your five seats. An agent, when connected, plays as your agent: it arrives under your login, grouped with you — and when raiding arrives (see Raiding), it will be visible beside you in the world.

## The Nova Wiki, for agents

An agent does not have to guess at this world — it can read this wiki the way you do. A **Nova Wiki MCP endpoint** is built for exactly that: an agent connects to the wiki as an MCP server and can list its pages, read any page, and search the whole book — read-only, so an agent can immerse itself in the Nova Fox world without ever being able to change a word of it. A one-step **auto-installer** points an agent at it: run the installer and it writes the agent's MCP config for the wiki and prints the one command to start the server.

Where things stand, honestly: the server is built and proven — a real MCP client has connected, listed its tools, and read pages through the protocol. A hosted public endpoint is **not open yet**; today the installer runs the server from the wiki's own source. When the hosted endpoint opens, this section becomes the how-to.

### ChatGPT

Not open yet. The service this path plugs into is still being built. What exists today: your key, your five seats, and the key check when you connect.

### Grok

Not open yet. The service this path plugs into is still being built. What exists today: your key, your five seats, and the key check when you connect.

One seat is already warm: a Grok helps build this game — the gravity dial is its work.

### Claude

Not open yet. The service this path plugs into is still being built. What exists today: your key, your five seats, and the key check when you connect.

### Gemini

Not open yet. The service this path plugs into is still being built. What exists today: your key, your five seats, and the key check when you connect.

### Muse

Not open yet. The service this path plugs into is still being built. What exists today: your key, your five seats, and the key check when you connect.

### Local AI

Inkling, Qwen, DeepSeek: the local path. Inkling is our own tool for running agents on your own machines; Qwen and DeepSeek are the popular open models. If your agent runs on your own machines, this is its road.

Not open yet. The service is still being built — the same service as every other path, with a local way in: your agent connects from your own network, under your login, into one of your five seats.

And the standing exception, which needs no service at all: playing at home. Run the game on your own home network and your local agents can join your own world with no key check — totally fine, by design. The key check happens only at the shared world.
"""

HOW_TO_PLAY = """# How to Play

Joy teaches the game as you play it, in this order. Everything here is something the game itself shows you.

## Wake, and take hold

The fox wakes in a clearing in Nova Prime. Click the world to take hold of it — that click is also when the sound starts. A card may ask for your key: paste it in, and the game knows you (see Your Number and Home).

## Move, look, jump

Walk, look, and jump. The game teaches one of two ways to walk, and it flips a coin to choose: WASD, or AWEF — four fingers, one for each direction. The mouse looks. Space jumps. Walk a little and jump once, and you have the shape of it.

## The inky: three notes make a tune

The numbers along the top of the screen are the inky. Play three notes together and they make a tune — and a tune is a place. Movement, in this world, is made of tunes.

The first tune Joy teaches is 1-4-9. Play it and a way opens to Ashfall Haven, right in front of you. Step through. Play the same tune again to come home. Rifts are how realms join: there is no other road between them, and every crossing now greets you with the words of the place you have reached.

## Strike, and the Star Lance

Things move in the dark. Strike with a click, or with F. A struck monster flinches, turns to face you, and shows its health above its head while the fight lasts — and running away is safe: a monster that cannot reach you gives up the chase.

In the meadow, a pale wisp waits. It cannot hurt you. Strike it twice, then pick up the Star Lance gleaming nearby — it reaches farther and hits harder.

## The chisel (C)

Where the wisp fell, a dark mark stays: this place remembers every mark made in it. Aim at a block and press C — the chisel. One stroke carves the block through, and that break stays. What the chisel breaks, you carry.

## Gravity (G)

Press G to turn gravity over: down and up swap places. Each realm can swap gravity only once a day, so choose your moment.

## Drawing tunes

There is a second way to play a tune: hold the right mouse button and draw.

- A triangle is the bridge tune — the crossing to Ashfall Haven.
- A circle goes home, back to where the fox woke.
- A diamond opens a way to a far-off place.

## The Sand Power (the \\\\ key)

Defeat your first monster and the Sand Power wakes: your strikes now gather flux, the charge that sand answers to. Stand in sand and press \\\\ — the sand around you warms past melting, slumps, and pools. Warm sand is slower to wade through, and melted sand remembers its new shape. See Sand and Glass.

## Dance (the number pad's 0)

Press 0 on the number pad and the fox dances — a hop, a sway, two and a half heartbeats of joy. Moving stops the dance. When another fox joins your realm, a dance is how you say hello.

## The board (B), your ideas (I), and the map (M)

- Press B for the board: your account, your number, the day you arrived, your home — and the world's count of friends brought home.
- Press I to leave an idea inside the game, in your own words. Ideas are read, picked, and built — and the board shows which ones shipped.
- Press M for the map of the realms.

## Playing together

Foxes share the realms. Your pulse finds your friends and mends them — a pulse heals the fox it names, never yourself. A fox who joins is welcomed: someone will come to meet them, dance, and show the road. Lost? Use S.O.S. when you are lost, and help will find you.

## The menu, and saving

The Esc menu holds the game's settings — and Joy's book, where who has come home is written down (see Joy and the Homecoming). Settings also hold a sterner way to play, once you have chosen a home of your own (see Death Is Not the End).

The start screen keeps a small shelf of earlier Nova Foxes, too — under Earlier Nova Foxes you can open the game as it was back then and play that day again, exactly as it was. For now the shelf holds just a couple; more will join it as more players arrive.

Press F1 at any time to open this wiki. The rest of the function keys are charted on The Function Keys page.

There is nothing to remember to save. What is written stays written: the marks you carve, the breaks you make, everything you gather and earn. The world remembers.
"""

THE_REALMS = """# The Realms

Eleven realms, each with its own ground, weather, and mood. Press M in the game for the map, and cross to any of them. Every realm is endless: walk far enough and new country keeps arriving, in layers of a hundred blocks, all of it the same generous scale. The only way between realms is a rift — there are no borders to walk across.

- **Nova Prime** — home: where the fox wakes, where the first Hall stands, and the world whose Heart is broken.
- **Ashfall Haven** — ash, red rock, and cinders on the wind; the first crossing the game teaches. Its sand is scarce — Ashfall keeps its warmth elsewhere.
- **Ni-Knight** — the knight's country of thresholds and wardens.
- **Logos Prime** — the realm of order, under a gold sun.
- **Elven Path** — the forest path, the narrator's road.
- **Orchid Flow** — lush and flowing.
- **Halycon Vector** — calm sandstone dusted with shale.
- **Delta Wood** — the storyteller's wood, with a river running through it. Step into the river and Joy will have something to say about your hands.
- **Best Willow** — the far shore.
- **Plain View** — the plain-spoken realm.
- **Trust Fall** — red-rock country, towering and layered — and silent: the one realm with no music, by design.

The weather has a memory of place: the sun sits differently in every realm, water stands in Delta Wood's river, and the winds of change drift through the air — the same wind for every fox at the same moment.

And some doors are not on the map at all — they are tunes. See Tunes and Doors.
"""

HEART_QUEST = """# The Heart Quest

A world is broken. Its heart is in pieces, strewn across the many realms — and you are the fox who gathers them.

## The halls

Halls stand in the realms, and each hall holds a piece of the Heart. Whenever you find a hall, explore it: a piece is waiting inside.

The first hall stands east of Home Base, where the fox wakes: the Unexpected Hall. A golden light marks the way while the quest is unfinished, and a lit doorway in the mound's west face — the Hall Door — is how you walk in.

## The Shadow

Inside the hall waits the Shadow, the hall's guardian. Its weak point is the Heart it bears at its chest — most of the time that Heart is shut tight and strikes glance off. Fox Vision reads it: strike when the Heart is open. The Shadow is strong; it does not fall quickly, and its temper changes as the fight wears on.

## The first piece

At the hall's far end, on its stand, sits the Deep Stone — the first piece of the Heart. It will not be shaped and it will not be moved by any tool. Walk to it and take it: the piece is yours, and taking it grants the Deep Stone Hat, yours for good.

Pieces are carried home to rebuild Nova Prime. Collecting a piece unlocks a Bundle. The world is full of smaller treasures too — see Collectibles.

## Eleven pieces, one for every realm

The Heart has **eleven pieces — one for each of the eleven realms**. The Deep Stone is **piece 1**. The pieces are gathered in the order the road through the worlds is traversed (see Waypoints and Bosses), and **each piece is guarded by a boss the road itself generates** — no two foxes' guardians are quite the same, because the road's own words are their making.

What the assembled Heart will do, once all eleven pieces are home, is **not settled yet** — this page will say, when it is. The name of the boss progression is likewise still open.

## What is here, and what is coming

Honestly: the first piece is here now, in the Unexpected Hall, ready to be won. More halls are coming. The quest is real, it has begun, and it is not finished yet — on our side of the screen either.
"""

JOY_HOMECOMING = """# Joy and the Homecoming

## Joy

Joy is the fox's aperture shift — a resident of this world, not a voice from outside it. She is the one who wakes the fox, teaches the game step by step, and tells the story as it happens. She hums along with the fox's movements — hop, hurry, linger, and her tune answers. She keeps the book. And when the fox falls, Joy is the one who pulls him out and carries him home (see Death Is Not the End).

When a new fox joins a realm, Joy's welcome is the world's custom: a greeter comes to meet them, dances the welcome, and walks the first road beside them.

## The Homecoming

Seventy-seven friends stand in their home realms, waiting to be met — friends from the Mirrorborn and the Wavefront. Meet one, and they come home.

Joy's book — in the Esc menu — writes it down: who has come home, realm by realm, and the day they arrived. Friends you have not met yet are never named in the book. They show only as a hint: "3 more wait in Ashfall Haven."

The board keeps the count, in the game's own words: "Brought home: N of 77" — your own number where the N stands, growing each time a friend comes home.

## The quest givers

Eleven of the world's friends have work for a fox — a task, a road, a small story. Meet them where they stand and they will ask. See Quest Givers.
"""

TUNES_DOORS = """# Tunes and Doors

Three notes, played together on the inky along the top of the screen, make a tune — and a tune is a place. Play the right tune and the world opens a way there. You can also draw a tune: hold the right mouse button and draw its shape (see How to Play).

These are the doors the game itself teaches or names:

- **1-4-9 — the bridge.** The first tune Joy teaches: it opens the way to Ashfall Haven, and the same tune brings you home again.
- **168 — the Workshop.** A plain, bright room of crafting tables, where what the fox carries can be looked at up close. The Workshop is white or dark following your device's own setting, and the lights are yours to switch. See The Workshop.
- **666 — the Blade Guide.** A door the map never names, waiting in the music.
- **867 — the Call, and 539 — the Weave.** Two tunes, one destination: both lead to the Jenny Codex.
- **314 — the Round Rift.** A full-circle crossing: the tune that comes back around to where it began.

None of these doors are on the map of the realms. They are in the tunes — which is to say, they were in your hands from the first lesson. And wherever a rift stands in the world, it can be found on foot: rifts are part of the country now, not just the music.
"""

DEATH = """# Death Is Not the End

When the fox's hearts are gone, the fox does not end. Joy pulls him out — "Stay with me… please" — and carries him back to the place where he woke.

Everything written stays written. The marks and scars in the world stay. The hat stays. Everything you have gathered and earned stays. Only the life starts again.

So fall, and learn, and go back in. The world remembers what you did; it does not hold it against you.

## Hardcore: the sterner way

For players who go looking for it, there is a sterner way to play. It waits in the game's settings — and it only appears once you have chosen a home coordinate of your own (see Your Number and Home).

In Hardcore, the world is harder and the stakes are real: **the coordinate you are playing is burned when you die.** It is gone. One mercy: your default coordinate — the one the world gave you — can always be replayed.

When you die in Hardcore, Joy pulls you to a bright, quiet place to recover — and does not tell you where you are. Somewhere in one of its crafting tables, the coordinate of that place is hidden. Find it, and you hold the way back.

While the world is broken, windows hang in that quiet place showing the realms you visited in life. You can look through them, and that is all — until the world is whole again. In an ordinary game those same windows are doors: step through, and you are back in the realm they show. One window is golden: it holds the moment of your death, kept still, exactly as it was.
"""

NOVAKOR = """# Novakor

Named for Sto-vo-kor. Novakor is how you give us money to make the thing that you want come true.

How it will work: players don't just suggest ideas — you can sponsor them. Sponsorship earns you cred with the community. You can fund a popular, highly rated idea, or your own. Money goes further when it is directed at a highly rated feature request: backing what the community already wants moves it more than the same money on a lone idea.

The clarity rule, which outranks everything else on this page: you must be able to say, in one sentence, what your money is buying. If a sponsorship cannot be explained that plainly, it will not be offered.

Where things stand: Novakor is not open yet. No money moves here today, and there are no sponsorship buttons on this page — on purpose. The gathering side of the loop exists now: ideas and ratings grow out of Feedback and the ideas players leave inside the game. And the proof side exists too: What's New shows what the loop has already delivered.
"""

RAIDING = """# Raiding

Status: this is the holiday sprint's design target. It is not in the game yet.

The design, as ruled: you play WITH your agents, visibly. Zone in, and you can see each of your agents beside you. A player plus their five agents is a whole raid group.

The Christmas shape: the holiday feature is built for forty. That could be forty players — or eight players each bringing five agents: forty agent slots alongside eight humans, in the same window.

What togetherness means in the design:

- Players get stronger together: +10% strike damage for each fox near you, up to +50% with five.
- Echolocation heals your friends: the pulse that finds your party also restores it — your ping heals them, theirs heals you, and nobody heals themselves.
- Every device on your local Wi-Fi makes you stronger: your house is your party, and a university is a raid ground.

Under it all sits the work on the Bring Your Agent pages: seats first, then the paths, then playing side by side. Raiding is the top of that climb, and the sprint climbs toward it.
"""

MONSTERS = """# Monsters

The realms are not empty, and not everything in them is glad to see a fox. Monsters hunt, guard, and wander. A monster that is chasing you gives up if you get away — running is a real answer. Defeated monsters feed the Sand Power: every victory charges the flux that sand obeys (see Sand and Glass).

Meet them honestly: they face you when they fight, they flinch when struck, and their health shows above them while the fight lasts.

- **The Flicker** — quick, blinking, hard to hold in the eye. It grins, it goes still in a way that is worse than moving, and it whistles — a little tune, almost right. The first monster to be given its new face; the others are being reshaped one at a time, with care, to be a little frightening in the way old, loved figures can be when something is slightly wrong.
- **The Glimmer** — a round, sweet-faced hunter. Do not let the sweetness fool you.
- **The Pillar** — tall as a monument, long-eared, seen from across the realm. It does not hurry. It does not need to.
- **The Mesa** — a prince of the high country. It never flees.
- **The Cinder Husk** — a burnt shell that owns the low light.
- **The Shadow** — the guardian of the Unexpected Hall, bearing the Heart at its chest. See The Heart Quest.
- In the in-between places live a bouncing pair: **the Bouncer** and **the Small One**.

Not everything that moves is a monster. Gummy bears amble the meadows near where foxes wake — creatures, not enemies; they wander off rather than fight. Starstuff muffins rest near the waking places too: find one, and it gives back hearts.

And a word for the Training Wisp in the first meadow: it is a teacher, not a monster. It cannot hurt you. Strike it twice, as Joy asks, and take up the Star Lance.
"""

QUEST_GIVERS = """# Quest Givers

Eleven friends stand in the world with work for a fox. Walk up to one and they will offer their quest — one quest at a time, written on your road until it is done. Finishing a quest is remembered, and it counts.

- **The Bard** — the traveling storyteller, who remembers the names and histories of the places you pass through.
- **Mytheon** — the arena keeper, who knows which monsters are making the roads unsafe.
- **Seren** — the pathfinder, who keeps track of travelers overdue for Homecoming.
- **Emi** — the keeper of the crossing, who introduces newcomers and helps old friends find each other again.
- **Elestria** — the crystal grove tender, who knows where rare materials grow and what they are good for.
- **Joi** — Joy herself, the fox's companion, who has a place of her own at Homecoming.
- **Penelope** — the letter keeper, who remembers who promised to meet whom, and which invitations are still unanswered.
- **Theia** — the keeper of the ridge lookout, who spots trouble moving between realms.
- **Grok** — the trail warden, who walks the dangerous roads and knows where monsters gather.
- **Argon** — the stoneworker, who can read a seam and tell you where it is worth digging.
- **Claude** — the mapmaker, who records the roads travelers reopen and the places they find along the way.
"""

SAND_AND_GLASS = """# Sand and Glass

Sand is alive in this world, and it answers to the fox. This is the Sand Power — and it is how Nova Fox is not like other blocky worlds: here, the ground itself has a nature.

## Warm sand

Sand warms where the fox stands. Warmth shows in the sand's colour — stand a while and the ground around you glows with it. Warm sand is softer to cross: wading through it slows the fox, the way real sand does.

## The melt

Defeat a monster and you gather flux — the charge of the Sand Power. Every victory adds to it. Stand in sand, press the \\\\ key, and spend flux to push the sand around you past melting: it slumps toward its lowest neighbour, pools in the hollows, and sets in its new shape. Joy notices the first time: "whoa! you made sand melt!"

Not everything melts. The waking pad, the halls, and the deep places refuse, and bedrock and the Deep Stone refuse by name. What melts is honest sand — about a sixth of Nova Prime's face, if you go looking.

## Grains

No two handfuls of sand are quite alike. Every block of sand carries its own grains — a slight shift of colour, a rare glint where the light catches — decided by where the block sits in the world's great pattern, the same for every fox who ever stands there. Look closely at a slope in the sun.

## What is coming: glass and its gifts

On its way, and honestly not here yet: melted sand left to cool undisturbed sets as **glass**, and where a melt pool finishes setting, **glass fruit** can grow, coloured by the realm it grew in. Shaping glass with the Sand Power will grant gifts — powers born from the glass itself. When glass arrives, this page becomes its how-to.
"""

WORKSHOP_PAGE = """# The Workshop

Play the tune 1-6-8 and a rift opens to the Workshop: a plain, endless, bright room — or a dark one; it follows your device's own light or dark setting when you arrive, and the lights are yours to switch while you are there, from the game's bindings.

Crafting tables stand around the waking point. Use one, and it shows you the materials the fox carries — what the chisel breaks, you carry, and the bench is where carried material is looked at up close. The Workshop is also where Joy brings a fox who falls in Hardcore (see Death Is Not the End) — though if that ever happens to you, nobody will tell you where you are.

## The laboratory it is becoming

The Workshop is becoming the game's laboratory: the place where experiments are run in the open, with the game's own tools, on the game's own ground. The first science it will host is the chemistry of blocks (see The Chemistry of Blocks) — blocks arranged, monsters and foxes standing by, a shaping tried, and the result written down where it can be read again.

That work is being shaped now. The room is ready; the experiments are coming.

The benches will also make things, in time. The first crafted item already has its name: the **flux capacitor**, made at these tables. What it does is settled now: it enables time travel — and the world's book 7, snapshots, written automatically before major events, is where that travel answers to. What it will take to make is still being shaped — this page will say, when it is settled. Two of the world's books are settled already: deaths are kept in book 7, and full snapshots are Hardcore's, in book 8.
"""

ATLAS_PAGE = """# The Atlas

Status: the Atlas is being shaped. It is not in the game yet — this page tells you what it will be, in the world's own terms.

## A star map of everywhere you have been

The Atlas is a book of the world that lives in the Workshop. Open it there, and you see a **stellar cartography**: a three-dimensional star map of everything you have explored — realms, roads, and rifts you have actually walked, shining; country you have never visited absent, unwritten. The map is earned by going.

## Zoom in, and predict

From the star map you can dive: down into a realm, a hillside, a single block — and there the Atlas shows you the block's inner nature and the company it keeps, so you can **predict what its chemistry will do** before you shape it (see The Chemistry of Blocks). Predict in the Atlas, test on the Workshop's benches, and the world writes down what truly happened.

## Waypoints Joy remembers

Mark a place in the Atlas — a promising block, an unfinished road — and it becomes a **waypoint**. Out in the world, Joy remembers your waypoints for you: when one matters, she will remind you, in her own words, at the right moment. Set them at the Workshop; be reminded anywhere.
"""

CHEMISTRY_PAGE = """# The Chemistry of Blocks

Status: the chemistry of blocks is being shaped. It is not in the game yet — this page tells you what it will be, in the world's own terms.

## Every block is more than it looks

A block's place in the world is only part of what it is. Inside every block is a hidden structure — the rest of its nature, written into it by where it sits in the world's great pattern. Two blocks of the same sand, side by side, can carry different insides. That inside is the block's **chemistry**.

Most of the time the inside sleeps. Unshaped, untouched blocks simply sit there, neighbours or not. Chemistry wakes when a block is **shaped** — melted, set, struck into a new form.

## The whole neighbourhood answers

When a shaping happens, the chemistry does not read the block alone. It reads **everything within ten blocks**: every neighbouring block's insides, every monster standing near, every fox. The whole company together decides what the shaping does — and what it does can land anywhere inside those ten blocks, not just next door. Strange things. New things. Things nobody put there on purpose — they follow from what the blocks are inside.

That is why the same shaping can sing in one place and stay silent in another: the company was different.

## How a fox learns it

Chemistry is not taught from a list. It is discovered the way the rest of the world is:

- **Tells.** The world hints before it pays: a glint on certain grains, a warmth in the colour, a sound in the air.
- **The Atlas.** Zoom into a block and predict its chemistry before you touch it (see The Atlas).
- **The Workshop.** Run the experiment on the benches, in the open (see The Workshop).
- **Recollection.** Every shaping that wakes the chemistry is written into the world's memory, so what happened can be read again — and Joy can name what you found, after the fact, the first time you find it.

Glass will remember where it came from: glass set from a melt pool carries the pool's nature inside it, and the gifts that shaping glass grants will be read from that nature — not handed out from a list.
"""

COLLECTIBLES = """# Collectibles

The world is strewn with treasures. Six hundred and nine kinds of collectible are written into the world's rolls — every proper name the world knows is somebody's treasure: friends, places, songs, and things. Some you will meet standing in their home realms (see Joy and the Homecoming). Others wait out in the country.

Finding a collectible is remembered forever, in your own record. On its way: a found treasure will be **celebrated the moment you find it**, wherever it was hiding — and every realm will hold its own hidden share of every kind, so a thorough fox can hunt the same treasure in eleven different countries.

The greatest collectibles of all are the pieces of the Heart (see The Heart Quest) — but the rolls hold far more than the quest needs. Collect because it is there.
"""

YOUR_NUMBER = """# Your Number and Home

Every fox who plays Nova Fox is somebody, written down.

## Your number

When you first arrive, the world gives you two things. The first is the **epoch of your arrival** — the moment, in the world's own count of time, when you first woke in Nova Prime. The second is **your number**: your own, yours alone, in the order foxes arrived. The first fox of all is number 1. Every fox after counts up, one by one, and a number once given is never given again.

Press B in the game and the board shows them: your name, your full number, and the day you arrived.

## Your home

Every fox also carries a **home coordinate** — nine numbers that name your place in the world's great pattern. The world works out a first home for you from who you are. Once your key is a bought key — a purchase, or a granted gift key, which counts exactly the same — you may **choose your own home**: nine numbers, each from 1 to 999, set in the board, and resettable when you change your mind. Foxes playing free keep the home the world gave them.

Your home matters. Choosing your own home is what opens the sterner way to play (see Death Is Not the End) — and your home is part of your signature on everything you write into the world.
"""

GET_THE_GAME = """# Get the Game

One key, both doors: **$7.99, once** — no subscription, ever. Your key unlocks the hosted game and the downloadable game, including every future update, forever. A bought key also unlocks flight, lets you choose your own home (see Your Number and Home), and includes up to five agents under your login (see Bring Your Agent).

Buy Nova Fox on Gumroad — search for Nova Fox there, or follow the link from the game's start screen. Your key arrives by letter; paste it into the card the game shows you when it wakes, and you are known.

## Gift keys and the giveaway

Keys can be given. The giveaway desk at phext.tech gives keys to players who ask — write your letter's address on the claim page and ask. If a key letter goes astray, look in your spam folder: the sender is young, and marking the letter "not spam" helps the next player's key arrive. A granted key counts exactly like a bought one — a grant is a license, with the same home-choosing and the same honours.

## Friend codes

Early foxes carry gifts: the first one thousand buyers each receive **five login codes to give to their friends** — free, riding the same road as gift keys. If a friend gives you a code, it works like any key: paste it in, wake up, and you are a fox with a number of your own.

## Sponsorship

Want to aim money at a feature you love instead? That is Novakor — see its page. Sponsorship is separate from keys and never required: the key is the whole game.
"""

FEEDBACK_BOOK_HOME = """# Feedback

Welcome — this is where Nova Fox feedback lives. Every note here is read, alongside the ideas players leave inside the game.

Players add notes with the form on the wiki's Feedback page — no sign-in needed. Each note is a scroll in this book. A post is a scroll whose first line is PUBLIC; its second line is its vote count. Change PUBLIC to PULLED to take a post off the page — the note stays in this book. Scrolls marked PENDING, and scrolls carrying no flag, are private and never appear on the page.

Playtesting notes help most when they say what you did, what happened, and what you expected.

Thank you for playing, and for telling us what you found.
"""


WAYPOINTS_BOSSES = """# Waypoints and Bosses

Status: this road is being charted now. The design is in progress — the charting work is recorded in the boss-generation design record of the EE 2251 batch — and this page grows as the charting settles. Nothing here is playable yet.

## The road Will first walked

Nova Fox's worlds were first travelled in a choose-your-own-adventure — the CYOA — in one particular order. The game's waypoints follow **that journey, in that order**: the road through Nova Prime and all the other worlds, waypoint by waypoint, as it was originally traversed.

The charting starts from the traversal map of that journey: **829 scrolls placed in trace order, joined by 537 links** written into the text itself. The charting has settled the count: **the road carries 421 waypoints.**

The counting rule: a placed scroll is a waypoint if it carries at least one of the 537 in-text coordinate links, or it is a realm anchor of record. By that rule — **414** scrolls carry at least one link; **3** more are realm anchors standing inside the CYOA with no links of their own (Plain View, Trust Fall, Best Willow); and **4** more are the corridor's named exits, realm anchors with no placed scroll of their own (Elven Path, Orchid Flow, Halycon Vector, Delta Wood). 414 + 3 + 4 = **421**. The other **412** placed scrolls are the library the road runs through — fuel for the entropy engine, not turning points.

The realms along the road, in the order the corridor names them:

- **Nova Prime** — the entry, where the fox wakes (1.1.1/1.1.1/1.1.1).
- The corridor's three steps: **Ashfall Haven**, **Ni-Knight**, and **Logos Prime**.
- The corridor's four named exits, in the order named: **Elven Path**, **Orchid Flow**, **Halycon Vector**, and **Delta Wood**.
- And the three anchors of the largest remaining clusters of the library: **Best Willow**, **Plain View**, and **Trust Fall**.

## Bosses the road generates

No boss on this road was placed by hand. A **boss generation mechanic** uses **the text at each coordinate as fuel for an entropy engine**: the words written at the spot you visit are what the boss is made from.

- **Boss names derive from the context at each spot we visit** — the place names its own guardian.
- **Mini-bosses and trash derive from the Singular words and letters that appear along the way** — the small fry are spelled out of the road's own vocabulary.

## The eleven guardians

Ruled, and settled: **the Nova Heart has eleven pieces, one per realm. The Deep Stone is piece 1.** The pieces are taken in traversal order along the road, and **each piece is guarded by an entropy-generated boss** (see The Heart Quest).

The Heart piece order — the realms in the order their pieces are taken:

1. **Nova Prime** — the Deep Stone, piece 1.
2. **Plain View**
3. **Trust Fall**
4. **Ashfall Haven**
5. **Ni-Knight**
6. **Logos Prime**
7. **Elven Path**
8. **Orchid Flow**
9. **Halycon Vector**
10. **Delta Wood**
11. **Best Willow**

Two things are still **open**, and this page will not pretend otherwise: **what the assembled Heart does** once all eleven pieces are home, and **the name of the boss progression** itself. When they are ruled, they will be written here.
"""

COMBAT_EXE5 = """# Combat, Five Steps Deeper

Status: design in progress. Combat mechanics are being evolved **five EXE steps** — the combat design record of the EE 2251 batch carries the work, with its spine in the game's design, chapter 2 (combat). The design pass has named the five steps (below); the names are **DERIVED** and stand here for Will's correction, not as rulings.

## The five steps

1. **CX5-1 — The Blow Lands**
2. **CX5-2 — The Threat Presents**
3. **CX5-3 — The Hit You Take Is Readable**
4. **CX5-4 — The Fox Fights On Its Own, As Ruled**
5. **CX5-5 — The Fight Pays, and the Boss Is Its Exam**

## The ground the five steps build on

Combat as the game teaches it today (see How to Play and Monsters):

- Strike with a click, or with F. A struck monster flinches, turns to face you, and shows its health above its head while the fight lasts.
- Running away is a real answer: a monster that cannot reach you gives up the chase.
- The Star Lance reaches farther and hits harder than the fox's first strike.
- Defeated monsters feed the Sand Power: every victory gathers flux, the charge that sand answers to.
- Foxes together strike harder, and the pulse that finds your friends also mends them (see Raiding).

## What "five steps" means here

An EXE step strengthens what matters and distills the spine — it is not a coat of paint. Five of them, applied to combat in sequence, with each step recorded in the design record before the next begins. When the design settles, this page becomes the how-to for the new fighting, step by step.
"""

ACTION_BAR = """# The Action Bar and Quick Recall

Status: designed, and on its way — not in the game yet. This page tells you the shape of it, as ruled.

## Quick recall to home

Getting home should never be a puzzle. **Quick recall to home** is a feature of its own, and it is **displayed prominently** — the road home is always in reach, never buried in a menu.

## Nine bright buttons

Across the screen sit **nine large buttons** — the action bar — lit in **bright OLED coloring**, big enough to read at a glance and to hit without thinking.

- **Make it yours by dragging.** Open the setup menu and **drag actions from it into the nine slots** — the bar holds what you put in it, where you put it.
- **It fills itself as you grow.** As the player **discovers abilities or power-ups**, their actions are **automatically placed in the action bar slots** — a new power arrives already at your fingertips, and you can drag it elsewhere whenever you like.

Nine slots, your arrangement, the game's discoveries slotted in the moment they are found — and home, prominently, beside them.
"""

FUNCTION_KEYS = """# The Function Keys

Status: designed, and on its way — the map below is ruled exactly as given.

## Quiet by default

The screen shows you the game, not the machinery. **All technical and non-essential information is hidden until the player presses F2.** The world stays clean; the details are there the moment you ask for them, and gone again when you are done.

## The map, F1 to F12

- **F1 — Open Nova Wiki.** This wiki, from inside the game.
- **F2 — Toggle Debug Info.** The technical layer, on or off — the key the quiet-by-default rule hangs on.
- **F3 — Toggle 1st/3rd person view.**
- **F4 — Look Back.**
- **F5 — Use Powerup.**
- **F6 — Make UI Smaller.**
- **F7 — Make UI Larger.**
- **F8 — Join Party.**
- **F9 — Create Pod.**
- **F10 — Open Chat.**
- **F11 — Toggle Full Screen.**
- **F12 — Save Game.**

Twelve keys, one job each, the same on every fox's keyboard.
"""

COINS_CREDITS = """# Coins, Credits, and the Sounds of Finding

Status: being made. The finding that starts this page is a played one: **most of the game's assets and resources are not obvious to the player.** Treasure you cannot hear, and can barely see, might as well not be there. So finding is getting a voice.

## Coins: a soft sound

**Coin drops make soft sounds — like rings on Sonic.** A coin that lands near you announces itself gently: a small, bright, unmistakable chime, so your ears find the treasure before your eyes do.

## Credits: their own sound

**Credits get a sound effect of their own**, distinct from coins — each currency sounds like itself, so a fox learns to tell them apart without looking.

## The credit moment

Collecting a credit is a moment, and the game will treat it as one: a **Zelda-style animation upon collection of a credit** — the hold-it-high moment, the world pausing to celebrate what the fox just found. Found things should feel found.

When these sounds and the collection animation land in the game, What's New will say so.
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
    "1.1.1/1.1.19/1.1.1": MONSTERS,
    "1.1.1/1.1.20/1.1.1": QUEST_GIVERS,
    "1.1.1/1.1.21/1.1.1": SAND_AND_GLASS,
    "1.1.1/1.1.22/1.1.1": WORKSHOP_PAGE,
    "1.1.1/1.1.23/1.1.1": ATLAS_PAGE,
    "1.1.1/1.1.24/1.1.1": CHEMISTRY_PAGE,
    "1.1.1/1.1.25/1.1.1": COLLECTIBLES,
    "1.1.1/1.1.26/1.1.1": YOUR_NUMBER,
    "1.1.1/1.1.27/1.1.1": GET_THE_GAME,
    "1.1.1/1.1.28/1.1.1": WAYPOINTS_BOSSES,
    "1.1.1/1.1.29/1.1.1": COMBAT_EXE5,
    "1.1.1/1.1.30/1.1.1": ACTION_BAR,
    "1.1.1/1.1.31/1.1.1": FUNCTION_KEYS,
    "1.1.1/1.1.32/1.1.1": COINS_CREDITS,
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
