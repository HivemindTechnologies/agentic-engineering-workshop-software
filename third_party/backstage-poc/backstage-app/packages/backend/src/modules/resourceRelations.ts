/**
 * Custom catalog processor: symmetric relation pairs from Component spec.
 * Each pair is [specKey, outRelation, inRelation] → for each ref in spec[specKey]:
 *   emit (component → resource) as outRelation, (resource → component) as inRelation.
 * Also emits partOf/hasPart from spec.subcomponentOf (or spec.partOf) per descriptor format.
 * @see https://backstage.io/docs/features/software-catalog/extending-the-model--old/#adding-a-new-relation-type
 * Uses @backstage/catalog-model parseEntityRef (transitive dep).
 */

import { createBackendModule } from '@backstage/backend-plugin-api';
import { catalogProcessingExtensionPoint } from '@backstage/plugin-catalog-node';
import {
  CatalogProcessor,
  CatalogProcessorEmit,
  CatalogProcessorCache,
  processingResult,
} from '@backstage/plugin-catalog-node';
import type { LocationSpec } from '@backstage/plugin-catalog-common';
import { parseEntityRef } from '@backstage/catalog-model';
import type { Entity, CompoundEntityRef } from '@backstage/catalog-model';

/** [specKey, outRelation, inRelation] for each symmetric pair (target refs use defaultKind: resource) */
const RELATION_PAIRS: Array<[string, string, string]> = [
  ['producesTo', 'producesTo', 'producedBy'],
  ['consumesFrom', 'consumesFrom', 'consumedBy'],
];

/**
 * partOf / hasPart: component parent (subcomponent) relation.
 * Per descriptor format (spec.subcomponentOf) and well-known relations (partOf, hasPart).
 * @see https://backstage.io/docs/features/software-catalog/descriptor-format (Kind: Component, spec.subcomponentOf)
 * @see https://backstage.io/docs/features/software-catalog/well-known-relations (partOf and hasPart)
 * Supports both spec.subcomponentOf (documented) and spec.partOf (alias) for compatibility.
 */
const PART_OF_SPEC_KEYS = ['subcomponentOf', 'partOf'] as const;
const PART_OF_RELATIONS: [string, string] = ['partOf', 'hasPart'];

function createResourceRelationsProcessor(): CatalogProcessor {
  return {
    getProcessorName(): string {
      return 'ResourceRelationsProcessor';
    },
    async postProcessEntity(
      entity: Entity,
      _location: LocationSpec,
      emit: CatalogProcessorEmit,
      _cache: CatalogProcessorCache,
    ): Promise<Entity> {
      if (entity.kind !== 'Component') return entity;
      const spec = entity.spec as Record<string, unknown> | undefined;
      if (!spec) return entity;

      const sourceRef: CompoundEntityRef = {
        kind: entity.kind,
        namespace: entity.metadata?.namespace ?? 'default',
        name: entity.metadata?.name ?? '',
      };

      for (const [specKey, outRelation, inRelation] of RELATION_PAIRS) {
        const refs = spec[specKey];
        if (!Array.isArray(refs) || refs.length === 0) continue;
        for (const ref of refs) {
          if (typeof ref !== 'string') continue;
          try {
            const targetRef = parseEntityRef(ref, { defaultKind: 'resource' });
            emit(processingResult.relation({ source: sourceRef, type: outRelation, target: targetRef }));
            emit(processingResult.relation({ source: targetRef, type: inRelation, target: sourceRef }));
          } catch {
            /* skip invalid ref */
          }
        }
      }

      // partOf / hasPart: emit both directions so "Has subcomponents" card shows children (hasPart from parent)
      const [outRelation, inRelation] = PART_OF_RELATIONS;
      for (const specKey of PART_OF_SPEC_KEYS) {
        const raw = spec[specKey];
        let refs: unknown[];
        if (Array.isArray(raw)) refs = raw;
        else if (raw !== undefined && raw !== null) refs = [raw];
        else refs = [];
        for (const ref of refs) {
          if (typeof ref !== 'string') continue;
          try {
            const targetRef = parseEntityRef(ref, { defaultKind: 'component' });
            emit(processingResult.relation({ source: sourceRef, type: outRelation, target: targetRef }));
            emit(processingResult.relation({ source: targetRef, type: inRelation, target: sourceRef }));
          } catch {
            /* skip invalid ref */
          }
        }
      }
      return entity;
    },
  };
}

const catalogModuleResourceRelations = createBackendModule({
  pluginId: 'catalog',
  moduleId: 'resource-relations',
  register(reg) {
    reg.registerInit({
      deps: { catalog: catalogProcessingExtensionPoint },
      async init({ catalog }) {
        catalog.addProcessor(createResourceRelationsProcessor());
      },
    });
  },
});

export default catalogModuleResourceRelations;
