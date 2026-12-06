#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vibe Music Producer — Upgrade #3: Vibe Recipes Preset Manager
Lists, filters, and retrieves 16 production-tested Vibe Recipes from `presets/vibe_recipes.json`.
"""

import argparse
import json
from pathlib import Path
import sys
from typing import Any, Dict, List

ROOT_DIR = Path(__file__).resolve().parent.parent
RECIPES_PATH = ROOT_DIR / "presets" / "vibe_recipes.json"


def load_recipes() -> List[Dict[str, Any]]:
    return json.loads(RECIPES_PATH.read_text(encoding="utf-8")).get("recipes", [])


def cmd_list(args: argparse.Namespace) -> int:
    recipes = load_recipes()
    if args.category:
        recipes = [r for r in recipes if r["category"].lower() == args.category.lower()]
    if args.vocals:
        recipes = [r for r in recipes if r["vocals"]]
    if args.instrumental:
        recipes = [r for r in recipes if not r["vocals"]]

    if args.format == "markdown":
        lines = [
            "### Vibe Recipes Library",
            "",
            "| Recipe ID | Name | BPM | Key | Vocals | Recommended Platforms |",
            "| :--- | :--- | :--- | :--- | :--- | :--- |",
        ]
        for r in recipes:
            v_str = "Yes" if r["vocals"] else "Instrumental"
            plats = ", ".join(r["recommended_platforms"])
            lines.append(f"| `{r['id']}` | {r['name']} | {r['bpm']} | {r['key']} | {v_str} | {plats} |")
        print("\n".join(lines))
    else:
        print(json.dumps({"count": len(recipes), "recipes": recipes}, indent=2, ensure_ascii=False))
    return 0


def cmd_get(args: argparse.Namespace) -> int:
    recipes = load_recipes()
    match = next((r for r in recipes if r["id"].lower() == args.recipe_id.lower()), None)
    if not match:
        print(json.dumps({"error": f"Recipe not found: {args.recipe_id}", "available_ids": [r["id"] for r in recipes]}), file=sys.stderr)
        return 1
    print(json.dumps(match, indent=2, ensure_ascii=False))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Vibe Recipes Preset Library Manager")
    sub = parser.add_subparsers(dest="command", required=True)

    p_ls = sub.add_parser("list", help="List available Vibe Recipes")
    p_ls.add_argument("--category", default="", help="Filter by category")
    p_ls.add_argument("--vocals", action="store_true", help="Only vocal recipes")
    p_ls.add_argument("--instrumental", action="store_true", help="Only instrumental recipes")
    p_ls.add_argument("--format", choices=["json", "markdown"], default="markdown")

    p_get = sub.add_parser("get", help="Get full details of one Vibe Recipe")
    p_get.add_argument("recipe_id", help="Recipe ID (e.g. tpop-bright-120)")

    args = parser.parse_args()
    if args.command == "list":
        return cmd_list(args)
    if args.command == "get":
        return cmd_get(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
