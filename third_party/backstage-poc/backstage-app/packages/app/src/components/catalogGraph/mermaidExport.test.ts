import { Entity } from '@backstage/catalog-model';
import { Direction } from '@backstage/plugin-catalog-graph';
import { buildDisplayedGraphEdges } from './displayedGraphEdges';
import {
  buildMermaidFlowchart,
  formatMermaidEdge,
  formatMermaidNode,
  getGraphNodeLabelLines,
  pickForwardRelationName,
  toMermaidNodeId,
} from './mermaidExport';

const component: Entity = {
  apiVersion: 'backstage.io/v1alpha1',
  kind: 'Component',
  metadata: {
    name: 'orders-api',
    namespace: 'default',
    title: 'Orders API',
    annotations: {
      'demo.example.com/medallion-layer': 'gold',
      'demo.example.com/datasource': 'kafka',
    },
  },
  spec: {
    type: 'service',
    owner: 'platform',
    system: 'commerce',
  },
  relations: [
    { type: 'dependsOn', targetRef: 'resource:default/orders-db' },
  ],
};

const resource: Entity = {
  apiVersion: 'backstage.io/v1alpha1',
  kind: 'Resource',
  metadata: {
    name: 'orders-db',
    namespace: 'default',
    title: 'Orders DB',
  },
  spec: {
    type: 'database',
  },
  relations: [],
};

const silverUnifier: Entity = {
  apiVersion: 'backstage.io/v1alpha1',
  kind: 'Component',
  metadata: {
    name: 'silver-unifier',
    namespace: 'default',
    title: 'silver-unifier',
  },
  spec: { type: 'spark-structured-stream' },
  relations: [
    { type: 'consumesFrom', targetRef: 'resource:default/bronze-topic' },
    { type: 'producesTo', targetRef: 'resource:default/silver-topic' },
  ],
};

const bronzeTopic: Entity = {
  apiVersion: 'backstage.io/v1alpha1',
  kind: 'Resource',
  metadata: { name: 'bronze-topic', namespace: 'default' },
  spec: { type: 'kafka-topic' },
  relations: [
    { type: 'consumedBy', targetRef: 'component:default/silver-unifier' },
  ],
};

const silverTopic: Entity = {
  apiVersion: 'backstage.io/v1alpha1',
  kind: 'Resource',
  metadata: { name: 'silver-topic', namespace: 'default' },
  spec: { type: 'kafka-topic' },
  relations: [
    { type: 'producedBy', targetRef: 'component:default/silver-unifier' },
  ],
};

describe('mermaidExport', () => {
  it('builds label lines from entity metadata', () => {
    expect(getGraphNodeLabelLines(component)).toEqual([
      '🥇 Orders API',
      'System: commerce - Group: platform',
      'Type: service',
      'Datasource: kafka',
    ]);
  });

  it('maps entity refs to mermaid-safe node ids', () => {
    expect(toMermaidNodeId('component:default/orders-api')).toBe(
      'component_default_orders-api',
    );
  });

  it('formats nodes with kind-specific shapes', () => {
    expect(formatMermaidNode('component:default/orders-api', component)).toContain(
      '%% component:default/orders-api',
    );
    expect(formatMermaidNode('component:default/orders-api', component)).toContain(
      'component_default_orders-api(["🥇 Orders API<br>System: commerce - Group: platform<br>Type: service<br>Datasource: kafka"])',
    );
    expect(formatMermaidNode('resource:default/orders-db', resource)).toContain(
      'resource_default_orders-db["Orders DB<br>Type: database"]',
    );
  });

  it('formats edges with relation labels', () => {
    const entities = {
      'component:default/orders-api': component,
      'resource:default/orders-db': resource,
    };

    expect(
      formatMermaidEdge(
        {
          from: 'component:default/orders-api',
          to: 'resource:default/orders-db',
          relations: ['dependsOn'],
        },
        entities,
      ),
    ).toBe(
      '  component_default_orders-api -->|"dependsOn"| resource_default_orders-db',
    );
  });

  it('picks the forward relation name for merged pairs', () => {
    const entities = {
      'component:default/silver-unifier': silverUnifier,
      'resource:default/bronze-topic': bronzeTopic,
      'resource:default/silver-topic': silverTopic,
    };

    expect(
      pickForwardRelationName(
        {
          from: 'resource:default/bronze-topic',
          to: 'component:default/silver-unifier',
          relations: ['consumedBy', 'consumesFrom'],
        },
        entities,
      ),
    ).toBe('consumedBy');

    expect(
      pickForwardRelationName(
        {
          from: 'component:default/silver-unifier',
          to: 'resource:default/silver-topic',
          relations: ['producesTo', 'producedBy'],
        },
        entities,
      ),
    ).toBe('producesTo');

    expect(
      formatMermaidEdge(
        {
          from: 'resource:default/bronze-topic',
          to: 'component:default/silver-unifier',
          relations: ['consumedBy', 'consumesFrom'],
        },
        entities,
      ),
    ).toContain('-->|"consumedBy"|');

    expect(
      formatMermaidEdge(
        {
          from: 'component:default/silver-unifier',
          to: 'resource:default/silver-topic',
          relations: ['producesTo', 'producedBy'],
        },
        entities,
      ),
    ).toContain('-->|"producesTo"|');
  });

  it('builds a full flowchart from displayed graph data', () => {
    const entities = {
      'component:default/orders-api': component,
      'resource:default/orders-db': resource,
    };
    const edges = buildDisplayedGraphEdges({
      rootEntityRefs: ['component:default/orders-api'],
      entities,
      includeRelation: () => true,
      mergeRelations: true,
      unidirectional: true,
    });

    const diagram = buildMermaidFlowchart({
      direction: Direction.LEFT_RIGHT,
      entities,
      edges,
    });

    expect(diagram).toMatch(/^flowchart LR/);
    expect(diagram).toContain('%% nodes');
    expect(diagram).toContain('%% edges');
    expect(diagram).toContain('%% component:default/orders-api');
    expect(diagram).toContain('component_default_orders-api -->|"dependsOn"|');
  });
});
