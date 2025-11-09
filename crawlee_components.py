from xai_components.base import InArg, OutArg, Component, xai_component
from pathlib import Path
from datetime import datetime
from urllib.parse import urlparse
from crawlee.crawlers import PlaywrightCrawler, PlaywrightCrawlingContext
from crawlee.http_clients import HttpxHttpClient
from crawlee import ConcurrencySettings
import threading
import os
import asyncio
import json

class _CrawleeConfigError(Exception):
    pass

def _run_coro_in_thread(coro):
    """
    Run an async coroutine in a dedicated event loop on a background thread.
    This avoids the 'asyncio.run() cannot be called from a running event loop'
    error when Xircuits is already running an event loop (e.g. Jupyter).
    """

    result_box = {}
    error_box = {}

    def runner():
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result_box["value"] = loop.run_until_complete(coro)
        except Exception as e:
            error_box["exc"] = e
        finally:
            loop.close()

    t = threading.Thread(target=runner, daemon=True)
    t.start()
    t.join()

    if "exc" in error_box:
        raise error_box["exc"]
    return result_box.get("value")


@xai_component
class CrawleePlaywrightFetch(Component):
    """
    Crawls web pages using Crawlee's PlaywrightCrawler and saves results locally.

    inPorts:
    - start_urls: One or more URLs to start crawling from
    - project_path: Folder to store results (default: ./crawlee_project)
    - max_requests_per_crawl: Max pages per run (default: 10)
    - headless: Run browser in headless mode (default: True)
    - export_filename: Output file name (e.g. results.json / results.csv)
    - same_domain_only: Stay within same domain (default: True)
    - max_depth: Max crawl depth (optional)
    - max_concurrency: Max concurrent requests (optional)

    outPorts:
    - storage_dir: Path to the run storage directory
    - results_path: Path to the exported results file
    """

    start_urls: InArg[any]
    project_path: InArg[str]
    max_requests_per_crawl: InArg[int]
    headless: InArg[bool]
    export_filename: InArg[str]
    same_domain_only: InArg[bool]
    max_depth: InArg[int]
    max_concurrency: InArg[int]

    storage_dir: OutArg[str]
    results_path: OutArg[str]

    def execute(self, ctx) -> None:
        
        # 1) Prepare project folder
        raw_project_path = self.project_path.value or "crawlee_project"
        project_path = Path(raw_project_path).expanduser().resolve()

        if not project_path.exists():
            print(f"[xai-crawlee] Creating project folder at: {project_path}")
            project_path.mkdir(parents=True, exist_ok=True)

        # 2) Normalize start_urls
        raw_urls = self.start_urls.value
        if not raw_urls:
            raise _CrawleeConfigError("start_urls is required and cannot be empty.")

        if isinstance(raw_urls, str):
            urls = [raw_urls]
        elif isinstance(raw_urls, (list, tuple)):
            urls = list(raw_urls)
        else:
            raise _CrawleeConfigError(
                "start_urls must be a string or a list/tuple of strings."
            )

        first_url = urls[0]
        domain = urlparse(first_url).netloc.replace("www.", "") or "unknown"

        # 3) Defaults
        max_requests = self.max_requests_per_crawl.value
        if max_requests is None:
            max_requests = 10

        headless = self.headless.value
        if headless is None:
            headless = True

        export_filename = (self.export_filename.value or "results.json").strip()

        same_domain_only = self.same_domain_only.value
        if same_domain_only is None:
            same_domain_only = True 

        max_depth = self.max_depth.value 
        max_concurrency = self.max_concurrency.value  

        # 4) Build storage_dir inside the project folder
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        storage_base = project_path / "storage"
        storage_dir = storage_base / f"{domain}__{timestamp}"
        storage_dir.mkdir(parents=True, exist_ok=True)

        os.environ["CRAWLEE_STORAGE_DIR"] = str(storage_dir)

        print(f"🗂️  Crawlee storage dir: {storage_dir}")
        print(f"Start URLs: {urls}")
        print(
            f"Max requests per crawl: {max_requests}, "
            f"headless={headless}, max_depth={max_depth}, "
            f"max_concurrency={max_concurrency}, same_domain_only={same_domain_only}"
        )

        async def _run_crawler():
            crawler_kwargs = dict(
                request_handler=None,
                headless=headless,
                max_requests_per_crawl=max_requests,
                http_client=HttpxHttpClient(),
            )

            if max_depth is not None:
                crawler_kwargs["max_crawl_depth"] = max_depth

            if max_concurrency is not None:
                crawler_kwargs["concurrency_settings"] = ConcurrencySettings(
                    min_concurrency=1,
                    max_concurrency=max_concurrency,
                    desired_concurrency=max_concurrency,
                )

            crawler = PlaywrightCrawler(**crawler_kwargs)

            # Decide enqueue_links strategy
            if same_domain_only:
                enqueue_strategy = "same-domain"
            else:
                enqueue_strategy = "all"

            @crawler.router.default_handler
            async def default_handler(context: PlaywrightCrawlingContext) -> None:
                context.log.info(f"Processing {context.request.url} ...")

                page = context.page
                html = await page.content()
                title_el = await page.query_selector("title")

                await context.push_data(
                    {
                        "url": context.request.loaded_url,
                        "title": await title_el.inner_text() if title_el else None,
                        "html": html,
                    }
                )

                await context.enqueue_links(strategy=enqueue_strategy)

            await crawler.run(urls)

            results_path = None
            if export_filename:
                results_path = storage_dir / export_filename
                await crawler.export_data(path=str(results_path))
                print(f"Exported dataset to: {results_path}")

            return str(storage_dir), (str(results_path) if results_path else None)

        # 5) Run async coroutine in a dedicated thread/event loop
        storage_dir_str, results_path_str = _run_coro_in_thread(_run_crawler())

        # 6) OutPorts
        self.storage_dir.value = storage_dir_str
        self.results_path.value = results_path_str

        print(
            f"Crawlee fetch finished. storage_dir={storage_dir_str}, "
            f"results_path={results_path_str}"
        )

@xai_component
class CrawleeLoadResultsFile(Component):
    """
    Loads a Crawlee export file (JSON) and returns parsed items.

    inPorts:
    - results_path: Path to the JSON results file
    """

    results_path: InArg[str]
    items: OutArg[list]

    def execute(self, ctx) -> None:
        path_str = (self.results_path.value or "").strip()
        if not path_str:
            raise _CrawleeConfigError("results_path is required.")

        path = Path(path_str).expanduser().resolve()

        if not path.exists():
            raise FileNotFoundError(f"Results file does not exist: {path}")

        items: list = []

        with path.open("r", encoding="utf-8") as f:
            content = f.read().strip()

        if not content:
            self.items.value = []
            print(f"[xai-crawlee] Empty results file: {path}")
            return

        loaded = json.loads(content)
        items = loaded if isinstance(loaded, list) else [loaded]

        self.items.value = items
        print(f"[xai-crawlee] Loaded {len(items)} items from {path}")
