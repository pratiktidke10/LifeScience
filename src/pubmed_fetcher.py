from pubmed_sdk import PubMed
import json

class PubMedLoader:
    def __init__(self):
        self.pubmed = PubMed()

    def fetch_papers(self, query, limit=3):
        """
        Fetches papers from PubMed.
        Returns a list of dictionaries with:
        - id: PubMed ID
        - title: Title
        - summary: Abstract
        - pdf_url: None (PubMed SDK doesn't directly give PDF URLs usually, but we can try to construct or leave empty)
        - published: Publication date
        - source: 'pubmed'
        """
        print(f"[SEARCH] Searching PubMed for: {query}")
        try:
            # 1. Search
            results = self.pubmed.search(query)
            id_list = results.get('id_list', [])
            
            if not id_list:
                return []

            # 2. Fetch Details
            details = self.pubmed.fetch_details(id_list).get('PubmedArticle', [])
            if isinstance(details, dict):
                details = [details]
            
            papers = []
            for detail in details:
                try:
                    article = detail['MedlineCitation']['Article']
                    title = article.get('ArticleTitle', 'No Title')
                    
                    abstract_list = article.get('Abstract', {}).get('AbstractText', [])
                    if isinstance(abstract_list, list):
                        summary_parts = []
                        for item in abstract_list:
                            if isinstance(item, str):
                                summary_parts.append(item)
                            elif isinstance(item, dict) and '#text' in item:
                                summary_parts.append(item['#text'])
                            elif hasattr(item, 'title'): # Sometimes it's an object with attributes
                                summary_parts.append(str(item))
                            else:
                                summary_parts.append(str(item))
                        summary = " ".join(summary_parts)
                    else:
                        summary = str(abstract_list)
                        
                    pmid_data = detail['MedlineCitation']['PMID']
                    if isinstance(pmid_data, dict) and '#text' in pmid_data:
                        pmid = str(pmid_data['#text'])
                    else:
                        pmid = str(pmid_data)
                    
                    # Try to find pub date
                    pub_date = "Unknown"
                    if 'ArticleDate' in article and article['ArticleDate']:
                         article_date = article['ArticleDate']
                         if isinstance(article_date, list):
                             date_parts = article_date[0]
                         else:
                             date_parts = article_date
                             
                         pub_date = f"{date_parts.get('Year', '')}-{date_parts.get('Month', '')}-{date_parts.get('Day', '')}"

                    papers.append({
                        "id": pmid,
                        "title": title,
                        "summary": summary,
                        "pdf_url": None, # Difficult to get direct PDF from just E-utils
                        "published": pub_date,
                        "source": "pubmed"
                    })
                except Exception as e:
                    print(f"[WARN] Error parsing PubMed article: {e}")
                    continue
            
            return papers

        except Exception as e:
            print(f"[ERROR] PubMed Search Error: {e}")
            return []
