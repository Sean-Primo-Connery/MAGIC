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


# 相关技术组合过滤器回答框架
class TechCombinationAnalysisResult(BaseModel):
    Technology_Combination: List[str]
    Reason: str


class RelatedTechCombinationsResult(BaseModel):
    Filter_Results: List[TechCombinationAnalysisResult]


related_tech_combinations_filter_output_parser = PydanticOutputParser(pydantic_object=RelatedTechCombinationsResult)
related_tech_combination_filter_format_instructions = related_tech_combinations_filter_output_parser.get_format_instructions()

# 相关技术组合过滤器提示词
related_tech_combinations_filter_system_prompt = SystemMessagePromptTemplate.from_template(
    "You are an expert in assessing technology relevance, adept at uncovering key technology combinations that underpin emerging innovation opportunities."
)
related_tech_combinations_filter_requirement = """
# Task:
1. Gain a thorough understanding of the innovation opportunities emerging from the convergence of **CPC1** and **CPC2**.
2. Thoroughly understand the core technology principles and key aspects of each relevant technology combination.
3. Select 5-10 **Technology Combination**, from the **Relevant Technology Combinations**, that are most likely to underpin the identified innovation opportunity.

# Innovation Opportunity:
The following two technologies can merge to enable innovation in {objective}:

**CPC1**: {cpc1}
- Definition: {cpc1_definition}
- Technical_Scope: {cpc1_technical_scope}

**CPC2**: {cpc2}
- Definition: {cpc2_definition}
- Technical_Scope: {cpc2_technical_scope}

Interaction benefits of their convergence: {technology_opportunity_benefits}

# Relevant Technology Combinations:
{related_tech_combinations}

# Output:
For each selected technology combination, provide a dictionary containing:
- **Technology_Combination**: a list of CPC symbols that must exactly match one of the **Technology Combinations** under **Relevant Technology Combinations**; you may neither alter the combination nor select only a subset of it.
- **Reason**: a one-sentence justification highlighting how this technology combination supports the innovation opportunity.
Finally, place all the dictionaries into a list and return it.

{related_tech_combination_filter_format_instructions}
"""
related_tech_combinations_filter_human_prompt = HumanMessagePromptTemplate.from_template(related_tech_combinations_filter_requirement)
related_tech_combinations_filter_prompt = ChatPromptTemplate.from_messages([related_tech_combinations_filter_system_prompt, related_tech_combinations_filter_human_prompt])

# 准备模型
related_tech_combinations_filter_llm = pre_llm(_model_type=config.RELATED_TECH_COMBINATION_FILTER_MODEL)

# 组合相关技术组合过滤器
json_corrector_for_related_tech_combinations = json_corrector | related_tech_combinations_filter_output_parser
robust_related_tech_combinations_filter_parser = (
    RunnableLambda(lambda txt: related_tech_combinations_filter_output_parser.invoke(txt)).with_fallbacks(
        [json_corrector_for_related_tech_combinations]
    )
)
to_dict = RunnableLambda(lambda res: res.model_dump())

related_tech_combination_filter = related_tech_combinations_filter_prompt | related_tech_combinations_filter_llm | robust_related_tech_combinations_filter_parser | to_dict
