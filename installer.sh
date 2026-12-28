#!/bin/bash
# Prépare travail/ : outils, voix, sculptures, textures. Usage : ./installer.sh 01-oies
set -e
cd "$(dirname "$0")"; EP=${1:?dossier de l episode}; W=travail
mkdir -p $W/voix $W/asr $W/mesh $W/tx
cp -r moteur/* $W/; cp episodes/$EP/* $W/
if ! fc-list | grep -q "Poppins-Bold"; then mkdir -p ~/.fonts; cp polices/*.ttf ~/.fonts/; fc-cache -f; fi
sed -i "s#/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf#$PWD/polices/Poppins-Bold.ttf#" $W/decor.py
pip install --break-system-packages -q kokoro-onnx soundfile sherpa-onnx scikit-image scipy cairocffi opencv-python-headless pillow
cd $W; [ -d node_modules/three ] || npm ci --silent
K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -s voix/voices.bin ] || curl -fsSL -o voix/voices.bin $K/voices-v1.0.bin
[ -s voix/k.onnx ] || curl -fsSL -o voix/k.onnx $K/kokoro-v1.0.onnx
[ -d voix/sherpa-onnx-supertonic-3-tts-int8-2026-05-11 ] || curl -fsSL https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2 | tar xj -C voix
if ! ls asr/*/*encoder* >/dev/null 2>&1; then curl -fsSL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.tar.bz2 | tar xj -C asr; fi
[ -s mesh/l_face.json ] && [ -s mesh/feather.bin ] || for s in marcel leo faces goose decor; do echo "sculpte $s"; python3 $s.py >/dev/null; done
echo PRET
