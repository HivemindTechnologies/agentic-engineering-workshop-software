import {
  getTenantIdsForEnv,
  getCurrentTenantId,
  setLastTenantIdForEnv,
} from './tenantsByEnvLogic';

const TENANTS_BY_ENV = {
  staging: ['contoso', 'initech'],
  prod: ['acme', 'globex'],
};

describe('getTenantIdsForEnv', () => {
  it('returns tenant IDs for staging', () => {
    expect(getTenantIdsForEnv(TENANTS_BY_ENV, 'staging')).toEqual([
      'contoso',
      'initech',
    ]);
  });

  it('returns tenant IDs for prod', () => {
    expect(getTenantIdsForEnv(TENANTS_BY_ENV, 'prod')).toEqual(['acme', 'globex']);
  });

  it('returns empty array when env key is missing', () => {
    const partial = { prod: ['acme'] };
    expect(getTenantIdsForEnv(partial, 'staging')).toEqual([]);
  });
});

describe('getCurrentTenantId', () => {
  it('returns undefined when no last tenant stored for env', () => {
    const last = {};
    expect(getCurrentTenantId(last, 'prod', ['acme', 'globex'])).toBeUndefined();
  });

  it('returns last tenant when it is in available list', () => {
    const last = { prod: 'globex' };
    expect(getCurrentTenantId(last, 'prod', ['acme', 'globex'])).toBe('globex');
  });

  it('returns undefined when last tenant is not in available list', () => {
    const last = { prod: 'globex' };
    expect(getCurrentTenantId(last, 'staging', ['contoso', 'initech'])).toBeUndefined();
  });

  it('remembers per env independently', () => {
    const last = { prod: 'globex', staging: 'contoso' };
    expect(getCurrentTenantId(last, 'prod', ['acme', 'globex'])).toBe('globex');
    expect(getCurrentTenantId(last, 'staging', ['contoso', 'initech'])).toBe(
      'contoso',
    );
  });
});

describe('setLastTenantIdForEnv', () => {
  it('sets tenant for env and leaves other envs unchanged', () => {
    const prev = { prod: 'acme' };
    expect(setLastTenantIdForEnv(prev, 'staging', 'contoso')).toEqual({
      prod: 'acme',
      staging: 'contoso',
    });
  });

  it('does not mutate input', () => {
    const prev = { prod: 'acme' };
    const next = setLastTenantIdForEnv(prev, 'staging', 'contoso');
    expect(prev).toEqual({ prod: 'acme' });
    expect(next).not.toBe(prev);
  });
});
