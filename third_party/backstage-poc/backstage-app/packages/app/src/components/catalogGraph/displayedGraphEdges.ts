/*
 * Build the set of edges shown in the catalog graph, mirroring
 * @backstage/plugin-catalog-graph graph construction.
 */
import { Entity } from '@backstage/catalog-model';
import type { RelationPairs } from '@backstage/plugin-catalog-graph';

export type GraphEdge = {
  from: string;
  to: string;
  relations: string[];
  distance?: number;
};

type BuildGraphEdgesOptions = {
  rootEntityRefs: string[];
  entities: Record<string, Entity>;
  includeRelation: (type: string) => boolean;
  kinds?: string[];
  mergeRelations?: boolean;
  relationPairs?: RelationPairs;
  unidirectional?: boolean;
};

function concatRelations(a: string[], b: string[]): string[] {
  return Array.from(new Set([...a, ...b]));
}

function buildGraph({
  rootEntityRefs,
  entities,
  includeRelation,
  kinds,
  mergeRelations = true,
  relationPairs = [],
  unidirectional = true,
}: BuildGraphEdgesOptions): GraphEdge[] {
  const edges: GraphEdge[] = [];
  const visitedNodes = new Set<string>();
  const nodeQueue = [...rootEntityRefs];

  const hasEdge = (fromRef: string, toRef: string, relation: string[]) =>
    edges.some(
      edge =>
        fromRef === edge.from &&
        toRef === edge.to &&
        edge.relations.some(
          rel => rel[0] === relation[0] && rel[1] === relation[1],
        ),
    );

  while (nodeQueue.length > 0) {
    const entityRef = nodeQueue.pop()!;
    const entity = entities[entityRef];
    visitedNodes.add(entityRef);

    if (entity) {
      entity.relations?.forEach(rel => {
        if (!entities[rel.targetRef]) {
          return;
        }
        if (!includeRelation(rel.type)) {
          return;
        }
        if (
          kinds &&
          !kinds.some(kind =>
            rel.targetRef.startsWith(`${kind.toLocaleLowerCase('en-US')}:`),
          )
        ) {
          return;
        }

        if (mergeRelations) {
          const pair =
            relationPairs.find(([left, right]) => left === rel.type || right === rel.type) ??
            [rel.type];
          const [left] = pair;
          const from = left === rel.type ? entityRef : rel.targetRef;
          const to = left === rel.type ? rel.targetRef : entityRef;
          if (!unidirectional || !hasEdge(from, to, pair)) {
            edges.push({ from, to, relations: pair });
          }
        } else if (!unidirectional || !hasEdge(entityRef, rel.targetRef, [rel.type])) {
          edges.push({
            from: entityRef,
            to: rel.targetRef,
            relations: [rel.type],
          });
        }

        if (!visitedNodes.has(rel.targetRef)) {
          nodeQueue.push(rel.targetRef);
          visitedNodes.add(rel.targetRef);
        }

        if (unidirectional) {
          const findIndex = edges.findIndex(
            edge =>
              entityRef === edge.from &&
              rel.targetRef === edge.to &&
              !edge.relations.includes(rel.type),
          );
          if (findIndex >= 0) {
            if (mergeRelations) {
              const pair =
                relationPairs.find(
                  ([left, right]) => left === rel.type || right === rel.type,
                ) ?? [rel.type];
              edges[findIndex].relations = concatRelations(
                edges[findIndex].relations,
                pair,
              );
            } else {
              edges[findIndex].relations = concatRelations(
                edges[findIndex].relations,
                [rel.type],
              );
            }
          }
        }
      });
    }
  }

  return edges;
}

function reduceEdges(edges: GraphEdge[]): GraphEdge[] {
  return edges.reduce<GraphEdge[]>((previousEdges, currentEdge) => {
    const indexFound = previousEdges.findIndex(
      previousEdge =>
        previousEdge.from === currentEdge.from &&
        previousEdge.to === currentEdge.to,
    );
    if (indexFound >= 0) {
      previousEdges[indexFound] = {
        ...previousEdges[indexFound],
        relations: concatRelations(
          previousEdges[indexFound].relations,
          currentEdge.relations,
        ),
      };
      return previousEdges;
    }
    return [...previousEdges, currentEdge];
  }, []);
}

function setDistances(
  edges: GraphEdge[],
  rootEntityRefs: string[],
  nodeDistances: Map<string, number>,
): void {
  const edgeMap = new Map<string, GraphEdge[]>();
  edges.forEach(edge => {
    const fromEdges = edgeMap.get(edge.from) ?? [];
    fromEdges.push(edge);
    edgeMap.set(edge.from, fromEdges);
    const toEdges = edgeMap.get(edge.to) ?? [];
    toEdges.push(edge);
    edgeMap.set(edge.to, toEdges);
  });

  rootEntityRefs.forEach(rootEntityRef => {
    nodeDistances.set(rootEntityRef, 0);
  });

  const visitedNodes = new Set(rootEntityRefs);
  let currentNodes = rootEntityRefs;
  let distance = 0;

  while (currentNodes.length > 0) {
    const thisDistance = ++distance;
    const nextNodes: string[] = [];
    currentNodes.forEach(node => {
      edgeMap.get(node)?.forEach(edge => {
        edge.distance ??= thisDistance;
        nextNodes.push(edge.from, edge.to);
      });
    });
    currentNodes.forEach(node => visitedNodes.add(node));
    currentNodes = Array.from(new Set(nextNodes)).filter(node => !visitedNodes.has(node));
  }
}

