import streamlit as st
from ...workflow.related_tech_field_filter import get_related_tech_field_from_requirement
from ..utils.log_info_load import add_log_info
from ..utils.check_info import check_enabled
from ..utils.reset_info import reset_from_tech_field
from langchain.tools import StructuredTool
from pydantic import BaseModel


def create_tech_field_filter_tool():

    class NoArgs(BaseModel):
        """占位模型；没有字段表示工具不需要输入。"""
        pass

    def filter_tech_fields():
        """
        从session_state中获取需求和相关技术领域，使用技术领域筛选器识别与需求相关的技术领域，并更新session_state
        :return:
        """
        add_log_info("***MAGIC*** is working with **Technology Field Filter**")
        # Step 0: 检查前置条件
        if not check_enabled("filter_tech_field"):
            return "Insufficient information to filter relevant technology fields. Please check:\n\n- Have you provided your requirement?\n\n"

        # Step 1: 从session_state中获取需求和相关技术领域
        _requirement = st.session_state.solution_info["requirement"]
        _cpc_interpretations = list(st.session_state.solution_info["related_field_cpc_subclass"].values())
        _interp_data = list(st.session_state.solution_info["related_field_cpc_subclass"].values())

        # Step 2: 使用技术领域筛选器识别与需求相关的技术领域
        add_log_info(("Technology Field Filter", f"Filtering Related Technology Fields for Requirement <{_requirement}>"))
        _related_tech_fields = get_related_tech_field_from_requirement(_requirement, _cpc_interpretations, _interp_data)
        _related_tech_fields = _related_tech_fields.get("Filter_Results", [])

        # Step 3: 更新session_state中的信息
        add_log_info(f"Related Technology Fields Filtered. Found {len(_related_tech_fields)} relevant technology fields.")
        reset_from_tech_field()
        st.session_state.solution_info["selected_field_cpc_subclass"] = []
        for _data in _related_tech_fields:
            st.session_state.solution_info["selected_field_cpc_subclass"].append(_data['Tech_Field'])

        # Step 4: 整理回复结果
        add_log_info("Preparing response with filtered technology fields.")
        _response_str = f"Based on your requirement regarding **{_requirement}**, I have identified the following technology fields that are likely to align with your technology needs:\n\n"
        for _data in _related_tech_fields:
            _response_str += f"- **{_data['Tech_Field']}**: {_data['Reason']}\n\n"
        _response_str += "\nYou may readjust the relevant technology fields using the toolbar on the right, or enter **Help me analyze technology convergence trends**, and I will identify which other domains these technologies are likely to converge with."

        st.session_state.best_designer_help_mark["filter_tech_field"] = True

        return _response_str

    tech_field_filter_tool = StructuredTool.from_function(
        name="TechFieldFilter",
        func=filter_tech_fields,
        description=(
            "This tool is used to filter the most relevant technology fields that can address user requirements.\n"
            "This tool requires no input parameters and can be invoked directly.\n"
            "This tool should be used if and only if the user requests to filter relevant technology fields, particularly when the user inputs **Help me filter relevant technology fields**.\n"
        ),
        args_schema=NoArgs,
        return_direct=True
    )

    return tech_field_filter_tool
