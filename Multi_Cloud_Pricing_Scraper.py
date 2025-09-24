import requests
import pandas as pd
import matplotlib.pyplot as plt


# ---------- AWS -------------

AWS_PRICING_URL = "https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/current/index.json"


def fetch_aws_prices():
    print(f"Fetching AWS EC2 prices...")
    try:
        response = requests.get(AWS_PRICING_URL)
    except requests.exceptions.RequestException as e:
        print(f"Error fetching AWS prices: {e}")
        return pd.DataFrame()
    
    data = response.json()
    products = data['products']
    terms = data['terms']['OnDemand']

    aws_prices=[]

    for sku, product in products.items():
        if product.get("productFamily") == "Compute Instance":
            attributes = product["attributes"]
            instance_type = attributes.get("instanceType")
            region = attributes.get("location")
            os = attributes.get("operatingSystem")

            price = None

            if sku in terms:
                for _, v in terms[sku].items():
                    for _,price_dimension in v["priceDimensions"].values():
                        price = float(price_dimension.get("pricePerUnit", {}).get("USD"))
            
            if  price and region  == "US East (N. Virginia)" and os == "Linux":
                aws_prices.append({
                    "provider": "AWS",
                    "instance_type": instance_type,
                    "region": region,
                    "os": os,
                    "price_per_hour": price
                })
    return pd.DataFrame(aws_prices)

# ---------- GCP ----------
# Google provides a public cloud pricing API
# Example: machine types pricing
GCP_PRICING_URL = "https://cloudpricingcalculator.appspot.com/static/data/pricelist.json"


def fetch_gcp_prices():
    print(f"Fetching GCP Compute Engine prices...")

    try:
        response  = requests.get(GCP_PRICING_URL)
        data = response.json()
        gcp_prices=[]

        for instance,price in data.items():
            if instance.startswith("CP-COMPUTEENGINE-VMIMAGE-"):
                
                if isinstance(price,dict) and "us" in price:
                    usd_price = price["us"]
                    gcp_prices.append({
                        "provider": "GCP",
                        "instance_type": instance,
                        "region": "us",
                        "price_per_hour": usd_price
                    })
        return pd.DataFrame(gcp_prices)
    except requests.exceptions.RequestException as e:
        print(f"Error fetching GCP prices: {e}")
        return pd.DataFrame()



# ---------- Azure ----------
# Azure publishes retail prices JSON API
AZURE_PRICING_URL = "https://prices.azure.com/api/retail/prices?$filter=serviceName eq 'Virtual Machines'"

def fetch_azure_prices():
    print(f"Fetching Azure VM prices...")
    response  = requests.get(AZURE_PRICING_URL)
    data = response.json()

    azure_prices = []

    for item in data["Items"]:
        if item['armRegionName'] == 'eastus' and item['productName'].startswith("Virtual Machines"):
            azure_prices.append({
                "provider": "Azure",
                "instance_type": item['skuName'],
                "region": item['armRegionName'],
                "price_per_hour": item['retailPrice']
            })
    
    return pd.DataFrame(azure_prices)

# ---------- Aggregator -------------

def fetch_all_clouds():
    aws_df = fetch_aws_prices()
    gcp_df = fetch_gcp_prices()
    azure_df = fetch_azure_prices()

    all_df = pd.concat([aws_df,gcp_df,azure_df], ignore_index=True)

    all_df.to_csv("multi_cloud_prices.csv", index=False)

    print("saved multi_cloud_prices.csv")

    #plot cheapest 10 instances across clouds

    df_small = all_df.sort_values("price_per_hour").head(10)
    df_small.plot(x="instance_type",y="price_per_hour",kind="bar",color="skyblue")
    plt.ylabel("Price Per Hour (USD)")
    plt.title("top 10 Cheapest Instances(AWS vs GCP vs AZURE)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("multi_cloud_price_chart.png")
    print("saved multi_cloud_price_chart.png")

# ---------- Main Execution ----------

if __name__ == "__main__":
    fetch_all_clouds()
    print("Done.")