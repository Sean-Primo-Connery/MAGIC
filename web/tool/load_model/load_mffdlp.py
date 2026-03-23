import sys
import torch
import torch.nn as nn
# noinspection PyProtectedMember
from torch_geometric.nn import GATv2Conv
from ..tool_construct.data_info import MFFDLP_MODEL_FILE
from ..tool_construct.model_tool import device_from_str


class GNN(nn.Module):
    """
    图神经网络
    """
    def __init__(self, _hidden_dims, _dropout=0.2):
        super(GNN, self).__init__()
        self.gnn1 = GATv2Conv(_hidden_dims[0], _hidden_dims[1], heads=4, concat=False, residual=True, dropout=_dropout)
        self.gnn2 = GATv2Conv(_hidden_dims[1], _hidden_dims[2], heads=4, concat=False, residual=True, dropout=_dropout)

    def forward(self, x, edge_index):
        x1 = self.gnn1(x, edge_index)
        x2 = self.gnn2(x1, edge_index)

        x_all = torch.cat([x1, x2], dim=-1)
        return x_all


class MLP(nn.Module):
    """
    预测网络
    """
    def __init__(self, in_dim, hid1, hid2, out_dim=2, p_drop=0.2):
        super().__init__()
        self.fc1 = nn.Linear(in_dim, hid1)
        self.fc2 = nn.Linear(hid1, hid2)
        self.fc3 = nn.Linear(hid2, out_dim)

        self.act = nn.ReLU()
        self.dropout = nn.Dropout(p_drop)

    def forward(self, x):
        x = self.fc1(x)
        x = self.act(x)
        x = self.dropout(x)

        x = self.fc2(x)
        x = self.act(x)
        x = self.dropout(x)

        return self.fc3(x)


class RNN(nn.Module):
    """
    RNN网络
    """
    def __init__(self, _input_size, _hidden_size, _num_layers, _seq_len=10, _dropout=0.2):
        super(RNN, self).__init__()
        self.rnn = nn.GRU(_input_size, _hidden_size, _num_layers, bidirectional=False, batch_first=True)
        self.agg = nn.Linear(_seq_len, 1)

        self.dropout = nn.Dropout(_dropout)

    def forward(self, x):
        x = x.permute(1, 0, 2)
        output, hn = self.rnn(x)
        output = self.dropout(output)
        x_feature = self.agg(output.permute(0, 2, 1)).flatten(1)
        return x_feature


class Fused_net(nn.Module):
    """
    特征融合网络
    """
    def __init__(self,
                 lstm_dim:  int,
                 all_dim:   int,
                 hid_dim:   int = 64,
                 dropout:   float = 0.2):
        super().__init__()

        self.proj_lstm = nn.Linear(lstm_dim, hid_dim)
        self.proj_all = nn.Linear(all_dim,  hid_dim)
        self.dropout = nn.Dropout(dropout)

    def forward(self, x_lstm, feat_all):
        z1 = self.dropout(self.proj_lstm(x_lstm))
        z2 = self.dropout(self.proj_all(feat_all))

        fused = torch.concat([z1, z2], dim=-1)

        return fused.squeeze(1)


class Model(nn.Module):
    """
    MFF-DLP模型
    """
    def __init__(self, feat_size, gnn_dims, rnn_hidden_size, rnn_num_layers, seq_len, mlp_hidden_size, drop_out=0.2):
        super(Model, self).__init__()
        self.gnn = GNN(gnn_dims, _dropout=drop_out)

        self.rnn = RNN((gnn_dims[1]+gnn_dims[2])*2+feat_size, rnn_hidden_size, rnn_num_layers, _seq_len=seq_len, _dropout=drop_out)

        self.fused = Fused_net(rnn_hidden_size, (gnn_dims[1]+gnn_dims[2])*2+feat_size, rnn_hidden_size, dropout=drop_out)

        self.mlp = MLP(in_dim=rnn_hidden_size*2+4, hid1=mlp_hidden_size[0], hid2=mlp_hidden_size[1], out_dim=2, p_drop=drop_out)

        self.mlp_lstm = MLP(in_dim=rnn_hidden_size, hid1=mlp_hidden_size[0], hid2=mlp_hidden_size[1], out_dim=2, p_drop=drop_out)
        self.mlp_all = MLP(in_dim=(gnn_dims[1]+gnn_dims[2])*2+feat_size, hid1=mlp_hidden_size[0], hid2=mlp_hidden_size[1], out_dim=2, p_drop=drop_out)

    def forward(self, x_per_year, x_all_year, label_edge_index, edge_index_every_year, label_edge_feature_every_year, edge_index_all_year,  label_edge_attr_all_year):
        # 逐年网络数据
        x_lstm = []
        for (x, edge_index, label_edge_feature) in zip(x_per_year, edge_index_every_year, label_edge_feature_every_year):
            x_per = self.gnn(x, edge_index)

            src_feature = x_per[label_edge_index[0]]
            dst_feature = x_per[label_edge_index[1]]

            node2edge_feature = torch.cat([src_feature, dst_feature], dim=1)
            x_lstm.append(torch.cat([node2edge_feature, label_edge_feature], dim=1))

        x_lstm = torch.stack(x_lstm, dim=0)
        x_lstm = self.rnn(x_lstm)

        # 坍缩网络数据
        x_all = self.gnn(x_all_year, edge_index_all_year)

        src_feature_all = x_all[label_edge_index[0]]
        dst_feature_all = x_all[label_edge_index[1]]

        node2edge_feature_all = torch.cat([src_feature_all, dst_feature_all], dim=-1)
        label_edge_feature_all = torch.cat([node2edge_feature_all, label_edge_attr_all_year], dim=1)

        _lstm_out = self.mlp_lstm(x_lstm)
        _all_out = self.mlp_all(label_edge_feature_all)

        all_feature = self.fused(x_lstm, label_edge_feature_all)
        all_feature = torch.cat([all_feature, _lstm_out, _all_out], dim=1)

        return self.mlp(all_feature), _lstm_out, _all_out


def load_mffdlp_model(_model_path: str, _device: str = "cpu"):
    """
    加载 MFFDLP 模型
    """
    _device = device_from_str(_device)

    # 关键：为旧 pickle 提供同名入口
    sys.modules.setdefault("__main__", sys.modules[__name__])
    sys.modules["__main__"].Model = Model
    sys.modules["__main__"].GNN = GNN
    sys.modules["__main__"].RNN = RNN
    sys.modules["__main__"].Fused_net = Fused_net
    sys.modules["__main__"].MLP = MLP

    _model = torch.load(_model_path, map_location=_device, weights_only=False)
    _model.to(_device).eval()

    return _model


if __name__ == "__main__":
    model = load_mffdlp_model(MFFDLP_MODEL_FILE, "cpu")
    print(model)
