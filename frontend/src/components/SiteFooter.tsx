export default function SiteFooter() {
  return (
    <footer className="border-t border-zinc-200 bg-white">
      <div className="mx-auto flex w-full max-w-6xl flex-col items-center justify-between gap-2 px-4 py-6 text-xs text-zinc-500 sm:flex-row sm:px-6">
        <p>Digital Library Search Engine — Information Retrieval project.</p>
        <p>TF-IDF &amp; BM25 ranking over an open book catalogue.</p>
      </div>
    </footer>
  );
}
