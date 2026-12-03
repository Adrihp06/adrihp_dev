import { afterEach, describe, expect, it, vi } from 'vitest';
import { buildArticlePrompt, buildAskLinks, buildAskPrompt, buildAskUrl, buildProfileAskLinks, buildProfileAskPrompt, initializeArticlePrompt, initializeProfilePrompt, postMarkdownUrl } from './article-prompt';

const article = {
  title: 'Context selection with JEV',
  author: 'Adrián Hernández Padrón',
  description: 'A controlled comparison of two agent architectures.',
  body: '## Results\n\n| Architecture | Latency |\n| --- | --- |\n| Reference | 12.16 s |\n\n```python\nprint("<source>")\n```\n\nThe evaluation is small and nonblind.',
};

function mount() {
  document.body.innerHTML = '<section data-article-prompt><button data-copy-prompt hidden>Copy prompt</button><p data-prompt-status role="status"></p><details><summary>View prompt</summary><textarea readonly></textarea></details></section>';
  const text = document.querySelector('textarea')!;
  text.defaultValue = buildArticlePrompt(article);
  initializeArticlePrompt();
  return {
    text,
    button: document.querySelector('button')!,
    status: document.querySelector<HTMLElement>('[role="status"]')!,
    details: document.querySelector('details')!,
  };
}

afterEach(() => {
  vi.restoreAllMocks();
  document.body.innerHTML = '';
});

describe('Ask an assistant directly', () => {
  const markdownUrl = postMarkdownUrl('jev-travel-ruter-context-cache-agent-efficiency');

  it('points to the stable public Markdown copy of the post', () => {
    expect(markdownUrl).toBe('https://adrihp.dev/blog/jev-travel-ruter-context-cache-agent-efficiency.md');
    expect(postMarkdownUrl('a-post', 'http://localhost:4321/')).toBe('http://localhost:4321/blog/a-post.md');
  });

  it('builds short prefilled ChatGPT and Claude links that ask the assistant to read the Markdown', () => {
    const links = buildAskLinks(article.title, markdownUrl);
    expect(links.map(({ service }) => service)).toEqual(['chatgpt', 'claude']);
    const [chatgpt, claude] = links.map(({ href }) => new URL(href));
    expect(`${chatgpt.origin}${chatgpt.pathname}`).toBe('https://chatgpt.com/');
    expect(`${claude.origin}${claude.pathname}`).toBe('https://claude.ai/new');
    for (const url of [chatgpt, claude]) {
      const prompt = url.searchParams.get('q')!;
      expect(prompt).toBe(buildAskPrompt(article.title, markdownUrl));
      expect(prompt).toContain(markdownUrl);
      expect(prompt).toContain(article.title);
      expect(prompt).toContain('Reply in the language I use with you.');
      expect(prompt).not.toContain(article.body);
      expect(url.href.length).toBeLessThan(1500);
    }
  });

  it('asks for the browser language when it is not English', () => {
    expect(buildAskPrompt(article.title, markdownUrl, 'es-ES')).toContain('Reply in my browser language (es-ES)');
    expect(buildAskPrompt(article.title, markdownUrl, 'en-GB')).toContain('Reply in the language I use with you.');
    expect(buildAskUrl('claude', 'a & b?')).toBe('https://claude.ai/new?q=a%20%26%20b%3F');
  });

  it('keeps working links without JavaScript and localizes them when it runs', () => {
    const [chatgpt, claude] = buildAskLinks(article.title, markdownUrl);
    document.body.innerHTML = `<section data-article-prompt data-ask-title="${article.title}" data-ask-markdown-url="${markdownUrl}"><a data-ask-service="chatgpt" href="${chatgpt.href}" target="_blank" rel="noopener">Ask ChatGPT</a><a data-ask-service="claude" href="${claude.href}" target="_blank" rel="noopener">Ask Claude</a></section>`;
    vi.spyOn(navigator, 'language', 'get').mockReturnValue('es-ES');
    initializeArticlePrompt();
    const anchors = [...document.querySelectorAll<HTMLAnchorElement>('[data-ask-service]')];
    expect(anchors.map(anchor => new URL(anchor.href).searchParams.get('q'))).toEqual([buildAskPrompt(article.title, markdownUrl, 'es-ES'), buildAskPrompt(article.title, markdownUrl, 'es-ES')]);
    expect(anchors.every(anchor => anchor.rel === 'noopener' && anchor.target === '_blank')).toBe(true);
  });
});

