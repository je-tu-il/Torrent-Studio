"""Association Windows des fichiers .torrent et des liens magnet: avec Torrent Studio (HKCU, sans droits admin)."""
import sys
from pathlib import Path

PROG_ID = "TorrentStudio.torrent"


def launch_command() -> str:
    """Commande à exécuter quand Windows ouvre un .torrent / magnet."""
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}" "%1"'
    app = Path(__file__).resolve().parent / "app.py"
    exe = Path(sys.executable)
    pyw = exe.with_name("pythonw.exe")
    return f'"{pyw if pyw.exists() else exe}" "{app}" "%1"'


def register(cmd: str = None) -> dict:
    if sys.platform != "win32":
        return {"success": False, "error": "Windows uniquement"}
    import winreg
    cmd = cmd or launch_command()
    base = r"Software\Classes"

    def setv(path, name, value):
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"{base}\\{path}") as k:
            winreg.SetValueEx(k, name, 0, winreg.REG_SZ, value)

    setv(".torrent", "", PROG_ID)
    setv(".torrent", "Content Type", "application/x-bittorrent")
    setv(f".torrent\\OpenWithProgids", PROG_ID, "")
    setv(PROG_ID, "", "Fichier torrent (Torrent Studio)")
    setv(f"{PROG_ID}\\shell\\open\\command", "", cmd)
    setv("magnet", "", "URL:Magnet Link")
    setv("magnet", "URL Protocol", "")
    setv(r"magnet\shell\open\command", "", cmd)
    try:  # prévenir l'Explorateur du changement
        import ctypes
        ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)
    except Exception:
        pass
    return {"success": True, "command": cmd,
            "note": "Si Windows demande quelle appli utiliser, choisissez Torrent Studio et cochez « Toujours »."}


def is_registered() -> bool:
    if sys.platform != "win32":
        return False
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\.torrent") as k:
            return winreg.QueryValueEx(k, "")[0] == PROG_ID
    except OSError:
        return False


if __name__ == "__main__":
    print(register())
