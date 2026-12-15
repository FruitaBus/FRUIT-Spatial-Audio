cmake_minimum_required(VERSION 3.16)
project(FruitAudioChecks LANGUAGES CXX)
# Compile both harnesses without linking against platform-dependent ABI stubs.
add_library(audio_checks OBJECT tests/audio.cpp tests/binding.cpp)
target_compile_features(audio_checks PRIVATE cxx_std_17)
target_include_directories(audio_checks PRIVATE native build)
