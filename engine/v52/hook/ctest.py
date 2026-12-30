import bpy
s=bpy.context.scene
bpy.ops.mesh.primitive_monkey_add()
c=bpy.data.cameras.new("c"); o=bpy.data.objects.new("c",c); s.collection.objects.link(o); s.camera=o; o.location=(0,-4,0); o.rotation_euler=(1.5708,0,0)
L=bpy.data.lights.new("l","SUN"); lo=bpy.data.objects.new("l",L); s.collection.objects.link(lo)
s.render.engine="CYCLES"; s.cycles.samples=4; s.render.resolution_x=320; s.render.resolution_y=180
ng=bpy.data.node_groups.new("post","CompositorNodeTree"); s.compositing_node_group=ng
ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
rl=ng.nodes.new("CompositorNodeRLayers"); out=ng.nodes.new("NodeGroupOutput")
inv=ng.nodes.new("CompositorNodeInvert")
ng.links.new(rl.outputs["Image"],inv.inputs[1] if len(inv.inputs)>1 else inv.inputs[0]); ng.links.new(inv.outputs[0],out.inputs[0])
print([i.name for i in inv.inputs])
s.render.use_compositing=True
s.render.filepath="/tmp/claude-0/s/085304137031/scratchpad/v52/hook/ctest.png"
bpy.ops.render.render(write_still=True)
