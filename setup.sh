#!/usr/bin/env bash
# Fetches everything the renderer needs: Python packages, voice and speech-check models, fonts.
# Needs: python3, curl, tar, unzip, ffmpeg. Linux also needs libegl1 libgl1 libgles2 (apt).
set -euo pipefail
cd "$(dirname "$0")"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
npm_get() { # name version dir
  mkdir -p "$T/$3"
  curl -fsSL "https://registry.npmjs.org/$1/-/${1##*/}-$2.tgz" | tar xz -C "$T/$3" --strip-components=1
}
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt

mkdir -p models/voices models/whisper assets/fonts
# Kokoro-82M, 8-bit (Apache-2.0)
npm_get kokoro-q8-shards 1.0.0 kq8; cat "$T"/kq8/kokoro-q8.part{0,1,2,3,4,5}.bin > models/kokoro.onnx
# the same model at full precision, used by lasttrain/
curl -fsSL -o models/kokoro-full.onnx https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/onnx/model.onnx
npm_get kokoro-js 1.2.1 kjs; cp "$T"/kjs/voices/z*.bin models/voices/
.venv/bin/pip download -q --no-deps kokoro-onnx==0.6.1 -d "$T/ko"; unzip -p "$T"/ko/*.whl kokoro_onnx/config.json > models/kokoro_config.json
# Whisper small, int8 (MIT): only used by engine.qa_voice
for i in 0 1 2 3; do npm_get "@skillninja/shortmovie-telop-model-p$i" 1.0.0 "w$i"; done
cat "$T"/w0/model.bin.part0 "$T"/w1/model.bin.part1 "$T"/w2/model.bin.part2 "$T"/w3/model.bin.part3 > models/whisper/model.bin
cp "$T"/w0/{tokenizer,config,preprocessor_config,vocabulary}.json models/whisper/
echo "fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478  models/kokoro.onnx
8fbea51ea711f2af382e88c833d9e288c6dc82ce5e98421ea61c058ce21a34cb  models/kokoro-full.onnx
ca732cb1379efc49417d028465f543d83a39de2c61f3027678de103dc404ce73  models/whisper/model.bin" | sha256sum -c -
# Fonts (SIL Open Font License)
font() { npm_get "@expo-google-fonts/$1" "$2" "$1"; shift 2; for f in "$@"; do find "$T" -name "$f.ttf" -exec cp {} assets/fonts/ \; ; done; }
font noto-sans-sc 0.4.4 NotoSansSC_300Light NotoSansSC_400Regular NotoSansSC_500Medium NotoSansSC_700Bold NotoSansSC_900Black
font noto-serif-sc 0.4.4 NotoSerifSC_600SemiBold NotoSerifSC_900Black
font ma-shan-zheng 0.4.3 MaShanZheng_400Regular
font jetbrains-mono 0.4.1 JetBrainsMono_500Medium
echo "Ready. Try: .venv/bin/python -m engine.film 1"
