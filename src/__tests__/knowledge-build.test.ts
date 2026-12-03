// @vitest-environment node
import { afterEach, describe, expect, it } from 'vitest';
import { cp, mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { buildKnowledge, headingSlug } from '../../scripts/build-knowledge.mjs';
import { postMarkdownUrl } from '../lib/article-prompt';
import { createMcpHandler, type KnowledgeBundle } from '../mcp/handler';

const repo = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const fixtureSource = path.join(path.dirname(fileURLToPath(import.meta.url)), 'fixtures/knowledge');
const tempRoots: string[] = [];

async function setup() {
  const root = await mkdtemp(path.join(os.tmpdir(), 'adrihp-knowledge-'));
  tempRoots.push(root);
  const source = path.join(root, 'knowledge');
  await cp(fixtureSource, source, { recursive: true });
  const publicDir = path.join(root, 'public');
  const bundlePath = path.join(root, '.generated/knowledge.json');
  return { root, source, publicDir, bundlePath, build: (includeDrafts = false) => buildKnowledge({ rootPath: repo, sourceDir: source, publicDir, bundlePath, includeDrafts }) };
}

afterEach(async () => { await Promise.all(tempRoots.splice(0).map(root => rm(root, { recursive: true, force: true }))); });

describe('knowledge build contract', () => {
  it('publishes only non-drafts, strips comments and makes addressable section slugs', async () => {
    const paths = await setup();
    const bundle = await paths.build();
    expect(bundle.entries.map(entry => entry.id)).toEqual(['example-role']);
    expect(bundle.entries[0].sections.map((section: { slug: string }) => section.slug)).toEqual(['intro', 'route-optimization', 'outcomes']);
    expect(bundle.entries[0].markdown).not.toContain('private note');
    expect((await readFile(path.join(paths.publicDir, 'knowledge/example-role.md'), 'utf8'))).not.toContain('private note');
    expect((await readFile(path.join(paths.publicDir, 'llms.txt'), 'utf8'))).toContain('https://adrihp.dev/knowledge/example-role.md');
    const full = await readFile(path.join(paths.publicDir, 'llms-full.txt'), 'utf8');
    expect(full).not.toContain('Draft project');
    expect(full).not.toContain('adrianhdezp10@gmail.com');
    expect(bundle.profile.categories.find(item => item.category === 'work')?.count).toBe(1);
    expect(bundle.blogs.length).toBeGreaterThan(0);
  });

  it('includes every post in posts/published.json with full text, sections and a public Markdown copy', async () => {
    const paths = await setup();
    const published = JSON.parse(await readFile(path.join(repo, 'posts/published.json'), 'utf8')) as { folder: string }[];
    const bundle = await paths.build();
    expect(bundle.blogs.map(post => post.id)).toEqual(published.map(post => post.folder));
    for (const post of bundle.blogs) {
      expect(post.url).toBe(`https://adrihp.dev/blog/${post.id}`);
      expect(post.markdownUrl).toBe(postMarkdownUrl(post.id));
      expect(post.markdown.length).toBeGreaterThan(1000);
      expect(post.markdown).not.toMatch(/\]\((?:images|data)\//);
      expect(post.markdown).not.toMatch(/\]\(\/posts\//);
      expect(post.sections.length).toBeGreaterThan(2);
      for (const section of post.sections.filter(item => item.slug !== 'intro')) expect(section.sourceUrl).toBe(`${post.url}#${section.slug}`);
      const copy = await readFile(path.join(paths.publicDir, 'blog', `${post.id}.md`), 'utf8');
      expect(copy.startsWith(`# ${post.title}\n`)).toBe(true);
      expect(copy).toContain(`Web version: ${post.url}`);
      expect(copy).toContain(post.markdown);
    }
    const llms = await readFile(path.join(paths.publicDir, 'llms.txt'), 'utf8');
    const full = await readFile(path.join(paths.publicDir, 'llms-full.txt'), 'utf8');
    for (const post of bundle.blogs) {
      expect(llms).toContain(`([Markdown](${post.markdownUrl}))`);
      expect(full).toContain(`## Blog post: ${post.title}`);
      expect(full).toContain(post.sections.at(-1)!.markdown.split('\n')[0]);
    }
  });

  it('serves the generated posts through MCP search and get_post', async () => {
    const paths = await setup();
    const bundle = await paths.build() as KnowledgeBundle;
    const handler = createMcpHandler(bundle);
    const call = async (name: string, args: object) => (await (await handler(new Request('https://adrihp.dev/mcp', { method: 'POST', headers: { 'Content-Type': 'application/json', 'MCP-Protocol-Version': '2025-11-25' }, body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'tools/call', params: { name, arguments: args } }) }))).json()).result.structuredContent;
    for (const post of bundle.blogs) {
      const read = await call('get_post', { id: post.id });
      expect(read.markdown).toBe(post.markdown);
      const last = post.sections.at(-1)!;
      expect((await call('get_post', { id: post.id, section: last.slug })).source_url).toBe(last.sourceUrl);
      const results = (await call('search', { query: post.title, type: 'post', limit: 20 })).results;
      expect(results.some((item: { id: string; type: string }) => item.id === post.id && item.type === 'post')).toBe(true);
    }
  });

  it('drives posts from published.json only and keeps section ids aligned with page anchors', async () => {
    const paths = await setup();
    const root = path.join(paths.root, 'site');
    await mkdir(path.join(root, 'src/data'), { recursive: true });
    await cp(path.join(repo, 'src/data/cv.json'), path.join(root, 'src/data/cv.json'));
    const write = async (folder: string, article: string) => {
      await mkdir(path.join(root, 'posts', folder, 'web'), { recursive: true });
      await writeFile(path.join(root, 'posts', folder, 'web', 'metadata.json'), JSON.stringify({ title: `Title ${folder}`, seo_description: 'About caching.', language: 'en', slug: folder, author: null }));
      await writeFile(path.join(root, 'posts', folder, 'web', 'article-en.md'), article);
    };
    await write('third-post', '# Third post\n\n*Subtitle.*\n\n## Results & trade-offs\n\n![Chart](images/chart.png)\n\n```python\n# not a heading\n## also not a heading\n```\n\n## Results & trade-offs\n\nRepeated heading.\n');
    await write('unlisted-post', '# Unlisted\n\nPrivate draft text.\n');
    await writeFile(path.join(root, 'posts/published.json'), JSON.stringify([{ folder: 'third-post', published_at: '2027-01-01', tags: ['agents'] }]));
    const publicDir = path.join(root, 'public');
    const bundle = await buildKnowledge({ rootPath: root, sourceDir: paths.source, publicDir, bundlePath: path.join(root, '.generated/knowledge.json'), includeDrafts: false });
    expect(bundle.blogs.map(post => post.id)).toEqual(['third-post']);
    const [post] = bundle.blogs;
    expect(post.author).toBe('Adrián Hernández Padrón');
    expect(post.sections.map(section => section.slug)).toEqual(['intro', 'results--trade-offs', 'results--trade-offs-1']);
    expect(post.sections[1].markdown).toContain('# not a heading');
    expect(post.markdown).toContain('](https://adrihp.dev/posts/third-post/images/chart.png)');
    const full = await readFile(path.join(publicDir, 'llms-full.txt'), 'utf8');
    expect(full).toContain('### Results & trade-offs');
    expect(full).toContain('\n# not a heading\n');
    expect(full).not.toContain('Private draft text');
    expect((await readFile(path.join(publicDir, 'blog/third-post.md'), 'utf8'))).toContain('Repeated heading.');
    await expect(readFile(path.join(publicDir, 'blog/unlisted-post.md'), 'utf8')).rejects.toThrow();
  });

  it.each([
    ['1. A travel plan is a changing application state', '1-a-travel-plan-is-a-changing-application-state'],
    ['Performance & Real-World Usage', 'performance--real-world-usage'],
    ['The Problem: Drowning in Duplicate Reports', 'the-problem-drowning-in-duplicate-reports'],
    ['Diseño: ¿por qué?', 'diseño-por-qué'],
  ])('slugs post heading %j like Astro heading ids', (title, slug) => {
    expect(headingSlug(title)).toBe(slug);
  });

  it('builds cleanly when the knowledge folders have no entries', async () => {
    const paths = await setup();
    await rm(paths.source, { recursive: true, force: true });
    const bundle = await paths.build();
    expect(bundle.entries).toEqual([]);
    expect(bundle.profile.categories.every(item => item.count === 0)).toBe(true);
    expect((await readFile(path.join(paths.publicDir, 'llms.txt'), 'utf8'))).toContain('## Blog');
  });

  it.each([
    ['unknown category', 'category: invented', /unknown category/],
    ['invalid month', 'start: 2024-13', /start must be YYYY-MM/],
    ['invalid updated date', 'updated: 2026-02-31', /updated must be a valid YYYY-MM-DD/],
    ['missing required title', 'title: ""', /title is required/],
  ])('fails clearly on %s', async (_label, replacement, expected) => {
    const paths = await setup();
    const entryPath = path.join(paths.source, 'work/example-role.md');
    const source = await readFile(entryPath, 'utf8');
    const key = replacement.split(':')[0];
    const changed = source.replace(new RegExp(`^${key}:.*$`, 'm'), replacement);
    await writeFile(entryPath, changed);
    await expect(paths.build()).rejects.toThrow(expected);
  });

  it('keeps knowledge/_drafts out of the build unless drafts are explicitly included', async () => {
    const paths = await setup();
    const content = await readFile(path.join(paths.source, 'work/example-role.md'), 'utf8');
    await mkdir(path.join(paths.source, '_drafts/work'), { recursive: true });
    await writeFile(path.join(paths.source, '_drafts/work/pending-role.md'), `${content}\n<!-- TODO(Adrián): pending question -->\n`);
    expect((await paths.build()).entries.map(entry => entry.id)).toEqual(['example-role']);
    const local = await paths.build(true);
    expect(local.entries.map(entry => entry.id).sort()).toEqual(['draft-project', 'example-role', 'pending-role']);
    expect(JSON.stringify(local)).not.toContain('pending question');
  });

  it('refuses to publish an entry that still contains TODO comments', async () => {
    const paths = await setup();
    const entryPath = path.join(paths.source, 'work/example-role.md');
    await writeFile(entryPath, `${await readFile(entryPath, 'utf8')}\n<!-- TODO(Adrián): confirm dates -->\n`);
    await expect(paths.build()).rejects.toThrow(/must not contain TODO comments/);
  });

  it('rejects duplicate ids across category folders', async () => {
    const paths = await setup();
    const content = await readFile(path.join(paths.source, 'work/example-role.md'), 'utf8');
    await mkdir(path.join(paths.source, 'education'), { recursive: true });
    await writeFile(path.join(paths.source, 'education/example-role.md'), content.replace('category: work', 'category: education'));
    await expect(paths.build()).rejects.toThrow(/duplicate id example-role/);
  });
});
