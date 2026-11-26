from config.config import NOT_EXIST_ID


class TestLeadQuery:

    def test_list_all(self, api):
        """查询全部线索-应返回 200 和列表结构"""
        resp = api.get("/api/leads")

        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_list_field_complete(self, api):
        """查询列表-返回字段应包含前端所需的关键字段"""
        resp = api.get("/api/leads")
        data = resp.json()

        if data:
            item = data[0]
            for field in ["id", "name", "phone", "source", "car", "level", "time"]:
                assert field in item, f"返回结果缺少字段：{field}"

    def test_list_name_masked(self, api):
        """查询列表-姓名应被 Service 层脱敏为「姓氏+先生/女士」"""
        resp = api.get("/api/leads")
        data = resp.json()

        if data:
            assert "先生/女士" in data[0]["name"]

    def test_list_filter_by_level(self, api):
        """按意向等级筛选-传入「高意向」应只返回该等级数据"""
        resp = api.get("/api/leads", params={"level": "高意向"})

        assert resp.status_code == 200
        for item in resp.json():
            assert item["level"] == "高意向"

    def test_list_filter_all(self, api):
        """筛选参数传「全部」-应等同于不筛选"""
        resp_all = api.get("/api/leads")
        resp_filter = api.get("/api/leads", params={"level": "全部"})

        assert len(resp_all.json()) == len(resp_filter.json())

    def test_detail_success(self, api, created_lead):
        """查询线索详情-已存在的 ID 应返回 200"""
        resp = api.get(f"/api/leads/{created_lead['id']}")

        assert resp.status_code == 200
        assert resp.json()["phone"] == created_lead["phone"]

    def test_detail_not_found(self, api):
        """查询线索详情-不存在的 ID 应返回 404"""
        resp = api.get(f"/api/leads/{NOT_EXIST_ID}")

        assert resp.status_code == 404