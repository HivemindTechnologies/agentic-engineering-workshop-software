/*
 * Copyright 2021 The Backstage Authors
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * See the License for the specific language governing permissions and limitations.
 */

import {
  Entity,
  parseEntityRef,
  stringifyEntityRef,
} from '@backstage/catalog-model';
import {
  Content,
  ContentHeader,
  Header,
  Page,
  SupportButton,
} from '@backstage/core-components';
import { useAnalytics, useRouteRef } from '@backstage/core-plugin-api';
import {
  entityRouteRef,
  humanizeEntityRef,
} from '@backstage/plugin-catalog-react';
import {
  EntityRelationsGraph,
  type EntityRelationsGraphProps,
  Direction,
  type EntityNode,
} from '@backstage/plugin-catalog-graph';
import { useEntityRelationGraph } from './useEntityRelationGraph';
import Box from '@material-ui/core/Box';
import Button from '@material-ui/core/Button';
import Grid from '@material-ui/core/Grid';
import Paper from '@material-ui/core/Paper';
import Typography from '@material-ui/core/Typography';
import { makeStyles } from '@material-ui/core/styles';
import CodeIcon from '@material-ui/icons/Code';
import FilterListIcon from '@material-ui/icons/FilterList';
import RestoreIcon from '@material-ui/icons/Restore';
import ZoomOutMap from '@material-ui/icons/ZoomOutMap';
import ToggleButton from '@material-ui/lab/ToggleButton';
import { MouseEvent, useCallback, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { catalogGraphTranslationRef } from './catalogGraphTranslation';
import { useTranslationRef } from '@backstage/frontend-plugin-api';
import { CurveFilter } from './CurveFilter';
import { CustomGraphNode } from './CustomGraphNode';
import { DatasourceFilter } from './DatasourceFilter';
import { DirectionFilter } from './DirectionFilter';
import { LayerFilter } from './LayerFilter';
import { MaxDepthFilter } from './MaxDepthFilter';
import { NameFilter } from './NameFilter';
import { SelectedKindsFilter } from './SelectedKindsFilter';
import { SelectedRelationsFilter } from './SelectedRelationsFilter';
import { SwitchFilter } from './SwitchFilter';
import { useCatalogGraphPage } from './useCatalogGraphPage';
import { buildDisplayedGraphEdges } from './displayedGraphEdges';
import { buildMermaidFlowchart } from './mermaidExport';
import { MermaidExportDialog } from './MermaidExportDialog';
import { useRelations } from './useRelations';

const useStyles = makeStyles(
  theme => ({
    content: {
      minHeight: 0,
    },
    container: {
      height: '100%',
      maxHeight: '100%',
      minHeight: 0,
    },
    fullHeight: {
      maxHeight: '100%',
      display: 'flex',
      minHeight: 0,
    },
    graphWrapper: {
      position: 'relative',
      flex: 1,
      minHeight: 0,
      display: 'flex',
    },
    graph: {
      flex: 1,
      minHeight: 0,
    },
    legend: {
      position: 'absolute',
      bottom: 0,
      right: 0,
      padding: theme.spacing(1),
      '& .icon': {
        verticalAlign: 'bottom',
      },
    },
    filters: {
      display: 'grid',
      gridGap: theme.spacing(1),
      gridAutoRows: 'auto',
      [theme.breakpoints.up('lg')]: {
        display: 'block',
      },
      [theme.breakpoints.only('md')]: {
        gridTemplateColumns: 'repeat(3, 1fr)',
      },
      [theme.breakpoints.only('sm')]: {
        gridTemplateColumns: 'repeat(2, 1fr)',
      },
      [theme.breakpoints.down('xs')]: {
        gridTemplateColumns: 'repeat(1, 1fr)',
      },
    },
  }),
  { name: 'CatalogGraphPage' },
);

export type CustomCatalogGraphPageProps = {
  initialState?: {
    selectedRelations?: string[];
    selectedKinds?: string[];
    rootEntityRefs?: string[];
    maxDepth?: number;
    unidirectional?: boolean;
    mergeRelations?: boolean;
    direction?: Direction;
    showFilters?: boolean;
    curve?: 'curveStepBefore' | 'curveMonotoneX';
    selectedEntityRefs?: string[] | undefined;
  };
} & Partial<EntityRelationsGraphProps>;

export const CustomCatalogGraphPage = (props: CustomCatalogGraphPageProps) => {
  const { relationPairs, initialState, entityFilter } = props;
  const { t } = useTranslationRef(catalogGraphTranslationRef);
  const navigate = useNavigate();
  const classes = useStyles();
  const catalogEntityRoute = useRouteRef(entityRouteRef);
  const {
    maxDepth,
    setMaxDepth,
    selectedKinds,
    setSelectedKinds,
    selectedRelations,
    setSelectedRelations,
    unidirectional,
    setUnidirectional,
    mergeRelations,
    setMergeRelations,
    direction,
    setDirection,
    curve,
    setCurve,
    rootEntityNames,
    setRootEntityNames,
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
  } = useCatalogGraphPage({ initialState });

  const [zoomResetKey, setZoomResetKey] = useState(0);
  const [mermaidExportOpen, setMermaidExportOpen] = useState(false);

  const handleResetZoom = useCallback(() => {
    setZoomResetKey(k => k + 1);
  }, []);

  const handleApplyApisResourcesComponentsFilter = useCallback(() => {
    applyApisResourcesComponentsFilter();
  }, [applyApisResourcesComponentsFilter]);

  const rootEntityRefs = useMemo(
    () => rootEntityNames.map(e => stringifyEntityRef(e)),
    [rootEntityNames],
  );

  const kindsForTraversal = useMemo(
    () =>
      selectedKinds && selectedKinds.length > 0 ? selectedKinds : undefined,
    [selectedKinds],
  );

  const { entities: graphEntities } = useEntityRelationGraph({
    rootEntityRefs,
    filter: {
      maxDepth,
      kinds: kindsForTraversal,
      relations:
        selectedRelations && selectedRelations.length > 0
          ? selectedRelations
          : undefined,
    },
  });

  const nameFilterOptions = useMemo(() => {
    if (!graphEntities) return [];
    const rootRefSet = new Set(rootEntityRefs);
    const entities = Object.values(graphEntities) as Entity[];
    return entities
      .filter((e: Entity) => e.metadata?.name)
      .filter((e: Entity) => !rootRefSet.has(stringifyEntityRef(e)))
      .map((e: Entity) => {
        const name = e.metadata!.name!;
        const ref = stringifyEntityRef(e);
        const label = `${name} (${e.kind})`;
        return { id: ref, label };
      })
      .sort((a, b) => a.label.localeCompare(b.label));
  }, [graphEntities, rootEntityRefs]);

  const layerOptions = useMemo(() => {
    if (!graphEntities) return [];
    const entities = Object.values(graphEntities) as Entity[];
    const layers = new Set<string>();
    for (const e of entities) {
      const layer = e.metadata?.annotations?.['demo.example.com/medallion-layer'];
      if (layer) layers.add(layer.toLowerCase());
    }
    return [...layers].sort();
  }, [graphEntities]);

  const datasourceOptions = useMemo(() => {
    if (!graphEntities) return [];
    const entities = Object.values(graphEntities) as Entity[];
    const datasources = new Set<string>();
    for (const e of entities) {
      const ds = e.metadata?.annotations?.['demo.example.com/datasource'];
      if (ds) datasources.add(ds.toLowerCase());
    }
    return [...datasources].sort();
  }, [graphEntities]);

  const nameFilterValue = useMemo(
    () =>
      selectedEntityRefs ?? nameFilterOptions.map(o => o.id),
    [selectedEntityRefs, nameFilterOptions],
  );

  const handleNameFilterChange = useCallback(
    (newRefs: string[] | undefined) => {
      if (
        newRefs === undefined ||
        newRefs.length === 0 ||
        newRefs.length === nameFilterOptions.length
      ) {
        setSelectedEntityRefs(undefined);
      } else {
        setSelectedEntityRefs(newRefs);
      }
    },
    [nameFilterOptions.length, setSelectedEntityRefs],
  );

  const onCloseNode = useCallback(
    (nodeId: string) => {
      handleNameFilterChange(nameFilterValue.filter(ref => ref !== nodeId));
    },
    [nameFilterValue, handleNameFilterChange],
  );

  const combinedEntityFilter = useMemo(() => {
    const rootRefSet = new Set(rootEntityRefs);
    const refSet =
      selectedEntityRefs && selectedEntityRefs.length > 0
        ? new Set(selectedEntityRefs)
        : null;
    const selectedLayerSet =
      selectedLayers && selectedLayers.length > 0 ? new Set(selectedLayers) : null;
    const selectedDatasourceSet =
      selectedDatasources && selectedDatasources.length > 0
        ? new Set(selectedDatasources)
        : null;

    const metadataPredicate = (entity: Entity) => {
      const layer = entity.metadata?.annotations?.['demo.example.com/medallion-layer'];
      const ds = entity.metadata?.annotations?.['demo.example.com/datasource'];
      const layerOk =
        !selectedLayerSet ||
        (layer !== undefined && selectedLayerSet.has(layer.toLowerCase()));
      const dsOk =
        !selectedDatasourceSet ||
        (ds !== undefined && selectedDatasourceSet.has(ds.toLowerCase()));
      return layerOk && dsOk;
    };

    const refPredicate = (entity: Entity) => {
      const ref = stringifyEntityRef(entity);
      if (rootRefSet.has(ref)) return true;
      if (!metadataPredicate(entity)) return false;
      return !refSet || refSet.has(ref);
    };
    if (entityFilter) {
      return (entity: Entity) => entityFilter(entity) && refPredicate(entity);
    }
    return refPredicate;
  }, [
    selectedEntityRefs,
    selectedLayers,
    selectedDatasources,
    entityFilter,
    rootEntityRefs,
  ]);

  const { includeRelation, relationPairs: resolvedRelationPairs } = useRelations({
    relations:
      selectedRelations && selectedRelations.length > 0
        ? selectedRelations
        : undefined,
    relationPairs,
  });

  const { entities: displayedEntities } = useEntityRelationGraph({
    rootEntityRefs,
    filter: {
      maxDepth,
      kinds: kindsForTraversal,
      relations:
        selectedRelations && selectedRelations.length > 0
          ? selectedRelations
          : undefined,
      entityFilter: combinedEntityFilter,
    },
  });

  const mermaidText = useMemo(() => {
    if (!displayedEntities || Object.keys(displayedEntities).length === 0) {
      return '';
    }

    const edges = buildDisplayedGraphEdges({
      rootEntityRefs,
      entities: displayedEntities,
      includeRelation,
      kinds: kindsForTraversal,
      mergeRelations,
      relationPairs: resolvedRelationPairs,
      unidirectional,
    });

    return buildMermaidFlowchart({
      direction,
      entities: displayedEntities,
      edges,
    });
  }, [
    displayedEntities,
    rootEntityRefs,
    includeRelation,
    kindsForTraversal,
    mergeRelations,
    resolvedRelationPairs,
    unidirectional,
    direction,
  ]);

  const analytics = useAnalytics();
  const onNodeClick = useCallback(
    (node: EntityNode, event: MouseEvent<unknown>) => {
      const nodeEntityName = parseEntityRef(node.id);

      if (event.shiftKey) {
        const path = catalogEntityRoute({
          kind: nodeEntityName.kind.toLocaleLowerCase('en-US'),
          namespace: nodeEntityName.namespace.toLocaleLowerCase('en-US'),
          name: nodeEntityName.name,
        });

        analytics.captureEvent(
          'click',
          node.entity.metadata.title ?? humanizeEntityRef(nodeEntityName),
          { attributes: { to: path } },
        );
        navigate(path);
      } else {
        analytics.captureEvent(
          'click',
          node.entity.metadata.title ?? humanizeEntityRef(nodeEntityName),
        );
        setRootEntityNames([nodeEntityName]);
      }
    },
    [catalogEntityRoute, navigate, setRootEntityNames, analytics],
  );

  return (
    <Page themeId="home">
      <Header
        title={t('catalogGraphPage.title')}
        subtitle={rootEntityNames.map(e => humanizeEntityRef(e)).join(', ')}
      />
      <Content stretch className={classes.content}>
        <ContentHeader
          titleComponent={
            <Box display="flex" flexWrap="wrap" alignItems="center">
              <ToggleButton
                value="show filters"
                selected={showFilters}
                onChange={() => toggleShowFilters()}
                style={{ marginRight: 8 }}
              >
                <FilterListIcon />{' '}
                {t('catalogGraphPage.filterToggleButtonTitle')}
              </ToggleButton>
              <Button
                variant="outlined"
                size="small"
                startIcon={<RestoreIcon />}
                onClick={resetFilters}
                style={{ marginRight: 8 }}
              >
                {t('catalogGraphPage.resetFiltersButtonTitle')}
              </Button>
              <Button
                variant="outlined"
                size="small"
                startIcon={<ZoomOutMap />}
                onClick={handleResetZoom}
                style={{ marginRight: 8 }}
              >
                {t('catalogGraphPage.resetZoomButtonTitle')}
              </Button>
              <Button
                variant="outlined"
                size="small"
                startIcon={<CodeIcon />}
                onClick={() => setMermaidExportOpen(true)}
                style={{ marginRight: 8 }}
              >
                {t('catalogGraphPage.mermaidExport.buttonTitle')}
              </Button>
              <Button
                variant="outlined"
                size="small"
                onClick={handleApplyApisResourcesComponentsFilter}
              >
                {t('catalogGraphPage.apisResourcesComponentsFilterTitle')}
              </Button>
            </Box>
          }
        >
          <SupportButton>
            {t('catalogGraphPage.supportButtonDescription')}
          </SupportButton>
        </ContentHeader>
        <Grid container alignItems="stretch" className={classes.container}>
          {showFilters && (
            <Grid item xs={12} lg={2} className={classes.filters}>
              <MaxDepthFilter value={maxDepth} onChange={setMaxDepth} />
              <SelectedKindsFilter
                value={selectedKinds}
                onChange={setSelectedKinds}
              />
              <SelectedRelationsFilter
                value={selectedRelations}
                onChange={setSelectedRelations}
              />
              <LayerFilter
                options={layerOptions}
                value={selectedLayers}
                onChange={setSelectedLayers}
              />
              <DatasourceFilter
                options={datasourceOptions}
                value={selectedDatasources}
                onChange={setSelectedDatasources}
              />
              <NameFilter
                options={nameFilterOptions}
                value={nameFilterValue}
                onChange={handleNameFilterChange}
              />
              <DirectionFilter value={direction} onChange={setDirection} />
              <CurveFilter value={curve} onChange={setCurve} />
              <SwitchFilter
                value={unidirectional}
                onChange={setUnidirectional}
                label={t('catalogGraphPage.simplifiedSwitchLabel')}
              />
              <SwitchFilter
                value={mergeRelations}
                onChange={setMergeRelations}
                label={t('catalogGraphPage.mergeRelationsSwitchLabel')}
              />
            </Grid>
          )}
          <Grid item xs className={classes.fullHeight}>
            <Paper className={classes.graphWrapper}>
              <Typography
                variant="caption"
                color="textSecondary"
                display="block"
                className={classes.legend}
              >
                <ZoomOutMap className="icon" />{' '}
                {t('catalogGraphPage.zoomOutDescription')}
              </Typography>
              <EntityRelationsGraph
                key={`${graphResetKey}-${zoomResetKey}`}
                {...props}
                rootEntityNames={rootEntityNames}
                maxDepth={maxDepth}
                kinds={kindsForTraversal}
                relations={
                  selectedRelations && selectedRelations.length > 0
                    ? selectedRelations
                    : undefined
                }
                mergeRelations={mergeRelations}
                unidirectional={unidirectional}
                onNodeClick={onNodeClick}
                direction={direction}
                relationPairs={relationPairs}
                entityFilter={combinedEntityFilter}
                renderNode={({ node }) => (
                  <CustomGraphNode
                    node={node}
                    isRoot={rootEntityRefs.includes(node.id)}
                    onClose={onCloseNode}
                  />
                )}
                className={classes.graph}
                zoom="enabled"
                curve={curve}
              />
            </Paper>
          </Grid>
        </Grid>
      </Content>
      <MermaidExportDialog
        open={mermaidExportOpen}
        onClose={() => setMermaidExportOpen(false)}
        mermaidText={mermaidText}
      />
    </Page>
  );
};
