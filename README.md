# Western saddle

An adjustable western saddle for Blender, with carved flaps, a deep suede seat, padded thigh rolls and a horn.

![A carved western saddle, as it sits on a horse](images/whole.jpg)

- **Shaped like the real thing:** a deep seat, a rolled back, and leather that follows the horse's back
- **Really sewn:** every stitch and embroidered leaf is modelled
- **Eight parts:** make it whole, or give each part its own object
- **Worn:** creases, rubbed edges and dirt
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Western saddle.blend`, or append the **Western saddle** object to your scene. Select it and change the settings in its Geometry Nodes modifier.
2. **For the Hero file,** see [Getting the Hero file](#getting-the-hero-file). It's too big to keep in git.
3. **For a ready-made one,** append it from the Hero, Standard or Background file.
4. Replace the eight placeholder materials. The pictures here show [Tooled leather](https://github.com/StoryUniverseStudio/leather-tooled), [Suede](https://github.com/StoryUniverseStudio/suede) and [Wool](https://github.com/StoryUniverseStudio/wool), matched up in the table below.

**For a finished saddle,** use [Western riding saddle](https://github.com/StoryUniverseStudio/western-riding-saddle).


Made and tested in Blender 5.3. Older versions haven't been tested.

![The front, with its pointed trim](images/front.jpg)

## Settings

| Setting | What it does |
|---|---|
| Part | All of it, or one part |
| Seat length, Seat back | The size of the seat, and how high its back stands |
| Thigh rolls | How far the padded rolls stand out in front of the thighs |
| Horn height | From its base to its top |
| Skirt depth, Fender length | The leather at the sides, and the part under the leg |
| Leather thickness | For every piece |
| Frill, Frill points | The pointed trim at the front. 0 is a plain edge |
| Stitch | From one stitch to the next |
| Embroidery | Vines and leaves on the seat |
| Seed | A different saddle for each number |
| Creases | Leather that no longer lies flat |
| Edge wear, Dirt | How worn and dirty it is |
| Eight materials | See below |
| Detail | Hero, Standard or Background |


## Ready-made pieces

| Piece | Size | For |
|---|---|---|
| Western saddle | 66 × 65 × 82 cm | Carved and embroidered |
| Plain western saddle | 68 × 66 × 84 cm | No embroidery, and a plain trim |

Names, sizes and origins match in every file, so you can swap one level for another.

## Detail levels

![Hero, Standard and Background versions](images/detail-levels.jpg)

| Level | File | Faces on Western saddle |
|---|---|---|
| Hero | `Western saddle - Hero.blend` | 1,074,322 |
| Standard | `Western saddle - Standard.blend` | 78,726 |
| Background | `Western saddle - Background.blend` | 3,604 |

![Close-up at Hero detail](images/close-up.jpg)

![The plain version](images/plain.jpg)

## Materials

| Slot | Where | In the pictures |
|---|---|---|
| Tooled leather | Flaps, skirts and the back of the seat | **Tooled leather** |
| Smooth leather | Fenders, thigh rolls and horn | **Smooth tan leather** |
| Black leather | The trim at the front | **Black leather** |
| Suede | The seat | **Suede** |
| Fleece | The lining | **Wool** |
| Stitching | Seams | **White thread** |
| Embroidery thread, Vine thread | The seat | **Cream thread**, **Brown thread** |

Six point attributes, from 0 to 1, are there for your materials to use: `edge`, `wear`, `cavity`, `grime`, `tone` and `plain`, which marks borders that shouldn't be carved. The UV map is called `UVMap`. One unit is 1 metre.

**There's no girth, stirrups or straps,** so you can choose your own.

## Where the design comes from

It's modelled on a well-used western saddle from the 1990s. It isn't a copy of any maker's design, and the sizes are estimates.

## Getting the Hero file

`Western saddle - Hero.blend` is 75 MB, so it's attached to the [release](https://github.com/StoryUniverseStudio/western-saddle/releases) and doesn't come with a clone. Either:

- **Use the tool:** put [Asset format](https://github.com/StoryUniverseStudio/asset-format) beside this folder and run `python3 asset-format/asset_tool.py fetch western-saddle`. It downloads the file and checks it.
- **Or by hand:** download `Western.saddle.-.Hero.blend` from the release, rename it to `Western saddle - Hero.blend`, and put it in this folder.

## Rebuilding it

The scripts that make these files are in `source`. From this folder, run:

```
blender -b --factory-startup --python-exit-code 1 -P source/build.py
```

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included. The pictures use other repositories. [Tooled leather](https://github.com/StoryUniverseStudio/leather-tooled) is made from the leather texture below with its colour changed, and its carving is original. Suede uses no images.

The leather texture is from [Poly Haven](https://polyhaven.com/), made by Rob Tuytel and released under CC0. So is the wool, which was photographed by colormass and processed by Rico Cilliers. No credit is required, but they deserve it.

| Used for | Texture | Original | Downloads used |
|---|---|---|---|
| Leather | Brown Leather | [Poly Haven](https://polyhaven.com/a/brown_leather) | 8K JPG: [colour](https://dl.polyhaven.org/file/ph-assets/Textures/jpg/8k/brown_leather/brown_leather_albedo_8k.jpg), [normal](https://dl.polyhaven.org/file/ph-assets/Textures/jpg/8k/brown_leather/brown_leather_nor_gl_8k.jpg), [roughness](https://dl.polyhaven.org/file/ph-assets/Textures/jpg/8k/brown_leather/brown_leather_rough_8k.jpg) |
| Wool | Caban | [Poly Haven](https://polyhaven.com/a/caban) | 8K JPG: [colour](https://dl.polyhaven.org/file/ph-assets/Textures/jpg/8k/caban/caban_diff_8k.jpg), [normal](https://dl.polyhaven.org/file/ph-assets/Textures/jpg/8k/caban/caban_nor_gl_8k.jpg), [roughness](https://dl.polyhaven.org/file/ph-assets/Textures/jpg/8k/caban/caban_rough_8k.jpg) |

See [Poly Haven's licence page](https://polyhaven.com/license) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, chose the textures, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the leather and wool textures, which are from Poly Haven, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.0.0:** first version
