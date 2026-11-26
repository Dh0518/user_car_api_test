import pytest

from config.config import NOT_EXIST_ID
from testdata.lead_data import UPDATE_INVALID_PHONE, UPDATE_VALID


class TestLeadUpdate:

    def test_update_success(self, api, created_lead):
        """更新线索-合法参数-应返回 200 且数据已变更"""
        resp = api.put(f"/api/leads/{created_lead['id']}", json_data=UPDATE_VALID)

        assert resp.status_code == 200

        detail = api.get(f"/api/leads/{created_lead['id']}").json()
        assert detail["level"] == "已跟进"

    def test_update_invalid_phone(self, api, created_lead):
        """更新线索-手机号格式非法-应返回 400"""
        resp = api.put(
            f"/api/leads/{created_lead['id']}", json_data=UPDATE_INVALID_PHONE
        )

        assert resp.status_code == 400
        assert resp.json()["message"] == "客户电话号码格式不正确"

    def test_update_not_found(self, api):
        """更新线索-不存在的 ID-应返回 404"""
        resp = api.put(f"/api/leads/{NOT_EXIST_ID}", json_data=UPDATE_VALID)

        assert resp.status_code == 404

    def test_update_partial_keep_others(self, api, created_lead):
        """更新线索-只传 level-其他字段应保持不变（COALESCE 逻辑）"""
        before = api.get(f"/api/leads/{created_lead['id']}").json()

        api.put(f"/api/leads/{created_lead['id']}", json_data={"level": "已报价"})

        after = api.get(f"/api/leads/{created_lead['id']}").json()
        assert after["phone"] == before["phone"]
        assert after["car"] == before["car"]