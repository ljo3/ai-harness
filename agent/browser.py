import json

from playwright.async_api import Browser, Page, async_playwright


class BrowserSession:
    """
    One isolated browser page per harness run.
    The harness opens it, the harness closes it — tools never touch the lifecycle.
    """

    def __init__(self) -> None:
        self._browser: Browser | None = None
        self._page: Page | None = None
        self._playwright = None

    async def open(self) -> None:
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(headless=False)
        context = await self._browser.new_context()
        self._page = await context.new_page()

    @property
    def _p(self) -> Page:
        assert self._page is not None, "BrowserSession not opened"
        return self._page

    async def navigate(self, url: str) -> str:
        await self._p.goto(url, wait_until="domcontentloaded", timeout=15000)
        return f"Navigated to {url}"

    async def get_url(self) -> str:
        return self._p.url

    async def get_text(self) -> str:
        text = await self._p.inner_text("body")
        return text[:4000]

    async def fill(self, selector: str, value: str) -> str:
        await self._p.fill(selector, value)
        return f'Filled "{selector}"'

    async def click(self, selector: str) -> str:
        # Capture the element id before clicking — navigation may change the page
        element_id = await self._p.locator(selector).first.get_attribute("id")
        await self._p.click(selector, timeout=10000)
        await self._p.wait_for_load_state("domcontentloaded", timeout=10000)
        clicked = f'element id="{element_id}"' if element_id else f'"{selector}"'
        return f"Clicked {clicked} — now at {self._p.url}"

    async def get_stories(self) -> str:
        """
        Returns a structured list of HN front-page stories so the agent can
        correlate story IDs, titles, ranks, and voted status precisely.
        """
        stories = await self._p.evaluate("""
            () => Array.from(document.querySelectorAll(".athing")).map((row, i) => {
                const id = row.id;
                const title = row.querySelector(".titleline a")?.textContent?.trim() ?? "(no title)";
                const upvoteEl = document.querySelector(`#up_${id}`);
                const alreadyVoted = upvoteEl?.classList.contains("nosee") ?? true;
                return { rank: i + 1, id, title, alreadyVoted };
            })
        """)
        return json.dumps(stories, indent=2)

    async def has_class(self, selector: str, class_name: str) -> str:
        classes = (await self._p.locator(selector).first.get_attribute("class")) or ""
        has = class_name in classes.split()
        if has:
            return f'"{selector}" has class "{class_name}"'
        return f'"{selector}" does not have class "{class_name}"'

    async def close(self) -> None:
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()
        self._browser = None
        self._page = None
        self._playwright = None
