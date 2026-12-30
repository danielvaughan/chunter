#!/bin/sh
# run.sh TAPE: open a tape in Fuse, as a Spectrum 128. FUSE can say where Fuse is.
tape="$1"
for fuse in "$FUSE" fuse-gtk fuse-sdl fuse; do
    if [ -n "$fuse" ] && command -v "$fuse" >/dev/null 2>&1; then
        echo "Opening it in Fuse. At the menu, press ENTER for Tape Loader. When the robot's there, press a number from 1 to 6, or type a start and press ENTER."
        echo "If Fuse says it can't find a ROM: sudo apt install spectrum-roms (Ubuntu and Debian keep them apart)."
        exec "$fuse" --machine 128 --auto-load --tape "$tape"
    fi
done
if [ "$(uname)" = Darwin ] && open -Ra Fuse 2>/dev/null; then
    echo "Opening it in Fuse. Choose Machine, then Spectrum 128, if it isn't one already. Then Tape Loader."
    exec open -a Fuse "$tape"
fi
cat <<'TEXT'
I can't find Fuse. It's a free program that pretends to be a Spectrum.
  Ubuntu or Debian:  sudo apt install fuse-emulator-gtk spectrum-roms
  Fedora:            sudo dnf install fuse-emulator
  a Mac or Windows:  https://fuse-emulator.sourceforge.net/
Then try make run again. If it's somewhere odd: make run FUSE=/where/it/is
Or play it on a web page: https://danielvaughan.com/joos-portfolio/play/tape.html?chunter
Or with no Spectrum at all: make say START="The moon"
TEXT
exit 1
