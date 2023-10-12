# -*- coding: utf-8 -*-
"""
Created on Thu Jan 14 04:21:36 2021

@author: chais
"""


# -*- coding: utf-8 -*-
"""
Created on Sun Nov 29 20:47:20 2020

@author: 12345678
"""

# -*- coding: utf-8 -*-
"""
Created on Wed Jun 24 15:56:34 2020

@author: 12345678
"""


import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.dates as mdates

###################################################
########### Time series visulization ##############
###################################################
def PlotOneBrake(sequence, fileID, segID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize)  
    fig, ax1 = plt.subplots()
    color = 'tab:blue'

    lns1 = ax1.plot(sequence['Door'], linestyle='-', 
                    linewidth=linewidth, color='#1F77B4', label='Door')
    lns2 = ax1.plot(sequence['Brake'], linestyle='-',
                    linewidth=linewidth, color='#2C9F2C', label='Brake')
    lns3 = ax1.plot(sequence['Safety'], linestyle='-', 
                    linewidth=linewidth, color='#9467BD', label='Safety')
    #ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color)
    #ax1.set_ylim([0,2.0])
    
    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns4 = ax2.plot(sequence['Motor'], linestyle='-', 
                    linewidth=linewidth, color=color, label='Motor')
    ax2.grid(False)
    ax2.set_ylabel('Motor Current (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
    #ax2.set_ylim([0,35])
    
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    # Set x-axis major ticks to weekly interval, on Mondays
    #ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))
    # Format x-tick labels as %H:%m:%s
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns1+lns2+lns3+lns4
    labs = [l.get_label() for l in lns]
#    ax1.legend(lns, labs, bbox_to_anchor=(1.05, 1.0), loc='upper left',
#               fancybox=True, framealpha=1,shadow=True, borderpad=1)
    ax1.legend(lns, labs, ncol=4, loc='upper center')

    plt.title('Current Signals:' + str(sequence.index[0]) +
              '---' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel( fileID + '-' + '#'+ str(segID) + '    [ Duration: ' + str(duration) + ' s ]')

    
def PlotOneBrakeVel(sequence, fileID, segID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize)  
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns0 = ax1.plot(sequence['Velocity'], linestyle='-', 
                    linewidth=linewidth, color='#0c0c0d', label='Velocity')
    lns1 = ax1.plot(sequence['Door'], linestyle='-', 
                    linewidth=linewidth, color='#1F77B4', label='Door')
    lns2 = ax1.plot(sequence['Brake'], linestyle='-',
                    linewidth=linewidth, color='#2C9F2C', label='Brake')
    lns3 = ax1.plot(sequence['Safety'], linestyle='-', 
                    linewidth=linewidth, color='#9467BD', label='Safety')
    #ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Door/Brake/Safety Current (A)\n Velocity (m/s)', color=color)
    #ax1.set_ylim([0,2.0])
    
    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns4 = ax2.plot(sequence['Motor'], linestyle='-', 
                    linewidth=linewidth, color=color, label='Motor')
    ax2.grid(False)
    ax2.set_ylabel('Motor Current (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
    #ax2.set_ylim([0,35])
    
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    # Set x-axis major ticks to weekly interval, on Mondays
    #ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))
    # Format x-tick labels as %H:%m:%s
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns0+lns1+lns2+lns3+lns4
    labs = [l.get_label() for l in lns]
#    ax1.legend(lns, labs, bbox_to_anchor=(1.05, 1.0), loc='upper left',
#               fancybox=True, framealpha=1,shadow=True, borderpad=1)
    ax1.legend(lns, labs, ncol=5, loc='upper center')

    plt.title('Current Signals:' + str(sequence.index[0]) +
              '---' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel( fileID + '-' + '#'+ str(segID) + '    [ Duration: ' + str(duration) + ' s ]')


def PlotDist(sequence, fileID, segID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize)  
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns0 = ax1.plot(sequence['DIST'], linestyle='-', 
                    linewidth=linewidth, color='#0c0c0d', label='DIST')
    
    #ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Distance (cm)', color=color)
    #ax1.set_ylim([0,2.0])
    
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    # Set x-axis major ticks to weekly interval, on Mondays
    #ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))
    # Format x-tick labels as %H:%m:%s
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns0
    labs = [l.get_label() for l in lns]
#    ax1.legend(lns, labs, bbox_to_anchor=(1.05, 1.0), loc='upper left',
#               fancybox=True, framealpha=1,shadow=True, borderpad=1)
    ax1.legend(lns, labs, ncol=1, loc='upper right')

    plt.title('Distance Signals:' + str(sequence.index[0]) +
              '---' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel( fileID + '-' + '#'+ str(segID) + '    [ Duration: ' + str(duration) + ' s ]')


def PlotTwoBrake(sequence, fileID, segID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize)  
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns1 = ax1.plot(sequence['Door'], linestyle='-', 
                    linewidth=linewidth, color='#1F77B4', label='Door')
    lns2 = ax1.plot(sequence['Brake A'], linestyle='-',
                    linewidth=linewidth, color='#2C9F2C', label='Brake A')

    lns3 = ax1.plot(sequence['Safety'], linestyle='-', 
                    linewidth=linewidth, color='#9467BD', label='Safety')
                    
    lns5 = ax1.plot(sequence['Brake B'], linestyle='-',
                    linewidth=linewidth, color='#bbe81a', label='Brake B')
    #ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color)
#    ax1.set_ylim([0,2.0])
    
    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns4 = ax2.plot(sequence['Motor'], linestyle='-', 
                    linewidth=linewidth, color=color, label='Motor')
    ax2.grid(False)
    ax2.set_ylabel('Motor Current (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
#    ax2.set_ylim([0,50])
    
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    # Set x-axis major ticks to weekly interval, on Mondays
    #ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))
    # Format x-tick labels as %H:%m:%s
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns1+lns2+lns3+lns4+lns5
    labs = [l.get_label() for l in lns]
#    ax1.legend(lns, labs, bbox_to_anchor=(1.05, 1.0), loc='upper left',
#               fancybox=True, framealpha=1,shadow=True, borderpad=1)
    ax1.legend(lns, labs, ncol=5, loc='upper center')

    plt.title('Current Signals:' + str(sequence.index[0]) +
              '---' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel( fileID + '-' + '#'+ str(segID) + '    [ Duration: ' + str(duration) + ' s ]')

    
def PlotTwoBrake_KF(sequence, fileID, segID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize)  
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns1 = ax1.plot(sequence['Door_KF'], linestyle='-', 
                    linewidth=linewidth, color='#1F77B4', label='Door')
    lns2 = ax1.plot(sequence['Brake A_KF'], linestyle='-',
                    linewidth=linewidth, color='#2C9F2C', label='Brake A')

    lns3 = ax1.plot(sequence['Safety'], linestyle='-', 
                    linewidth=linewidth, color='#9467BD', label='Safety')
                    
    lns5 = ax1.plot(sequence['Brake B_KF'], linestyle='-',
                    linewidth=linewidth, color='#bbe81a', label='Brake B')
    #ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color)
#    ax1.set_ylim([0,2.0])
    
    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns4 = ax2.plot(sequence['Motor_KF'], linestyle='-', 
                    linewidth=linewidth, color=color, label='Motor')
    ax2.grid(False)
    ax2.set_ylabel('Motor Current (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
#    ax2.set_ylim([0,50])
    
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    # Set x-axis major ticks to weekly interval, on Mondays
    #ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))
    # Format x-tick labels as %H:%m:%s
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns1+lns2+lns3+lns4+lns5
    labs = [l.get_label() for l in lns]
#    ax1.legend(lns, labs, bbox_to_anchor=(1.05, 1.0), loc='upper left',
#               fancybox=True, framealpha=1,shadow=True, borderpad=1)
    ax1.legend(lns, labs, ncol=5, loc='upper center')

    plt.title('Current Signals:' + str(sequence.index[0]) +
              '---' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel( fileID + '-' + '#'+ str(segID) + '    [ Duration: ' + str(duration) + ' s ]')

    
    
    
def PlotTwoBrakeVel(sequence, fileID, segID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize)  
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns0 = ax1.plot(sequence['Velocity'], linestyle='-', 
                    linewidth=linewidth, color='#0c0c0d', label='Velocity')
    lns1 = ax1.plot(sequence['Door'], linestyle='-', 
                    linewidth=linewidth, color='#1F77B4', label='Door')
    lns2 = ax1.plot(sequence['Brake A'], linestyle='-',
                    linewidth=linewidth, color='#2C9F2C', label='Brake A')

    lns3 = ax1.plot(sequence['Safety'], linestyle='-', 
                    linewidth=linewidth, color='#9467BD', label='Safety')
                    
    lns5 = ax1.plot(sequence['Brake B'], linestyle='-',
                    linewidth=linewidth, color='#bbe81a', label='Brake B')
    #ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Door/Brake/Safety Current (A)\n Velocity (m/s)', color=color)
#    ax1.set_ylim([0,2.0])
    
    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns4 = ax2.plot(sequence['Motor'], linestyle='-', 
                    linewidth=linewidth, color=color, label='Motor')
    ax2.grid(False)
    ax2.set_ylabel('Motor Current (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
#    ax2.set_ylim([0,50])
    
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    # Set x-axis major ticks to weekly interval, on Mondays
    #ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))
    # Format x-tick labels as %H:%m:%s
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns0+lns1+lns2+lns3+lns4+lns5
    labs = [l.get_label() for l in lns]
#    ax1.legend(lns, labs, bbox_to_anchor=(1.05, 1.0), loc='upper left',
#               fancybox=True, framealpha=1,shadow=True, borderpad=1)
    ax1.legend(lns, labs, bbox_to_anchor=(0.5, 1.14), loc='upper center', fancybox=True, framealpha=1, shadow=True, ncol=6)
    plt.title('Current Signals:' + str(sequence.index[0]) +
              '---' + str(sequence.index[-1]),pad=39)
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel( fileID + '-' + '#'+ str(segID) + '    [ Duration: ' + str(duration) + ' s ]')
    plt.show()

def PlotTwoBrakeVel_KF(sequence, fileID, segID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize)  
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns0 = ax1.plot(sequence['Velocity'], linestyle='-', 
                    linewidth=linewidth, color='#0c0c0d', label='Velocity')
    lns1 = ax1.plot(sequence['Door_KF'], linestyle='-', 
                    linewidth=linewidth, color='#1F77B4', label='Door')
    lns2 = ax1.plot(sequence['Brake A_KF'], linestyle='-',
                    linewidth=linewidth, color='#2C9F2C', label='Brake A')

    lns3 = ax1.plot(sequence['Safety'], linestyle='-', 
                    linewidth=linewidth, color='#9467BD', label='Safety')
                    
    lns5 = ax1.plot(sequence['Brake B_KF'], linestyle='-',
                    linewidth=linewidth, color='#bbe81a', label='Brake B')
    #ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Door/Brake/Safety Current (A)\n Velocity (m/s)', color=color)
#    ax1.set_ylim([0,2.0])
    
    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns4 = ax2.plot(sequence['Motor_KF'], linestyle='-', 
                    linewidth=linewidth, color=color, label='Motor')
    ax2.grid(False)
    ax2.set_ylabel('Motor Current (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
#    ax2.set_ylim([0,50])
    
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    # Set x-axis major ticks to weekly interval, on Mondays
    #ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))
    # Format x-tick labels as %H:%m:%s
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns0+lns1+lns2+lns3+lns4+lns5
    labs = [l.get_label() for l in lns]
#    ax1.legend(lns, labs, bbox_to_anchor=(1.05, 1.0), loc='upper left',
#               fancybox=True, framealpha=1,shadow=True, borderpad=1)
    # ax1.legend(lns, labs, ncol=6, loc='upper center')
    ax1.legend(lns, labs, bbox_to_anchor=(0.5, 1.14), loc='upper center', fancybox=True, framealpha=1, shadow=True, ncol=6)
    plt.title('Current Signals:' + str(sequence.index[0]) +
              '---' + str(sequence.index[-1]),pad=39)
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel( fileID + '-' + '#'+ str(segID) + '    [ Duration: ' + str(duration) + ' s ]')
    plt.show()

def SaveTwoBrake_KF(sequence, fileID, segID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize)  
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns1 = ax1.plot(sequence['Door_KF'], linestyle='-', 
                    linewidth=linewidth, color='#1F77B4', label='Door')
    lns2 = ax1.plot(sequence['Brake A_KF'], linestyle='-',
                    linewidth=linewidth, color='#2C9F2C', label='Brake A')

    lns3 = ax1.plot(sequence['Safety'], linestyle='-', 
                    linewidth=linewidth, color='#9467BD', label='Safety')
                    
    lns5 = ax1.plot(sequence['Brake B_KF'], linestyle='-',
                    linewidth=linewidth, color='#bbe81a', label='Brake B')
    #ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color)
#    ax1.set_ylim([0,2.0])
    
    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns4 = ax2.plot(sequence['Motor_KF'], linestyle='-', 
                    linewidth=linewidth, color=color, label='Motor')
    ax2.grid(False)
    ax2.set_ylabel('Motor Current (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
#    ax2.set_ylim([0,50])
    
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    # Set x-axis major ticks to weekly interval, on Mondays
    #ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))
    # Format x-tick labels as %H:%m:%s
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));

    fig.tight_layout()  # otherwise the right y-label is slightly clipped

    # set all labels in one legend
    lns = lns1+lns2+lns3+lns4+lns5
    labs = [l.get_label() for l in lns]
#    ax1.legend(lns, labs, bbox_to_anchor=(1.05, 1.0), loc='upper left',
#               fancybox=True, framealpha=1,shadow=True, borderpad=1)
    ax1.legend(lns, labs, ncol=5, loc='upper center')

    plt.title('Current Signals:' + str(sequence.index[0]) +
              '---' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel( fileID + '-' + '#'+ str(segID) + '    [ Duration: ' + str(duration) + ' s ]')
    plt.savefig(fileID + '-' + '#'+ str(segID))
    plt.close('all')


#####仅画出门电流信号
def MySaveTwoBrake_KF(sequence, fileID, segID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize':(fig_L, fig_W)})
    sns.set(font_scale=fontsize)
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns1 = ax1.plot(sequence['Door_KF'], linestyle='-',
                    linewidth=linewidth, color='#1F77B4', label='Door')
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Door Current (A)', color=color)
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    lns = lns1
    labs = [l.get_label() for l in lns]
    ax1.legend(lns, labs, ncol=5, loc='upper center')
    plt.title('Current Signals:' + str(sequence.index[0]) +
              '---' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel(fileID + '-' + '#'+ str(segID) + '    [ Duration: ' + str(duration) + ' s ]')
    plt.savefig(fileID + '-' + '#'+ str(segID))
    plt.close()


def SaveOneBrake_KF(sequence, fileID, segID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize': (fig_L, fig_W)})
    sns.set(font_scale=fontsize)
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns1 = ax1.plot(sequence['Door_KF'], linestyle='-',
                    linewidth=linewidth, color='#1F77B4', label='Door')
    lns2 = ax1.plot(sequence['Brake'], linestyle='-',
                    linewidth=linewidth, color='#2C9F2C', label='Brake A')
    
    lns3 = ax1.plot(sequence['Safety'], linestyle='-',
                    linewidth=linewidth, color='#9467BD', label='Safety')

    # ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color)
    #    ax1.set_ylim([0,2.0])
    
    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns4 = ax2.plot(sequence['Motor_KF'], linestyle='-',
                    linewidth=linewidth, color=color, label='Motor')
    ax2.grid(False)
    ax2.set_ylabel('Motor Current (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
    #    ax2.set_ylim([0,50])
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    # Set x-axis major ticks to weekly interval, on Mondays
    # ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))
    # Format x-tick labels as %H:%m:%s
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    
    # set all labels in one legend
    lns = lns1 + lns2 + lns3 + lns4
    labs = [l.get_label() for l in lns]
    #    ax1.legend(lns, labs, bbox_to_anchor=(1.05, 1.0), loc='upper left',
    #               fancybox=True, framealpha=1,shadow=True, borderpad=1)
    ax1.legend(lns, labs, ncol=4, loc='upper center')
    
    plt.title('Current Signals:' + str(sequence.index[0]) +
              '---' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel(fileID + '-' + '#' + str(segID) + '    [ Duration: ' + str(duration) + ' s ]')
    plt.savefig(fileID + '-' + '#' + str(segID))
    plt.close('all')
    return str(sequence.index[0]), str(sequence.index[-1])


def Save_Rev_KF(sequence, fileID, segID, fig_L, fig_W, fontsize, linewidth):
    sns.set(rc={'figure.figsize': (fig_L, fig_W)})
    sns.set(font_scale=fontsize)
    fig, ax1 = plt.subplots()
    color = 'tab:blue'
    lns1 = ax1.plot(sequence['Door_KF'], linestyle='-',
                    linewidth=linewidth, color='#1F77B4', label='Door')
    lns2 = ax1.plot(sequence['Brake'], linestyle='-',
                    linewidth=linewidth, color='#2C9F2C', label='Brake A')
    
    lns3 = ax1.plot(sequence['Safety'], linestyle='-',
                    linewidth=linewidth, color='#9467BD', label='Safety')
    
    # lns5 = ax1.plot(sequence['Resv-1'], linestyle='-',
    lns5 = ax1.plot(sequence['Resv1_KF'], linestyle='-',
                    linewidth=linewidth, color='orange', label='Resv-1')
    # ax1.grid(False)
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylabel('Door/Brake/Safety Current (A)', color=color)
    #    ax1.set_ylim([0,2.0])
    
    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    color = 'tab:red'
    lns4 = ax2.plot(sequence['Motor_KF'], linestyle='-',
                    linewidth=linewidth, color=color, label='Motor')
    ax2.grid(False)
    ax2.set_ylabel('Motor Current (A)', color=color)  # we already handled the x-label with ax1
    ax2.tick_params(axis='y', labelcolor=color)
    #    ax2.set_ylim([0,50])
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    # Set x-axis major ticks to weekly interval, on Mondays
    # ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MONDAY))
    # Format x-tick labels as %H:%m:%s
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'));
    
    fig.tight_layout()  # otherwise the right y-label is slightly clipped
    
    # set all labels in one legend
    lns = lns1 + lns2 + lns3 + lns4 + lns5
    labs = [l.get_label() for l in lns]
    #    ax1.legend(lns, labs, bbox_to_anchor=(1.05, 1.0), loc='upper left',
    #               fancybox=True, framealpha=1,shadow=True, borderpad=1)
    ax1.legend(lns, labs, ncol=5, loc='upper center')
    
    plt.title('Current Signals:' + str(sequence.index[0]) +
              '---' + str(sequence.index[-1]))
    duration = (sequence.index[-1] - sequence.index[0]).total_seconds()
    ax1.set_xlabel(fileID + '-' + '#' + str(segID) + '    [ Duration: ' + str(duration) + ' s ]')
    plt.savefig(fileID + '-' + '#' + str(segID))
    plt.close('all')
