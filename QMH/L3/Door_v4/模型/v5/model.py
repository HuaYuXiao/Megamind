from define import *


class AutoEncoder(nn.Module):
    def __init__(self):
        super(AutoEncoder, self).__init__()
        self.conv0 = nn.Conv1d(in_channels=batch_size, 
                               out_channels=channel_big, 
                               kernel_size=kernel_size, 
                               stride=stride)
        self.conv1 = nn.Conv1d(in_channels=channel_big, 
                               out_channels=channel_small, 
                               kernel_size=kernel_size, 
                               stride=stride)
        self.convT0 = nn.ConvTranspose1d(in_channels=channel_small, 
                                         out_channels=channel_big, 
                                         kernel_size=kernel_size, 
                                         stride=stride)
        self.convT1 = nn.ConvTranspose1d(in_channels=channel_big, 
                                         out_channels=batch_size, 
                                         kernel_size=kernel_size, 
                                         stride=stride)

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
