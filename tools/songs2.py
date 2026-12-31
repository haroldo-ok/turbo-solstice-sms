"""Second set of original songs: two more for every island, and one for the duels. Each is (tag, title, frames per 16th, sections).
A section is (chords one per bar, melody or None, bass, drums, arpeggio, lead style). Melodies: NOTE:16ths, ~ = scoop, | = bar line."""
SONGS=[
# ---- Sunreef
('RACE9','PARASOL PARADE',6,[
 ('G C D G',None,'latin','latin','pluck',''),
 ('G C D G G C D G','B4:3 D5:3 G5:2 E5:2 D5:4 B4:2 | C5:3 E5:3 G5:2 A5:4 G5:4 | F#5:3 A5:3 F#5:2 D5:2 E5:2 F#5:4 | ~G5:6 D5:2 B4:4 -:4 |'
  'D5:2 G5:2 B5:4 A5:2 G5:2 D5:4 | E5:2 G5:2 C6:4 B5:2 A5:2 G5:4 | A5:3 F#5:3 D5:2 C6:4 A5:4 | ~B5:6 A5:2 G5:8','latin','latin','pluck','stac'),
 ('Em Bm C G Am Bm C D','G5:6 F#5:2 E5:4 B4:4 | D5:6 E5:2 F#5:8 | E5:4 G5:4 C6:6 B5:2 | ~B5:8 G5:4 D5:4 | C6:3 B5:3 A5:2 E5:4 A5:4 | D6:3 C#6:3 B5:2 F#5:4 B5:4 | ~E6:6 D6:2 C6:4 G5:4 | A5:4 B5:4 C6:4 D6:4','pump','rock','full',''),
 ('C D G Em C D G G','E6:2 -:2 E6:2 D6:2 C6:4 G5:4 | D6:2 -:2 D6:2 C6:2 A5:4 F#5:4 | B5:2 C6:2 D6:4 G6:4 D6:4 | ~B5:12 -:4 | E6:2 -:2 E6:2 D6:2 C6:4 E6:4 | F#6:3 E6:3 D6:2 A5:4 C6:4 | ~B5:4 D6:4 G5:8 | -:16','latin','four','gate','stac')]),
('RACE10','TIDE CHASER',5,[
 ('E B C#m A',None,'disco','four','roll',''),
 ('E B C#m A E B A B','G#5:4 B5:4 E6:6 D#6:2 | ~F#6:4 D#6:4 B5:8 | E6:3 D#6:3 C#6:2 G#5:4 C#6:4 | ~A5:12 B5:4 | G#5:4 B5:4 E6:4 G#6:4 | ~F#6:6 E6:2 D#6:4 B5:4 | C#6:3 B5:3 A5:2 E5:4 A5:4 | ~B5:14 -:2','disco','rock','full',''),
 ('F#m A E B F#m A B B','A5:2 C#6:2 F#6:4 E6:4 C#6:4 | ~E6:8 C#6:4 A5:4 | B5:2 C#6:2 E6:4 G#5:4 B5:4 | ~D#6:8 F#6:8 | A6:4 G#6:4 F#6:4 C#6:4 | ~E6:6 F#6:2 E6:4 C#6:4 | D#6:4 F#6:4 B5:4 D#6:4 | ~F#6:12 -:4','gallop','break','gate',''),
 ('A B C#m E A B E E','E5:2 A5:2 C#6:2 E6:2 A5:2 C#6:2 E6:4 | F#5:2 B5:2 D#6:2 F#6:2 B5:2 D#6:2 F#6:4 | G#6:8 E6:4 C#6:4 | ~B5:16 | C#6:2 E6:2 A6:4 E6:4 C#6:4 | D#6:2 F#6:2 B6:4 F#6:4 D#6:4 | ~E6:16 | -:16','drive','four','up','')]),
# ---- Copper Mesa
('RACE11','DUST DEVIL',6,[
 ('Am Am G Am',None,'gallop','march','gate',''),
 ('Am G F E Am G F E','A4:2 E5:2 A5:6 G5:2 E5:4 | G5:3 F#5:3 D5:2 B4:8 | F5:3 E5:3 C5:2 A4:4 C5:4 | ~E5:10 D5:2 B4:4 | A5:2 B5:2 C6:6 B5:2 A5:4 | B5:3 A5:3 G5:2 D5:8 | ~A5:6 G5:2 F5:4 C5:4 | E5:4 G#5:4 B5:8','gallop','rock','gate','trill'),
 ('C G Am Em F C Dm E','~E6:6 D6:2 C6:4 G5:4 | ~D6:8 B5:4 G5:4 | C6:4 E6:4 A5:6 B5:2 | ~G5:12 E5:4 | ~A5:6 C6:2 F6:4 C6:4 | E6:4 C6:4 G5:8 | F6:3 E6:3 D6:2 A5:4 D6:4 | ~B5:8 G#5:4 E5:4','pump','march','full',''),
 ('Am F G Am',None,'stomp','break','pluck','')]),
('RACE12','CANYON ECHO',7,[
 ('D C G D',None,'stomp','half','up',''),
 ('D C G D D C G A','~F#5:4 A5:4 D6:8 | E6:3 D6:3 C6:2 G5:8 | B5:3 C6:3 D6:2 B5:4 G5:4 | ~A5:12 -:4 | D6:2 E6:2 F#6:4 E6:2 D6:2 A5:4 | ~G5:4 C6:4 E6:8 | D6:3 B5:3 G5:2 B5:4 D6:4 | ~C#6:8 E6:4 A5:4','climb','rock','gate',''),
 ('Bm G D A Bm G A A','D6:4 -:2 C#6:2 B5:4 F#5:4 | B5:4 -:2 A5:2 G5:4 D5:4 | F#5:2 G5:2 A5:4 D6:4 F#6:4 | ~E6:12 -:4 | D6:4 -:2 C#6:2 B5:4 D6:4 | G6:4 -:2 F#6:2 D6:4 B5:4 | ~C#6:6 D6:2 E6:4 C#6:4 | A5:16','half','half','roll',''),
 ('D C G D',None,'climb','break','full','')]),
# ---- Pinefall
('RACE13','SAWTOOTH REEL',5,[
 ('D D A D',None,'disco','march','pluck',''),
 ('D G D A D G A D','D5:2 F#5:2 A5:2 F#5:2 D6:2 A5:2 F#5:2 A5:2 | B5:2 G5:2 D5:2 G5:2 B5:2 D6:2 B5:2 G5:2 | A5:2 F#5:2 D5:2 F#5:2 A5:4 F#5:4 | E5:2 F#5:2 E5:2 C#5:2 A4:8 |'
  'D5:2 F#5:2 A5:2 D6:2 F#6:2 D6:2 A5:2 F#5:2 | G5:2 B5:2 D6:2 G6:2 F#6:2 D6:2 B5:2 G5:2 | A5:2 C#6:2 E6:2 C#6:2 G5:2 E5:2 C#5:2 E5:2 | ~D5:12 -:4','disco','march','pluck','stac'),
 ('Bm F#m G D Bm F#m G A','~D6:8 C#6:4 B5:4 | ~A5:8 F#5:4 C#6:4 | B5:6 A5:2 G5:4 B5:4 | ~A5:12 -:4 | F#6:6 E6:2 D6:4 B5:4 | ~C#6:8 A5:8 | B5:4 D6:4 G6:6 F#6:2 | ~E6:12 C#6:4','pump','rock','full',''),
 ('D A G A D A G A','F#6:2 E6:2 D6:2 A5:2 F#5:2 A5:2 D6:4 | E6:2 D6:2 C#6:2 A5:2 E5:2 A5:2 C#6:4 | D6:2 B5:2 G5:2 B5:2 D6:2 G6:2 F#6:4 | E6:4 C#6:4 A5:8 | F#6:2 G6:2 F#6:2 E6:2 D6:4 A5:4 | E6:2 F#6:2 E6:2 D6:2 C#6:4 A5:4 | B5:2 D6:2 G6:4 D6:4 B5:4 | ~C#6:12 -:4','gallop','march','gate','stac')]),
('RACE14','FOG ON THE LAKE',7,[
 ('Em A Em A',None,'half','hat','roll',''),
 ('Em A Em A C G D Em','-:4 B4:4 E5:6 F#5:2 | ~G5:4 F#5:4 E5:4 C#5:4 | -:4 E5:4 G5:6 A5:2 | ~B5:6 A5:2 C#6:8 | ~C6:6 B5:2 G5:4 E5:4 | D5:4 G5:4 B5:8 | ~A5:6 G5:2 F#5:4 D5:4 | E5:14 -:2','climb','half','up',''),
 ('G D Am C G D B7 Em','~D6:8 B5:4 G5:4 | ~A5:8 F#5:8 | C6:4 B5:4 A5:4 E5:4 | ~G5:8 C6:8 | ~D6:6 E6:2 D6:4 B5:4 | ~F#6:8 D6:4 A5:4 | D#6:4 B5:4 F#5:4 A5:4 | ~G5:12 -:4','half','rock','roll',''),
 ('Em D C D',None,'synco','break','pluck','')]),
# ---- Frostgate
('RACE15','BELLS AT NINETY',6,[
 ('C G Am F',None,'pump','march','up',''),
 ('C G Am F C G F G','E6:2 E6:2 G6:4 E6:2 C6:2 G5:4 | D6:2 D6:2 G6:4 D6:2 B5:2 G5:4 | C6:2 C6:2 E6:4 C6:2 A5:2 E5:4 | F5:2 A5:2 C6:4 F6:8 | E6:2 G6:2 E6:2 C6:2 G5:4 C6:4 | B5:2 D6:2 G6:4 F6:2 D6:2 B5:4 | A5:2 C6:2 F6:4 E6:2 C6:2 A5:4 | ~D6:12 -:4','pump','march','gate','bell'),
 ('F C Dm Am F C D G','~A5:6 C6:2 F6:4 C6:4 | ~G5:6 C6:2 E6:8 | F6:4 E6:4 D6:4 A5:4 | ~C6:12 E5:4 | ~F5:4 A5:4 C6:4 F6:4 | ~E6:6 D6:2 C6:4 G5:4 | F#5:4 A5:4 D6:4 F#6:4 | ~G6:12 -:4','gallop','rock','full',''),
 ('C Am F G','C6:1 E6:1 G6:1 E6:1 C6:1 E6:1 G6:1 E6:1 C6:1 E6:1 G6:1 E6:1 C6:4 | A5:1 C6:1 E6:1 C6:1 A5:1 C6:1 E6:1 C6:1 A5:1 C6:1 E6:1 C6:1 A5:4 | F5:1 A5:1 C6:1 A5:1 F5:1 A5:1 C6:1 A5:1 F5:1 A5:1 C6:1 A5:1 F6:4 | G5:1 B5:1 D6:1 B5:1 G5:1 B5:1 D6:1 B5:1 G6:8','disco','four','gate','bell')]),
('RACE16','GREEN FIRE',7,[
 ('F#m D A E',None,'none','hat','roll',''),
 ('F#m D A E F#m D Bm C#','~C#6:8 A5:4 F#5:4 | ~D6:8 A5:8 | C#6:4 E6:4 A5:6 B5:2 | ~G#5:12 E5:4 | F#5:4 A5:4 C#6:4 F#6:4 | ~A6:6 F#6:2 D6:8 | ~D6:4 C#6:4 B5:4 F#5:4 | ~G#5:8 C#6:4 F5:4','synco','half','roll',''),
 ('A E F#m D A E D E','E6:3 C#6:3 A5:2 E6:4 A6:4 | ~G#6:6 E6:2 B5:8 | A5:3 C#6:3 F#6:2 C#6:4 A5:4 | ~F#6:8 D6:4 A5:4 | E6:3 C#6:3 A5:2 E6:4 A6:4 | ~B6:6 G#6:2 E6:8 | F#6:3 D6:3 A5:2 D6:4 F#6:4 | ~G#6:12 -:4','pump','rock','full',''),
 ('F#m E D E',None,'synco','break','gate','')]),
# ---- Neon Bay
('RACE17','MIDNIGHT ARCADE',6,[
 ('Cm Cm Ab Bb',None,'disco','four','gate',''),
 ('Cm Cm Ab Bb Cm Eb Ab G','C5:2 -:1 C5:1 Eb5:2 G5:2 -:2 F5:2 Eb5:2 C5:2 | -:2 G5:2 C6:3 Bb5:1 G5:4 Eb5:4 | C5:2 -:1 C5:1 Eb5:2 Ab5:2 -:2 G5:2 Eb5:4 | ~F5:6 D5:2 Bb4:8 | C5:2 -:1 C5:1 Eb5:2 G5:2 -:2 C6:2 Bb5:2 G5:2 | -:2 Bb5:2 Eb6:3 D6:1 Bb5:4 G5:4 | Ab5:3 C6:3 Eb6:2 C6:4 Ab5:4 | ~B5:6 G5:2 D6:8','disco','four','gate','stac'),
 ('Fm Bb Eb Cm Fm Bb G G','~C6:6 Ab5:2 F5:4 C6:4 | ~D6:6 Bb5:2 F5:8 | Eb6:4 D6:4 Bb5:4 G5:4 | ~C6:12 G5:4 | F6:4 Eb6:4 C6:4 Ab5:4 | ~D6:4 F6:4 Bb5:8 | ~B5:6 C6:2 D6:4 F6:4 | G6:12 -:4','pump','rock','full',''),
 ('Cm Bb Ab G',None,'synco','break','up','')]),
('RACE18','ROOFTOP RUN',6,[
 ('Bbm7 Ebm7 Bbm7 F7',None,'synco','break','pluck',''),
 ('Bbm7 Ebm7 Ab Db Bbm7 Ebm7 F7 Bbm','-:2 F5:2 Bb5:2 Db6:2 -:1 C6:1 Bb5:2 F5:4 | -:2 Gb5:2 Bb5:2 Eb6:2 -:1 Db6:1 Bb5:2 Gb5:4 | C6:3 Ab5:3 Eb5:2 Ab5:4 C6:4 | ~Db6:10 Ab5:2 F5:4 | -:2 F5:2 Bb5:2 Db6:2 -:1 Eb6:1 F6:2 Db6:4 | Eb6:3 Db6:3 Bb5:2 Gb5:4 Bb5:4 | ~A5:4 C6:4 Eb6:4 C6:4 | ~Bb5:12 -:4','synco','break','gate',''),
 ('Gb Ab Bbm Db Gb Ab F F','Bb5:4 Db6:4 Gb6:6 F6:2 | ~Eb6:8 C6:4 Ab5:4 | F6:3 Eb6:3 Db6:2 Bb5:4 F5:4 | ~Ab5:12 Db6:4 | Bb5:4 Db6:4 Gb6:4 Bb6:4 | ~Ab6:8 Eb6:4 C6:4 | ~A5:6 C6:2 F6:4 C6:4 | A5:16','disco','four','full',''),
 ('Bbm7 Ebm7 Ab F7',None,'stomp','dash','up','')]),
# ---- Stormhead
('RACE19','BLACK UMBRELLA',6,[
 ('Gm Eb Cm D',None,'climb','rock','gate',''),
 ('Gm Eb Cm D Gm Eb F D','G5:2 A5:2 Bb5:4 D6:4 Bb5:4 | ~G5:8 Eb5:4 Bb5:4 | C6:2 Bb5:2 G5:4 Eb5:4 G5:4 | ~F#5:12 D5:4 | G5:2 A5:2 Bb5:4 D6:4 G6:4 | ~F6:4 Eb6:4 Bb5:4 G5:4 | A5:3 C6:3 F6:2 C6:4 A5:4 | ~D6:12 C6:4','climb','rock','gate','trill'),
 ('Bb F Gm Dm Eb Bb Cm D','~D6:6 C6:2 Bb5:4 F5:4 | ~C6:6 A5:2 F5:8 | Bb5:4 D6:4 G6:4 D6:4 | ~F6:8 D6:4 A5:4 | ~G5:4 Bb5:4 Eb6:8 | ~D6:8 Bb5:4 F5:4 | Eb6:3 D6:3 C6:2 G5:4 C6:4 | ~A5:6 F#5:2 D5:8','gallop','four','full',''),
 ('Gm F Eb D','G5:1 Bb5:1 D6:1 G5:1 Bb5:1 D6:1 G5:1 Bb5:1 G6:4 D6:4 | F5:1 A5:1 C6:1 F5:1 A5:1 C6:1 F5:1 A5:1 F6:4 C6:4 | Eb5:1 G5:1 Bb5:1 Eb5:1 G5:1 Bb5:1 Eb5:1 G5:1 Eb6:4 Bb5:4 | D6:4 C6:4 A5:4 F#5:4','drive','dash','roll','stac')]),
('RACE20','TURBINE',5,[
 ('Dm Dm Bb C',None,'drive','dash','full',''),
 ('Dm Dm Bb C Dm F Bb A','~D6:12 C6:2 A5:2 | ~F5:8 A5:4 D5:4 | ~Bb5:6 A5:2 F5:4 D5:4 | ~E5:6 G5:2 C6:8 | ~D6:8 F6:4 E6:4 | ~C6:6 A5:2 F5:8 | Bb5:4 D6:4 F6:4 D6:4 | ~C#6:8 E6:4 A5:4','drive','dash','gate',''),
 ('Gm Dm C F Gm Dm Eb A','Bb5:3 D6:3 G6:2 F6:4 D6:4 | ~A5:8 D6:4 F5:4 | G5:3 C6:3 E6:2 D6:4 C6:4 | ~A5:12 C6:4 | Bb5:3 D6:3 G6:2 A6:4 G6:4 | ~F6:8 D6:4 A5:4 | ~G6:6 F6:2 Eb6:4 Bb5:4 | ~E6:4 C#6:4 A5:8','gallop','rock','full',''),
 ('Dm C Bb A','D6:2 A5:2 D6:2 F6:2 E6:2 D6:2 A5:4 | C6:2 G5:2 C6:2 E6:2 D6:2 C6:2 G5:4 | Bb5:2 F5:2 Bb5:2 D6:2 C6:2 Bb5:2 F5:4 | A5:2 C#6:2 E6:2 G6:2 E6:4 C#6:4','pump','dash','up','stac')]),
# ---- Ember Pass
('RACE21','MAGMA HEART',5,[
 ('Em F Em F',None,'stomp','dash','gate',''),
 ('Em F Em Dm Em F G Em','E5:2 -:2 E5:2 F5:2 G5:4 E5:4 | ~A5:6 G5:2 F5:4 C5:4 | B5:2 -:2 B5:2 C6:2 B5:4 G5:4 | ~F5:6 A5:2 D6:8 | E6:2 -:2 E6:2 D6:2 B5:4 G5:4 | ~C6:6 A5:2 F5:4 A5:4 | B5:3 D6:3 G6:2 D6:4 B5:4 | ~E6:12 -:4','stomp','rock','gate','trill'),
 ('Am G F E Am G F B7','~C6:8 E6:4 A5:4 | ~B5:8 D6:4 G5:4 | ~A5:6 C6:2 F6:8 | ~E6:6 D6:2 B5:4 G#5:4 | A5:4 C6:4 E6:4 A6:4 | ~G6:8 D6:4 B5:4 | F6:3 E6:3 C6:2 A5:8 | ~D#6:6 F#6:2 B5:8','gallop','four','full',''),
 ('Em F G F',None,'drive','dash','roll','')]),
('RACE22','TEMPLE DRUMS',6,[
 ('Am Am Am E',None,'tom','tom','pluck',''),
 ('Am Dm E Am Am Dm E Am','A5:3 B5:1 C6:4 B5:2 A5:2 E5:4 | F5:3 G#5:1 A5:4 D6:4 A5:4 | ~B5:4 G#5:4 E5:4 D5:4 | C5:2 E5:2 A5:12 | C6:3 D6:1 E6:4 D6:2 C6:2 A5:4 | D6:3 E6:1 F6:4 E6:2 D6:2 A5:4 | ~G#5:4 B5:4 E6:4 D6:4 | ~C6:4 B5:4 A5:8','tom','tom','pluck',''),
 ('F G Am E F G E E','~C6:8 A5:4 F5:4 | ~D6:8 B5:4 G5:4 | E6:4 C6:4 A5:4 C6:4 | ~B5:12 G#5:4 | ~F6:6 E6:2 C6:4 A5:4 | ~G6:6 F6:2 D6:4 B5:4 | ~E6:8 G#6:8 | E6:4 D6:4 B5:4 G#5:4','pump','rock','full',''),
 ('Am F Dm E',None,'gallop','tom','gate','')]),
# ---- Moonflats
('RACE23','DUST AND STARS',7,[
 ('DM7 E DM7 E',None,'half','hat','roll',''),
 ('DM7 E DM7 A Bm E D E','~A5:12 F#5:4 | ~G#5:8 B5:8 | ~C#6:10 D6:2 A5:4 | ~E6:12 -:4 | ~F#6:8 D6:4 B5:4 | ~E6:6 G#5:2 B5:8 | A5:4 D6:4 F#6:4 A6:4 | ~G#6:12 -:4','synco','half','roll','bell'),
 ('F#m D A E F#m D E E','C#6:3 A5:3 F#5:2 C#6:4 F#6:4 | ~D6:8 A5:4 F#5:4 | E6:3 C#6:3 A5:2 E6:4 C#6:4 | ~B5:12 G#5:4 | C#6:3 A5:3 F#5:2 C#6:4 A6:4 | ~F#6:8 D6:4 A5:4 | ~B5:4 E6:4 G#6:4 E6:4 | B5:16','pump','rock','full',''),
 ('DM7 E F#m E',None,'climb','break','up','')]),
('RACE24','HOMEWARD ORBIT',6,[
 ('Bb F Gm Eb',None,'pump','rock','roll',''),
 ('Bb F Gm Eb Bb F Eb F','~D6:4 Bb5:4 F5:4 Bb5:4 | ~C6:8 A5:4 F5:4 | Bb5:3 C6:3 D6:2 G5:4 Bb5:4 | ~G5:6 Bb5:2 Eb6:8 | ~F6:4 D6:4 Bb5:4 F5:4 | ~C6:6 D6:2 C6:4 A5:4 | G5:4 Bb5:4 Eb6:4 G6:4 | ~F6:12 -:4','pump','rock','full',''),
 ('Eb F Dm Gm Eb F Bb Bb','G6:6 F6:2 Eb6:4 Bb5:4 | ~F6:6 Eb6:2 C6:4 A5:4 | F6:4 D6:4 A5:4 D6:4 | ~Bb5:12 D6:4 | G6:6 F6:2 Eb6:4 G6:4 | ~A6:6 G6:2 F6:4 C6:4 | ~Bb5:8 D6:4 F6:4 | ~Bb6:12 -:4','gallop','four','gate',''),
 ('Gm Eb Bb F',None,'disco','four','up','')]),
# ---- duels
('RACE25','ONE ON ONE',5,[
 ('F#m F#m D E',None,'drive','dash','gate',''),
 ('F#m E D C# F#m A D C#','F#5:2 F#5:2 A5:2 F#5:2 C#6:4 A5:4 | E5:2 E5:2 G#5:2 E5:2 B5:4 G#5:4 | D5:2 D5:2 F#5:2 A5:2 D6:4 A5:4 | ~C#6:6 G#5:2 F5:8 | F#5:2 A5:2 C#6:2 F#6:2 E6:4 C#6:4 | ~E6:6 C#6:2 A5:4 E5:4 | F#5:2 A5:2 D6:2 F#6:2 A6:4 F#6:4 | ~F6:4 G#6:4 C#6:8','drive','rock','gate','trill'),
 ('Bm F#m E A Bm F#m G C#','~D6:6 C#6:2 B5:4 F#5:4 | ~A5:6 C#6:2 F#6:8 | G#5:4 B5:4 E6:4 G#6:4 | ~E6:8 C#6:4 A5:4 | ~F#6:6 D6:2 B5:4 D6:4 | ~C#6:8 A5:4 F#5:4 | ~B5:4 D6:4 G6:8 | ~G#6:4 F6:4 C#6:8','gallop','dash','full','')]),
]
