import pytest

from testdata.lead_data import (
    CREATE_BLANK_NAME,
    CREATE_EMPTY_NAME,
    CREATE_EMPTY_PHONE,
    CREATE_INVALID_PHONE,
    build_lead,
)


class TestLeadCreate:

    def test_create_success(self, api):
        """新增线索-参数合法-应返回 200"""
        phone = "13800001234"
        resp = api.post("/api/leads", json_data=build_lead())

        assert resp.status_code == 200

        # 清理：反查ID后删除
        resp = api.get("/api/leads")
        lead_id = next(
            i["id"] for i in resp.json() if i["phone"] == phone
        )
        api.delete(f"/api/leads/{lead_id}")

    @pytest.mark.parametrize(
        "case_name, payload, expect_msg",
        [
            ("姓名为空字符串", CREATE_EMPTY_NAME, "客户姓名不能为空"),
            ("姓名全空格", CREATE_BLANK_NAME, "客户姓名不能为空"),
            ("手机号为空", CREATE_EMPTY_PHONE, "客户电话号码不能为空"),
            ("手机号格式非法", CREATE_INVALID_PHONE, "客户电话号码格式不正确"),
        ],
    )
    def test_create_invalid(self, api, case_name, payload, expect_msg):
        """新增线索-参数非法-应返回 400 并提示对应错误信息"""
        resp = api.post("/api/leads", json_data=payload)

        assert resp.status_code == 400, f"用例[{case_name}]未返回 400"
        assert resp.json()["message"] == expect_msg

    def test_create_then_query(self, api):
        """新增线索-创建后应能在列表中查询到（用 phone 校验，因 name 已脱敏）"""
        phone = "13712345678"
        api.post("/api/leads", json_data=build_lead(phone=phone))

        resp = api.get("/api/leads")
        phones = [item["phone"] for item in resp.json()]

        assert phone in phones

        # 清理
        lead_id = next(
            (i["id"] for i in resp.json() if i["phone"] == phone),
            None
        )
        if lead_id:
            api.delete(f"/api/leads/{lead_id}")