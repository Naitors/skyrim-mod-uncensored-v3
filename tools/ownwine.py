"""A Wine folder of our own, for the two programs of other people that may run on the gaming PC: the one that moves mouths (tools/voice.py)
and BodySlide (tools/shapes.py). It lies with the tools and goes with them. The player's own Wine folders, the game's among them, are never
opened. Nothing is installed into it and nothing asks to be: without that, Wine opens a window about Mono or Gecko and waits for a click."""
import os, shutil, subprocess
TOOLS = os.environ.get('TM_TOOLS') or os.path.join(os.path.expanduser('~'), '.local', 'share', 'tallowmound-tools')
def folder(): return os.path.join(TOOLS, 'wine')
def env(window=False):
    e = {k: v for k, v in os.environ.items() if not k.startswith(('WINE', 'PROTON', 'STEAM_COMPAT')) and (window or k not in ('DISPLAY', 'WAYLAND_DISPLAY'))}
    return dict(e, WINEPREFIX=folder(), WINEDEBUG='-all', WINEDLLOVERRIDES='mscoree,mshtml=;winemenubuilder.exe=d')   # the last one would add entries to the player's own menu
def find(given=None): return given or shutil.which('wine') or shutil.which('wine64')
def ready(wine):
    "Makes the folder, once. It takes a minute the first time, and no program should have that taken off its own time. -> does Wine work here at all?"
    f = folder(); there = lambda: os.path.exists(os.path.join(f, 'system.reg'))
    if there(): return True
    os.makedirs(f, exist_ok=True)
    try: subprocess.run([wine, 'wineboot', '-i'], env=env(), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
    except (OSError, subprocess.TimeoutExpired): stop(wine)
    server(wine, '-w', 90)   # the folder is only written down when the last program in it has gone, some seconds later. Looked at before that, a Wine that works would seem not to
    users = os.path.join(f, 'drive_c', 'users')   # "Documents" and the like are links into his home at first
    for d, ds, fs in os.walk(users):
        for x in ds:
            if os.path.islink(os.path.join(d, x)): os.remove(os.path.join(d, x)); os.makedirs(os.path.join(d, x))
    return there()
def stop(wine):
    "Ends whatever still runs in that folder, and in no other."
    server(wine, '-k', 30)
def server(wine, what, most):
    s = os.path.join(os.path.dirname(shutil.which(wine) or wine), 'wineserver'); s = s if os.path.exists(s) else shutil.which('wineserver')
    if s and os.path.isdir(folder()):
        try: subprocess.run([s, what], env=env(), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=most)
        except (OSError, subprocess.TimeoutExpired): pass
def path(p): return p if os.name == 'nt' else 'Z:' + os.path.abspath(p).replace('/', '\\')
