import json
from lxml import html
from parsel import Selector
from utils import read_gzip_files, load_xpaths
from db_config import create_table , insert_into_db

# File paths
html_file = r'C:\Users\hemanshu.marwadi\Desktop\Himanshu Marwadi\x-path\LANDS_END\401068.html.gz'
xpaths_file = r'C:\Users\hemanshu.marwadi\Desktop\Himanshu Marwadi\x-path\LANDS_END\xpaths.json'

# Table name
TABLE_NAME = "landsend_products"


def parse_nested_json(obj):
    """
    Recursively parse nested JSON strings inside dict or list.
    Converts stringified JSON into proper Python objects.
    """
    if isinstance(obj, dict):
        new_obj = {}
        for key, value in obj.items():

            # Check if value is a JSON string and convert it
            if isinstance(value, str):
                value_strip = value.strip()
                if (
                    (value_strip.startswith("{") and value_strip.endswith("}")) or  
                    (value_strip.startswith("[") and value_strip.endswith("]"))
                ):
                    try:
                        value = json.loads(value_strip)
                    except:
                        pass

            # Recursively parse nested values
            new_obj[key] = parse_nested_json(value)
        return new_obj

    elif isinstance(obj, list):
        return [parse_nested_json(i) for i in obj]

    else:
        return obj


def parsel_data(html_data, xpaths):
    """
    Extract product data from HTML using XPath + JMESPath
    """
    # Convert HTML string into tree
    tree = html.fromstring(html_data)

    # Extract raw JSON block using XPath
    raw = tree.xpath(xpaths['block'])
    if isinstance(raw, list):
        raw = raw[0] if raw else ""

    # Clean encoded characters
    clean = (
        raw.replace('&q;', '"')
           .replace('&s;', "'")
           .replace('&a;', '&')
           .replace('&g;', '>')
           .replace('&l;', '<')
    )

    # Load JSON data
    json_data = json.loads(clean)

    # Fix nested JSON strings
    json_data = parse_nested_json(json_data)

    # Save cleaned JSON to file (for debugging)
    with open('lands_END.json', 'w', encoding='utf-8') as f:
        json.dump(json_data, f, indent=4, ensure_ascii=False)

    # Convert JSON to Selector for JMESPath queries
    selector = Selector(text=json.dumps(json_data), type="json")

    # Main product dictionary
    product_info = {}

    # Extract product details
    product_info['product_name'] = selector.jmespath('"/le-api/pub/product-lookup/product?productId=401068".productDetail.productCopies[0].description').get()

    product_info['product_ID'] = selector.jmespath('"/le-api/pub/product-lookup/product?productId=401068".productDetail.number').get()

    product_info['product_url'] = selector.jmespath('"G.json./le-api/pub/product-lookup/product?productId=401068?".body.pageMetaOverride.openGraphTags[2].content').get()

    product_info['brand'] = selector.jmespath('"/le-api/pub/product-lookup/product?productId=401068".productDetail.skus[0].licenseeName').get()

    # Initialize variants list
    product_info['variants'] = []
    
    # Extract all variant items
    items = selector.jmespath('"/le-api/pub/product-lookup/product?productId=401068".productDetail.skus')
    
    # Loop through each variant
    for variants in items:
        
        variant = {}

        variant['style_NUM'] = variants.jmespath('styleNumber').get()
        variant['size_code'] = variants.jmespath('sizeCode').get()
        variant['offer_price'] = variants.jmespath('price.currentPrice').get()
        variant['original_price'] = variants.jmespath('price.originalPrice').get()
        variant['size'] = variants.jmespath('size.values[0].label').get()
        variant['long_lable'] = variants.jmespath('size.values[0].longLabel').get()
        variant['attribute_lable'] = variants.jmespath('attributeTypes[0].values[0].label').get()
        variant['fit_lable'] = variants.jmespath('attributeTypes[1].values[0].label').get()
        variant['color_lable'] = variants.jmespath('color.values[0].label').get()
        variant['color_Family'] = variants.jmespath('color.values[0].colorFamily').get()
        variant['IMG'] = [variants.jmespath('color.values[0].imageUrl').get()]

        # Append variant to list
        product_info['variants'].append(variant)
  
    return product_info
    

def main():
    
    raws = read_gzip_files(html_file)
    xpaths = load_xpaths(xpaths_file)
    create_table(TABLE_NAME)
    result = parsel_data(raws, xpaths)
    if result:
        insert_into_db(TABLE_NAME, result)


if __name__ == "__main__":
    main()