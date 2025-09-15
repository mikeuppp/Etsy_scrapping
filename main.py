import requests
import time
import pandas as pd
from bs4 import BeautifulSoup

# Your API key
# apikey = 'acece1ba76eb78ca474cb619331c20f29bd6be3e'
apikey = '9da7a030f17ff0a80f795e1cb2d77d92858cfded'


# Function to create reference ID
def create_ref(prefix, index):
    return f"{prefix}{str(index).zfill(5)}"

# Function to scrape the search page
def scrape_search_page(search_keyword, base_url="https://www.etsy.com/search?q="):

    page = 1
    max_pages = 3
    
    SearchPage_ref = []
    Keywords = []
    Links = []
    product_links = []
    titles = []
    prices = []
    ratings = []
    reviews_number = []
    PageNum = []

    while True:
        print(f"Scraping page {page}...")   

        # search_page_url = f"{base_url}{search_keyword}"
        search_page_url = f"{base_url}{search_keyword}&ref=pagination&page={page}"
        params = {'url': search_page_url, 'apikey': apikey, 'js_render': 'true', 'premium_proxy': 'true', 'wait': '3000'}
        response = requests.get('https://api.zenrows.com/v1/', params=params)
        print(response.status_code)  
        if response.status_code != 200:
            print(f"Failed to load page {page}. Status code: {response.status_code}")
            break
        # Save the response content to an HTML file
        with open(f"search_page_{page}.html", "w", encoding="utf-8") as file:
            file.write(response.text)  
        soup = BeautifulSoup(response.text, 'html.parser')

        ## Extract the product listings on the search page        
        items = soup.find_all("li", {"class": "wt-list-unstyled"})
        
        for item in items:
            link = item.find("a", {"class": "listing-link"})
            if link:

                # # search page reference
                # if page < 10:
                #     SearchPage_ref.append(f"Searchpage0000{page}")
                # else:
                #     SearchPage_ref.append(f"Searchpage000{page}")                

                # keyword
                Keywords.append(search_keyword)

                # link
                Links.append(search_page_url)

                # title
                title = item.find("h3")
                if title:
                    text = title.get_text()
                    cleaned = ' '.join(text.strip().split())
                    titles.append(cleaned)
                else:
                    titles.append("No Title")

                # rating
                rating = item.find("span", {"class": "wt-text-title-small"})
                if rating:
                    text = rating.get_text()
                    cleaned = ' '.join(text.strip().split())
                    ratings.append(cleaned)
                else:
                    ratings.append("No Rating")

                # reviews number
                review = item.find("p", {"class": "wt-text-body-smaller wt-text-black"})
                if review:
                    text = review.get_text()
                    cleaned = text.replace('(', '').replace(')', '')
                    reviews_number.append(cleaned)
                else:
                    reviews_number.append("No Reviews")

                # price
                price = item.find("span", {"class": "currency-value"})
                prices.append(price.get_text() if price else "No Price")

                # page number
                PageNum.append(page)

                # link to the listing
                product_links.append(link['href'])

        if page >= max_pages:
            print("Max page limit reached.")
            break

        page += 1
        time.sleep(1.5)            

    # Create the Search Page Table
    search_data = {
        "Searchpage_ref": [create_ref("Searchpage", i) for i in range(1, len(product_links) + 1)],
        "Keyword": [search_keyword] * len(product_links),
        "Link": Links,
        "Title": titles,
        "Rating": ratings,
        "Reviews_number": reviews_number,
        "Price": prices,
        "Page_number": PageNum,
        "Link_to_the_listing": product_links
    }
    
    search_df = pd.DataFrame(search_data)
    return search_df

