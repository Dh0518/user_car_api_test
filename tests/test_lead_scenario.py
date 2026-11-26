# tests/test_lead_scenario.py

def test_full_lead_lifecycle(api, created_lead):
    """场景法：创建→查询→更新→删除 完整走一遍"""

    # 第一步：创建（这一步其实已经在 fixture 里做完了，created_lead 就是创建好的数据）
    lead_id = created_lead["id"]

    # 第二步：查询，验证刚创建的线索能查到
    resp = api.get(f"/api/leads/{lead_id}")
    assert resp.status_code == 200
    assert resp.json()["phone"] == created_lead["phone"]

    # 第三步：更新，把等级改成"高"
    resp = api.put(f"/api/leads/{lead_id}", json_data={"level": "高"})
    assert resp.status_code == 200

    # 第四步：再查一次，验证等级真的改了
    resp = api.get(f"/api/leads/{lead_id}")
    assert resp.json()["level"] == "高"

    # 第五步：删除
    resp = api.delete(f"/api/leads/{lead_id}")
    assert resp.status_code == 204

    # 第六步：再查一次，验证真的删掉了
    resp = api.get(f"/api/leads/{lead_id}")
    assert resp.status_code == 404  # 查不到了