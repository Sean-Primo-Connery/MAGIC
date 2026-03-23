from langchain.tools import StructuredTool
from pydantic import BaseModel, Field
from ...tool.tool_construct.rag import get_top_retrieval
from ..utils.log_info_load import add_log_info


def create_related_info_tool():
    class _RelatedInfoArgs(BaseModel):
        query: str = Field(
            ...,
            description="The query string for which related information is requested. It should be a natural language description of the topic or requirement.",
            examples=[
                "Automated driving route planning",
                "Renewable energy storage solutions",
                "Advanced robotics in manufacturing"
            ]
        )
        info_type: str = Field(
            ...,
            description="The type of related information to retrieve. Options include 'cpc_subclass', 'cpc_group', or 'patent'.",
            examples=[
                "cpc_subclass",
                "cpc_group",
                "patent"
            ]
        )
        retrieval_number: int = Field(
            10,
            description=(
                "The number of top related items to retrieve based on the query and info type.\n"
                "Optional; defaults to 10 if not specified."
            ),
            examples=[
                10,
                20,
                30
            ]
        )

    def retrieve_related_info(query: str, info_type: str, retrieval_number: int = 10):
        """
        检索并返回与指定查询相关的信息。
        :param query: 查询字符串
        :param info_type: 查询信息类型
        :param retrieval_number: 检索数量上限
        :return: 检索到的结果
        """
        add_log_info(("Data Retriever", "Retrieving Related Info"))
        _content, _sources, _scores, _children = get_top_retrieval(query, _k=retrieval_number, _info_type=info_type)
        result_str = f"Top {retrieval_number} related items for query '{query}' (Info Type: {info_type}):\n"
        for idx, (source, score) in enumerate(zip(_sources, _scores), start=1):
            result_str += f"{idx}. Source: {source}, Score: {score}\n"
        return result_str

    related_info_tool = StructuredTool.from_function(
        name="retrieve_related_info",
        func=retrieve_related_info,
        description=(
            "This tool retrieves related information based on a natural language query and specified info type ('cpc_subclass', 'cpc_group', or 'patent').\n"
            "Use this tool when you need to find relevant technology classification codes or patents related to a given topic or requirement.\n"
            "When the user asks about the relevant technology field, set `info_type` parameter to 'cpc_subclass'; when the user asks about the specific related technology, set `info_type` parameter to 'cpc_group'."
        ),
        args_schema=_RelatedInfoArgs,
        return_direct=False
    )

    return related_info_tool
