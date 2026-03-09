import streamlit as st
import requests
from bs4 import BeautifulSoup
import re
import pandas as pd
from urllib.parse import urljoin, urlparse
import tldextract
import time

st.title("Advanced Lead Scraper")

st.write("Extract Emails, Instagram, LinkedIn from websites")

headers = {
    "User-Agent": "Mozilla/5.0"
}

email_pattern = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
insta_pattern = r"instagram\.com/([A-Za-z0-9_.]+)"
linkedin_pattern = r"linkedin\.com/[A-Za-z0-9_/.-]+"


def get_internal_links(url, soup):

    links = set()
    domain = urlparse(url).netloc

    for a in soup.find_all("a", href=True):

        link = urljoin(url, a["href"])

        if domain in link:
            links.add(link)

    return list(links)


def scrape_page(url):

    emails = set()
    instagrams = set()
    linkedins = set()
    internal_links = []

    try:

        r = requests.get(url, headers=headers, timeout=10)
        html = r.text

        soup = BeautifulSoup(html, "html.parser")

        emails.update(re.findall(email_pattern, html))
        instagrams.update(re.findall(insta_pattern, html))
        linkedins.update(re.findall(linkedin_pattern, html))

        internal_links = get_internal_links(url, soup)

    except:
        pass

    return emails, instagrams, linkedins, internal_links


def scrape_site(base_url, max_pages=5):

    visited = set()
    to_visit = [base_url]

    emails = set()
    instagrams = set()
    linkedins = set()

    while to_visit and len(visited) < max_pages:

        url = to_visit.pop(0)

        if url in visited:
            continue

        visited.add(url)

        e, i, l, links = scrape_page(url)

        emails.update(e)
        instagrams.update(i)
        linkedins.update(l)

        for link in links:
            if link not in visited and len(to_visit) < max_pages:
                to_visit.append(link)

        time.sleep(1)

    return emails, instagrams, linkedins


urls_text = st.text_area("Paste Websites (one per line)")

pages_to_crawl = st.slider("Pages to crawl per site", 1, 20, 5)

if st.button("Start Scraping"):

    urls = [u.strip() for u in urls_text.split("\n") if u.strip()]

    results = []

    progress = st.progress(0)

    for idx, site in enumerate(urls):

        emails, instas, linkedins = scrape_site(site, pages_to_crawl)

        results.append({
            "website": site,
            "emails": ", ".join(emails),
            "instagram": ", ".join(instas),
            "linkedin": ", ".join(linkedins)
        })

        progress.progress((idx + 1) / len(urls))

    df = pd.DataFrame(results)

    df = df.drop_duplicates()

    st.success("Scraping Finished")

    st.dataframe(df)

    csv = df.to_csv(index=False)

    st.download_button(
        "Download CSV",
        csv,
        "leads.csv",
        "text/csv"
    )
