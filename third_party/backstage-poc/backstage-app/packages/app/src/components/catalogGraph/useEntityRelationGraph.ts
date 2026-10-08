/*
 * Copyright 2021 The Backstage Authors
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * See the License for the specific language governing permissions and limitations.
 */
import { Entity } from '@backstage/catalog-model';
import { useEffect, useMemo } from 'react';
import { pickBy } from 'lodash';
import { useEntityStore } from './useEntityStore';
import { useRelations } from './useRelations';

/**
 * Discover the graph of entities connected by relations.
 * Entity filter is applied only when building the displayed set (so filtering
 * by a non-root entity still shows that entity).
 */
export function useEntityRelationGraph({
  rootEntityRefs,
  filter: {
    maxDepth = Number.POSITIVE_INFINITY,
    relations,
    kinds,
    entityFilter,
  } = {},
}: {
  rootEntityRefs: string[];
  filter?: {
    maxDepth?: number;
    relations?: string[];
    kinds?: string[];
    entityFilter?: (entity: Entity) => boolean;
  };
}): {
  entities?: { [ref: string]: Entity };
  loading: boolean;
  error?: Error;
} {
  const { entities, loading, error, requestEntities } = useEntityStore();
  const { includeRelation } = useRelations({ relations });

  useEffect(() => {
    const expectedEntities = new Set([...rootEntityRefs]);
    const processedEntityRefs = new Set<string>();
    let nextDepthRefQueue = [...rootEntityRefs];
    let depth = 0;

    while (
      nextDepthRefQueue.length > 0 &&
      (!isFinite(maxDepth) || depth < maxDepth)
    ) {
      const entityRefQueue = nextDepthRefQueue;
      nextDepthRefQueue = [];

      while (entityRefQueue.length > 0) {
        const entityRef = entityRefQueue.shift()!;
        const entity = entities[entityRef];
        processedEntityRefs.add(entityRef);

        if (entity && entity.relations) {
          for (const rel of entity.relations) {
            if (
              includeRelation(rel.type) &&
              (!kinds ||
                kinds.some(kind =>
                  rel.targetRef.startsWith(
                    `${kind.toLocaleLowerCase('en-US')}:`,
                  ),
                ))
            ) {
              if (!processedEntityRefs.has(rel.targetRef)) {
                nextDepthRefQueue.push(rel.targetRef);
                expectedEntities.add(rel.targetRef);
              }
            }
          }
        }
      }
      ++depth;
    }
    requestEntities([...expectedEntities]);
  }, [
    entities,
    rootEntityRefs,
    maxDepth,
    includeRelation,
    kinds,
    requestEntities,
  ]);

  const filteredEntities = useMemo(() => {
    if (loading) return {};
    return entityFilter
      ? (pickBy(entities, (value: Entity) => entityFilter(value)) as {
          [ref: string]: Entity;
        })
      : entities;
  }, [loading, entities, entityFilter]);

  return {
    entities: filteredEntities,
    loading,
    error,
  };
}
