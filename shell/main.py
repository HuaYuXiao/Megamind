import subprocess

# 列出要依次运行的Python文件
files_to_run = ["define.py", "getData.py"]

# 依次运行这些文件
for file in files_to_run:
    subprocess.run(["python", file])

# 完成后的代码
print("所有文件已运行完毕")
