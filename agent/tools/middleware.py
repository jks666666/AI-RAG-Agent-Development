from langchain.agents.middleware import wrap_tool_call
from langgraph.prebuilt.tool_node import ToolCallRequest


@wrap_tool_call
def monitor_tool(request: ToolCallRequest): # 工具执行的监控

    pass


def log_before_model():# 在模型执行之前记录日志
    pass


def report_prompt_switch():# 动态切换提示词
    pass