describe('Article prompt', () => {
  it('provides a summary-and-examples prompt with the complete, unaltered article and attribution', () => {
    const prompt = buildArticlePrompt(article);
    expect(prompt).toContain('Summarize the article');
    expect(prompt).toContain('concrete examples');
    expect(prompt).toContain(article.title);
    expect(prompt).toContain(article.author);
    expect(prompt).toContain(article.description);
    expect(prompt).toContain(article.body);
  });

  it('copies the preview and confirms success only after the clipboard write finishes', async () => {
    let finish!: () => void;
    const writeText = vi.fn(() => new Promise<void>((resolve) => { finish = resolve; }));
    vi.spyOn(navigator, 'clipboard', 'get').mockReturnValue({ writeText } as unknown as Clipboard);
    const { button, text, status } = mount();
    expect(button.hidden).toBe(false);
    button.click();
    expect(button.disabled).toBe(true);
    expect(button.textContent).toBe('Copy prompt');
    expect(status.hidden).toBe(false);
    expect(status.textContent).not.toContain('copied');
    expect(writeText).toHaveBeenCalledWith(text.value);
    expect(text.value).toContain(article.body);
    finish();
    await vi.waitFor(() => expect(status.textContent).toContain('copied'));
    expect(status.hidden).toBe(false);
    expect(button.disabled).toBe(false);
  });

  it.each(['denied', 'unavailable'])('offers selected text for manual copying when the clipboard is %s', async (failure) => {
    vi.spyOn(navigator, 'clipboard', 'get').mockReturnValue(failure === 'unavailable'
      ? undefined as unknown as Clipboard
      : { writeText: vi.fn().mockRejectedValue(new Error('Permission denied')) } as unknown as Clipboard);
    const { button, text, status, details } = mount();
    button.click();
    await vi.waitFor(() => expect(details.open).toBe(true));
    expect(status.textContent).toContain('Copy the selected text');
    expect(status.hidden).toBe(false);
    expect(document.activeElement).toBe(text);
    expect(text.selectionStart).toBe(0);
    expect(text.selectionEnd).toBe(text.value.length);
    expect(button.disabled).toBe(false);
  });
});

describe('profile ask links', () => {
  it('point ChatGPT and Claude at llms-full.txt without any setup', async () => {
    const { buildProfileAskLinks, buildProfileAskPrompt, PROFILE_SOURCE_URL } = await import('./article-prompt');
    expect(PROFILE_SOURCE_URL).toBe('https://adrihp.dev/llms-full.txt');
    const prompt = buildProfileAskPrompt();
    expect(prompt).toContain(PROFILE_SOURCE_URL);
    expect(prompt).toContain('using only that text');
    expect(prompt).toContain('Reply in the language I use with you.');
    expect(buildProfileAskPrompt(PROFILE_SOURCE_URL, 'es-ES')).toContain('Reply in my browser language (es-ES)');
    const links = buildProfileAskLinks();
    expect(links.map(({ service }) => service)).toEqual(['chatgpt', 'claude']);
    expect(links[0].href.startsWith('https://chatgpt.com/?q=')).toBe(true);
    expect(links[1].href.startsWith('https://claude.ai/new?q=')).toBe(true);
    for (const { href } of links) {
      expect(decodeURIComponent(href.split('?q=')[1])).toBe(prompt);
      expect(href.length).toBeLessThan(2000);
    }
  });
});

describe('contact page prompt', () => {
  function mountProfile() {
    const [chatgpt, claude] = buildProfileAskLinks();
    document.body.innerHTML = `<section data-profile-prompt><a data-ask-service="chatgpt" href="${chatgpt.href}">Ask ChatGPT</a><a data-ask-service="claude" href="${claude.href}">Ask Claude</a><button data-copy-prompt hidden>Copy prompt</button><p data-prompt-status role="status"></p><details><summary>View the prompt</summary><textarea readonly></textarea></details></section>`;
    const text = document.querySelector('textarea')!;
    text.defaultValue = buildProfileAskPrompt();
    initializeProfilePrompt();
    return { text, button: document.querySelector('button')!, status: document.querySelector<HTMLElement>('[role="status"]')!, details: document.querySelector('details')! };
  }

  it('shows the copy button and copies the same prompt the ask links use', async () => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    vi.spyOn(navigator, 'clipboard', 'get').mockReturnValue({ writeText } as unknown as Clipboard);
    vi.spyOn(navigator, 'language', 'get').mockReturnValue('en-GB');
    const { button, status } = mountProfile();
    expect(button.hidden).toBe(false);
    button.click();
    await vi.waitFor(() => expect(status.textContent).toBe('Prompt copied. Paste it into your AI chat.'));
    expect(writeText).toHaveBeenCalledWith(buildProfileAskPrompt());
  });

  it('localizes links and the copied prompt to a non-English browser language', async () => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    vi.spyOn(navigator, 'clipboard', 'get').mockReturnValue({ writeText } as unknown as Clipboard);
    vi.spyOn(navigator, 'language', 'get').mockReturnValue('es-ES');
    const { button, text } = mountProfile();
    const localized = buildProfileAskPrompt(undefined, 'es-ES');
    const anchors = [...document.querySelectorAll<HTMLAnchorElement>('[data-ask-service]')];
    expect(anchors.map(anchor => new URL(anchor.href).searchParams.get('q'))).toEqual([localized, localized]);
    expect(text.value).toBe(localized);
    button.click();
    await vi.waitFor(() => expect(writeText).toHaveBeenCalledWith(localized));
  });

  it('reveals and selects the prompt when the clipboard is unavailable', async () => {
    vi.spyOn(navigator, 'clipboard', 'get').mockReturnValue(undefined as unknown as Clipboard);
    const { button, text, status, details } = mountProfile();
    button.click();
    await vi.waitFor(() => expect(details.open).toBe(true));
    expect(status.textContent).toContain('Copy the selected text');
    expect(document.activeElement).toBe(text);
    expect(text.selectionEnd).toBe(text.value.length);
  });
});
