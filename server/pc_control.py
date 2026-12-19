"""Controles do PC: volume do Windows, app em primeiro plano e energia.

Volume: API Core Audio (IAudioEndpointVolume) chamada direto por ctypes/COM, sem
dependências extras. As chamadas COM rodam numa única thread dedicada (`call`).
"""

from __future__ import annotations

import asyncio
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

IS_WINDOWS = sys.platform == "win32"

# ---------------------------------------------------------------- COM / volume
if IS_WINDOWS:
    import ctypes
    from ctypes import POINTER, byref, c_float, c_void_p, wintypes

    _ole32 = ctypes.OleDLL("ole32")
    _user32 = ctypes.windll.user32

    class _GUID(ctypes.Structure):
        _fields_ = [("d1", ctypes.c_uint32), ("d2", ctypes.c_uint16),
                    ("d3", ctypes.c_uint16), ("d4", ctypes.c_ubyte * 8)]

    def _guid(text: str) -> _GUID:
        g = _GUID()
        _ole32.CLSIDFromString(ctypes.c_wchar_p("{" + text + "}"), byref(g))
        return g

    _CLSID_MMDeviceEnumerator = _guid("BCDE0395-E52F-467C-8E3D-C4579291692E")
    _IID_IMMDeviceEnumerator = _guid("A95664D2-9614-4F35-A746-DE8DB63617E6")
    _IID_IAudioEndpointVolume = _guid("5CDF2C82-841E-4546-9722-0CF74078229A")
    _CLSCTX_ALL = 23
    _E_RENDER, _E_CONSOLE = 0, 0

    def _method(obj: c_void_p, index: int, *argtypes):
        """Método `index` da vtable de um objeto COM (o 1º argumento é o próprio objeto)."""
        vtbl = ctypes.cast(obj, POINTER(POINTER(c_void_p))).contents
        proto = ctypes.WINFUNCTYPE(ctypes.HRESULT, c_void_p, *argtypes)
        fn = proto(vtbl[index])
        return lambda *args: fn(obj, *args)

    def _release(obj: c_void_p) -> None:
        if obj:
            ctypes.WINFUNCTYPE(ctypes.c_ulong, c_void_p)(
                ctypes.cast(obj, POINTER(POINTER(c_void_p))).contents[2])(obj)


def _com_init() -> None:
    if IS_WINDOWS:
        try:
            _ole32.CoInitializeEx(None, 0)  # COINIT_MULTITHREADED
        except OSError:
            pass


_executor = ThreadPoolExecutor(max_workers=1, initializer=_com_init,
                               thread_name_prefix="pc-control")


async def call(fn, *args):
    """Roda `fn` na thread COM dedicada, sem travar o event loop."""
    return await asyncio.get_running_loop().run_in_executor(_executor, fn, *args)


def _with_endpoint(action):
    """Abre o IAudioEndpointVolume do dispositivo de saída padrão e roda `action(ep)`.

    Reaberto a cada chamada: o dispositivo padrão pode mudar (ex.: som pela TV/HDMI).
    """
    enum = c_void_p()
    dev = c_void_p()
    ep = c_void_p()
    try:
        _ole32.CoCreateInstance(byref(_CLSID_MMDeviceEnumerator), None, _CLSCTX_ALL,
                                byref(_IID_IMMDeviceEnumerator), byref(enum))
        _method(enum, 4, ctypes.c_int, ctypes.c_int, POINTER(c_void_p))(
            _E_RENDER, _E_CONSOLE, byref(dev))
        _method(dev, 3, POINTER(_GUID), wintypes.DWORD, c_void_p, POINTER(c_void_p))(
            byref(_IID_IAudioEndpointVolume), _CLSCTX_ALL, None, byref(ep))
        return action(ep)
    finally:
        for obj in (ep, dev, enum):
            _release(obj)


def get_volume() -> dict | None:
    """{"level": 0..100, "muted": bool}, ou None se não houver saída de áudio."""
    if not IS_WINDOWS:
        return None

    def read(ep):
        level = c_float()
        muted = wintypes.BOOL()
        _method(ep, 9, POINTER(c_float))(byref(level))       # GetMasterVolumeLevelScalar
        _method(ep, 15, POINTER(wintypes.BOOL))(byref(muted))  # GetMute
        return {"level": round(level.value * 100), "muted": bool(muted.value)}

    try:
        return _with_endpoint(read)
    except OSError:
        return None


def set_volume(level: float | None = None, muted: bool | None = None) -> dict | None:
    """Ajusta volume (0..100) e/ou mudo. Mexer no volume tira do mudo."""
    if not IS_WINDOWS:
        return None

    def write(ep):
        if level is not None:
            value = max(0.0, min(1.0, level / 100))
            _method(ep, 7, c_float, c_void_p)(value, None)    # SetMasterVolumeLevelScalar
            _method(ep, 14, wintypes.BOOL, c_void_p)(False, None)
        if muted is not None:
            _method(ep, 14, wintypes.BOOL, c_void_p)(bool(muted), None)  # SetMute

    try:
        _with_endpoint(write)
    except OSError:
        return None
    return get_volume()


# ------------------------------------------------------- app em primeiro plano
# Perfis de controles de vídeo no celular, detectados pelo título da janela ativa.
_PROFILES = [
    ("youtube", "YouTube"),
    ("netflix", "Netflix"),
    ("prime", "Prime Video"),
    ("disney", "Disney+"),
]


def foreground_app() -> dict:
    """{"app": perfil ou None, "name": nome amigável}. Não envia o título inteiro."""
    if not IS_WINDOWS:
        return {"app": None, "name": ""}
    hwnd = _user32.GetForegroundWindow()
    n = _user32.GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(n + 1)
    _user32.GetWindowTextW(hwnd, buf, n + 1)
    title = buf.value.lower()
    for key, name in _PROFILES:
        if name.lower() in title:
            return {"app": key, "name": name}
    return {"app": None, "name": ""}


# ---------------------------------------------------------------------- energia
POWER_ACTIONS = ("monitor_off", "sleep", "shutdown")


def power(action: str) -> bool:
    """Executa uma ação de energia. Retorna False se não suportada."""
    if not IS_WINDOWS or action not in POWER_ACTIONS:
        return False
    if action == "monitor_off":
        # Desliga o sinal de vídeo (a TV/monitor entra em espera); mexer o mouse religa.
        _user32.PostMessageW(0xFFFF, 0x0112, 0xF170, 2)  # HWND_BROADCAST, WM_SYSCOMMAND, SC_MONITORPOWER
    elif action == "sleep":
        ctypes.windll.powrprof.SetSuspendState(False, False, False)
    elif action == "shutdown":
        subprocess.Popen(["shutdown", "/s", "/t", "0"],
                         creationflags=subprocess.CREATE_NO_WINDOW)
    return True
