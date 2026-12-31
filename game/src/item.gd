class_name Item extends RefCounted
# Algo com que se interage segurando E.
var p:Vector3; var t:=.12; var label:=""; var node:Node3D; var fn:Callable; var id:=-1
var k:=""; var n:=0 # tipo e quantidade, quando é coisa que cabe no inventário
func _init(pp:Vector3,l:String,f:Callable,tt:=.12): p=pp; label=l; fn=f; t=tt
func act(): fn.call(self)
func remove(): G.items.erase(self); if is_instance_valid(node): node.queue_free()
