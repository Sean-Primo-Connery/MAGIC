from datasets import Dataset
from .data_info import CPC_INFO_DATA_FILE
from .patent_info import load_patent_cpc_mapping


def load_cpc_info():
    """
    加载CPC信息数据，其中Group代码形式为“B60W60/00”
    """
    _cpc_info = Dataset.load_from_disk(CPC_INFO_DATA_FILE)
    _cpc_info = _cpc_info.to_pandas().to_dict(orient='records')

    _cpc_info_dict = {}
    for _item in _cpc_info:
        _cpc_info_dict[_item['symbol']] = {
            'level': _item['level'],
            'classification': _item['classification'].lower() if _item['classification'] else "",
            'children': _item['children'].tolist(),
        }

    return _cpc_info_dict


def get_cpc_children(_cpc: str, _cpc_info_dict: dict, _cpc_type: str = "cpc_subclass"):
    """
    输入：
        1. CPC分类号，例如"B60W"
    处理：
        1. 获取每个CPC分类号的子类信息
        2. 获得子分类的Definition
        3. 处理并返回结果
    """
    assert _cpc_type.lower() in ["cpc_subclass", "cpc_group"], "_cpc_type must be one of ['cpc_subclass', 'cpc_group']"
    if len(_cpc) > 4:
        _cpc = stand_cpc_group(_cpc)

    if _cpc not in _cpc_info_dict:
        return [], []

    # Step 1: 获取每个CPC分类号的子类信息
    if _cpc_type.lower() == "cpc_subclass":
        _child2_list = list(_cpc_info_dict[_cpc]['children'])
        _child_list = []
        for _child in _child2_list:
            if _child in _cpc_info_dict:
                _child_list.extend(_cpc_info_dict[_child]['children'])
    else:
        _child_list = list(_cpc_info_dict[_cpc]['children'])

    # Step 2: 获得子分类的Definition
    _child_classifications = []
    for _child in _child_list:
        _child_class = _cpc_info_dict[_child]['classification']
        _child_classifications.append(_child_class)

    # Step 3: 处理并返回结果
    return _child_list, _child_classifications


def get_cpc_definition(_cpc: str, _cpc_info_dict: dict):
    """
    获得CPC定义
    """
    if len(_cpc) > 4:
        _cpc = stand_cpc_group(_cpc)

    if _cpc in _cpc_info_dict:
        return _cpc_info_dict[_cpc]['classification']
    else:
        return ""


def parse_cpc_children(_cpc_children: tuple[list, list]):
    """
    解析CPC子类及其定义，生成格式化字符串
    """
    _cpc_symbols, _cpc_definitions = _cpc_children
    _parsed_children = ""
    for _symbol, _definition in zip(_cpc_symbols, _cpc_definitions):
        _parsed_children += f"   - {_symbol}: {_definition}\n"
    return _parsed_children


def get_selected_cpc(_cpc_sources: list[str], _patent_sources: list[str], _cpc_type: str = "cpc_subclass"):
    """
    输入：
        1. CPC列表, 如['B60W', 'B61L']或者['B60W60', 'B61L3']
        2. 专利公开号列表, 如['US10451428B2', 'US9784585B2', 'US11092446B2', 'US11821740B2']
    处理：
        1. 加载专利与CPC分类号的映射关系
        2. 获得专利列表对应的CPC list
        3. 统计CPC列表中CPC出现的频次
        4. 处理返回数据
    """
    assert _cpc_type.lower() in ["cpc_subclass", "cpc_group"], "_cpc_type must be one of ['cpc_subclass', 'cpc_group']"
    for _cpc in _cpc_sources:
        if _cpc_type.lower() == "cpc_subclass":
            assert len(_cpc) == 4, f"CPC {_cpc} is not a valid CPC subclass"
        else:
            assert len(_cpc) >= 4, f"CPC {_cpc} is not a valid CPC group"

    if _cpc_type.lower() == "cpc_group":
        _cpc_sources = [stand_cpc_group(_cpc) for _cpc in _cpc_sources]

    # Step1: 加载专利与CPC分类号的映射关系
    _patent_cpc_mapping = load_patent_cpc_mapping()

    # Step2: 获得专利列表对应的CPC list
    _patent_cpc_list = []
    for _patent in _patent_sources:
        if _patent in _patent_cpc_mapping:
            _patent_cpc_list.extend(_patent_cpc_mapping[_patent])

    # Step3: 统计CPC列表中CPC出现的频次
    _cpc_counter = {_cpc: 0 for _cpc in _cpc_sources}
    for _cpc in _patent_cpc_list:
        if _cpc_type.lower() == "cpc_subclass":
            _parent_cpc = _cpc[:4]
        else:
            _parent_cpc = stand_cpc_group(_cpc.split("/")[0])
        if _parent_cpc in _cpc_counter:
            _cpc_counter[_parent_cpc] += 1

    # Step4: 处理返回数据
    _cpc_counter = sorted(_cpc_counter.items(), key=lambda x: x[1], reverse=True)
    _selected_cpc = [_cpc for _cpc, _ in _cpc_counter if _ > 0]
    return _selected_cpc


def stand_cpc_group(_cpc_group: str):
    """
    标准化CPC group格式，标准形式如“B60W60/00”
    """
    if "/" not in _cpc_group:
        if len(_cpc_group) > 4:
            _cpc_group = _cpc_group + "/00"
        else:
            raise ValueError(f"CPC group {_cpc_group} is not valid")
    return _cpc_group


def simplify_cpc_group(_cpc_group: str):
    """
    简化CPC group格式，去掉斜杠及其后的部分，标准形式如“B60W60/00”简化为“B60W60”
    """
    if "/" in _cpc_group:
        _cpc_group = _cpc_group.split("/")[0]
    return _cpc_group


if __name__ == "__main__":
    cpc = "B60W"
    cpc_info_dict = load_cpc_info()
    children, child_classifications = get_cpc_children(cpc, cpc_info_dict, _cpc_type="cpc_subclass")
    print(f"CPC: {cpc}")
    print(f"Children: {children}")
    print(f"Child Classifications: {child_classifications}")
    print("="*50)

    definitions = get_cpc_definition(cpc, cpc_info_dict)
    print(f"CPC: {cpc}, Definition: {definitions}")
    print("="*50)

    parsed_children = parse_cpc_children((children, child_classifications))
    print(f"Parsed Children:\n{parsed_children}")
    print("="*50)

    cpc_sources = ['B60W', 'B61L', 'B60G', 'B60M', 'B60Y', 'B60D', 'G08G', 'B63H', 'B60Q', 'B60V']
    patent_sources = ['US10451428B2', 'US9784585B2', 'US11092446B2', 'US11821740B2', 'US10759303B2', 'US10807599B2',
                      'US10921810B2', 'US9933781B1', 'US11537133B2', 'US9868443B2']
    select_cpc = get_selected_cpc(cpc_sources, patent_sources)
    print(f"Selected Subclass CPC: {select_cpc}")
    print("="*50)

    cpc_sources = ['B60W60', 'B60W40', 'G06Q10', 'G01C21/00', 'G08G1/00']
    patent_sources = ['US10451428B2', 'US9784585B2', 'US11092446B2', 'US11821740B2', 'US10759303B2', 'US10807599B2',
                      'US10921810B2', 'US9933781B1', 'US11537133B2', 'US9868443B2']
    select_cpc = get_selected_cpc(cpc_sources, patent_sources, _cpc_type="cpc_group")
    print(f"Selected Group CPC: {select_cpc}")
    print("="*50)
