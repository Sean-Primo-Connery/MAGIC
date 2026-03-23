import sys
import torch
import torch.nn as nn
from ..tool_construct.data_info import SAFE_GRU_MODEL_FILE
from ..tool_construct.model_tool import device_from_str


class SAttn(nn.Module):
    """
    自注意力
    """
    def __init__(self, input_dim):
        super(SAttn, self).__init__()
        self.q = nn.Linear(input_dim, input_dim, bias=False)
        self.k = nn.Linear(input_dim, input_dim, bias=False)
        self.v = nn.Linear(input_dim, input_dim, bias=False)

    def forward(self, input_tensor):
        q = self.q(input_tensor)
        k = self.k(input_tensor)
        v = self.v(input_tensor)
        attn = torch.matmul(q, k.permute(0, 2, 1))
        attn = torch.softmax(attn, dim=2)
        output = torch.matmul(attn, v)
        return output


class FFTLayer(nn.Module):
    """
    频域增强
    """
    def __init__(self, seq_len, feat_size):
        super(FFTLayer, self).__init__()
        self.seq_len = seq_len

        self.complex_weight = nn.Parameter(torch.randn(1, seq_len // 2 + 1, feat_size, 2, requires_grad=True))

    def forward(self, _x):
        hidden_states = _x
        x = torch.fft.rfft(hidden_states, n=self.seq_len, dim=1, norm='forward')
        weight = torch.view_as_complex(self.complex_weight)
        x = x * weight
        suq_emb_fft = torch.fft.irfft(x, n=self.seq_len, dim=1, norm='forward')

        return suq_emb_fft


class GRUModel(nn.Module):
    """
    SAFE-GRU模型
    """
    def __init__(self, input_size, hidden_size, output_size, seq_len=9, num_layers=1):
        super(GRUModel, self).__init__()

        # RNN (单向单层GRU)
        self.rnn = nn.GRU(input_size, hidden_size, num_layers,
                          batch_first=True, bidirectional=False)

        # FFT
        self.fft = FFTLayer(seq_len, input_size)

        # pool
        self.weight_aggr = nn.Linear(seq_len, 1)

        # Att
        self.EAtt = SAttn(input_size+hidden_size)

        # Prediction
        self.pred = nn.Sequential(
            nn.Linear(input_size+hidden_size, input_size),
            nn.ReLU(),
            nn.Linear(input_size, output_size)
        )

    def forward(self, _x):
        # RNN: Trend
        f_trend, _ = self.rnn(_x)

        # FFT: Cycle
        f_cycle = self.fft(_x)

        # Att
        combine_feature = torch.cat([f_trend, f_cycle], dim=-1)
        combine_feature = self.EAtt(combine_feature)
        combine_feature = self.weight_aggr(combine_feature.permute(0, 2, 1)).flatten(1)

        # Prediction
        hn = self.pred(combine_feature)
        return hn


def load_safe_gru(_model_path: str, _device="cpu") -> nn.Module:
    """
    加载 SAFE-GRU 模型
    """
    _device = device_from_str(_device)

    # 关键：为旧 pickle 提供同名入口
    sys.modules.setdefault("__main__", sys.modules[__name__])
    sys.modules["__main__"].GRUModel = GRUModel
    sys.modules["__main__"].SAttn = SAttn
    sys.modules["__main__"].FFTLayer = FFTLayer

    _model = torch.load(_model_path, map_location=_device, weights_only=False)
    _model.to(_device).eval()
    return _model


if __name__ == "__main__":
    model = load_safe_gru(SAFE_GRU_MODEL_FILE, "mps")
    print(model)
