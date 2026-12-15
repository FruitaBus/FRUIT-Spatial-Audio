// Unsynced. Accept a bounded snapshot, never arbitrary filenames or AL handles.
#pragma once
#include "Scene.h"
namespace Fruit {
static int Submit(lua_State* L) {
    if (CLuaHandle::GetHandleSynced(L)) return 0;
    const int count=lua_gettop(L);
    if (count>56 || count%7) return 0;
    Scene next;
    for (int i=1;i<=count;i+=7) {
        float f[7];
        for (int j=0;j<7;++j) {
            f[j]=luaL_checkfloat(L,i+j);
            if (!std::isfinite(f[j])) return 0;
        }
        if (f[0]<0 || f[0]>16777215 || f[1]<1 || f[1]>5) return 0;
        Emitter e;
        e.id=int(f[0]);e.kind=int(f[1]);
        for(int j=0;j<next.n;++j) if(next.units[j].id==e.id) return 0;
        e.right=bound(f[2],-1,1);e.up=bound(f[3],-1,1);e.front=bound(f[4],-1,1);
        e.gain=bound(f[5],0,.48f);e.rpm=bound(f[6],0,1);
        next.units[next.n++]=e;
    }
    bus().send(next);
    lua_pushinteger(L,bus().capacity.load());
    lua_pushinteger(L,bus().live.load());
    return 2;
}
}
