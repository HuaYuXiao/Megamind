# 设置最低的CMake版本要求
cmake_minimum_required(VERSION 3.12)

# 设置项目名称
project(DoorCAE)

# 查找Python
find_package(Python REQUIRED)

# 设置源文件
set(SOURCES
    代码/define.py
    代码/paras.yaml
    代码/shell.sh
    代码/切分/function_WCH.py
    代码/切分/plot.py
    代码/切分/seg.py
    代码/切分/unzip.py
    代码/模型/define.py
    代码/模型/drawModel.py
    代码/模型/eval&draw.py
    代码/模型/eval&matrix.py
    代码/模型/getData.py
    代码/模型/get_data.py
    代码/模型/model.py
    代码/模型/train.py
)

# 添加可执行文件
add_executable(DoorCAE ${SOURCES})

# 链接Python库
target_link_libraries(DoorCAE Python::Python)
