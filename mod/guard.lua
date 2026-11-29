local api={}
-- These thresholds belong to the controlled-character camera fade branch.
-- NPC fade, physical collision and skill/story fade channels are separate.
api.values={void_distance=-1,hide_distance=-2,void_start_angle=-180,void_max_angle=-181,
 void_start_angle_mount=-180,void_max_angle_mount=-181}
function api.new(game,alive,identity,values)
 values=values or api.values
 local records={}
 local function restore_one(record)
  if not alive(record.object) then return end
  for field,value in pairs(values) do
   if game.get(record.object,field)==value then game.set(record.object,field,record.original[field]) end
  end
 end
 return {
  apply=function(targets)
   local count=0
   for _,object in ipairs(targets) do
    if alive(object) then
     local id=identity(object);local record=records[id]
     if not record or not alive(record.object) then
      record={object=object,original={}}
      for field in pairs(values) do record.original[field]=game.get(object,field) end
      records[id]=record
     end
     for field,value in pairs(values) do
      local current=game.get(object,field)
      if current~=value then record.original[field]=current;game.set(object,field,value) end
     end
     count=count+1
    end
   end
   for id,record in pairs(records) do if not alive(record.object) then records[id]=nil end end
   return count
  end,
  restore=function()
   for id,record in pairs(records) do restore_one(record);records[id]=nil end
  end,
 }
end
return api
