# Western saddle: notes for AI agents

An adjustable western saddle, without its girth or stirrups. It's made for Blender only, with geometry nodes. `README.md` explains every setting to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Western saddle.blend` | The adjustable model. The node group is called `Western saddle` |
| `asset.json` | The version. It needs no other repositories. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Western saddle.blend", link=False) as (src, dst):
    dst.node_groups = ["Western saddle"]
group = dst.node_groups[0]
obj = bpy.data.objects.new("My piece", bpy.data.meshes.new("My piece"))
bpy.context.scene.collection.objects.link(obj)
mod = obj.modifiers.new("Western saddle", "NODES")
mod.node_group = group
ids = {s.name: s.identifier for s in group.interface.items_tree
       if s.item_type == "SOCKET" and s.in_out == "INPUT"}
settings = {"Part": "Flaps", "Seat back": 0.09, "Detail": "Standard"}
for name, value in settings.items():
    getattr(mod.properties.inputs, ids[name]).value = value
```

- Set values through `modifier.properties.inputs`, as above. In Blender 5.3 the older `modifier["Socket_2"]` way fails.
- Find inputs by name, not number. The numbers can change between versions.
- Units are metres.

## What to rely on

- **Origin:** the same as [Riding saddle](https://github.com/StoryUniverseStudio/riding-saddle) and [Wool blanket](https://github.com/StoryUniverseStudio/wool-blanket). The horse's spine is 0.1248 m above it, and parts of the saddle are below 0.
- **Direction:** the horse's head is towards +X, and its left side is +Y.
- **Part** is a menu: `Whole`, `Seat`, `Thigh rolls`, `Frill`, `Horn`, `Flaps`, `Skirts`, `Fenders` or `Fleece`. Every part keeps the same origin, so eight objects fit together. A part still has all eight material slots.
- **Overlapping closed pieces** in one mesh. The thigh rolls run into the flaps, seat and horn, where they would be sewn.
- **Placing things on it:** `place(x, a, h)` in `make.py` gives a point on the horse's back, `a` metres out from the spine and `h` above it, and the way out from there.
- **Background** has no stitches or embroidery.
- **Materials:** eight slots, set through the sockets with the same names.
- **Attributes:** `edge`, `wear`, `cavity`, `grime`, `tone` and `plain`, on points, 0 to 1.
- **Large sizes** can push the parts through each other. Look at the thigh rolls and the back of the seat after changing them.
- **UVs:** `UVMap`, where 1 unit is 1 metre.
- **Detail levels:** Hero, Standard and Background share the same names, sizes and origins, so they can be swapped.

## Change it

The script is `western-saddle/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Look at it close up and from a few metres away, at all three detail levels.
