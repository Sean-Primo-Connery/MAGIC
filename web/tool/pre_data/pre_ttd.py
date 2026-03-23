import torch
from datasets import DatasetDict
import numpy as np
from ..tool_construct.data_info import SUBCLASS2ID_DATA_FILE, TTD_DATA_FILE


def load_subclass2id():
    """
    加载 SubClass2ID.txt，返回技术领域到ID的映射字典
    """
    _subclass2id = {}
    with open(SUBCLASS2ID_DATA_FILE, "r", encoding="utf-8") as f:
        for line in f:
            _subclass, _id = line.split("\t")
            _subclass2id[_subclass] = int(_id)
    return _subclass2id


def load_ttd_data():
    """
    加载 TTD 数据集
    """
    _ttd_data = DatasetDict.load_from_disk(TTD_DATA_FILE)
    return _ttd_data


def return_ttd_data(_interested_subclass_list: list):
    """
    输入：
        1. 关注的技术领域，如["B60W", "G05B"]
    处理：
        1. 关注技术领域与其他领域构建交互
        2. 构建这些交互的特征数据集
        3. 处理返回数据
    """
    # Step 0: 准备ID形式的关注技术领域列表
    _subclass2id = load_subclass2id()
    _id2subclass = {v: k for k, v in _subclass2id.items()}
    _all_subclass_id_list = list(_subclass2id.values())

    _interested_subclass_id_list = []
    for _subclass in _interested_subclass_list:
        assert _subclass in _subclass2id, f"技术领域 {_subclass} 不在 SubClass2ID 中"
        _interested_subclass_id_list.append(_subclass2id[_subclass])

    # Step 1: 构建关注技术领域与其他技术领域的交互
    _all_interested_interactions = []
    for _interested_subclass_id in _interested_subclass_id_list:
        for _other_subclass_id in _all_subclass_id_list:
            if _other_subclass_id != _interested_subclass_id:
                _all_interested_interactions.append([_interested_subclass_id, _other_subclass_id])

    # Step 2: 构建这些交互的特征数据集
    # Step 2.1: 交互边的索引
    _ttd_data = load_ttd_data()
    _all_year = list(_ttd_data.keys())
    _all_edge_index = torch.tensor(_ttd_data[_all_year[0]]['all_edge_index'][0]).t().tolist()  # (E, 2)

    _all_interested_interactions_index = []
    for _interested_interaction in _all_interested_interactions:
        if _interested_interaction in _all_edge_index:
            _all_interested_interactions_index.append(_all_edge_index.index(_interested_interaction))

    # Step 2.2: 构建交互边的特征
    _all_interested_interactions_features = []
    for _year in _all_year:
        _year_ttd_data = _ttd_data[_year].to_pandas().to_dict()
        _year_features = torch.tensor(np.array(_year_ttd_data['edge_feature'][0].tolist()), dtype=torch.float32)  # (E, F)
        _year_flow = torch.tensor(_year_ttd_data['y'][0], dtype=torch.float32).unsqueeze(-1)  # (E, 1)
        _year_all_features = torch.cat([_year_features, _year_flow], dim=-1)  # (E, F+1)
        _all_interested_interactions_features.append(_year_all_features[_all_interested_interactions_index])  # (E_interested, F+1)

    _all_interested_interactions_features = torch.stack(_all_interested_interactions_features, dim=0)  # (T, E_interested, F+1)
    _all_interested_interactions_features = _all_interested_interactions_features.permute(1, 0, 2)  # (E_interested, T, F+1)

    # Step 3: 处理返回数据
    _all_interested_str_interactions = [(_id2subclass[_pair[0]], _id2subclass[_pair[1]]) for _pair in _all_interested_interactions]

    return _all_interested_str_interactions, _all_interested_interactions_features


if __name__ == "__main__":
    interested_subclass_list = ["B60W", "G05B"]
    all_interested_str_interactions, all_interested_interactions_features = return_ttd_data(interested_subclass_list)
    print(len(all_interested_str_interactions), all_interested_interactions_features.shape)
    print(all_interested_str_interactions[:5])
    print(all_interested_interactions_features[:5])
