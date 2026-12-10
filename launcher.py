import json
import os
import platform
import subprocess
import sys
import threading
import urllib.request
import webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

APP_NAME = "Resolve RP Launcher"
APP_VERSION = "0.4.0"
SERVER_CODE = "plqyaa"
SERVER_JOIN = "https://cfx.re/join/plqyaa"
DISCORD_URL = "https://discord.gg/resolverp"
API_URL = f"https://servers-frontend.fivem.net/api/servers/single/{SERVER_CODE}"
GITHUB_RELEASES = "https://api.github.com/repos/{repo}/releases/latest"

BG = "#030303"
SURFACE = "#090909"
SURFACE_2 = "#101010"
SURFACE_3 = "#181818"
GOLD = "#D9A52B"
GOLD_BRIGHT = "#F4C75A"
GOLD_DARK = "#8D6418"
WHITE = "#F5F3ED"
MUTED = "#A6A39B"
GREEN = "#54D17A"
RED = "#E07862"


def app_dir():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def resource_path(relative):
    base = Path(getattr(sys, "_MEIPASS", app_dir()))
    candidate = base / relative
    if candidate.exists():
        return candidate
    return app_dir() / relative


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
        self.root.title(f"{APP_NAME}  •  v{APP_VERSION}")
        self.root.geometry("1240x820")
        self.root.minsize(1050, 720)
        self.root.configure(bg=BG)
        self.root.option_add("*Font", ("Segoe UI", 10))
        self.server_text = tk.StringVar(value="CHECKING")
        self.players_text = tk.StringVar(value="— / —")
        self.footer_text = tk.StringVar(value=f"Launcher v{APP_VERSION}  •  Checking server connection…")
        self.current_page = "HOME"
        self._art = None
        self._brand_logo = None
        self._build_shell()
        self.show_page("HOME")
        self.root.after(400, self.refresh_status)
        self.root.after(60000, self._schedule_status_refresh)
        if self.settings.get("check_updates_on_start", True):
            self.root.after(1300, self.check_updates)

    def _build_shell(self):
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(2, weight=1)

        # Header / brand bar - near-black with the supplied Resolve RP logo on the right
        header = tk.Frame(self.root, bg="#000000", height=66)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        header.grid_columnconfigure(0, weight=1)
        tk.Label(header, text=f"Resolve RP Launcher  v{APP_VERSION}", bg="#000000", fg=WHITE,
                 font=("Segoe UI", 17, "bold")).grid(row=0, column=0, sticky="w", padx=26, pady=8)
        try:
            from PIL import Image, ImageTk
            logo_path = resource_path("assets/resolve_rp_logo.webp")
            logo = Image.open(logo_path).convert("RGBA")
            logo.thumbnail((112, 58), Image.Resampling.LANCZOS)
            self._brand_logo = ImageTk.PhotoImage(logo)
            tk.Label(header, image=self._brand_logo, bg="#000000", bd=0).grid(
                row=0, column=1, sticky="e", padx=(10, 24), pady=3)
        except Exception:
            tk.Label(header, text="RESOLVE RP", bg="#000000", fg=GOLD_BRIGHT,
                     font=("Segoe UI", 12, "bold")).grid(row=0, column=1, sticky="e", padx=24)

        # Navigation strip
        nav = tk.Frame(self.root, bg="#050505", height=62,
                       highlightthickness=1, highlightbackground="#403319")
        nav.grid(row=1, column=0, sticky="ew")
        nav.grid_propagate(False)
        for i in range(5):
            nav.grid_columnconfigure(i, weight=1, uniform="nav")
        nav_items = [("⌂", "HOME"), ("▤", "NEWS"), ("⇩", "UPDATES"), ("⚙", "SETTINGS"), ("◉", "SUPPORT")]
        self.nav_buttons = {}
        for i, (symbol, name) in enumerate(nav_items):
            btn = tk.Button(nav, text=f"{symbol}   {name}", command=lambda p=name: self.show_page(p),
                            bg="#050505", fg=WHITE, activebackground="#211A0B", activeforeground=GOLD_BRIGHT,
                            relief="flat", bd=0, cursor="hand2", font=("Segoe UI", 10, "bold"),
                            pady=15, highlightthickness=0)
            btn.grid(row=0, column=i, sticky="nsew", padx=2, pady=2)
            self.nav_buttons[name] = btn

        # Content area and persistent bottom status/footer
        self.content = tk.Frame(self.root, bg=BG)
        self.content.grid(row=2, column=0, sticky="nsew", padx=28, pady=(22, 14))
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        bottom = tk.Frame(self.root, bg="#050505", height=58,
                          highlightthickness=1, highlightbackground="#28251E")
        bottom.grid(row=3, column=0, sticky="ew")
        bottom.grid_propagate(False)
        bottom.grid_columnconfigure(1, weight=1)
        tk.Label(bottom, text="●", bg="#050505", fg=GOLD,
                 font=("Segoe UI", 13, "bold")).grid(row=0, column=0, padx=(22, 9), pady=14)
        tk.Label(bottom, textvariable=self.footer_text, bg="#050505", fg="#C9C5BA",
                 font=("Segoe UI", 9)).grid(row=0, column=1, sticky="w")
        tk.Label(bottom, text="POWERED BY  RESOLVE RP", bg="#050505", fg=MUTED,
                 font=("Segoe UI", 8, "bold")).grid(row=0, column=2, padx=24)

    def _clear_content(self):
        for child in self.content.winfo_children():
            child.destroy()

    def _card(self, parent, **kwargs):
        return tk.Frame(parent, bg=kwargs.get("bg", SURFACE), bd=0,
                        highlightthickness=1, highlightbackground=kwargs.get("border", "#37301F"))

    def _action_button(self, parent, text, command, primary=False, width=None):
        bg = GOLD if primary else SURFACE_3
        fg = "#17130A" if primary else WHITE
        hover = GOLD_BRIGHT if primary else "#34302A"
        border = GOLD_BRIGHT if primary else "#665027"
        btn = tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                        activebackground=hover, activeforeground=fg, relief="flat", bd=0,
                        cursor="hand2", font=("Segoe UI", 10, "bold"), padx=22, pady=13,
                        highlightthickness=1, highlightbackground=border, highlightcolor=border)
        if width:
            btn.configure(width=width)
        btn.bind("<Enter>", lambda _e: btn.configure(bg=hover))
        btn.bind("<Leave>", lambda _e: btn.configure(bg=bg))
        return btn

    def _section_title(self, parent, eyebrow, title, subtitle=""):
        tk.Label(parent, text=eyebrow, bg=parent.cget("bg"), fg=GOLD,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(parent, text=title, bg=parent.cget("bg"), fg=WHITE,
                 font=("Segoe UI", 23, "bold")).pack(anchor="w", pady=(3, 2))
        if subtitle:
            tk.Label(parent, text=subtitle, bg=parent.cget("bg"), fg=MUTED,
                     font=("Segoe UI", 10)).pack(anchor="w")

    def show_page(self, page):
        self.current_page = page
        self._clear_content()
        for name, btn in self.nav_buttons.items():
            active = name == page
            btn.configure(bg="#211A0B" if active else "#050505",
                          fg=GOLD_BRIGHT if active else WHITE,
                          highlightthickness=1 if active else 0,
                          highlightbackground=GOLD_DARK)
        if page == "HOME":
            self._home_page()
        elif page == "NEWS":
            self._news_page()
        elif page == "UPDATES":
            self._updates_page()
        elif page == "SETTINGS":
            self._settings_page()
        elif page == "SUPPORT":
            self._support_page()

    def _home_page(self):
        wrap = tk.Frame(self.content, bg=BG)
        wrap.grid(row=0, column=0, sticky="nsew")
        wrap.grid_columnconfigure(0, weight=1)
        wrap.grid_rowconfigure(0, weight=1)

        hero = self._card(wrap, bg="#090909", border="#6A4D1D")
        hero.grid(row=0, column=0, sticky="nsew")
        hero.grid_columnconfigure(0, weight=5)
        hero.grid_columnconfigure(1, weight=6)
        hero.grid_rowconfigure(0, weight=1)

        visual = tk.Frame(hero, bg="#030303")
        visual.grid(row=0, column=0, sticky="nsew", padx=(1, 0), pady=1)
        visual.grid_rowconfigure(0, weight=1)
        visual.grid_columnconfigure(0, weight=1)
        self.art_label = tk.Label(visual, bg="#030303", bd=0)
        self.art_label.grid(row=0, column=0, sticky="nsew", padx=18, pady=18)
        self._load_artwork((440, 500))

        details = tk.Frame(hero, bg="#090909")
        details.grid(row=0, column=1, sticky="nsew", padx=(24, 34), pady=34)
        details.grid_columnconfigure(0, weight=1)
        tk.Label(details, text="WELCOME TO", bg="#090909", fg=GOLD,
                 font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky="w", pady=(10, 2))
        tk.Label(details, text="RESOLVE RP", bg="#090909", fg=WHITE,
                 font=("Segoe UI", 34, "bold")).grid(row=1, column=0, sticky="w")
        tk.Label(details, text="YOUR CITY. YOUR STORY.", bg="#090909", fg=GOLD_BRIGHT,
                 font=("Segoe UI", 15, "bold")).grid(row=2, column=0, sticky="w", pady=(4, 12))
        tk.Frame(details, bg=GOLD_DARK, height=2).grid(row=3, column=0, sticky="ew", pady=(0, 17))
        tk.Label(details, text="Build your story. Find your people. Make your mark.\nYour next chapter starts in the city.",
                 bg="#090909", fg="#C5C1B8", justify="left", font=("Segoe UI", 11),
                 wraplength=440).grid(row=4, column=0, sticky="w", pady=(0, 24))
        self._action_button(details, "▶   PLAY RESOLVE RP", self.connect, primary=True).grid(
            row=5, column=0, sticky="ew", pady=(0, 10), ipady=3)
        secondary = tk.Frame(details, bg="#090909")
        secondary.grid(row=6, column=0, sticky="ew")
        secondary.grid_columnconfigure(0, weight=1)
        secondary.grid_columnconfigure(1, weight=1)
        self._action_button(secondary, "JOIN DISCORD", lambda: webbrowser.open(DISCORD_URL)).grid(
            row=0, column=0, sticky="ew", padx=(0, 6))
        self._action_button(secondary, "SERVER INFO", lambda: webbrowser.open(SERVER_JOIN)).grid(
            row=0, column=1, sticky="ew", padx=(6, 0))

        # Live information strip
        info = tk.Frame(wrap, bg=BG)
        info.grid(row=1, column=0, sticky="ew", pady=(16, 0))
        for i in range(3):
            info.grid_columnconfigure(i, weight=1, uniform="stats")
        self._stat_tile(info, 0, "SERVER STATUS", self.server_text, "●", GOLD_BRIGHT)
        self._stat_tile(info, 1, "PLAYERS ONLINE", self.players_text, "♟", WHITE)
        self._stat_tile(info, 2, "SERVER CONNECT", tk.StringVar(value=f"cfx.re/join/{SERVER_CODE}"), "↗", GOLD_BRIGHT)

    def _stat_tile(self, parent, column, label, value_var, symbol, value_color):
        tile = tk.Frame(parent, bg=SURFACE, highlightthickness=1, highlightbackground="#3B321F", padx=18, pady=13)
        tile.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 6, 6 if column < 2 else 0))
        tk.Label(tile, text=symbol, bg=SURFACE, fg=GOLD,
                 font=("Segoe UI Symbol", 19, "bold")).pack(side="left", padx=(0, 13))
        textwrap = tk.Frame(tile, bg=SURFACE)
        textwrap.pack(side="left", fill="x", expand=True)
        tk.Label(textwrap, text=label, bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(textwrap, textvariable=value_var, bg=SURFACE, fg=value_color,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(3, 0))

    def _load_artwork(self, size):
        try:
            from PIL import Image, ImageTk
            path = resource_path("assets/resolve_rp_artwork.webp")
            img = Image.open(path).convert("RGB")
            img.thumbnail(size, Image.Resampling.LANCZOS)
            self._art = ImageTk.PhotoImage(img)
            self.art_label.configure(image=self._art)
        except Exception:
            self.art_label.configure(text="RESOLVE RP", fg=GOLD_BRIGHT, bg="#030303",
                                     font=("Segoe UI", 30, "bold"))

    def _news_page(self):
        panel = self._card(self.content, bg=SURFACE)
        panel.grid(row=0, column=0, sticky="nsew")
        inner = tk.Frame(panel, bg=SURFACE)
        inner.pack(fill="both", expand=True, padx=36, pady=34)
        self._section_title(inner, "CITY BULLETIN", "News & Announcements",
                            "Official updates from the Resolve RP team.")
        tk.Frame(inner, bg="#3A301F", height=1).pack(fill="x", pady=24)
        tk.Label(inner, text="NO ANNOUNCEMENTS PUBLISHED", bg=SURFACE, fg=GOLD_BRIGHT,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(12, 7))
        tk.Label(inner, text="When the team posts an update, this is where it will appear.",
                 bg=SURFACE, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w")
        self._action_button(inner, "OPEN COMMUNITY DISCORD", lambda: webbrowser.open(DISCORD_URL)).pack(anchor="w", pady=25)

    def _updates_page(self):
        panel = self._card(self.content, bg=SURFACE)
        panel.grid(row=0, column=0, sticky="nsew")
        inner = tk.Frame(panel, bg=SURFACE)
        inner.pack(fill="both", expand=True, padx=36, pady=34)
        self._section_title(inner, "LAUNCHER MAINTENANCE", "Updates",
                            "Check the official GitHub release feed for a newer launcher version.")
        tk.Frame(inner, bg="#3A301F", height=1).pack(fill="x", pady=24)
        tk.Label(inner, text=f"INSTALLED VERSION   {APP_VERSION}", bg=SURFACE, fg=WHITE,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(6, 8))
        tk.Label(inner, textvariable=self.footer_text, bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 18))
        self._action_button(inner, "CHECK FOR UPDATES", self.check_updates, primary=True).pack(anchor="w")
        tk.Label(inner, text="Note: this build checks GitHub Releases and opens the release page. It does not silently install updates.",
                 bg=SURFACE, fg=MUTED, wraplength=760, justify="left",
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(22, 0))

    def _settings_page(self):
        panel = self._card(self.content, bg=SURFACE)
        panel.grid(row=0, column=0, sticky="nsew")
        inner = tk.Frame(panel, bg=SURFACE)
        inner.pack(fill="both", expand=True, padx=36, pady=34)
        self._section_title(inner, "PREFERENCES", "Launcher Settings",
                            "Configure where the launcher checks for new versions.")
        tk.Frame(inner, bg="#3A301F", height=1).pack(fill="x", pady=24)
        tk.Label(inner, text="GITHUB RELEASES REPOSITORY", bg=SURFACE, fg=WHITE,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(inner, text="Format: owner/repository  •  Example: projectname/ResolveRP-Launcher",
                 bg=SURFACE, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w", pady=(4, 9))
        self.repo_var = tk.StringVar(value=self.settings.get("github_repo", ""))
        entry = tk.Entry(inner, textvariable=self.repo_var, bg="#202328", fg=WHITE,
                         insertbackground=WHITE, relief="flat", font=("Segoe UI", 10),
                         highlightthickness=1, highlightbackground="#5A4827", width=52)
        entry.pack(anchor="w", ipady=9, pady=(0, 16))
        self._action_button(inner, "SAVE SETTINGS", self.save_settings, primary=True).pack(anchor="w")
        tk.Label(inner, text="Automatic update checks run at startup when enabled in settings.json.",
                 bg=SURFACE, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(20, 0))

    def _support_page(self):
        panel = self._card(self.content, bg=SURFACE)
        panel.grid(row=0, column=0, sticky="nsew")
        inner = tk.Frame(panel, bg=SURFACE)
        inner.pack(fill="both", expand=True, padx=36, pady=34)
        self._section_title(inner, "NEED A HAND?", "Resolve RP Support",
                            "Join the community Discord for assistance, announcements and server information.")
        tk.Frame(inner, bg="#3A301F", height=1).pack(fill="x", pady=24)
        tk.Label(inner, text="COMMUNITY DISCORD", bg=SURFACE, fg=GOLD_BRIGHT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(8, 5))
        tk.Label(inner, text="discord.gg/resolverp", bg=SURFACE, fg=WHITE,
                 font=("Segoe UI", 11)).pack(anchor="w")
        self._action_button(inner, "JOIN RESOLVE RP DISCORD", lambda: webbrowser.open(DISCORD_URL), primary=True).pack(anchor="w", pady=22)
        self._action_button(inner, "OPEN SERVER CONNECT PAGE", lambda: webbrowser.open(SERVER_JOIN)).pack(anchor="w")

    def save_settings(self):
        repo = self.repo_var.get().strip().strip("/")
        if repo and (repo.count("/") != 1 or " " in repo):
            messagebox.showerror("Invalid repository", "Enter the repository as owner/repository.", parent=self.root)
            return
        self.settings["github_repo"] = repo
        try:
            (app_dir() / "settings.json").write_text(json.dumps(self.settings, indent=2), encoding="utf-8")
        except Exception as exc:
            messagebox.showerror("Could not save settings", str(exc), parent=self.root)
            return
        self.footer_text.set("Update source saved." if repo else f"Launcher v{APP_VERSION}  •  Update source not configured")
        messagebox.showinfo("Settings saved", "Your launcher settings have been saved.", parent=self.root)

    def connect(self):
        if platform.system() == "Windows":
            try:
                os.startfile(f"fivem://connect/cfx.re/join/{SERVER_CODE}")
                return
            except Exception:
                pass
        webbrowser.open(SERVER_JOIN)

    def _schedule_status_refresh(self):
        if self.root.winfo_exists():
            self.refresh_status()
            self.root.after(60000, self._schedule_status_refresh)

    def refresh_status(self):
        def worker():
            try:
                data = get_json(API_URL)
                d = data.get("Data", {}) if isinstance(data, dict) else {}
                clients = d.get("clients")
                maximum = d.get("sv_maxclients")
                if clients is None:
                    status, players, dot = "STATUS UNKNOWN", "Unavailable", GOLD
                else:
                    status, players, dot = "ONLINE", f"{clients} / {maximum or '—'}", GREEN
            except Exception:
                status, players, dot = "UNAVAILABLE", "Unavailable", RED
            try:
                self.root.after(0, lambda: self._apply_status(status, players, dot))
            except Exception:
                pass
        threading.Thread(target=worker, daemon=True).start()

    def _apply_status(self, status, players, dot):
        self.server_text.set(status)
        self.players_text.set(players)
        self.footer_text.set(f"Server {status.lower()}  •  {players} players  •  Launcher v{APP_VERSION}")

    def check_updates(self):
        repo = self.settings.get("github_repo", "").strip()
        if not repo:
            self.footer_text.set(f"Launcher v{APP_VERSION}  •  Update source not configured")
            if self.current_page != "UPDATES":
                messagebox.showinfo("Update checking", "Add your GitHub repository in Settings to check for launcher releases.")
            else:
                messagebox.showinfo("Update checking", "Add your GitHub repository in Settings to check for launcher releases.")
            return
        self.footer_text.set("Checking GitHub for launcher updates…")
        def worker():
            try:
                release = get_json(GITHUB_RELEASES.format(repo=repo), timeout=10)
                tag = str(release.get("tag_name", "")).lstrip("v")
                url = release.get("html_url", "")
                newer = self._version_tuple(tag) > self._version_tuple(APP_VERSION)
                result = ("update", tag, url, release.get("name") or tag) if newer else ("current", tag, url, "")
            except Exception as exc:
                result = ("error", "", "", str(exc))
            try:
                self.root.after(0, lambda: self._show_update_result(result))
            except Exception:
                pass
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
            self.footer_text.set(f"Update available  •  Version {tag}")
            if messagebox.askyesno("Launcher update available", f"{detail} is available.\n\nOpen the release page now?"):
                webbrowser.open(url)
        elif state == "current":
            self.footer_text.set(f"Launcher v{APP_VERSION}  •  Up to date")
            messagebox.showinfo("Launcher updates", "You're running the latest launcher version.")
        else:
            self.footer_text.set(f"Launcher v{APP_VERSION}  •  Update check failed")
            messagebox.showwarning("Update check failed", f"Could not check for updates.\n\n{detail}")


def main():
    root = tk.Tk()
    ResolveLauncher(root)
    root.mainloop()


if __name__ == "__main__":
    main()
