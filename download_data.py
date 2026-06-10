import os
import subprocess

def main():
    urls = [
        "https://data.ca.gov/dataset/81b0841f-2802-403e-b48e-2ef4b751f77c/resource/c78b769d-cc02-4050-91ef-79ded665b5a8/download/tablea.csv",
        "https://data.ca.gov/dataset/81b0841f-2802-403e-b48e-2ef4b751f77c/resource/fe505d9b-8c36-42ba-ba30-08bc4f34e022/download/tablea2.csv",
        "https://data.ca.gov/dataset/81b0841f-2802-403e-b48e-2ef4b751f77c/resource/a07dcd90-56bd-4a5e-9ce6-809e1f3fc121/download/tablec.csv",
        "https://data.ca.gov/dataset/81b0841f-2802-403e-b48e-2ef4b751f77c/resource/37724925-2014-4646-ade8-3ba9f3ff9fb8/download/tabled.csv",
        "https://data.ca.gov/dataset/81b0841f-2802-403e-b48e-2ef4b751f77c/resource/ec5124e6-a6ce-435d-82b1-0c963aaf15dd/download/tablee.csv",
        "https://data.ca.gov/dataset/81b0841f-2802-403e-b48e-2ef4b751f77c/resource/d8eb9333-7e85-4007-a96a-1fb06387b2e2/download/tablef.csv",
        "https://data.ca.gov/dataset/81b0841f-2802-403e-b48e-2ef4b751f77c/resource/16e640ab-c7e1-433c-8e4d-aa5a0a1270d1/download/tablef2.csv",
        "https://data.ca.gov/dataset/81b0841f-2802-403e-b48e-2ef4b751f77c/resource/f68020cc-f245-43e1-a8ec-d7d2d6e42eae/download/tableg.csv",
        "https://data.ca.gov/dataset/81b0841f-2802-403e-b48e-2ef4b751f77c/resource/8e0e9d86-9a8a-4b3c-8089-8262404d9401/download/tableh.csv",
        "https://data.ca.gov/dataset/81b0841f-2802-403e-b48e-2ef4b751f77c/resource/575fe458-9e90-4a15-bca6-91e2bbcc463a/download/tablei.csv",
        "https://data.ca.gov/dataset/81b0841f-2802-403e-b48e-2ef4b751f77c/resource/c1407d6d-adc5-4f32-9cc9-1f022c4e2deb/download/tablek.csv",
        "https://data.ca.gov/dataset/81b0841f-2802-403e-b48e-2ef4b751f77c/resource/d3cda976-bffc-403d-a693-7eb1873e951a/download/tablel.csv"
    ]

    data_dir = "data"
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)

    for url in urls:
        filename = url.split("/")[-1]
        filepath = os.path.join(data_dir, filename)

        print(f"Downloading {filename} using curl...")
        try:
            # Using curl often bypasses WAFs that block Python's standard libraries
            subprocess.run([
                "curl", "-L", "-s",
                "-A", "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "-H", "Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "-H", "Accept-Language: en-US,en;q=0.9",
                "-H", "Referer: https://data.ca.gov/dataset/housing-element-annual-progress-report-apr-data-by-jurisdiction-and-year",
                "-o", filepath, url
            ], check=True)
            print(f"Successfully downloaded to {filepath}")
        except subprocess.CalledProcessError as e:
            print(f"Failed to download {filename}: {e}")

if __name__ == "__main__":
    main()

