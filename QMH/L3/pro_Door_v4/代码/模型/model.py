import torch
import torch.nn as nn
import torch.nn.functional as F


class AutoEncoder(nn.Module):
    def __init__(self, batch_size):
        super(AutoEncoder, self).__init__()
        self.conv0 = nn.Conv1d(in_channels=batch_size, out_channels=32, kernel_size=7, stride=2)
        self.conv1 = nn.Conv1d(in_channels=32, out_channels=16, kernel_size=7, stride=2)
        self.convT0 = nn.ConvTranspose1d(in_channels=16, out_channels=32, kernel_size=7, stride=2)
        self.convT1 = nn.ConvTranspose1d(in_channels=32, out_channels=batch_size, kernel_size=7, stride=2)

    def forward(self, x):
        x = self.conv0(x)
        x = F.relu(x)
        x = F.dropout(x, 0.2)
        x = self.conv1(x)
        x = F.relu(x)
        x = self.convT0(x)
        x = F.relu(x)
        x = F.dropout(x, 0.2)
        x = self.convT1(x)
        return x
