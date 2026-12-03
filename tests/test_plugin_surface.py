"""The plugin ships Markdown only. Installing it must never run code on a user's machine,
so hooks, MCP or LSP servers, executables, commands and agents are refused here."""
import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_KEYS = {"name", "description", "author", "homepage", "repository", "license", "keywords"}
MARKETPLACE_KEYS = {"name", "description", "owner", "plugins"}
ENTRY_KEYS = {"name", "source", "description", "category", "tags"}
CODE_PATHS = ["hooks", "bin", "commands", "agents", "monitors", "output-styles", "scripts",
              ".mcp.json", ".lsp.json", "settings.json", ".claude-plugin/hooks.json"]
SKILL_KEYS = {"name", "description"}


class PluginSurface(unittest.TestCase):
    def test_no_code_components(self):
        for rel in CODE_PATHS:
            self.assertFalse((ROOT / rel).exists(), f"{rel} would run code for users; the plugin ships Markdown only")

    def test_manifest_keys(self):
        plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertLessEqual(set(plugin), PLUGIN_KEYS, "new plugin.json key: review whether it runs code")
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        self.assertLessEqual(set(market), MARKETPLACE_KEYS)
        for entry in market["plugins"]:
            self.assertLessEqual(set(entry), ENTRY_KEYS, "new marketplace entry key: review it")
            self.assertEqual(entry["source"], "./", "the plugin must come from this repo")

    def test_only_markdown_in_skills(self):
        for path in (ROOT / "skills").rglob("*"):
            if path.is_file():
                self.assertEqual(path.suffix, ".md", f"{path.relative_to(ROOT)}: skills hold Markdown only")

    def test_skill_frontmatter(self):
        for skill in (ROOT / "skills").glob("*/SKILL.md"):
            head = skill.read_text(encoding="utf-8").split("---")[1]
            keys = set(re.findall(r"^([A-Za-z_-]+):", head, re.M))
            self.assertLessEqual(keys, SKILL_KEYS, f"{skill}: frontmatter may only set name and description "
                                                   "(no allowed-tools, hooks, shell or model)")


    def test_no_symlinks_tracked(self):
        out = subprocess.run(["git", "ls-files", "-s"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
        links = [line.split("\t", 1)[1] for line in out.splitlines() if line.startswith("120000")]
        self.assertEqual(links, [], "symbolic links could point an agent at files outside the repo")

    def test_install_links_point_here(self):
        repo = "m1erla/ai-content-policy-pack"
        plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["repository"], f"https://github.com/{repo}")
        self.assertEqual(plugin["homepage"], f"https://github.com/{repo}")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"/plugin marketplace add {repo}\n", readme)
        self.assertEqual(re.findall(r"github\.com/([\w.-]+/[\w.-]+)", readme.replace(f"github.com/{repo}", "").replace("github.com/sponsors/m1erla", "")),
                         [], "README links to another GitHub repository")


if __name__ == "__main__":
    unittest.main()
