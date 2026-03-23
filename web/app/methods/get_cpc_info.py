from langchain.tools import StructuredTool
from pydantic import BaseModel, Field
from ...tool.tool_construct.cpc_info import load_cpc_info, get_cpc_children, get_cpc_definition
from ..utils.log_info_load import add_log_info


def get_cpc_info_tool():
    class _CPCInfoArgs(BaseModel):
        cpc_code: str = Field(
            ...,
            description="The CPC code for which information is requested. It should be a valid CPC classification code, such as 'G06F' or 'B60W60'.",
            examples=[
                "G06F",
                "H04L",
                "B60W60"
            ]
        )

    def get_cpc_info(cpc_code: str):
        """
        检索并返回指定CPC分类代码的详细信息。
        :param cpc_code: CPC分类代码
        :return: 包含CPC代码详细信息的字符串
        """
        add_log_info(("Data Retriever", f"Retrieving Information for CPC Code: {cpc_code}"))
        # Step 1: 加载数据
        _cpc_info = load_cpc_info()

        # Step 2: 获取CPC信息
        if len(cpc_code) == 4:
            _cpc_type = "cpc_subclass"
        else:
            _cpc_type = "cpc_group"

        _definition = get_cpc_definition(cpc_code, _cpc_info)
        _children, _child_definitions = get_cpc_children(cpc_code, _cpc_info, _cpc_type=_cpc_type)

        # Step 3: 整理并返回结果
        _info_str = f"CPC Code: {cpc_code}\nDefinition: {_definition}\nChild CPCs:\n"
        for _child, _child_def in zip(_children, _child_definitions):
            _info_str += f" - {_child}: {_child_def}\n"

        return _info_str

    cpc_info_tool = StructuredTool.from_function(
        name="get_cpc_info",
        func=get_cpc_info,
        description=(
            "This tool retrieves detailed information about a specified CPC classification code, including its definition and child classifications.\n"
            "Use this tool when you need to understand the specifics of a CPC code provided by the user.\n"
        ),
        args_schema=_CPCInfoArgs,
        return_direct=False
    )

    return cpc_info_tool
