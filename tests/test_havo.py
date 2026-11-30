import httpx
import pytest
from pydantic import ValidationError
from tenacity import RetryError

from ob_havo.api import havoni_ol
from ob_havo.models import Havo


def _mijoz(handler):
    """Berilgan soxta javob bilan httpx mijozini yaratadi."""
    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


def test_harorat_chegarasi():
    # To'g'ri harorat ishlaydi
    assert Havo(shahar="Toshkent", harorat=15).harorat == 15
    # 60 dan katta harorat xato beradi
    with pytest.raises(ValidationError):
        Havo(shahar="Toshkent", harorat=99)


async def test_404_urinmaydi():
    urinishlar = 0

    def handler(request):
        nonlocal urinishlar
        urinishlar += 1
        return httpx.Response(404)

    async with _mijoz(handler) as m:
        with pytest.raises(httpx.HTTPStatusError):
            await havoni_ol(m, "YoqShahar")
    assert urinishlar == 1  # 404 bo'lsa faqat 1 marta


async def test_503_uch_marta_urinadi():
    urinishlar = 0

    def handler(request):
        nonlocal urinishlar
        urinishlar += 1
        return httpx.Response(503)

    async with _mijoz(handler) as m:
        with pytest.raises(RetryError):
            await havoni_ol(m, "Toshkent")
    assert urinishlar == 3  # 503 bo'lsa 3 marta