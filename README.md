# 基于自编码器的电梯异常检测方法

## 项目进展

<table border="1">
  <tr> <th>Building</th> <td colspan="6">EMSD</td> 
                         <td colspan="6">WCH</td> 
                         <td colspan="4">PV</td> 
                         <td  colspan="1">WPS</td> 
                         <td colspan="1">OBS</td> 
                         <td colspan="2">VTC</td> 
                         <td colspan="4">FSD</td> 
                         <td colspan="1">TPG</td> 
                         <td colspan="1">QMH</td> 
                         <td colspan="1">QEH</td> 
                         <td colspan="2">HWE</td> </tr>
  
  <tr> <th>Lift</th> <td>L5</td> <td>L6</td> <td>L8</td> <td>L10</td> <td>L11</td> <td>L12</td> 
                     <td>L1</td> <td>L2</td> <td>L8</td> <td>L9</td> <td>L13</td> <td>L15</td> 
                     <td>T1L1</td> <td>T1L2</td> <td>T2L1</td> <td>T2L2</td> 
                     <td>L1</td> 
                     <td>L16</td> 
                     <td>L4</td> <td>L5</td> 
                     <td>L1</td> <td>L2</td> <td>L3</td> <td>L4</td> 
                     <td>L1</td> 
                     <td>L3</td> 
                     <td>L8</td> 
                     <td>L1</td> <td>L2</td> </tr>
                     
  <tr> <th>Door Motor</th> <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> 
                     <td>LAE</td> <td>LAE</td> <td>TODO</td> <td>LAE</td> <td>TODO</td> <td>TODO</td> 
                     <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> 
                     <td>TODO</td> 
                     <td>TODO</td> 
                     <td>TODO</td> <td>TODO</td> 
                     <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> 
                     <td>CAE</td> 
                     <td>CAE</td> 
                     <td>LAE</td> 
                     <td>TODO</td> <td>TODO</td> </tr>
  
  <tr> <th>Traction Motor</th> <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> 
                      <td>TODO</td> <td>TODO</td> <td>TODO</td> <td>VAE</td> <td>TODO</td> <td>TODO</td> 
                      <td>TODO</td> <td>TODO</td> <td>TODO</td> <td>TODO</td> 
                      <td>TODO</td> 
                      <td>TODO</td> 
                      <td>TODO</td> <td>TODO</td> 
                      <td>LAE</td> <td>TODO</td> <td>TODO</td> <td>TODO</td> 
                      <td>TODO</td> 
                      <td>LAE</td> 
                      <td>TODO</td> 
                      <td>TODO</td> <td>TODO</td> </tr>
  
  <tr> <th>Brake Coil</th> <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> <td>LAE</td> 
                      <td>TODO</td> <td>TODO</td> <td>TODO</td> <td>TODO</td> <td>TODO</td> <td>TODO</td> 
                      <td>TODO</td> <td>TODO</td> <td>TODO</td> <td>TODO</td> 
                      <td>TODO</td> 
                      <td>TODO</td> 
                      <td>TODO</td> <td>TODO</td> 
                      <td>TODO</td> <td>TODO</td> <td>TODO</td> <td>TODO</td> 
                      <td>TODO</td> 
                      <td>CAE</td> 
                      <td>TODO</td> 
                      <td>TODO</td> <td>TODO</td> </tr>
</table>


## 环境配置

python版本：3.8.0至3.9.13均可，推荐通过Anaconda管理

pandas版本：1.4.4

<mark>注意：版本不匹配将导致很严重的问题！如果遇到`ModuleNotFoundError: No module named 'pandas.core.indexes.numeric'`的报错，请检查pandas版本。


### eval&matrix.py

该文件用于绘制混淆矩阵，方便观察模型的分类效果。这只在已知真实异常样本的情况下才会用到。该文件已经年久失修，请自行修改！
