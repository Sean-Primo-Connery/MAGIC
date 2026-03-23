import streamlit as st
from ...workflow.requirement_process import get_related_cpc_from_requirement
from ..utils.log_info_load import add_log_info
from langchain.tools import StructuredTool
from pydantic import BaseModel, Field
from ..utils.reset_info import reset_from_requirement


def create_requirement_process_tool():

    class _RequirementProcessArgs(BaseModel):
        requirement: str = Field(
            ...,
            description="The user's original and complete technology requirement. If general terms such as 'innovative invention' are mentioned, retain only the core content of the requirement. For example, if the user states, 'I want to develop an innovative invention related to route planning for autonomous vehicles,' retain only 'route planning for autonomous vehicles.'",
            examples=[
                "Route planning algorithm for autonomous vehicles",
                "Obstacle avoidance system for drone delivery vehicles",
                "Improving the charging efficiency of lithium batteries"
            ]
        )

    def process_requirement(requirement):
        """
        处理用户输入的需求，识别相关技术领域，并更新session_state
        :param requirement: 自然语言形式的用户需求
        :return: 需求处理的回应字符串
        """
        add_log_info("***MAGIC*** is working with **Technology Field Retriever**")
        # Step 1: 获得相关技术领域及解释数据
        _subclass_cpc_interpretations, _subclass_cpc_interp_data = get_related_cpc_from_requirement(
            requirement,
            _top_k_cpc=st.session_state.filter_info["subclass_cpc_top_k"],
            _top_k_patent=st.session_state.filter_info["patent_top_k"],
            _cpc_type="cpc_subclass"
        )

        # Step 2: 更新session_state中的信息
        add_log_info(f"Requirement processed. Found {len(_subclass_cpc_interpretations)} related technology fields.")
        st.session_state.solution_info["requirement"] = requirement
        reset_from_requirement()
        for _interp, _data in zip(_subclass_cpc_interpretations, _subclass_cpc_interp_data):
            _fused_data = {**_interp, **_data}
            st.session_state.solution_info["related_field_cpc_subclass"][_fused_data['cpc']] = _fused_data

        # Step 3: 整理回复结果
        add_log_info("Preparing response with related technology fields.")
        _response_str = f"Regarding your requirement on **{requirement}**, I have identified the following relevant technology fields:\n\n"
        for _key, _data in st.session_state.solution_info["related_field_cpc_subclass"].items():
            _response_str += f"- **{_key}**: {_data['Technical_Scope']}\n\n"
        _response_str += "\nYou may select relevant technology fields from the toolbar on the right, or enter **Help me filter relevant technology fields**, and I will identify the most relevant ones for you."

        return _response_str

    requirement_process_tool = StructuredTool.from_function(
        name="RequirementProcesser",
        func=process_requirement,
        description=(
            "This tool is designed to analyze the user requirement and return the technology fields relevant to the requirement.\n"
            "This tool should be used if and only if the user's input includes design requirements or directions for innovation.\n"
        ),
        args_schema=_RequirementProcessArgs,
        return_direct=True
    )

    return requirement_process_tool
