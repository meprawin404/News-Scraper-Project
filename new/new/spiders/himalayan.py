import re
from datetime import datetime

import scrapy
from new.items import NewItem


class HimalayanSpider(scrapy.Spider):
    name = "himalayan"
    allowed_domains = ["thehimalayantimes.com"]
    start_urls = [
        "https://thehimalayantimes.com/morearticles/Kathmandu",
        "https://thehimalayantimes.com/morearticles/World",
        "https://thehimalayantimes.com/morearticles/Opinion",
        "https://thehimalayantimes.com/morearticles/Business",
        "https://thehimalayantimes.com/morearticles/Sports",
        "https://thehimalayantimes.com/morearticles/Entertainment",
        "https://thehimalayantimes.com/morearticles/Lifestyle",
        "https://thehimalayantimes.com/morearticles/Science-and-Tech",
        "https://thehimalayantimes.com/morearticles/Health",
    ]

    custom_settings = {
        "USER_AGENT": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/605.1.15 (KHTML, like Gecko) "
        "Version/15.0 Safari/605.1.15",
        "ROBOTSTXT_OBEY": False,
        "DOWNLOAD_DELAY": 1,
    }

    def parse(self, response):
        """Parse category pages and extract article links"""
        # Extract category name from URL
        category = response.url.split("/")[-1].split("?")[0]
        self.logger.info(f"Processing category: {category}")
        self.logger.info(f"Current URL: {response.url}")

        # Extract all article links on the current page
        article_links = response.css("article a::attr(href)").getall()
        self.logger.info(f"Found {len(article_links)} article links on this page")

        # Process each article link
        for link in article_links:
            if link:
                item = NewItem()
                item["category"] = category
                full_link = response.urljoin(link)
                yield response.follow(
                    full_link, self.parse_article, meta={"item": item}
                )

        # Method 1: Using the rel="next" attribute (most reliable)
        next_page = response.xpath("//a[@rel='next']/@href").get()

        # Method 2: Fallback - look for » symbol in pagination
        if not next_page:
            next_page = response.xpath(
                "//nav[@class='pagination layout_paginator']//a[contains(text(), '»')]/@href"
            ).get()

        # Method 3: Another fallback - look for "Next" link
        if not next_page:
            next_page = response.xpath(
                "//li[@class='pager-nav']//a[contains(@aria-label, 'Next')]/@href"
            ).get()

        if next_page:
            self.logger.info(f"Following next page: {next_page}")
            yield response.follow(next_page, self.parse)
        else:
            self.logger.info("No next page found - pagination ended for this category")

    def format_date(self, date_string):
        """Convert date from 'Aug 01, 2025' format to 'YYYY-MM-DD' format - same as ratopati.py"""
        if not date_string:
            return None

        try:
            # Extract just the date part using regex (remove time and "Published:")
            date_match = re.search(r"([A-Za-z]{3}\s+\d{2},\s+\d{4})", date_string)
            if date_match:
                clean_date = date_match.group(1)  # "Aug 01, 2025"

                # Convert to datetime object
                date_obj = datetime.strptime(clean_date, "%b %d, %Y")

                # Return in YYYY-MM-DD format
                return date_obj.strftime("%Y-%m-%d")

        except Exception as e:
            self.logger.warning(f"Could not parse date: {date_string} - {e}")
            return None

    def parse_article(self, response):
        """Parse individual article pages"""
        item = response.meta["item"]

        # Extract and clean the title
        raw_title = response.css("h1::text").get()
        clean_title = raw_title.strip() if raw_title else None

        # Extract date - SIMPLE XPATH (like ratopati.py)
        raw_date = response.xpath("//div[@class='article_date']/text()").get()
        clean_date = raw_date.strip() if raw_date else None

        # Format date to YYYY-MM-DD (same as ratopati.py)
        formatted_date = self.format_date(clean_date)

        # Extract content - skip the first <p> inside the article content block
        content_paragraphs = response.xpath(
            "//div[contains(@class, 'dropcap') and contains(@class, 'column-1')]/p[position() > 1]//text()"
        ).getall()
        clean_content = " ".join([p.strip() for p in content_paragraphs if p.strip()])

        # Extract individual paragraphs
        paragraph_1 = " ".join(
            response.xpath(
                "//div[contains(@class, 'dropcap')]//p[strong]/following::p[1]//text()"
            ).getall()
        ).strip()

        paragraph_2 = " ".join(
            response.xpath(
                "//div[contains(@class, 'dropcap')]//p[strong]/following::p[2]//text()"
            ).getall()
        ).strip()

        paragraph_3 = " ".join(
            response.xpath(
                "//div[contains(@class, 'dropcap')]//p[strong]/following::p[3]//text()"
            ).getall()
        ).strip()

        # Update item with extracted data
        item.update(
            {
                "title": clean_title,
                "content": clean_content if clean_content else None,
                "date": formatted_date,
                "paragraph_1": paragraph_1 if paragraph_1 else None,
                "paragraph_2": paragraph_2 if paragraph_2 else None,
                "paragraph_3": paragraph_3 if paragraph_3 else None,
                "url": response.url,
            }
        )

        yield item
