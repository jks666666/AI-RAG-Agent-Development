
'''
总结服务类：用户提问，搜索参考资料，将提问和参考资料提交给模型，让模型总结回复
'''
import requests
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser

from rag.vector_store import VectorStoreService
from utils.prompt_loader import load_rag_prompt
from langchain_core.prompts import PromptTemplate
from model.factory import chat_model
from urllib.parse import quote

def print_prompt(prompt):
    print("-"*20)
    print(prompt.to_string())
    print("-"*20)
    return prompt


class RagSummarizeService(object):
    def __init__(self):
        self.vector_store = VectorStoreService()
        self.retriever = self.vector_store.get_retriever()
        self.prompt_text = load_rag_prompt()
        self.prompt_template = PromptTemplate.from_template(self.prompt_text)
        self.model = chat_model
        self.chain = self.__init__chain()
        self.baidu_ak = "B1OvuAaCI8oruFICHAgh79tiRgnPGmcs"

    def __init__chain(self):
        chain = self.prompt_template | print_prompt |self.model | StrOutputParser()
        return  chain


    def retriever_docs(self,query:str) -> list[Document]:
        return self.retriever.invoke(query)


    def rag_summarize(self,query:str) -> str:
        context_docs = self.retriever_docs(query)

        context = ""

        counter = 0
        for doc in context_docs:
            counter += 1
            context = f"【参考资料{counter}】:参考资料：{doc.page_content} | 参考数据源：{doc.metadata}\n"

        return self.chain.invoke(
            {
                "input":query,
                "context":context
            }
        )

    def get_weather(self, city: str) -> str:
        """
        使用百度地图API获取指定城市的天气信息（修复版）

        Args:
            city: 城市名称

        Returns:
            str: 天气信息字符串
        """
        # 1. 基础校验
        if not city or not isinstance(city, str):
            return "请输入有效的城市名称"

        # 2. AK配置校验（修复逻辑错误）
        if not self.baidu_ak or not isinstance(self.baidu_ak, str):
            return "请先配置百度地图API Key（AK）。获取地址：https://lbsyun.baidu.com/apiconsole/key"

        try:
            # 3. 修复：中文城市URL编码 + 使用百度最新天气接口
            encoded_city = quote(city)
            # 最新接口（官方推荐）
            weather_url = (
                f"https://api.map.baidu.com/weather/v1/"
                f"?district={encoded_city}&data_type=all&ak={self.baidu_ak}"
            )

            # 4. 发送请求
            response = requests.get(weather_url, timeout=10)
            response.raise_for_status()  # 自动抛出HTTP状态异常
            weather_data = response.json()

            # 5. 接口返回状态校验
            status = weather_data.get("status", -1)
            if status != 0:
                msg = weather_data.get("message", "未知错误")
                return f"获取天气失败：{msg}（错误码：{status}）"

            # 6. 解析数据
            result = weather_data.get("result", {})
            if not result:
                return f"未查询到【{city}】的天气信息"

            # 城市信息
            city_name = result.get("city", city)
            # 实时天气
            now = result.get("now", {})
            temp = now.get("temp", "未知")  # 温度
            feels_like = now.get("feels_like", "未知")  # 体感温度
            weather_text = now.get("text", "未知")  # 天气状况
            wind_dir = now.get("wind_dir", "未知")  # 风向
            wind_class = now.get("wind_class", "未知")  # 风力
            humidity = now.get("humidity", "未知")  # 湿度

            # 7. 拼接返回信息
            weather_info = [f"📍 {city_name} 实时天气"]
            weather_info.append(f"🌤 天气：{weather_text}")
            weather_info.append(f"🌡 温度：{temp}℃")
            weather_info.append(f"🤍 体感：{feels_like}℃")
            weather_info.append(f"💨 风向：{wind_dir} {wind_class}")
            weather_info.append(f"💧 湿度：{humidity}%")

            # 未来预报
            forecasts = result.get("forecasts", [])
            if forecasts:
                weather_info.append("\n📅 未来7天预报：")
                for day in forecasts[:3]:  # 只展示3天，避免过长
                    date = day.get("date", "")
                    day_weather = day.get("day_weather", "")
                    night_weather = day.get("night_weather", "")
                    high = day.get("high", "")
                    low = day.get("low", "")
                    weather_info.append(
                        f"【{date}】{day_weather}转{night_weather} {low}~{high}℃"
                    )

            return "\n".join(weather_info)

        # 精细化异常处理
        except requests.exceptions.Timeout:
            return "❌ 请求超时，请稍后重试"
        except requests.exceptions.ConnectionError:
            return "❌ 网络连接失败，请检查网络"
        except requests.exceptions.RequestException as e:
            return f"❌ 网络请求异常：{str(e)}"
        except Exception as e:
            return f"❌ 系统异常：{str(e)}"

    def get_user_location(self) -> str:
        """
        通过IP地址获取用户当前位置信息

        Returns:
            str: 用户位置信息字符串，包含省份、城市等
        """
        try:
            ip_url = "https://api.map.baidu.com/location/ip?ak={}&coor=bd09ll".format(self.baidu_ak)
            response = requests.get(ip_url, timeout=10)
            location_data = response.json()

            if location_data.get("status") != 0:
                error_msg = location_data.get("message", "未知错误")
                return f"获取位置信息失败：{error_msg}"

            content = location_data.get("content", {})
            address_detail = content.get("address_detail", {})
            address = content.get("address", "未知")

            province = address_detail.get("province", "未知")
            city = address_detail.get("city", "未知")
            district = address_detail.get("district", "未知")
            street = address_detail.get("street", "未知")

            point = content.get("point", {})
            longitude = point.get("x", "未知")
            latitude = point.get("y", "未知")

            location_info = f"您的位置信息：\n"
            location_info += f"详细地址：{address}\n"
            location_info += f"省份：{province}\n"
            location_info += f"城市：{city}\n"
            location_info += f"区县：{district}\n"
            location_info += f"街道：{street}\n"
            location_info += f"经度：{longitude}\n"
            location_info += f"纬度：{latitude}"

            return location_info

        except requests.exceptions.Timeout:
            return "获取位置信息超时，请稍后重试。"
        except requests.exceptions.RequestException as e:
            return f"获取位置信息时发生网络错误：{str(e)}"
        except Exception as e:
            return f"获取位置信息时发生错误：{str(e)}"


if __name__ == '__main__':
    rag_service = RagSummarizeService()
    print(rag_service.rag_summarize("小户型适合哪种扫地机器人？"))
