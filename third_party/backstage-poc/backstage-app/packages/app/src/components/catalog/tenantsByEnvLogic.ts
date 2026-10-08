/**
 * Pure logic for tenants-by-env: available tenant IDs per env and per-env "last selected" tenant.
 * No React or I/O; easily testable.
 */

export type EnvValue = 'prod' | 'staging';

/** Map env -> sorted list of tenant IDs (from generated tenants-by-env.json). Keys may be missing. */
export type TenantsByEnv = Partial<Record<EnvValue, string[]>>;

/** Last selected tenant ID per env. Undefined means no selection for that env. */
export type LastTenantIdByEnv = Partial<Record<EnvValue, string>>;

/** Returns the list of tenant IDs available for the given env. */
export function getTenantIdsForEnv(
  tenantsByEnv: TenantsByEnv,
  env: EnvValue,
): string[] {
  return tenantsByEnv[env] ?? [];
}

/**
 * Returns the current tenant ID for the given env: the last selected tenant for that env
 * if it is in the available list; otherwise undefined (no valid selection).
 */
export function getCurrentTenantId(
  lastTenantIdByEnv: LastTenantIdByEnv,
  env: EnvValue,
  availableTenantIds: string[],
): string | undefined {
  const last = lastTenantIdByEnv[env];
  if (last === undefined) return undefined;
  return availableTenantIds.includes(last) ? last : undefined;
}

/**
 * Returns a new LastTenantIdByEnv with the given env updated to tenantId.
 * Other envs are unchanged.
 */
export function setLastTenantIdForEnv(
  lastTenantIdByEnv: LastTenantIdByEnv,
  env: EnvValue,
  tenantId: string,
): LastTenantIdByEnv {
  return { ...lastTenantIdByEnv, [env]: tenantId };
}
