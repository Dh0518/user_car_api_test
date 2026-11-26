from config.config import INVALID_PHONE, VALID_PHONE


def build_lead(**kwargs):
    """
    线索数据工厂：默认给一组合法数据，
    各用例只覆盖需要测试的那个字段，保证失败原因唯一。
    """
    data = {
        "name": "王五",
        "phone": VALID_PHONE,
        "source": "小程序",
        "car": "宝马 3系 325Li",
        "level": "高意向",
        "remark": "接口自动化创建",
        "nextFollowAt": "2026-11-30 10:00:00",
    }
    data.update(kwargs)
    return data


# ---------- 新增线索异常数据 ----------
CREATE_EMPTY_NAME = build_lead(name="")
CREATE_BLANK_NAME = build_lead(name="   ")
CREATE_EMPTY_PHONE = build_lead(phone="")
CREATE_INVALID_PHONE = build_lead(phone=INVALID_PHONE)

# ---------- 更新线索数据 ----------
UPDATE_VALID = {"level": "已跟进", "remark": "接口自动化修改"}
UPDATE_INVALID_PHONE = {"phone": INVALID_PHONE}

# ---------- 跟进记录数据 ----------
FOLLOWUP_VALID = {"content": "电话沟通，客户对宝马3系感兴趣", "operator": "李晓峰"}
FOLLOWUP_EMPTY_CONTENT = {"content": "", "operator": "李晓峰"}
FOLLOWUP_BLANK_CONTENT = {"content": "   ", "operator": "李晓峰"}