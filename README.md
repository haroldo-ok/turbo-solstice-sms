# TURBO SOLSTICE - Sega Master System

An original arcade racer. Name, cars, drivers, places, artwork and music were all made for this project.

ROM: 1 MB, Sega mapper, 8 KB battery save. 60 Hz and 50 Hz consoles are detected and run at the same speed.

## Controls
Left/right steer, 1 accelerate, 2 nitro, down brake. PAUSE pauses (hold 1+2 to give up).
Manual gears (Options): up and down change gear, down also brakes.

## Modes
- World Tour: 8 islands x 4 places. Top five to go on; championship table, podium, then a duel with that cup's champion.
  Win the duel and you get the car (10 cars in all). Three bonus goals per race; every 24 goals earn an upgrade.
  Winning all eight cups shows the ending and opens the Mirror Tour, with every course the other way round.
- Head to Head: two players, no rivals, first to three wins.
- Time Trial: all 32 places alone, with best times, medals and a saved ghost for each.
- Endurance: random races, getting harder, until you miss the top five.
- Course Lists: easy, medium, hard or your own list of codes. Race the rivals or the clock (banners add time).
- Course Forge: dials and a seed make a course; a 10-letter code recreates it.
- Options: music, engine sound, gears, auto throttle, 2P finish rule, difficulty, steering, sound test, clear save.
- How to Play: ten short pages. Trophy Room: cups, cars, medals, goals and upgrades.

## On the road
Seven roads are divided by posts: tokens on one side, boost arrows and obstacles on the other. The third race of each island
has a landmark (and two rival models instead of four at once). In one-player races things roll across the road at Copper Mesa,
Pinefall and Frostgate and rocks fall at Ember Pass; Stormhead has gusts in both modes; Moonflats has long jumps. No hazards in duels.

Slipstream, spins, jumps over steep crests, narrow and wide stretches, tunnels, roadworks, oil/ice/mud patches,
oncoming traffic, avenues, banners at the line and every quarter lap, light that changes during a race.
Collect every token in a one-player race for 10 bonus points.

In split screen the players' cars bump, the status bar shows the gap in car lengths, and a player who finishes pulls over.
Options sets what happens next: 45 seconds for the other player, no limit, or first home ends the race.
Ram a named rival and he holds a grudge for the rest of the cup.
A spare fuel can appears ahead once a lap if a tank is nearly dry.

## How it works
- Program: bank 0 fixed (engine, camera, shared menu code), bank 1 race, bank 2 menus, bank 3 course generator, race helpers, more menus.
- Road: 107 straight, mirrored road shapes (hills, widths, tapers) stored as half rows, unpacked in RAM, streamed to a
  hidden tile set. Bends come from X scroll in the line interrupt, stripes from palette cycling.
- Pictures are triple-buffered so drawing never waits for the display.
- Music: 24 race songs (four different ones on every island), one for duels, plus title, menus, results and two fanfares.
  Melody and backing are packed as two streams in which repeated bars point back to their first appearance.
  tools/songs2.py has the newer tunes as plain text; tools/songtest.py checks the ROM's sound output against the score.
- Engine note and arpeggio take turns on one sound channel.

- The driving code is compiled once per player and the scene code once per screen mode, so that fields are plain addresses.
- Measured with tools/bench.py on eight courses: about 23 pictures a second in one-player, 21.6 in split screen.

## Build
SDCC 4.2+, Python 3 with numpy and Pillow: `make`. tools/all32.py races every place; tests/ holds smstest scripts.
tools/newtests.py checks the newest features. tools/look.py takes pictures; tools/printed.py makes the manual and box cover
(needs reportlab and the Barlow fonts as TTF in build/fonts).
