# Database search log

**Query** (the same in every library):

```
("text summarization" OR "automatic summarization" OR "extractive summarization" OR "abstractive summarization")
```

The original search was run in January–March 2025, with publication dates from January 2000 to February 2025. Its record-level screening log was not kept. To show how large the search space is, the query was re-run on **30 November 2026**:

| Library | Fields searched | Filter | Records | URL |
|---|---|---|---:|---|
| IEEE Xplore | All metadata | Years 2000–2025 | 5,925 | https://ieeexplore.ieee.org/search/searchresult.jsp?queryText=(%22text%20summarization%22%20OR%20%22automatic%20summarization%22%20OR%20%22extractive%20summarization%22%20OR%20%22abstractive%20summarization%22)&ranges=2000_2025_Year |
| ACM Digital Library | All fields, ACM Full-Text Collection | 01/01/2000–12/31/2025 | 3,746 | https://dl.acm.org/action/doSearch?AllField=%28%22text+summarization%22+OR+%22automatic+summarization%22+OR+%22extractive+summarization%22+OR+%22abstractive+summarization%22%29&AfterYear=2000&BeforeYear=2025 |
| ACL Anthology | Title + abstract, exact phrases, official full metadata export (`anthology+abstracts.bib.gz`), counted 2 December 2026 | Years 2000–2025, paper records only | 1,139* | https://aclanthology.org/anthology+abstracts.bib.gz |

\*The ACL Anthology site search gives only a Google estimate ("about 15,400 results") with no year filter, so the count was computed from the Anthology's official metadata export with `acl_count/acl_anthology_count.py`. Of 108,250 paper records from 2000–2025, 1,139 contain one of the four phrases in the title or abstract (569 in the title). Only 66% of these records have an abstract in the export, so 1,139 is a lower bound. The matching records are listed in `acl_count/acl_matches.csv`.

These counts describe the databases as they were on the date of re-execution, not the set of records screened in 2025. The manuscript does not use them in any statistic.