function stripDistantEdges(edges: GraphEdge[]): GraphEdge[] {
  const entityEdges = new Map<string, GraphEdge[]>();
  edges.forEach(edge => {
    const fromEdges = entityEdges.get(edge.from) ?? [];
    fromEdges.push(edge);
    entityEdges.set(edge.from, fromEdges);
    const toEdges = entityEdges.get(edge.to) ?? [];
    toEdges.push(edge);
    entityEdges.set(edge.to, toEdges);
  });

  return edges.filter(edge => {
    const fromEdges =
      entityEdges
        .get(edge.from)
        ?.filter(
          fromEdge =>
            !(fromEdge.from === edge.from && fromEdge.to === edge.to) &&
            !(fromEdge.from === edge.to && fromEdge.to === edge.from),
        ) ?? [];
    const toEdges =
      entityEdges
        .get(edge.to)
        ?.filter(
          toEdge =>
            !(toEdge.from === edge.from && toEdge.to === edge.to) &&
            !(toEdge.from === edge.to && toEdge.to === edge.from),
        ) ?? [];

    if (fromEdges.length === 0 || toEdges.length === 0) {
      return true;
    }

    const shorterFrom = fromEdges.some(
      fromEdge => (fromEdge.distance ?? 0) < (edge.distance ?? 0),
    );
    const shorterTo = toEdges.some(
      toEdge => (toEdge.distance ?? 0) < (edge.distance ?? 0),
    );

    return !(shorterFrom && shorterTo);
  });
}

function mergeRelationEdges(edges: GraphEdge[]): GraphEdge[] {
  const mergedEdges = new Map<string, GraphEdge>();
  edges.forEach(edge => {
    const keyForward = `${edge.from}-${edge.to}`;
    const keyBackward = `${edge.to}-${edge.from}`;
    const edgeForward = mergedEdges.get(keyForward);
    const edgeBackward = mergedEdges.get(keyBackward);
    if (edgeForward) {
      edgeForward.relations = concatRelations(edgeForward.relations, edge.relations);
    } else if (edgeBackward) {
      edgeBackward.relations = concatRelations(edgeBackward.relations, edge.relations);
    } else {
      mergedEdges.set(keyForward, { ...edge });
    }
  });
  return Array.from(mergedEdges.values());
}

function orderForward(edges: GraphEdge[], rootEntityRefs: string[]): void {
  const entityEdges = new Map<string, GraphEdge[]>();
  edges.forEach(edge => {
    const fromEdges = entityEdges.get(edge.from) ?? [];
    fromEdges.push(edge);
    entityEdges.set(edge.from, fromEdges);
    const toEdges = entityEdges.get(edge.to) ?? [];
    toEdges.push(edge);
    entityEdges.set(edge.to, toEdges);
  });

  const visitedNodes = new Set<string>();
  for (const rootEntityRef of rootEntityRefs) {
    let currentNodes = [rootEntityRef].filter(node => !visitedNodes.has(node));
    while (currentNodes.length > 0) {
      currentNodes.forEach(node => visitedNodes.add(node));
      const nextNodes: string[] = [];
      currentNodes.forEach(node => {
        entityEdges.get(node)?.forEach(edge => {
          if (edge.to === node && !visitedNodes.has(edge.from)) {
            const { from, to } = edge;
            edge.from = to;
            edge.to = from;
            edge.relations.reverse();
          }
          nextNodes.push(edge.from, edge.to);
        });
      });
      currentNodes = Array.from(new Set(nextNodes)).filter(node => !visitedNodes.has(node));
    }
  }
}

function removeBackwardEdges(edges: GraphEdge[]): void {
  edges.forEach(edge => {
    if (edge.relations.length > 1) {
      edge.relations = edge.relations.slice(0, 1);
    }
  });
}

/** Returns edges for the currently displayed catalog graph. */
export function buildDisplayedGraphEdges(options: BuildGraphEdgesOptions): GraphEdge[] {
  const {
    rootEntityRefs,
    mergeRelations = true,
    unidirectional = true,
  } = options;

  let edges = buildGraph(options);
  edges = reduceEdges(edges);

  const nodeDistances = new Map<string, number>();
  setDistances(edges, rootEntityRefs, nodeDistances);

  if (unidirectional) {
    edges = stripDistantEdges(edges);
  }
  if (mergeRelations || unidirectional) {
    edges = mergeRelationEdges(edges);
  }
  if (unidirectional && !mergeRelations) {
    orderForward(edges, rootEntityRefs);
    removeBackwardEdges(edges);
  }

  return edges;
}
