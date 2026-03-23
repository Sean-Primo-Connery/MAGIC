from langchain.output_parsers import StructuredOutputParser, ResponseSchema
from langchain.prompts import (
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
)

from ..config import config
from ..tool.tool_construct.pre_llm import pre_llm
from ..agent.json_corrector import json_corrector
from langchain.schema.runnable import RunnableLambda


# 技术机会过滤器回答框架
tech_opportunity_filter_response_schemas = [
    ResponseSchema(
        name="Technology_Opportunity",
        description="A CPC code pair that represents the most innovative and feasible technology opportunity",
        type="list",
    ),
    ResponseSchema(
        name="Reason",
        description="A brief explanation of why this technology opportunity was selected",
        type="str",
    )
]
tech_opportunity_filter_output_parser = StructuredOutputParser.from_response_schemas(tech_opportunity_filter_response_schemas)
tech_opportunity_filter_format_instructions = tech_opportunity_filter_output_parser.get_format_instructions(only_json=True)

# 技术机会过滤器提示词
tech_opportunity_filter_system_prompt = SystemMessagePromptTemplate.from_template(
    "You are an experienced technology innovation consultant specializing in patent analysis. Your expertise lies in identifying technology opportunities that balance innovation, feasibility, and alignment with specific design requirements."
)
tech_opportunity_filter_requirement = """
# Task:
1. Clearly understand the **Design Requirement**.
2. Comprehensively analyze the provided **Relevant Technology Opportunities**.
3. Select a technology opportunity that best meet the design requirement, balancing innovation and feasibility.

# Design Requirement:
{objective}

# Relevant Technology Opportunities:
{related_tech_opportunities}

# Output:
You must return a valid JSON string that conforms to the following JSON framework.
{tech_opportunity_filter_format_instructions}
"""
tech_opportunity_filter_human_prompt = HumanMessagePromptTemplate.from_template(tech_opportunity_filter_requirement)
tech_opportunity_filter_prompt = ChatPromptTemplate.from_messages([tech_opportunity_filter_system_prompt, tech_opportunity_filter_human_prompt])

# 准备模型
tech_opportunity_filter_llm = pre_llm(_model_type=config.TECH_OPPORTUNITY_FILTER_MODEL)

# 组合技术机会过滤器
json_corrector_for_tech_opportunity_filter = json_corrector | tech_opportunity_filter_output_parser
robust_tech_opportunity_filter_parser = (
    RunnableLambda(lambda txt: tech_opportunity_filter_output_parser.invoke(txt)).with_fallbacks(
        [json_corrector_for_tech_opportunity_filter]
    )
)
tech_opportunity_filter = tech_opportunity_filter_prompt | tech_opportunity_filter_llm | robust_tech_opportunity_filter_parser
