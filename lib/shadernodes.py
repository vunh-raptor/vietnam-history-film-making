"""Sửa và dựng vật liệu bằng nút, viết gọn."""
import bpy


class Shader:
    def __init__(self, material):
        self.material = material
        material.use_nodes = True
        self.nodes, self.links = material.node_tree.nodes, material.node_tree.links
        self.bsdf = next((n for n in self.nodes if n.type == "BSDF_PRINCIPLED"), None)
        self.surface = next(n for n in self.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output).inputs[0]

    @classmethod
    def new(cls, name, empty=False):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        z = cls(m)
        if empty and z.bsdf:
            z.nodes.remove(z.bsdf)
            z.bsdf = None
        return z

    @classmethod
    def edit(cls, name):
        m = bpy.data.materials.get(name)
        return cls(m) if m and m.node_tree else None

    def node(self, kind, inputs=None, **props):
        n = self.nodes.new("ShaderNode" + kind)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in (inputs or {}).items():
            self.wire(n.inputs[k], v)
        return n

    def wire(self, socket, value):
        if hasattr(value, "is_output"):
            self.links.new(value, socket)
        else:
            socket.default_value = value

    def math(self, op, a, b=0.0):
        return self.node("Math", {0: a, 1: b}, operation=op).outputs[0]

    def remap(self, v, a, b, c=0.0, d=1.0):
        return self.node("MapRange", {0: v, 1: a, 2: b, 3: c, 4: d}).outputs[0]

    def mix(self, f, a, b):
        return self.node("Mix", {0: f, 6: a, 7: b}, data_type="RGBA").outputs[2]

    def position(self):
        return self.node("NewGeometry").outputs["Position"]

    def noise(self, scale, detail=5, at=None):
        return self.node("TexNoise", {"Vector": at or self.position(), "Scale": scale, "Detail": detail}).outputs[0]

    def get(self, name):
        s = self.bsdf.inputs[name]
        if s.links:
            return s.links[0].from_socket
        return tuple(s.default_value) if hasattr(s.default_value, "__len__") else s.default_value

    def put(self, name, value):
        self.wire(self.bsdf.inputs[name], value)
