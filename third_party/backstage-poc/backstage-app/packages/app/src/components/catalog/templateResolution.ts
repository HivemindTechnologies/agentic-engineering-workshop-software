/**
 * Pure functions for template parameter resolution and display.
 * Used by ArchitectureCoordinatesContext; behaviour is independent of how many or which params exist.
 * Undefined or empty string → placeholder left in URL, and "key=?" in text suffix.
 */

/** Placeholders in link URLs (e.g. {tenantId}, {env}) are replaced by the corresponding template param value. */
const PLACEHOLDER_PATTERN = /\{(\w+)\}/g;

/** Template params: keys are placeholder names, values are strings. Missing or empty = undefined for display. */
export type TemplateParams = Record<string, string>;

/** True when the URL contains at least one placeholder. */
export function isTemplateLink(url: string): boolean {
  return url.includes('{');
}

/**
 * Resolves a template URL: replaces each {key} with templateParams[key], or leaves {key} if missing/empty.
 */
export function resolveTemplateUrl(
  url: string,
  templateParams: TemplateParams,
): string {
  return url.replace(PLACEHOLDER_PATTERN, (_, key: string) =>
    templateParams[key] ?? `{${key}}`,
  );
}

/**
 * Returns the suffix for template link text from placeholders in the URL.
 * E.g. " (acme, prod)" or " (tenantId=?, env=?)". Uses same pattern as resolveTemplateUrl.
 * Empty string when URL has no placeholders.
 */
export function resolveTemplateText(
  url: string,
  templateParams: TemplateParams,
): string {
  const isUndefined = (value: string | undefined) =>
    value === undefined || value === '';
  const keys = [...new Set([...url.matchAll(PLACEHOLDER_PATTERN)].map(m => m[1]))];
  if (keys.length === 0) return '';
  const parts = keys.map(key => {
    const value = templateParams[key];
    return isUndefined(value) ? `${key}=?` : value;
  });
  return ` (${parts.join(', ')})`;
}
