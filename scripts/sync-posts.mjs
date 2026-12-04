import { writeFile, mkdir, cp, readdir, rm } from 'node:fs/promises';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { readPublishedPosts } from './published-posts.mjs';
const root = fileURLToPath(new URL('../', import.meta.url));
const posts = await readPublishedPosts(root);
const content = join(root, 'src/content/blog');
const assets = join(root, 'public/posts');
await mkdir(content, { recursive: true });
await mkdir(assets, { recursive: true });
const slugs = new Set();
for (const post of posts) {
  slugs.add(post.slug);
  const fields = {
    title: post.title,
    pubDate: post.publishedAt,
    description: post.meta.seo_description,
    tags: post.tags,
    draft: false,
    language: 'en',
    author: post.author,
    ...(post.originalUrl ? { originalUrl: post.originalUrl } : {}),
    ...(post.cover ? { cover: post.cover } : {}),
  };
  const frontmatter = Object.entries(fields).map(([key, value]) => `${key}: ${key === 'pubDate' ? value : JSON.stringify(value)}`).join('\n');
  await writeFile(join(content, `${post.slug}.md`), `---\n${frontmatter}\n---\n\n${post.body}`);
  const assetFolder = join(assets, post.slug);
  await rm(assetFolder, { recursive: true, force: true });
  await mkdir(assetFolder, { recursive: true });
  for (const name of ['images', 'data']) {
    if ((await readdir(post.folder)).includes(name)) await cp(join(post.folder, name), join(assetFolder, name), { recursive: true });
  }
}
// This directory is generated: excluded drafts must not retain public routes.
for (const name of await readdir(content)) if (name.endsWith('.md') && !slugs.has(name.slice(0, -3))) await rm(join(content, name));
for (const name of await readdir(assets)) if (!slugs.has(name)) await rm(join(assets, name), { recursive: true, force: true });
console.log(`Prepared ${slugs.size} English posts from posts/published.json.`);
