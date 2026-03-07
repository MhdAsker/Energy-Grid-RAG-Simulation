import os
import requests

def download_file(url, filename):
    try:
        print(f"Downloading {url} to {filename}...")
        r = requests.get(url, stream=True, timeout=10)
        r.raise_for_status()
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, 'wb') as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"Success: {filename}")
        return True
    except Exception as e:
        print(f"Failed to download {url}: {e}")
        return False

# Attempt to download real PDFs if possible, or fallback
urls = [
    ("https://www.entsoe.eu/fileadmin/user_upload/_library/publications/entsoe/Operation_Handbook/Policy_1_final.pdf", "data/pdfs/entsoe_handbook.pdf"),
    ("https://www.bundesnetzagentur.de/SharedDocs/Downloads/DE/Sachgebiete/Energie/Unternehmen_Institutionen/Versorgungssicherheit/Berichte_Fallanalysen/Feststellung_RL.pdf?__blob=publicationFile&v=3", "data/pdfs/bna_report.pdf"),
    ("https://www.tennet.eu/fileadmin/user_upload/The_Electricity_Market/German_Market/Grid_customers/Tennet_TenneT_Impulse_Netzanschluss_2021.pdf", "data/pdfs/tennet_gridcode.pdf")
]

for url, filename in urls:
    download_file(url, filename)
