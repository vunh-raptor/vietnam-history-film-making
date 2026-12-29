"""Viết cây Geometry Nodes ngắn gọn, và tạo đám điểm mang thuộc tính."""
import bpy
import numpy as np


class GeoTree:
    def __init__(self, name):
        self.tree = bpy.data.node_groups.new(name, "GeometryNodeTree")
        self.tree.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        self.tree.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        self.input = self.tree.nodes.new("NodeGroupInput").outputs[0]
        self.output = self.tree.nodes.new("NodeGroupOutput").inputs[0]

    def put(self, socket, value):
        if hasattr(value, "is_output"):
            self.tree.links.new(value, socket)
        else:
            socket.default_value = value

    def node(self, kind, inputs=None, **props):
        n = self.tree.nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in (inputs or {}).items():
            self.put(n.inputs[k], v)
        return n

    def math(self, op, a, b=0.0, c=0.0):
        n = self.node("ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b, c)):
            self.put(n.inputs[i], v)
        return n.outputs[0]

    def vec(self, op, a, b=None, scale=None):
        n = self.node("ShaderNodeVectorMath", operation=op)
        self.put(n.inputs[0], a)
        if b is not None:
            self.put(n.inputs[1], b)
        if scale is not None:
            self.put(n.inputs["Scale"], scale)
        return n.outputs["Value"] if op in ("LENGTH", "DOT_PRODUCT", "DISTANCE") else n.outputs[0]

    def attr(self, name, kind="FLOAT"):
        n = self.node("GeometryNodeInputNamedAttribute", data_type=kind)
        n.inputs["Name"].default_value = name
        return next(o for o in n.outputs if o.enabled and o.name == "Attribute")

    def split(self, v):
        n = self.node("ShaderNodeSeparateXYZ")
        self.put(n.inputs[0], v)
        return n.outputs

    def join(self, x, y, z):
        n = self.node("ShaderNodeCombineXYZ")
        for i, v in enumerate((x, y, z)):
            self.put(n.inputs[i], v)
        return n.outputs[0]

    def smoothstep(self, x, lo, hi):
        n = self.node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        self.put(n.inputs[0], x)
        n.inputs[1].default_value, n.inputs[2].default_value = lo, hi
        return n.outputs[0]

    def noise(self, v, size):
        n = self.node("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = size, 2
        self.put(n.inputs["Vector"], v)
        return self.vec("SUBTRACT", next(o for o in n.outputs if o.name == "Color"), (.5, .5, .5))

    def location_of(self, obj):
        n = self.node("GeometryNodeObjectInfo", transform_space="ORIGINAL")
        n.inputs[0].default_value = obj
        return n.outputs["Location"]

    def seconds(self):
        return self.node("GeometryNodeInputSceneTime").outputs["Seconds"]

    def attach(self, obj):
        obj.modifiers.new("geo", "NODES").node_group = self.tree


def add_attributes(mesh, **values):
    for name, v in values.items():
        v = np.asarray(v, "f")
        vector = v.ndim == 2
        a = mesh.attributes.new(name, "FLOAT_VECTOR" if vector else "FLOAT", "POINT")
        a.data.foreach_set("vector" if vector else "value", v.ravel())


def point_cloud(name, count, **values):
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(count)
    add_attributes(mesh, **values)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj
