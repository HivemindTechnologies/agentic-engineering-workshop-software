/*
 * Copyright 2021 The Backstage Authors
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * See the License for the specific language governing permissions and limitations.
 */
import {
  CompoundEntityRef,
  parseEntityRef,
  stringifyEntityRef,
} from '@backstage/catalog-model';
import { Direction } from '@backstage/plugin-catalog-graph';
import qs from 'qs';
import {
  Dispatch,
  DispatchWithoutAction,
  useCallback,
  useEffect,
  useMemo,
  useState,
} from 'react';
import { useLocation, useNavigate } from 'react-router-dom';

const DEFAULT_MAX_DEPTH = 1;
const APIS_RESOURCES_COMPONENTS_KINDS = ['api', 'resource', 'component'];

export type CatalogGraphPageValue = {
  rootEntityNames: CompoundEntityRef[];
  setRootEntityNames: (value: CompoundEntityRef[]) => void;
  maxDepth: number;
  setMaxDepth: Dispatch<React.SetStateAction<number>>;
  selectedRelations: string[] | undefined;
  setSelectedRelations: Dispatch<React.SetStateAction<string[] | undefined>>;
  selectedKinds: string[] | undefined;
  setSelectedKinds: Dispatch<React.SetStateAction<string[] | undefined>>;
  unidirectional: boolean;
  setUnidirectional: Dispatch<React.SetStateAction<boolean>>;
  mergeRelations: boolean;
  setMergeRelations: Dispatch<React.SetStateAction<boolean>>;
  direction: Direction;
  setDirection: Dispatch<React.SetStateAction<Direction>>;
  curve: 'curveStepBefore' | 'curveMonotoneX';
  setCurve: Dispatch<
    React.SetStateAction<'curveStepBefore' | 'curveMonotoneX'>
  >;
  showFilters: boolean;
  toggleShowFilters: DispatchWithoutAction;
  selectedEntityRefs: string[] | undefined;
  setSelectedEntityRefs: Dispatch<
    React.SetStateAction<string[] | undefined>
  >;
  selectedLayers: string[] | undefined;
  setSelectedLayers: Dispatch<React.SetStateAction<string[] | undefined>>;
  selectedDatasources: string[] | undefined;
  setSelectedDatasources: Dispatch<React.SetStateAction<string[] | undefined>>;
  /** Incremented when reset filters is used; use as key on graph to re-fit zoom */
  graphResetKey: number;
  resetFilters: () => void;
  applyApisResourcesComponentsFilter: () => void;
};

export function useCatalogGraphPage({
  initialState = {},
}: {
  initialState?: {
    selectedRelations?: string[] | undefined;
    selectedKinds?: string[] | undefined;
    rootEntityRefs?: string[];
    maxDepth?: number;
    unidirectional?: boolean;
    mergeRelations?: boolean;
    direction?: Direction;
    showFilters?: boolean;
    curve?: 'curveStepBefore' | 'curveMonotoneX';
    selectedEntityRefs?: string[] | undefined;
  };
}): CatalogGraphPageValue {
  const location = useLocation();
  const navigate = useNavigate();

  const query = useMemo(
    () =>
      (qs.parse(location.search, {
        arrayLimit: 10000,
        ignoreQueryPrefix: true,
      }) || {}) as {
        selectedRelations?: string[] | string;
        selectedKinds?: string[] | string;
        rootEntityRefs?: string[] | string;
        maxDepth?: string[] | string;
        unidirectional?: string[] | string;
        mergeRelations?: string[] | string;
        direction?: string[] | Direction;
        showFilters?: string[] | string;
        curve?: string[] | 'curveStepBefore' | 'curveMonotoneX';
        selectedRefs?: string[] | string;
        selectedLayers?: string[] | string;
        selectedDatasources?: string[] | string;
      },
    [location.search],
  );

  const rootEntityNames = useMemo(
    () =>
      (Array.isArray(query.rootEntityRefs)
        ? query.rootEntityRefs
        : initialState?.rootEntityRefs ?? []
      ).map(r => parseEntityRef(r)),
    [initialState?.rootEntityRefs, query.rootEntityRefs],
  );

  const setRootEntityNames = useCallback(
    (value: CompoundEntityRef[]) => {
      const areSame =
        rootEntityNames.length === value.length &&
        rootEntityNames.every(
          (r, i) => stringifyEntityRef(r) === stringifyEntityRef(value[i]),
        );

      if (areSame) {
        return;
      }

      const newSearch = qs.stringify(
        {
          ...query,
          rootEntityRefs: value.map(r => stringifyEntityRef(r)),
        },
        { arrayFormat: 'brackets', addQueryPrefix: true },
      );

      navigate(newSearch);
    },
    [rootEntityNames, navigate, query],
  );

  const [maxDepth, setMaxDepth] = useState<number>(() =>
    typeof query.maxDepth === 'string'
      ? parseMaxDepth(query.maxDepth)
      : initialState?.maxDepth ?? Number.POSITIVE_INFINITY,
  );

  const [selectedRelations, setSelectedRelations] = useState<
    string[] | undefined
  >(() =>
    Array.isArray(query.selectedRelations)
      ? query.selectedRelations
      : initialState?.selectedRelations,
  );

  const [selectedKinds, setSelectedKinds] = useState<string[] | undefined>(
    () =>
      (Array.isArray(query.selectedKinds)
        ? query.selectedKinds
        : initialState?.selectedKinds
      )?.map(k => k.toLocaleLowerCase('en-US')),
  );

  const [unidirectional, setUnidirectional] = useState<boolean>(() =>
    typeof query.unidirectional === 'string'
      ? query.unidirectional === 'true'
      : initialState?.unidirectional ?? true,
  );

  const [mergeRelations, setMergeRelations] = useState<boolean>(() =>
    typeof query.mergeRelations === 'string'
      ? query.mergeRelations === 'true'
      : initialState?.mergeRelations ?? true,
  );

  const [direction, setDirection] = useState<Direction>(() =>
    typeof query.direction === 'string'
      ? query.direction
      : initialState?.direction ?? Direction.LEFT_RIGHT,
  );

  const [curve, setCurve] = useState<'curveStepBefore' | 'curveMonotoneX'>(() =>
    typeof query.curve === 'string'
      ? query.curve
      : initialState?.curve ?? 'curveMonotoneX',
  );

  const [showFilters, setShowFilters] = useState<boolean>(() =>
    typeof query.showFilters === 'string'
      ? query.showFilters === 'true'
      : initialState?.showFilters ?? true,
  );

  const [selectedEntityRefs, setSelectedEntityRefs] = useState<
    string[] | undefined
  >(() =>
    Array.isArray(query.selectedRefs)
      ? query.selectedRefs
      : initialState?.selectedEntityRefs,
  );

  const [selectedLayers, setSelectedLayers] = useState<string[] | undefined>(
    () =>
      (Array.isArray(query.selectedLayers)
        ? query.selectedLayers
        : undefined)?.map(x => x.toLocaleLowerCase('en-US')),
  );

  const [selectedDatasources, setSelectedDatasources] = useState<
    string[] | undefined
  >(() =>
    (Array.isArray(query.selectedDatasources)
      ? query.selectedDatasources
      : undefined)?.map(x => x.toLocaleLowerCase('en-US')),
  );

  const [graphResetKey, setGraphResetKey] = useState(0);

  const toggleShowFilters = useCallback(() => setShowFilters(s => !s), []);

  const resetFilters = useCallback(() => {
    setMaxDepth(DEFAULT_MAX_DEPTH);
    setSelectedKinds(undefined);
    setSelectedRelations(undefined);
    setSelectedEntityRefs(undefined);
    setSelectedLayers(undefined);
    setSelectedDatasources(undefined);
    setUnidirectional(true);
    setMergeRelations(true);
    setDirection(Direction.LEFT_RIGHT);
    setCurve('curveMonotoneX');
    setGraphResetKey(k => k + 1);
  }, [
    setMaxDepth,
    setSelectedKinds,
    setSelectedRelations,
    setSelectedEntityRefs,
    setSelectedLayers,
    setSelectedDatasources,
    setUnidirectional,
    setMergeRelations,
    setDirection,
    setCurve,
  ]);

  const applyApisResourcesComponentsFilter = useCallback(() => {
    setSelectedKinds(APIS_RESOURCES_COMPONENTS_KINDS);
    setSelectedEntityRefs(undefined);
    setGraphResetKey(k => k + 1);
  }, [setSelectedKinds, setSelectedEntityRefs]);

  useEffect(() => {
    const newParams = qs.stringify(
      {
        rootEntityRefs: rootEntityNames.map(stringifyEntityRef),
        maxDepth: isFinite(maxDepth) ? maxDepth : '∞',
        selectedKinds,
        selectedRelations,
        selectedLayers,
        selectedDatasources,
        unidirectional,
        mergeRelations,
        direction,
        showFilters,
        curve,
        selectedRefs: selectedEntityRefs,
      },
      { arrayFormat: 'brackets', addQueryPrefix: true },
    );

    if (newParams === location.search) {
      return;
    }
    navigate(newParams, { replace: true });
  }, [
    maxDepth,
    curve,
    selectedKinds,
    selectedRelations,
    selectedEntityRefs,
    selectedLayers,
    selectedDatasources,
    unidirectional,
    mergeRelations,
    direction,
    showFilters,
    rootEntityNames,
    navigate,
    location.search,
  ]);

  return {
    rootEntityNames,
    setRootEntityNames,
    maxDepth,
    setMaxDepth,
    selectedRelations,
    setSelectedRelations,
    selectedKinds,
    setSelectedKinds,
    unidirectional,
    setUnidirectional,
    mergeRelations,
    setMergeRelations,
    direction,
    setDirection,
    curve,
    setCurve,
    showFilters,
    toggleShowFilters,
    selectedEntityRefs,
    setSelectedEntityRefs,
    selectedLayers,
    setSelectedLayers,
    selectedDatasources,
    setSelectedDatasources,
    graphResetKey,
    resetFilters,
    applyApisResourcesComponentsFilter,
  };
}

function parseMaxDepth(value: string): number {
  return value === '∞' ? Number.POSITIVE_INFINITY : Number(value);
}
