from pathlib import Path
import subprocess,time
import os
p=Path(__file__).resolve().parents[1]
loader=Path(os.environ['AZURLUA_LOADER_ROOT']).resolve()
root=p/'build'/('nofade-dorm-tests-'+str(time.time_ns()))
(root/'runtime').mkdir(parents=True);folder=root/'mods/probe';folder.mkdir(parents=True)
(root/'runtime/bootstrap.lua').write_bytes((loader/'runtime/bootstrap.lua').read_bytes())
for name in ['guard.lua','dorm.lua']:(folder/name).write_bytes((p/'mod'/name).read_bytes())
(folder/'production.lua').write_bytes((p/'mod/main.lua').read_bytes())
(folder/'mod.ini').write_text('[mod]\napi=azlua1\nid=probe\nentry=main.lua\nenabled=true\n')
(folder/'main.lua').write_text(r'''
local function collider(id,bits)
 return {id=id,collideNpcLayer={bits=bits},void_distance=.85,hide_distance=.3,void_start_angle=-38,void_max_angle=-58,
 void_start_angle_mount=-58,void_max_angle_mount=-70,applyCollision=true,collideAgainst=1234,void_npc_distance=2,void_npc_angle=-50}
end
local a,b=collider(1,8192),collider(2,4096)
local activeWorld,inGame,inDorm=true,true,false
local world,home,manager={},{},{m_CameraCollider=a,m_currentTactics={collider=b}}
local game={}
function game.find(ns,name)return name end
function game.get(o,k)
 local value=assert(o[k],'Missing field '..k)
 if k=='collideNpcLayer'then return {bits=value.bits}end
 return value
end
function game.set(o,k,v)o[k]=k=='collideNpcLayer'and{bits=v.bits}or v end
function game.invoke(o,name,sig,...)
 local value=...
 if o=='Object'and name=='op_Implicit'then return value and not value.dead end
 if o=='LayerMask'and name=='op_Implicit'then
  if sig[1]=='System.Int32' then return {bits=value}end
  assert(sig[1]=='UnityEngine.LayerMask');return value.bits
 end
 if o=='AzurWorld'then
  if name=='get_WorldCreated'then return activeWorld end
  if name=='get_Instance'then return world end
  if name=='get_HomeDormMgr'then return home end
 end
 if o==world and name=='get_inGame'then return inGame end
 if o==home and name=='get_IsInDorm'then return inDorm end
 if name=='GetInstanceID'then return o.id end
 error('Unexpected invocation '..tostring(o)..' '..name)
end
local baseGet=game.get
function game.get(o,k)if o=='CameraManager'and k=='p_instance'then return manager end;return baseGet(o,k)end
return{on_start=function(ctx)
 local main=require('production')
 local fake={game=game,world_ready=function()return true end,report=function()end,log=function()end}
 main.on_start(fake);main.on_tick(fake,.5)
 assert(a.void_distance==-1 and a.hide_distance==-2)
 assert(a.collideNpcLayer.bits==8192 and b.collideNpcLayer.bits==4096,'World NPC masks changed outside dorm')
 inDorm=true;main.on_tick(fake,.1)
 assert(a.collideNpcLayer.bits==0 and b.collideNpcLayer.bits==0,'Dorm NPC fade query not disabled')
 assert(a.applyCollision and a.collideAgainst==1234 and a.void_npc_distance==2 and a.void_npc_angle==-50,'Physical camera/other NPC thresholds changed')
 for i=1,5 do main.on_tick(fake,.1)end
 inDorm=false;main.on_tick(fake,.1)
 assert(a.collideNpcLayer.bits==8192 and b.collideNpcLayer.bits==4096,'Freshly boxed LayerMask lost the original mask')
 inDorm=true;main.on_tick(fake,.1);a.collideNpcLayer={bits=16384};main.on_tick(fake,.1)
 b.collideNpcLayer={bits=32768};inDorm=false;main.on_tick(fake,.1)
 assert(a.collideNpcLayer.bits==16384 and b.collideNpcLayer.bits==32768,'Latest native or third-party values not preserved')
 inDorm=true;main.on_tick(fake,.1);activeWorld=false;main.on_tick(fake,.1)
 assert(a.collideNpcLayer.bits==16384 and a.void_distance==.85,'World teardown did not restore both guards')
 activeWorld=true;main.on_tick(fake,.1);assert(a.collideNpcLayer.bits==0)
 a.dead=true;local replacement=collider(1,2048);manager.m_CameraCollider=replacement;main.on_tick(fake,.1)
 assert(replacement.collideNpcLayer.bits==0)
 main.on_stop(fake)
 assert(replacement.collideNpcLayer.bits==2048 and replacement.void_distance==.85,'Recycled camera ID or stop restoration failed')
 assert(b.collideNpcLayer.bits==32768)
 main.on_start(fake);main.on_tick(fake,.5);main.on_stop(fake)
 assert(replacement.collideNpcLayer.bits==2048 and replacement.void_distance==.85,'Repeated enable/disable failed')
 ctx.write_state('proof.txt','PASS dorm entry/exit; world NPC isolation; physical collision preserved; fresh boxed masks; latest native values; external ownership; world teardown; recycled camera IDs; repeated enable/disable')
end}
''',encoding='utf-8')
r=subprocess.run([str(loader/'build/VMFixture.exe'),str(root)],capture_output=True,timeout=10)
assert r.returncode==0,r.stderr
proof=root/'state/probe/proof.txt';assert proof.exists(),(root/'status.json').read_text(encoding='utf-8')
print(proof.read_text(encoding='utf-8'));print('Evidence:',root)
