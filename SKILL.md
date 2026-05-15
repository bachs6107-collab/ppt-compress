---
name: ppt-compress
description: Compress PowerPoint (.pptx) files by optimizing embedded images. Operates directly on the ZIP structure — extracts ppt/media/ images, downscales oversized ones, re-encodes JPEG with configurable quality and PNG with lossless optimization. Use when user asks to compress PPT/PPTX files, reduce PowerPoint file size, shrink presentation, or optimize slides.
---

# PPT Compress

Reduce PPTX file size by compressing embedded images. Works by unpacking the ZIP structure, optimizing images in `ppt/media/`, and repacking — no layout changes, no XML touched.

## Workflow

1. Ask user for the PPTX file path if not provided
2. Ask quality preference: `--quality` (1-100, default 85). Lower = smaller. 85 is balanced, 95 near-lossless, 70 maximum compression
3. Run the script. Report before/after sizes and image count
4. If the output looks good, offer to delete the original

## Script

```
python3 scripts/compress_pptx.py <input.pptx> [options]
```

Options:
- `-o, --output PATH` — custom output path (default: `<input>_compressed.pptx`)
- `-q, --quality N` — JPEG quality 1-100 (default: 85)
- `-w, --max-width N` — downscale images wider than N px (default: 1920)
- `--dry-run` — list images without compressing

## Examples

One-shot with defaults:
```bash
python3 scripts/compress_pptx.py presentation.pptx
```

Aggressive compression:
```bash
python3 scripts/compress_pptx.py presentation.pptx -q 70 -w 1280
```

Preview what will be compressed:
```bash
python3 scripts/compress_pptx.py presentation.pptx --dry-run
```

## Dependencies

- Python 3.9+
- Pillow (PIL)

If Pillow is missing, install: `pip3 install Pillow`
