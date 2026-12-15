function widget:GetInfo()
 return {name="FRUIT Machinery",desc="Unit-bound machinery • local audio",author="FRUIT Industries",layer=52,enabled=true}
end
local sp=Spring
local send=sp.FruitScene090
local unpackArgs=unpack or table.unpack
local min,max,sqrt=math.min,math.max,math.sqrt
local budget,cap,live,gain,master=6,0,0,1,1
local enabled,debugging,solo=false,false,false
local group={engine=true,robot=true,hover=true,build=true,factory=true,idle=true}
local names={"engine","robot","hover","build","factory"}
local elapsed,offset,lastFrame,duck,clock=1,0,-1,1,0
local retained,history={},{} 
local info="Off"
local function clear(why)
 if send then cap,live=send() end
 WG.FruitLive=0
 retained,history={},{}
 info=why
end
local function action(_,s)
 if s=="debug" then debugging=not debugging
 elseif s=="off" then enabled=false;clear("Off")
 elseif s=="on" and solo and send then enabled=true
 elseif s=="soft" then gain=.55
 elseif s=="normal" then gain=1
 elseif s=="boost" then gain=1.42
 elseif group[s]~=nil then group[s]=not group[s];sp.Echo("[FRUIT] "..s.." "..tostring(group[s]))
 else sp.Echo("[FRUIT] Solo native audio • on/off/debug/soft/normal/boost/engine/robot/hover/build/factory/idle") end
 sp.Echo("[FRUIT] Machinery "..(enabled and "enabled" or "off").." | capacity "..tostring(cap))
 return true
end
function widget:Initialize()
 widgetHandler:AddAction("fruitaudio",action,nil,"t")
 solo=#sp.GetPlayerList()==1 and not sp.GetSpectatingState() and not sp.IsReplay()
 if not solo or not send then sp.Echo("[FRUIT] Native machinery unavailable or outside solo play.");return end
 local o=sp.GetModOptions() or {}
 local function setting(k,t) return t[tonumber(o["fruit076"..k])] or t[1] end
 gain=setting("machines",{1,0,.55,1.42})
 budget=setting("voices",{6,2,4,8})
 master=setting("volume",{1,0,.55,1.23})
 enabled=gain>0
 if not enabled then gain=1 end
 clear("Ready")
 sp.Echo("[FRUIT 090] Native audio capacity "..tostring(cap).." • budget "..budget)
end
local function kindOf(d)
 local m=d.moveDef
 local md=type(m)=="table" and m.name or type(m)=="string" and m or ""
 local n=(d.name or ""):lower()
 if n:match("^hover") or md:upper():find("HOVER") then return 3 end
 if n:match("^veh") or n:match("^tank") or n:match("^ship") or md:upper():find("TANK") or md:upper():find("BOAT") then return 1 end
 return 2
