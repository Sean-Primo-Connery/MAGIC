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


# 相关专利过滤器回答框架
class PatentAnalysisResult(BaseModel):
    Related_Patent_ID: str
    Reason: str


class RelatedPatentsResult(BaseModel):
    Filter_Results: List[PatentAnalysisResult]


related_patents_filter_output_parser = PydanticOutputParser(pydantic_object=RelatedPatentsResult)
related_patents_filter_format_instructions = related_patents_filter_output_parser.get_format_instructions()

# 相关专利过滤器提示词
related_patents_filter_system_prompt = SystemMessagePromptTemplate.from_template(
    "You are an expert in assessing technology relevance, adept at uncovering key patents that underpin emerging innovation opportunities."
)
related_patents_filter_requirement = """
# Task:
1. Gain a thorough understanding of the innovation opportunities emerging from the convergence of **CPC1** and **CPC2**.
2. Carefully review the technology details of the **Relevant Patents**.
3. Select 20-30 patents, from the related patents, that are most likely to underpin the identified innovation opportunity.

# Innovation Opportunity:
The following two technologies can merge to enable innovation in {objective}:

**CPC1**: {cpc1}
- Definition: {cpc1_definition}
- Technical_Scope: {cpc1_technical_scope}

**CPC2**: {cpc2}
- Definition: {cpc2_definition}
- Technical_Scope: {cpc2_technical_scope}

Interaction benefits of their convergence: {technology_opportunity_benefits}

# Relevant Patents:
{related_patents}

# Output:
For each selected patent, provide a dictionary containing:
- **Related_Patent_ID**: the patent publication No. only, with no additional explanation.
- **Reason**: a one-sentence justification highlighting how this patent supports the innovation opportunity.
Finally, place all the dictionaries into a list and return it.

{related_patents_filter_format_instructions}
"""
related_patents_filter_human_prompt = HumanMessagePromptTemplate.from_template(related_patents_filter_requirement)
related_patents_filter_prompt = ChatPromptTemplate.from_messages([related_patents_filter_system_prompt, related_patents_filter_human_prompt])

# 准备模型
related_patents_filter_llm = pre_llm(_model_type=config.RELATED_PATENT_FILTER_MODEL)

# 组合相关专利过滤器
json_corrector_for_related_patents_filter = json_corrector | related_patents_filter_output_parser
robust_related_patents_filter_parser = (
    RunnableLambda(lambda txt: related_patents_filter_output_parser.invoke(txt)).with_fallbacks(
        [json_corrector_for_related_patents_filter]
    )
)
to_dict = RunnableLambda(lambda res: res.model_dump())

related_patent_filter = related_patents_filter_prompt | related_patents_filter_llm | robust_related_patents_filter_parser | to_dict
