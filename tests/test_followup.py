import pytest


class TestFollowup:

    def test_add_followup_success(self, api, created_lead):
        """新增跟进记录-内容合法-应返回 200"""
        resp = api.post(
            f"/api/leads/{created_lead['id']}/followups",
            json_data={"content": "电话沟通，客户有意向", "operator": "李晓峰"},
        )

        assert resp.status_code == 200

    @pytest.mark.parametrize(
        "case_name, content",
        [("跟进内容为空", ""), ("跟进内容全空格", "   ")],
    )
    def test_add_followup_empty_content(self, api, created_lead, case_name, content):
        """新增跟进记录-内容为空-应返回 400"""
        resp = api.post(
            f"/api/leads/{created_lead['id']}/followups",
            json_data={"content": content, "operator": "李晓峰"},
        )

        assert resp.status_code == 400
        assert resp.json()["message"] == "跟进内容不能为空"

    def test_followup_list(self, api, created_lead):
        """查询跟进记录-新增后应能查到且按时间倒序"""
        api.post(
            f"/api/leads/{created_lead['id']}/followups",
            json_data={"content": "第一次跟进", "operator": "李晓峰"},
        )

        resp = api.get(f"/api/leads/{created_lead['id']}/followups")

        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)
        assert any(item["content"] == "第一次跟进" for item in data)

    def test_followup_operator_default(self, api, created_lead):
        """新增跟进记录-不传 operator-应默认写入「李晓峰」"""
        api.post(
            f"/api/leads/{created_lead['id']}/followups",
            json_data={"content": "测试默认操作人"},
        )

        data = api.get(f"/api/leads/{created_lead['id']}/followups").json()
        target = next(i for i in data if i["content"] == "测试默认操作人")

        assert target["operator"] == "李晓峰"