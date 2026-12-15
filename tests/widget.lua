local now=0
local ids,units,hidden,scene,action,paused,players={},{},{},{},nil,false,{1}
Game={gameSpeed=30}
WG={}
widget={}
widgetHandler={AddAction=function(_,_,f) action=f end,RemoveAction=function()end}
UnitDefs={{name="vehraid",speed=60},{name="cloakraid",speed=90},{name="hoverraid",speed=150},{isFactory=true,isBuilding=true},{isBuilding=true}}
Spring={
 GetGameSpeed=function()return 1,1,paused end,GetPlayerList=function()return players end,
 IsReplay=function()return false end,GetSpectatingState=function()return false end,
 GetModOptions=function()return {fruit076voices="4"} end,GetGameFrame=function()return math.floor(now*30) end,
 GetCameraPosition=function()return 0,400,0 end,GetGroundHeight=function()return 0 end,
 GetCameraVectors=function()return {right={1,0,0},up={0,1,0},forward={0,0,1}}end,
 GetVisibleUnits=function() return ids end,GetSelectedUnits=function()return {300}end,
 IsUnitSelected=function(i)return i==300 end,GetUnitDefID=function(i)assert(not hidden[i]);return units[i].def end,
 GetUnitHealth=function(i)return 100,100,0,0,units[i].p end,
 GetUnitPosition=function(i)return units[i].x,0,200 end,
 GetUnitVelocity=function(i)return units[i].v,0,0 end,GetUnitIsBuilding=function(i)return units[i].build end,
 GetUnitIsDead=function()return false end,GetUnitTransporter=function(i)return units[i].trans end,
 Echo=function(a)assert(not a:find("disabled"),a) end,
 FruitScene090=function(...) scene={...};return 8,#scene/7 end
}
local function step() now=now+.1;widget:Update(.1) end
dofile("machinery.lua")
widget:Initialize()
units[1]={def=1,x=-200,v=2,p=1};ids={1};step();assert(scene[1]==1 and scene[3]<0 and scene[7]==1)
units[1].x=250;units[1].v=0;step();assert(scene[3]>0 and scene[7]==0)
units[1].trans=2;step();assert(#scene==0)
units[1].trans=nil;units[1].def=4;step();assert(scene[2]==5)
units[1].p=.4;step();assert(#scene==0)
units[1].p=.45;step();assert(scene[2]==4)
step();step();step();assert(#scene==0)
for i=1,300 do ids[i]=i;units[i]={def=1+i%3,v=2,x=30,p=1} end
step();assert(#scene==56 and scene[1]==300)
hidden[300]=true;ids[300]=nil;step();assert(#scene==56)
local gain=scene[6];WG.FRUIT_AudioQuiet=true;step();assert(scene[6]<gain)
paused=true;step();assert(#scene==0)
paused=false;step();assert(#scene>0)
action(nil,"off");step();assert(#scene==0)
action(nil,"on");step();assert(#scene>0)
WG.FRUIT_Spatial=false;step();assert(#scene==0)
WG.FRUIT_Spatial=true;players={1,2};step();assert(#scene==0)
widget:Shutdown()
print("Motion, idle, transport, construction, factory, visibility, 300 units, thunder, pause, off and solo guard PASS")
players={1}
Spring.FruitScene090=nil
widget={}
dofile("machinery.lua")
widget:Initialize()
action(nil,"on")
widget:Update(.2)
assert(WG.FruitLive==0)
widget:Shutdown()
print("Missing native API fallback PASS")
