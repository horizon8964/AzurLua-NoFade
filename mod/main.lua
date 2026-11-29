local mod={manages_status=true}
local guard,dormGuard,managerType,worldType,unityType,state,probeElapsed
local function report(ctx,value,message)
 if state~=value then state=value;ctx.report(value,message);ctx.log(message) end
end
function mod.on_start(ctx)
 guard=nil;dormGuard=nil;managerType=nil;worldType=nil;unityType=nil;probeElapsed=0
 state=nil;report(ctx,'waiting_world','等待大世界相机就绪')
end
function mod.on_tick(ctx,dt)
 local g=ctx.game
 if not guard then
  probeElapsed=probeElapsed+math.min(dt,1);if probeElapsed<.5 then return end;probeElapsed=0
  if ctx.world_ready and not ctx.world_ready()then return end
  worldType=worldType or g.find('Lens.Gameplay.Modules.Azur','AzurWorld')
  managerType=managerType or g.find('Lens.Framework.Managers','CameraManager')
  unityType=unityType or g.find('UnityEngine','Object')
  if not worldType or not managerType or not unityType then return end
  local alive=function(object)return object~=nil and g.invoke(unityType,'op_Implicit',{'UnityEngine.Object'},object)==true end
  local identity=function(object)return g.invoke(object,'GetInstanceID',{})end
  guard=require('guard').new(g,alive,identity)
  dormGuard=require('dorm').new(g,alive,identity)
 end
 if not g.invoke(worldType,'get_WorldCreated',{}) then dormGuard.restore();guard.restore();report(ctx,'waiting_world','等待大世界相机就绪');return end
 local world=g.invoke(worldType,'get_Instance',{})
 if not world or not g.invoke(world,'get_inGame',{}) then dormGuard.restore();guard.restore();report(ctx,'waiting_world','等待大世界相机就绪');return end
 local manager=g.get(managerType,'p_instance')
 if not manager then return end
 local targets={}
 local main=g.get(manager,'m_CameraCollider')
 if main then targets[#targets+1]=main end
 local tactics=g.get(manager,'m_currentTactics')
 if tactics then local collider=g.get(tactics,'collider');if collider then targets[#targets+1]=collider end end
 local homeDorm=g.invoke(worldType,'get_HomeDormMgr',{})
 local inDorm=homeDorm~=nil and g.invoke(homeDorm,'get_IsInDorm',{})==true
 dormGuard.apply(targets,inDorm)
 if guard.apply(targets)>0 then report(ctx,'active','反虚化已开启：自机与宿舍人物保持显示') end
end
function mod.on_stop(ctx)
 if dormGuard then dormGuard.restore() end
 if guard then guard.restore() end
 guard=nil;dormGuard=nil;state=nil;ctx.log('反虚化已关闭，原始相机参数已还原');return true
end
return mod
