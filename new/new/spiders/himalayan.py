# import scrapy
# from new.items import Himalayan


# class HimalayanSpider(scrapy.Spider):
#     name = "himalayan"
#     allowed_domains = ["thehimalayantimes.com"]
#     start_urls = [
#         "https://thehimalayantimes.com/kathmandu",
#         "https://thehimalayantimes.com/world",
#         "https://thehimalayantimes.com/opinion",
#         "https://thehimalayantimes.com/business",
#         "https://thehimalayantimes.com/sports",
#         "https://thehimalayantimes.com/entertainment",
#         "https://thehimalayantimes.com/lifestyle",
#         "https://thehimalayantimes.com/science-and-tech",
#         "https://thehimalayantimes.com/health",
#         "https://thehimalayantimes.com/morearticles"

#         ]
    
#     custom_settings = {
#         "USER_AGENT": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
#         "AppleWebKit/605.1.15 (KHTML, like Gecko) "
#         "Version/15.0 Safari/605.1.15",
#         "ROBOTSTXT_OBEY": False,
#         "DOWNLOAD_DELAY": 1,
#     }


#     def parse(self, response):
#         category = response.url.rsplit("/", 1)[-1]
#         # Remove pagination part if it exists
#         if "?" in category:
#             category = category.split("?")[0]


import scrapy
from new.items import Himalayan


class HimalayanSpider(scrapy.Spider):
    name = "himalayan"
    allowed_domains = ["thehimalayantimes.com"]
    start_urls = [
        "https://thehimalayantimes.com/kathmandu",
        "https://thehimalayantimes.com/world",
        "https://thehimalayantimes.com/opinion",
        "https://thehimalayantimes.com/business",
        "https://thehimalayantimes.com/sports",
        "https://thehimalayantimes.com/entertainment",
        "https://thehimalayantimes.com/lifestyle",
        "https://thehimalayantimes.com/science-and-tech",
        "https://thehimalayantimes.com/health",
        "https://thehimalayantimes.com/morearticles"
    ]

    custom_settings = {
        "USER_AGENT": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                      "AppleWebKit/605.1.15 (KHTML, like Gecko) "
                      "Version/15.0 Safari/605.1.15",
        "ROBOTSTXT_OBEY": False,
        "DOWNLOAD_DELAY": 1,
    }

    def parse(self, response):
        # Extract category name from URL and remove pagination params if any
        category = response.url.rsplit("/", 1)[-1]
        if "?" in category:
            category = category.split("?")[0]

        # Extract article links (relative & absolute) but skip `morearticles` and pagination
        article_links = [
            response.urljoin(link)
            for link in response.css('a[href*="/"]::attr(href)').getall()
            if "morearticles" not in link and "pgno=" not in link
        ]

        # Follow each article link
        for link in article_links:
            item = Himalayan()
            item["category"] = category
            yield response.follow(link, self.parse_article, meta={"item": item})



    def parse_article(self, response):
        item = response.meta["item"]
        raw_title = response.css("h1::text").get()
        clean_title = raw_title.strip() if raw_title else None

        item.update(
            {
                "title": clean_title,
                "content": " ".join(
                    response.xpath("//div[contains(@class, 'dropcap') and contains(@class, 'column-1')]/p[position() > 1]//text()").getall()
                ),
                "url": response.url,
            }
        )
        yield item



