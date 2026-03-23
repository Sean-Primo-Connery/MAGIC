import streamlit as st
from ...workflow.recommend_patent_filter import get_related_recommend_patent_from_requirement
from ..utils.log_info_load import add_log_info
from ..utils.check_info import check_enabled
from langchain.tools import StructuredTool
from pydantic import BaseModel
from ..utils.reset_info import reset_from_knowledge_recommendation


def create_recommend_patent_filter_tool():

    class NoArgs(BaseModel):
        """占位模型；没有字段表示工具不需要输入。"""
        pass

    def filter_recommend_patent():
        """
        从session_state中获取相关信息，使用推荐专利筛选器识别与需求相关的推荐专利，并更新session_state
        """
        add_log_info("""***MAGIC*** is working with **Patent Filter**""")
        # Step 0: 检查前置条件
        if not check_enabled("selected_recommend_patent"):
            return "Insufficient information to recommend related knowledge. Please check:\n\n- Have you provided your requirement?\n\n- Have you filtered the relevant technology fields?？\n\n- Have you already analyzed the technology convergence trends?\n\n- Have you already filtered the relevant technology convergence trends?\n\n- Have you already identified potential technology opportunities?\n\n- Have you already selected a technology opportunities?\n\n- Have you already recommended related knowledge?\n\n"

        # Step 1: 从session_state中获取相关信息
        _requirement = st.session_state.solution_info["requirement"]
        _selected_tech_opportunity = st.session_state.solution_info["selected_tech_opportunity"]
        _tech_opportunity_data = st.session_state.solution_info["tech_opportunity"][_selected_tech_opportunity]
        _recommended_patent = st.session_state.solution_info["knowledge_recommendation_patent"]

        # Step 2: 使用推荐专利筛选器识别与需求相关的推荐专利
        add_log_info(("Patent Filter", f"Filtering Related Recommended Patents for Requirement <{_requirement}>"))
        _related_patents = get_related_recommend_patent_from_requirement(
            _requirement,
            _tech_opportunity_data,
            _recommended_patent,
        )
        _related_patents = _related_patents.get("Filter_Results", [])

        # Step 3: 更新session_state中的信息
        reset_from_knowledge_recommendation()
        st.session_state.solution_info["selected_recommend_patent"] = []
        for _data in _related_patents:
            if _data["Related_Patent_ID"] in _recommended_patent:
                st.session_state.solution_info["selected_recommend_patent"].append(_data["Related_Patent_ID"])

        # Step 4: 整理回复结果
        add_log_info("Preparing response with the filtered recommended patents.")
        _response_str = f"Focusing on:\n\n  **Design Requirement**: {st.session_state.solution_info['requirement']}\n\n  **Selected Technology Opportunity**: {st.session_state.solution_info['selected_tech_opportunity']}\n\nI have filtered the following recommended patents relevant to your requirements:\n\n"
        for _data in _related_patents:
            _response_str += f"- **{_data['Related_Patent_ID']}**: {_data['Reason']}\n\n"
        _response_str += "\nYou can reselect the recommended patents in the right-hand toolbar."

        st.session_state.best_designer_help_mark["filter_knowledge_recommendation_patent"] = True

        return _response_str

    recommend_patent_filter_tool = StructuredTool.from_function(
        name="RecommendPatentFilter",
        func=filter_recommend_patent,
        description=(
            "This tool is designed to filter recommended patents.\n"
            "This tool requires no input parameters and can be invoked directly.\n"
            "This tool should be used if and only if the user requests to filter relevant recommended patents, especially when the user inputs **Help me filter relevant recommended patents**\n"
        ),
        args_schema=NoArgs,
        return_direct=True
    )

    return recommend_patent_filter_tool