# Function to scrape the listing page
def scrape_listing_page(listing_url, listing_num):  
    params = {'url': listing_url, 'apikey': apikey, 'js_render': 'true', 'premium_proxy': 'true', 'wait': '3000'}
    response = requests.get('https://api.zenrows.com/v1/', params=params)
    print(response.status_code)  
    if response.status_code != 200:
        print(f"Failed to load listing page. Status code: {response.status_code}")

    # # Save the response content to an HTML file
    # with open(f"listing.html", "w", encoding="utf-8") as file:
    #     file.write(response.text)  
    soup = BeautifulSoup(response.text, 'html.parser')      
    
    ## Extract listing details
    # title
    title = soup.title.string.strip()

    # price
    price = soup.find("p", {"class": "wt-text-title-larger wt-mr-xs-1 wt-text-slime"})
    if price:
        text1 = price.get_text()
        price = text1.strip().split('$')[-1]
    else:
        price = "No Price"

    # Listed_on
    date = soup.find("div", {"class": "wt-pr-xs-2 wt-text-caption"})
    if date:
        text1 = date.get_text()
        date = ' '.join(text1.strip().split())
    else:
        date = "No Date"

    # seller_name
    name1 = soup.find("a", {"class": "wt-text-link-no-underline wt-text-black"})
    if name1:
        text1 = name1.get_text()
        SellerName = ' '.join(text1.strip().split())
    else:
        SellerName = "No Seller"

    # link to the seller page
    if name1:
        link_to_seller = name1['href']
    else:
        link_to_seller = "No Seller Page"

    # rating
    cart_div = soup.find("div", {"id": "listing-page-cart"})
    if cart_div:
        rating_input = cart_div.find("input", {"name": "rating"})
        if rating_input:
            rating_value = rating_input.get("value")
        else:
            rating_value = "No Rating"
    else:
        rating_value = "No Rating"

    # reviews number to this item
    review1 = soup.find("span", {"class": "wt-badge wt-badge--statusInformational wt-ml-xs-2"})
    if review1:
        text1 = review1.get_text()
        review1 = ' '.join(text1.strip().split())
    else:
        review1 = "No Reviews"

    # reviews number to other items
    review2 = soup.find("span", {"class": "wt-badge wt-badge--statusInformational wt-ml-xs-2 wt-nowrap"})
    if review2:
        text2 = review2.get_text()
        review2 = ' '.join(text2.strip().split())
    else:
        review2 = "No Reviews"
   
    return {
        "Listingpage_ref": [create_ref("Listingpage", listing_num)],
        "Link_to_the_listing": listing_url,
        "Title": title if title else "No Title",
        "Price": price,
        "Listed_on": date,
        "Seller_name": SellerName,
        "Link_to_the_seller_page": link_to_seller,
        "Rating": rating_value,
        "Reviews_number_to_this_item": review1,
        "Reviews_number_to_other_items": review2   # Placeholder for now
    }

# Function to scrape seller profile
def scrape_seller_profile(seller_url, seller_num):
    params = {'url': seller_url, 'apikey': apikey, 'js_render': 'true', 'premium_proxy': 'true', 'wait': '3000'}
    response = requests.get('https://api.zenrows.com/v1/', params=params)
    print(response.status_code)  
    if response.status_code != 200:
        print(f"Failed to load seller page. Status code: {response.status_code}")

    # # Save the response content to an HTML file
    # with open(f"Seller.html", "w", encoding="utf-8") as file:
    #     file.write(response.text)  
    soup = BeautifulSoup(response.text, 'html.parser')  
    
    ## Extract seller details
    # seller name
    selName = soup.find("h1", {"class": "wt-text-heading wt-text-truncate"})
    if selName:
        text2 = selName.get_text()
        selName = ' '.join(text2.strip().split())
    else:
        selName = "No seller name"

    # location
    loc = soup.find("span", {"class": "shop-location wt-text-caption wt-text-gray wt-line-height-tight wt-text-truncate"})
    if loc:
        text2 = loc.get_text()
        loc = ' '.join(text2.strip().split())
    else:
        loc = "No location"

    # status on etsy
    status_Etsy = soup.find("p", {"class": "wt-text-caption-title wt-ml-xs-1"})
    if status_Etsy:
        text2 = status_Etsy.get_text()
        status_Etsy = ' '.join(text2.strip().split())
    else:
        status_Etsy = "No status"

    # number of sales
    cart_span = soup.find("span", {"class": "wt-text-caption wt-no-wrap"})
    if cart_span:
        sales = cart_span.find("a", {"rel": "nofollow"})
        if sales:
            text2 = sales.get_text()
            salesNum = ' '.join(text2.strip().split())
        else:
            salesNum = "No sales"
    else:
        salesNum = "No sales"

    # On esty since
    date = soup.find("div", {"class": "wt-display-flex-xs wt-mb-xs-4 wt-mb-md-8"})

    # seller rating
    cart_div = soup.find("div", {"id": "popover-content-ratings-badge-shop-home"})
    if cart_div:
        rating = cart_div.find("p", {"class": "wt-text-caption"})
        if rating:
            text2 = rating.get_text()
            rating = ' '.join(text2.strip().split())
        else:
            rating = "No rating"
    else:
        rating = "No rating"

    # seller reviews number
    SelReview = soup.find("div", {"class": "wt-display-inline-block wt-vertical-align-middle"})
    if SelReview:
        text2 = SelReview.get_text()
        SelRev = text2.strip().strip('()')
    else:
        SelRev = "No reviews"

    return {
        "Seller_ref": create_ref("Seller", seller_num),
        "Link_to_the_seller_page": seller_url,
        "Seller_name": selName,
        "Location": loc,
        "Status_on_etsy": status_Etsy,
        "Number_of_sales": salesNum,
        "On_etsy_since": date,
        "Seller_rating": rating,
        "Seller_Reviews_number": SelRev
    }

