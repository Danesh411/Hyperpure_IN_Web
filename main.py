import datetime
import os
import json
import pymongo
import time
import hashlib
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from curl_cffi import requests
from parsel import Selector
import pandas as pd



#TODO:: Mongo Connection string
MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "hyperpure_feasibility"
COLLECTION_INPUT = "input_sample"

headers = {
        'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'accept-language': 'en-US,en;q=0.9',
        'cache-control': 'max-age=0',
        'priority': 'u=0, i',
        'sec-ch-ua': '"Google Chrome";v="137", "Chromium";v="137", "Not/A)Brand";v="24"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'document',
        'sec-fetch-mode': 'navigate',
        'sec-fetch-site': 'same-origin',
        'sec-fetch-user': '?1',
        'upgrade-insecure-requests': '1',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36',
        # 'cookie': '_gcl_au=1.1.1671224031.1750316204; _ga=GA1.1.1340587123.1750316205; _fbp=fb.1.1750316204746.828930181427180831; WZRK_G=6c64ccfb991e4835aa0ae65a62cec3a8; utm_source=direct; _hjSessionUser_3208616=eyJpZCI6ImU5ZTZmYzk4LTUyODItNTI0MC1iYWRiLTQwODg1MWM2MDA4YSIsImNyZWF0ZWQiOjE3NTAzMzc0NTg1NjAsImV4aXN0aW5nIjp0cnVlfQ==; _hjSessionUser_549242=eyJpZCI6ImVlZmQ4ZDVjLTUwZmQtNTQ1MC1hNTJkLTkzNDNkNDMyZGU4NSIsImNyZWF0ZWQiOjE3NTAzMTYyMDQ4MDUsImV4aXN0aW5nIjp0cnVlfQ==; _hjSession_549242=eyJpZCI6IjgwMjBjMjQzLTk4ZmUtNDNlZi1iZGI2LTAxNmRiMWY2ODE5YyIsImMiOjE3NTAzOTk0OTk4MTYsInMiOjAsInIiOjAsInNiIjowLCJzciI6MCwic2UiOjAsImZzIjowLCJzcCI6MH0=; _clck=j20pzk%7C2%7Cfwx%7C0%7C1996; _hjSession_3208616=eyJpZCI6ImFiZWY3MDlmLTkxZDktNGFmNi1iNWIzLTEwNWQwYTg3NzE5MCIsImMiOjE3NTAzOTk1MDY3MTIsInMiOjAsInIiOjAsInNiIjowLCJzciI6MCwic2UiOjAsImZzIjowLCJzcCI6MX0=; properties_visited=[4588,3654,4556,4019,4004]; property_help_opened_exceed_properties=true; _uetsid=9036b2004cda11f0a27e7588b164996b; _uetvid=9036f0b04cda11f0bd82b32d6dd74330; WZRK_S_8W8-K8Z-6Z7Z=%7B%22p%22%3A5%2C%22s%22%3A1750399499%2C%22t%22%3A1750399784%7D; _clsk=2biz7l%7C1750399785325%7C8%7C1%7Cl.clarity.ms%2Fcollect; _ga_YBQMWK5LM2=GS2.1.s1750399194$o4$g1$t1750399786$j60$l0$h0; _ga_74Q62X2QZN=GS2.1.s1750399194$o5$g1$t1750399786$j58$l0$h61812603',
    }

results_list = []

