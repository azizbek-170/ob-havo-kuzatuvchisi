import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt

from ob_havo.models import Havo
from ob_havo.settings import settings

# soxta serverdagi haroratlar: O'zbekistonning 14 hududi (internet kerak emas)
_HARORAT = {
    "Andijon": 14.0,
    "Buxoro": 18.0,
    "Farg'ona": 15.0,
    "Jizzax": 16.0,
    "Namangan": 14.0,
    "Navoiy": 19.0,
    "Qashqadaryo": 20.0,
    "Qoraqalpog'iston": 11.0,
    "Samarqand": 12.0,
    "Sirdaryo": 17.0,
    "Surxondaryo": 22.0,
    "Toshkent": 15.0,
    "Toshkent shahri": 16.0,
    "Xorazm": 13.0,
}

VILOYATLAR = list(_HARORAT)  # 12 viloyat + Toshkent shahri + Qoraqalpog'iston


def _soxta_server(request: httpx.Request) -> httpx.Response:
    """Internetsiz javob beradigan soxta server."""
    shahar = request.url.params.get("shahar")
    if shahar not in _HARORAT:
        return httpx.Response(404)  # bunday shahar yo'q
    return httpx.Response(200, json={"shahar": shahar, "harorat": _HARORAT[shahar]})


def mijoz_yarat() -> httpx.AsyncClient:
    """Soxta serverga ulangan httpx mijozini yaratadi."""
    return httpx.AsyncClient(transport=httpx.MockTransport(_soxta_server))


class _503Xato(Exception):
    """Server band (503) — qayta urinish uchun maxsus xato."""


@retry(retry=retry_if_exception_type(_503Xato), stop=stop_after_attempt(3))
async def havoni_ol(mijoz: httpx.AsyncClient, shahar: str) -> Havo:
    """Bitta shahar haroratini oladi: 503 bo'lsa 3 marta urinadi, 404 bo'lsa urinmaydi."""
    javob = await mijoz.get(settings.base_url, params={"shahar": shahar}, timeout=2)
    if javob.status_code == 503:
        raise _503Xato  # band — tenacity qayta uradi
    javob.raise_for_status()  # 404 va boshqalar: urinmasdan to'xtaydi
    return Havo(**javob.json())