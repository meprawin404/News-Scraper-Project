import scrapy


class NewItem(scrapy.Item):
    title = scrapy.Field()
    content = scrapy.Field()
    date = scrapy.Field()
    url = scrapy.Field()
    category = scrapy.Field()
    paragraph_1 = scrapy.Field()
    paragraph_2 = scrapy.Field()
    paragraph_3 = scrapy.Field()

class Himalayan(scrapy.Item):
    category= scrapy.Field()
    title= scrapy.Field()
    content= scrapy.Field()
    url= scrapy.Field()
    paragraph_1 = scrapy.Field()
    paragraph_2 = scrapy.Field()
    paragraph_3 = scrapy.Field()
