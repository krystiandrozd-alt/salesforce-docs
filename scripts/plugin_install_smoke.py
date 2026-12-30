#!/usr/bin/env python3
"""Real CLI install/refresh smoke test; no credentials, model, npm build or network Git.

Run from a committed checkout (git archive HEAD is the installation source).
Every profile and both revisions of the marketplace are disposable.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import time
import threading
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = "salesforce-docs@salesforce-docs"
REMOTE = "https://sfdocs-install.invalid/marketplace.git"
MARKER = "sfdocs-install-test-refresh"
URL = "https://developer.salesforce.com/docs/industries/communications/guide/TMF622v5.md"
TOOLS = {"sfdocs_get_area", "sfdocs_get_view", "sfdocs_list_areas", "sfdocs_search_pages"}
SKILL = Path("skills/salesforce-docs/SKILL.md")
INDEX = Path("industries-integrations/index.md")


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def cli_argv(args, env):
    executable = shutil.which(str(args[0]), path=env.get("PATH"))
    require(executable, f"Executable not found: {args[0]}")
    # Windows npm installs command shims. Use the actual package entry point
    # for the pinned host CLIs to avoid cmd.exe quoting of paths with spaces.
    packages = {"claude": "@anthropic-ai/claude-code", "codex": "@openai/codex"}
    if os.name == "nt" and Path(executable).suffix.lower() == ".cmd" and args[0] in packages:
        package = Path(executable).parent / "node_modules" / packages[args[0]]
        metadata = package / "package.json"
        if metadata.is_file():
            entry = read_json(metadata)["bin"]
            entry = entry if isinstance(entry, str) else entry[args[0]]
            target = package / entry
            require(target.is_file(), f"npm entry point not found: {target}")
            if target.suffix.lower() in {".js", ".mjs", ".cjs"}:
                return cli_argv(["node", target, *args[1:]], env)
            if target.suffix.lower() == ".exe":
                executable = str(target)
    return [executable, *map(str, args[1:])]


def command(args, env, cwd, timeout=120):
    argv = cli_argv(args, env)
    result = subprocess.run(argv, cwd=cwd, env=env, text=True, encoding="utf-8",
                            errors="replace", capture_output=True, timeout=timeout)
    require(result.returncode == 0,
            f"{args[:3]} failed ({result.returncode}):\n{result.stdout}\n{result.stderr}")
    return result.stdout


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


class Rpc:
    """Line-delimited JSON-RPC with bounded reads and deterministic cleanup."""
    def __init__(self, args, env, cwd):
        self.stderr = tempfile.TemporaryFile(mode="w+b")
        self.p = subprocess.Popen(args, env=env, cwd=cwd, stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=self.stderr,
                                  text=True, encoding="utf-8", errors="strict", bufsize=1)
        self.messages = queue.Queue()
        self.id = 0

        def read():
            try:
                for line in self.p.stdout:
                    self.messages.put(json.loads(line))
            except Exception as exc:
                self.messages.put(exc)
            finally:
                self.messages.put(EOFError("JSON-RPC process closed stdout"))

        self.reader = threading.Thread(target=read, daemon=True)
        self.reader.start()

    def send(self, message):
        self.p.stdin.write(json.dumps(message) + "\n")
        self.p.stdin.flush()

    def call(self, method, params=None, *, mcp=False, timeout=60):
        self.id += 1
        msg = {"id": self.id, "method": method}
        if params is not None:
            msg["params"] = params
        if mcp:
            msg["jsonrpc"] = "2.0"
        self.send(msg)
        deadline = time.monotonic() + timeout
        while True:
            try:
                result = self.messages.get(timeout=max(0, deadline - time.monotonic()))
            except queue.Empty:
                raise TimeoutError(f"{method} timed out") from None
            if isinstance(result, Exception):
                raise result
            if result.get("id") != self.id:
                continue
            require("error" not in result, f"{method}: {result.get('error')}")
            return result["result"]

    def __enter__(self):
        return self

    def __exit__(self, typ, value, tb):
        try:
            self.p.stdin.close()
            try:
                self.p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.p.kill()
                self.p.wait(timeout=5)
            self.reader.join(timeout=5)
            self.p.stdout.close()
            if typ:
                self.stderr.seek(0)
                print(self.stderr.read().decode("utf-8", "replace")[-5000:], file=sys.stderr)
        finally:
            self.stderr.close()


def profile(base):
    env = os.environ.copy()
    # Do not let real profiles, provider keys, inherited catalog paths or Git
    # config contaminate the test. Deliberately poison the transport.
    for key in list(env):
        if (key.startswith(("GIT_", "CODEX_", "CLAUDE_", "ANTHROPIC_", "OPENAI_"))
                or key in {"SF_DOCS_ROOT", "TRANSPORT", "GH_TOKEN", "GITHUB_TOKEN",
                           "XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME"}):
            env.pop(key)
    home = base / "isolated home"
    for folder in (home, home / ".codex", home / ".claude", home / "config",
                   home / "data", home / "cache", home / "appdata", home / "localappdata"):
        folder.mkdir(parents=True, exist_ok=True)
    git_config = home / "empty.gitconfig"
    git_config.touch()
    env.update(HOME=str(home), USERPROFILE=str(home), CODEX_HOME=str(home / ".codex"),
               CLAUDE_CONFIG_DIR=str(home / ".claude"), XDG_CONFIG_HOME=str(home / "config"),
               XDG_DATA_HOME=str(home / "data"), XDG_CACHE_HOME=str(home / "cache"),
               APPDATA=str(home / "appdata"), LOCALAPPDATA=str(home / "localappdata"),
               TRANSPORT="http", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=str(git_config),
               GIT_TERMINAL_PROMPT="0", GIT_ALLOW_PROTOCOL="file",
               CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
               CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL="1",
               DISABLE_AUTOUPDATER="1", CI="true")
    # Keep a caller-supplied Git Bash path for native Windows Claude Code.
    if "CLAUDE_CODE_GIT_BASH_PATH" in os.environ:
        env["CLAUDE_CODE_GIT_BASH_PATH"] = os.environ["CLAUDE_CODE_GIT_BASH_PATH"]
    return env


def make_marketplace(base, env):
    market = base / "marketplace source"
    market.mkdir()
    archive = base / "snapshot.zip"
    command(["git", "archive", "--format=zip", "-o", archive, "HEAD"], env, ROOT)
    with zipfile.ZipFile(archive) as z:
        z.extractall(market)
    archive.unlink()
    require(not (market / "mcp/node_modules").exists(), "unexpected node_modules")
    command(["git", "init", "-b", "master"], env, market)
    commit(market, env, "Initial test snapshot")
    # Exercise genuine Git marketplace add/refresh without remote Git or
    # changing any real repository. Only the reserved .invalid URL is rewritten.
    env.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0=f"url.{market.as_uri()}.insteadOf",
               GIT_CONFIG_VALUE_0=REMOTE)
    return market


def commit(market, env, message):
    command(["git", "add", "."], env, market)
    command(["git", "-c", "user.name=Installation test", "-c", "user.email=test@example.invalid",
             "commit", "-m", message], env, market)


def refresh(market, env):
    manifest = market / ".codex-plugin/plugin.json"
    data = read_json(manifest)
    a, b, c = map(int, data["version"].split("."))
    data["version"] = f"{a}.{b}.{c + 1}"
    manifest.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    # Synthetic fixture marker, never published. Reuse an existing catalog URL.
    for path, addition in ((market / SKILL, f"\n<!-- {MARKER} -->\n"),
                           (market / INDEX, f"\n| {MARKER} | {URL} |\n")):
        with path.open("a", encoding="utf-8") as file:
            file.write(addition)
    commit(market, env, "Refresh catalog and skill")
    return data["version"]


def check_cache(installed, market, updated):
    require(installed.is_dir(), f"install path missing: {installed}")
    require(" " in str(installed), "installation path must contain spaces")
    require(installed.resolve() != market.resolve(), "must test installed copy, not source")
    for path in (SKILL, INDEX, Path("mcp/bundle/server.mjs"),
                 Path("salesforce-platform-docs-content-list.md"), Path("views/communications.md"),
                 Path("scripts/find.py"), Path("scripts/catalog_status.py")):
        require((installed / path).read_bytes() == (market / path).read_bytes(),
                f"stale or absent installed file: {path}")
    skill = (installed / SKILL).read_text(encoding="utf-8")
    require(re.search(r"(?m)^name: salesforce-docs$", skill), "wrong skill name")
    require("sfdocs_search_pages" in skill and "TMF622" in skill, "skill instructions missing")
    require((MARKER in skill) == updated, "wrong skill revision")
    require(not (installed / "mcp/node_modules").exists(), "plugin must work without npm install")


def probe(config, installed, env, work, updated):
    # Exercise the skill's documented fallback from an unrelated directory,
    # including the installed path with spaces. Use this interpreter on either OS.
    fallback = command([sys.executable, "-B", installed / "scripts/find.py", "TMF622",
                        "--area", "industries-integrations", "--limit", "0"], env, work)
    require(URL in fallback, "skill's Python fallback lost the TMF622 v5 URL")
    require(config["env"]["TRANSPORT"] == "stdio", "TRANSPORT regression")
    args = [arg.replace("${CLAUDE_PLUGIN_ROOT}", str(installed)) for arg in config["args"]]
    cwd = work if "cwd" not in config else (installed / config["cwd"]).resolve()
    child_env = {**env, **config["env"]}
    exe = shutil.which(config["command"], path=env["PATH"])
    require(exe, "configured node executable missing")
    with Rpc([exe, *args], child_env, cwd) as rpc:
        init = rpc.call("initialize", {"protocolVersion": "2025-11-25", "capabilities": {},
                                      "clientInfo": {"name": "install-smoke", "version": "1"}}, mcp=True)
        require(init["serverInfo"]["name"] == "salesforce-docs-mcp-server", "unexpected server")
        rpc.send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        tools = rpc.call("tools/list", {}, mcp=True)["tools"]
        require({t["name"] for t in tools} == TOOLS, "tool set mismatch")
        require(all(t["annotations"]["readOnlyHint"] for t in tools), "tool not read-only")

        def call(name, arguments):
            res = rpc.call("tools/call", {"name": name, "arguments": arguments}, mcp=True)
            require(not res.get("isError"), f"{name} returned error: {res}")
            return res

        def search(query):
            return call("sfdocs_search_pages", {"query": query, "area": "industries-integrations",
                        "response_format": "json"})["structuredContent"]

        pages = search("TMF622")
        require(pages["total"] >= 5 and pages["pages"], "TMF622 missing")
        require(all(p["area"] == "industries-integrations" and
                    p["url"].startswith("https://developer.salesforce.com/")
                    for p in pages["pages"]), "invalid TMF622 results")
        require(any(p["url"] == URL for p in pages["pages"]), "TMF622 v5 canonical URL missing")
        areas = call("sfdocs_list_areas", {"query": "TM Forum", "response_format": "json"})
        require(any(a["area"] == "industries-integrations" for a in areas["structuredContent"]["areas"]),
                "TMF area not discoverable")
        area = call("sfdocs_get_area", {"area": "industries-integrations", "response_format": "json"})
        require(area["structuredContent"]["pages"] > 0, "area has no pages")
        view = call("sfdocs_get_view", {"name": "communications", "section": "TM Forum"})
        require("TMF622 v5 Product Ordering" in view["content"][0]["text"], "TMF view missing")
        marker = search(MARKER)
        require(marker["total"] == int(updated), "server is using a stale/wrong catalog")
    print(f"PASS MCP and TMF622; refresh={updated}; {installed}", flush=True)


def codex_state(env, work, expected_version):
    data = json.loads(command(["codex", "plugin", "list", "--json"], env, work))
    items = [p for p in data["installed"] if p["pluginId"] == PLUGIN]
    require(len(items) == 1 and items[0]["enabled"] and items[0]["version"] == expected_version,
            f"Codex install not enabled/current: {items}")
    servers = json.loads(command(["codex", "mcp", "list", "--json"], env, work))
    matches = [s for s in servers if s["name"] == "salesforce-docs" and s["enabled"]]
    require(len(matches) == 1, "Codex did not register the plugin MCP server")
    transport = matches[0]["transport"]
    require(transport["type"] == "stdio", "Codex registered non-stdio transport")
    installed = Path(transport["cwd"]).resolve()
    # Actual host discovery and MCP initialization (no LLM/API key necessary).
    with Rpc(cli_argv(["codex", "app-server", "--listen", "stdio://"], env), env, work) as rpc:
        rpc.call("initialize", {"clientInfo": {"name": "sfdocs-install-smoke", "version": "1"}})
        rpc.send({"method": "initialized"})
        skills = rpc.call("skills/list", {"cwds": [str(work)]})["data"]
        visible = [s for entry in skills for s in entry["skills"] if s.get("pluginId") == PLUGIN]
        require(any(s["name"] == "salesforce-docs:salesforce-docs" and s["enabled"]
                    and Path(s["path"]).resolve() == (installed / SKILL).resolve()
                    for s in visible), "Codex skill not discovered from installed copy")
        status = rpc.call("mcpServerStatus/list", {})["data"]
        require(any(s["name"] == "salesforce-docs" and set(s["tools"]) == TOOLS for s in status),
                "Codex could not initialize plugin MCP")
    return installed, transport


def trust_test_folder(env, work):
    """Accept folder trust for the empty test project, in the disposable profile only.

    `claude mcp list` does not contact any server in a folder that is not trusted, and
    trust is normally given in an interactive dialog.
    """
    state = Path(env["CLAUDE_CONFIG_DIR"]) / ".claude.json"
    require(state.resolve().is_relative_to(Path(env["HOME"])), "refusing to edit a real Claude profile")
    data = read_json(state) if state.is_file() else {}
    # Windows: the project key may use either path separator.
    for key in {str(work), work.as_posix()}:
        data.setdefault("projects", {}).setdefault(key, {})["hasTrustDialogAccepted"] = True
    state.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def claude_state(env, work):
    data = json.loads(command(["claude", "plugin", "list", "--json"], env, work))
    if isinstance(data, dict):
        data = data["installed"]
    items = [p for p in data if p.get("id", p.get("pluginId")) == PLUGIN]
    require(len(items) == 1, f"Claude install not listed: {items}")
    item = items[0]
    require(item.get("enabled", item.get("isEnabled", False)), "Claude plugin not enabled")
    require(not item.get("errors"), f"Claude plugin reports errors: {item.get('errors')}")
    installed = Path(item["installPath"]).resolve()
    # Claude's MCP CLI checks connectivity. The skill file itself is checked
    # independently; interactive slash-command discovery is a manual gate.
    output = command(["claude", "mcp", "list"], env, work)
    require(any("salesforce-docs" in line and "connected" in line.lower()
                and "disconnected" not in line.lower() and "not connected" not in line.lower()
                for line in output.splitlines()), f"Claude MCP not connected: {output}")
    config = read_json(installed / ".claude-plugin/plugin.json")["mcpServers"]["salesforce-docs"]
    return installed, config


def test_host(host, base):
    env = profile(base)
    work = base / "unrelated project"
    work.mkdir()
    market = make_marketplace(base, env)
    print(f"{host}: {command([host, '--version'], env, work).strip()}", flush=True)
    if host == "codex":
        command([host, "plugin", "marketplace", "add", REMOTE], env, work)
        command([host, "plugin", "add", PLUGIN], env, work)
        version = read_json(market / ".codex-plugin/plugin.json")["version"]
        installed, config = codex_state(env, work, version)
    else:
        command([host, "plugin", "marketplace", "add", REMOTE], env, work)
        command([host, "plugin", "install", PLUGIN, "--scope", "user"], env, work)
        trust_test_folder(env, work)
        installed, config = claude_state(env, work)
    require(installed.is_relative_to(Path(env["HOME"])), "install escaped the test profile")
    check_cache(installed, market, False)
    probe(config, installed, env, work, False)
    version = refresh(market, env)
    if host == "codex":
        result = json.loads(command([host, "plugin", "marketplace", "upgrade", "salesforce-docs",
                                     "--json"], env, work))
        require(not result["errors"] and result["upgradedRoots"], f"marketplace upgrade failed: {result}")
        installed, config = codex_state(env, work, version)
    else:
        command([host, "plugin", "marketplace", "update", "salesforce-docs"], env, work)
        command([host, "plugin", "update", PLUGIN, "--scope", "user"], env, work)
        installed, config = claude_state(env, work)
    require(installed.is_relative_to(Path(env["HOME"])), "update escaped the test profile")
    check_cache(installed, market, True)
    probe(config, installed, env, work, True)
    print(f"PASS {host}: fresh install + refresh", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", choices=("claude", "codex", "both"), default="both")
    args = parser.parse_args()
    hosts = ("claude", "codex") if args.host == "both" else (args.host,)
    for host in hosts:
        # Missing CLI is a test failure, never an implicit skip in CI.
        require(shutil.which(host), f"Install {host} CLI first (or explicitly select the other host)")
        with tempfile.TemporaryDirectory(prefix=f"sfdocs {host} install ") as root:
            test_host(host, Path(root).resolve())


if __name__ == "__main__":
    main()
