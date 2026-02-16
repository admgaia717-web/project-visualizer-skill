#!/usr/bin/env python3
"""
Project Visualizer - Auto-generate Mermaid diagrams from source code.
KT CLAW USE Skill #3
"""

import os
import sys
import re
import json
import argparse
from pathlib import Path
from collections import defaultdict

# File extensions to analyze
CODE_EXTENSIONS = {
    '.py', '.js', '.ts', '.jsx', '.tsx', '.sh', '.bash',
    '.rb', '.go', '.rs', '.java', '.kt', '.swift', '.c', '.cpp', '.h',
}
CONFIG_EXTENSIONS = {'.json', '.yaml', '.yml', '.toml', '.ini', '.env'}
DOC_EXTENSIONS = {'.md', '.txt', '.rst'}

IGNORE_DIRS = {
    'node_modules', '.git', '__pycache__', '.venv', 'venv',
    '.next', 'dist', 'build', '.cache', '.eggs', '*.egg-info',
    '.tox', '.mypy_cache', '.pytest_cache', 'target',
}


def scan_directory(root_path, max_depth=4):
    """Scan directory structure and return tree data."""
    tree = {}
    root = Path(root_path)

    for dirpath, dirnames, filenames in os.walk(root):
        # Filter ignored dirs
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS and not d.startswith('.')]

        rel = Path(dirpath).relative_to(root)
        depth = len(rel.parts)
        if depth > max_depth:
            dirnames.clear()
            continue

        files_by_type = defaultdict(list)
        for f in filenames:
            ext = Path(f).suffix.lower()
            if ext in CODE_EXTENSIONS:
                files_by_type['code'].append(f)
            elif ext in CONFIG_EXTENSIONS:
                files_by_type['config'].append(f)
            elif ext in DOC_EXTENSIONS:
                files_by_type['doc'].append(f)

        tree[str(rel)] = {
            'dirs': sorted(dirnames),
            'files': dict(files_by_type),
            'depth': depth,
        }

    return tree


