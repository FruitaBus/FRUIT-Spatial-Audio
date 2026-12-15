#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
python3 prepare.py
"${LUA:-lua5.4}" tests/widget.lua
g++ -std=c++17 -I native tests/binding.cpp -l:liblua5.4.so.0 -o build/binding
build/binding
g++ -std=c++17 -I native -I build tests/audio.cpp -l:libopenal.so.1 -pthread -o build/audio
(cd build && ./audio)
