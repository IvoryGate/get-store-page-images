"""
    爬取目标：
        1. 目标产品 google play 落地页icon及图片
        2. 目标产品 apple store 落地页icon及图片
    操作步骤：
        1. 在searchInfo.csv中逐行依次填入目标产品的id,国家地区代码和对应语言代码
        2. 运行main.py文件
"""

from GetLandPageImage import run

if __name__ == "__main__":
    run()

