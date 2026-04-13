from itemadapter import ItemAdapter
import mysql.connector


class NewmePipeline:

    def __init__(self):
        self.conn = mysql.connector.connect(
            host     = "localhost",
            user     = "root",
            password = "sid",
            database = "newme"
        )
        self.cursor = self.conn.cursor()

    def open_spider(self, spider):
        self.create_table()                  # ← create tables once on spider open

    def create_table(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id          INT AUTO_INCREMENT PRIMARY KEY,
                category    VARCHAR(255),
                subcategory VARCHAR(255),
                url         VARCHAR(555) UNIQUE,
                status      VARCHAR(10)
            )
        """)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id           INT AUTO_INCREMENT PRIMARY KEY,
                category     VARCHAR(255),
                subcategory  VARCHAR(255),
                product_name VARCHAR(255),
                product_id   VARCHAR(255),
                url          VARCHAR(555) UNIQUE
            )
        """)
        self.conn.commit()

    def process_item(self, item, spider):

        if spider.name == "cate":
            self.cursor.execute("""
                INSERT IGNORE INTO categories (category, subcategory, url, status)
                VALUES (%s, %s, %s, %s)
            """, (
                item['category'],
                item['subcategory'],
                item['url'],
                item['status']
            ))
            self.conn.commit()

        elif spider.name == "prod_links":     # ← fixed from "prod" to "prod_links"
            self.cursor.execute("""
                INSERT IGNORE INTO products (category, subcategory, product_name, product_id, url)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                item['category'],
                item['subcategory'],
                item['product_Name'],
                item['product_Id'],
                item['url']
            ))
            self.conn.commit()

        return item

    def fetch_existing_urls(self):
        self.cursor.execute("SELECT category, subcategory, url FROM categories WHERE status='pending'")
        return self.cursor.fetchall()

    def update_status(self, url, new_status):
        self.cursor.execute(
            "UPDATE categories SET status=%s WHERE url=%s",
            (new_status, url)
        )
        self.conn.commit()

    def close_spider(self, spider):
        self.cursor.close()
        self.conn.close()