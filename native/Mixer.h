// All OpenAL calls stay on Recoil's sound thread under its audio lock.
#include <algorithm>
#pragma once
#include "Scene.h"
#include "Bank.h"
namespace Fruit {
struct Voice {
    ALuint source[2]{};
    Emitter e;
    float speed=0,level=0;
    bool wanted=false;
    void stop() {
        if(e.id<0)return;
        for(auto s:source) {alSourceStop(s);alSourcei(s,AL_BUFFER,0);}
        e=Emitter{};level=speed=0;
    }
    void start(Emitter t,const ALuint* buffers) {
        e=t;speed=t.rpm;level=0;
        for(int j=0;j<2;++j){
            auto s=source[j];
            alSourcei(s,AL_BUFFER,buffers[j?t.kind:0]);
            alSourcei(s,AL_LOOPING,AL_TRUE);
            alSourcei(s,AL_SOURCE_RELATIVE,AL_TRUE);
            alSourcef(s,AL_ROLLOFF_FACTOR,0);
            alSourcef(s,AL_GAIN,0);
            alSourcef(s,AL_SEC_OFFSET,float((t.id*37+j*23)%197)*.01f);
            alSourcePlay(s);
        }
    }
    void step(Emitter t,float volume){
        speed+=.22f*(t.rpm-speed);
        level+=.36f*(t.gain-level);
        e.right+=.55f*(t.right-e.right);e.front+=.55f*(t.front-e.front);e.up+=.55f*(t.up-e.up);
        const float blend=t.kind>=4?1.f:bound(speed*2.8f,0,1);
        const float tune=.96f+.01f*(e.id%9);
        for(int j=0;j<2;++j){
            auto s=source[j];
            alSource3f(s,AL_POSITION,e.right,e.up,-e.front);
            alSourcef(s,AL_PITCH,tune*(j?.80f+.48f*speed:.86f+.18f*speed));
            alSourcef(s,AL_GAIN,volume*level*(j?std::sqrt(blend):.64f*std::sqrt(1.f-blend)));
        }
    }
};
struct Mixer {
    Voice voices[8]{};
    ALuint buffers[6]{};
    int cap=0;
    void close() {
        for(int i=0;i<cap;++i) {
            voices[i].stop();
            alDeleteSources(2,voices[i].source);
            voices[i]=Voice{};
        }
        if(buffers[0])alDeleteBuffers(6,buffers);
        for(auto& b:buffers)b=0;
        cap=0;bus().capacity=0;bus().live=0;bus().send(Scene{});
    }
    void init(int maxVoices){
        if(maxVoices<=0)return;
        alGenBuffers(6,buffers);
        if(alGetError()!=AL_NO_ERROR){close();return;}
        for(int k=0;k<6;++k)
            alBufferData(buffers[k],AL_FORMAT_MONO16,pcm[k],sizeof(pcm[k]),22050);
        if(alGetError()!=AL_NO_ERROR){close();return;}
        for(int i=0;i<maxVoices && i<8;++i){
            alGenSources(2,voices[i].source);
            if(alGetError()!=AL_NO_ERROR)break;
            ++cap;
        }
        bus().capacity=cap;
    }
    void tick(float volume){
        if(!cap)return;
        auto frame=bus().read();
        if(Clock::now()-frame.time>std::chrono::milliseconds(380))frame.n=0;
        for(int i=0;i<cap;++i)voices[i].wanted=false;
        int match[8]={};
        int n=frame.n<cap?frame.n:cap;
        for(int j=0;j<n;++j){
            const auto& t=frame.units[j];
            for(int i=0;i<cap;++i)
                if(voices[i].e.id==t.id && voices[i].e.kind==t.kind){
                    match[j]=i+1;voices[i].wanted=true;break;
                }
        }
        for(int i=0;i<cap;++i)if(!voices[i].wanted)voices[i].stop();
        for(int j=0;j<n;++j){
            if(!match[j])for(int i=0;i<cap;++i)if(voices[i].e.id<0){
                voices[i].start(frame.units[j],buffers);
                match[j]=i+1;break;
            }
            if(match[j])voices[match[j]-1].step(frame.units[j],volume);
        }
        bus().live=n;
    }
};
static Mixer mixer;
}
