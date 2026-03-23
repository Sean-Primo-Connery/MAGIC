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

# 概念方案整体描述再生成回答框架
concept_solution_overview_output_schemas = [
    ResponseSchema(
        name="Title",
        description="A concise title that summarizes the conceptual solution, providing a clear overview of the solution’s core functions and purposes (refer to patent-title writing conventions).",
        type="str",
    ),
    ResponseSchema(
        name="Overview",
        description="A detailed description of the conceptual solution, including an overall functional overview and the primary functions and purposes of each functional module. Retain only the core details and present the content in a single paragraph.",
        type="str",
    )
]
concept_solution_overview_output_parser = StructuredOutputParser.from_response_schemas(concept_solution_overview_output_schemas)
concept_solution_overview_format_instructions = concept_solution_overview_output_parser.get_format_instructions(only_json=True)

# 概念方案整体描述再生成提示词
concept_solution_overview_system_prompt = SystemMessagePromptTemplate.from_template(
    "You are an expert in technology innovation and concept solution design, skilled at generating a comprehensive concept solution title and overview based on the provided functional modules."
)
concept_solution_overview_requirement = """
# Task:
1. Fully understand the technology substance of the provided functional modules.
2. Analyze the technology underpinnings of the overall solution formed by these modules, with particular attention to how the solution addresses the design requirement: {objective}.
3. Generate a title and an overview for the overall solution.

# Relevant functional modules:
{function_modules}

# Output:
You must return a valid JSON string that conforms to the following JSON framework.
{concept_solution_overview_format_instructions}
"""
concept_solution_overview_human_prompt = HumanMessagePromptTemplate.from_template(concept_solution_overview_requirement)
concept_solution_overview_prompt = ChatPromptTemplate.from_messages([concept_solution_overview_system_prompt, concept_solution_overview_human_prompt])

# 准备模型
concept_solution_overview_llm = pre_llm(_model_type=config.CONCEPT_SOLUTION_OVERVIEW_MODEL)

# 组合概念方案整体描述再生成器
json_corrector_for_concept_solution_overview = json_corrector | concept_solution_overview_output_parser
robust_concept_solution_overview_parser = (
    RunnableLambda(lambda txt: concept_solution_overview_output_parser.invoke(txt)).with_fallbacks(
        [json_corrector_for_concept_solution_overview]
    )
)
concept_solution_overview_generator = concept_solution_overview_prompt | concept_solution_overview_llm | robust_concept_solution_overview_parser
