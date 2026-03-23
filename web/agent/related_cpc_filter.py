from langchain.output_parsers import PydanticOutputParser
from pydantic import BaseModel
from typing import List
from langchain.prompts import (
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
)
from ..config import config
from ..tool.tool_construct.pre_llm import pre_llm
from ..agent.json_corrector import json_corrector
from langchain.schema.runnable import RunnableLambda


# 相关CPC过滤器回答框架
class CPCAnalysisResult(BaseModel):
    Related_CPC_symbol: str
    Reason: str


class RelatedCPCsResult(BaseModel):
    Filter_Results: List[CPCAnalysisResult]


related_cpcs_filter_output_parser = PydanticOutputParser(pydantic_object=RelatedCPCsResult)
related_cpcs_filter_format_instructions = related_cpcs_filter_output_parser.get_format_instructions()

# 相关CPC过滤器提示词
related_cpcs_filter_system_prompt = SystemMessagePromptTemplate.from_template(
    "You are an expert in assessing technology relevance, adept at uncovering key technologies that underpin emerging innovation opportunities."
)
related_cpcs_filter_requirement = """
# Task:
1. Gain a thorough understanding of the innovation opportunities emerging from the convergence of **CPC1** and **CPC2**.
2. Carefully review the technology scope of the **Relevant CPC codes**.
3. Select 20-30 CPC codes, from the related CPC codes, that are most likely to underpin the identified innovation opportunity.

# Innovation Opportunity:
The following two technologies can merge to enable innovation in {objective}:

**CPC1**: {cpc1}
- Definition: {cpc1_definition}
- Technical_Scope: {cpc1_technical_scope}

**CPC2**: {cpc2}
- Definition: {cpc2_definition}
- Technical_Scope: {cpc2_technical_scope}

Interaction benefits of their convergence: {technology_opportunity_benefits}

# Relevant CPC codes:
{related_cpcs}

# Output:
For each selected CPC code, provide a dictionary containing:
- **Related_CPC_symbol**: the CPC symbol only, with no additional explanation.
- **Reason**: a one-sentence justification highlighting how this CPC code supports the innovation opportunity.
Finally, place all the dictionaries into a list and return it.

{related_cpcs_filter_format_instructions}
"""
related_cpcs_filter_human_prompt = HumanMessagePromptTemplate.from_template(related_cpcs_filter_requirement)
related_cpcs_filter_prompt = ChatPromptTemplate.from_messages([related_cpcs_filter_system_prompt, related_cpcs_filter_human_prompt])

# 准备模型
related_cpcs_filter_llm = pre_llm(_model_type=config.RELATED_CPC_FILTER_MODEL)

# 组合相关CPC过滤器
json_corrector_for_related_cpcs_filter = json_corrector | related_cpcs_filter_output_parser
robust_related_cpcs_filter_parser = (
    RunnableLambda(lambda txt: related_cpcs_filter_output_parser.invoke(txt)).with_fallbacks(
        [json_corrector_for_related_cpcs_filter]
    )
)
to_dict = RunnableLambda(lambda res: res.model_dump())

related_cpcs_filter = related_cpcs_filter_prompt | related_cpcs_filter_llm | robust_related_cpcs_filter_parser | to_dict