# Function to scrape reviews
def scrape_reviews(listing_url, review_num):
    params = {'url': listing_url, 'apikey': apikey, 'js_render': 'true', 'premium_proxy': 'true', 'wait': '3000'}
    response = requests.get('https://api.zenrows.com/v1/', params=params)
    print(response.status_code)  
    if response.status_code != 200:
        print(f"Failed to load listing page. Status code: {response.status_code}")

    # # Save the response content to an HTML file
    # with open(f"listing.html", "w", encoding="utf-8") as file:
    #     file.write(response.text)  
    soup = BeautifulSoup(response.text, 'html.parser')  
    
    reviews_data = []
    
    reviews = soup.find_all("div", {"class": "review"})
    for i, review in enumerate(reviews):
        reviewer_name = review.find("span", {"class": "reviewer-name"})
        review_date = review.find("span", {"class": "review-date"})
        review_rating = review.find("span", {"class": "star-rating"})
        review_text = review.find("p", {"class": "review-text"})
        
        reviews_data.append({
            "Review_ref": create_ref("Review", review_num),
            "Link_to_the_listing": listing_url,
            "Review_page_number": 1,  # Assuming single page for now
            "Reviewer_name": reviewer_name.get_text() if reviewer_name else "No Name",
            "Review_date": review_date.get_text() if review_date else "No Date",
            "Review_rating": review_rating['aria-label'] if review_rating else "No Rating",
            "Review_text": review_text.get_text() if review_text else "No Text",
            "Recommand_this_item?": "N/A",  # Placeholder for now
            "Item_quality_rating": "N/A",  # Placeholder for now
            "Delivery_rating": "N/A",  # Placeholder for now
            "Customer_service_rating": "N/A"  # Placeholder for now
        })
    
    return reviews_data

# Main driver function
def main(search_keyword):
    search_df = scrape_search_page(search_keyword)
    
    listing_data = []
    # listing_url = 'https://www.etsy.com/listing/1451119718/knot-candle-knit-candlemedium-interwoven?click_key=8acbdcdfacdd6e378ec6546de05e3a03a2e99177%3A1451119718&click_sum=7e9bb275&ls=a&ga_order=most_relevant&ga_search_type=all&ga_view_type=gallery&ga_search_query=handmade+candles&ref=search_grid-261411-1-1&pro=1&pop=1&sei=1'
    # listing_data.append(scrape_listing_page(listing_url))
    k = 1
    for index, row in search_df.iterrows():
        listing_url = row["Link_to_the_listing"]
        listing_data.append(scrape_listing_page(listing_url, k))

        if k >= 20:            
            break

        k += 1
        time.sleep(1.5)     
        
    seller_data = []
    kk = 1
    for index, row in enumerate(listing_data):
        seller_url = row["Link_to_the_seller_page"]
        seller_data.append(scrape_seller_profile(seller_url, kk))

        if kk >= 20:
            break

        kk += 1
        time.sleep(1.5)
    
    reviews_data = []
    j = 1
    for index, row in enumerate(listing_data):
        reviews_data.extend(scrape_reviews(row["Link_to_the_listing"], j))

        if j >=20:
            break

        j += 1
        time.sleep(1.5)
    
    # Convert all data into DataFrames and save them as CSVs
    # search_df.to_csv('search_page.csv', index=False)
    listing_df = pd.DataFrame(listing_data)
    listing_df.to_csv('listing_page.csv', index=False)
    # seller_df = pd.DataFrame(seller_data)
    # seller_df.to_csv('seller_page.csv', index=False)
    # reviews_df = pd.DataFrame(reviews_data)
    # reviews_df.to_csv('reviews_page.csv', index=False)

if __name__ == "__main__":
    main("handmade candles")  # Example search keyword
