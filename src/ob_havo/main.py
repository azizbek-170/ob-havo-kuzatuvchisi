import asyncio
import sys

import httpx

from ob_havo.api import VILOYATLAR, havoni_ol, mijoz_yarat


async def _bitta(mijoz, cheklov, shahar):
    async with cheklov:
        return await havoni_ol(mijoz, shahar)


async def _hammasi():
    cheklov = asyncio.Semaphore(2)
    async with mijoz_yarat() as mijoz:
        vazifalar = [_bitta(mijoz, cheklov, v) for v in VILOYATLAR]
        return await asyncio.gather(*vazifalar)


async def _bitta_viloyat(nom):
    async with mijoz_yarat() as mijoz:
        return await havoni_ol(mijoz, nom)


def _moslash(nom):
    for v in VILOYATLAR:
        if v.lower() == nom.lower():
            return v
    return nom


def main() -> None:
    """Terminal buyrug'i: `havo [viloyat]`."""
    if len(sys.argv) > 1:
        kiritilgan = " ".join(sys.argv[1:])
        nom = _moslash(kiritilgan)
        try:
            havo = asyncio.run(_bitta_viloyat(nom))
        except httpx.HTTPStatusError:
            print(f"❌ '{kiritilgan}' — bunday hudud yo'q (404)")
            return
        print(f"{havo.shahar}: {havo.harorat}°C")
    else:
        for havo in asyncio.run(_hammasi()):
            print(f"{havo.shahar}: {havo.harorat}°C")


if __name__ == "__main__":
    main()