# originlab-mcp local patches

Local work on [`garethbeaumo/originlab-mcp`](https://github.com/garethbeaumo/originlab-mcp), kept as a patch
series so it can be re-applied to a fresh clone.

- Base commit: `09962a16561f204e559ca366090bfe4414991ec8` (upstream `main`, 2026-08-27)
- Local branch: `local/figure-quality` in `D:\Tools\originlab-mcp`

| Patch | Content |
|---|---|
| `0001` | Fix silent-failure bugs, add 34 plot types and export QC |
| `0002` | QC: bitmap line cleanup no longer cuts glyphs; line ends completed |
| `0003` | 3D, waterfall and bridge charts, plus a field-notes file of tested behaviour |
| `0004` | Four more field notes from 3D work |
| `0005` | Uncommitted additions to `docs/FIELD_NOTES.md` (plain diff, apply with `git apply`) |

## Apply

```powershell
git clone https://github.com/garethbeaumo/originlab-mcp.git
cd originlab-mcp
git checkout -b local/figure-quality 09962a16561f204e559ca366090bfe4414991ec8
git am <this-folder>\0001-*.patch <this-folder>\0002-*.patch <this-folder>\0003-*.patch <this-folder>\0004-*.patch
git apply <this-folder>\0005-uncommitted-FIELD_NOTES.patch
```

Claude Code runs it as the `originlab` MCP server from `D:\Tools\originlab-mcp\.venv\Scripts\originlab-mcp.exe`.
The figure-studio skill documents how it is used.
