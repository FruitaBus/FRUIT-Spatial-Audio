// FRUIT Industries | GPL-2.0-or-later
#pragma once
#include <array>
#include <chrono>
#include <cmath>
#include <mutex>
#include <atomic>
namespace Fruit {
using Clock=std::chrono::steady_clock;
struct Emitter {
    int id=-1,kind=0;
    float right=0,up=0,front=0,gain=0,rpm=0;
};
struct Scene {
    std::array<Emitter,8> units{};
    int n=0;
    Clock::time_point time{};
};
struct Mailbox {
    std::mutex lock;
    Scene frame;
    std::atomic<int> capacity{0},live{0};
    void send(Scene next) {
        next.time=Clock::now();
        std::lock_guard<std::mutex> guard(lock);
        frame=next;
    }
    Scene read() {
        std::lock_guard<std::mutex> guard(lock);
        return frame;
    }
};
inline Mailbox& bus() {static Mailbox mailbox;return mailbox;}
inline float bound(float v,float lo,float hi) {
    return !(v>=lo) ? lo : (v>hi?hi:v);
}
}
