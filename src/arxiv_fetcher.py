import arxiv

class ArxivLoader:
    def __init__(self):
        self.client = arxiv.Client()

    def fetch_papers(self, query, limit=3):
        """
        Fetches papers from Arxiv.
        Returns a list of dictionaries with:
        - id: Arxiv ID
        - title: Title
        - summary: Abstract
        - pdf_url: URL to PDF
        - published: Publication date
        - source: 'arxiv'
        """
        print(f"[SEARCH] Searching Arxiv for: {query}")
        search = arxiv.Search(
            query=query,
            max_results=limit,
            sort_by=arxiv.SortCriterion.Relevance
        )

        results = []
        try:
            for result in self.client.results(search):
                results.append({
                    "id": result.entry_id.split('/')[-1],
                    "title": result.title,
                    "summary": result.summary,
                    "pdf_url": result.pdf_url,
                    "published": result.published.strftime("%Y-%m-%d"),
                    "source": "arxiv"
                })
        except Exception as e:
            print(f"[ERROR] Arxiv Search Error: {e}")
        
        return results
