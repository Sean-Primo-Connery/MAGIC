from langchain.tools import StructuredTool
from pydantic import BaseModel, Field
from ...tool.tool_construct.patent_info import load_patent_cpc_mapping, load_patent_abstract_mapping, load_patent_claim_mapping
from ..utils.log_info_load import add_log_info


def get_patent_info_tool():
    class _PatentInfoArgs(BaseModel):
        patent_id: str = Field(
            ...,
            description="The patent ID for which information is requested. It should be a valid patent ID, such as 'US1234567A' or 'EP2345678B1'.",
            examples=[
                "US1234567A",
                "EP2345678B1",
                "JP3456789C"
            ]
        )

    def get_patent_info(patent_id: str):
        """
        检索并返回指定专利ID的详细信息。
        :param patent_id: 专利ID
        :return: 包含专利详细信息的字符串
        """
        add_log_info(("Data Retriever", f"Retrieving Information for Patent ID: {patent_id}"))
        # Step 1: 加载数据
        _patent_cpc_mapping = load_patent_cpc_mapping()
        _patent_abstract_mapping = load_patent_abstract_mapping()
        _patent_claim_mapping = load_patent_claim_mapping()

        # Step 2: 获取专利信息
        _cpc_codes = _patent_cpc_mapping.get(patent_id, [])
        _abstract = _patent_abstract_mapping.get(patent_id, "Abstract not found.")
        _claim = _patent_claim_mapping.get(patent_id, "Claim not found.")

        # Step 3: 整理并返回结果
        info_str = f"Patent ID: {patent_id}\nCPC Codes: {', '.join(_cpc_codes)}\nAbstract: {_abstract}\nClaim:\n{_claim}"
        return info_str

    patent_info_tool = StructuredTool.from_function(
        name="get_patent_info",
        func=get_patent_info,
        description=(
            "This tool retrieves detailed information about a specified patent ID, including its CPC classification codes, abstract, and claim.\n"
            "Use this tool when you need to understand the specifics of a patent provided by the user.\n"
        ),
        args_schema=_PatentInfoArgs,
        return_direct=False
    )

    return patent_info_tool
