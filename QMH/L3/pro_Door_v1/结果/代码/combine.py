from define import *


os.chdir(scatter_path)
# 读取7张图片
img_upper = ["Scatter_202209.png", "Scatter_202210.png", "Scatter_202211.png", "Scatter_202212.png"]
img_lower = ["Scatter_202301.png", "Scatter_202302.png", "Scatter_202303.png"]

img_upper = [Image.open(path) for path in img_upper]
img_lower = [Image.open(path) for path in img_lower]

# 获取每张图片的宽度和高度
width, height = img_upper[0].size

# 创建新的大图，上排4张图，下排3张图
new_width = 4 * width
new_height = 2 * height
new_image = Image.new("RGB", (new_width, new_height), (255, 255, 255))

# 将图片放置到新图中
for i, img in enumerate(img_upper):
    # 上排图像
    new_image.paste(img, (i * width, 0))
for i, img in enumerate(img_lower):
    # 下排图像
    new_image.paste(img, (i* width, height))

# 保存整合后的图片
new_image.save("combined_image.jpg")
