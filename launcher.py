import json
import os
import platform
import subprocess
import sys
import threading
import urllib.request
import urllib.error
import webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

APP_NAME = "Resolve RP Launcher"
APP_VERSION = "0.1.0"
SERVER_CODE = "plqyaa"
SERVER_JOIN = "https://cfx.re/join/plqyaa"
DISCORD_URL = "https://discord.gg/resolverp"
API_URL = f"https://servers-frontend.fivem.net/api/servers/single/{SERVER_CODE}"
GITHUB_RELEASES = "https://api.github.com/repos/{repo}/releases/latest"
GOLD = "#D9A928"
GOLD_LIGHT = "#F4D477"
BG = "#101010"
PANEL = "#191919"
MUTED = "#AAA18D"
WHITE = "#F5F1E8"


def app_dir():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def read_settings():
    path = app_dir() / "settings.json"
    defaults = {"github_repo": "", "check_updates_on_start": True}
    try:
        if path.exists():
            defaults.update(json.loads(path.read_text(encoding="utf-8")))
    except Exception:
        pass
    return defaults


def get_json(url, timeout=8):
    req = urllib.request.Request(url, headers={"User-Agent": "Resolve-RP-Launcher"})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


class ResolveLauncher:
    def __init__(self, root):
        self.root = root
        self.settings = read_settings()
        self.root.title(APP_NAME)
        self.root.geometry("1060x700")
        self.root.minsize(900, 620)
        self.root.configure(bg=BG)
        self.root.option_add("*Font", "TkDefaultFont")
        self.server_text = tk.StringVar(value="CHECKING SERVER...")
        self.players_text = tk.StringVar(value="Player count loading")
        self.update_text = tk.StringVar(value=f"Launcher v{APP_VERSION}")
        self._build()
        self.root.after(500, self.refresh_status)
        if self.settings.get("check_updates_on_start", True):
            self.root.after(1200, self.check_updates)

    def _build(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=30, pady=(22, 10))
        tk.Label(header, text="RESOLVE RP", fg=GOLD_LIGHT, bg=BG,
                 font=("Segoe UI", 25, "bold")).pack(side="left")
        tk.Label(header, text="OFFICIAL COMMUNITY LAUNCHER", fg=MUTED, bg=BG,
                 font=("Segoe UI", 9, "bold")).pack(side="right", pady=12)

        hero = tk.Frame(self.root, bg=PANEL, highlightthickness=1, highlightbackground="#3B301A")
        hero.pack(fill="both", expand=True, padx=30, pady=10)
        self.art_label = tk.Label(hero, bg=PANEL)
        self.art_label.pack(fill="both", expand=True, padx=12, pady=(12, 0))
        self._load_artwork()

        title = tk.Label(hero, text="YOUR CITY. YOUR STORY.", bg=PANEL, fg=WHITE,
                         font=("Segoe UI", 20, "bold"))
        title.pack(pady=(8, 2))
        tk.Label(hero, text="WELCOME TO RESOLVE ROLEPLAY", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(pady=(0, 12))

        buttons = tk.Frame(hero, bg=PANEL)
        buttons.pack(pady=(0, 16))
        self._button(buttons, "PLAY RESOLVE RP", self.connect, primary=True, width=24).pack(side="left", padx=7)
        self._button(buttons, "JOIN DISCORD", lambda: webbrowser.open(DISCORD_URL), width=16).pack(side="left", padx=7)
        self._button(buttons, "SERVER INFO", lambda: webbrowser.open(SERVER_JOIN), width=14).pack(side="left", padx=7)

        footer = tk.Frame(self.root, bg=BG)
        footer.pack(fill="x", padx=30, pady=(4, 20))
        status = tk.Frame(footer, bg=PANEL, padx=14, pady=10)
        status.pack(side="left", fill="x", expand=True)
        tk.Label(status, text="SERVER STATUS", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        line = tk.Frame(status, bg=PANEL)
        line.pack(fill="x", pady=(3, 0))
        tk.Label(line, textvariable=self.server_text, bg=PANEL, fg=GOLD_LIGHT,
                 font=("Segoe UI", 10, "bold")).pack(side="left")
        tk.Label(line, textvariable=self.players_text, bg=PANEL, fg=WHITE,
                 font=("Segoe UI", 9)).pack(side="right")

        right = tk.Frame(footer, bg=BG)
        right.pack(side="right", padx=(16, 0))
        self._button(right, "CHECK FOR UPDATES", self.check_updates, width=20).pack(side="top", pady=(0, 5))
        self._button(right, "SETTINGS", self.open_settings, width=20).pack(side="top")
        tk.Label(self.root, textvariable=self.update_text, bg=BG, fg="#77716A",
                 font=("Segoe UI", 8)).pack(anchor="e", padx=32, pady=(0, 8))

    def _button(self, parent, label, command, primary=False, width=18):
        bg = GOLD if primary else "#28251F"
        fg = "#17130A" if primary else GOLD_LIGHT
        active = "#F0C85A" if primary else "#3A3325"
        b = tk.Button(parent, text=label, command=command, width=width, height=2,
                      bg=bg, fg=fg, activebackground=active, activeforeground=fg,
                      relief="flat", bd=0, cursor="hand2",
                      font=("Segoe UI", 9, "bold"), padx=10)
        return b

    def _load_artwork(self):
        try:
            from PIL import Image, ImageTk
            path = app_dir() / "assets" / "resolve_rp_artwork.webp"
            if not path.exists() and getattr(sys, "frozen", False):
                path = Path(getattr(sys, "_MEIPASS", app_dir())) / "assets" / "resolve_rp_artwork.webp"
            img = Image.open(path).convert("RGB")
            max_w, max_h = 970, 390
            img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
            self._art = ImageTk.PhotoImage(img)
            self.art_label.configure(image=self._art)
        except Exception as exc:
            self.art_label.configure(text="RESOLVE RP\nArtwork could not be loaded", fg=GOLD_LIGHT,
                                     font=("Segoe UI", 24, "bold"), height=12)

    def connect(self):
        # FiveM registers the fivem:// protocol. The CFX join URL is retained as a fallback.
        if platform.system() == "Windows":
            try:
                os.startfile(f"fivem://connect/cfx.re/join/{SERVER_CODE}")
                return
            except Exception:
                pass
        try:
            webbrowser.open(SERVER_JOIN)
        except Exception as exc:
            messagebox.showerror("Unable to connect", f"Could not open FiveM.\n\n{exc}")

    def refresh_status(self):
        self.server_text.set("CHECKING SERVER...")
        def worker():
            try:
                data = get_json(API_URL)
                d = data.get("Data", {}) if isinstance(data, dict) else {}
                clients = d.get("clients")
                maximum = d.get("sv_maxclients")
                hostname = d.get("hostname", "Resolve RP")
                online = clients is not None
                status = "ONLINE" if online else "STATUS UNKNOWN"
                players = f"{clients}/{maximum} players" if clients is not None and maximum is not None else "Player count unavailable"
            except Exception:
                status, players = "STATUS UNAVAILABLE", "Could not retrieve live server data"
            self.root.after(0, lambda: self.server_text.set(status))
            self.root.after(0, lambda: self.players_text.set(players))
        threading.Thread(target=worker, daemon=True).start()

    def check_updates(self):
        repo = self.settings.get("github_repo", "").strip()
        if not repo:
            self.update_text.set(f"Launcher v{APP_VERSION} • update source not configured")
            messagebox.showinfo("Update checking", "Automatic update checking is ready, but it needs a GitHub Releases repository.\n\nOpen Settings and enter your repository as owner/repository (for example: ResolveRP/launcher).")
            return
        self.update_text.set("Checking for launcher updates...")
        def worker():
            try:
                release = get_json(GITHUB_RELEASES.format(repo=repo), timeout=10)
                tag = str(release.get("tag_name", "")).lstrip("v")
                url = release.get("html_url", "")
                newer = self._version_tuple(tag) > self._version_tuple(APP_VERSION)
                if newer:
                    msg = ("update", tag, url, release.get("name") or tag)
                else:
                    msg = ("current", tag, url, "")
            except Exception as exc:
                msg = ("error", "", "", str(exc))
            self.root.after(0, lambda: self._show_update_result(msg))
        threading.Thread(target=worker, daemon=True).start()

    @staticmethod
    def _version_tuple(value):
        try:
            return tuple(int(x) for x in value.split(".")[:3])
        except Exception:
            return (0, 0, 0)

    def _show_update_result(self, result):
        state, tag, url, detail = result
        if state == "update":
            self.update_text.set(f"Update available: v{tag}")
            if messagebox.askyesno("Launcher update available", f"{detail} is available.\n\nOpen the release page now?"):
                webbrowser.open(url)
        elif state == "current":
            self.update_text.set(f"Launcher v{APP_VERSION} • up to date")
            messagebox.showinfo("Launcher updates", "You're running the latest launcher version.")
        else:
            self.update_text.set(f"Launcher v{APP_VERSION} • update check failed")
            messagebox.showwarning("Update check failed", f"Could not check for updates.\n\n{detail}")

    def open_settings(self):
        win = tk.Toplevel(self.root)
        win.title("Resolve RP Launcher Settings")
        win.configure(bg=BG)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()
        tk.Label(win, text="LAUNCHER SETTINGS", bg=BG, fg=GOLD_LIGHT,
                 font=("Segoe UI", 15, "bold")).pack(anchor="w", padx=22, pady=(20, 12))
        tk.Label(win, text="GitHub Releases repository (owner/repository)", bg=BG, fg=WHITE,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=22)
        repo_var = tk.StringVar(value=self.settings.get("github_repo", ""))
        entry = tk.Entry(win, textvariable=repo_var, width=42, bg="#252525", fg=WHITE,
                         insertbackground=WHITE, relief="flat")
        entry.pack(padx=22, pady=(6, 8), ipady=7)
        tk.Label(win, text="Used to check for new launcher releases. You can leave this blank until a release repository exists.",
                 bg=BG, fg=MUTED, wraplength=350, justify="left",
                 font=("Segoe UI", 8)).pack(anchor="w", padx=22, pady=(0, 14))
        def save():
            repo = repo_var.get().strip().strip("/")
            if repo and (repo.count("/") != 1 or " " in repo):
                messagebox.showerror("Invalid repository", "Enter the repository as owner/repository.", parent=win)
                return
            self.settings["github_repo"] = repo
            try:
                (app_dir() / "settings.json").write_text(json.dumps(self.settings, indent=2), encoding="utf-8")
            except Exception as exc:
                messagebox.showerror("Could not save", str(exc), parent=win)
                return
            win.destroy()
            self.update_text.set("Update source saved" if repo else f"Launcher v{APP_VERSION}")
        self._button(win, "SAVE SETTINGS", save, primary=True, width=18).pack(pady=(0, 20))


def main():
    root = tk.Tk()
    ResolveLauncher(root)
    root.mainloop()


if __name__ == "__main__":
    main()
