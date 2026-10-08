/*
 * Copyright 2025 The Backstage Authors
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * See the License for the specific language governing permissions and limitations.
 */
import { useCallback, useMemo } from 'react';
import { useApi } from '@backstage/core-plugin-api';
import {
  catalogGraphApiRef,
  type RelationPairs,
} from '@backstage/plugin-catalog-graph';

export interface UseRelationsOptions {
  relations?: string[];
  relationPairs?: RelationPairs;
}

export interface UseRelationsResult {
  relations: string[];
  relationPairs: RelationPairs;
  defaultRelations: string[];
  relationsToInclude: string[];
  includeRelation: (type: string) => boolean;
}

export function useRelations(
  opts: UseRelationsOptions = {},
): UseRelationsResult {
  const { knownRelations, knownRelationPairs, defaultRelations } =
    useApi(catalogGraphApiRef);

  const relations = opts.relations ?? knownRelations;
  const relationPairs = opts.relationPairs ?? knownRelationPairs;
  const relationsToInclude = opts.relations ?? defaultRelations;

  const includeRelation = useCallback(
    (type: string) => relationsToInclude.includes(type),
    [relationsToInclude],
  );

  return useMemo(
    () => ({
      relations,
      relationPairs,
      defaultRelations,
      relationsToInclude,
      includeRelation,
    }),
    [
      relations,
      relationPairs,
      defaultRelations,
      relationsToInclude,
      includeRelation,
    ],
  );
}
