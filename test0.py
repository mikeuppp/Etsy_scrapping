# pip install requests
import requests

# url = 'https://www.etsy.com/search?q=handmade+mug'
url = 'https://www.etsy.com/listing/1622417465/cinnamon-roll-candle-soy-wax-candle-gift?ls=a&ga_order=most_relevant&ga_search_type=all&ga_view_type=gallery&ga_search_query=handmade+candles&ref=sc_gallery-1-4&pro=1&sts=1&plkey=50290ffa17c3c4851fc2bd0acbd305c9ace43a72%3A1622417465'
apikey = 'acece1ba76eb78ca474cb619331c20f29bd6be3e'
params = {
    'url': url,
    'apikey': apikey,
	'js_render': 'true',
	'premium_proxy': 'true',
}
response = requests.get('https://api.zenrows.com/v1/', params=params)
print(response.text)

# Save the response content to an HTML file
with open("output.html", "w", encoding="utf-8") as file:
    file.write(response.text)