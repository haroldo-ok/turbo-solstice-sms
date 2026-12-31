SDCC=sdcc -mz80 --opt-code-size --max-allocs-per-node 50000 -Isrc -Ibuild
OBJ=build/crt0.rel build/data.rel build/engine.rel build/track.rel build/view.rel build/scene.rel build/uilib.rel build/race.rel build/drive1.rel build/ui.rel build/ui2.rel build/extra.rel
all: build/solstice.sms
build/data.h build/data.c build/banks.bin: tools/gen.py tools/music.py tools/songs2.py tools/marks.py tools/stages.py tools/car3d.py tools/pics.py tools/basetimes.json
	python3 tools/gen.py build
build/crt0.rel: src/crt0.s
	sdasz80 -l -o $@ $<
build/%.rel: src/%.c src/mr.h build/data.h
	$(SDCC) -c $< -o $@
build/track.rel build/ui2.rel build/extra.rel: build/%.rel: src/%.c src/mr.h src/ui.h build/data.h
	$(SDCC) --codeseg XTRA --constseg XTRA -c $< -o $@
build/ui.rel: src/ui.c src/mr.h src/ui.h build/data.h
	$(SDCC) --codeseg UI --constseg UI -c $< -o $@
build/drive1.rel: src/drive1.c src/drive.h src/mr.h build/data.h
	sdcc -mz80 --codeseg UI --constseg UI --opt-code-speed --max-allocs-per-node 40000 -Isrc -Ibuild -c $< -o $@
build/race.rel: src/race.c src/drive.h src/mr.h build/data.h
	sdcc -mz80 --codeseg RACE --constseg RACE --opt-code-speed --max-allocs-per-node 40000 -Isrc -Ibuild -c $< -o $@
build/scene.rel: src/scene.c src/mr.h build/data.h
	sdcc -mz80 --opt-code-speed --max-allocs-per-node 40000 -Isrc -Ibuild -c $< -o $@
build/view.rel: src/view.c src/drawview.h src/mr.h build/data.h
	sdcc -mz80 --codeseg RACE --constseg RACE --opt-code-speed --max-allocs-per-node 40000 -Isrc -Ibuild -c $< -o $@
build/data.rel: build/data.c
	$(SDCC) -c $< -o $@
build/solstice.sms: $(OBJ) build/banks.bin tools/link.py
	$(SDCC) -Wl-u --no-std-crt0 --data-loc 0xC900 --code-loc 0x0140 -Wl-b_RACE=0x14000 -Wl-b_UI=0x24000 -Wl-b_XTRA=0x34000 -o build/game.ihx $(OBJ)
	python3 tools/link.py build/game.ihx build/banks.bin $@
clean:
	rm -rf build/*
