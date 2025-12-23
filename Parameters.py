"""
    存放一些可能会修改的参数
"""
param = {
    "searchInfo": "searchInfo.csv",
    "google": {
        "base_url": "https://play.google.com",
        "template_url": "https://play.google.com/store/apps/details?id={0}&hl={2}&gl={1}",
        "headers": {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:145.0) Gecko/20100101 Firefox/145.0'
        }
    },
    "apple": {
        "base_url": "https://apps.apple.com",
        "template_url": "https://apps.apple.com/{1}/app/id{0}?l={2}",
        "headers": {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:145.0) Gecko/20100101 Firefox/145.0'
        }
    }
}