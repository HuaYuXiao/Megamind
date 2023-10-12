from tqdm import trange
from matplotlib import pyplot as plt
from sklearn.preprocessing import MinMaxScaler
from torch.utils import data
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import os


class LSTM_AutoEncoder_Door(nn.Module):
    def __init__(self, input_size, hidden_size_LSTM1, hidden_size_LSTM2, hidden_size_LSTM3, hidden_size_fc1,
                 hidden_size_fc2, batch_size):
        super(LSTM_AutoEncoder_Door, self).__init__()
        self.input_size = input_size
        self.hidden_size_LSTM1 = hidden_size_LSTM1
        self.hidden_size_LSTM2 = hidden_size_LSTM2
        self.hidden_size_LSTM3 = hidden_size_LSTM3
        self.batch_size = batch_size
        self.hidden_size_fc1 = hidden_size_fc1
        self.hidden_size_fc2 = hidden_size_fc2
        self.Encoder_LSTM1 = nn.LSTM(self.input_size, self.hidden_size_LSTM1, num_layers=1, batch_first=True)
        self.Encoder_LSTM2 = nn.LSTM(self.hidden_size_LSTM1, self.hidden_size_LSTM2, num_layers=1, batch_first=True, dropout=0.2)
        self.Encoder_LSTM3 = nn.LSTM(self.hidden_size_LSTM2, self.hidden_size_LSTM3, num_layers=1, batch_first=True, dropout=0.1)
        self.Encoder_fc1 = nn.Linear(self.hidden_size_LSTM3, self.hidden_size_fc1)
        self.Encoder_fc2 = nn.Linear(self.hidden_size_fc1, self.hidden_size_fc2)

        self.Decoder_fc1 = nn.Linear(self.hidden_size_fc2, self.hidden_size_fc1)
        self.Decoder_fc2 = nn.Linear(self.hidden_size_fc1, self.hidden_size_LSTM3)
        self.Decoder_LSTM1 = nn.LSTM(self.hidden_size_LSTM3, self.hidden_size_LSTM2, num_layers=1, batch_first=True)
        self.Decoder_LSTM2 = nn.LSTM(self.hidden_size_LSTM2, self.hidden_size_LSTM1, num_layers=1, batch_first=True)
        self.Decoder_fc3 = nn.Linear(self.hidden_size_LSTM1, self.input_size)
        self.relu = nn.ReLU()

    def forward(self, input_x):
        input_x = input_x.view(len(input_x), 1, -1)
        encoder_lstm1, (_, _) = self.Encoder_LSTM1(input_x,
                                                   ((torch.zeros(1, self.batch_size, self.hidden_size_LSTM1)).cuda(),
                                                    (torch.zeros(1, self.batch_size, self.hidden_size_LSTM1)).cuda()))
        encoder_lstm2, (_, _) = self.Encoder_LSTM2(encoder_lstm1,
                                                   ((torch.zeros(1, self.batch_size, self.hidden_size_LSTM2)).cuda(),
                                                    (torch.zeros(1, self.batch_size, self.hidden_size_LSTM2)).cuda()))
        encoder_lstm, (_, _) = self.Encoder_LSTM3(encoder_lstm2,
                                                  ((torch.zeros(1, self.batch_size, self.hidden_size_LSTM3)).cuda(),
                                                   (torch.zeros(1, self.batch_size, self.hidden_size_LSTM3)).cuda()))
        encoder_fc1 = self.Encoder_fc1(encoder_lstm)
        encoder_fc2 = self.relu(encoder_fc1)
        encoder_out = self.Encoder_fc2(encoder_fc2)

        decoder_fc1 = self.relu(self.Decoder_fc1(encoder_out))
        decoder_fc2 = self.relu(self.Decoder_fc2(decoder_fc1))
        decoder_lstm1, (_, _) = self.Decoder_LSTM1(decoder_fc2,
                                                   ((torch.zeros(1, self.batch_size, self.hidden_size_LSTM2)).cuda(),
                                                    (torch.zeros(1, self.batch_size, self.hidden_size_LSTM2)).cuda()))
        decoder_lstm2, (_, _) = self.Decoder_LSTM2(decoder_lstm1,
                                                   ((torch.zeros(1, self.batch_size, self.hidden_size_LSTM1)).cuda(),
                                                    (torch.zeros(1, self.batch_size, self.hidden_size_LSTM1)).cuda()))
        decoder_out = self.relu(self.Decoder_fc3(decoder_lstm2))

        encoder2_lstm1, (_, _) = self.Encoder_LSTM1(decoder_out,
                                                    ((torch.zeros(1, self.batch_size, self.hidden_size_LSTM1)).cuda(),
                                                     (torch.zeros(1, self.batch_size, self.hidden_size_LSTM1)).cuda()))
        encoder2_lstm2, (_, _) = self.Encoder_LSTM2(encoder2_lstm1,
                                                    ((torch.zeros(1, self.batch_size, self.hidden_size_LSTM2)).cuda(),
                                                     (torch.zeros(1, self.batch_size, self.hidden_size_LSTM2)).cuda()))
        encoder2_lstm, (_, _) = self.Encoder_LSTM3(encoder2_lstm2,
                                                   ((torch.zeros(1, self.batch_size, self.hidden_size_LSTM3)).cuda(),
                                                    (torch.zeros(1, self.batch_size, self.hidden_size_LSTM3)).cuda()))
        encoder2_fc1 = self.Encoder_fc1(encoder2_lstm)
        encoder2_fc2 = self.relu(encoder2_fc1)
        encoder2_out = self.Encoder_fc2(encoder2_fc2)

        return decoder_out.squeeze(), encoder_out.squeeze(), encoder2_out.squeeze()
