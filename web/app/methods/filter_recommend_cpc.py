import streamlit as st
from ...workflow.recommend_cpc_filter import get_related_recommend_cpc_from_requirement
from ..utils.log_info_load import add_log_info
from ..utils.check_info import check_enabled
from langchain.tools import StructuredTool
from pydantic import BaseModel
from ..utils.reset_info import reset_from_knowledge_recommendation


def create_recommend_cpc_filter_tool():

    class NoArgs(BaseModel):
        """占位模型；没有字段表示工具不需要输入。"""
        pass

    def filter_recommend_cpc():
        """
        从session_state中获取相关信息，使用推荐CPC过滤器进行过滤，并更新session_state
        """
        add_log_info("***MAGIC*** is working with **CPC Filter**")
        # Step 0: 检查前置条件
        if not check_enabled("selected_recommend_cpc"):
            return "Insufficient information to recommend related knowledge. Please check:\n\n- Have you provided your requirement?\n\n- Have you filtered the relevant technology fields?？\n\n- Have you already analyzed the technology convergence trends?\n\n- Have you already filtered the relevant technology convergence trends?\n\n- Have you already identified potential technology opportunities?\n\n- Have you already selected a technology opportunities?\n\n- Have you already recommended related knowledge?\n\n"

        # Step 1: 从session_state中获取相关信息
        _requirement = st.session_state.solution_info["requirement"]
        _selected_tech_opportunity = st.session_state.solution_info["selected_tech_opportunity"]
        _tech_opportunity_data = st.session_state.solution_info["tech_opportunity"][_selected_tech_opportunity]
        _recommended_cpc = st.session_state.solution_info["knowledge_recommendation_cpc"]

        # Step 2: 使用推荐CPC过滤器进行过滤
        add_log_info(("CPC Filter", f"Filtering Related CPCs for Requirement <{_requirement}>"))
        _related_cpcs = get_related_recommend_cpc_from_requirement(
            _requirement,
            _tech_opportunity_data,
            _recommended_cpc
        )
        _related_cpcs = _related_cpcs.get("Filter_Results", [])

        # Step 3: 更新session_state中的信息
        reset_from_knowledge_recommendation()
        st.session_state.solution_info["selected_recommend_cpc"] = []
        for _data in _related_cpcs:
            if _data["Related_CPC_symbol"] in _recommended_cpc:
                st.session_state.solution_info["selected_recommend_cpc"].append(_data["Related_CPC_symbol"])

        # Step 4: 整理回复结果
        add_log_info("Preparing response with the filtered recommended CPCs.")
        _response_str = f"Focusing on:\n\n  **Design Requirement**: {st.session_state.solution_info['requirement']}\n\n  **Selected Technology Opportunity**: {st.session_state.solution_info['selected_tech_opportunity']}\n\nI have filtered the following recommended CPCs relevant to your requirements:\n\n"
        for _data in _related_cpcs:
            _response_str += f"- **{_data['Related_CPC_symbol']}**: {_data['Reason']}\n\n"
        _response_str += "\nYou can reselect the recommended CPCs in the right-hand toolbar."

        st.session_state.best_designer_help_mark["filter_knowledge_recommendation_cpc"] = True

        return _response_str

    recommend_cpc_filter_tool = StructuredTool.from_function(
        name="RecommendCPCFilter",
        func=filter_recommend_cpc,
        description=(
            "This tool is designed to filter recommended CPCs.\n"
            "This tool requires no input parameters and can be invoked directly.\n"
            "This tool should be used if and only if the user requests filtering of recommended CPCs, especially when the user inputs **Help me filter relevant recommended CPCs**\n"
        ),
        args_schema=NoArgs,
        return_direct=True
    )

    return recommend_cpc_filter_tool
