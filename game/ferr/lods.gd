extends SceneTree
# lista os níveis que o importador já calculou para cada peça da Sobrevivente
func _init():
	var r:Node=load("res://a/char/sobrevivente.glb").instantiate(); var tot:=0
	for m:MeshInstance3D in r.find_children("*","MeshInstance3D",true,false):
		var d:=RenderingServer.mesh_get_surface(m.mesh.get_rid(),0); var tx:=""
		for l in d.get("lods",[]): tx+="%.5f:%dk "%[l.edge_length,l.index_data.size()/(4 if int(d.vertex_count)>65535 else 2)/3000]
		print("%s v %dk t %dk fmt %x vb %.1f ab %.1f sk %.1f | %s"%[m.name,int(d.vertex_count)/1000,int(d.index_count)/3000,int(d.format)&0xffffffff,d.vertex_data.size()/1e6,d.attribute_data.size()/1e6,d.skin_data.size()/1e6,tx])
	quit()