end
local function dot(v,x,y,z) return v[1]*x+v[2]*y+v[3]*z end
local function scan()
 local frame=sp.GetGameFrame()
 if frame<lastFrame or frame-lastFrame>100 then clear("Time jump") end
 lastFrame=frame
 if #sp.GetPlayerList()~=1 or sp.GetSpectatingState() then solo=false;enabled=false;clear("Solo only");return end
 if WG.FRUIT_Spatial==false or master==0 then clear("Muted");return end
 local cx,cy,cz=sp.GetCameraPosition()
 if cy-sp.GetGroundHeight(cx,cz)>3500 then clear("Strategic zoom");return end
 local camera=sp.GetCameraVectors()
 local ids=sp.GetVisibleUnits(-1,nil,false) or {}
 local visible={}
 for i=1,#ids do visible[ids[i]]=true end
 local list,seen,nextHistory={}, {}, {}
 local function consider(id)
  if not visible[id] or seen[id] then return end
  seen[id]=true
  local def=sp.GetUnitDefID(id)
  local d=def and UnitDefs[def]
  if not d or sp.GetUnitTransporter(id) or sp.GetUnitIsDead(id) then return end
  local x,y,z=sp.GetUnitPosition(id)
  if not x then return end
  x,y,z=x-cx,y-cy,z-cz
  local dist=max(1,sqrt(x*x+y*y+z*z))
  if dist>3400 then return end
  local _,_,_,_,p=sp.GetUnitHealth(id)
  if not p then return end
  local k,rpm,weight
  if p<1 then
   local prev=history[id]
   local untilTime=prev and prev.def==def and prev.untilTime or 0
   if prev and prev.def==def and p>prev.p then untilTime=clock+.24 end
   nextHistory[id]={def=def,p=p,untilTime=untilTime}
   if untilTime<=clock then return end
   k,rpm,weight=4,.63,1.04
  elseif d.isFactory then
   local busy=sp.GetUnitIsBuilding(id)
   if not busy and (not group.idle or dist>1650) then return end
   k,rpm,weight=5,busy and .65 or .12,busy and .62 or .22
  elseif not d.canFly and not d.isBuilding and (d.speed or 0)>0 then
   local vx,vy,vz=sp.GetUnitVelocity(id)
   if not vx then return end
   rpm=min(1,sqrt(vx*vx+vz*vz)*(Game.gameSpeed or 30)/max(d.speed,1))
   if rpm<.035 then
    if not group.idle or dist>1800 then return end
    rpm=0
   end
   k=kindOf(d)
   weight=.32+.68*min(1,rpm*3)
  else return end
  if not group[names[k]] then return end
  local falloff=(1/(1+(dist/1360)^2))*min(1,(3400-dist)/950)
  local score=weight*falloff*(retained[id] and 1.28 or 1)*(sp.IsUnitSelected(id) and 2 or 1)
  x,y,z=x/dist,y/dist,z/dist
  list[#list+1]={id,k,dot(camera.right,x,y,z),dot(camera.up,x,y,z),dot(camera.forward,x,y,z),weight*falloff,rpm,score}
 end
 for id in pairs(retained) do consider(id) end
 local selected=sp.GetSelectedUnits() or {}
 for i=1,min(16,#selected) do consider(selected[i]) end
 for i=1,min(96,#ids) do consider(ids[1+(offset+i-1)%#ids]) end
 if #ids>96 then offset=(offset+96)%#ids end
 for id,h in pairs(history) do if visible[id] and not seen[id] then nextHistory[id]=h end end
 history=nextHistory
 table.sort(list,function(a,b)if a[8]==b[8] then return a[1]<b[1] end return a[8]>b[8] end)
 local n=min(budget,cap or 0,#list)
 local out={}
 retained={}
 duck=WG.FRUIT_AudioQuiet and .29 or min(1,duck+.09)
 local mix=.39*gain*master*duck/sqrt(1+max(0,n-1)*.52)
 for i=1,n do
  local a=list[i]
  retained[a[1]]=true
  a[6]=a[6]*mix
  for j=1,7 do out[#out+1]=a[j] end
 end
 cap,live=send(unpackArgs(out))
 WG.FruitLive=live or 0
 info=n>0 and (names[list[1][2]].." #"..list[1][1]) or "Scanning"
end
function widget:Update(dt)
 if not enabled then return end
 local _,_,paused=sp.GetGameSpeed()
 if paused then if info~="Paused" then clear("Paused") end;return end
 elapsed=elapsed+dt;clock=clock+dt
 if elapsed<.08 then return end
 elapsed=0
 local ok,err=pcall(scan)
 if not ok then enabled=false;clear("Error");sp.Echo("[FRUIT] Audio disabled "..tostring(err)) end
end
function widget:UnitDestroyed(id) history[id]=nil;retained[id]=nil;elapsed=1 end
function widget:UnitLeftLos(id) history[id]=nil;retained[id]=nil;elapsed=1 end
function widget:DrawScreen()
 if debugging and not sp.IsGUIHidden() then
  local w,h=gl.GetViewSizes()
  gl.Text("Machinery  "..tostring(live).."/"..min(cap or 0,budget).."   "..info,w-20,h*.46,15,"or")
 end
end
function widget:GameOver() enabled=false;clear("Ended") end
function widget:Shutdown() clear("Off");widgetHandler:RemoveAction("fruitaudio") end
