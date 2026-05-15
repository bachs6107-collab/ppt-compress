# ppt-compress

A [Claude Code](https://claude.ai/code) skill that compresses PowerPoint (.pptx) files by optimizing embedded images.

## How it works

Operates directly on the PPTX ZIP structure — extracts images from `ppt/media/`, downscales oversized ones, re-encodes JPEG with configurable quality and PNG with lossless optimization. No layout changes, no XML touched.

## Installation

```bash
cp -r ppt-compress ~/.claude/skills/
```

## Usage

Trigger in Claude Code by asking to compress a PPTX file. The skill supports:

| Option | Default | Description |
|--------|---------|-------------|
| `-q, --quality` | 85 | JPEG quality 1-100 |
| `-w, --max-width` | 1920 | Max image width in pixels |
| `-o, --output` | auto | Custom output path |
| `--dry-run` | - | Preview without writing |

## Dependencies

- Python 3.9+
- Pillow (`pip3 install Pillow`)

## License

MIT
