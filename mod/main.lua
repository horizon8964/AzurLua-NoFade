local mod={manages_status=true}
local guard,managerType,worldType,unityType,state,probeElapsed
local function report(ctx,value,message)
 if state~=value then state=value;ctx.report(value,message);ctx.log(message) end
end
function mod.on_start(ctx)
 guard=nil;managerType=nil;worldType=nil;unityType=nil;probeElapsed=0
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
  guard=require('guard').new(g,function(object)return object~=nil and g.invoke(unityType,'op_Implicit',{'UnityEngine.Object'},object)==true end,
   function(object)return g.invoke(object,'GetInstanceID',{})end)
 end
 if not g.invoke(worldType,'get_WorldCreated',{}) then guard.restore();report(ctx,'waiting_world','等待大世界相机就绪');return end
 local world=g.invoke(worldType,'get_Instance',{})
 if not world or not g.invoke(world,'get_inGame',{}) then guard.restore();report(ctx,'waiting_world','等待大世界相机就绪');return end
 local manager=g.get(managerType,'p_instance')
 if not manager then return end
 local targets={}
 local main=g.get(manager,'m_CameraCollider')
 if main then targets[#targets+1]=main end
 local tactics=g.get(manager,'m_currentTactics')
 if tactics then local collider=g.get(tactics,'collider');if collider then targets[#targets+1]=collider end end
 if guard.apply(targets)>0 then report(ctx,'active','反虚化已开启：俯视及近距离保持角色显示') end
end
function mod.on_stop(ctx)
 if guard then guard.restore() end
 guard=nil;state=nil;ctx.log('反虚化已关闭，原始相机参数已还原');return true
end
return mod
