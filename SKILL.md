---
name: project-visualizer
description: >
  Auto-generate Mermaid diagrams from project source code.
  Scans directory structure, import/dependency graphs, function flows,
  and project progress to produce visual documentation.
  Use when the user wants to visualize, diagram, map, or document a
  codebase, project structure, dependencies, or architecture.
  Supports Python, JavaScript/TypeScript, and shell scripts.
  Optional Obsidian vault integration.
---

# Project Visualizer

## CLI: `scripts/visualize.sh`

```bash
# Generate all diagrams for a project
visualize.sh /path/to/project

# Specific diagram type
visualize.sh /path/to/project --type structure
visualize.sh /path/to/project --type deps
visualize.sh /path/to/project --type functions
visualize.sh /path/to/project --type progress

# Custom output directory
visualize.sh /path/to/project --output ~/docs/diagrams

# With Obsidian integration
visualize.sh /path/to/project --obsidian ~/ObsidianVault

# JSON output (for piping)
visualize.sh /path/to/project --json
```

## Diagram Types

| Type | What it shows | Mermaid type |
|------|--------------|--------------|
| `structure` | Directory tree → system architecture | graph TD |
| `deps` | Import/require → module relationships | graph LR |
| `functions` | Function definitions → flow overview | graph TD + subgraph |
| `progress` | File stats → project overview | pie chart |

## Options

| Option | Default | Description |
|--------|---------|-------------|
| `--type` | all | Diagram type (all/structure/deps/functions/progress) |
| `--output` | `<project>/diagrams/` | Output directory |
| `--name` | dir name | Project name for titles |
| `--depth` | 4 | Max directory scan depth |
| `--obsidian` | - | Obsidian vault path (auto-copies diagrams) |
| `--json` | false | Output as JSON instead of files |

## Supported Languages

- **Python**: `import`, `from...import` analysis
- **JavaScript/TypeScript**: `import`, `require` analysis
- **Shell**: `source`, `.` command analysis

## Output Format

Each diagram is a `.md` file with fenced Mermaid code blocks:

```markdown
# ProjectName - Structure

\`\`\`mermaid
graph TD
    ROOT["project"] --> src[("⚙️ src")]
    ROOT --> tests[("🧪 tests")]
\`\`\`
```

Compatible with GitHub, Obsidian, and any Mermaid renderer.

## Natural Language Workflow

When user says "プロジェクトを図にして" or "visualize this codebase":

1. Identify target directory
2. Run `visualize.sh <path>` (generates all types)
3. Present generated diagrams
4. If Obsidian path known, add `--obsidian` flag

## Mermaid Reference

See `references/mermaid-patterns.md` for syntax reference and patterns.
