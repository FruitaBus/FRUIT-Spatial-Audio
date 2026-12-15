// Host-side binding and bounded input test with the Lua 5.4 C ABI.
#include <cassert>
struct lua_State;
extern "C" {
lua_State* luaL_newstate();
int lua_checkstack(lua_State*,int);
void lua_close(lua_State*);
void lua_pushinteger(lua_State*,long long);
void lua_pushnumber(lua_State*,double);
int lua_gettop(lua_State*);
void lua_settop(lua_State*,int);
double luaL_checknumber(lua_State*,int);
}
static bool synced=false;
struct CLuaHandle {static bool GetHandleSynced(lua_State*) {return synced;}};
#define luaL_checkfloat(L,i) float(luaL_checknumber(L,i))
#include "Binding.h"
int main() {
 auto* L=luaL_newstate();assert(lua_checkstack(L,90));
 using namespace Fruit;
 bus().capacity=8;
 for(double x:{12.,3.,1.,5.,-2.,7.,3.})lua_pushnumber(L,x);
 synced=true;assert(Submit(L)==0 && bus().read().n==0);
 synced=false;assert(Submit(L)==2);
 auto f=bus().read();assert(f.n==1 && f.units[0].id==12 && f.units[0].gain==.48f && f.units[0].up==1 && f.units[0].rpm==1);
 lua_settop(L,0);
 for(int j=0;j<57;++j)lua_pushnumber(L,1);
 assert(Submit(L)==0);lua_settop(L,14);assert(Submit(L)==0);
 lua_settop(L,0);assert(Submit(L)==2 && bus().read().n==0);
 lua_close(L);
}
