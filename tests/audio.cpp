// OpenAL Soft loopback test using only the small ABI subset needed here.
#include <cassert>
#include <cstdio>
#include <vector>
#include <cmath>
#include <thread>
using ALuint=unsigned;
enum {AL_NO_ERROR=0,AL_TRUE=1,AL_SOURCE_RELATIVE=0x202,AL_PITCH=0x1003,AL_POSITION=0x1004,AL_LOOPING=0x1007,AL_BUFFER=0x1009,AL_GAIN=0x100A,AL_ROLLOFF_FACTOR=0x1021,AL_SEC_OFFSET=0x1024,AL_FORMAT_MONO16=0x1101};
extern "C" {
void* alcLoopbackOpenDeviceSOFT(const char*);
void* alcCreateContext(void*,const int*);
char alcMakeContextCurrent(void*);
void alcRenderSamplesSOFT(void*,void*,int);
void alcDestroyContext(void*);
char alcCloseDevice(void*);
int alGetError();
void alSourceStop(unsigned);
void alSourcePlay(unsigned);
void alSourcei(unsigned,int,int);
void alSourcef(unsigned,int,float);
void alSource3f(unsigned,int,float,float,float);
void alGenSources(int,unsigned*);
void alDeleteSources(int,const unsigned*);
void alGenBuffers(int,unsigned*);
void alDeleteBuffers(int,const unsigned*);
void alBufferData(unsigned,int,const void*,int,int);
}
#include "Mixer.h"
using namespace Fruit;
int main(){
 void* dev=alcLoopbackOpenDeviceSOFT(nullptr);
 assert(dev);
 int attrs[]={0x1007,44100,0x1990,0x1501,0x1991,0x1402,0};
 auto ctx=alcCreateContext(dev,attrs);
 assert(ctx && alcMakeContextCurrent(ctx));
 mixer.init(8);assert(bus().capacity==8);
 Scene frame;frame.n=1;
 frame.units[0]={13,1,-1,0,.2f,.4f,1};
 FILE* fp=fopen("pass.raw","wb");
 for(int k=0;k<180;k++){
   frame.units[0].right=-1.f+2.f*k/179;
   frame.units[0].rpm=std::min(1.f,k/45.f);
   bus().send(frame);mixer.tick(1);
   short buf[2940];alcRenderSamplesSOFT(dev,buf,1470);
   fwrite(buf,sizeof(buf),1,fp);
   double left=0,right=0;
   for(int j=0;j<2940;j+=2){left+=double(buf[j])*buf[j];right+=double(buf[j+1])*buf[j+1];}
   if(k==20||k==158)printf("frame %d RMS left %.1f right %.1f\n",k,sqrt(left/1470),sqrt(right/1470));
   if(k==20)assert(left>right*3);
   if(k==158)assert(right>left*3);
   assert(alGetError()==0);
 }
 for(int kind=2;kind<=5;++kind){
   for(int k=0;k<108;k++){
      float x=k/107.f;
      frame.units[0]={kind+21,kind,kind%2?x*2-1:1-x*2,.04f,.6f,.37f*std::min(1.f,(1-x)*9),.48f+.33f*std::sin(x*3.14159f)};
      bus().send(frame);mixer.tick(1);
      short buf[2940];alcRenderSamplesSOFT(dev,buf,1470);fwrite(buf,sizeof(buf),1,fp);
   }
 }
 fclose(fp);
 frame.n=8;
 for(int j=0;j<8;j++)frame.units[j]={j,j%5+1,.1f,0,1,.2f,.6f};
 for(int i=0;i<1000;i++){
   std::swap(frame.units[i%8],frame.units[(i+1)%8]);bus().send(frame);mixer.tick(.7f);
   assert(bus().live==8 && alGetError()==0);
 }
 std::this_thread::sleep_for(std::chrono::milliseconds(410));mixer.tick(1);assert(bus().live==0);
 mixer.close();assert(bus().capacity==0 && alGetError()==0);
 mixer.init(2);bus().send(frame);mixer.tick(1);assert(bus().live==2);
 bus().send(Scene{});mixer.tick(1);assert(bus().live==0);
 mixer.close();assert(alGetError()==0);
 alcMakeContextCurrent(nullptr);alcDestroyContext(ctx);alcCloseDevice(dev);
 puts("OpenAL real loopback PASS");
}
