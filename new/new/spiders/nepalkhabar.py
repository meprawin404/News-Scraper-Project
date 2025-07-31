import scrapy
from new.items import NewItem
from datetime import datetime
import re

class NepalkhabarSpider(scrapy.Spider):
    name = "nepalkhabar"
    allowed_domains = ["en.nepalkhabar.com"]
    start_urls = [
        "https://en.nepalkhabar.com/category/politics/",
        "https://en.nepalkhabar.com/category/society/",
        "https://en.nepalkhabar.com/category/business/",
        "https://en.nepalkhabar.com/category/sports/",
        "https://en.nepalkhabar.com/category/entertainment/",
        "https://en.nepalkhabar.com/category/opinion/",
        "https://en.nepalkhabar.com/category/lifestyle/",
        "https://en.nepalkhabar.com/category/blog/",
    ]

    custom_settings = {
        "USER_AGENT": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/605.1.15 (KHTML, like Gecko) "
        "Version/15.0 Safari/605.1.15",
        "ROBOTSTXT_OBEY": False,
        "DOWNLOAD_DELAY": 1,
    }

    def parse(self, response):
        category = response.url.rstrip("/").rsplit("/", 1)[-1]
        if "?" in category:
            category = category.split("?")[0]

        article_links = response.css('a[href*="/news/detail/"]::attr(href)').getall()

        # Follow each article link
        for link in article_links:
            item = NewItem()
            item["category"] = category
            if link.startswith("/"):
                link = response.urljoin(link)
            yield response.follow(link, self.parse_article, meta={"item": item})

        current_page = response.xpath(
            "//ul[contains(@class,'uk-pagination')]//li[@class='uk-active']/span/text()"
        ).get()

        if current_page:
            current_page = int(current_page)
            next_page = response.xpath(
                f"//ul[contains(@class,'uk-pagination')]/li/a[text()='{current_page + 1}']/@href"
            ).get()
            if next_page:
                yield response.follow(next_page, self.parse)

    def format_date(self, date_string):
        """Convert '15:54PM Jul 29,2025' to '2025-07-29' format using regex"""
        if not date_string:
            return None
        
        try:
            # Clean the string
            date_string = date_string.strip()
            
            # Extract date part using regex (handles various formats)
            date_match = re.search(r'([A-Za-z]{3}\s+\d{1,2},\s*\d{4})', date_string)
            if date_match:
                date_part = date_match.group(1)
                # Normalize spacing around comma
                normalized = date_part.replace(',', ', ').replace('  ', ' ')
                date_obj = datetime.strptime(normalized, "%b %d, %Y")
                return date_obj.strftime("%Y-%m-%d")
                
        except (ValueError, AttributeError) as e:
            self.logger.warning(f"Could not parse date: {date_string} - {e}")
            return None
        
        return None

    def parse_article(self, response):
        item = response.meta["item"]

        # Extract and clean date
        raw_date = response.xpath("//div[contains(@class, 'el-meta')]/time/text()").get()
        clean_date = raw_date.strip() if raw_date else None

        # Format date to YYYY-MM-DD
        formatted_date = self.format_date(clean_date)

        item.update(
            {
                "title": response.css("h1::text").get(),
                "content": " ".join(
                    response.xpath(
                        "//div[contains(@class,'uk-panel') and contains(@class,'uk-text-large')]/p//text()"
                    ).getall()
                ),
                "paragraph_1": " ".join(response.xpath("//div[contains(@class,'uk-dropcap')]/p[1]/text()").getall()),
                "paragraph_2": " ".join(response.xpath("//div[contains(@class,'uk-dropcap')]/p[2]/text()").getall()),
                "paragraph_3": " ".join(response.xpath("//div[contains(@class,'uk-dropcap')]/p[3]/text()").getall()),
                "date": formatted_date,  
                "url": response.url,
            }
        )
        yield item

