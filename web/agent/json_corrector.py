from langchain.prompts import (
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
)
from ..config import config
from ..tool.tool_construct.pre_llm import pre_llm
from langchain.output_parsers import StructuredOutputParser

# JSON修正器提示词
json_corrector_system_prompt = SystemMessagePromptTemplate.from_template(
    "You are a professional JSON linter and fixer."
)
json_corrector_requirement = """
# Task:
Act as a “JSON validator and fixer.” Inspect the string below and correct **all** syntax errors so that it becomes **valid JSON**.

# Input:
{json_str}

# Output Rules:
1. Return **only** the fixed, raw JSON—no code fences, comments, or explanations.
2. Do **not** alter key names or values unless required for syntactic validity (e.g., add commas, quotation marks, or escape characters).
3. Preserve field order; if you must change anything, keep the original order as much as possible.
"""
json_corrector_human_prompt = HumanMessagePromptTemplate.from_template(json_corrector_requirement)
json_corrector_prompt = ChatPromptTemplate.from_messages([json_corrector_system_prompt, json_corrector_human_prompt])

# 准备模型
json_corrector_llm = pre_llm(_model_type=config.JSON_CORRECTOR_MODEL)

# 组合JSON修正器
json_corrector = json_corrector_prompt | json_corrector_llm


if __name__ == "__main__":
    test_json_str = '''
    {
        "Description": "This is a sample description with a syntax error,
        "Direction": [
            "First direction [CPC1, CPC2]",
            "Second direction [CPC3, CPC4]"
        ]
    }
    '''
    json_corrector_test = json_corrector | StructuredOutputParser.from_response_schemas([])
    fixed_json = json_corrector_test.invoke({"json_str": test_json_str})
    print(fixed_json)
    print(type(fixed_json))
