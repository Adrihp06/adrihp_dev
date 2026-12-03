import type { CVData } from '../utils/cv';

// Minimal schema.org Person for the home page, built from cv.json so it follows the CV.
export function buildPersonStructuredData(cv: Pick<CVData, 'name' | 'github' | 'linkedin' | 'experience'>, site: string) {
  const current = cv.experience.find(item => item.end == null);
  return {
    '@context': 'https://schema.org',
    '@type': 'Person',
    name: cv.name,
    url: new URL('/', site).href,
    ...(current ? { jobTitle: current.role, worksFor: { '@type': 'Organization', name: current.company } } : {}),
    sameAs: [`https://www.linkedin.com/in/${cv.linkedin}/`, `https://github.com/${cv.github}`],
  };
}
