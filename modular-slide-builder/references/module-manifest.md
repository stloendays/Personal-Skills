# Module Manifest Reference

Use a manifest when a slide has many independently replaceable elements or is expected to go through multiple revision rounds.

## Recommended fields

```json
{
  "slide": 1,
  "size_in": {"w": 13.333, "h": 7.5},
  "blueprint": "slide01_blueprint.png",
  "modules": [
    {
      "id": "slide01_00_background",
      "file": "slide01_00_background.png",
      "type": "image",
      "transparent_background": false,
      "style_group": "slide01-core",
      "x": 0.0,
      "y": 0.0,
      "w": 13.333,
      "h": 7.5,
      "replace_in_place": true
    },
    {
      "id": "slide01_03_problem-card",
      "file": "slide01_03_problem-card.png",
      "type": "image-or-group",
      "transparent_background": true,
      "style_group": "slide01-core",
      "x": 0.6,
      "y": 2.0,
      "w": 4.3,
      "h": 2.4,
      "replace_in_place": true
    }
  ]
}
```

## Rules

- Keep IDs stable across revisions.
- Replace in place by default so local revisions do not disturb the slide grid.
- Update only the filename or asset content for a revised module unless geometry changes deliberately.
- Use slide-coordinate inches rather than source-image pixels for final layout.
- Do not list temporary or rejected assets in the final manifest.


## Additional guidance

- Set `transparent_background: true` for standalone generated module images by default.
- Use `transparent_background: false` for the full-slide background and for intentional full-bleed panels only.
- Use `style_group` to indicate that multiple modules must share one visual grammar. Modules in the same style group should match in palette, glow/shadow logic, border treatment, and illustration language.
