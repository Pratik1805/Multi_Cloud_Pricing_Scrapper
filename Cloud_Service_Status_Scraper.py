import requests
from bs4 import BeautifulSoup


URL = "https://status.aws.amazon.com/"


def check_service_status():
    response = requests.get(URL)
    soup = BeautifulSoup(response.text, 'html.parser')

    #find AWS Service disruptions
    try:
        issues = soup.find_all("span",class_="bb-status")
    except Exception as e:
        print(f"Error finding issues: {e}")
        return
    
    disruptions = []
    alerts = []
    for issue in issues:
        if "operating normally" not in issue.text :
            disruptions.append(issue.text.strip())
            alerts.append(issue.text.strip())
    print(f"Found {len(disruptions)} disruptions.")
    print(disruptions)

if __name__ == "__main__":
    check_service_status()

