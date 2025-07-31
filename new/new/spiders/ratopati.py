import re
from datetime import datetime

import scrapy
from new.items import NewItem


class RatopatiSpider(scrapy.Spider):
    name = "ratopati"
    allowed_domains = ["english.ratopati.com"]
    start_urls = [
        "https://english.ratopati.com/category/politics",
        "https://english.ratopati.com/category/society",
        "https://english.ratopati.com/category/health",
        "https://english.ratopati.com/category/business",
        "https://english.ratopati.com/category/sports",
        "https://english.ratopati.com/category/international",
        "https://english.ratopati.com/category/diplomacy",
        "https://english.ratopati.com/category/science-and-technology",
    ]

    def parse(self, response):
        # Extract category name from URL and clean it (remove ?page=X)
        category = response.url.rsplit("/", 1)[-1]
        # Remove pagination part if it exists
        if "?" in category:
            category = category.split("?")[0]

        # Extract article links from the category page
        article_links = response.css('a[href*="/story/"]::attr(href)').getall()

        # Follow each article link
        for link in article_links:
            item = NewItem()
            item["category"] = category
            if link.startswith("/"):
                link = response.urljoin(link)
            yield response.follow(link, self.parse_article, meta={"item": item})

        # Follow pagination links if they exist
        next_page = response.xpath(
            "//nav/ul[@class='pagination']/li[2]/a/@href"
        ).getall()
        if next_page:
            # print(f"next_page={next_page}")
            yield response.follow(next_page[0], self.parse)

    def format_date(self, date_string):
        """Convert date from 'July 30, 2025' to '2025-07-30' format"""
        if not date_string:
            return None

        try:
            # Parse the date string
            date_obj = datetime.strptime(date_string.strip(), "%B %d, %Y")
            # Convert to YYYY-MM-DD format
            return date_obj.strftime("%Y-%m-%d")
        except ValueError:
            # If parsing fails, return original string
            self.logger.warning(f"Could not parse date: {date_string}")
            return date_string

    def parse_article(self, response):
        item = response.meta["item"]

        # Extract and clean date
        raw_date = response.xpath("//div[@class='author-img flex']/div/text()[2]").get()
        clean_date = raw_date.strip() if raw_date else None

        # Format date to YYYY-MM-DD
        formatted_date = self.format_date(clean_date)

        # Extract article data
        item.update(
            {
                "title": response.css("h1::text").get(),
                "content": " ".join(
                    response.xpath("//div[@class='content-area']/p//text()").getall()
                ),
                "date": formatted_date,  # Now in YYYY-MM-DD format
                "paragraph_1": " ".join(
                    response.xpath("//div[@class='content-area']/p[1]//text()").getall()
                ),
                "paragraph_2": " ".join(
                    response.xpath("//div[@class='content-area']/p[2]//text()").getall()
                ),
                "paragraph_3": " ".join(
                    response.xpath("//div[@class='content-area']/p[3]//text()").getall()
                ),
                "url": response.url,
            }
        )
        yield item

