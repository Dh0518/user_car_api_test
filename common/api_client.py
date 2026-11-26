import json

import requests

from common.logger import logger
from config.config import BASE_URL, TIMEOUT


class ApiClient:
    """统一封装 HTTP 请求：集中管理 base_url、超时、请求头与日志"""

    def __init__(self):
        self.base_url = BASE_URL
        self.timeout = TIMEOUT
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})

    def request(self, method, url, params=None, json_data=None):
        full_url = f"{self.base_url}{url}"

        logger.info(f"请求 >>> {method} {full_url}")
        if params:
            logger.info(f"请求参数 params: {params}")
        if json_data:
            logger.info(f"请求体 body: {json.dumps(json_data, ensure_ascii=False)}")

        resp = self.session.request(
            method=method,
            url=full_url,
            params=params,
            json=json_data,
            timeout=self.timeout,
        )

        body_text = resp.text or ""
        preview = body_text if len(body_text) <= 1000 else body_text[:1000] + "...(已截断)"
        logger.info(f"响应 <<< 状态码: {resp.status_code}")
        logger.info(f"响应内容: {preview}")

        return resp

    def get(self, url, params=None):
        return self.request("GET", url, params=params)

    def post(self, url, json_data=None):
        return self.request("POST", url, json_data=json_data)

    def put(self, url, json_data=None):
        return self.request("PUT", url, json_data=json_data)

    def delete(self, url):
        return self.request("DELETE", url)