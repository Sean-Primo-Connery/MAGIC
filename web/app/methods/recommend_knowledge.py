import streamlit as st
from ...workflow.knowledge_recommend import get_knowledge_recommendation
from ..utils.log_info_load import add_log_info
from ..utils.check_info import check_enabled
from ...agent.cpc_interpreter import cpc_batch_interp
from langchain.tools import StructuredTool
from pydantic import BaseModel
from ..utils.reset_info import reset_from_tech_opportunity


def _standard_patent_info(_patent_info_list):
    _standard_info = []
    for _patent in _patent_info_list:
        _title_and_abstract = _patent["abstract"]
        _abstract = _title_and_abstract.split("\nAbstract:")[1]
        _title = _title_and_abstract.split("\nAbstract:")[0].replace("Title:", "").strip()

        _cpc = []
        for _c in _patent["cpc"]:
            _cpc.append(_c.split('/')[0])
        _cpc = list(set(_cpc))

        _standard_info.append({
            "patent": _patent["patent"],
            "title": _title,
            "abstract": _abstract,
            "cpc": _cpc,
            "claim": _patent["claim"],
        })
    return _standard_info


def _standard_cpc_info(_cpc_info_list):
    add_log_info(("CPC Interpreter", "Interpreting Recommended CPCs"))
    _all_recommend_cpc = []
    for _cpc in _cpc_info_list:
        _all_recommend_cpc.append(_cpc["cpc"])

    _recommend_cpc_interpretations, _recommend_cpc_interp_data = cpc_batch_interp(
        _all_recommend_cpc,
        _requirement=st.session_state.solution_info["requirement"],
        _cpc_type="cpc_group"
    )

    _standard_recommend_cpc_info = []
    for _interp, _data in zip(_recommend_cpc_interpretations, _recommend_cpc_interp_data):
        _fused_data = {**_interp, **_data}
        _standard_recommend_cpc_info.append(_fused_data)

    return _standard_recommend_cpc_info


def create_knowledge_recommendation_tool():

    class NoArgs(BaseModel):
        """占位模型；没有字段表示工具不需要输入。"""
        pass

    def recommend_knowledge():
        """
        从session_state中获取需求和选中的技术机会，使用知识推荐器推荐相关知识，并更新session_state
        :return:
        """
        add_log_info("***MAGIC*** is working with **Technology/Knowledge Recommender**")
        # Step 0: 检查前置条件
        if not check_enabled("recommend_knowledge"):
            return "Insufficient information to recommend related knowledge. Please check:\n\n- Have you provided your requirement?\n\n- Have you filtered the relevant technology fields?？\n\n- Have you already analyzed the technology convergence trends?\n\n- Have you already filtered the relevant technology convergence trends?\n\n- Have you already identified potential technology opportunities?\n\n- Have you already selected a technology opportunities?\n\n"

        # Step 1: 使用知识推荐器推荐相关知识
        _knowledge_recommendation = get_knowledge_recommendation(
            st.session_state.solution_info["selected_tech_opportunity"],
            _related_cpc_top_k=st.session_state.filter_info["recommendation_cpc_top_k"],
            _related_patent_top_k=st.session_state.filter_info["recommendation_patent_top_k"],
        )

        # Step 2: 处理推荐结果
        # Step 2.1: 标准化CPC数据
        _recommend_cpc = _knowledge_recommendation["cpc_related_info"]
        _standard_recommend_cpc = _standard_cpc_info(_recommend_cpc)

        # Step 2.2: 标准化专利数据
        _recommend_patent = _knowledge_recommendation["patent_related_info"]
        _standard_recommend_patent = _standard_patent_info(_recommend_patent)

        # Step 3: 更新session_state中的信息
        add_log_info(f"Knowledge recommended. Found {len(_standard_recommend_cpc)} related CPCs and {len(_standard_recommend_patent)} related patents.")
        reset_from_tech_opportunity()
        for _cpc in _standard_recommend_cpc:
            st.session_state.solution_info["knowledge_recommendation_cpc"][_cpc['cpc']] = _cpc
        for _patent in _standard_recommend_patent:
            st.session_state.solution_info["knowledge_recommendation_patent"][_patent['patent']] = _patent

        # Step 4: 整理回复结果
        add_log_info("Preparing response with recommended knowledge.")
        _response_str = f"Focusing on:\n\n  **Design Requirement**: {st.session_state.solution_info['requirement']}\n\n  **Selected Technology Opportunity**: {st.session_state.solution_info['selected_tech_opportunity']}\n\nI have recommended the following related knowledge:\n\n"

        # Step 4.1: 推荐的CPCs
        _response_str += "### Recommended CPCs:\n\n"
        for _cpc in _standard_recommend_cpc:
            _response_str += f"- **{_cpc['cpc']}**: {_cpc['Technical_Scope']}\n\n"

        # Step 4.2: 推荐的专利
        _response_str += "### Recommended Patents:\n\n"
        for _patent in _standard_recommend_patent:
            _response_str += f"- **{_patent['patent']}**: {_patent['title']}\n\n"

        _response_str += "\nYou can explore the recommended knowledge in the right-hand toolbar, or input **Help me filter relevant recommended CPCs** or **Help me filter relevant recommended patents**, and I will select the knowledge relevant to your needs for you."

        return _response_str

    knowledge_recommendation_tool = StructuredTool.from_function(
        name="KnowledgeRecommender",
        func=recommend_knowledge,
        description=(
            "This tool is designed to recommend relevant knowledge.\n"
            "This tool requires no input parameters and can be invoked directly.\n"
            "This tool should be used if and only if the user requests knowledge recommendations, especially when the user inputs **Recommend some relevant knowledge to me**\n"
        ),
        args_schema=NoArgs,
        return_direct=True
    )

    return knowledge_recommendation_tool
