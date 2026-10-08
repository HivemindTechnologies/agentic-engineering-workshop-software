import {
  resolveTemplateUrl,
  resolveTemplateText,
  type TemplateParams,
} from './templateResolution';

const URL_TWO_PARAMS = 'https://example.com/{tenantId}/env/{env}';

describe('resolveTemplateUrl', () => {
  it('both params undefined: leaves placeholders in URL', () => {
    const params: TemplateParams = {};
    expect(resolveTemplateUrl(URL_TWO_PARAMS, params)).toBe(
      'https://example.com/{tenantId}/env/{env}',
    );
  });

  it('param 1 undefined, param 2 set: replaces only param 2', () => {
    const params: TemplateParams = { env: 'prod' };
    expect(resolveTemplateUrl(URL_TWO_PARAMS, params)).toBe(
      'https://example.com/{tenantId}/env/prod',
    );
  });

  it('param 1 set, param 2 undefined: replaces only param 1', () => {
    const params: TemplateParams = { tenantId: 'acme' };
    expect(resolveTemplateUrl(URL_TWO_PARAMS, params)).toBe(
      'https://example.com/acme/env/{env}',
    );
  });

  it('none undefined: replaces all placeholders', () => {
    const params: TemplateParams = { tenantId: 'acme', env: 'prod' };
    expect(resolveTemplateUrl(URL_TWO_PARAMS, params)).toBe(
      'https://example.com/acme/env/prod',
    );
  });
});

describe('resolveTemplateText', () => {
  it('both params undefined: emits key=? for each', () => {
    const params: TemplateParams = {};
    expect(resolveTemplateText(URL_TWO_PARAMS, params)).toBe(
      ' (tenantId=?, env=?)',
    );
  });

  it('param 1 undefined, param 2 set', () => {
    const params: TemplateParams = { env: 'prod' };
    expect(resolveTemplateText(URL_TWO_PARAMS, params)).toBe(
      ' (tenantId=?, prod)',
    );
  });

  it('param 1 set, param 2 undefined', () => {
    const params: TemplateParams = { tenantId: 'acme' };
    expect(resolveTemplateText(URL_TWO_PARAMS, params)).toBe(' (acme, env=?)');
  });

  it('none undefined: emits all values', () => {
    const params: TemplateParams = { tenantId: 'acme', env: 'prod' };
    expect(resolveTemplateText(URL_TWO_PARAMS, params)).toBe(' (acme, prod)');
  });
});

const URL_OPS_DASHBOARD =
  'https://ops.demo.example.com/{env}/tenants/{tenantId}/orders';
const URL_KAFKA_TOPIC =
  'https://kafka.demo.example.com/{env}/topics/{env}.orders.events.{tenantId}';

describe('resolveTemplateUrl (catalog entity URLs)', () => {
  it('ops dashboard: single occurrence of each param replaced', () => {
    const params: TemplateParams = { tenantId: 'acme', env: 'prod' };
    expect(resolveTemplateUrl(URL_OPS_DASHBOARD, params)).toBe(
      'https://ops.demo.example.com/prod/tenants/acme/orders',
    );
  });

  it('kafka topic: multiple occurrences of env replaced', () => {
    const params: TemplateParams = { tenantId: 'acme', env: 'prod' };
    expect(resolveTemplateUrl(URL_KAFKA_TOPIC, params)).toBe(
      'https://kafka.demo.example.com/prod/topics/prod.orders.events.acme',
    );
  });
});

describe('resolveTemplateText (catalog entity URLs)', () => {
  it('ops dashboard suffix', () => {
    const params: TemplateParams = { tenantId: 'acme', env: 'prod' };
    expect(resolveTemplateText(URL_OPS_DASHBOARD, params)).toBe(' (prod, acme)');
  });

  it('kafka topic suffix dedupes keys', () => {
    const params: TemplateParams = { tenantId: 'acme', env: 'prod' };
    expect(resolveTemplateText(URL_KAFKA_TOPIC, params)).toBe(' (prod, acme)');
  });
});
