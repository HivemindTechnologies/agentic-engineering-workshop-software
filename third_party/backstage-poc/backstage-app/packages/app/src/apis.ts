import {
  ScmIntegrationsApi,
  scmIntegrationsApiRef,
  ScmAuth,
} from '@backstage/integration-react';
import {
  alertApiRef,
  AnyApiFactory,
  configApiRef,
  createApiFactory,
} from '@backstage/core-plugin-api';
import {
  toastApiRef,
  type ToastApiMessage,
} from '@backstage/frontend-plugin-api';
import { signalApiRef } from '@backstage/plugin-signals-react';
import { isValidElement, type ReactNode } from 'react';
import {
  RELATION_API_CONSUMED_BY,
  RELATION_API_PROVIDED_BY,
  RELATION_CONSUMES_API,
  RELATION_DEPENDENCY_OF,
  RELATION_DEPENDS_ON,
  RELATION_PROVIDES_API,
} from '@backstage/catalog-model';
import {
  ALL_RELATION_PAIRS,
  ALL_RELATIONS,
  catalogGraphApiRef,
  DefaultCatalogGraphApi,
} from '@backstage/plugin-catalog-graph';

/**
 * Relation pairs ordered so LR layout reads as data flow left → right:
 * upstream / producer / API left, downstream / consumer right.
 * Must be listed before ALL_RELATION_PAIRS so build-graph's find() hits these first.
 */
const DEPENDENCY_DIRECTION_RELATION_PAIRS: [string, string][] = [
  [RELATION_API_CONSUMED_BY, RELATION_CONSUMES_API],
  [RELATION_PROVIDES_API, RELATION_API_PROVIDED_BY],
  [RELATION_DEPENDENCY_OF, RELATION_DEPENDS_ON],
];

const reactNodeToString = (node: ReactNode | null | undefined): string => {
  if (node === null || node === undefined) {
    return '';
  }
  if (typeof node === 'string') {
    return node;
  }
  if (Array.isArray(node)) {
    return node.map(reactNodeToString).join(' ');
  }
  if (isValidElement(node)) {
    return reactNodeToString(node.props.children);
  }
  return '';
};

const toastStatusToSeverity = (message: ToastApiMessage) => {
  switch (message.status ?? 'success') {
    case 'warning':
      return 'warning';
    case 'danger':
      return 'error';
    default:
      return 'info';
  }
};

export const apis: AnyApiFactory[] = [
  createApiFactory({
    api: signalApiRef,
    deps: {},
    factory: () => ({
      subscribe() {
        return { unsubscribe() {} };
      },
    }),
  }),
  createApiFactory({
    api: toastApiRef,
    deps: { alertApi: alertApiRef },
    factory: ({ alertApi }) => ({
      post(toast: ToastApiMessage) {
        alertApi.post({
          message: reactNodeToString(toast.title),
          severity: toastStatusToSeverity(toast),
          display: toast.timeout === undefined ? 'permanent' : 'transient',
        });

        return {
          close: () => {},
        };
      },
    }),
  }),
  createApiFactory({
    api: scmIntegrationsApiRef,
    deps: { configApi: configApiRef },
    factory: ({ configApi }) => ScmIntegrationsApi.fromConfig(configApi),
  }),
  ScmAuth.createDefaultApiFactory(),
  createApiFactory({
    api: catalogGraphApiRef,
    deps: {},
    factory: () =>
      new DefaultCatalogGraphApi({
        // Required when passing any options: partial object does not merge with ctor defaults.
        defaultRelationTypes: { exclude: [] },
        knownRelations: [
          ...ALL_RELATIONS,
          'producesTo',
          'producedBy',
          'consumesFrom',
          'consumedBy',
        ],
        knownRelationPairs: [
          ...DEPENDENCY_DIRECTION_RELATION_PAIRS,
          ...ALL_RELATION_PAIRS,
          ['producesTo', 'producedBy'],
          ['consumedBy', 'consumesFrom'],
        ],
      }),
  }),
];
