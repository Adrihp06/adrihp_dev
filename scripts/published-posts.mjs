import { readFile } from 'node:fs/promises';
import path from 'node:path';

// Shared by sync-posts (site pages) and build-knowledge (MCP bundle, llms files and public Markdown),
// so every published post is read and transformed in exactly one way. posts/published.json is the
// only source of publication: nothing here is specific to an individual post.
export const SITE_URL = 'https://adrihp.dev';
export const DEFAULT_AUTHOR = 'Adrián Hernández Padrón';
export const postUrl = slug => `${SITE_URL}/blog/${slug}`;
// Mirrors the HTML page URL with a .md suffix (the llms.txt convention), so assistants can guess it.
export const postMarkdownUrl = slug => `${SITE_URL}/blog/${slug}.md`;

export async function readPublishedPosts(rootPath, { optional = false } = {}) {
  let publications;
  try { publications = JSON.parse(await readFile(path.join(rootPath, 'posts/published.json'), 'utf8')); }
  catch (error) { if (optional && error.code === 'ENOENT') return []; throw error; }
  const slugs = new Set();
  const posts = [];
  for (const publication of publications) {
    if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(publication.folder)) throw new Error('Invalid post folder');
    const folder = path.join(rootPath, 'posts', publication.folder, 'web');
    const meta = JSON.parse(await readFile(path.join(folder, 'metadata.json'), 'utf8'));
    if (meta.language !== 'en' || meta.slug !== publication.folder || slugs.has(meta.slug)) throw new Error(`Invalid publication: ${publication.folder}`);
    slugs.add(meta.slug);
    let body = await readFile(path.join(folder, 'article-en.md'), 'utf8');
    body = body.replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n/, '');
    body = body.replace(/^# .+\r?\n\s*/, '');
    body = body.replace(/\]\((images|data)\/([^\s)]+)\)/g, `](/posts/${meta.slug}/$1/$2)`);
    posts.push({
      folder, slug: meta.slug, meta,
      title: meta.title,
      description: meta.seo_description ?? meta.subtitle ?? '',
      author: meta.author || DEFAULT_AUTHOR,
      publishedAt: publication.published_at,
      tags: publication.tags ?? meta.tags ?? [],
      originalUrl: meta.original_url ?? null,
      cover: meta.cover_image ? `/posts/${meta.slug}/${meta.cover_image}` : null,
      // Site-relative asset links, as rendered by the Astro pages.
      body,
    });
  }
  return posts;
}

// Outside the site (MCP, llms files, public Markdown) relative asset links would break.
export const absoluteAssetLinks = markdown => markdown.replace(/\]\(\/posts\//g, `](${SITE_URL}/posts/`);
