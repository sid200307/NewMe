import scrapy
import json

 
class ProductsSpider(scrapy.Spider):
    name = "prod_links"

    def start_requests(self):
        from ..pipelines import NewmePipeline
        self.pipeline = NewmePipeline()        # ← single instance reused across all requests

        for category, subcategory, url in self.pipeline.fetch_existing_urls():
            yield scrapy.Request(
                url      = url,
                callback = self.parse,
                meta     = {
                    'category'   : category,
                    'subcategory': subcategory,
                    'source_url' : url
                }
            )
            

    def parse(self, response):

        category    = response.meta['category']
        subcategory = response.meta['subcategory']
        source_url  = response.meta['source_url']

        # ---------------- Get Total Pages ----------------
        data = response.xpath('//script[@id="__NEXT_DATA__"]/text()').get()

        if not data:
            print(f"No __NEXT_DATA__ found for {source_url}")
            return

        json_data   = json.loads(data)
        total_pages = json_data['props']['pageProps']['productsData']['data']['total_pages']

        print(f"Category: {category} | Subcategory: {subcategory} | Total Pages: {total_pages}")

        # ---------------- Paginate Through All Pages ----------------
        for page in range(1, total_pages + 1):

            payload = {
                'page'                   : page,
                'sort_by'                : 'menu_order',
                'subcategory'            : [subcategory] if subcategory else [],
                'category'               : [category],
                'concept'                : 'workwear',
                'tag'                    : [],
                'source_page_type'       : 'category',
                'is_hidden_quick_filters': [{'category': [category]}],
                'url'                    : category,
            }

            yield scrapy.Request(
                url         = "https://prodapi.newme.asia/web/women",
                method      = "POST",
                headers     = {
                    'accept'      : '*/*',
                    'content-type': 'application/json',
                    'origin'      : 'https://newme.asia',
                    'referer'     : 'https://newme.asia/',
                    'user-agent'  : 'Mozilla/5.0'
                },
                body        = json.dumps(payload),
                callback    = self.parse_products,
                dont_filter = True,                  # ← prevent POST deduplication
                meta        = {
                    'category'   : category,
                    'subcategory': subcategory,
                    'page'       : page,
                    'total_pages': total_pages,
                    'source_url' : source_url         # ← carry original URL for status update
                }
            )

    def parse_products(self, response):

        category    = response.meta['category']
        subcategory = response.meta['subcategory']
        page        = response.meta['page']
        total_pages = response.meta['total_pages']
        source_url  = response.meta['source_url']

        if response.status != 200:
            print(f"Page {page} failed | Status: {response.status}")
            return
        if response.status == 400:
            print(f"400 Bad Request — Body: {response.text}")   # ← see exact error
            
        api_data = response.json()
        products = api_data.get("data", {}).get("products", [])

        print(f"Page {page}/{total_pages} | Products: {len(products)}")

        for product in products:
            slug = product.get("slug")

            if not slug:
                continue

            yield {
                "category"    : category,
                "subcategory" : subcategory,
                "product_Name": product.get("name"),
                "product_Id"  : product.get("product_id"),
                "url"         : f"https://newme.asia/product/{slug}"
            }

        # ← update status only after last page is done
        if page == total_pages:
            self.pipeline.update_status(source_url, "done")
            print(f"Status updated to 'done' for {source_url}")