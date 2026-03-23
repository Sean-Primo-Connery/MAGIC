import torch
from ..tool_construct.data_info import ENTITY2ID_DATA_FILE, CAND_CPC_DATA_FILE
from ...tool.tool_construct.cpc_info import simplify_cpc_group
from ..tool_construct.patent_info import load_cpc_in_patent


def load_entity2id():
    """
    加载entity2id.txt，构建实体到ID的映射字典
    """
    _entity2id = {}
    _file = ENTITY2ID_DATA_FILE
    for _line in open(_file, encoding='utf-8').readlines():
        _entity, _id, _type = _line.strip().split('\t')
        _entity2id[_entity] = int(_id)
    return _entity2id


def load_cpc_item_and_label():
    """
    加载候选数据及其标签
    """
    _cand_item, _cand_label = [], []
    for _line in open(CAND_CPC_DATA_FILE, encoding='utf-8').readlines():
        _item, _label = _line.strip().split('\t')
        _cand_item.append(int(_item))
        _cand_label.append(int(_label))
    return _cand_item, _cand_label


def load_patent_item_and_label(_cpc_pair_id: list):
    """
    加载候选专利及标签
    """
    _cand_item, _cand_label = [], []
    _cpc1_id, _cpc2_id = _cpc_pair_id
    _patent_cand = set()

    _cpc_in_patent = load_cpc_in_patent()
    _patent_cand = _cpc_in_patent[_cpc1_id] | _cpc_in_patent[_cpc2_id]
    _patent_items = list(_patent_cand)
    _patent_labels = [1] * len(_patent_items)
    return _patent_items, _patent_labels


def lode_cand_data(_cpc_pair_id: list):
    """
    加载候选数据, 包括CPC和专利
    """
    _cand_cpc, _cand_cpc_label = load_cpc_item_and_label()
    _cand_patent, _cand_patent_label = load_patent_item_and_label(_cpc_pair_id)
    return _cand_cpc, _cand_cpc_label, _cand_patent, _cand_patent_label


def return_kr_data(_interested_interaction: tuple):
    """
    输入：技术交互，如('B60W2756', 'G06V2201')
    处理：
        1. str形式的CPC对转换为ID形式
        2. 加载候选数据
        3. 构建KGDCN数据集
    """
    # Step 0: 修正_interested_interaction形式为"B60W30"形式
    _interested_interaction = [simplify_cpc_group(_cpc) for _cpc in _interested_interaction]

    # Step 1: str形式的CPC对转换为ID形式
    _entity2id = load_entity2id()
    _cpc_pair_id = [_entity2id[_interested_interaction[0]], _entity2id[_interested_interaction[1]]]

    # Step 2: 加载候选数据
    # Step 2.1: 加载候选CPC及标签
    _cand_cpc, _cand_cpc_label, _cand_patent, _cand_patent_label = lode_cand_data(_cpc_pair_id)

    # Step 2.2: 排除候选集中与输入CPC对相同的CPC和专利
    if _cpc_pair_id[0] in _cand_cpc:
        idx = _cand_cpc.index(_cpc_pair_id[0])
        _cand_cpc.pop(idx)
        _cand_cpc_label.pop(idx)
    if _cpc_pair_id[1] in _cand_cpc:
        idx = _cand_cpc.index(_cpc_pair_id[1])
        _cand_cpc.pop(idx)
        _cand_cpc_label.pop(idx)

    # Step 3: 构建KGDCN数据集
    _ker_data = {'cpc': {
        "item": torch.tensor(_cand_cpc, dtype=torch.long),
        "label": torch.tensor(_cand_cpc_label, dtype=torch.float32),
        "user_cpc": torch.tensor(_cpc_pair_id, dtype=torch.long).unsqueeze(0).repeat(len(_cand_cpc), 1)
    }, 'patent': {
        "item": torch.tensor(_cand_patent, dtype=torch.long),
        "label": torch.tensor(_cand_patent_label, dtype=torch.float32),
        "user_cpc": torch.tensor(_cpc_pair_id, dtype=torch.long).unsqueeze(0).repeat(len(_cand_patent), 1)
    }}

    return _ker_data


if __name__ == "__main__":
    interested_interaction = ('B60W2422', 'G06V40')
    ker_data = return_kr_data(interested_interaction)
    print(ker_data['cpc']['item'].shape, ker_data['cpc']['label'].shape, ker_data['cpc']['user_cpc'].shape)
    print(ker_data['patent']['item'].shape, ker_data['patent']['label'].shape, ker_data['patent']['user_cpc'].shape)
    print(ker_data['cpc']['item'][:5], ker_data['cpc']['label'][:5], ker_data['cpc']['user_cpc'][:5])
    print(ker_data['patent']['item'][:5], ker_data['patent']['label'][:5], ker_data['patent']['user_cpc'][:5])