def process_task(fetch_Product_URL):

    response = requests.get(url=fetch_Product_URL,  headers=headers, impersonate="chrome120")
    if "__NEXT_DATA__" in response.text and response.status_code == 200:
        # TODO::Contain json
        try:
            my_common_selector = Selector(response.text)
            contains_json = my_common_selector.xpath('//script[contains(@id,"__NEXT_DATA__")]//text()').get()
            full_json_contain = json.loads(contains_json)
            json_contain = full_json_contain.get("props").get("pageProps").get("initialState").get("catalog").get("productDetailMeta")
        except Exception as e:
            print(e)

        item = {}

        #TODO:: Link
        try:
            item['Link'] = fetch_Product_URL
        except:...

        # TODO:: prouct_id
        try:
            prouct_id = json_contain.get("Product").get("Id")
            item['prouct_id'] = prouct_id
        except:...

        # TODO:: product_brand
        try:
            product_brand = json_contain.get("Product").get("Brand")
            item['product_brand'] = product_brand
        except:
            ...

        # TODO:: product_name
        try:
            product_name = json_contain.get("Product").get("Name")
            item['product_name'] = product_name
        except:
            ...

        # TODO:: breadcrumb
        try:
            breadcrumb = json_contain.get("Product").get("Scoring").get("CategoryNames")
            item['breadcrumb'] = breadcrumb
        except:
            ...

        # TODO:: unit
        try:
            unit = json_contain.get("Product").get("Quantity").get("DisplayValue")
            item['unit'] = unit
        except:...

        # TODO:: image
        try:
            image = json_contain.get("Product").get("ProductImages")
            item['image'] = image
        except:...

        # TODO:: price
        try:
            price = json_contain.get("Product").get("Price").get("Price")
            item['price'] = price
        except:
            ...

        #TODO:: Additional Content
        try:
            additionl_content = json_contain.get("Product").get("Description")
        except:...

        #TODO:: description
        try:
            description = ''
            description_checks = additionl_content.split("<p>")
            for description_check in description_checks:
                if description_check:
                    description = description_check
                    break
            item["description"] = (description.replace("</p>","")).strip()
        except:...

        #TODO:: other_data
        try:
            other_data_list = []
            other_data_contents = additionl_content.split("<p>")
            for other_data_content in other_data_contents:
                if "<strong>" in other_data_content:
                    other_dic = {}
                    pattern = r"<\s*strong\s*>\s*(.*?)\s*<\s*/\s*strong\s*>\s*<\/p>\s*<ul>\s*<li>(.*?)<\/li>\s*<\/ul>"
                    pattern2 = r"<\s*strong\s*>\s*(.*?)\s*<\s*/\s*strong\s*>\s*<br\s*/?>\s*(.*?)(?=(<\s*strong\s*>|$))"
                    pattern3 = r"<\s*strong\s*>\s*(.*?)\s*<\s*/\s*strong\s*>\s*</p>\s*<ul>\s*(.*?)\s*</ul>"

                    match = re.search(pattern, other_data_content, re.DOTALL)
                    match2 = re.search(pattern2, other_data_content, re.DOTALL)
                    match3 = re.search(pattern3, other_data_content, re.DOTALL)

                    try:
                        if match:
                            key = match.group(1)
                            value = match.group(2)
                            other_dic[key.replace(":","")] = (value.replace("</li><li>",",")).strip()
                            other_data_list.append(other_dic)
                        elif match2:
                            key = match2.group(1)
                            value = match2.group(2)
                            other_dic[key.replace(":", "")] = (value.replace("</li><li>",",")).strip()
                            other_data_list.append(other_dic)
                        else:
                            key = match3.group(1)
                            value = match3.group(2)
                            other_dic[key.replace(":","")] = (value.replace("</li><li>",",")).strip()
                            other_data_list.append(other_dic)
                    except:pass
            item["other_data"] = other_data_list if other_data_list else ""
        except:...

        results_list.append(item)
        print("Done")

def main():
    MAX_THREADS = 30
    client = pymongo.MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection_ip = db[COLLECTION_INPUT]
    pending_tasks = list(collection_ip.find({"status": "pending"}))

    if not pending_tasks:
        print("No pending tasks found.")
        return

    with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
        futures = []
        for task in pending_tasks:
            url = task.get("url", "")
            future = executor.submit(process_task, url)
            futures.append(future)

        for future in as_completed(futures):
            try:
                future.result()
            except Exception as e:
                print(f"Error processing task: {e}")

    print("All tasks completed.")

if __name__ == '__main__':
    main()

# print(results_list)
df = pd.DataFrame(results_list)

# Export to Excel
output_path = "hyperpure_sampledata.xlsx"
df.to_excel(output_path, index=False)

print(f"Excel file saved to {output_path}")