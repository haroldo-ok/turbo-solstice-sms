#!/bin/bash
# run.sh outdir players stage tail [dial=value...]
export PATH=$HOME/.devkitsms/bin:$PATH
mkdir -p shots/$1; sed "s#@#shots/$1/a#" $4 > /tmp/tail_$1
python3 tools/t.py $2 $3 /tmp/tail_$1 "${@:5}" >/tmp/t_$1.txt; smstest build/solstice.sms /tmp/t_$1.txt | grep -v -E "poke|screens|prof|cgst|^rom|symbols"
ls shots/$1/*.ppm >/dev/null 2>&1 && python3 tools/sheet.py shots/$1.png shots/$1/*.ppm
