/*
 * Translate displayed catalog graph nodes and edges into Mermaid flowchart text.
 */
import { Entity, stringifyEntityRef } from '@backstage/catalog-model';
import type { Direction } from '@backstage/plugin-catalog-graph';
import type { GraphEdge } from './displayedGraphEdges';

type NodeOutlineStyle = 'rounded' | 'square' | 'bookmark';

function nodeOutlineForKind(kind: string | undefined): NodeOutlineStyle {
  switch ((kind ?? '').toLowerCase()) {
    case 'component':
      return 'rounded';
    case 'resource':
    case 'api':
      return 'square';
    case 'system':
    case 'domain':
    case 'group':
      return 'bookmark';
    default:
      return 'rounded';
  }
}

/** Label lines shown in the graph node card (without presentation API). */
export function getGraphNodeLabelLines(entity: Entity): string[] {
  const displayTitle =
    entity.metadata?.title ??
    entity.metadata?.name ??
    stringifyEntityRef(entity);

  const spec = entity.spec as
    | { owner?: string; system?: string; type?: string }
    | undefined;
  const group = spec?.owner;
  const system = spec?.system;
  const type = spec?.type;

  const annotations = entity.metadata?.annotations ?? {};
  const medallionLayerRaw = annotations['demo.example.com/medallion-layer'];
  const medallionLayer = medallionLayerRaw?.toLowerCase();
  const layerPrefix =
    medallionLayer === 'bronze'
      ? '🥉 '
      : medallionLayer === 'silver'
        ? '🥈 '
        : medallionLayer === 'gold'
          ? '🥇 '
          : '';
  const datasource = annotations['demo.example.com/datasource'];

  const systemGroupParts = [
    system && `System: ${system}`,
    group && `Group: ${group}`,
  ].filter(Boolean) as string[];
  const systemGroupLine =
    systemGroupParts.length > 0 ? systemGroupParts.join(' - ') : null;
  const typeLine = type ? `Type: ${type}` : null;
  const datasourceLine = datasource ? `Datasource: ${datasource}` : null;

  const metaLines = [systemGroupLine, typeLine, datasourceLine].filter(
    Boolean,
  ) as string[];

  return [`${layerPrefix}${displayTitle}`, ...metaLines];
}

export function escapeMermaidText(text: string): string {
  return text.replace(/"/g, '#quot;');
}

/**
 * Mermaid flowchart node ids must be alphanumeric/underscore-safe.
 * Colons are NOT fine: `component:default:cart-service` is parsed as node
 * `component` only (preview collapses to api / component / resource kinds).
 * Map entity refs by replacing `/` and `:` with `_`.
 */
export function toMermaidNodeId(entityRef: string): string {
  return entityRef.replace(/[/:]/g, '_');
}

export function formatMermaidNode(entityRef: string, entity: Entity): string {
  const id = toMermaidNodeId(entityRef);
  const label = escapeMermaidText(getGraphNodeLabelLines(entity).join('<br>'));
  const outline = nodeOutlineForKind(entity.kind);

  const nodeLine = (() => {
    switch (outline) {
      case 'rounded':
        return `  ${id}(["${label}"])`;
      case 'square':
        return `  ${id}["${label}"]`;
      case 'bookmark':
        return `  ${id}[["${label}"]]`;
      default:
        return `  ${id}["${label}"]`;
    }
  })();

  return `  %% ${entityRef}\n${nodeLine}`;
}

/** Pick the relation name that matches edge direction (source → target). */
export function pickForwardRelationName(
  edge: GraphEdge,
  entities: Record<string, Entity>,
): string {
  const { from, to, relations } = edge;
  if (relations.length === 1) {
    return relations[0];
  }

  const forwardFromSource = entities[from]?.relations?.find(
    rel => rel.targetRef === to && relations.includes(rel.type),
  );
  if (forwardFromSource) {
    return forwardFromSource.type;
  }

  const inverseOnTarget = entities[to]?.relations?.find(
    rel => rel.targetRef === from && relations.includes(rel.type),
  );
  if (inverseOnTarget) {
    return relations.find(type => type !== inverseOnTarget.type) ?? relations[0];
  }

  return relations[0];
}

export function formatMermaidEdge(
  edge: GraphEdge,
  entities: Record<string, Entity>,
): string {
  const from = toMermaidNodeId(edge.from);
  const to = toMermaidNodeId(edge.to);
  const relationLabel = escapeMermaidText(
    pickForwardRelationName(edge, entities),
  );
  return `  ${from} -->|"${relationLabel}"| ${to}`;
}

export function buildMermaidFlowchart(options: {
  direction: Direction;
  entities: Record<string, Entity>;
  edges: GraphEdge[];
}): string {
  const { direction, entities, edges } = options;

  const nodeLines = Object.entries(entities)
    .sort(([leftRef], [rightRef]) => leftRef.localeCompare(rightRef))
    .map(([entityRef, entity]) => formatMermaidNode(entityRef, entity));

  const edgeLines = [...edges]
    .sort((left, right) => {
      const leftKey = `${left.from}\0${left.to}\0${left.relations.join(',')}`;
      const rightKey = `${right.from}\0${right.to}\0${right.relations.join(',')}`;
      return leftKey.localeCompare(rightKey);
    })
    .map(edge => formatMermaidEdge(edge, entities));

  return [
    `flowchart ${direction}`,
    '',
    '  %% nodes',
    ...nodeLines,
    '',
    '  %% edges',
    ...edgeLines,
  ].join('\n');
}
