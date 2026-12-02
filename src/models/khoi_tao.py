"""Khởi tạo trọng số cho A5 phần làm thêm (giáo trình 4.3, trang 58–62; NHAT_KY mục 2026-11-30).

Áp cho trọng số của mọi Conv2d và Linear. Bias của Linear đặt về 0 (conv của A4 không có bias).
BatchNorm giữ mặc định (γ = 1, β = 0).

  default    không làm gì: mặc định của PyTorch, kaiming_uniform_(a=√5), tức var(w) = 1/(3·N_in)
  he         Gaussian, var(w) = 2/N_in (He và cộng sự 2015; giáo trình 4.3.4). kaiming_normal_, mode fan_in, ReLU
  xavier     Gaussian, var(w) = 2/(N_in + N_out) (Glorot và Bengio 2010, bản bài gốc; giáo trình 4.3.3). xavier_normal_
  normal001  Gaussian, độ lệch chuẩn 0,01. Kế hoạch dùng mức này để thấy tín hiệu, gradient bị triệt tiêu
N_in của conv là C_vào·k·k, N_out là C_ra·k·k.
"""
from torch import nn

INITS = ("default", "he", "xavier", "normal001")


def khoi_tao(model, kind):
    if kind == "default":
        return model
    for m in model.modules():
        if isinstance(m, (nn.Conv2d, nn.Linear)):
            if kind == "he":
                nn.init.kaiming_normal_(m.weight, mode="fan_in", nonlinearity="relu")
            elif kind == "xavier":
                nn.init.xavier_normal_(m.weight)
            elif kind == "normal001":
                nn.init.normal_(m.weight, 0.0, 0.01)
            else:
                raise SystemExit(f"Không có cách khởi tạo '{kind}'. Có: {', '.join(INITS)}")
            if m.bias is not None:
                nn.init.zeros_(m.bias)
    return model
