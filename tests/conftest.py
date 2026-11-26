import pytest

from common.api_client import ApiClient
from common.logger import logger
from config.config import CREATED_PHONE
from testdata.lead_data import build_lead


@pytest.fixture(scope="session")
def api():
    return ApiClient()


def find_lead_id_by_phone(api, phone):
    resp = api.get("/api/leads")
    for item in resp.json():
        if item.get("phone") == phone:
            return item.get("id")
    return None


@pytest.fixture
def created_lead(api):
    phone = CREATED_PHONE
    logger.info(f"前置：创建测试线索，phone={phone}")
    api.post("/api/leads", json_data=build_lead(phone=phone))

    lead_id = find_lead_id_by_phone(api, phone)
    assert lead_id is not None, "前置创建失败：列表中未找到刚创建的线索"

    yield {"id": lead_id, "phone": phone}

    logger.info(f"后置：清理测试线索，id={lead_id}")
    api.delete(f"/api/leads/{lead_id}")
