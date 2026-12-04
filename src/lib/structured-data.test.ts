import { describe, expect, it } from 'vitest';
import * as fs from 'fs';
import * as path from 'path';
import { loadCV } from '../utils/cv';
import { buildPersonStructuredData } from './structured-data';

describe('Person structured data', () => {
  it('describes the current role and public profiles from cv.json', () => {
    const cv = loadCV();
    const current = cv.experience.find(item => item.end == null)!;
    const person = buildPersonStructuredData(cv, 'https://adrihp.dev');
    expect(person).toEqual({
      '@context': 'https://schema.org',
      '@type': 'Person',
      name: cv.name,
      url: 'https://adrihp.dev/',
      jobTitle: current.role,
      worksFor: { '@type': 'Organization', name: current.company },
      sameAs: [`https://www.linkedin.com/in/${cv.linkedin}/`, `https://github.com/${cv.github}`],
    });
    expect(JSON.stringify(person)).not.toContain(cv.email);
  });

  it('is rendered in the home page head, and every page links to llms.txt', () => {
    const home = fs.readFileSync(path.join(__dirname, '../pages/index.astro'), 'utf-8');
    const layout = fs.readFileSync(path.join(__dirname, '../layouts/PortfolioLayout.astro'), 'utf-8');
    expect(home).toContain('buildPersonStructuredData');
    expect(home).toContain('slot="head"');
    expect(layout).toContain('<slot name="head"/>');
    expect(layout).toContain('<link rel="alternate" type="text/plain" title="llms.txt" href="/llms.txt"/>');
  });

  it('robots.txt allows all crawlers and points to llms.txt', () => {
    const robots = fs.readFileSync(path.join(__dirname, '../../public/robots.txt'), 'utf-8');
    expect(robots).toMatch(/^User-agent: \*$/m);
    expect(robots).toMatch(/^Allow: \/$/m);
    expect(robots).toContain('https://adrihp.dev/llms.txt');
    expect(robots).toMatch(/^Sitemap: https:\/\/adrihp\.dev\/sitemap-index\.xml$/m);
  });
});
