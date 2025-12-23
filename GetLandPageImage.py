import os
import requests
import shutil
import pandas as pd
from bs4 import BeautifulSoup
import Parameters

def check_id(package_id: str) -> bool:
    """检查package id确定是google play还是apple store
    Attributes:
        package_id(str): 产品id
    Returns:
        bool: 如果是google则返回true，否则返回false（未来有别的需求再改）
    """
    if not package_id[0].isdigit():
        return True
    return False

def connet_params_to_url(*args) -> str:
    """连接参数，形成url
    Attributes:
        args: 若干构成目标url需要的参数
    Returns:
        str: url，对应国家地区的网页链接
    """
    if check_id(args[0]): # google需要package_id，geo，lang三个参数
        template_url = Parameters.param["google"]["template_url"]
        return template_url.format(args[0],args[1],args[2])
    else: # apple仅需要package_id，geo两个参数
        template_url = Parameters.param["apple"]["template_url"]
        return template_url.format(args[0],args[1],args[2])

def parse_input_csv_to_urls() -> dict:
    """解析searchInfo文件，生成网页url列表
    Returns:
        dict: 分google和apple的网页url字典
    """
    search_info_file = f"{Parameters.param["searchInfo"]}"
    if search_info_file in os.listdir():
        search_urls = {"google":[],"apple":[]} # 这里暂时写死
        search_info_pd = pd.read_csv(search_info_file)
        for _,row in search_info_pd.iterrows():
            if check_id(row["id"]):
                search_urls["google"].append(
                    (connet_params_to_url(row["id"],row["country"],row["language"]),
                     row["id"],row["country"],row["language"])
                    )
            else:
                search_urls["apple"].append(
                    (connet_params_to_url(row["id"],row["country"],row["language"]),
                     row["id"],row["country"],row["language"])
                    )
        return search_urls
    else:
        print(f"{search_info_file}文件不存在！")


def get_google_play_img_url(google_search_url:list,img_url_dict: dict) -> dict:
    """获取目标产品 google play 落地页icon及图片
    Attributes:
        google_search_url(list): google play 落地页 url 列表
        img_url_dict(dict): 全部图片 url 字典
    Returns:
        img_url_dict(dict): 全部图片 url 字典
    """
    google_headers = Parameters.param["google"]["headers"]
    for google_page_url in google_search_url:
        response = requests.get(url=google_page_url[0],headers=google_headers)
        if response.status_code == 200:
            html_content = response.text
            html_parsed_content = BeautifulSoup(html_content, 'lxml')
            icon_img_tag = html_parsed_content.find_all('img',class_="T75of nm4vBd arM4bb")
            icon_url = icon_img_tag[0]["src"]
            land_page_img_tags = html_parsed_content.find_all('img',class_="T75of B5GQxf")
            land_page_img_urls = []
            for land_page_img_tag in land_page_img_tags:
                land_page_img_urls.append(land_page_img_tag['src'])
            temp_dict = {google_page_url[2]:{"icon":icon_url,"images":land_page_img_urls}}
            if google_page_url[1] not in img_url_dict.keys():
                img_url_dict[google_page_url[1]] = temp_dict
            img_url_dict[google_page_url[1]].update(temp_dict)
        else:
            print(f"{google_page_url[0]} request fail, status code:{response.status_code}\n")
    return img_url_dict

def get_apple_store_img_url(apple_search_url:list,img_url_dict: dict) -> dict:
    """获取目标产品 apple store 落地页icon及图片
    Attributes:
        apple_search_url(list): google play 落地页 url 列表
        img_url_dict(dict): 全部图片 url 字典
    Returns:
        img_url_dict(dict): 全部图片 url 字典
    """
    apple_headers = Parameters.param["apple"]["headers"]
    for apple_page_url in apple_search_url:
        response = requests.get(url=apple_page_url[0],headers=apple_headers)
        if response.status_code == 200:
            html_content = response.text
            html_parsed_content = BeautifulSoup(html_content, 'lxml')
            icon_img_tag = html_parsed_content.select('div.app-icon-contianer source')
            icon_url = icon_img_tag[0]["srcset"].split(" ")[0]
            land_page_img_tags = html_parsed_content.select('#product_media_phone_ source')
            land_page_img_urls = []
            for land_page_img_tag in land_page_img_tags:
                land_page_img_urls.append(land_page_img_tag["srcset"].split(" ")[0])
            temp_dict = {apple_page_url[2]:{"icon":icon_url,"images":land_page_img_urls}}
            if apple_page_url[1] not in img_url_dict.keys():
                img_url_dict[apple_page_url[1]] = temp_dict
            img_url_dict[apple_page_url[1]].update(temp_dict)
        else:
            print(f"{apple_page_url[0]} request fail, status code:{response.status_code}\n")
    return img_url_dict

def get_img_urls(search_urls: dict) -> dict:
    """从目标网页获取图片url
    Attributes:
        search_urls(dict): 存放目标网页的url字典
    Returns:
        img_urls_dict(dict): 分包名地区存放图片url的字典
    """
    img_url_dict = {}
    img_url_dict = get_google_play_img_url(search_urls["google"],img_url_dict)
    img_url_dict = get_apple_store_img_url(search_urls["apple"],img_url_dict)
    return img_url_dict

def download_img(img_url_dict: dict) -> None:
    """下载图片
    Attributes:
        img_url_dict(dict): 图片资源路径
    """
    # 获取图片名称
    for package_id,countries in img_url_dict.items():
        if not os.path.exists(f"./tmp/{package_id}"):
            os.makedirs(f"./tmp/{package_id}")
        for country,urls in countries.items():
            if not os.path.exists(f"./tmp/{package_id}/{country}"):
                os.makedirs(f"./tmp/{package_id}/{country}")
            try:
                with open(f"./tmp/{package_id}/{country}/icon.png","wb") as file:
                    file.write(requests.get(urls["icon"]).content)
            except:
                print(f"{urls["icon"]}","下载异常\n")
            for index,url in enumerate(urls["images"]):
                try:
                    with open(f"./tmp/{package_id}/{country}/image_{index}.png","wb") as file:
                        file.write(requests.get(url).content)
                except:
                    print(f"{url}","下载异常\n")
    print("下载完成")

def run() -> None:
    if os.path.exists("./tmp"):
        shutil.rmtree("./tmp")
    download_img(get_img_urls(parse_input_csv_to_urls()))