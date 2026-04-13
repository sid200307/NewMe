import scrapy
class CategoriesSpider(scrapy.Spider):
    name="cate"
    start_urls=["https://newme.asia/womens-collection"]
    def parse(self, response):
    
        # Save HTML (debugging purpose)
        with open("categories.html", "w", encoding="utf-8") as f:
            f.write(response.text)

        #  Loop over each category section
        sections = response.xpath('//div[contains(@class,"px-[16px] py-[20px]")]')

        for sec in sections:
            
            #  Category name (Office Fits, Athleisure)
            category = sec.xpath('.//div[contains(@class,"uppercase")]/text()').get()

            #  Subcategories
            items = sec.xpath('.//a')

            for item in items:
                subcategory = item.xpath('.//div/text()').get()
                link = item.xpath('./@href').get()

                # skip "See All" if needed
                if not subcategory:
                    continue

                yield {
                    "category": category.strip() if category else None,
                    "subcategory": subcategory.strip(),
                    "url": response.urljoin(link),
                    "status": "pending"
                }