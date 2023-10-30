import torch
import torch.nn as nn


class LSTM_AutoEncoder_Door(nn.Module):
    def __init__(self, input_size, hidden_size_LSTM, hidden_size_fc, batch_size):
        super(LSTM_AutoEncoder_Door, self).__init__()
        self.input_size = input_size
        self.hidden_size_LSTM = hidden_size_LSTM
        self.hidden_size_fc = hidden_size_fc
        self.batch_size = batch_size

        self.Encoder_LSTM = nn.LSTM(self.input_size,
                                     self.hidden_size_LSTM,
                                     num_layers=1,
                                     batch_first=True)
        self.Encoder_fc = nn.Linear(self.hidden_size_LSTM,
                                     self.hidden_size_fc)

        self.Decoder_fc = nn.Linear(self.hidden_size_fc,
                                     self.hidden_size_LSTM)
        self.Decoder_LSTM = nn.LSTM(self.hidden_size_LSTM,
                                     self.input_size,
                                     num_layers=1,
                                     batch_first=True)
        self.relu = nn.ReLU()

    def forward(self, input_x):
        input_x = input_x.view(len(input_x), 1, -1)
        encoder_lstm, (_, _) = self.Encoder_LSTM(input_x,
                                                  ((torch.zeros(1, self.batch_size, self.input_size)).cuda(),
                                                   (torch.zeros(1, self.batch_size, self.hidden_size_LSTM)).cuda()))
        encoder_fc = self.Encoder_fc(encoder_lstm)
        encoder_out = self.relu(encoder_fc)

        decoder_fc = self.Decoder_fc(encoder_out)
        decoder_lstm, (_, _) = self.Decoder_LSTM(decoder_fc,
                                                   ((torch.zeros(1, self.batch_size, self.hidden_size_LSTM)).cuda(),
                                                    (torch.zeros(1, self.batch_size, self.input_size)).cuda()))
        decoder_out = self.relu(decoder_lstm)

        return decoder_out.squeeze()
