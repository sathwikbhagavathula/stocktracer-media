# stocktracer-media

Public hosting for StockTracer Instagram posts (Instagram needs a public URL to fetch media).

- Each day's files live in `posts/YYYY-MM-DD/`.
- A daily GitHub Action deletes any day folder older than 2 days and squashes history,
  so old media does not stay in the repo or its git history.
- Do not put anything private here.
