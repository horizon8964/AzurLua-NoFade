local api={}
function api.new(game,alive,identity)
 local maskType=assert(game.find('UnityEngine','LayerMask'),'Unity layer mask API unavailable')
 -- Compare LayerMask values as integers; boxed Unity structs have different
 -- userdata identities on each read and would otherwise lose the saved value.
 local numericMask={
  get=function(object,field)
   return game.invoke(maskType,'op_Implicit',{'UnityEngine.LayerMask'},game.get(object,field))
  end,
  set=function(object,field,value)
   local mask=game.invoke(maskType,'op_Implicit',{'System.Int32'},value)
   game.set(object,field,mask)
  end,
 }
 local guard=require('guard').new(numericMask,alive,identity,{collideNpcLayer=0})
 return{
  apply=function(targets,inDorm)
   if inDorm then return guard.apply(targets)end
   guard.restore();return 0
  end,
  restore=guard.restore,
 }
end
return api
