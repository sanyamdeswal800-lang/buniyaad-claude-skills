---
name: blender-3d
description: Make real 3D shots and 2.5D photo moves for Sanyam's Buniyaad edits on his PC - Blender 5.3 headless renders (3D extruded numbers/words like "₹81", coin stacks that grow, 3D bar charts for price comparisons, any downloaded .glb/.obj/.fbx model on a turntable) as transparent 1080x1920 PNG sequences, plus Depth Anything V2 2.5D parallax from a single real photo (face moves against background). Use when he asks for "3D", "2.5D", "3D number", "3D graph", "model ghumao", "depth wala photo", or an edit beat needs a number/comparison to feel physical.
---

# Blender 3D + 2.5D (Sanyam's PC)

Tools (installed 19 Dec 2026):
- Blender 5.3.1: `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` (not on PATH; signed, Smart App Control OK).
- Depth Anything V2 small (ONNX, CPU): `C:\vedit\models\depth-anything-v2-small\onnx\model.onnx`.
- GPU GTX 1650 4 GB → keep Eevee, 32 samples, ~1 s/frame. 45 frames ≈ 50 s.
- three.js is in `C:\Users\sanya\Videos\buniyaad-edit\reels\node_modules` (Remotion route); trimesh for mesh checks.

## 3D shot (Blender)
```
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b -P scripts/render3d.py -- --kind text --text "₹81" --out C:/vedit/3d/rs81 --frames 45
--kind stack --count 12            coin stack grows (money piling up)
--kind bars --values 90,81,76 --labels "Bazaar,Bid,Benchmark"
--kind model --model file.glb      turntable of a downloaded model (Sketchfab/Poly Haven CC0/CC-BY - credit it)
--color FFD23C  --bg none|dark  --samples 32
```
Output: `<out>/0001.png…` (RGBA) + `<out>.mp4` preview on dark. In the engine, overlay the PNG folder on his face shot or a real page.

## 2.5D from a real photo
`python scripts/depth25d.py photo.jpg out.mp4 --dur 3 --move push|left|right|up --amount 0.06`
Use for real people/news photos (Prem Watsa, archive stills). Never on AI-generated faces of real people.

## Taste rules (his feedback)
- 3D is a punch, not a template: max 1-2 3D beats per reel, on the number/comparison that matters.
- Real proof stays real (pages, clips); 3D only illustrates numbers. Label AI visuals.
- No glowing "Claude look" stacks of graphics; hard cut in, hard cut out.