def analyze_imports_python(root_path):
    """Analyze Python import dependencies."""
    deps = defaultdict(set)
    root = Path(root_path)

    for py_file in root.rglob('*.py'):
        if any(p in str(py_file) for p in IGNORE_DIRS):
            continue

        module = str(py_file.relative_to(root)).replace('/', '.').replace('.py', '')
        if module.endswith('.__init__'):
            module = module[:-9]

        try:
            with open(py_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except:
            continue

        # Match import statements
        for match in re.finditer(r'^(?:from\s+([\w.]+)\s+)?import\s+([\w.]+(?:\s*,\s*[\w.]+)*)', content, re.MULTILINE):
            from_mod = match.group(1)
            imports = match.group(2)

            if from_mod:
                # Check if it's a local import
                top_pkg = from_mod.split('.')[0]
                if (root / top_pkg).exists() or (root / f'{top_pkg}.py').exists():
                    deps[module].add(from_mod.split('.')[0])

    return deps


def analyze_imports_js(root_path):
    """Analyze JavaScript/TypeScript import dependencies."""
    deps = defaultdict(set)
    root = Path(root_path)

    for ext in ['*.js', '*.ts', '*.jsx', '*.tsx']:
        for js_file in root.rglob(ext):
            if any(p in str(js_file) for p in IGNORE_DIRS):
                continue

            module = str(js_file.relative_to(root))

            try:
                with open(js_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except:
                continue

            # Match import/require statements for local modules
            for match in re.finditer(r"(?:import|require)\s*\(?['\"](\./[^'\"]+)['\"]", content):
                dep = match.group(1)
                deps[module].add(dep)

    return deps


def analyze_imports_shell(root_path):
    """Analyze shell script dependencies (source/.)."""
    deps = defaultdict(set)
    root = Path(root_path)

    for sh_file in root.rglob('*.sh'):
        if any(p in str(sh_file) for p in IGNORE_DIRS):
            continue

        module = str(sh_file.relative_to(root))

        try:
            with open(sh_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except:
            continue

        for match in re.finditer(r'(?:source|\.) ["\']?([^"\';\s]+)', content):
            dep = match.group(1)
            if not dep.startswith('/'):
                deps[module].add(dep)

    return deps


def analyze_functions(root_path, lang='python'):
    """Analyze function definitions and calls."""
    functions = defaultdict(list)
    root = Path(root_path)

    if lang == 'python':
        pattern = r'^(?:async\s+)?def\s+(\w+)\s*\('
        ext = '*.py'
    elif lang == 'javascript':
        pattern = r'(?:function\s+(\w+)|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?(?:function|\([^)]*\)\s*=>))'
        ext = '*.js'
    else:
        return functions

    for code_file in root.rglob(ext):
        if any(p in str(code_file) for p in IGNORE_DIRS):
            continue

        module = str(code_file.relative_to(root))

        try:
            with open(code_file, 'r', encoding='utf-8', errors='ignore') as f:
                for line_no, line in enumerate(f, 1):
                    match = re.search(pattern, line)
                    if match:
                        func_name = match.group(1) or (match.group(2) if match.lastindex > 1 else None)
                        if func_name and not func_name.startswith('_'):
                            functions[module].append(func_name)
        except:
            continue

    return functions


def detect_language(root_path):
    """Detect primary language of the project."""
    root = Path(root_path)
    counts = defaultdict(int)

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
        for f in filenames:
            ext = Path(f).suffix.lower()
            if ext in CODE_EXTENSIONS:
                counts[ext] += 1

    if not counts:
        return 'unknown'

    top_ext = max(counts, key=counts.get)
    lang_map = {
        '.py': 'python', '.js': 'javascript', '.ts': 'typescript',
        '.sh': 'shell', '.go': 'go', '.rs': 'rust',
        '.java': 'java', '.swift': 'swift', '.rb': 'ruby',
    }
    return lang_map.get(top_ext, 'unknown')


# ============================================================
# Mermaid Generators
# ============================================================

def generate_structure_diagram(tree, project_name):
    """Generate system architecture diagram from directory structure."""
    lines = ['graph TD']
    lines.append(f'    ROOT["{project_name}"]')

    for path, info in sorted(tree.items()):
        if path == '.':
            for d in info['dirs']:
                node_id = d.replace('-', '_').replace('.', '_')
                # Determine icon based on directory name
                if d in ('scripts', 'src', 'lib', 'core'):
                    lines.append(f'    ROOT --> {node_id}[("⚙️ {d}")]')
                elif d in ('tests', 'test', 'spec'):
                    lines.append(f'    ROOT --> {node_id}[("🧪 {d}")]')
                elif d in ('docs', 'references', 'doc'):
                    lines.append(f'    ROOT --> {node_id}[("📚 {d}")]')
                elif d in ('assets', 'static', 'public'):
                    lines.append(f'    ROOT --> {node_id}[("🎨 {d}")]')
                elif d in ('config', 'configs'):
                    lines.append(f'    ROOT --> {node_id}[("🔧 {d}")]')
                else:
                    lines.append(f'    ROOT --> {node_id}["{d}/"]')
            continue

        parts = Path(path).parts
        if len(parts) == 1:
            parent = parts[0].replace('-', '_').replace('.', '_')
            for d in info['dirs']:
                child = f"{parent}_{d}".replace('-', '_').replace('.', '_')
                lines.append(f'    {parent} --> {child}["{d}/"]')

            # Add file counts
            for ftype, files in info['files'].items():
                if files:
                    fnode = f"{parent}_{ftype}"
                    emoji = {'code': '📄', 'config': '⚙️', 'doc': '📝'}.get(ftype, '📁')
                    lines.append(f'    {parent} --> {fnode}["{emoji} {len(files)} {ftype} files"]')

    return '\n'.join(lines)


def generate_dependency_diagram(deps, project_name):
    """Generate module dependency diagram."""
    if not deps:
        return f'graph LR\n    A["No dependencies detected for {project_name}"]'

    lines = ['graph LR']

    # Collect all modules
    all_modules = set()
    for src, targets in deps.items():
        src_short = src.split('.')[0] if '.' in src else src
        all_modules.add(src_short)
        all_modules.update(targets)

    # Add nodes
    for mod in sorted(all_modules):
        node_id = mod.replace('-', '_').replace('.', '_').replace('/', '_')
        lines.append(f'    {node_id}["{mod}"]')

    # Add edges
    for src, targets in deps.items():
        src_short = src.split('.')[0] if '.' in src else src
        src_id = src_short.replace('-', '_').replace('.', '_').replace('/', '_')
        for tgt in sorted(targets):
            tgt_id = tgt.replace('-', '_').replace('.', '_').replace('/', '_')
            if src_id != tgt_id:
                lines.append(f'    {src_id} --> {tgt_id}')

    return '\n'.join(lines)


def generate_function_flow(functions, project_name):
    """Generate function overview as a flowchart."""
    if not functions:
        return f'graph TD\n    A["No functions detected for {project_name}"]'

    lines = ['graph TD']

    for module, funcs in sorted(functions.items()):
        if not funcs:
            continue
        mod_id = module.replace('/', '_').replace('.', '_').replace('-', '_')
        mod_short = Path(module).stem
        lines.append(f'    subgraph {mod_id}["{mod_short}"]')
        for i, func in enumerate(funcs[:15]):  # Limit to 15 per module
            func_id = f"{mod_id}_{func}"
            lines.append(f'        {func_id}["{func}()"]')
            if i > 0:
                prev_id = f"{mod_id}_{funcs[i-1]}"
                lines.append(f'        {prev_id} -.-> {func_id}')
        lines.append('    end')

    return '\n'.join(lines)


def generate_progress_diagram(root_path, project_name):
    """Generate project progress/status diagram."""
    root = Path(root_path)
    stats = {
        'total_files': 0,
        'code_files': 0,
        'test_files': 0,
        'doc_files': 0,
        'config_files': 0,
        'total_lines': 0,
        'has_readme': False,
        'has_tests': False,
        'has_ci': False,
        'has_license': False,
    }

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]

        for f in filenames:
            ext = Path(f).suffix.lower()
            stats['total_files'] += 1

            if ext in CODE_EXTENSIONS:
                stats['code_files'] += 1
                filepath = Path(dirpath) / f
                try:
                    stats['total_lines'] += sum(1 for _ in open(filepath, 'r', errors='ignore'))
                except:
                    pass
            elif ext in CONFIG_EXTENSIONS:
                stats['config_files'] += 1
            elif ext in DOC_EXTENSIONS:
                stats['doc_files'] += 1

            if f.lower().startswith('test') or 'test' in Path(dirpath).parts:
                stats['test_files'] += 1
            if f.lower() == 'readme.md':
                stats['has_readme'] = True
            if f.lower() == 'license' or f.lower().startswith('license'):
                stats['has_license'] = True

        for d in dirnames:
            if d in ('tests', 'test', 'spec', '__tests__'):
                stats['has_tests'] = True
            if d in ('.github', '.gitlab-ci', '.circleci'):
                stats['has_ci'] = True

    # Build pie chart for file distribution
    lines = [f'---', f'title: "{project_name} Project Overview"', f'---']
    lines.append('pie title File Distribution')
    if stats['code_files']:
        lines.append(f'    "Code ({stats["code_files"]})" : {stats["code_files"]}')
    if stats['doc_files']:
        lines.append(f'    "Docs ({stats["doc_files"]})" : {stats["doc_files"]}')
    if stats['config_files']:
        lines.append(f'    "Config ({stats["config_files"]})" : {stats["config_files"]}')
    other = stats['total_files'] - stats['code_files'] - stats['doc_files'] - stats['config_files']
    if other > 0:
        lines.append(f'    "Other ({other})" : {other}')

    # Add stats summary as comment
    lines.append('')
    lines.append('%%')
    lines.append(f'%% Total files: {stats["total_files"]}')
    lines.append(f'%% Code files: {stats["code_files"]}')
    lines.append(f'%% Total lines: {stats["total_lines"]:,}')
    lines.append(f'%% README: {"✅" if stats["has_readme"] else "❌"}')
    lines.append(f'%% Tests: {"✅" if stats["has_tests"] else "❌"}')
    lines.append(f'%% CI/CD: {"✅" if stats["has_ci"] else "❌"}')
    lines.append(f'%% License: {"✅" if stats["has_license"] else "❌"}')

    return '\n'.join(lines)


# ============================================================
# Main
# ============================================================

def main():
    parser = argparse.ArgumentParser(description='Project Visualizer - Auto-generate Mermaid diagrams')
    parser.add_argument('path', help='Path to project directory')
    parser.add_argument('--output', '-o', help='Output directory (default: ./diagrams)', default=None)
    parser.add_argument('--type', '-t', choices=['all', 'structure', 'deps', 'functions', 'progress'],
                        default='all', help='Diagram type to generate')
    parser.add_argument('--name', '-n', help='Project name (default: directory name)', default=None)
    parser.add_argument('--depth', '-d', type=int, default=4, help='Max directory depth for scanning')
    parser.add_argument('--obsidian', help='Obsidian vault path to copy diagrams to', default=None)
    parser.add_argument('--json', action='store_true', help='Output as JSON instead of files')

    args = parser.parse_args()

    root_path = os.path.abspath(args.path)
    if not os.path.isdir(root_path):
        print(f"Error: {root_path} is not a directory", file=sys.stderr)
        sys.exit(1)

    project_name = args.name or os.path.basename(root_path)
    output_dir = args.output or os.path.join(root_path, 'diagrams')

    # Detect language
    lang = detect_language(root_path)
    print(f"Project: {project_name}")
    print(f"Language: {lang}")
    print(f"Path: {root_path}")
    print()

    diagrams = {}

    # Generate requested diagrams
    if args.type in ('all', 'structure'):
        print("Scanning directory structure...")
        tree = scan_directory(root_path, args.depth)
        diagrams['structure'] = generate_structure_diagram(tree, project_name)

    if args.type in ('all', 'deps'):
        print("Analyzing dependencies...")
        if lang == 'python':
            deps = analyze_imports_python(root_path)
        elif lang in ('javascript', 'typescript'):
            deps = analyze_imports_js(root_path)
        elif lang == 'shell':
            deps = analyze_imports_shell(root_path)
        else:
            deps = {}
        diagrams['dependencies'] = generate_dependency_diagram(deps, project_name)

    if args.type in ('all', 'functions'):
        print("Analyzing functions...")
        functions = analyze_functions(root_path, lang)
        diagrams['functions'] = generate_function_flow(functions, project_name)

    if args.type in ('all', 'progress'):
        print("Generating progress overview...")
        diagrams['progress'] = generate_progress_diagram(root_path, project_name)

    # Output
    if args.json:
        print(json.dumps(diagrams, indent=2, ensure_ascii=False))
    else:
        os.makedirs(output_dir, exist_ok=True)
        for name, content in diagrams.items():
            filepath = os.path.join(output_dir, f'{name}.md')
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f'# {project_name} - {name.title()}\n\n')
                f.write(f'```mermaid\n{content}\n```\n')
            print(f"  ✅ {filepath}")

        # Obsidian integration
        if args.obsidian:
            obs_dir = os.path.join(args.obsidian, 'diagrams', project_name)
            os.makedirs(obs_dir, exist_ok=True)
            for name, content in diagrams.items():
                filepath = os.path.join(obs_dir, f'{name}.md')
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(f'# {project_name} - {name.title()}\n\n')
                    f.write(f'```mermaid\n{content}\n```\n')
                print(f"  📎 Obsidian: {filepath}")

    print(f"\nDone! Generated {len(diagrams)} diagram(s).")


if __name__ == '__main__':
    main()
