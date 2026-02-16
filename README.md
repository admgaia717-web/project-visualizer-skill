# 📊 Project Visualizer Skill for OpenClaw

![KT CLAW USE](banner.jpg)

> **コードベースを、一瞬で図に。**
> Auto-generate Mermaid diagrams from any project's source code.

## ✨ Features

- **構造図** — ディレクトリ → システムアーキテクチャ図
- **依存関係図** — import解析 → モジュール関係図
- **関数フロー図** — 関数定義 → フローチャート
- **進捗図** — ファイル統計 → プロジェクト概要（円グラフ）
- **Obsidian連携** — Vaultへ自動配置

## 🚀 Quick Start

```bash
# 全図面を生成
visualize.sh /path/to/project

# 構造図のみ
visualize.sh /path/to/project --type structure

# Obsidian Vaultに自動配置
visualize.sh /path/to/project --obsidian ~/ObsidianVault
```

## 📦 Structure

```
project-visualizer/
├── SKILL.md                    # スキル定義
├── scripts/
│   ├── visualize.sh            # CLIラッパー
│   └── visualize.py            # メインエンジン
└── references/
    └── mermaid-patterns.md     # Mermaid記法リファレンス
```

## 📊 Diagram Types

| Type | Input | Output |
|------|-------|--------|
| `structure` | ディレクトリツリー | システム構成図 (graph TD) |
| `deps` | import/require文 | モジュール関係図 (graph LR) |
| `functions` | 関数定義 | フロー図 (subgraph) |
| `progress` | ファイル統計 | 円グラフ (pie) |

## 🌐 Supported Languages

- Python (`import`, `from...import`)
- JavaScript/TypeScript (`import`, `require`)
- Shell (`source`, `.`)

## 📋 Requirements

- Python 3.10+
- [OpenClaw](https://github.com/openclaw/openclaw)

## 📄 License

MIT

---

Made with 🦀 by **KT CLAW USE**
