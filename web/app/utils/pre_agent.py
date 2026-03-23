from ...tool.tool_construct.pre_llm import pre_llm
from ...config import config
from langchain_core.messages import HumanMessage, ToolMessage
from .pre_tools import pre_tools


class BestDesignerPlaner(object):
    def __init__(self):
        self.name = "MAGICPlaner"
        self.description = "一个能够辅助设计师完成概念设计的智能体"

        self._llm = pre_llm(_model_type=config.PLANER_MODEL)
        self._tools = pre_tools()
        self._tool_map = {tool.name: tool for tool in self._tools}
        self._tool_return_direct_map = {tool.name: tool.return_direct for tool in self._tools}
        self._planer = self._llm.bind_tools(self._tools)

        self._message_history = []
        self.response_list = []

    def design(self, _input):
        """
        """
        _human_message = self._process_input(_input)
        self._store_message(_human_message)
        self._llm_response_handling(self._message_history)
        return self.response_list

    @staticmethod
    def _process_input(_input):
        if isinstance(_input, HumanMessage):
            return _input
        elif isinstance(_input, str):
            return HumanMessage(content=_input)
        else:
            raise ValueError("Input must be a string or HumanMessage")

    def _store_message(self, _message):
        self._message_history.append(_message)

    def _llm_response_handling(self, _message_list):
        _ai_message = self._planer.invoke(_message_list)
        if _ai_message.tool_calls:
            self._store_message(_ai_message)
            self._process_tool_calling(_ai_message.tool_calls)
        else:
            self.response_list.append(_ai_message.content)

    def _process_tool_calling(self, _tool_callings: list[dict]):
        """
        处理工具调用结果
        1. 如果工具设置为return_direct=True，则将结果直接添加到response_list
        2. 否则，将结果存储为ToolMessage，并标记需要总结
        3. 如果工具未找到，抛出错误
        """
        _need_summary = False
        for _tool_calling in _tool_callings:
            _tool_name = _tool_calling["name"]
            _tool_args = _tool_calling["args"]
            _tool_call_id = _tool_calling["id"]

            _calling_tool = self._tool_map.get(_tool_name)
            if _calling_tool:
                _tool_response = _calling_tool.invoke(_tool_args)
                if self._tool_return_direct_map.get(_tool_name, False):
                    self.response_list.append(_tool_response)
                else:
                    self._store_message(
                        ToolMessage(content=_tool_response, name=_tool_name, tool_call_id=_tool_call_id,
                                    tool_args=_tool_args)
                    )
                    _need_summary = True
            else:
                raise ValueError(f"Tool {_tool_name} not found")

        if _need_summary:
            self._llm_response_handling(self._message_history)
