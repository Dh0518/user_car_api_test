# 客户线索管理接口自动化测试

基于 Python + Pytest + Requests 的接口自动化测试项目，覆盖 CRM 系统线索管理模块的增删改查及完整生命周期场景。



## 项目结构

```text
user_car_api_test/
├── common/
│   ├── __init__.py
│   ├── api_client.py
│   └── logger.py
├── config/
│   ├── __init__.py
│   ├── config.py
│   └── config.yaml
├── logs/
│   ├── api_test.log
│   └── pytest.log
├── testdata/
│   ├── __init__.py
│   └── lead_data.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_followup.py
│   ├── test_lead_create.py
│   ├── test_lead_query.py
│   ├── test_lead_scenario.py
│   └── test_lead_update.py
├── .gitignore
├── pytest.ini
├── report.html
└── requirements.txt
```

**目录说明**

- `common/api_client.py` — 基础请求封装（统一处理日志、token）
- `common/logger.py` — 日志配置
- `config/config.py` — 配置读取逻辑
- `config/config.yaml` — 环境配置（域名、账号等）
- `testdata/lead_data.py` — 测试数据构造工厂（build_lead）
- `tests/conftest.py` — fixture 配置（登录态、前置数据、清理逻辑）
- `tests/test_lead_create.py` — 新增线索
- `tests/test_lead_query.py` — 查询线索
- `tests/test_lead_update.py` — 更新线索
- `tests/test_lead_scenario.py` — 完整生命周期场景
- `tests/test_followup.py` — 跟进记录相关用例
- `pytest.ini` — pytest 配置
- `requirements.txt` — 依赖清单
- `report.html` — HTML 测试报告
- `logs/` — 运行日志

**分层原则**：数据、请求、断言三者分离。改接口只改 `common/`，改数据只改 `testdata/`，用例本身不动。


## 环境搭建

### 1. 安装依赖
pip install -r requirements.txt



核心依赖：
pytest
requests
pytest-html


### 2. 配置环境

在 `conftest.py` 或 `.env` 中配置：
BASE_URL = "http://your-crm-domain.com"
USERNAME = "your_username"
PASSWORD = "your_password"



## 运行用例

执行全部用例：
pytest



执行指定模块：
pytest tests/test_lead_create.py



执行指定用例：
pytest tests/test_lead_create.py::TestLeadCreate::test_create_success



生成 HTML 报告：
pytest --html=report.html --self-contained-html



查看日志：
pytest -s --log-cli-level=INFO


## 核心设计

### 1. 测试数据清理策略

这是本项目重点解决的问题：**如何保证测试数据不污染数据库**。

采用双轨制清理：

| 场景 | 清理方式 | 说明 |
| --- | --- | --- |
| 用例需要前置数据（测查询/更新/删除） | `created_lead` fixture | 前置创建，后置自动删除 |
| 用例自己创建数据（测创建本身） | 用例内反查 ID 后手动删除 | 创建是被测行为，不能提前建 |

**fixture 实现（conftest.py）**

```python
@pytest.fixture
def created_lead(api):
    phone = "13900001111"
    api.post("/api/leads", json_data=build_lead(phone=phone))
    lead_id = find_lead_id_by_phone(api, phone)
    yield {"id": lead_id, "phone": phone}
    api.delete(f"/api/leads/{lead_id}")

```

**创建类用例清理（tests/test_lead_create.py）**

```python
def test_create_success(self, api):
    phone = "13800001234"
    resp = api.post("/api/leads", json_data=build_lead(phone=phone))
    assert resp.status_code == 200
    resp = api.get("/api/leads")
    lead_id = next(
        (i["id"] for i in resp.json() if i["phone"] == phone),
        None
    )
    if lead_id is not None:
        api.delete(f"/api/leads/{lead_id}")

```

**关键原则**：谁创建，谁负责清理。fixture 只能清理它自己创建的数据，管不到用例内部自己 POST 出来的数据。

### 2. 断言策略

分三层断言，不只断言状态码：

```python
assert resp.status_code == 200
assert data["phone"] == "13900001111"
resp = api.get(f"/api/leads/{lead_id}")
assert resp.json()["level"] == "已报价"

```

### 3. 日志设计

每次请求记录完整信息，便于问题定位：

```text
请求 >>> POST /api/leads
请求体 body: {"name": "王五", "phone": "13900001111"}
响应 <<< 状态码：200
响应内容：{"id": 67}

```




## 遇到的问题与解决

### 问题 1：删除接口断言失败

**现象**：`assert 204 == 200`

**原因**：删除接口按 RESTful 规范返回 204 No Content（成功但无响应体），不是 200。

**解决**：将断言改为 `assert resp.status_code == 204`。

### 问题 2：测试数据残留

**现象**：跑完用例后，页面上残留一条"王先生 / 13800001234"的数据，反复跑都删不掉。

**排查过程**：

1. 查看日志，发现 fixture 的前置创建（phone=13900001111）和后置清理（DELETE 204）是配对的，说明 fixture 工作正常
2. 对比残留数据的手机号（13800001234）与 fixture 创建的手机号（13900001111），发现不一致
3. 定位到 `test_create_success` 用例自己 POST 了数据，但只断言了状态码，没有清理

**解决**：在创建类用例中补充反查 ID 后删除的逻辑。

## 后续优化方向

- [ ] 手机号加时间戳或随机后缀，支持 pytest-xdist 并发执行
- [ ] 增加 `cleanup` fixture，统一登记并清理用例内创建的数据
- [ ] 接入 Jenkins / GitLab CI，实现每日定时执行
- [ ] 补充边界值与异常参数用例（手机号 10 位/12 位、SQL 注入字符串等）

## 技术栈

| 组件 | 用途 |
|---|---|
| Python 3.x | 编程语言 |
| Pytest | 测试框架 |
| Requests | HTTP 客户端 |
| pytest-html | 测试报告生成 |
