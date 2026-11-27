import pathlib,subprocess,time
import os
loader=pathlib.Path(os.environ["AZURLUA_LOADER_ROOT"]).resolve()
project=pathlib.Path(__file__).resolve().parents[1]
root=project/'build'/('nofade-tests-'+str(time.time_ns()))
(root/'runtime').mkdir(parents=True);(root/'mods/probe').mkdir(parents=True)
(root/'runtime/bootstrap.lua').write_bytes((loader/'runtime/bootstrap.lua').read_bytes())
(root/'mods/probe/guard.lua').write_bytes((project/'mod/guard.lua').read_bytes())
(root/'mods/probe/mod.ini').write_text('[mod]\napi=azlua1\nid=probe\nname=No-fade regression\nentry=main.lua\nenabled=true\n',encoding='utf8')
(root/'mods/probe/main.lua').write_text("""
local api=require('guard')
return {on_start=function(ctx)
 local function camera(id)
  return {id=id,void_distance=.85,hide_distance=.3,void_start_angle=-38,void_max_angle=-58,
   void_start_angle_mount=-58,void_max_angle_mount=-70,applyCollision=true,void_npc_distance=2,void_npc_angle=-50}
 end
 local game={get=function(o,k)return o[k]end,set=function(o,k,v)o[k]=v end}
 local guard=api.new(game,function(o)return not o.dead end,function(o)return o.id end)
 local a,b=camera(1),camera(2)
 assert(guard.apply({a,b})==2)
 assert(a.void_distance==-1 and a.hide_distance==-2 and a.void_start_angle==-180)
 assert(a.applyCollision==true and a.void_npc_distance==2 and a.void_npc_angle==-50,'NPC/collision state was changed')
 a.void_distance=1.25;guard.apply({a,b})
 assert(a.void_distance==-1)
 b.void_start_angle=-20 -- External writer after our final tick must win at stop.
 guard.restore()
 assert(a.void_distance==1.25 and a.hide_distance==.3 and a.void_start_angle==-38)
 assert(b.void_start_angle==-20 and b.void_max_angle==-58)
 guard.restore() -- idempotent
 local c=camera(3);guard.apply({c});c.dead=true
 local replacement=camera(3);replacement.void_distance=.9
 guard.apply({replacement});guard.restore()
 assert(replacement.void_distance==.9,'Reused Unity instance ID did not preserve new configuration')
 local d=camera(4);guard.apply({d});guard.restore();guard.apply({d});guard.restore()
 assert(d.void_distance==.85,'Re-enable/disable did not restore original threshold')
 ctx.write_state('proof.txt','PASS camera fade thresholds, NPC/collision isolation, latest external value, third-party ownership, destroyed objects, reused IDs, repeated restoration')
end}
""",encoding='utf8')
run=subprocess.run([str(loader/'build/VMFixture.exe'),str(root)],capture_output=True,timeout=8)
assert run.returncode==0,(run.stdout,run.stderr)
proof=root/'state/probe/proof.txt'
assert proof.exists(),(root/'status.json').read_text(encoding='utf8')
print(proof.read_text(encoding='utf8'));print('No-fade test evidence:',root)
